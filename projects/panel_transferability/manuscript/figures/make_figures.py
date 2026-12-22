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


def fig5(p1, p3, out):
    """§2.7: the t1/t2 split is not unique, so "the fall is t2" is a fact about a choice.

    Same algebra and same merge as steps/operator_decomposition.py, generalised over the one
    free parameter the decomposition has -- which set's ceiling is used as the shared
    denominator of t1:

        d_norm_site = (r_T - r_B)/d  +  [ (r_T/c_T - r_B/c_B) - (r_T - r_B)/d ]  =  t1 + t2

    with d in {c_B (the paper's), c_T, (c_B+c_T)/2}.  All three are exact; all three land on the
    same t1+t2; only the intermediate t1-alone point and the attribution to t2 move.  Within
    site, t2 is recoverable only as the residual of the pooled normalised shift, because no
    frozen table carries ceiling_S_D; the figure says so.

    The t2-vs-transfer-shift and t2-vs-ceiling-shift scatters that stood here in the first
    version of this panel are deliberately gone: sign(t2) = -sign(c_T - c_B) on every marker
    (r_T > 0 throughout), so their signs are algebraically forced and they evidence nothing.
    """
    m = p3.merge(p1, on="marker", suffixes=("", "_p1"))
    s = m[m.in_primary.astype(str).str.lower().isin(["true", "1", "yes"])].reset_index(drop=True)
    assert len(s) == 106, f"expected p3's 106-marker primary, got {len(s)}"

    rB, rT, cB, cT = s.r_mf_S_B, s.r_mf_T, s.ceiling_S_B, s.ceiling_T
    full_site = rT / cT - rB / cB          # the invariant: the whole normalised site shift
    shift = cT - cB
    dens = [("$c_B$  (the paper's)", cB, "-", "o"),
            ("$c_T$", cT, "--", "s"),
            ("$(c_B{+}c_T)/2$", (cB + cT) / 2, ":", "^")]

    A_raw = rho(s.d_mf_site, s.d_site_totalvi)
    W_raw = rho(s.d_mf_within, s.d_within_site_totalvi)
    A_end = rho(full_site, s.d_site_totalvi)
    W_end = rho(s.d_norm_within, s.d_within_site_totalvi)

    sp = {}
    ident = 0.0
    for name, d, _ls, _mk in dens:
        t1, t2 = (rT - rB) / d, full_site - (rT - rB) / d
        t1w, t2w = s.d_mf_within / d, s.d_norm_within - s.d_mf_within / d
        ident = max(ident, float(np.max(np.abs((t1 + t2) - full_site))))
        sp[name] = {"across_t1_only": rho(t1, s.d_site_totalvi),
                    "across_t2_only": rho(t2, s.d_site_totalvi),
                    "within_t1_only": rho(t1w, s.d_within_site_totalvi),
                    "within_t2_only": rho(t2w, s.d_within_site_totalvi),
                    "spearman_t1_t2": rho(t1, t2),
                    "var_t1": float(t1.var(ddof=1)), "var_t2": float(t2.var(ddof=1))}
    pap = dens[0][0]
    t1p, t2p = (rT - rB) / cB, full_site - (rT - rB) / cB
    v_sum = float(full_site.var(ddof=1))
    sign_n = int((np.sign(t2p) == -np.sign(shift)).sum())
    r_ceil_tr = rho(shift, s.d_site_totalvi)
    r_meanrT = rho(float(rT.mean()) * (1.0 / cT - 1.0 / cB), s.d_site_totalvi)

    fig = plt.figure(figsize=(7.2, 7.0))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.22, 1], hspace=0.60, wspace=0.30,
                          top=0.885, bottom=0.245, left=0.105, right=0.975)

    # ---- three exact splits, both contrasts, one endpoint ------------------
    ax = fig.add_subplot(gs[0, :])
    x = np.array([0, 1, 2])
    ax.axhspan(-0.58, 0, color=MUTED, alpha=0.11, zorder=0, lw=0)
    ax.axhline(0, lw=1.0, color=INK, zorder=1)
    a1s, w1s_ = [], []
    for name, d, ls, mk in dens:
        a1 = rho((rT - rB) / d, s.d_site_totalvi)
        w1 = rho(s.d_mf_within / d, s.d_within_site_totalvi)
        a1s.append(a1)
        w1s_.append(w1)
        ax.plot(x, [A_raw, a1, A_end], ls=ls, marker=mk, color=ACCENT, lw=1.6, ms=5.5,
                zorder=4, label=f"$d$ = {name}")
        ax.plot(x, [W_raw, w1, W_end], ls=ls, marker=mk, color=MUTED, lw=1.6, ms=5.5, zorder=4)
    for y, c in ((A_end, ACCENT), (W_end, MUTED)):
        ax.plot([2], [y], marker="o", ms=13, mfc="none", mec=c, mew=1.6, zorder=5)
    ax.annotate(f"all three splits land here\n({A_end:+.4f} and {W_end:+.4f});\n"
                f"the identity is exact to {ident:.1e}",
                xy=(2, A_end), xytext=(18, 2), textcoords="offset points", fontsize=7.5,
                color=INK, ha="left", va="center", zorder=6,
                arrowprops=dict(arrowstyle="-", color=INK, lw=0.7))
    gl = {"-": "\u25cf", "--": "\u25a0", ":": "\u25b2"}
    ax.text(0.95, 0.92, "$t_1$ alone:   " + "   ".join(
        f"{gl[ls]} {v:+.4f}" for (_n, _d, ls, _m), v in zip(dens, a1s)),
        fontsize=7.5, color=ACCENT, va="center", ha="left")
    ax.text(0.30, 0.31, "$t_1$ alone:   " + "   ".join(
        f"{gl[ls]} {v:+.4f}" for (_n, _d, ls, _m), v in zip(dens, w1s_)),
        fontsize=7.5, color=INK, va="center", ha="left")
    ax.set_xticks(x)
    ax.set_xticklabels(["raw\n(no operator)", "$t_1$ alone\n$(r_T-r_B)/d$",
                        "$t_1+t_2$\nfull normalised shift"])
    ax.set_xlim(-0.3, 2.95)
    ax.set_ylim(-0.58, 1.02)
    ax.set_ylabel(r"$\rho$ with the transfer shift")
    ax.legend(frameon=False, fontsize=7.5, loc="lower left", bbox_to_anchor=(0.0, 0.0),
              handlelength=2.6, labelspacing=0.45)
    ax.text(0.0, 0.80, "across site (the primary)", fontsize=8, color=ACCENT)
    ax.text(2.05, -0.12, "within site (the null)", fontsize=8, color=MUTED)
    ax.text(1.02, -0.40, "the three routes nearly coincide here; what the choice\n"
            "of $d$ changes is how much of the fall is charged to $t_2$",
            fontsize=7, color=WARM, va="center", ha="left")
    ax.set_title("Three equally exact choices of shared denominator $d$ give three different "
                 "$t_1$/$t_2$ splits\nand the same $t_1+t_2$: the split is a choice, not a property "
                 "of the operator", fontsize=9)

    # ---- the two terms are not independent pieces -------------------------
    ax1 = fig.add_subplot(gs[1, 0])
    lim = float(max(np.abs(t1p).max(), np.abs(t2p).max())) * 1.08
    ax1.axhline(0, lw=0.6, color=MUTED, zorder=0)
    ax1.axvline(0, lw=0.6, color=MUTED, zorder=0)
    ax1.plot([-lim, lim], [lim, -lim], lw=0.9, ls="--", color=WARM, zorder=1)
    ax1.annotate("exact cancellation", xy=(-lim * 0.74, lim * 0.74), xytext=(2, 2),
                 textcoords="offset points", fontsize=7, color=WARM, rotation=-45,
                 rotation_mode="anchor", ha="left", va="bottom")
    ax1.scatter(t1p, t2p, s=16, c=ACCENT, alpha=0.75, edgecolors="none", zorder=3)
    ax1.set_xlim(-lim, lim)
    ax1.set_ylim(-lim, lim)
    ax1.set_xlabel("$t_1$  (paper's split, $d=c_B$)")
    ax1.set_ylabel("$t_2$")
    ax1.set_title(f"the two terms mostly cancel:  "
                  f"$\\rho(t_1,t_2)$ = {sp[pap]['spearman_t1_t2']:+.4f}\n"
                  f"var {sp[pap]['var_t1']:.4f} and {sp[pap]['var_t2']:.4f}, "
                  f"against var$(t_1{{+}}t_2)$ = {v_sum:.4f}", fontsize=8.5)

    # ---- what is invariant and what is not --------------------------------
    ax2 = fig.add_subplot(gs[1, 1])
    rows = [("raw", [A_raw], True), ("$t_1+t_2$", [A_end], True),
            ("$t_1$ alone", [sp[n]["across_t1_only"] for n, *_ in dens], False),
            ("$t_2$ alone", [sp[n]["across_t2_only"] for n, *_ in dens], False)]
    ax2.axvline(0, lw=0.6, color=MUTED, zorder=0)
    for yi, (lab, vals, inv) in enumerate(rows):
        y = len(rows) - 1 - yi
        if inv:
            ax2.plot(vals, [y], "o", ms=7, color=ACCENT, zorder=4)
            ax2.annotate(f"{vals[0]:+.4f}", (vals[0], y), xytext=(0, 9),
                         textcoords="offset points", fontsize=7, color=ACCENT, ha="center")
        else:
            ax2.plot([min(vals), max(vals)], [y, y], lw=6, color=WARM, alpha=0.22,
                     solid_capstyle="butt", zorder=2)
            for v, (name, _d, _ls, mk) in zip(vals, dens):
                ax2.plot([v], [y], marker=mk, ms=6, color=WARM, zorder=4,
                         label=name if yi == 2 else None)
            ax2.annotate(f"spread {max(vals) - min(vals):.4f}", (np.mean(vals), y),
                         xytext=(0, 10), textcoords="offset points", fontsize=7,
                         color=WARM, ha="center")
    ax2.set_yticks(range(len(rows)))
    ax2.set_yticklabels([r[0] for r in rows][::-1], fontsize=8)
    ax2.set_ylim(-0.75, len(rows) - 0.25)
    ax2.set_xlim(-1.15, 1.18)
    ax2.set_xlabel(r"$\rho$ with the transfer site shift")
    ax2.legend(frameon=False, fontsize=7, loc="upper left", ncol=1,
               bbox_to_anchor=(0.0, 1.03), title="shared denominator $d$",
               title_fontsize=7, handletextpad=0.4, labelspacing=0.35)
    ax2.set_title("across site: the ends are invariant,\nthe attribution between the terms is not",
                  fontsize=8.5)

    fig.suptitle("The $t_1$/$t_2$ split is not unique, so the fall cannot be attributed to $t_2$",
                 fontsize=10, y=0.985)
    w1s = "/".join(f"{sp[n]['within_t1_only']:+.4f}" for n, *_ in dens)
    w2s = "/".join(f"{sp[n]['within_t2_only']:+.4f}" for n, *_ in dens)
    fig.text(0.5, 0.012,
             f"106 markers of p3's primary; every split exact to {ident:.1e}.  Across-site "
             f"$t_1+t_2$ is {A_end:+.4f} against p3's "
             f"{rho(s.d_norm_site, s.d_site_totalvi):+.4f}\nbecause p3 ratios per draw and averages "
             "(\u00a74.4).  Within site, $t_2$ is the residual of the pooled normalised shift (no "
             "frozen table carries $c_{S_D}$);\n"
             f"there $t_1$ alone moves over the three choices ({w1s}) while $t_2$ alone barely does "
             f"({w2s}).\n"
             f"The $t_2$-against-ceiling-shift display of the first version is withdrawn: $r_T>0$ on "
             f"all 106 markers (min {float(rT.min()):.4f}), so sign$(t_2)=-$sign$(c_T-c_B)$ on "
             f"{sign_n} of {len(s)}\nand that correlation is a sign identity.  "
             f"$\\rho(c_T-c_B,$ transfer$)$ = {r_ceil_tr:+.4f}, and with $r_T$ replaced by its panel "
             f"mean $t_2$ still gives {r_meanrT:+.4f}.",
             fontsize=6.4, color=MUTED, ha="center", va="bottom", linespacing=1.5)

    fig.savefig(os.path.join(HERE, out))
    plt.close(fig)
    return {"fig5_n_markers": int(len(s)), "fig5_identity_max_abs_err": ident,
            "fig5_across_raw": A_raw, "fig5_across_t1_plus_t2": A_end,
            "fig5_across_norm_per_draw": rho(s.d_norm_site, s.d_site_totalvi),
            "fig5_within_raw": W_raw, "fig5_within_t1_plus_t2": W_end,
            "fig5_var_t1_plus_t2_across": v_sum,
            "fig5_splits": {n: sp[n] for n, *_ in dens},
            "fig5_sign_identity_markers": sign_n,
            "fig5_min_r_T": float(rT.min()),
            "fig5_rho_ceiling_shift_vs_transfer": r_ceil_tr,
            "fig5_rho_t2_meanrT_vs_transfer": r_meanrT}


def main():
    p1, p2, p3 = load()
    out = {}
    out.update(fig1(p1, p3, "fig1_model_free_recovers_reranking.png"))
    out.update(fig2(p2, "fig2_normalisation_mean_vs_spread.png"))
    out.update(fig3(p1, p2, "fig3_depth_is_a_site_property.png"))
    out.update(fig4(p1, p3, "fig4_normalisation_moves_both_contrasts.png"))
    out.update(fig5(p1, p3, "fig5_operator_split_is_not_unique.png"))
    with open(os.path.join(HERE, "figure_values.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    for k, v in out.items():
        print(f"  {k} = {v}")


if __name__ == "__main__":
    main()
