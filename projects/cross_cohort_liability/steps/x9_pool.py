"""x9_pool -- the pre-registered read of x9's arms, with x8's pooling estimator. CPU only.

x8 established why this estimator and not the mean of per-draw gaps: per-draw Spearmans
carry donor-draw noise, noise attenuates correlation unequally in the two arms, and the
mean of six noisy gaps is biased low -- it returned `underpowered` twice (x6b, x7). Pooling
each marker's r across draws through Fisher z BEFORE correlating removes about seven
eighths of that spread (x8 tertiary: 0.0180 / 0.1244 = 0.144) and reproduced x5's yardstick
to the fourth decimal from disjoint donor subsets.

Every rule applied here is fixed in review/x9_composition_and_site_prereg.md, pushed before
x9 ran. This script invents no reading. The marker-level bootstrap bounds MARKER sampling
only; it says nothing about DONOR sampling, exactly as in x8, and the jackknife over draws
is the only statement about the draw dimension.

Usage:
  python x9_pool.py --x9dir /kaggle/input/notebooks/g112211/x9-composition-and-site \
                    --outdir /kaggle/working
"""
import argparse, json, os, sys
import numpy as np
from scipy.stats import spearmanr

SEEDS = [0, 1, 2, 3, 4, 5]
ARMS_R = ["r_y1_covid", "r_y2_covid", "r_test"]
N_MARKERS = 107
BOOT_N = 10000
BOOT_SEED = 20261215
CLIP = 0.999999
X5_GAP = 0.206
X8_POOLED_GAP = 0.1799
X8_CI = (0.1131, 0.2672)
X7_SD_GAP = 0.1244

VERDICTS = {
    "C": {"lo": "composition_explains_state_gap", "hi": "state_survives_composition_matching"},
    "S": {"lo": "site_small_as_predicted", "hi": "geometry_manufactures_gap"},
    "K": {"lo": "state_does_not_account_at_this_K", "hi": "state_substantial_at_this_K"},
}


def log(m): print(m, flush=True)


def sp(x, y): return float(spearmanr(x, y).statistic)


def fisher_pool(stack):
    return np.tanh(np.arctanh(np.clip(stack, -CLIP, CLIP)).mean(axis=0))


def trio(p):
    y = sp(p["r_y1_covid"], p["r_y2_covid"])
    t = sp(p["r_y1_covid"], p["r_test"])
    return y, t, y - t


def load(x9dir, suffix):
    with open(os.path.join(x9dir, f"x9{suffix}.json")) as fh:
        d = json.load(fh)
    rows = d["results"]["matched"]
    return d, rows, [r["marker"] for r in rows], \
        {k: np.array([r[k] for r in rows], float) for k in ARMS_R}


