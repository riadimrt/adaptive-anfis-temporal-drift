from __future__ import annotations
import numpy as np
import pandas as pd
from scipy import stats as sps

LOWER_BETTER = {"mae", "rmse", "nrmse", "fit_seconds", "predict_seconds"}
FOCAL = "Adaptive GA-ANFIS"
EXTRA_CONTRASTS = [("Adaptive ANFIS", "ANFIS-standard"), ("GA-ANFIS-static", "ANFIS-standard")]
ADAPT_PAIRS = [("ANFIS-standard", "Adaptive ANFIS"), ("GA-ANFIS-static", "Adaptive GA-ANFIS")]


def exact_signflip_p(d, n_mc=200_000, seed=7):
    """Uji permutasi tanda berpasangan, dua sisi. Eksak bila n <= 16."""
    d = np.asarray(d, float)
    n = len(d)
    obs = abs(d.mean())
    if n <= 16:
        signs = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1) * 2 - 1
        m = np.abs((signs * d).mean(axis=1))
        return float(np.mean(m >= obs - 1e-15))
    rng = np.random.default_rng(seed)
    signs = rng.integers(0, 2, size=(n_mc, n)) * 2 - 1
    m = np.abs((signs * d).mean(axis=1))
    return float((np.sum(m >= obs - 1e-15) + 1) / (n_mc + 1))


