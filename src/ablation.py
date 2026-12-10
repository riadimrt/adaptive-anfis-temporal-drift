"""Ablation komponen GA pada aliran data yang sama.

Varian (kebijakan adaptasi x fungsi fitness):
  v1_cold_legacy      : perilaku v1 (GA dingin tiap periode, fitness lama)
  cold_manuscript     : GA dingin tiap periode, fitness naskah
  warm_error_only     : warm-start tiap periode, fitness hanya NRMSE
  warm_error_rank     : warm-start tiap periode, NRMSE + (1-NDCG)
  warm_manuscript     : warm-start tiap periode, fitness naskah penuh
  detector_manuscript : Ridge tiap periode, GA warm-start hanya saat alarm drift (default v2)
Acuan: Adaptive ANFIS (tanpa GA) dari aliran yang sama.

    python -m src.ablation --out results/ablation --reps 5 --entities 200 --periods 12
"""
from __future__ import annotations
import argparse, dataclasses, json, os
import numpy as np
import pandas as pd
from .config import ExperimentConfig
from .data import generate_synthetic
from .engine import run_stream
from . import stats

VARIANTS = {
    "v1_cold_legacy": dict(adapt_policy="always_cold", fitness_mode="legacy"),
    "cold_manuscript": dict(adapt_policy="always_cold", fitness_mode="manuscript"),
    "warm_error_only": dict(adapt_policy="always_warm", fitness_mode="error_only"),
    "warm_error_rank": dict(adapt_policy="always_warm", fitness_mode="error_rank"),
    "warm_manuscript": dict(adapt_policy="always_warm", fitness_mode="manuscript"),
    "detector_manuscript": dict(adapt_policy="detector", fitness_mode="manuscript"),
}
F = ["c1", "c2", "c3", "c4", "c5"]


def run_ablation(base: ExperimentConfig, out, variants=VARIANTS, progress=print):
    os.makedirs(out, exist_ok=True)
    rows = []
    for sidx, sc in enumerate(base.scenarios):
        for rep in range(base.repetitions):
            seed = base.seed + sidx * 1000 + rep
            df = generate_synthetic(base.n_entities, base.n_periods, base.n_criteria, sc, seed)
            for vname, kw in variants.items():
                cfg = dataclasses.replace(base, **kw)
                for r in run_stream(df, F, "target_score", cfg, seed, models={"Adaptive GA-ANFIS", "Adaptive ANFIS"}):
                    if r["model"] == "Adaptive ANFIS" and vname != next(iter(variants)):
                        continue  # acuan cukup sekali per aliran
                    r.update(scenario=sc, rep=rep, variant=vname if r["model"] != "Adaptive ANFIS" else "reference_adaptive_anfis")
                    rows.append(r)
            progress(f"{sc} rep {rep + 1}/{base.repetitions}")
    long = pd.DataFrame(rows)
    long.to_csv(os.path.join(out, "ablation_long.csv"), index=False)
    per_rep = long.groupby(["scenario", "variant", "metric", "rep"], as_index=False).value.mean()
    ga_runs = per_rep[per_rep.metric == "ga_triggered"].copy()
    ga_runs["value"] = long[long.metric == "ga_triggered"].groupby(["scenario", "variant", "rep"]).value.sum().values
    summ = per_rep[per_rep.metric.isin(["nrmse", "ndcg_at_k", "spearman", "fit_seconds"])].copy()
    # fit_seconds: total per replikasi
    tot = long[long.metric == "fit_seconds"].groupby(["scenario", "variant", "rep"], as_index=False).value.sum()
    tot["metric"] = "fit_seconds_total"
    summ = pd.concat([summ[summ.metric != "fit_seconds"], tot])
    if len(ga_runs):
        ga_runs["metric"] = "ga_runs"
        summ = pd.concat([summ, ga_runs])
    agg = summ.groupby(["scenario", "variant", "metric"]).value.agg(["mean", "std", "count"]).reset_index()
    agg.to_csv(os.path.join(out, "ablation_summary.csv"), index=False)
    comp = []
    for sc in base.scenarios:
        for metric in ("nrmse", "ndcg_at_k"):
            piv = summ[(summ.scenario == sc) & (summ.metric == metric)].pivot(index="rep", columns="variant", values="value")
            if "reference_adaptive_anfis" not in piv:
                continue
            fam = []
            for v in [c for c in piv.columns if c != "reference_adaptive_anfis"]:
                d = (piv[v] - piv["reference_adaptive_anfis"]).dropna().to_numpy()
                lo, hi = stats.t_ci(d)
                fam.append(dict(scenario=sc, metric=metric, variant=v, vs="Adaptive ANFIS (tanpa GA)", n_reps=len(d),
                                mean_difference=float(d.mean()), ci95_low=lo, ci95_high=hi,
                                p_value=stats.exact_signflip_p(d)))
            adj = stats.holm([f["p_value"] for f in fam])
            for f, a_ in zip(fam, adj):
                f["holm_p_value"] = float(a_)
            comp += fam
    pd.DataFrame(comp).to_csv(os.path.join(out, "ablation_vs_adaptive_anfis.csv"), index=False)
    with open(os.path.join(out, "ablation_config.json"), "w") as f:
        json.dump({"base": base.to_dict(), "variants": variants}, f, indent=2)
    return agg


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="results/ablation")
    p.add_argument("--reps", type=int, default=5); p.add_argument("--entities", type=int, default=200)
    p.add_argument("--periods", type=int, default=12)
    p.add_argument("--population", type=int, default=20); p.add_argument("--generations", type=int, default=25)
    p.add_argument("--scenarios", nargs="+", default=["gradual_drift", "sudden_shift", "nonlinear_noise"])
    a = p.parse_args()
    base = ExperimentConfig(n_entities=a.entities, n_periods=a.periods, repetitions=a.reps, population_size=a.population,
                            generations=a.generations, scenarios=a.scenarios)
    agg = run_ablation(base, a.out)
    print(agg[agg.metric == "nrmse"].pivot(index="variant", columns="scenario", values="mean").round(4).to_string())


if __name__ == "__main__":
    main()
