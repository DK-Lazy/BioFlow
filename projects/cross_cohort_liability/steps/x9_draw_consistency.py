"""x9_draw_consistency -- is the cross-site per-marker re-ranking SYSTEMATIC or just NOISE?

POST-HOC, not pre-registered, no verdict attached. It cannot change any frozen number and
asserts as much: it recomputes each arm's pooled gap and exits non-zero unless it matches
review/x9_verdict_20261215.md.

WHY THIS EXISTS
---------------
review/x9_per_marker_verdict_20261216.md reports that across the site swap the mean
per-marker shift in readability is ~0 while the mean |shift| is ~3x the within-site
donor-swap null, and reads that as "the site swap RE-RANKS the panel rather than degrading
it". A referee's objection: *pure estimation noise in the per-marker r has exactly that
signature too* -- mean 0, inflated spread. Mean-near-zero rules out uniform attenuation; it
does not rule out noise. What separates a systematic re-ranking from noise is whether the
SAME markers move the SAME way in independent donor draws.

THE TEST
--------
x9 ran six disjoint donor draws per arm. For draw s, take the per-marker shift vectors

    d_site[s]   = r_test[s]  - r_y1_covid[s]      (query swap: for arm S the collection site)
    d_within[s] = r_y2[s]    - r_y1_covid[s]      (donor swap inside the reference site)

and correlate them BETWEEN draws (15 pairs). The draws share no donors, so under the noise
hypothesis the pairwise correlation is 0.

THE CONTROL THAT MAKES IT INTERPRETABLE
---------------------------------------
d_site could agree across draws for a reason that has nothing to do with site: a marker with
a high r_y1 has more room to fall than one near zero, so any shift vector inherits structure
from the readability profile itself. d_within carries that same ceiling/regression structure
but changes no site. So d_within's across-draw consistency is the matched null for
d_site's, and only the EXCESS is site-specific. Both are reported; neither alone is a result.

Reliability of the six-draw mean is Spearman-Brown on the mean pairwise correlation,
R_6 = 6r/(1+5r), reported for both vectors.

Everything here bounds MARKER and DRAW sampling. The donor-level statement remains x7's
+0.130 [+0.046, +0.229], `underpowered`.

Usage:
  python x9_draw_consistency.py --x9dir /kaggle/input/notebooks/g112211/x9-composition-and-site \
                                --outdir /kaggle/working
"""
import argparse, hashlib, itertools, json, os, sys
import numpy as np
from scipy.stats import spearmanr, pearsonr

SEEDS = [0, 1, 2, 3, 4, 5]
ARMS_R = ["r_y1_covid", "r_y2_covid", "r_test"]
N_MARKERS = 107
CLIP = 0.999999
FROZEN_GAP = {"S": 0.3126, "K": 0.1433, "C": 0.0874}
GAP_TOL = 5e-4


def log(m): print(m, flush=True)


def sp(x, y): return float(spearmanr(x, y).statistic)


def pe(x, y): return float(pearsonr(x, y)[0])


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
    recon = [abs(trio(per[s][0])[2] - per[s][1]) for s in SEEDS]
    log(f"  guard: {N_MARKERS} markers, identical order across {len(SEEDS)} draws")
    log(f"  guard: per-marker extract reproduces each draw's recorded gap, "
        f"max delta {max(recon):.2e}")
    if max(recon) > 1e-6:
        raise SystemExit(f"FAIL: transcription guard, arm {arm}. Nothing is reported.")
    return names0, per, prov


def pairwise(vecs, fn):
    return [fn(vecs[a], vecs[b]) for a, b in itertools.combinations(SEEDS, 2)]


def spearman_brown(r, k=len(SEEDS)):
    return k * r / (1.0 + (k - 1) * r) if r > -1.0 / (k - 1) else float("nan")


