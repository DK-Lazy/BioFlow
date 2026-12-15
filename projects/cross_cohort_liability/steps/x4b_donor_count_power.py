"""
x4b -- how many donors does the yardstick need?

WHY THIS EXISTS
---------------
x4 measured the reproducibility of per-marker RNA-only imputability across two disjoint
halves of the Stephenson cohort, 65 donors a side, and got Spearman(r_1to2, r_2to1) = +0.973.
That is the yardstick: a cross-cohort correlation only means "cohort effect" if it sits
materially below it.

Then the cohort-2 inventory came back. GSE314416 deposits per-cell ADT counts for pools
DB8-DB14 only; pools DB1-DB7 are empty. Those 26 usable files cover **18 donors**, and those
18 are a SUBSET of the 110 donors in the empty pools -- the same people, re-run. So cohort 2
is 18 people, not 110.

That changes the question. The 0.973 yardstick was measured at 65 donors a side. It says
nothing about what the same estimator does with 18. If the per-marker r-vector at 18 donors is
mostly donor-set noise, then a low cross-cohort correlation would be a sample-size artefact
wearing the costume of a cohort effect -- the exact failure this project keeps nearly walking
into.

So: measure the yardstick AS A FUNCTION OF DONOR COUNT, inside Stephenson, where we have 130
donors and can afford to throw most of them away. No new estimator, no new data.

WHAT IT DOES
------------
For each K in --donors-per-half, repeated --replicates times with different seeds:
  draw 2K donors at random from the 130, split them into two disjoint, cell-count-balanced
  halves of K, run x4's arm-B estimator in both directions, and record
  Spearman(r_1to2, r_2to1) over the same 107 markers.

Everything else is pinned to x4: the same marker table, the same crosswalk, the same
max_epochs, the same arm-B RNA-only path. The ONLY thing that varies is how many donors.

HOW TO READ THE RESULT
----------------------
The number that matters is the yardstick at K=18 and its spread across replicates.

  high and tight (say >= 0.9, range < 0.1)
      18 donors is enough. Cohort 2 as deposited can carry the comparison, and a
      cross-cohort value below ~0.9 is a real cohort effect.

  materially below the 65-donor value, or scattered across replicates
      18 donors is NOT enough. Any cross-cohort number computed on those 26 files is
      uninterpretable, because a low value cannot be told apart from donor-set noise.
      Then the honest moves are, in order: go after the 11 GB Zenodo .rds that holds the
      per-cell counts for the other 92 donors, or switch to a fallback cohort. NOT to
      run the comparison anyway and discuss the limitation in a paragraph.

This is pre-registered on purpose. Write down which side of it you are on before you look.
"""
import argparse, json, os, sys, time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

T0 = time.time()
def log(m): print(f"[{time.time()-T0:7.1f}s] {m}", flush=True)

from x2_totalvi_imputability import (read_tsv, col, scan_meta, read_feature_names,
                                     build_marker_table, load_matrices)
from x3_rna_only_imputability import ceiling_full_depth
from x4_donor_split_reproducibility import fit_predict_armB


