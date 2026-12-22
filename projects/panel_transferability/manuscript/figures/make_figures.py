"""Figures for panel_transferability draft v0.2.

Reads only the frozen per-marker tables in ../../results/ and writes PNG + the numbers each
panel asserts to figure_values.json, so every plotted quantity can be checked against the
verdict documents without re-reading the figure.

Nothing here recomputes a verdict or edits a frozen file.

    python3 make_figures.py
"""

from __future__ import annotations

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.abspath(os.path.join(HERE, "..", "..", "results"))

INK = "#1b1b1b"
ACCENT = "#1f6f8b"
WARM = "#b4532a"
MUTED = "#9aa0a6"

plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 200,
    "font.size": 8.5,
    "axes.edgecolor": INK,
    "axes.labelcolor": INK,
    "text.color": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "savefig.bbox": "tight",
})


def load():
    p1 = pd.read_csv(os.path.join(RES, "p1_model_free_S.tsv"), sep="\t", comment="#")
    p2 = pd.read_csv(os.path.join(RES, "p2_depth.tsv"), sep="\t", comment="#")
    p3 = pd.read_csv(os.path.join(RES, "p3_normalised.tsv"), sep="\t", comment="#")
    return p1, p2, p3


def rho(x, y):
    return float(spearmanr(x, y)[0])


def fig1(p1, p3, out):
    """The p1 primary, beside the null that makes it mean anything."""
    m = p1.merge(p3[["marker", "d_within_site_totalvi"]], on="marker")
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.4), sharey=True)

    r_site = rho(m.d_site_totalvi, m.d_mf_site)
    ax[0].axhline(0, lw=0.6, color=MUTED, zorder=0)
    ax[0].axvline(0, lw=0.6, color=MUTED, zorder=0)
    ax[0].scatter(m.d_site_totalvi, m.d_mf_site, s=16, c=ACCENT, alpha=0.75,
                  edgecolors="none", zorder=3)
    ax[0].set_title(f"across site  —  $\\rho$ = {r_site:+.3f}", fontsize=9)
    ax[0].set_xlabel("transfer (totalVI) per-marker site shift")
    ax[0].set_ylabel("model-free per-marker shift")

    r_null = rho(m.d_within_site_totalvi, m.d_mf_within)
    ax[1].axhline(0, lw=0.6, color=MUTED, zorder=0)
    ax[1].axvline(0, lw=0.6, color=MUTED, zorder=0)
    ax[1].scatter(m.d_within_site_totalvi, m.d_mf_within, s=16, c=MUTED, alpha=0.8,
                  edgecolors="none", zorder=3)
    ax[1].set_title(f"within site, different donors  —  $\\rho$ = {r_null:+.3f}", fontsize=9)
    ax[1].set_xlabel("transfer (totalVI) per-marker within-site shift")

    fig.suptitle("An estimator that never transfers recovers the transfer re-ranking,\n"
                 "and only across sites", fontsize=10, y=1.04)
    fig.savefig(os.path.join(HERE, out))
    plt.close(fig)
    return {"fig1_rho_across": r_site, "fig1_rho_within": r_null, "fig1_n": int(len(m))}


def fig2(p2, out):
    """What normalisation does to the distribution of site shifts."""
    fig, ax = plt.subplots(figsize=(5.4, 3.3))
    bins = np.linspace(-0.45, 0.45, 37)
    ax.hist(p2.d_mf_site, bins=bins, color=ACCENT, alpha=0.55, label="raw", edgecolor="none")
    ax.hist(p2.d_norm_site, bins=bins, color=WARM, alpha=0.55, label="ceiling-normalised",
            edgecolor="none")
    for v, c in ((p2.d_mf_site.mean(), ACCENT), (p2.d_norm_site.mean(), WARM)):
        ax.axvline(v, color=c, lw=1.6, ls="--")
    ax.axvline(0, lw=0.6, color=MUTED, zorder=0)
    ax.set_xlabel("per-marker site shift in readability")
    ax.set_ylabel("markers")
    ax.legend(frameon=False, fontsize=8)
    ax.set_title("Normalisation removes the mean uplift and leaves the spread\n"
                 f"mean {p2.d_mf_site.mean():+.4f} → {p2.d_norm_site.mean():+.4f};  "
                 f"mean |shift| {p2.d_mf_site.abs().mean():+.4f} → {p2.d_norm_site.abs().mean():+.4f}",
                 fontsize=9)
    fig.savefig(os.path.join(HERE, out))
    plt.close(fig)
    return {"fig2_mean_raw": float(p2.d_mf_site.mean()),
            "fig2_mean_norm": float(p2.d_norm_site.mean()),
            "fig2_absmean_raw": float(p2.d_mf_site.abs().mean()),
            "fig2_absmean_norm": float(p2.d_norm_site.abs().mean())}


