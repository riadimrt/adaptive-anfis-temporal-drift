"""
figure_temporal_trace.py
========================
Membuat figure temporal trace untuk artikel:
  - Fig 1: NRMSE per periode, sudden_shift  (menunjukkan recovery)
  - Fig 2: NDCG@k per periode, gradual_drift (menunjukkan degradasi model statis)
  - Fig 3: Spearman per periode, nonlinear_noise
  - Fig 4: Panel 2x2 ringkasan semua skenario (NRMSE)

Jalankan dari folder proyek:
    python figure_temporal_trace.py

Output: folder figures/ berisi PNG dan PDF.
"""

import os, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")          # non-interactive, aman untuk server/batch
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# ── Konfigurasi path ──────────────────────────────────────────────────────────
HERE = os.path.dirname(os.path.abspath(__file__))
TRACE_PATH  = os.path.join(HERE, "results", "research_run", "trace.csv")
OUT_DIR     = os.path.join(HERE, "figures")

# Jika dijalankan langsung dengan file CSV terpisah sebagai argumen:
#   python figure_temporal_trace.py path/to/trace.csv
if len(sys.argv) > 1:
    TRACE_PATH = sys.argv[1]

os.makedirs(OUT_DIR, exist_ok=True)

# ── Palet warna konsisten ─────────────────────────────────────────────────────
MODEL_ORDER = [
    "SAW", "WP", "ANFIS-standard",
    "Adaptive ANFIS", "GA-ANFIS-static", "Adaptive GA-ANFIS"
]
COLORS = {
    "SAW":               "#9E9E9E",   # abu
    "WP":                "#EF9A9A",   # merah muda
    "ANFIS-standard":    "#64B5F6",   # biru muda
    "GA-ANFIS-static":   "#CE93D8",   # ungu muda
    "Adaptive ANFIS":    "#66BB6A",   # hijau
    "Adaptive GA-ANFIS": "#1565C0",   # biru tua (model utama)
}
LINESTYLES = {
    "SAW":               (0, (3, 2)),
    "WP":                (0, (3, 2, 1, 2)),
    "ANFIS-standard":    "--",
    "GA-ANFIS-static":   "-.",
    "Adaptive ANFIS":    "-",
    "Adaptive GA-ANFIS": "-",
}
LINEWIDTHS = {
    "SAW": 1.2, "WP": 1.2,
    "ANFIS-standard": 1.4, "GA-ANFIS-static": 1.4,
    "Adaptive ANFIS": 2.0, "Adaptive GA-ANFIS": 2.4,
}
ZORDERS = {
    "SAW": 1, "WP": 1,
    "ANFIS-standard": 2, "GA-ANFIS-static": 2,
    "Adaptive ANFIS": 3, "Adaptive GA-ANFIS": 4,
}

# ── Load dan agregasi data ────────────────────────────────────────────────────
print(f"Membaca trace dari: {TRACE_PATH}")
trace = pd.read_csv(TRACE_PATH)

# Hitung mean ± std per (scenario, time, model)
def agg_trace(df, scenario, metric_col):
    sub = df[df["scenario"] == scenario].copy()
    grp = sub.groupby(["time", "model"])[metric_col].agg(["mean","std"]).reset_index()
    grp["sem"] = grp["std"] / np.sqrt(sub.groupby(["time","model"])[metric_col].count().values.clip(1))
    return grp

def plot_metric(ax, grp, metric_label, models=None,
                shift_time=None, ylabel="", title="",
                highlight_recovery=False, invert=False):
    """Plot satu panel metrik."""
    if models is None:
        models = MODEL_ORDER
    for m in models:
        d = grp[grp["model"] == m].sort_values("time")
        if d.empty:
            continue
        t = d["time"].values
        y = d["mean"].values
        sem = d["sem"].values
        lw = LINEWIDTHS.get(m, 1.5)
        ls = LINESTYLES.get(m, "-")
        color = COLORS.get(m, "black")
        z = ZORDERS.get(m, 2)
        ax.plot(t, y, color=color, lw=lw, ls=ls, zorder=z, label=m)
        ax.fill_between(t, y - sem, y + sem, color=color, alpha=0.10, zorder=z-1)

    if shift_time is not None:
        ax.axvline(shift_time, color="#B71C1C", lw=1.2, ls=":", zorder=5)
        ax.text(shift_time + 0.15, ax.get_ylim()[1] * 0.97,
                "shift", color="#B71C1C", fontsize=7, va="top")

    if highlight_recovery:
        # Arsir area recovery
        ax.axvspan(shift_time, shift_time + 5, color="#FFF9C4", alpha=0.35, zorder=0)
        ax.text(shift_time + 2.3, ax.get_ylim()[1] * 0.55,
                "recovery\nzone", color="#827717", fontsize=6.5,
                ha="center", va="center", style="italic")

    ax.set_xlabel("Periode (t)", fontsize=9)
    ax.set_ylabel(ylabel, fontsize=9)
    ax.set_title(title, fontsize=10, fontweight="bold")
    ax.tick_params(labelsize=8)
    ax.grid(axis="y", lw=0.4, alpha=0.5)
    ax.spines[["top","right"]].set_visible(False)

