"""Satu aliran temporal (rolling-origin) untuk semua model.

Dipakai bersama oleh eksperimen sintetik dan data nyata, sehingga protokolnya identik.
Urutan per periode t (indeks i >= warmup):
  1. Model adaptif diperbarui memakai jendela [i-W, i-1] saja (target t belum dipakai).
  2. Semua model memprediksi periode t, lalu metrik dihitung.
  3. Galat model GA adaptif pada t disimpan; dipakai detektor drift pada awal periode t+1.
"""
from __future__ import annotations
import time
import numpy as np
import pandas as pd
from .data import make_scaler
from .drift import PageHinkley
from .metrics import metric_dict, rank_stability, nrmse
from .models import (SAWModel, WPModel, RidgeLinear, StandardANFIS, GAANFIS, val_split_size)

CORE_MODELS = ["SAW", "WP", "Ridge-Linear (adaptive)", "ANFIS-standard", "Adaptive ANFIS",
               "GA-ANFIS-static", "Adaptive GA-ANFIS"]
ALL_MODELS = CORE_MODELS + ["Persistence"]


def _ga(cfg, seed):
    return GAANFIS(population_size=cfg.population_size, generations=cfg.generations,
                   crossover_rate=cfg.crossover_rate, mutation_rate=cfg.mutation_rate,
                   ridge_lambda=cfg.ridge_lambda, seed=seed, fitness_mode=cfg.fitness_mode,
                   fitness_weights=cfg.fitness_weights, warm_fraction=cfg.warm_fraction)


