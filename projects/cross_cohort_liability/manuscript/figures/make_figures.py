#!/usr/bin/env python3
"""Figures for the cross-cohort transfer-gap calibration paper.

Figure 1 (the ladder) is drawn from the recorded POOLED_GAP values and their
marker-level bootstrap CIs, as they stand in the verdict documents under
projects/cross_cohort_liability/review/. Nothing is recomputed here; the values
are transcribed with their source run named in SOURCES below.

Figure 2 is computed from results/x5_per_marker_107.tsv, the frozen read-only
extract of the x5 run's own output (SHA-256 recorded in that file's header).
The script asserts that the extract still reproduces the two Spearman values the
x5 run wrote into its own controls block, and exits non-zero if it does not.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))
EXTRACT = os.path.join(PROJ, "results", "x5_per_marker_107.tsv")

# label, gap, ci_low, ci_high (None = no marker-level CI recorded), run
LADDER = [
    ("Donor swap, site and state held\n(null: 1 − yardstick 0.9825)", 0.0175, None, None, "x9 arm S yardstick +0.9825"),
    ("State swap, site held\nCambridge (K=9)", -0.0550, -0.1236, 0.0049, "x10 M_Cambridge"),
    ("State swap, site held\nNewcastle (K=10)", 0.1045, 0.0604, 0.1683, "x10 M_Ncl"),
    ("State swap, composition held\n(K=18)", 0.0874, 0.0526, 0.1383, "x9 arm C"),
    ("State swap, nothing held\n(K=10)", 0.1433, 0.0826, 0.2269, "x9 arm K"),
    ("State swap, nothing held\n(K=18)", 0.1799, 0.1131, 0.2672, "x8 pooled"),
    ("Across to a second published\ncohort (K=18)", 0.2056, None, None, "x5"),
    ("Site swap, state held at COVID\n(K=10)", 0.3126, 0.2021, 0.4524, "x9 arm S"),
]

INK = "#1b1b1b"
ACCENT = "#b3412c"
MUTED = "#8a8a8a"


def figure1(path):
    fig, ax = plt.subplots(figsize=(7.6, 5.0))
    ys = list(range(len(LADDER)))[::-1]
    for y, (label, gap, lo, hi, _run) in zip(ys, LADDER):
        colour = ACCENT if gap > 0.25 or gap < 0 else INK
        if lo is not None:
            ax.plot([lo, hi], [y, y], color=colour, lw=2.0, solid_capstyle="round", zorder=2)
        ax.plot([gap], [y], "o", color=colour, ms=7, zorder=3)
        ax.annotate(f"{gap:+.3f}", (gap, y), textcoords="offset points",
                    xytext=(0, 10), ha="center", fontsize=8.5, color=colour)
    ax.axvline(0.0, color=MUTED, lw=0.8, ls=":")
    ax.axvline(0.10, color=MUTED, lw=0.8, ls="--")
    ax.set_yticks(ys)
    ax.set_yticklabels([l for l, *_ in LADDER], fontsize=8.5)
    ax.set_xlabel("transfer gap  (within-reference yardstick $-$ test transfer), Spearman units", fontsize=9)
    ax.set_xlim(-0.2, 0.52)
    ax.set_title("What the transfer-gap estimator answers, by what the query swap changes",
                 fontsize=10.5, loc="left", pad=12)
    ax.text(0.101, len(LADDER) - 0.55, "pre-registered\n0.10 threshold", fontsize=7.5, color=MUTED, va="top")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color="#e6e6e6", lw=0.6)
    ax.set_axisbelow(True)
    fig.text(0.01, 0.015,
             "Bars are 10,000-resample bootstrap CIs over the 107 markers; they bound marker sampling, "
             "not donor sampling.\nTwo rows carry no marker-level CI (see Table 1).", fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def figure2(path):
    rows = [l.rstrip("\n").split("\t") for l in open(EXTRACT) if not l.startswith("#") and l.strip()]
    assert len(rows) == 107, f"expected 107 markers, got {len(rows)}"
    y1 = [float(r[1]) for r in rows]
    y2 = [float(r[2]) for r in rows]
    cross = [float(r[3]) for r in rows]
    rho_within = spearmanr(y1, y2).statistic
    rho_cross = spearmanr(y1, cross).statistic
    # the x5 run's own controls block, quoted in review/x5c_itgam_sensitivity_verdict_20261215.md
    assert abs(rho_within - 0.9528105958188837) < 1e-6, rho_within
    assert abs(rho_cross - 0.7472325084739121) < 1e-6, rho_cross

    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.9), sharex=True, sharey=True)
    for ax, other, rho, title in (
        (axes[0], y2, rho_within, "second disjoint donor set,\nsame cohort"),
        (axes[1], cross, rho_cross, "second published cohort"),
    ):
        ax.plot([-0.05, 0.95], [-0.05, 0.95], color=MUTED, lw=0.8, ls=":")
        ax.plot(y1, other, "o", ms=4, alpha=0.65,
                color=INK if rho > 0.9 else ACCENT, mec="none")
        ax.set_title(f"{title}\n" + r"Spearman $\rho$ = " + f"{rho:.3f}", fontsize=9, loc="left")
        ax.set_xlabel("per-marker readability, reference donor set", fontsize=8.5)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.grid(color="#eeeeee", lw=0.6)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("per-marker readability, query set", fontsize=8.5)
    fig.suptitle("The same estimator, one cohort apart and two cohorts apart (107 markers)",
                 fontsize=10.5, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return rho_within, rho_cross


if __name__ == "__main__":
    f1 = os.path.join(HERE, "fig1_transfer_gap_ladder.png")
    f2 = os.path.join(HERE, "fig2_per_marker_transfer.png")
    figure1(f1)
    rw, rc = figure2(f2)
    print(f"fig1 -> {f1}")
    print(f"fig2 -> {f2}  (rho_within={rw:.6f}, rho_cross={rc:.6f}, both match the x5 controls block)")