# ── FIGURE 1: NRMSE sudden_shift ─────────────────────────────────────────────
grp_ss_nrmse = agg_trace(trace, "sudden_shift", "nrmse")

fig1, ax1 = plt.subplots(figsize=(7.5, 4.2))
plot_metric(ax1, grp_ss_nrmse, "nrmse",
            shift_time=10,
            ylabel="NRMSE (lebih rendah = lebih baik)",
            title="S2 — Sudden Shift: NRMSE per Periode (mean ± SEM, 10 replikasi)",
            highlight_recovery=True)

# Annotasi recovery
ax1.annotate("Recovery\nt=15", xy=(15, 0.010), xytext=(13.5, 0.050),
             arrowprops=dict(arrowstyle="->", color="#1565C0", lw=1.2),
             color="#1565C0", fontsize=7.5)

handles = [mpatches.Patch(color=COLORS[m], label=m) for m in MODEL_ORDER if m in COLORS]
ax1.legend(handles=handles, fontsize=7, loc="upper left",
           framealpha=0.85, edgecolor="#ccc", ncol=2)
fig1.tight_layout()
fig1.savefig(os.path.join(OUT_DIR, "fig1_sudden_shift_nrmse.png"), dpi=200, bbox_inches="tight")
fig1.savefig(os.path.join(OUT_DIR, "fig1_sudden_shift_nrmse.pdf"), bbox_inches="tight")
plt.close(fig1)
print("✓ Fig 1 selesai: fig1_sudden_shift_nrmse")

# ── FIGURE 2: NDCG@k gradual_drift ───────────────────────────────────────────
grp_gd_ndcg = agg_trace(trace, "gradual_drift", "ndcg_at_k")

fig2, ax2 = plt.subplots(figsize=(7.5, 4.2))
plot_metric(ax2, grp_gd_ndcg, "ndcg_at_k",
            ylabel="NDCG@20 (lebih tinggi = lebih baik)",
            title="S1 — Gradual Drift: NDCG@20 per Periode (mean ± SEM, 10 replikasi)")

# Zoom Y-axis agar perbedaan terlihat
ax2.set_ylim(0.975, 1.001)
handles = [mpatches.Patch(color=COLORS[m], label=m) for m in MODEL_ORDER if m in COLORS]
ax2.legend(handles=handles, fontsize=7, loc="lower left",
           framealpha=0.85, edgecolor="#ccc", ncol=2)
fig2.tight_layout()
fig2.savefig(os.path.join(OUT_DIR, "fig2_gradual_drift_ndcg.png"), dpi=200, bbox_inches="tight")
fig2.savefig(os.path.join(OUT_DIR, "fig2_gradual_drift_ndcg.pdf"), bbox_inches="tight")
plt.close(fig2)
print("✓ Fig 2 selesai: fig2_gradual_drift_ndcg")

# ── FIGURE 3: Spearman nonlinear_noise ───────────────────────────────────────
grp_nl_sp = agg_trace(trace, "nonlinear_noise", "spearman")

fig3, ax3 = plt.subplots(figsize=(7.5, 4.2))
plot_metric(ax3, grp_nl_sp, "spearman",
            ylabel="Spearman ρ (lebih tinggi = lebih baik)",
            title="S3 — Nonlinear+Noise: Spearman per Periode (mean ± SEM, 10 replikasi)")

ax3.set_ylim(0.60, 1.005)
# Annotasi gap SAW vs ANFIS
ax3.annotate("Gap SAW vs\nANFIS methods",
             xy=(19, 0.862), xytext=(15.5, 0.75),
             arrowprops=dict(arrowstyle="->", color="#555", lw=1.0),
             color="#555", fontsize=7)
handles = [mpatches.Patch(color=COLORS[m], label=m) for m in MODEL_ORDER if m in COLORS]
ax3.legend(handles=handles, fontsize=7, loc="lower left",
           framealpha=0.85, edgecolor="#ccc", ncol=2)
fig3.tight_layout()
fig3.savefig(os.path.join(OUT_DIR, "fig3_nonlinear_spearman.png"), dpi=200, bbox_inches="tight")
fig3.savefig(os.path.join(OUT_DIR, "fig3_nonlinear_spearman.pdf"), bbox_inches="tight")
plt.close(fig3)
print("✓ Fig 3 selesai: fig3_nonlinear_spearman")

# ── FIGURE 4: Panel 2×2 NRMSE semua skenario ─────────────────────────────────
SCENARIO_LABELS = {
    "stationary":    "S0 — Stationary",
    "gradual_drift": "S1 — Gradual Drift",
    "sudden_shift":  "S2 — Sudden Shift",
    "nonlinear_noise": "S3 — Nonlinear+Noise",
}
SHIFT_TIMES = {
    "sudden_shift": 10
}

