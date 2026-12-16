"""x9_per_marker_site -- POST-HOC descriptive decomposition of x9's site gap by marker.

NOT pre-registered. x9's pre-registration (review/x9_composition_and_site_prereg.md) fixed
the arm-level verdicts and they are already returned; nothing here can change them, and no
threshold or verdict is attached to any number below. This file answers one descriptive
question the draft wants: is arm S's +0.3126 carried by a handful of markers or spread
across the panel? A gap carried by three markers and a gap carried by all 107 are the same
number and very different results.

The estimator is x9_pool.py's, unchanged: per-marker r pooled across the six donor draws
through Fisher z BEFORE correlating. The guards are x9_pool.py's, unchanged: marker count,
marker order, and each draw reproducing its own recorded gap from its per-marker r. It
additionally asserts that the pooled gap it recomputes equals the gap x9_pool.py already
reported for that arm, so this file cannot quietly disagree with the frozen read.

Leave-one-marker-out influence is a jackknife over MARKERS and says nothing about donor
sampling -- the donor-level statement remains x7's +0.130 [+0.046, +0.229], `underpowered`.

Usage:
  python x9_per_marker_site.py --x9dir /kaggle/input/notebooks/g112211/x9-composition-and-site \
                               --outdir /kaggle/working
"""
import argparse, hashlib, json, os, sys
import numpy as np
from scipy.stats import spearmanr

SEEDS = [0, 1, 2, 3, 4, 5]
ARMS_R = ["r_y1_covid", "r_y2_covid", "r_test"]
N_MARKERS = 107
CLIP = 0.999999
# The frozen arm-level reads this file must reproduce (review/x9_verdict_20261215.md,
# produced by steps/x9_pool.py on Kaggle g112211/x9-pool v1).
FROZEN_GAP = {"S": 0.3126, "K": 0.1433, "C": 0.0874}
GAP_TOL = 5e-4


def log(m): print(m, flush=True)


def sp(x, y): return float(spearmanr(x, y).statistic)


def fisher_pool(stack):
    return np.tanh(np.arctanh(np.clip(stack, -CLIP, CLIP)).mean(axis=0))


def trio(p):
    y = sp(p["r_y1_covid"], p["r_y2_covid"])
    t = sp(p["r_y1_covid"], p["r_test"])
    return y, t, y - t


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest(), os.path.getsize(path)


def load_arm(arm, x9dir):
    """Returns (names, stacks, per_draw_recorded_gap, provenance) or raises."""
    per, names0, prov = {}, None, []
    for s in SEEDS:
        path = os.path.join(x9dir, f"x9_{arm}_seed{s}.json")
        digest, nbytes = sha256(path)
        prov.append({"file": os.path.basename(path), "sha256": digest, "bytes": nbytes})
        with open(path) as fh:
            d = json.load(fh)
        rows = d["results"]["matched"]
        if len(rows) != N_MARKERS:
            raise SystemExit(f"FAIL: arm {arm} seed {s} has {len(rows)} markers, "
                             f"expected {N_MARKERS}. Nothing is reported.")
        names = [r["marker"] for r in rows]
        if names0 is None:
            names0 = names
        elif names != names0:
            raise SystemExit(f"FAIL: marker order differs in arm {arm} seed {s}. "
                             f"Nothing is reported.")
        per[s] = ({k: np.array([r[k] for r in rows], float) for k in ARMS_R},
                  float(d["controls"]["gap"]))
    # guard: each draw's per-marker r reproduces that draw's own recorded gap
    recon = [abs(trio(per[s][0])[2] - per[s][1]) for s in SEEDS]
    log(f"  guard: {N_MARKERS} markers, identical order across {len(SEEDS)} draws")
    log(f"  guard: per-marker extract reproduces each draw's recorded gap, "
        f"max delta {max(recon):.2e}")
    if max(recon) > 1e-6:
        raise SystemExit(f"FAIL: transcription guard, arm {arm}. Nothing is reported.")
    stacks = {k: np.vstack([per[s][0][k] for s in SEEDS]) for k in ARMS_R}
    return names0, stacks, [per[s][1] for s in SEEDS], prov


