from __future__ import annotations
import hashlib, json, os, platform, sys, time
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import scipy
from .config import ExperimentConfig
from .data import generate_synthetic
from .engine import run_stream, ALL_MODELS
from . import stats

FEATURES = ["c1", "c2", "c3", "c4", "c5"]


def _aggregate(metrics_df):
    """Rerata/SD/CI antar-replikasi (unit = rerata per replikasi atas periode uji)."""
    per_rep = metrics_df.groupby(["scenario", "model", "metric", "rep"], as_index=False).value.mean()
    g = per_rep.groupby(["scenario", "model", "metric"]).value.agg(["mean", "std", "count"]).reset_index()
    g["ci95"] = [stats.t_ci(per_rep[(per_rep.scenario == r.scenario) & (per_rep.model == r.model) & (per_rep.metric == r.metric)].value)[1] - r["mean"]
                 if r["count"] > 1 else 0.0 for _, r in g.iterrows()]
    return g


def write_manifest(out_dir, cfg_dict, extra=None):
    blob = json.dumps(cfg_dict, sort_keys=True).encode()
    m = {"generated_at_utc": datetime.now(timezone.utc).isoformat(),
         "config_sha256": hashlib.sha256(blob).hexdigest(),
         "python": sys.version.split()[0], "platform": platform.platform(),
         "numpy": np.__version__, "pandas": pd.__version__, "scipy": scipy.__version__,
         "files": sorted(os.listdir(out_dir))}
    if extra:
        m.update(extra)
    with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(m, f, indent=2)


def run_experiment(config=None, progress=None, output_dir=None, models=None):
    cfg = config if isinstance(config, ExperimentConfig) else ExperimentConfig(**(config or {}))
    out_dir = output_dir or "results"
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    total = len(cfg.scenarios) * cfg.repetitions
    done = 0
    t_start = time.perf_counter()
    for sidx, scenario in enumerate(cfg.scenarios):
        for rep in range(cfg.repetitions):
            seed = cfg.seed + sidx * 1000 + rep
            df = generate_synthetic(cfg.n_entities, cfg.n_periods, cfg.n_criteria, scenario, seed)
            for r in run_stream(df, FEATURES, "target_score", cfg, seed, models=models):
                r.update(scenario=scenario, rep=rep, seed=seed)
                rows.append(r)
            done += 1
            if progress:
                progress(done / total, f"{scenario} repetition {rep + 1}/{cfg.repetitions}")
    metrics_df = pd.DataFrame(rows)[["scenario", "rep", "seed", "time", "model", "metric", "value"]]
    trace = (metrics_df[metrics_df.metric.isin(["rmse", "nrmse", "ndcg_at_k", "spearman", "rank_stability"])]
             .pivot_table(index=["scenario", "rep", "seed", "time", "model"], columns="metric", values="value")
             .reset_index())
    trace.columns.name = None
    agg = _aggregate(metrics_df)
    comp = stats.compare(metrics_df, cfg.scenarios)
    gain = stats.adaptation_gain(metrics_df, cfg.scenarios)
    recovery = pd.DataFrame()
    if "sudden_shift" in cfg.scenarios:
        shift = cfg.n_periods // 2
        rec = stats.recovery_times(trace[trace.scenario == "sudden_shift"], cfg.warmup_periods, shift,
                                   cfg.recovery_tolerance, cfg.recovery_consecutive)
        rec.to_csv(os.path.join(out_dir, "recovery_by_rep.csv"), index=False)
        recovery = stats.summarize_recovery(rec)
    metrics_df.to_csv(os.path.join(out_dir, "metrics_long.csv"), index=False)
    trace.to_csv(os.path.join(out_dir, "trace.csv"), index=False)
    agg.to_csv(os.path.join(out_dir, "aggregate.csv"), index=False)
    comp.to_csv(os.path.join(out_dir, "comparisons.csv"), index=False)
    gain.to_csv(os.path.join(out_dir, "adaptation_gain.csv"), index=False)
    recovery.to_csv(os.path.join(out_dir, "recovery_summary.csv"), index=False)
    with open(os.path.join(out_dir, "config.json"), "w") as f:
        json.dump(cfg.to_dict(), f, indent=2)
    write_manifest(out_dir, cfg.to_dict(), {"wall_seconds": round(time.perf_counter() - t_start, 1)})
    return {"config": cfg.to_dict(), "metrics": metrics_df, "trace": trace, "aggregate": agg,
            "comparisons": comp, "adaptation_gain": gain, "recovery": recovery}


def demo_json(result):
    agg = result["aggregate"]
    if agg.empty:
        return {"config": result["config"], "rows": [], "comparisons": []}
    view = agg[agg.metric.isin(["nrmse", "ndcg_at_k", "spearman", "mae", "kendall", "precision_at_k"])]
    return {"config": result["config"], "rows": view.to_dict(orient="records"),
            "comparisons": result["comparisons"].head(40).to_dict(orient="records")}
