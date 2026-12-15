"""x8: pool x7's six draws per marker, then correlate. No GPU, no training, no refit.

x7 returned `underpowered`: mean(gap) +0.130, SD 0.124, bootstrap CI [+0.046, +0.229] over
six donor draws. Equalising query cell counts did not shrink that SD (0.124 vs x6b's
0.123), so the variance lives in the donor draw, not in the cell counts. Averaging six
noisy Spearmans is the worst available use of the data; averaging each marker's r across
the six draws and correlating afterwards attacks the noise where it is.

Every reading rule was fixed in review/x8_pooled_marker_prereg.md BEFORE this ran. The
marker-level bootstrap CI computed here bounds MARKER sampling only. It says nothing about
DONOR sampling and is not a replacement for x7's donor-level CI.

Usage:
  python x8_pooled_marker.py --x7dir /kaggle/input/notebooks/g112211/x7-state-transfer-cellmatched \
                             --outdir /kaggle/working
"""
import argparse
import json
import os
import sys

import numpy as np
from scipy.stats import spearmanr

SEEDS = [0, 1, 2, 3, 4, 5]          # the six independent draws
PROBE = "0b"                        # the repeat; determinism check only, never pooled
ARMS = ["r_y1_covid", "r_y2_covid", "r_state_healthy"]
N_MARKERS = 107
BOOT_N = 10000
BOOT_SEED = 20261215
X5_GAP = 0.206
X7_MEAN_GAP = 0.130
X7_SD_GAP = 0.1244
CLIP = 0.999999


def log(m):
    print(m, flush=True)


def load(x7dir, tag):
    p = os.path.join(x7dir, f"x7_state_seed{tag}.json")
    with open(p) as fh:
        d = json.load(fh)
    rows = d["results"]["matched"]
    if len(rows) != N_MARKERS:
        sys.exit(f"FAIL: seed {tag} has {len(rows)} markers, expected {N_MARKERS}")
    return d, rows


def arms_of(rows):
    return {a: np.array([r[a] for r in rows], dtype=float) for a in ARMS}


def sp(a, b):
    return float(spearmanr(a, b).statistic)


def gap_of(d):
    return sp(d["r_y1_covid"], d["r_y2_covid"]) - sp(d["r_y1_covid"], d["r_state_healthy"])