def read_arm(arm, x9dir, out):
    log("=" * 78)
    log(f"ARM {arm} -- per-marker decomposition")
    log("=" * 78)
    names, stacks, per_draw, prov = load_arm(arm, x9dir)
    pooled = {k: fisher_pool(stacks[k]) for k in ARMS_R}
    yard, test, gap = trio(pooled)
    log(f"  POOLED_YARDSTICK {yard:+.4f}  POOLED_TEST {test:+.4f}  POOLED_GAP {gap:+.4f}")
    frozen = FROZEN_GAP.get(arm)
    if frozen is not None:
        delta = abs(gap - frozen)
        log(f"  guard: reproduces the frozen arm-{arm} gap {frozen:+.4f}, delta {delta:.2e}")
        if delta > GAP_TOL:
            raise SystemExit(f"FAIL: arm {arm} gap {gap:+.6f} disagrees with the frozen "
                             f"read {frozen:+.4f}. Nothing is reported.")

    # Leave-one-marker-out jackknife on the pooled gap. influence_i = gap_all - gap_without_i
    # Positive influence => dropping that marker SHRINKS the gap => it carries gap.
    keep = np.ones(N_MARKERS, bool)
    infl = np.empty(N_MARKERS)
    for i in range(N_MARKERS):
        keep[i] = False
        infl[i] = gap - trio({k: pooled[k][keep] for k in ARMS_R})[2]
        keep[i] = True

    d_within = pooled["r_y2_covid"] - pooled["r_y1_covid"]   # donor swap, same site
    d_site = pooled["r_test"] - pooled["r_y1_covid"]          # site swap

    order = np.argsort(-infl)
    top = order[:10]
    log("")
    log(f"  spread of the gap across markers:")
    log(f"    influence  min {infl.min():+.5f}  max {infl.max():+.5f}  "
        f"sum {infl.sum():+.5f}")
    log(f"    top-1 marker accounts for {infl.max() / gap * 100:.1f}% of the gap; "
        f"top-10 for {infl[top].sum() / gap * 100:.1f}%")
    log(f"    markers with positive influence: {int((infl > 0).sum())} / {N_MARKERS}")
    log(f"  per-marker shift in readability r (pooled over draws):")
    log(f"    donor swap, same site : mean {d_within.mean():+.4f}  "
        f"median {np.median(d_within):+.4f}  mean|.| {np.abs(d_within).mean():.4f}")
    log(f"    site swap            : mean {d_site.mean():+.4f}  "
        f"median {np.median(d_site):+.4f}  mean|.| {np.abs(d_site).mean():.4f}")
    log(f"  top 10 by influence: " + ", ".join(f"{names[i]}({infl[i]:+.4f})" for i in top))

    rows = []
    for i in range(N_MARKERS):
        rows.append([names[i],
                     f"{pooled['r_y1_covid'][i]:.6f}", f"{pooled['r_y2_covid'][i]:.6f}",
                     f"{pooled['r_test'][i]:.6f}",
                     f"{d_within[i]:+.6f}", f"{d_site[i]:+.6f}", f"{infl[i]:+.6f}"])
    out[arm] = {"pooled_gap": gap, "pooled_yardstick": yard, "pooled_test": test,
                "per_draw_recorded_gaps": per_draw, "provenance": prov,
                "influence_max": float(infl.max()), "influence_min": float(infl.min()),
                "n_positive_influence": int((infl > 0).sum()),
                "top10_fraction_of_gap": float(infl[top].sum() / gap),
                "mean_abs_shift_within_site": float(np.abs(d_within).mean()),
                "mean_abs_shift_site": float(np.abs(d_site).mean()),
                "rows": rows}
    return out[arm]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--x9dir", required=True)
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--arms", default="S,K")
    a = ap.parse_args()
    out = {"note": "POST-HOC, not pre-registered. Descriptive only, no verdict attached.",
           "estimator": "x9_pool.py Fisher-z pooling across six donor draws, unchanged",
           "seeds": SEEDS}
    arms = [x.strip() for x in a.arms.split(",") if x.strip()]
    for arm in arms:
        read_arm(arm, a.x9dir, out)

    # The TSV the repo freezes. Printed between markers so it can be lifted from the log.
    for arm in arms:
        log("")
        log(f"###TSV_BEGIN {arm}###")
        log("marker\tr_y1_covid\tr_y2_covid\tr_test\td_within_site\td_site\tinfluence_on_gap")
        for r in out[arm]["rows"]:
            log("\t".join(r))
        log(f"###TSV_END {arm}###")
        log(f"###PROV {arm}### " + json.dumps(out[arm]["provenance"], separators=(",", ":")))
        log(f"###GAP {arm}### " + json.dumps(
            {k: out[arm][k] for k in ("pooled_gap", "pooled_yardstick", "pooled_test",
                                      "influence_max", "n_positive_influence",
                                      "top10_fraction_of_gap",
                                      "mean_abs_shift_within_site",
                                      "mean_abs_shift_site")}, separators=(",", ":")))

    with open(os.path.join(a.outdir, "x9_per_marker_site.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    log("")
    log("wrote x9_per_marker_site.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