def read_arm(arm, x9dir, out, trainer_probe_suffix=None):
    log("=" * 78)
    log(f"ARM {arm}")
    log("=" * 78)
    per, names0 = {}, None
    for s in SEEDS:
        try:
            d, rows, names, arms = load(x9dir, f"_{arm}_seed{s}")
        except FileNotFoundError:
            log(f"  MISSING: x9_{arm}_seed{s}.json -- arm {arm} is not read")
            out[arm] = {"status": "incomplete", "missing_seed": s}
            return
        if len(rows) != N_MARKERS:
            log(f"  FAIL: seed {s} has {len(rows)} markers, expected {N_MARKERS}")
            out[arm] = {"status": "marker_count_mismatch", "n": len(rows)}
            return
        if names0 is None:
            names0 = names
        elif names != names0:
            log(f"  FAIL: marker order differs in seed {s}")
            out[arm] = {"status": "marker_order_mismatch"}
            return
        per[s] = {"arms": arms, "controls": d["controls"], "meta": d}
    log(f"  guard: {N_MARKERS} markers, identical order across {len(SEEDS)} draws")

    recon = []
    for s in SEEDS:
        g_json = float(per[s]["controls"]["gap"])
        g_calc = trio(per[s]["arms"])[2]
        recon.append(abs(g_calc - g_json))
    log(f"  guard: per-marker extract reproduces each run's own gap, max delta "
        f"{max(recon):.2e}")
    if max(recon) > 1e-6:
        log("  FAIL: transcription guard. Nothing is reported for this arm.")
        out[arm] = {"status": "transcription_guard_failed", "max_delta": float(max(recon))}
        return

    if arm == "C":
        comps = [per[s]["meta"]["composition"] for s in SEEDS]
        # Within-draw equality of the per-type counts is asserted inside the GPU
        # script (steps/x9_composition_and_site.py) before training; only one counts
        # dict per draw reaches the JSON, so it cannot be re-checked here. Across
        # draws the quota vector is MEANT to differ (S_D is redrawn each seed).
        # The only thing this file can check is that a composition report exists.
        bad = [s for s, c in zip(SEEDS, comps) if not c or not c.get("per_type_counts")]
        n_cells = [c["n_common"] for c in comps]
        ntypes = [len(c["types_shared"]) for c in comps]
        log(f"  guard: composition matched per draw -- cells/query "
            f"{min(n_cells):,}..{max(n_cells):,}, shared types {min(ntypes)}..{max(ntypes)}")
        out.setdefault("composition_guard", {})["n_common_per_draw"] = n_cells
        out["composition_guard"]["shared_types_per_draw"] = ntypes
        out["composition_guard"]["dropped_fraction_per_draw"] = [
            c["dropped_fraction"] for c in comps]
        if bad:
            log(f"  WARNING: draws {bad} carry no composition report")

    stacks = {k: np.vstack([per[s]["arms"][k] for s in SEEDS]) for k in ARMS_R}
    pooled = {k: fisher_pool(stacks[k]) for k in ARMS_R}
    plain = {k: stacks[k].mean(axis=0) for k in ARMS_R}
    yard, test, gap = trio(pooled)
    _, _, gap_p = trio(plain)
    log("")
    log(f"  POOLED_YARDSTICK = {yard:+.4f}")
    log(f"  POOLED_TEST      = {test:+.4f}")
    log(f"  POOLED_GAP       = {gap:+.4f}   (arithmetic-mean sensitivity {gap_p:+.4f}, "
        f"delta {gap_p - gap:+.4f})")
    log(f"  per-draw gaps: " + ", ".join(
        f"{per[s]['controls']['gap']:+.3f}" for s in SEEDS))

    rng = np.random.default_rng(BOOT_SEED)
    idx = np.arange(N_MARKERS)
    boots = np.empty(BOOT_N)
    for i in range(BOOT_N):
        take = rng.choice(idx, size=N_MARKERS, replace=True)
        boots[i] = trio({k: pooled[k][take] for k in ARMS_R})[2]
    lo, hi = float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))
    if hi < 0.05:
        verdict = VERDICTS[arm]["lo"]
    elif lo > 0.10:
        verdict = VERDICTS[arm]["hi"]
    else:
        verdict = "inconclusive_after_pooling"
    log("")
    log(f"  PRIMARY (marker bootstrap, {BOOT_N} resamples, rng {BOOT_SEED})")
    log(f"    POOLED_GAP {gap:+.4f}   95% CI [{lo:+.4f}, {hi:+.4f}]")
    log(f"    CI < 0.05 -> {VERDICTS[arm]['lo']} | CI > 0.10 -> {VERDICTS[arm]['hi']} | "
        f"spanning -> inconclusive_after_pooling")
    log(f"    -> {verdict}")
    log(f"    SCOPE: marker sampling only. Not a donor-level CI.")

    jack = []
    for drop in range(len(SEEDS)):
        keep = [k for k in range(len(SEEDS)) if k != drop]
        jack.append(trio({k: fisher_pool(stacks[k][keep]) for k in ARMS_R})[2])
    jack = np.array(jack)
    jrange = float(jack.max() - jack.min())
    jsd = float(jack.std(ddof=1))
    log("")
    log(f"  SECONDARY (leave-one-draw-out): " +
        ", ".join(f"drop {s} -> {jack[i]:+.4f}" for i, s in enumerate(SEEDS)))
    log(f"    range {jrange:.4f}  SD {jsd:.4f}  -> "
        f"{'draw_fragile' if jrange > 0.10 else 'draw_stable'}")

    out[arm] = {"status": "read", "pooled_yardstick": yard, "pooled_test": test,
                "pooled_gap": gap, "pooled_gap_arithmetic": gap_p,
                "ci_lo": lo, "ci_hi": hi, "n_boot": BOOT_N, "verdict": verdict,
                "jackknife": {"gaps": [float(x) for x in jack], "range": jrange, "sd": jsd,
                              "verdict": "draw_fragile" if jrange > 0.10 else "draw_stable"},
                "per_draw_gaps": [float(per[s]["controls"]["gap"]) for s in SEEDS],
                "across_draw_sd": float(np.std(
                    [per[s]["controls"]["gap"] for s in SEEDS], ddof=1)),
                "K": per[SEEDS[0]]["meta"]["K"],
                "n_common_query_cells": [per[s]["meta"]["n_common_query_cells"]
                                         for s in SEEDS]}

    if trainer_probe_suffix:
        try:
            dp, rowsp, namesp, armsp = load(x9dir, trainer_probe_suffix)
        except FileNotFoundError:
            log("  TERTIARY: trainer probe file missing; the owed noise probe is still owed")
            return
        if namesp != names0:
            log("  TERTIARY: trainer probe marker order differs; not read")
            return
        g0 = float(per[SEEDS[0]]["controls"]["gap"])
        g0b = float(dp["controls"]["gap"])
        dmax = max(float(np.max(np.abs(armsp[k] - per[SEEDS[0]]["arms"][k])))
                   for k in ARMS_R)
        sd_draw = out[arm]["across_draw_sd"]
        limited = abs(g0 - g0b) > 0.5 * sd_draw if sd_draw == sd_draw else False
        log("")
        log(f"  TERTIARY (trainer noise, identical draws, scvi seed "
            f"{dp.get('trainer_seed')})")
        log(f"    gap {g0:+.4f} vs {g0b:+.4f} -> |delta| {abs(g0 - g0b):.4f}; "
            f"max per-marker |delta r| {dmax:.4f}")
        log(f"    across-draw SD of the arm-{arm} gap = {sd_draw:.4f}")
        log(f"    -> {'TRAINER-LIMITED: both primaries are reported as trainer-limited' if limited else 'trainer noise is small against the draw spread'}")
        out["trainer_probe"] = {"gap_a": g0, "gap_b": g0b, "abs_delta": abs(g0 - g0b),
                                "max_abs_delta_r": dmax, "across_draw_sd": sd_draw,
                                "trainer_limited": bool(limited),
                                "note": "x7's repeat shared the scvi seed and measured "
                                        "determinism; this one changes it and measures "
                                        "run-to-run trainer noise"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--x9dir", required=True)
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--arms", default="C,S,K")
    ap.add_argument("--trainer-probe-seed", type=int, default=777)
    a = ap.parse_args()
    out = {"prereg": "review/x9_composition_and_site_prereg.md", "seeds": SEEDS,
           "x5_gap": X5_GAP, "x8": {"pooled_gap": X8_POOLED_GAP, "ci": list(X8_CI)}}
    for arm in [x.strip() for x in a.arms.split(",") if x.strip()]:
        probe = (f"_C_seed{SEEDS[0]}_trainer{a.trainer_probe_seed}") if arm == "C" else None
        read_arm(arm, a.x9dir, out, trainer_probe_suffix=probe)

    log("")
    log("=" * 78)
    log("WHAT THE ARMS SAY TOGETHER")
    log("=" * 78)
    c, s, k = out.get("C", {}), out.get("S", {}), out.get("K", {})
    ref = k if k.get("status") == "read" else None
    if c.get("status") == "read":
        att = c["pooled_gap"] / X8_POOLED_GAP if X8_POOLED_GAP else float("nan")
        log(f"  arm C (composition held fixed): POOLED_GAP {c['pooled_gap']:+.4f} "
            f"[{c['ci_lo']:+.4f}, {c['ci_hi']:+.4f}] -> {c['verdict']}")
        log(f"    descriptive, no threshold: {att:.2f} of x8's unmatched +{X8_POOLED_GAP:.4f}")
        out["attenuation_vs_x8"] = float(att)
    if s.get("status") == "read":
        cmp_gap = ref["pooled_gap"] if ref else X8_POOLED_GAP
        cmp_src = f"arm K at K={ref['K']}" if ref else "x8 at K=18"
        log(f"  arm S (site swapped, COVID both sides, K={s['K']}): POOLED_GAP "
            f"{s['pooled_gap']:+.4f} [{s['ci_lo']:+.4f}, {s['ci_hi']:+.4f}] -> {s['verdict']}")
        log(f"    read against {cmp_src} = {cmp_gap:+.4f}; ratio "
            f"{s['pooled_gap'] / cmp_gap if cmp_gap else float('nan'):.2f}")
        log("    LIMITATION, stated before the run: arm S varies site AND the local case "
            "mix of that site. Small -> strong. Large -> x8 is void either way, because a "
            "COVID-to-COVID query swap cannot be read as disease state.")
    if k.get("status") == "read":
        log(f"  arm K (state geometry at K={k['K']}, like-for-like for arm S): POOLED_GAP "
            f"{k['pooled_gap']:+.4f} [{k['ci_lo']:+.4f}, {k['ci_hi']:+.4f}] -> {k['verdict']}")
    with open(os.path.join(a.outdir, "x9_pooled.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    log("wrote x9_pooled.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