def equal_size_donor_split(donors, counts, rng, K):
    """x4's greedy cell-count balancing, with the halves pinned to exactly K donors each.

    x4's `balanced_donor_split` assigns each donor (largest cell count first) to whichever
    side is currently lighter in CELLS. It makes no promise about how many donors land on
    each side -- at 130 donors it happened to come out 65/65, but at K=18 it does not, and
    the run died on the assertion that checks it.

    Here the donor count is the independent variable, so it cannot be allowed to drift: a
    side that already holds K donors is closed, and the rest go to the other side. Within
    that constraint the rule is x4's, same largest-first order, same seeded tie-break, so
    the cell-count balance is as good as the cardinality constraint permits.
    """
    order = list(rng.permutation(len(donors)))
    order.sort(key=lambda i: -counts[i])
    h1, h2, n1, n2 = [], [], 0, 0
    for i in order:
        to1 = (n1 <= n2)
        if to1 and len(h1) >= K:
            to1 = False
        elif (not to1) and len(h2) >= K:
            to1 = True
        if to1:
            h1.append(donors[i]); n1 += counts[i]
        else:
            h2.append(donors[i]); n2 += counts[i]
    return set(h1), set(h2), n1, n2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--indir", default="/kaggle/input/x1")
    ap.add_argument("--crosswalk", required=True)
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--batch-key", default="sample_id")
    ap.add_argument("--donor-key", default="patient_id")
    ap.add_argument("--max-epochs", type=int, default=14,
                    help="pinned to x3/x4 so every number here is comparable to +0.973")
    ap.add_argument("--donors-per-half", default="18,35",
                    help="comma separated K values; 18 is cohort 2's real donor count")
    ap.add_argument("--replicates", type=int, default=3)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    Ks = [int(x) for x in a.donors_per_half.split(",") if x.strip()]
    os.makedirs(a.outdir, exist_ok=True)

    adt_names, gene_names = read_feature_names(a.indir)
    table = build_marker_table(a.crosswalk, adt_names, gene_names)
    inc = [t for t in table if t["status"] == "included"]
    keep = [t["marker"] for t in inc]
    kidx = [adt_names.index(m) for m in keep]
    log(f"markers: {len(inc)} included (x4 used 107)")

    mh, n_meta, levels = scan_meta(os.path.join(a.indir, "cell_meta.tsv"),
                                   [a.batch_key, a.donor_key])
    donors = levels[a.donor_key]
    mh, mr = read_tsv(os.path.join(a.indir, "cell_meta.tsv"))
    batch = np.array(col(mh, mr, a.batch_key))
    donor = np.array(col(mh, mr, a.donor_key))
    cnt = {}
    for d in donor:
        cnt[d] = cnt.get(d, 0) + 1
    log(f"{n_meta:,} cells, {len(donors)} donors")

    plan = []
    for K in Ks:
        if 2 * K > len(donors):
            log(f"SKIP K={K}: needs {2*K} donors, only {len(donors)} exist")
            continue
        for rep in range(a.replicates):
            plan.append((K, rep))
    log(f"plan: {len(plan)} splits = {2*len(plan)} model fits")
    for K, rep in plan:
        log(f"   K={K:3d} rep={rep}")

    if a.dry_run:
        json.dump({"plan": [{"K": K, "rep": r} for K, r in plan],
                   "n_donors": len(donors), "n_cells": int(n_meta)},
                  open(os.path.join(a.outdir, "x4b_plan.json"), "w"), indent=2)
        log("dry run: stopping before training")
        return 0

    adt, genes = load_matrices(a.indir, n_meta, adt_names, gene_names)
    import pandas as pd
    from scipy.stats import spearmanr
    obs = pd.DataFrame({a.batch_key: pd.Categorical(batch)})

    runs = []
    for K, rep in plan:
        # a fresh, reproducible rng per (K, rep): the subsample AND the ceiling draws
        rng = np.random.default_rng([a.seed, K, rep])
        sub = list(rng.choice(np.array(donors), size=2 * K, replace=False))
        h1, h2, _, _ = equal_size_donor_split(sub, [cnt[d] for d in sub], rng, K)
        assert not (h1 & h2) and len(h1) == len(h2) == K
        m1 = np.fromiter((d in h1 for d in donor), bool, len(donor))
        m2 = np.fromiter((d in h2 for d in donor), bool, len(donor))
        log("")
        log(f"=== K={K} rep={rep}: H1 {len(h1)}d/{int(m1.sum()):,}c  "
            f"H2 {len(h2)}d/{int(m2.sum()):,}c  "
            f"({int((m1|m2).sum()):,} of {n_meta:,} cells used) ===")

        p_2 = fit_predict_armB(genes, gene_names, adt, kidx, obs, a.batch_key, m1, m2,
                               a.max_epochs, f"K{K}r{rep} H1->H2")
        p_1 = fit_predict_armB(genes, gene_names, adt, kidx, obs, a.batch_key, m2, m1,
                               a.max_epochs, f"K{K}r{rep} H2->H1")

        per = []
        for j, t in enumerate(inc):
            o2 = adt[m2][:, kidx[j]]
            o1 = adt[m1][:, kidx[j]]
            per.append({
                "marker": t["marker"],
                "mean_counts": float(np.concatenate([o1, o2]).mean()),
                "r_1to2": float(spearmanr(np.log1p(o2), p_2[:, j]).statistic),
                "r_2to1": float(spearmanr(np.log1p(o1), p_1[:, j]).statistic),
            })
        v12 = [d["r_1to2"] for d in per]
        v21 = [d["r_2to1"] for d in per]
        mc = [d["mean_counts"] for d in per]
        rho = float(spearmanr(v12, v21).statistic)
        rec = {
            "K": K, "rep": rep,
            "donors_h1": sorted(h1), "donors_h2": sorted(h2),
            "n_cells_h1": int(m1.sum()), "n_cells_h2": int(m2.sum()),
            "yardstick_spearman": rho,
            "pearson": float(np.corrcoef(v12, v21)[0, 1]),
            "median_r_1to2": float(np.median(v12)),
            "median_r_2to1": float(np.median(v21)),
            "spearman_r1to2_vs_mean_counts": float(spearmanr(v12, mc).statistic),
            "spearman_r2to1_vs_mean_counts": float(spearmanr(v21, mc).statistic),
            "results": per,
        }
        runs.append(rec)
        log(f"--> K={K} rep={rep}  YARDSTICK Spearman(r_1to2, r_2to1) = {rho:+.3f}   "
            f"median r {np.median(v12):.3f}/{np.median(v21):.3f}   "
            f"depth ctrl {rec['spearman_r1to2_vs_mean_counts']:+.3f}/"
            f"{rec['spearman_r2to1_vs_mean_counts']:+.3f}")
        # write after every split, so a run that dies late still leaves evidence
        json.dump({"n_donors": len(donors), "n_cells": int(n_meta),
                   "n_markers": len(inc), "max_epochs": a.max_epochs,
                   "seed": a.seed, "x4_reference_yardstick_65_donors": 0.9725014204823763,
                   "runs": runs},
                  open(os.path.join(a.outdir, "x4b_donor_count_power.json"), "w"), indent=2)

    log("")
    log("=" * 78)
    log("HEADLINE  yardstick vs donors per half   (x4 at 65 donors/half: +0.973)")
    for K in Ks:
        vs = [r["yardstick_spearman"] for r in runs if r["K"] == K]
        if not vs:
            continue
        log(f"   K={K:3d}  n={len(vs)}  median {np.median(vs):+.3f}   "
            f"min {min(vs):+.3f}   max {max(vs):+.3f}   "
            f"values {', '.join(f'{v:+.3f}' for v in vs)}")
    log("")
    log("   K=18 is GSE314416's real usable donor count. If the yardstick there is high and")
    log("   tight, cohort 2 as deposited can carry the cross-cohort comparison. If it is low")
    log("   or scattered, it cannot, and no amount of discussion in the limitations section")
    log("   makes a cross-cohort number computed on 18 donors mean anything.")
    log("=" * 78)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