def holm(pvals):
    p = np.asarray(pvals, float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    m = len(p)
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj


def t_ci(d, level=0.95):
    d = np.asarray(d, float)
    n = len(d)
    if n < 2:
        return (np.nan, np.nan)
    h = sps.t.ppf(0.5 + level / 2, n - 1) * d.std(ddof=1) / np.sqrt(n)
    return (float(d.mean() - h), float(d.mean() + h))


def rep_means(metrics_df, scenario, metric):
    """Rerata per replikasi atas periode uji -> DataFrame (rep x model)."""
    sub = metrics_df[(metrics_df.scenario == scenario) & (metrics_df.metric == metric)]
    return sub.groupby(["rep", "model"]).value.mean().unstack("model")


def contrasts_for(models):
    c = [(FOCAL, b) for b in models if b != FOCAL]
    c += [p for p in EXTRA_CONTRASTS if p[0] in models and p[1] in models]
    return c


def compare(metrics_df, scenarios, metric_list=("nrmse", "ndcg_at_k", "spearman")):
    rows = []
    for sc in scenarios:
        for metric in metric_list:
            rm = rep_means(metrics_df, sc, metric)
            if FOCAL not in rm.columns:
                continue
            fam = []
            for a, b in contrasts_for(list(rm.columns)):
                pair = rm[[a, b]].dropna()
                if len(pair) < 2:
                    continue
                d = (pair[a] - pair[b]).to_numpy()
                lo, hi = t_ci(d)
                better = (d < -1e-12) if metric in LOWER_BETTER else (d > 1e-12)
                worse = (d > 1e-12) if metric in LOWER_BETTER else (d < -1e-12)
                sd = d.std(ddof=1)
                base_mean = pair[b].mean()
                fam.append(dict(
                    scenario=sc, metric=metric, model=a, baseline=b, n_reps=len(d),
                    mean_difference=float(d.mean()), std_difference=float(sd),
                    ci95_low=lo, ci95_high=hi, ci95=float((hi - lo) / 2),
                    rel_diff_pct=float(100 * d.mean() / abs(base_mean)) if base_mean else np.nan,
                    cohens_dz=float(d.mean() / sd) if sd > 0 else np.nan,
                    wins=int(better.sum()), ties=int((~better & ~worse).sum()), losses=int(worse.sum()),
                    p_value=exact_signflip_p(d)))
            if fam:
                adj = holm([r["p_value"] for r in fam])
                for r, a_ in zip(fam, adj):
                    r["holm_p_value"] = float(a_)
                rows += fam
    return pd.DataFrame(rows)


def adaptation_gain(metrics_df, scenarios):
    """AG = NRMSE(statis) - NRMSE(adaptif); positif = adaptasi menurunkan galat."""
    rows = []
    for sc in scenarios:
        rm = rep_means(metrics_df, sc, "nrmse")
        for static, adaptive in ADAPT_PAIRS:
            if static not in rm.columns or adaptive not in rm.columns:
                continue
            pair = rm[[static, adaptive]].dropna()
            g = (pair[static] - pair[adaptive]).to_numpy()
            pct = 100 * g / pair[static].to_numpy()
            lo, hi = t_ci(g)
            rows.append(dict(scenario=sc, static=static, adaptive=adaptive, n_reps=len(g),
                             ag_mean=float(g.mean()), ag_sd=float(g.std(ddof=1)) if len(g) > 1 else np.nan,
                             ag_ci95_low=lo, ag_ci95_high=hi, ag_pct_mean=float(pct.mean()),
                             ag_pct_sd=float(pct.std(ddof=1)) if len(g) > 1 else np.nan,
                             p_value=exact_signflip_p(g) if len(g) > 1 else np.nan))
    return pd.DataFrame(rows)


def recovery_times(trace, warmup, shift, tol=0.10, consecutive=2, group_cols=("scenario", "rep")):
    """RecoveryTime: periode setelah `shift` hingga NRMSE <= (1+tol) * rerata pra-shift
    selama `consecutive` periode berturut-turut. NaN = tidak pulih dalam horizon (tersensor).
    `trace` berisi kolom time, model, nrmse (+ group_cols)."""
    out = []
    for key, g in trace.groupby(list(group_cols) + ["model"]):
        g = g.sort_values("time")
        pre = g[(g.time >= warmup) & (g.time < shift)].nrmse
        post = g[g.time >= shift]
        if len(pre) == 0 or len(post) == 0:
            continue
        thr = (1 + tol) * pre.mean()
        ok = (post.nrmse.to_numpy() <= thr).astype(int)
        t_post = post.time.to_numpy()
        degraded = bool(ok[0] == 0)  # model terdampak bila galat pada periode shift melewati ambang
        rec = 0.0 if not degraded else np.nan
        if degraded:
            for i in range(len(ok) - consecutive + 1):
                if ok[i:i + consecutive].all():
                    rec = float(t_post[i] - shift)
                    break
        out.append(dict(zip(list(group_cols) + ["model"], key if isinstance(key, tuple) else (key,)),
                        pre_shift_nrmse=float(pre.mean()), threshold=float(thr),
                        peak_post_nrmse=float(post.nrmse.max()), degraded=degraded,
                        recovery_time=rec, recovered=bool(np.isfinite(rec))))
    return pd.DataFrame(out)


def summarize_recovery(rec):
    g = rec.groupby(["scenario", "model"] if "scenario" in rec else ["model"])
    return g.agg(n=("recovered", "size"), n_degraded=("degraded", "sum"),
                 n_recovered_of_degraded=("recovered", lambda r: int(r[rec.loc[r.index, "degraded"]].sum())),
                 recovery_median=("recovery_time", lambda r: float(r[rec.loc[r.index, "degraded"] & r.notna()].median())
                                  if (rec.loc[r.index, "degraded"] & r.notna()).any() else float("nan")),
                 pre_shift_nrmse=("pre_shift_nrmse", "mean"),
                 peak_post_nrmse=("peak_post_nrmse", "mean")).reset_index()


def block_bootstrap_ci(d, block=2, n_boot=5000, seed=11, level=0.95):
    """CI rerata selisih antarperiode (moving-block bootstrap) untuk deret yang berautokorelasi."""
    d = np.asarray(d, float)
    n = len(d)
    if n < 3:
        return (np.nan, np.nan)
    block = max(1, min(block, n))
    rng = np.random.default_rng(seed)
    n_blocks = int(np.ceil(n / block))
    starts = rng.integers(0, n - block + 1, size=(n_boot, n_blocks))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(n_boot, -1)[:, :n]
    means = d[idx].mean(axis=1)
    a = (1 - level) / 2
    return (float(np.quantile(means, a)), float(np.quantile(means, 1 - a)))