def read_arm(arm, x9dir, out):
    log("=" * 78)
    log(f"ARM {arm} -- across-draw consistency of the per-marker shift")
    log("=" * 78)
    names, per, prov = load_arm(arm, x9dir)

    stacks = {k: np.vstack([per[s][0][k] for s in SEEDS]) for k in ARMS_R}
    pooled = {k: fisher_pool(stacks[k]) for k in ARMS_R}
    yard, test, gap = trio(pooled)
    frozen = FROZEN_GAP.get(arm)
    log(f"  POOLED_YARDSTICK {yard:+.4f}  POOLED_TEST {test:+.4f}  POOLED_GAP {gap:+.4f}")
    if frozen is not None:
        delta = abs(gap - frozen)
        log(f"  guard: reproduces the frozen arm-{arm} gap {frozen:+.4f}, delta {delta:.2e}")
        if delta > GAP_TOL:
            raise SystemExit(f"FAIL: arm {arm} gap {gap:+.6f} disagrees with the frozen "
                             f"read {frozen:+.4f}. Nothing is reported.")

    d_site = {s: per[s][0]["r_test"] - per[s][0]["r_y1_covid"] for s in SEEDS}
    d_within = {s: per[s][0]["r_y2_covid"] - per[s][0]["r_y1_covid"] for s in SEEDS}

    res = {}
    for name, vecs in (("d_site", d_site), ("d_within_site", d_within)):
        sps, pes = pairwise(vecs, sp), pairwise(vecs, pe)
        r_mean = float(np.mean(sps))
        res[name] = {
            "pairwise_spearman": [round(v, 6) for v in sps],
            "mean_pairwise_spearman": r_mean,
            "min_pairwise_spearman": float(np.min(sps)),
            "max_pairwise_spearman": float(np.max(sps)),
            "n_pairs_positive": int(sum(1 for v in sps if v > 0)),
            "mean_pairwise_pearson": float(np.mean(pes)),
            "spearman_brown_6draw": spearman_brown(r_mean),
            "mean_shift": float(np.mean([vecs[s].mean() for s in SEEDS])),
            "mean_abs_shift": float(np.mean([np.abs(vecs[s]).mean() for s in SEEDS])),
        }
        log("")
        log(f"  {name}: across-draw agreement over {len(sps)} disjoint-donor draw pairs")
        log(f"    pairwise Spearman  mean {r_mean:+.4f}  min {np.min(sps):+.4f}  "
            f"max {np.max(sps):+.4f}  positive {res[name]['n_pairs_positive']}/{len(sps)}")
        log(f"    pairwise Pearson   mean {np.mean(pes):+.4f}")
        log(f"    Spearman-Brown reliability of the 6-draw mean: "
            f"{res[name]['spearman_brown_6draw']:+.4f}")

    excess = res["d_site"]["mean_pairwise_spearman"] - res["d_within_site"]["mean_pairwise_spearman"]
    log("")
    log(f"  EXCESS consistency of d_site over its matched d_within_site null: {excess:+.4f}")
    log(f"    (d_within_site carries the same ceiling/regression structure and changes no site;")
    log(f"     only the excess can be attributed to what the query swap changes.)")

    # does the pooled shift just track the readability profile it is measured against?
    ceil_r = sp(pooled["r_y1_covid"], fisher_pool(np.vstack([d_site[s] for s in SEEDS])))
    log(f"  Spearman(reference readability r_y1, pooled d_site) = {ceil_r:+.4f}  "
        f"(ceiling/regression diagnostic, not a result)")

    rows = []
    for i in range(N_MARKERS):
        rows.append([names[i]]
                    + [f"{d_site[s][i]:+.6f}" for s in SEEDS]
                    + [f"{d_within[s][i]:+.6f}" for s in SEEDS])
    out[arm] = {"pooled_gap": gap, "pooled_yardstick": yard, "pooled_test": test,
                "consistency": res, "excess_consistency": excess,
                "spearman_ry1_vs_pooled_dshift": ceil_r,
                "provenance": prov,
                "rows": rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--x9dir", required=True)
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--arms", default="S,K")
    a = ap.parse_args()
    out = {"note": "POST-HOC, not pre-registered. Descriptive only, no verdict attached.",
           "question": "is the cross-site per-marker re-ranking systematic across "
                       "independent donor draws, or is it estimation noise?",
           "estimator": "x9_pool.py per-marker r, per draw; no pooling before correlating",
           "seeds": SEEDS}
    arms = [x.strip() for x in a.arms.split(",") if x.strip()]
    for arm in arms:
        read_arm(arm, a.x9dir, out)

    for arm in arms:
        log("")
        log(f"###TSV_BEGIN {arm}###")
        log("marker\t" + "\t".join([f"d_site_seed{s}" for s in SEEDS])
            + "\t" + "\t".join([f"d_within_seed{s}" for s in SEEDS]))
        for r in out[arm]["rows"]:
            log("\t".join(r))
        log(f"###TSV_END {arm}###")
        log(f"###PROV {arm}### " + json.dumps(out[arm]["provenance"], separators=(",", ":")))
        log(f"###CONS {arm}### " + json.dumps(
            {"pooled_gap": out[arm]["pooled_gap"],
             "excess_consistency": out[arm]["excess_consistency"],
             "spearman_ry1_vs_pooled_dshift": out[arm]["spearman_ry1_vs_pooled_dshift"],
             "d_site": out[arm]["consistency"]["d_site"],
             "d_within_site": out[arm]["consistency"]["d_within_site"]},
            separators=(",", ":")))

    with open(os.path.join(a.outdir, "x9_draw_consistency.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    log("")
    log("wrote x9_draw_consistency.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