fig4, axes = plt.subplots(2, 2, figsize=(12, 8), sharey=False)
axes_flat = axes.flatten()
for i, sc in enumerate(["stationary","gradual_drift","sudden_shift","nonlinear_noise"]):
    grp = agg_trace(trace, sc, "nrmse")
    ax = axes_flat[i]
    plot_metric(ax, grp, "nrmse",
                shift_time=SHIFT_TIMES.get(sc),
                highlight_recovery=(sc == "sudden_shift"),
                ylabel="NRMSE" if i % 2 == 0 else "",
                title=SCENARIO_LABELS[sc])
    ax.set_xlabel("Periode (t)" if i >= 2 else "")

# Legend terpusat di bawah
handles = [plt.Line2D([0],[0], color=COLORS[m], lw=LINEWIDTHS[m],
                      ls=LINESTYLES[m] if isinstance(LINESTYLES[m], str) else "--",
                      label=m)
           for m in MODEL_ORDER]
fig4.legend(handles=handles, loc="lower center", ncol=3,
            fontsize=8, framealpha=0.9, edgecolor="#ccc",
            bbox_to_anchor=(0.5, -0.04))
fig4.suptitle("NRMSE per Periode — Semua Skenario (mean ± SEM, 10 replikasi)",
              fontsize=12, fontweight="bold", y=1.01)
fig4.tight_layout()
fig4.savefig(os.path.join(OUT_DIR, "fig4_all_scenarios_nrmse_panel.png"),
             dpi=200, bbox_inches="tight")
fig4.savefig(os.path.join(OUT_DIR, "fig4_all_scenarios_nrmse_panel.pdf"),
             bbox_inches="tight")
plt.close(fig4)
print("✓ Fig 4 selesai: fig4_all_scenarios_nrmse_panel")

# ── FIGURE 5: NRMSE sudden_shift hanya 4 model utama (versi bersih untuk artikel) ──
CORE_MODELS = ["ANFIS-standard", "GA-ANFIS-static", "Adaptive ANFIS", "Adaptive GA-ANFIS"]
fig5, ax5 = plt.subplots(figsize=(6.5, 3.8))
grp5 = agg_trace(trace, "sudden_shift", "nrmse")
plot_metric(ax5, grp5, "nrmse",
            models=CORE_MODELS,
            shift_time=10,
            ylabel="NRMSE",
            title="S2 — Sudden Shift: Recovery Comparison (ANFIS variants)",
            highlight_recovery=True)
ax5.set_ylim(-0.002, 0.105)
ax5.annotate("Recovery\nt=15", xy=(15, 0.008), xytext=(12.5, 0.045),
             arrowprops=dict(arrowstyle="->", color="#1565C0", lw=1.2),
             color="#1565C0", fontsize=8)
handles5 = [mpatches.Patch(color=COLORS[m], label=m) for m in CORE_MODELS]
ax5.legend(handles=handles5, fontsize=8, loc="upper right",
           framealpha=0.88, edgecolor="#ccc")
fig5.tight_layout()
fig5.savefig(os.path.join(OUT_DIR, "fig5_sudden_shift_recovery_clean.png"),
             dpi=200, bbox_inches="tight")
fig5.savefig(os.path.join(OUT_DIR, "fig5_sudden_shift_recovery_clean.pdf"),
             bbox_inches="tight")
plt.close(fig5)
print("✓ Fig 5 selesai: fig5_sudden_shift_recovery_clean")

# ── FIGURE 6: Rank stability semua skenario ───────────────────────────────────
fig6, axes6 = plt.subplots(1, 4, figsize=(14, 3.8), sharey=True)
for i, sc in enumerate(["stationary","gradual_drift","sudden_shift","nonlinear_noise"]):
    grp6 = agg_trace(trace, sc, "rank_stability")
    ax6 = axes6[i]
    plot_metric(ax6, grp6, "rank_stability",
                shift_time=SHIFT_TIMES.get(sc),
                ylabel="Rank Stability (Spearman)" if i == 0 else "",
                title=SCENARIO_LABELS[sc])
axes6[0].set_ylim(0.75, 1.01)
handles6 = [mpatches.Patch(color=COLORS[m], label=m) for m in MODEL_ORDER]
fig6.legend(handles=handles6, loc="lower center", ncol=3, fontsize=7.5,
            framealpha=0.9, edgecolor="#ccc", bbox_to_anchor=(0.5, -0.12))
fig6.suptitle("Rank Stability per Periode (mean ± SEM, 10 replikasi)",
              fontsize=11, fontweight="bold")
fig6.tight_layout()
fig6.savefig(os.path.join(OUT_DIR, "fig6_rank_stability_panel.png"),
             dpi=200, bbox_inches="tight")
fig6.savefig(os.path.join(OUT_DIR, "fig6_rank_stability_panel.pdf"),
             bbox_inches="tight")
plt.close(fig6)
print("✓ Fig 6 selesai: fig6_rank_stability_panel")

print(f"\n{'='*55}")
print(f"Semua figure tersimpan di: {OUT_DIR}")
print(f"Total file: {len(os.listdir(OUT_DIR))}")
for fn in sorted(os.listdir(OUT_DIR)):
    fpath = os.path.join(OUT_DIR, fn)
    print(f"  {fn:45s}  {os.path.getsize(fpath)//1024:>5} KB")