def fig3(p1, p2, out):
    """Capture depth is a site property: across-site vs within-site ceiling shift.

    The within-site ceiling shift is not in the frozen p2 table (it carries ceiling_S_B and
    ceiling_T only), so the within-site bar is mean_ceiling_shift_S_D_minus_S_B of p3_summary.json,
    reported in the p3 verdict document
    rather than a recomputation. It is labelled as such on the figure.
    """
    within_mean = 0.0158  # p3_summary.json mean_ceiling_shift_S_D_minus_S_B (0.015752); no
    # frozen per-marker table carries ceiling_S_D, so this is not recomputable from them
    across = p2.ceiling_shift
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.2),
                           gridspec_kw={"width_ratios": [1.55, 1]})

    ax[0].axvline(0, lw=0.6, color=MUTED, zorder=0)
    ax[0].hist(across, bins=np.linspace(-0.25, 0.65, 37), color=WARM, alpha=0.8,
               edgecolor="none")
    ax[0].axvline(across.mean(), color=INK, lw=1.6, ls="--")
    ax[0].set_xlabel("per-marker ADT ceiling shift, other site − reference site")
    ax[0].set_ylabel("markers")
    ax[0].set_title(f"{int((across > 0).sum())} of {len(across)} markers captured more deeply\n"
                    f"at the other site;  mean {across.mean():+.4f}", fontsize=9)

    ax[1].bar(["across\nsite", "within site,\ndifferent donors"],
              [across.mean(), within_mean], color=[WARM, MUTED], width=0.6)
    ax[1].set_ylabel("mean ceiling shift")
    ax[1].set_title(f"{across.mean() / within_mean:.0f}× larger across sites", fontsize=9)
    ax[1].text(1, within_mean, "  from p3 summary\n  (no per-marker ceiling_S_D)",
               va="bottom", ha="center", fontsize=6.5, color=MUTED)

    fig.savefig(os.path.join(HERE, out))
    plt.close(fig)
    return {"fig3_mean_across": float(across.mean()),
            "fig3_n_deeper": int((across > 0).sum()),
            "fig3_mean_within_quoted": within_mean}


def fig4(p1, p3, out):
    """The referee diagnostic: normalisation moves both contrasts, not just the depth-laden one.

    If normalisation removed a site-specific depth component, the across-site correlation should
    fall far more than the within-site null, because the ceiling shift is 13x larger across sites
    (fig3). It does not.
    """
    m = p1.merge(p3, on="marker", suffixes=("", "_p3"))
    s = m[m.in_primary == 1]
    vals = {
        "across_un": rho(s.d_mf_site, s.d_site_totalvi),
        "across_norm": rho(s.d_norm_site, s.d_site_totalvi),
        "within_un": rho(s.d_mf_within, s.d_within_site_totalvi),
        "within_norm": rho(s.d_norm_within, s.d_within_site_totalvi),
    }
    d_across = vals["across_norm"] - vals["across_un"]
    d_within = vals["within_norm"] - vals["within_un"]

    rng = np.random.default_rng(20261216)
    idx = np.arange(len(s))
    d = s.reset_index(drop=True)
    diffs = np.empty(10000)
    for b in range(10000):
        k = rng.choice(idx, size=len(idx), replace=True)
        q = d.iloc[k]
        a1 = rho(q.d_norm_site, q.d_site_totalvi) - rho(q.d_mf_site, q.d_site_totalvi)
        a2 = rho(q.d_norm_within, q.d_within_site_totalvi) - rho(q.d_mf_within, q.d_within_site_totalvi)
        diffs[b] = a1 - a2
    lo, hi = np.percentile(diffs, [2.5, 97.5])

    fig, ax = plt.subplots(figsize=(5.8, 3.4))
    x = np.array([0, 1])
    ax.axhline(0, lw=0.6, color=MUTED, zorder=0)
    ax.plot(x, [vals["across_un"], vals["across_norm"]], "-o", color=ACCENT, lw=2,
            ms=6, label="across site (the primary)")
    ax.plot(x, [vals["within_un"], vals["within_norm"]], "-o", color=MUTED, lw=2,
            ms=6, label="within site (the null)")
    ax.annotate(f"{d_across:+.3f}", (1, vals["across_norm"]), xytext=(8, 0),
                textcoords="offset points", va="center", color=ACCENT, fontsize=8.5)
    ax.annotate(f"{d_within:+.3f}", (1, vals["within_norm"]), xytext=(8, 0),
                textcoords="offset points", va="center", color=MUTED, fontsize=8.5)
    ax.set_xticks(x)
    ax.set_xticklabels(["raw", "ceiling-normalised"])
    ax.set_ylabel(r"$\rho$ with the transfer shift")
    ax.set_xlim(-0.25, 1.4)
    ax.legend(frameon=False, fontsize=8, loc="center left")
    ax.set_title("Normalisation moves the no-depth contrast almost as much\n"
                 f"difference of the two changes {d_across - d_within:+.4f}, "
                 f"95% CI [{lo:+.4f}, {hi:+.4f}]", fontsize=9)
    fig.savefig(os.path.join(HERE, out))
    plt.close(fig)
    return {**{f"fig4_{k}": v for k, v in vals.items()},
            "fig4_delta_across": d_across, "fig4_delta_within": d_within,
            "fig4_delta_diff": d_across - d_within,
            "fig4_ci": [float(lo), float(hi)], "fig4_n_markers": int(len(s))}


def main():
    p1, p2, p3 = load()
    out = {}
    out.update(fig1(p1, p3, "fig1_model_free_recovers_reranking.png"))
    out.update(fig2(p2, "fig2_normalisation_mean_vs_spread.png"))
    out.update(fig3(p1, p2, "fig3_depth_is_a_site_property.png"))
    out.update(fig4(p1, p3, "fig4_normalisation_moves_both_contrasts.png"))
    with open(os.path.join(HERE, "figure_values.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    for k, v in out.items():
        print(f"  {k} = {v}")


if __name__ == "__main__":
    main()