def fisher_pool(stack):
    """stack: (n_draws, n_markers) -> (n_markers,) pooled through Fisher z."""
    z = np.arctanh(np.clip(stack, -CLIP, CLIP))
    return np.tanh(z.mean(axis=0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--x7dir", required=True)
    ap.add_argument("--outdir", default="/kaggle/working")
    a = ap.parse_args()

    out = {"prereg": "review/x8_pooled_marker_prereg.md", "seeds": SEEDS,
           "x5_gap": X5_GAP, "x7": {"mean_gap": X7_MEAN_GAP, "sd_gap": X7_SD_GAP},
           "guard": {}, "results": {}}

    # ---------------- GUARD (first; a failure stops everything) ----------------
    log("=" * 78)
    log("GUARD")
    log("=" * 78)
    per_draw, names0 = {}, None
    for tag in SEEDS + [PROBE]:
        d, rows = load(a.x7dir, tag)
        names = [r["marker"] for r in rows]
        if names0 is None:
            names0 = names
        elif names != names0:
            sys.exit(f"FAIL: marker order differs in seed {tag}")
        per_draw[tag] = {"arms": arms_of(rows), "controls": d["controls"]}
    log(f"  marker list: {N_MARKERS} markers, identical order in all "
        f"{len(SEEDS) + 1} files")

    worst = 0.0
    for arm in ARMS:
        worst = max(worst, float(np.max(np.abs(
            per_draw[0]["arms"][arm] - per_draw[PROBE]["arms"][arm]))))
    out["guard"]["determinism_max_abs_diff"] = worst
    log(f"  determinism (seed 0 vs its repeat): max |delta r| = {worst:.3e}")
    if worst > 1e-9:
        log("  FAIL: x7 was not deterministic despite scvi.settings.seed. Every x7 number "
            "is softer than x7 reported. Stopping, per the pre-registration.")
        with open(os.path.join(a.outdir, "x8_pooled.json"), "w") as fh:
            json.dump(out, fh, indent=2)
        return 2
    log("  -> deterministic to 1e-9")

    recon = []
    for tag in SEEDS:
        c = per_draw[tag]["controls"]
        g_json = float(c["gap"])
        g_calc = gap_of(per_draw[tag]["arms"])
        recon.append(abs(g_calc - g_json))
        log(f"  seed {tag}: gap from per-marker r = {g_calc:+.10f}  vs run's own controls "
            f"{g_json:+.10f}  delta {abs(g_calc - g_json):.2e}")
    out["guard"]["max_transcription_delta"] = float(max(recon))
    if max(recon) > 1e-6:
        log("  FAIL: per-marker extract does not reproduce the runs' own gaps. Nothing is "
            "reported.")
        with open(os.path.join(a.outdir, "x8_pooled.json"), "w") as fh:
            json.dump(out, fh, indent=2)
        return 2
    log("  -> transcription guard passed (all deltas < 1e-6)")

    # ---------------- the estimator ----------------
    stacks = {arm: np.vstack([per_draw[s]["arms"][arm] for s in SEEDS]) for arm in ARMS}
    pooled = {arm: fisher_pool(stacks[arm]) for arm in ARMS}
    plain = {arm: stacks[arm].mean(axis=0) for arm in ARMS}

    def trio(p):
        y = sp(p["r_y1_covid"], p["r_y2_covid"])
        s = sp(p["r_y1_covid"], p["r_state_healthy"])
        return y, s, y - s

    yard, state, gap = trio(pooled)
    yard_p, state_p, gap_p = trio(plain)
    out["results"]["pooled_fisher"] = {"yardstick": yard, "state": state, "gap": gap}
    out["results"]["pooled_arithmetic"] = {"yardstick": yard_p, "state": state_p,
                                           "gap": gap_p}
    log("")
    log("=" * 78)
    log("POOLED ESTIMATOR (Fisher z across the six draws, then Spearman)")
    log("=" * 78)
    log(f"  POOLED_YARDSTICK = {yard:+.4f}")
    log(f"  POOLED_STATE     = {state:+.4f}")
    log(f"  POOLED_GAP       = {gap:+.4f}")
    log(f"  sensitivity, plain arithmetic mean instead of Fisher z: gap {gap_p:+.4f} "
        f"(delta {gap_p - gap:+.4f})")

    # ---------------- PRIMARY: marker-level bootstrap ----------------
    rng = np.random.default_rng(BOOT_SEED)
    idx = np.arange(N_MARKERS)
    boots = np.empty(BOOT_N)
    for i in range(BOOT_N):
        take = rng.choice(idx, size=N_MARKERS, replace=True)
        b = {arm: pooled[arm][take] for arm in ARMS}
        boots[i] = trio(b)[2]
    lo, hi = float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))
    if hi < 0.05:
        verdict = "state_does_not_account"
    elif lo > 0.10:
        verdict = "state_substantial"
    else:
        verdict = "inconclusive_after_pooling"
    out["results"]["primary"] = {"gap": gap, "ci_lo": lo, "ci_hi": hi,
                                 "n_boot": BOOT_N, "verdict": verdict,
                                 "scope": "marker sampling only; NOT donor sampling"}
    log("")
    log("PRE-REGISTERED PRIMARY -- marker-level bootstrap on POOLED_GAP")
    log(f"   POOLED_GAP {gap:+.4f}   95% CI [{lo:+.4f}, {hi:+.4f}]   "
        f"({BOOT_N} resamples of the {N_MARKERS} markers)")
    log("   CI below 0.05 -> state does not account for x5's gap")
    log("   CI above 0.10 -> state is a substantial component; x5 downgrades")
    log("   CI spanning   -> inconclusive even after pooling")
    log(f"   -> {verdict}")
    log("   SCOPE: this CI bounds MARKER sampling only. It says nothing about DONOR "
        "sampling and does not replace x7's donor-level CI [+0.046, +0.229].")

    # ---------------- SECONDARY: leave-one-draw-out jackknife ----------------
    jack = []
    for drop in range(len(SEEDS)):
        keep = [k for k in range(len(SEEDS)) if k != drop]
        pj = {arm: fisher_pool(stacks[arm][keep]) for arm in ARMS}
        jack.append(trio(pj)[2])
    jack = np.array(jack)
    jrange = float(jack.max() - jack.min())
    jsd = float(jack.std(ddof=1))
    fragile = jrange > 0.10
    out["results"]["secondary_jackknife"] = {
        "gaps": [float(x) for x in jack], "range": jrange, "sd": jsd,
        "verdict": "draw_fragile" if fragile else "draw_stable"}
    log("")
    log("PRE-REGISTERED SECONDARY -- leave-one-draw-out jackknife on POOLED_GAP")
    for k, s in enumerate(SEEDS):
        log(f"   drop seed {s}: POOLED_GAP {jack[k]:+.4f}")
    log(f"   range {jrange:.4f}   SD {jsd:.4f}")
    if fragile:
        log("   -> draw_fragile: the pooled estimate moves by more than 0.10 when a single "
            "draw is dropped. The PRIMARY CI is NOT the operative uncertainty here; both "
            "numbers stand side by side and the donor dimension still governs.")
    else:
        log("   -> draw_stable: dropping any single draw moves POOLED_GAP by less than "
            "0.10. This is still not a donor-level CI.")

    # ---------------- TERTIARY: is pooling doing anything? ----------------
    med_sd = {arm: float(np.median(stacks[arm].std(axis=0, ddof=1))) for arm in ARMS}
    ratio = jsd / X7_SD_GAP if X7_SD_GAP else float("nan")
    out["results"]["tertiary"] = {"median_per_marker_sd_across_draws": med_sd,
                                  "jackknife_sd_over_x7_gap_sd": ratio}
    log("")
    log("PRE-REGISTERED TERTIARY -- descriptive, no threshold")
    for arm in ARMS:
        log(f"   {arm}: median per-marker SD across the six draws = {med_sd[arm]:.4f}")
    log(f"   jackknife SD of POOLED_GAP / x7 across-draw gap SD = "
        f"{jsd:.4f} / {X7_SD_GAP:.4f} = {ratio:.3f}")

    log("")
    log(f"DESCRIPTIVE: POOLED_GAP {gap:+.4f} | x7 mean(gap) {X7_MEAN_GAP:+.3f} | "
        f"x5's cross-cohort gap {X5_GAP:+.3f}")

    with open(os.path.join(a.outdir, "x8_pooled.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    log("wrote x8_pooled.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
