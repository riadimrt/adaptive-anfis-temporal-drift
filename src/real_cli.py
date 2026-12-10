"""Evaluasi temporal pada data nyata (satu panel, tanpa replikasi data).

CSV wajib : entity_id,time,c1,c2,c3,c4,c5,target_score
Contoh    : python -m src.real_cli --csv data/wdi_panel.csv --out results/real_wdi --cost-cols c3 --shift-time 2019

Catatan inferensi: karena hanya ada satu panel, unit perbandingan adalah periode uji
(berautokorelasi dan jumlahnya sedikit). Hasil diperlakukan sebagai eksploratori:
uji Wilcoxon berpasangan + CI moving-block bootstrap. Replikasi hanya pada seed GA.
"""
from __future__ import annotations
import argparse, json, os
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon
from .config import ExperimentConfig
from .data import load_longitudinal_csv, add_pct_rank_target
from .engine import run_stream, ALL_MODELS
from . import stats
from .experiments import write_manifest


def run_real(path, out, cfg, ga_repeats=5, scaling="minmax_train", cost_cols=(), target_transform="pct_rank",
             shift_time=None, persistence=True):
    df, feature_cols, target_col = load_longitudinal_csv(path)
    if target_transform == "pct_rank":
        df = add_pct_rank_target(df, target_col)
    elif df[target_col].min() < 0 or df[target_col].max() > 1:
        raise ValueError("target di luar [0,1]; gunakan --target-transform pct_rank")
    cost_idx = [feature_cols.index(c) for c in cost_cols]
    all_rows = []
    for r in range(ga_repeats):
        rows = run_stream(df, feature_cols, target_col, cfg, cfg.seed + 7919 * r, scaling=scaling,
                          cost_idx=cost_idx, persistence=persistence)
        for x in rows:
            x["ga_seed"] = r
        all_rows += rows
    long = pd.DataFrame(all_rows)
    # rata-ratakan seed GA (model deterministik tidak berubah)
    metrics = long.groupby(["time", "model", "metric"], as_index=False).value.mean()
    metrics.to_csv(os.path.join(out, "real_metrics_long.csv"), index=False)
    long.to_csv(os.path.join(out, "real_metrics_by_gaseed.csv"), index=False)

    trace = (metrics[metrics.metric.isin(["rmse", "nrmse", "ndcg_at_k", "spearman", "rank_stability"])]
             .pivot_table(index=["time", "model"], columns="metric", values="value").reset_index())
    trace.columns.name = None
    trace.insert(0, "scenario", "real"); trace.insert(1, "rep", 0)
    trace.to_csv(os.path.join(out, "real_trace.csv"), index=False)

    g = metrics.groupby(["model", "metric"]).value.agg(["mean", "std", "count"]).reset_index()
    g["ci95"] = [stats.t_ci(metrics[(metrics.model == r.model) & (metrics.metric == r.metric)].value)[1] - r["mean"]
                 if r["count"] > 1 else 0.0 for _, r in g.iterrows()]
    g.to_csv(os.path.join(out, "real_aggregate.csv"), index=False)

    comp = []
    models = sorted(metrics.model.unique())
    for metric in ("nrmse", "ndcg_at_k", "spearman"):
        piv = metrics[metrics.metric == metric].pivot(index="time", columns="model", values="value")
        fam = []
        for a, b in stats.contrasts_for(models):
            pair = piv[[a, b]].dropna()
            if len(pair) < 3:
                continue
            d = (pair[a] - pair[b]).to_numpy()
            try:
                p = float(wilcoxon(d).pvalue) if np.any(d != 0) else 1.0
            except ValueError:
                p = 1.0
            lo, hi = stats.block_bootstrap_ci(d, block=2)
            better = (d < 0) if metric in stats.LOWER_BETTER else (d > 0)
            worse = (d > 0) if metric in stats.LOWER_BETTER else (d < 0)
            fam.append(dict(metric=metric, model=a, baseline=b, n_periods=len(d), mean_difference=float(d.mean()),
                            ci95_low=lo, ci95_high=hi, wins=int(better.sum()), ties=int((~better & ~worse).sum()),
                            losses=int(worse.sum()), p_value=p))
        if fam:
            adj = stats.holm([f["p_value"] for f in fam])
            for f, a_ in zip(fam, adj):
                f["holm_p_value"] = float(a_)
            comp += fam
    pd.DataFrame(comp).to_csv(os.path.join(out, "real_comparisons.csv"), index=False)

    if shift_time is not None:
        rec = stats.recovery_times(trace, cfg.warmup_periods, shift_time, cfg.recovery_tolerance,
                                   cfg.recovery_consecutive, group_cols=("scenario", "rep"))
        rec.to_csv(os.path.join(out, "real_recovery.csv"), index=False)
    info = {"rows": int(len(df)), "entities": int(df.entity_id.nunique()),
            "periods": sorted(map(int, df.time.unique())), "ga_repeats": ga_repeats,
            "scaling": scaling, "cost_cols": list(cost_cols), "target_transform": target_transform,
            "shift_time": shift_time}
    with open(os.path.join(out, "config.json"), "w") as f:
        json.dump({"config": cfg.to_dict(), "real": info}, f, indent=2)
    write_manifest(out, cfg.to_dict(), {"real": info})
    return info


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--csv", required=True); p.add_argument("--out", default="results/real")
    p.add_argument("--warmup", type=int, default=3); p.add_argument("--window", type=int, default=5)
    p.add_argument("--population", type=int, default=30); p.add_argument("--generations", type=int, default=40)
    p.add_argument("--top-k", type=int, default=15)
    p.add_argument("--ga-repeats", type=int, default=5)
    p.add_argument("--policy", choices=["always_cold", "always_warm", "detector"], default="detector")
    p.add_argument("--fitness", choices=["legacy", "error_only", "error_rank", "manuscript"], default="manuscript")
    p.add_argument("--scaling", choices=["minmax_train", "none"], default="minmax_train")
    p.add_argument("--cost-cols", nargs="*", default=[], help="kolom cost, mis. c3")
    p.add_argument("--target-transform", choices=["pct_rank", "none"], default="pct_rank")
    p.add_argument("--shift-time", type=float, default=None, help="periode shift (mis. 2019) untuk RecoveryTime")
    p.add_argument("--no-persistence", action="store_true")
    p.add_argument("--seed", type=int, default=20260919)
    a = p.parse_args()
    cfg = ExperimentConfig(warmup_periods=a.warmup, window_periods=a.window, population_size=a.population,
                           generations=a.generations, top_k=a.top_k, adapt_policy=a.policy,
                           fitness_mode=a.fitness, seed=a.seed)
    os.makedirs(a.out, exist_ok=True)
    info = run_real(a.csv, a.out, cfg, a.ga_repeats, a.scaling, a.cost_cols, a.target_transform,
                    a.shift_time, not a.no_persistence)
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