def run_stream(df, feature_cols, target_col, cfg, seed, scaling="none", cost_idx=(),
               entity_col="entity_id", time_col="time", persistence=False, models=None):
    """Kembalikan list dict {time, model, metric, value}."""
    times = sorted(df[time_col].unique())
    if len(times) <= cfg.warmup_periods:
        raise ValueError("Periode tidak cukup untuk warm-up")
    by_t = {t: df[df[time_col] == t] for t in times}
    saw_w = cfg.saw_weights
    wanted = set(models or ALL_MODELS)

    def rows_of(ts):
        return pd.concat([by_t[t] for t in ts])

    def fit_with_scaler(model, sub, **kw):
        sc = make_scaler(scaling, cost_idx).fit(sub[feature_cols].to_numpy())
        Xs = sc.transform(sub[feature_cols].to_numpy())
        t0 = time.perf_counter()
        model.fit(Xs, sub[target_col].to_numpy(), top_k=cfg.top_k, **kw)
        return sc, time.perf_counter() - t0

    out = []
    # ---- tahap warm-up: model statis dilatih sekali ----
    init = rows_of(times[:cfg.warmup_periods])
    S = {}  # nama -> dict(model, scaler, fit_seconds)
    S["SAW"] = dict(model=SAWModel(saw_w), scaler=make_scaler(scaling, cost_idx).fit(init[feature_cols].to_numpy()), fit=0.0)
    S["WP"] = dict(model=WPModel(saw_w), scaler=S["SAW"]["scaler"], fit=0.0)
    for name, mdl in (("ANFIS-standard", StandardANFIS(ridge_lambda=cfg.ridge_lambda)),
                      ("GA-ANFIS-static", _ga(cfg, seed))):
        sc, sec = fit_with_scaler(mdl, init)
        S[name] = dict(model=mdl, scaler=sc, fit=sec)

    ph = PageHinkley(cfg.ph_delta, cfg.ph_lambda, cfg.ph_min_obs)
    last_ga_err = None
    prev_pred = {}
    prev_target = None

    for idx in range(cfg.warmup_periods, len(times)):
        t = times[idx]
        train = rows_of(times[max(0, idx - cfg.window_periods):idx])
        test = by_t[t]
        fit_sec = {}
        extra = {}

        # --- pembaruan model adaptif (hanya data sebelum t) ---
        lin = RidgeLinear(cfg.ridge_lambda)
        sc, sec = fit_with_scaler(lin, train); S["Ridge-Linear (adaptive)"] = dict(model=lin, scaler=sc, fit=sec)
        aa = StandardANFIS(ridge_lambda=cfg.ridge_lambda)
        sc, sec = fit_with_scaler(aa, train); S["Adaptive ANFIS"] = dict(model=aa, scaler=sc, fit=sec)

        prev = S.get("Adaptive GA-ANFIS")
        run_ga, warm = True, False
        if prev is not None:
            if cfg.adapt_policy == "always_cold":
                run_ga, warm = True, False
            elif cfg.adapt_policy == "always_warm":
                run_ga, warm = True, True
            else:  # detector
                alarm = ph.update(last_ga_err) if last_ga_err is not None else False
                run_ga, warm = bool(alarm), True
                if alarm:
                    ph.reset()
        extra["ga_triggered"] = 1.0 if run_ga else 0.0
        if run_ga:
            m = _ga(cfg, seed + idx)
            sc = make_scaler(scaling, cost_idx).fit(train[feature_cols].to_numpy())
            Xs = sc.transform(train[feature_cols].to_numpy())
            kw = {}
            if warm and prev is not None:
                kw["init_genes"] = prev["model"].best_genes_
                nv = val_split_size(len(Xs))
                Xv_raw = train[feature_cols].to_numpy()[-nv:]
                kw["prev_val_pred"] = prev["model"].predict(prev["scaler"].transform(Xv_raw))
            t0 = time.perf_counter()
            m.fit(Xs, train[target_col].to_numpy(), top_k=cfg.top_k, **kw)
            S["Adaptive GA-ANFIS"] = dict(model=m, scaler=sc, fit=time.perf_counter() - t0)
        else:  # Ridge saja: antecedent lama, jendela baru
            m = prev["model"]
            sc = make_scaler(scaling, cost_idx).fit(train[feature_cols].to_numpy())
            Xs = sc.transform(train[feature_cols].to_numpy())
            t0 = time.perf_counter()
            m.refit_consequents(Xs, train[target_col].to_numpy())
            S["Adaptive GA-ANFIS"] = dict(model=m, scaler=sc, fit=time.perf_counter() - t0)

        # --- prediksi dan evaluasi pada periode t ---
        y = test[target_col].to_numpy()
        ids = test[entity_col].to_numpy()
        Xte_raw = test[feature_cols].to_numpy()
        preds = {}
        for name, st in S.items():
            t0 = time.perf_counter()
            preds[name] = st["model"].predict(st["scaler"].transform(Xte_raw))
            fit_sec[name] = (st["fit"], time.perf_counter() - t0)
        if persistence and prev_target is not None:
            base = float(train[target_col].mean())
            preds["Persistence"] = np.array([prev_target.get(i, base) for i in ids], float)
            fit_sec["Persistence"] = (0.0, 0.0)

        for name, pred in preds.items():
            if name not in wanted:
                continue
            md = metric_dict(y, pred, cfg.top_k)
            cur = pd.Series(pred, index=ids)
            if name in prev_pred:
                common = cur.index.intersection(prev_pred[name].index)
                md["rank_stability"] = rank_stability(prev_pred[name].loc[common].to_numpy(), cur.loc[common].to_numpy()) if len(common) > 2 else np.nan
            md["fit_seconds"], md["predict_seconds"] = fit_sec[name]
            if name == "Adaptive GA-ANFIS":
                md["ga_triggered"] = extra["ga_triggered"]
            for k, v in md.items():
                if np.isfinite(v):
                    out.append({"time": t, "model": name, "metric": k, "value": float(v)})
            prev_pred[name] = cur
        # waktu latih statis hanya dihitung pada periode pertama uji
        for name in ("ANFIS-standard", "GA-ANFIS-static"):
            S[name]["fit"] = 0.0
        last_ga_err = nrmse(y, preds["Adaptive GA-ANFIS"])
        prev_target = dict(zip(ids, y))
    return out
