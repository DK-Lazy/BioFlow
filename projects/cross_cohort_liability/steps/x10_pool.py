"""x10_pool -- the pre-registered read of x10's two site-matched instances. CPU only.

Every rule applied here is fixed in review/x10_site_matched_state_prereg.md, pushed before
any x10 code existed. This script invents no reading. The estimator is x8's: pool each
marker's r across the six draws through Fisher z, correlate once, bootstrap over MARKERS
(10,000 resamples, rng 20261215), jackknife by leaving one draw out. The marker bootstrap
bounds MARKER sampling only -- it is not a donor-level CI, and at K = 9-10 that caveat is
larger than it was at K = 18.

Per instance, on its POOLED_GAP:
  CI entirely below 0.05 -> state_collapses_when_site_held_fixed
  CI entirely above 0.10 -> state_survives_site_matching
  CI spanning either     -> inconclusive_after_pooling

JOINT RULE: a state claim requires BOTH instances to return state_survives_site_matching.
  both collapse                -> state_claim_dead
  one survives, one collapses  -> site_dependent_state_effect
  any inconclusive, none collapsing -> inconclusive_after_pooling, x10 did not decide.
    Do not add seeds to chase it.

Usage:
  python x10_pool.py --x10dir /kaggle/input/notebooks/g112211/x10-site-matched-state \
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
X9_ARM_S_GAP = 0.3126
X9_ARM_K_GAP = 0.1433
X9_ARM_C_GAP = 0.0874

LO_VERDICT = "state_collapses_when_site_held_fixed"
HI_VERDICT = "state_survives_site_matching"


def log(m): print(m, flush=True)


def sp(x, y): return float(spearmanr(x, y).statistic)


def fisher_pool(stack):
    return np.tanh(np.arctanh(np.clip(stack, -CLIP, CLIP)).mean(axis=0))


def trio(p):
    y = sp(p["r_y1_covid"], p["r_y2_covid"])
    t = sp(p["r_y1_covid"], p["r_test"])
    return y, t, y - t


def load(x10dir, suffix):
    with open(os.path.join(x10dir, f"x10{suffix}.json")) as fh:
        d = json.load(fh)
    rows = d["results"]["matched"]
    return d, rows, [r["marker"] for r in rows], \
        {k: np.array([r[k] for r in rows], float) for k in ARMS_R}


def read_instance(site, x10dir, out):
    name = f"M_{site}"
    log("=" * 78)
    log(f"INSTANCE {name}")
    log("=" * 78)
    per, names0 = {}, None
    for s in SEEDS:
        try:
            d, rows, names, arms = load(x10dir, f"_M{site}_seed{s}")
        except FileNotFoundError:
            log(f"  MISSING: x10_M{site}_seed{s}.json -- {name} is not read")
            out[name] = {"status": "incomplete", "missing_seed": s}
            return
        if len(rows) != N_MARKERS:
            log(f"  FAIL: seed {s} has {len(rows)} markers, expected {N_MARKERS}")
            out[name] = {"status": "marker_count_mismatch", "n": len(rows)}
            return
        if names0 is None:
            names0 = names
        elif names != names0:
            log(f"  FAIL: marker order differs in seed {s}")
            out[name] = {"status": "marker_order_mismatch"}
            return
        per[s] = {"arms": arms, "controls": d["controls"], "meta": d}
    log(f"  guard: {N_MARKERS} markers, identical order across {len(SEEDS)} draws")

    # every donor on both sides must sit at this instance's site, in every draw
    offsite = []
    for s in SEEDS:
        for tag, sites in per[s]["meta"]["donor_sites"].items():
            if sites != [site]:
                offsite.append((s, tag, sites))
    log(f"  guard: site containment -- "
        f"{'OK, every subset is single-site' if not offsite else f'FAILED {offsite}'}")
    if offsite:
        out[name] = {"status": "site_containment_failed", "detail": offsite[:5]}
        return

    recon = [abs(trio(per[s]["arms"])[2] - float(per[s]["controls"]["gap"]))
             for s in SEEDS]
    log(f"  guard: per-marker extract reproduces each run's own gap, max delta "
        f"{max(recon):.2e}")
    if max(recon) > 1e-6:
        log("  FAIL: transcription guard. Nothing is reported for this instance.")
        out[name] = {"status": "transcription_guard_failed",
                     "max_delta": float(max(recon))}
        return

    stacks = {k: np.vstack([per[s]["arms"][k] for s in SEEDS]) for k in ARMS_R}
    pooled = {k: fisher_pool(stacks[k]) for k in ARMS_R}
    plain = {k: stacks[k].mean(axis=0) for k in ARMS_R}
    yard, test, gap = trio(pooled)
    _, _, gap_p = trio(plain)
    K = per[SEEDS[0]]["meta"]["K"]
    ncells = [per[s]["meta"]["n_common_query_cells"] for s in SEEDS]
    log("")
    log(f"  K = {K}, query cells per draw {min(ncells):,}..{max(ncells):,}")
    log(f"  POOLED_YARDSTICK = {yard:+.4f}")
    log(f"  POOLED_TEST      = {test:+.4f}")
    log(f"  POOLED_GAP       = {gap:+.4f}   (arithmetic-mean sensitivity {gap_p:+.4f}, "
        f"delta {gap_p - gap:+.4f})")
    log("  per-draw gaps: " + ", ".join(f"{per[s]['controls']['gap']:+.3f}" for s in SEEDS))

    rng = np.random.default_rng(BOOT_SEED)
    idx = np.arange(N_MARKERS)
    boots = np.empty(BOOT_N)
    for i in range(BOOT_N):
        take = rng.choice(idx, size=N_MARKERS, replace=True)
        boots[i] = trio({k: pooled[k][take] for k in ARMS_R})[2]
    lo, hi = float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))
    if hi < 0.05:
        verdict = LO_VERDICT
    elif lo > 0.10:
        verdict = HI_VERDICT
    else:
        verdict = "inconclusive_after_pooling"
    log("")
    log(f"  PRIMARY (marker bootstrap, {BOOT_N} resamples, rng {BOOT_SEED})")
    log(f"    POOLED_GAP {gap:+.4f}   95% CI [{lo:+.4f}, {hi:+.4f}]")
    log(f"    CI < 0.05 -> {LO_VERDICT} | CI > 0.10 -> {HI_VERDICT} | "
        f"spanning -> inconclusive_after_pooling")
    log(f"    -> {verdict}")
    log("    SCOPE: marker sampling only. Not a donor-level CI, and K is 9-10 here.")

    jack = []
    for drop in range(len(SEEDS)):
        keep = [k for k in range(len(SEEDS)) if k != drop]
        jack.append(trio({k: fisher_pool(stacks[k][keep]) for k in ARMS_R})[2])
    jack = np.array(jack)
    jrange = float(jack.max() - jack.min())
    log("")
    log("  SECONDARY (leave-one-draw-out): " +
        ", ".join(f"drop {s} -> {jack[i]:+.4f}" for i, s in enumerate(SEEDS)))
    log(f"    range {jrange:.4f}  SD {float(jack.std(ddof=1)):.4f}  -> "
        f"{'draw_fragile' if jrange > 0.10 else 'draw_stable'}")

    out[name] = {"status": "read", "site": site, "K": K,
                 "pooled_yardstick": yard, "pooled_test": test, "pooled_gap": gap,
                 "pooled_gap_arithmetic": gap_p, "ci_lo": lo, "ci_hi": hi,
                 "n_boot": BOOT_N, "verdict": verdict,
                 "jackknife": {"gaps": [float(x) for x in jack], "range": jrange,
                               "sd": float(jack.std(ddof=1)),
                               "verdict": "draw_fragile" if jrange > 0.10
                                          else "draw_stable"},
                 "per_draw_gaps": [float(per[s]["controls"]["gap"]) for s in SEEDS],
                 "across_draw_sd": float(np.std(
                     [per[s]["controls"]["gap"] for s in SEEDS], ddof=1)),
                 "n_common_query_cells": ncells}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--x10dir", required=True)
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--sites", default="",
                    help="comma separated; default reads the instances x10_summary.json "
                         "says were run")
    a = ap.parse_args()

    sites = [s.strip() for s in a.sites.split(",") if s.strip()]
    if not sites:
        with open(os.path.join(a.x10dir, "x10_summary.json")) as fh:
            summ = json.load(fh)
        sites = [i[2:] if i.startswith("M_") else i for i in summ["instances"]]
        if summ.get("failures"):
            log(f"NOTE: the GPU job recorded failures: {sorted(summ['failures'])}")
    log(f"instances: {', '.join('M_' + s for s in sites)}")

    out = {"prereg": "review/x10_site_matched_state_prereg.md", "seeds": SEEDS,
           "reference_gaps": {"x5_cross_cohort": X5_GAP, "x8_state_K18": X8_POOLED_GAP,
                              "x9_arm_S_site_K10": X9_ARM_S_GAP,
                              "x9_arm_K_state_K10": X9_ARM_K_GAP,
                              "x9_arm_C_state_composition_matched": X9_ARM_C_GAP}}
    for s in sites:
        read_instance(s, a.x10dir, out)

    log("")
    log("=" * 78)
    log("JOINT RULE -- fixed in the pre-registration, applied verbatim")
    log("=" * 78)
    read = {k: v for k, v in out.items()
            if isinstance(v, dict) and v.get("status") == "read"}
    for k, v in read.items():
        log(f"  {k} (K={v['K']}): POOLED_GAP {v['pooled_gap']:+.4f} "
            f"[{v['ci_lo']:+.4f}, {v['ci_hi']:+.4f}] -> {v['verdict']}")
    unread = [k for k in ("M_" + s for s in sites) if k not in read]
    if unread or len(read) < 2:
        joint = "incomplete"
        log(f"  not every instance was read ({unread or 'only one instance'}): the joint "
            f"rule needs both, so x10 is reported INCOMPLETE, not decided.")
    else:
        verds = [v["verdict"] for v in read.values()]
        if all(v == HI_VERDICT for v in verds):
            joint = "state_survives_site_matching_in_both"
            log("  both instances survive -> the state claim stands, worded as "
                "'state and/or cell-type composition, site held fixed' because x10 does "
                "not match composition (see the pre-registration, limitation 2).")
        elif all(v == LO_VERDICT for v in verds):
            joint = "state_claim_dead"
            log("  both instances collapse -> THE STATE CLAIM IS DEAD. Section 5 of the "
                "x9 verdict (site >> state against a ~0 within-site null) is the result "
                "and the paper.")
        elif HI_VERDICT in verds and LO_VERDICT in verds:
            joint = "site_dependent_state_effect"
            log("  one survives, one collapses -> site_dependent_state_effect. That is "
                "not a state claim; it is the x9 conclusion restated.")
        else:
            joint = "inconclusive_after_pooling"
            log("  at least one instance is inconclusive and none collapsed -> x10 did "
                "not decide. DO NOT ADD SEEDS. At these K this cohort cannot answer the "
                "question, and that is the honest report.")
    out["joint_verdict"] = joint

    if len(read) == 2:
        log("")
        log("  descriptive context, no thresholds attached:")
        for k, v in read.items():
            log(f"    {k} {v['pooled_gap']:+.4f} vs x9 arm K (state, site uncontrolled, "
                f"K=10) {X9_ARM_K_GAP:+.4f} -> ratio "
                f"{v['pooled_gap'] / X9_ARM_K_GAP:.2f}; vs x9 arm S (site, state "
                f"controlled) {X9_ARM_S_GAP:+.4f} -> ratio "
                f"{v['pooled_gap'] / X9_ARM_S_GAP:.2f}")

    with open(os.path.join(a.outdir, "x10_pooled.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    log("wrote x10_pooled.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
