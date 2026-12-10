"""Bangun semua tabel artikel dari SATU folder hasil (satu run, satu sumber angka).

    python -m src.tables --results results/research_run --out article_tables [--decimal-comma]
"""
from __future__ import annotations
import argparse, json, os
import numpy as np
import pandas as pd
from . import stats

MODEL_ORDER = ["SAW", "WP", "Ridge-Linear (adaptive)", "ANFIS-standard", "Adaptive ANFIS",
               "GA-ANFIS-static", "Adaptive GA-ANFIS"]
SCEN_ORDER = ["stationary", "gradual_drift", "sudden_shift", "nonlinear_noise"]


def _fmt(df, comma, nd=4):
    def f(v):
        if isinstance(v, (float, np.floating)):
            if not np.isfinite(v):
                return "-"
            s = f"{v:.{nd}f}"
            return s.replace(".", ",") if comma else s
        return v
    return df.map(f) if hasattr(df, "map") else df.applymap(f)


def _md(df):
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    return "\n".join(lines)


def build(results, out, comma=False):
    os.makedirs(out, exist_ok=True)
    cfg = json.load(open(os.path.join(results, "config.json")))
    agg = pd.read_csv(os.path.join(results, "aggregate.csv"))
    comp = pd.read_csv(os.path.join(results, "comparisons.csv"))
    gain = pd.read_csv(os.path.join(results, "adaptation_gain.csv"))
    metrics = pd.read_csv(os.path.join(results, "metrics_long.csv"))
    tables = {}

    t = pd.DataFrame([(k, v) for k, v in cfg.items() if k != "scenarios"], columns=["Parameter", "Nilai"])
    t.loc[len(t)] = ["scenarios", ", ".join(cfg["scenarios"])]
    tables["T1_konfigurasi"] = t

    # kinerja per skenario dan model
    rows = []
    for sc in [s for s in SCEN_ORDER if s in agg.scenario.unique()]:
        for m in [x for x in MODEL_ORDER if x in agg.model.unique()]:
            r = {"Skenario": sc, "Model": m}
            for met, lab in (("nrmse", "NRMSE"), ("ndcg_at_k", "NDCG@k"), ("spearman", "Spearman")):
                q = agg[(agg.scenario == sc) & (agg.model == m) & (agg.metric == met)]
                if len(q):
                    r[lab] = float(q["mean"].iloc[0]); r[lab + " SD"] = float(q["std"].iloc[0])
            rows.append(r)
    tables["T2_kinerja"] = pd.DataFrame(rows)

    g = gain.copy()
    g["Skenario"] = g.scenario
    tables["T3_adaptation_gain"] = g[["Skenario", "static", "adaptive", "n_reps", "ag_mean", "ag_ci95_low",
                                      "ag_ci95_high", "ag_pct_mean", "ag_pct_sd", "p_value"]]

    c = comp[comp.metric == "nrmse"].copy()
    tables["T4_perbandingan_nrmse"] = c[["scenario", "model", "baseline", "mean_difference", "ci95_low", "ci95_high",
                                         "rel_diff_pct", "wins", "ties", "losses", "p_value", "holm_p_value"]]
    c = comp[comp.metric != "nrmse"].copy()
    tables["T5_perbandingan_ranking"] = c[["scenario", "metric", "model", "baseline", "mean_difference", "ci95_low",
                                           "ci95_high", "wins", "ties", "losses", "p_value", "holm_p_value"]]

    rp = os.path.join(results, "recovery_summary.csv")
    if os.path.exists(rp) and os.path.getsize(rp) > 5:
        tables["T6_recovery"] = pd.read_csv(rp)

    cost = metrics[metrics.metric.isin(["fit_seconds", "predict_seconds"])]
    if len(cost):
        tot = cost.groupby(["scenario", "rep", "model", "metric"]).value.sum().reset_index()
        cm = tot.groupby(["scenario", "model", "metric"]).value.mean().unstack("metric").reset_index()
        cm.columns = ["Skenario", "Model", "Total waktu latih per replikasi (s)", "Total waktu prediksi per replikasi (s)"]
        tables["T7_biaya_komputasi"] = cm

    md = ["# Tabel artikel (dibangun dari satu run)", "", f"Sumber: `{os.path.abspath(results)}`", ""]
    for name, df in tables.items():
        df.to_csv(os.path.join(out, name + ".csv"), index=False, decimal="," if comma else ".", sep=";" if comma else ",")
        md += [f"## {name}", "", _md(_fmt(df, comma)), ""]
    with open(os.path.join(out, "tables.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return list(tables)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--results", required=True); p.add_argument("--out", required=True)
    p.add_argument("--decimal-comma", action="store_true")
    a = p.parse_args()
    print(build(a.results, a.out, a.decimal_comma))
