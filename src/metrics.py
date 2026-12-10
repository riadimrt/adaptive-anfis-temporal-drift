from __future__ import annotations
import numpy as np
from scipy.stats import rankdata


def spearman(y_true, y_pred):
    a, b = rankdata(np.asarray(y_true, float)), rankdata(np.asarray(y_pred, float))
    if np.std(a) == 0 or np.std(b) == 0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def kendall_tau(y_true, y_pred):
    """Gamma Goodman-Kruskal (pasangan seri diabaikan), sama dengan v1."""
    a, b = np.asarray(y_true, float), np.asarray(y_pred, float)
    concordant = discordant = 0
    for i in range(len(a) - 1):
        prod = (a[i + 1:] - a[i]) * (b[i + 1:] - b[i])
        concordant += int(np.sum(prod > 0))
        discordant += int(np.sum(prod < 0))
    denom = concordant + discordant
    return float((concordant - discordant) / denom) if denom else 0.0


def ndcg_at_k(y_true, y_pred, k=20):
    y_true = np.asarray(y_true, float)
    k = min(k, len(y_true))
    true_order = np.argsort(-y_true, kind="mergesort")[:k]
    pred_order = np.argsort(-np.asarray(y_pred, float), kind="mergesort")[:k]
    discounts = 1.0 / np.log2(np.arange(2, k + 2))
    dcg = float(np.sum(y_true[pred_order] * discounts))
    idcg = float(np.sum(y_true[true_order] * discounts))
    return dcg / idcg if idcg > 0 else 0.0


def precision_at_k(y_true, y_pred, k=20):
    k = min(k, len(y_true))
    true_top = set(np.argsort(-np.asarray(y_true), kind="mergesort")[:k])
    pred_top = set(np.argsort(-np.asarray(y_pred), kind="mergesort")[:k])
    return len(true_top & pred_top) / max(k, 1)


def rank_stability(previous_pred, current_pred):
    return spearman(previous_pred, current_pred)


def nrmse(y_true, y_pred):
    y_true, y_pred = np.asarray(y_true, float), np.asarray(y_pred, float)
    return float(np.sqrt(np.mean((y_pred - y_true) ** 2)) / max(np.ptp(y_true), 1e-8))


def metric_dict(y_true, y_pred, top_k=20):
    y_true, y_pred = np.asarray(y_true, dtype=float), np.asarray(y_pred, dtype=float)
    err = y_pred - y_true
    return {
        "mae": float(np.mean(np.abs(err))),
        "rmse": float(np.sqrt(np.mean(err ** 2))),
        "nrmse": nrmse(y_true, y_pred),
        "spearman": spearman(y_true, y_pred),
        "kendall": kendall_tau(y_true, y_pred),
        "ndcg_at_k": ndcg_at_k(y_true, y_pred, top_k),
        "precision_at_k": precision_at_k(y_true, y_pred, top_k),
    }
