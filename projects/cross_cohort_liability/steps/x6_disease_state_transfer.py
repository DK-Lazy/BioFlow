#!/usr/bin/env python3
"""x6: is x5's cohort gap donor BIOLOGY, or is it the assay?

Why this run exists
-------------------
x5 answered the project's question and immediately raised the next one. Its matched arm,
four disjoint 18-donor subsets of Stephenson, one knob changed:

    in-run yardstick  Spearman(y1, y2)       = +0.953   (Stephenson -> Stephenson)
    headline          Spearman(y1, r_cross)  = +0.747   (Stephenson -> GSE314416)
    gap                                      = +0.206   -> prereg verdict: cohort_effect

The annotation gate did not remove a single marker (107 clean, 0 partial, 0 absent), so
none of that 0.206 is the CellRanger-version artifact x5a found. But "cohort" is not one
thing. At least four differences are bundled into that gap:

    (a) antibody CLONE -- the 115-marker panel overlap is matched by target NAME, not by
        clone; different clones have different affinities. Known confounder since x0.
    (b) protocol, chemistry, sequencing depth, lab, pooling (cohort 2 is 3-6 donor pools).
    (c) donor STATE -- Stephenson's 130 donors are mostly acute COVID; GSE314416 is all
        healthy. The disease composition of the two sides is not the same.
    (d) cell-type composition, which follows from (c) and from pooling.

x6 isolates (c)+(d) from (a)+(b). Inside Stephenson, the reagent lot, the protocol, the
site, the chemistry and the annotation are all held fixed by construction; the only thing
that changes between a COVID donor and a healthy control is the donor. So:

    fit S_A (18 COVID)  ->  surgery onto S_B (18 COVID)    ->  y1
    fit S_C (18 COVID)  ->  surgery onto S_D (18 COVID)    ->  y2
    fit S_C (18 COVID)  ->  surgery onto H  (18 Healthy)   ->  r_state

    in-run yardstick = Spearman(y1, y2)       <- shares no cells
    headline         = Spearman(y1, r_state)  <- shares no cells

Exactly x5's geometry: four disjoint 18-donor subsets, two reference fits, three
surgeries, the S_C fit reused for the second within-state vector and for the state
transfer. Only the identity of the third query changes. The marker list, the marker
ORDER, the estimator, the epoch budget, the ridge head and the ceiling are x5's, imported
from x5 rather than reimplemented, so the two runs' numbers sit on the same axis.

The decision rule, fixed here before the run
--------------------------------------------
Same bands as x5, for the same reason (x4b: at K=18 the same-cohort yardstick is median
0.931, floor 0.903):

    r_state materially below 0.90  -> DONOR STATE BREAKS TRANSFER. x5's 0.747 is then
                                      partly or wholly a case-mix effect, and the paper
                                      may NOT call it a cohort/assay effect. The claim
                                      downgrades to "cohort-or-case-mix".
    0.90 - 0.93                    -> indistinguishable from same-state reproducibility
                                      at this donor count. A NULL, not a weak positive.
    above 0.93                     -> donor state does not break transfer, so the 0.206
                                      gap x5 measured is NOT explained by cohort 2 being
                                      all-healthy. What remains is clone + protocol +
                                      site: readability is a property of the ASSAY.

    AND, as in x5: if the in-run yardstick Spearman(y1, y2) is itself below 0.90, x6 is
    UNINTERPRETABLE, not a state effect. A low headline is evidence only when the
    yardstick measured on the same cells with the same estimator is high.

Two things this run cannot do, which belong in the limitations and not in a drawer
---------------------------------------------------------------------------------
1. It bounds state PLUS composition, (c)+(d) together. A healthy donor's PBMC mix differs
   from an acute-COVID donor's, and that difference is part of what is being measured.
   That is the right bound for the question "could cohort 2 being all-healthy explain
   x5?", and it is not a measurement of biology alone.
2. Healthy = 23 donors is the whole supply, so H is 18 of 23 -- the 18 whose total
   cell count best matches the mean of the four COVID sides, so that query-set size is
   not free to masquerade as a state effect -- and there is no second,
   disjoint healthy set. The state arm therefore has one query where the within-state arm
   has two, and cannot be replicated inside this run.

x6b: the replicate design, pre-registered 2026-12-15 AFTER v2 returned
--------------------------------------------------------------------------
v2 ran clean and its pre-registered verdict was `uninterpretable_yardstick_too_low`:
the in-run yardstick was +0.883, below the 0.90 floor imported from x5, so the state
headline (+0.875) says nothing on its own. That verdict STANDS and is not reinterpreted
here. What it exposes is that the floor was set from a SINGLE x5 draw (+0.953) over all
130 donors, while x6 draws its four sides from the 90 COVID donors only; x4b's median at
K=18 was +0.931. One draw cannot tell a low floor from an unlucky one.

So --seeds runs the whole geometry R times with independent donor draws, and the readout
changes from an absolute band to a DIFFERENCE, fixed here before seeds 1..R-1 exist:

    g_s = yardstick_s - state_s            per seed s; x5's comparable gap is +0.206

  * mean(g) < 0.05 AND max(g) < 0.206 - 0.10  -> donor disease state does NOT account for
    x5's cohort gap; that gap is clone + protocol + site, i.e. the ASSAY.
  * mean(g) >= 0.10                            -> state is a substantial part of x5's gap
    and x5's cohort claim downgrades to cohort-or-case-mix.
  * otherwise                                  -> partial / ambiguous, reported as such.

The gap is a difference in differences: both arms share the estimator, the geometry, the
marker set and the seed, so the yardstick carries the noise floor and divides out of it.
That is why it survives a low floor when the absolute band does not.

SECONDARY, also fixed now: the distribution of yardstick_s across seeds. If its median is
below 0.90, then the 0.90 floor is a property of x5's all-130-donor draw and not of this
geometry -- that is a measured fact about the DESIGN to report in the methods, and it is
still not a licence to re-read v2's headline.

Nothing here re-opens a frozen decision. Markers, cognate genes, the ceiling, arm B and
the 14-epoch budget all come from x2/x3/x4/x5 unchanged. The marker partition is computed
against cohort 2's gene presence exactly as x5 did -- not because cohort 2 is used here
(no cohort-2 matrix is loaded) but so that x6's vectors cover x5's 107 clean markers in
x5's order, which is what makes +0.953/+0.747 and x6's pair comparable at all.
"""
import argparse, json, os, time
import numpy as np

T0 = time.time()
def log(m): print(f"[{time.time()-T0:7.1f}s] {m}", flush=True)

from x2_totalvi_imputability import (read_tsv, col, scan_meta, read_feature_names,
                                     build_marker_table, load_matrices)
from x4b_donor_count_power import equal_size_donor_split
from x5_cross_cohort import (annotation_partition, fit_reference, score_query,
                             ridge_predict, per_marker_r)

# Stephenson's Status_on_day_collection_summary values, partitioned once, here, before the
# run. LPS_90mins/LPS_10hours are in-vitro stimulated and Non_covid is other disease:
# neither is a healthy control and neither is COVID, so both are excluded outright rather
# than quietly folded into one side. Counts from the x4 seed-1 audit (130 donors):
# Moderate 30, Healthy 23, Mild 23, Critical 15, Severe 13, Asymptomatic 9,
# LPS_90mins 6, LPS_10hours 6, Non_covid 5.
CASE_STATES = ["Asymptomatic", "Mild", "Moderate", "Severe", "Critical"]
CONTROL_STATES = ["Healthy"]
EXCLUDED_STATES = ["LPS_90mins", "LPS_10hours", "Non_covid"]


def donor_status(donor1, status1):
    """One status per donor, and a hard failure if a donor carries more than one.

    Status is a donor-level property stored per cell; if a donor's cells disagree the file
    is not what this script assumes it is, and guessing a majority would hide that.
    """
    seen = {}
    for d, s in zip(donor1, status1):
        seen.setdefault(d, set()).add(s)
    bad = {d: sorted(v) for d, v in seen.items() if len(v) > 1}
    if bad:
        raise SystemExit(f"{len(bad)} donors carry more than one status value, e.g. "
                         f"{list(bad.items())[:3]}; x6 will not pick one for them")
    return {d: next(iter(v)) for d, v in seen.items()}


def pick_control_side(donors, counts_by_donor, K, target_cells):
    """Choose K of the N control donors; which K is fixed by matching CELL COUNT.

    v1 tried to reuse x4b's `equal_size_donor_split`, which caps BOTH sides at K. Out of a
    pool of 23 with K=18 that can only ever return about 11/12, so no side of 18 exists and
    the dry run stopped. The bug was in the choice of tool, not in the pool.

    The replacement is not an arbitrary 18-of-23. The whole point of x6 is that the ONLY
    thing separating r_state from the in-run yardstick is the donors' disease state, so
    every other property of the query set has to be held as fixed as the supply allows.
    Cell count is the one that is both free to drift and able to move a per-marker
    correlation on its own: a cell-poorer query set gives noisier per-marker readability
    and would depress r_state for reasons that have nothing to do with being healthy --
    i.e. it would manufacture exactly the effect x6 is testing for.

    So: enumerate every way of dropping N-K donors (C(23,5) = 33,649 -- exhaustive, no
    search heuristic, no seed) and keep the subset whose total cell count is closest to
    `target_cells`, the mean cell count of the four COVID sides. Ties break on the sorted
    donor list so the choice is deterministic and reproducible from the JSON.

    Fixed here, before any x6 number exists. If the healthy supply cannot reach the target
    the caller logs the shortfall rather than hiding it; a large residual gap is a
    limitation to report, not a result.
    """
    from itertools import combinations
    dl = sorted(donors)
    N = len(dl)
    if N < K:
        raise SystemExit(f"{N} control donors, need {K}")
    n_drop = N - K
    if n_drop == 0:
        return set(dl), sum(counts_by_donor[d] for d in dl)
    if n_drop > 6:
        raise SystemExit(f"{n_drop} donors to drop from {N}; exhaustive matching is only "
                         f"written for a pool barely larger than K")
    total = sum(counts_by_donor[d] for d in dl)
    best, best_gap = None, None
    for drop in combinations(range(N), n_drop):
        cells = total - sum(counts_by_donor[dl[i]] for i in drop)
        gap = abs(cells - target_cells)
        if best_gap is None or gap < best_gap:
            best, best_gap = drop, gap
    keep = {dl[i] for i in range(N) if i not in set(best)}
    return keep, total - sum(counts_by_donor[dl[i]] for i in best)


def build_parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("--c1-dir", default="/kaggle/input/x1")
    ap.add_argument("--c2-dir", required=True,
                    help="x5a's output dir; only its gene_subset_features.tsv is read, to "
                         "reproduce x5's marker partition and order. No matrix is loaded.")
    ap.add_argument("--crosswalk", required=True)
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--batch-key", default="sample_id")
    ap.add_argument("--donor-key", default="patient_id")
    ap.add_argument("--status-key", default="Status_on_day_collection_summary")
    ap.add_argument("--max-epochs", type=int, default=14,
                    help="pinned to x3/x4/x4b/x5")
    ap.add_argument("--donors-per-side", type=int, default=18,
                    help="K; 18 both matches x5 and is all the healthy supply allows")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--seeds", default="0,1,2",
                    help="comma separated seeds; each is an independent donor draw of the "
                         "whole geometry. Three is the default because v2 showed one draw "
                         "cannot tell a low noise floor from an unlucky one. Seed 0 "
                         "reproduces v2 exactly, which is a free reproducibility check. "
                         "Pass a single value for the old one-draw behaviour.")
    ap.add_argument("--dry-run", action="store_true")
    return ap


def run_once(a, suffix=""):
    """One independent donor draw of the whole geometry. Returns None on --dry-run."""
    rng = np.random.default_rng(a.seed)
    os.makedirs(a.outdir, exist_ok=True)
    K = a.donors_per_side

    # --- markers: x5's partition, so the vectors are x5's vectors ------------------------
    c1_adt_names, c1_gene_names = read_feature_names(a.c1_dir)
    table = build_marker_table(a.crosswalk, c1_adt_names, c1_gene_names)
    inc = [t for t in table if t["status"] == "included"]
    gh, grows = read_tsv(os.path.join(a.c2_dir, "gene_subset_features.tsv"))
    if "present_in_cohort2" not in gh:
        raise SystemExit("cohort 2's gene_subset_features.tsv has no present_in_cohort2 "
                         "column; x6 needs it to reproduce x5's marker partition")
    present = {n: (p == "1") for n, p in zip(col(gh, grows, "name"),
                                             col(gh, grows, "present_in_cohort2"))}
    cwh, cwrows = read_tsv(a.crosswalk)
    file_to_our = {}
    for r in cwrows:
        rec = dict(zip(cwh, r))
        if rec.get("file_name") and rec.get("our_name"):
            file_to_our[rec["file_name"]] = rec["our_name"]
    c2_adt_names, _ = read_feature_names(a.c2_dir)
    clean, partial, absent, no_adt = annotation_partition(inc, present, set(c2_adt_names),
                                                          file_to_our)
    scored = clean + partial + absent
    log(f"markers: {len(inc)} included; x5 partition reproduced -> clean {len(clean)}, "
        f"partial {len(partial)}, absent {len(absent)}, no_adt {len(no_adt)}")
    if len(clean) != 107:
        log(f"WARNING: {len(clean)} clean markers, x5 had 107. The headline is still "
            f"computed on the clean set, but it is no longer x5's exact marker list.")

    # --- donors, by disease state --------------------------------------------------------
    mh1, n1_meta, _ = scan_meta(os.path.join(a.c1_dir, "cell_meta.tsv"),
                                [a.batch_key, a.donor_key])
    if a.status_key not in mh1:
        raise SystemExit(f"cell_meta.tsv has no {a.status_key} column; x6 cannot split "
                         f"donors by disease state and refuses to invent one")
    mh1, mr1 = read_tsv(os.path.join(a.c1_dir, "cell_meta.tsv"))
    batch1 = np.array(col(mh1, mr1, a.batch_key))
    donor1 = np.array(col(mh1, mr1, a.donor_key))
    status1 = np.array(col(mh1, mr1, a.status_key))
    dstat = donor_status(donor1, status1)
    cnt = {}
    for d in donor1:
        cnt[d] = cnt.get(d, 0) + 1
    by_state = {}
    for d, s in dstat.items():
        by_state.setdefault(s, []).append(d)
    log(f"donors by {a.status_key}: "
        + ", ".join(f"{s} {len(v)}" for s, v in sorted(by_state.items(),
                                                       key=lambda kv: -len(kv[1]))))
    unknown = sorted(set(dstat.values()) - set(CASE_STATES) - set(CONTROL_STATES)
                     - set(EXCLUDED_STATES))
    if unknown:
        raise SystemExit(f"unclassified status values {unknown}; x6 will not decide at "
                         f"runtime whether they are cases, controls or neither")
    cases = [d for d, s in dstat.items() if s in CASE_STATES]
    controls = [d for d, s in dstat.items() if s in CONTROL_STATES]
    dropped = [d for d, s in dstat.items() if s in EXCLUDED_STATES]
    log(f"cases (COVID) {len(cases)} | controls (Healthy) {len(controls)} | "
        f"excluded as neither {len(dropped)} ({', '.join(EXCLUDED_STATES)})")
    if len(cases) < 4 * K:
        raise SystemExit(f"need {4*K} case donors for four disjoint sides, have {len(cases)}")
    if len(controls) < K:
        raise SystemExit(f"need {K} control donors, have {len(controls)}")

    # x5's nesting exactly: subsample 4K, halve, halve each half.
    sub = list(rng.choice(np.array(sorted(cases)), size=4 * K, replace=False))
    hL, hR, _, _ = equal_size_donor_split(sub, [cnt[d] for d in sub], rng, 2 * K)
    hL, hR = sorted(hL), sorted(hR)
    sA, sB, _, _ = equal_size_donor_split(hL, [cnt[d] for d in hL], rng, K)
    sC, sD, _, _ = equal_size_donor_split(hR, [cnt[d] for d in hR], rng, K)
    covid_cells = [sum(cnt[d] for d in sorted(x)) for x in (sA, sB, sC, sD)]
    target_cells = sum(covid_cells) / 4.0
    sH, h_cells = pick_control_side(controls, cnt, K, target_cells)
    log(f"H chosen as {K} of {len(controls)} healthy donors by cell-count match: "
        f"{h_cells:,} cells vs target {target_cells:,.0f} "
        f"(mean of the four COVID sides; sides were {covid_cells})")
    rel = abs(h_cells - target_cells) / target_cells
    if rel > 0.20:
        log(f"WARNING: H is {rel:.0%} off the COVID-side cell count even at the best of "
            f"C({len(controls)},{len(controls)-K}) subsets. The healthy supply cannot "
            f"match it; r_state is then confounded with query-set size and this must be "
            f"stated as a limitation, not read as a state effect.")
    subsets = {"S_A": sA, "S_B": sB, "S_C": sC, "S_D": sD, "H": sH}
    for k, v in subsets.items():
        assert len(v) == K, f"{k} has {len(v)} donors, not K={K}"
    ks = list(subsets)
    for i, k1n in enumerate(ks):
        for k2n in ks[i + 1:]:
            assert not (subsets[k1n] & subsets[k2n]), f"{k1n} and {k2n} share a donor"
    masks = {k: np.fromiter((d in v for d in donor1), bool, len(donor1))
             for k, v in subsets.items()}
    log(f"cohort 1: {n1_meta:,} cells; five disjoint subsets of {K} "
        f"(four COVID, one Healthy):")
    for k in subsets:
        log(f"   {k}: {K} donors / {int(masks[k].sum()):,} cells "
            f"({'Healthy' if k == 'H' else 'COVID'})")

    if a.dry_run:
        json.dump({"K": K, "n_cells_c1": int(n1_meta),
                   "h_cells": int(h_cells), "target_cells": float(target_cells),
                   "covid_side_cells": [int(x) for x in covid_cells],
                   "by_state": {s: len(v) for s, v in by_state.items()},
                   "n_cases": len(cases), "n_controls": len(controls),
                   "subsets": {k: sorted(v) for k, v in subsets.items()},
                   "cells": {k: int(m.sum()) for k, m in masks.items()},
                   "markers": {"clean": [t["marker"] for t in clean],
                               "partial": [t["marker"] for t in partial],
                               "absent": [t["marker"] for t in absent]}},
                  open(os.path.join(a.outdir, f"x6_plan{suffix}.json"), "w"), indent=2)
        log("dry run: state partition and splits settled, stopping before any training")
        return None

    # --- matrices -------------------------------------------------------------------------
    adt1, genes1 = load_matrices(a.c1_dir, n1_meta, c1_adt_names, c1_gene_names)
    import pandas as pd
    obs1 = pd.DataFrame({a.batch_key: pd.Categorical(batch1)})
    k1 = [c1_adt_names.index(t["marker"]) for t in scored]
    log(f"scoring {len(scored)} markers ({len(clean)} annotation-clean)")

    from scipy.stats import spearmanr
    out = {"K": K, "seed": a.seed, "max_epochs": a.max_epochs,
           "n_cells_c1": int(n1_meta),
           "status_key": a.status_key,
           "case_states": CASE_STATES, "control_states": CONTROL_STATES,
           "excluded_states": EXCLUDED_STATES,
           "donors_by_state": {s: len(v) for s, v in by_state.items()},
           "subsets": {k: sorted(v) for k, v in subsets.items()},
           "cells": {k: int(m.sum()) for k, m in masks.items()},
           "h_cell_match": {"h_cells": int(h_cells), "target": float(target_cells),
                            "covid_side_cells": [int(x) for x in covid_cells]},
           "x5_reference": {"inrun_yardstick": 0.953, "cross_cohort": 0.747,
                            "gap": 0.206, "verdict": "cohort_effect"},
           "controls": {}, "results": {}}

    def dump():
        with open(os.path.join(a.outdir, f"x6_disease_state{suffix}.json"), "w") as fh:
            json.dump(out, fh, indent=2)

    def headline(name, va, vb, label_a, label_b):
        nclean = len(clean)
        s_clean = float(spearmanr(va[:nclean], vb[:nclean]).statistic)
        s_all = float(spearmanr(va, vb).statistic)
        out["controls"][f"spearman_clean_{name}"] = s_clean
        out["controls"][f"spearman_allmarkers_{name}"] = s_all
        log("=" * 78)
        log(f"{name}: Spearman({label_a}, {label_b})")
        log(f"   clean markers only (n={nclean})  = {s_clean:+.3f}   <- the number that counts")
        log(f"   all scored markers (n={len(va)}) = {s_all:+.3f}")
        log("=" * 78)
        return s_clean

    def ref_and_score(fit_mask, fit_tag, queries):
        mod, tr, z = fit_reference(genes1, c1_gene_names, obs1, a.batch_key,
                                   fit_mask, a.max_epochs, fit_tag)
        levels = set(tr.obs[a.batch_key].astype(str))
        y_fit = np.log1p(adt1[fit_mask][:, k1])
        got = {}
        for tag, qmask in queries:
            zq = score_query(mod, levels, genes1[qmask], c1_gene_names,
                             obs1.loc[qmask].reset_index(drop=True), a.batch_key,
                             a.max_epochs, tag)
            got[tag] = per_marker_r(adt1[qmask], k1, ridge_predict(z, y_fit, zq), rng)
            log(f"{tag} scored: {int(qmask.sum()):,} cells")
        del mod, tr, z
        return got

    gA = ref_and_score(masks["S_A"], "S_A ref (COVID)",
                       [("S_A->S_B", masks["S_B"])])
    # S_C's fit serves both the second within-state vector and the state transfer, exactly
    # as x5's S_C fit served S_D and cohort 2.
    gC = ref_and_score(masks["S_C"], "S_C ref (COVID)",
                       [("S_C->S_D", masks["S_D"]), ("S_C->H(Healthy)", masks["H"])])

    y1, y2, st = gA["S_A->S_B"], gC["S_C->S_D"], gC["S_C->H(Healthy)"]
    r1 = [d["r"] for d in y1]
    r2 = [d["r"] for d in y2]
    rs = [d["r"] for d in st]
    out["results"]["matched"] = [
        {"marker": t["marker"], "genes": t["genes"], "composite": t["composite"],
         "c2_annotation": t["c2_annotation"],
         "r_y1_covid": w["r"], "r_y2_covid": v["r"], "r_state_healthy": s["r"],
         "ceiling_y1": w["ceiling"], "ceiling_healthy": s["ceiling"],
         "imputability_y1": w["imputability"],
         "imputability_state": s["imputability"],
         "mean_counts_covid": w["mean_counts"], "mean_counts_healthy": s["mean_counts"]}
        for t, w, v, s in zip(scored, y1, y2, st)]

    yard = headline("inrun_yardstick", np.array(r1), np.array(r2),
                    "y1 (S_A->S_B, COVID)", "y2 (S_C->S_D, COVID)")
    s_head = headline("state", np.array(r1), np.array(rs),
                      "y1 (S_A->S_B, COVID)", "r_state (S_C->H, Healthy)")
    for nm, vals in (("y1_covid", y1), ("y2_covid", y2), ("state_healthy", st)):
        mc = [d["mean_counts"] for d in vals]
        rr = [d["r"] for d in vals]
        dv = float(spearmanr(rr, mc).statistic)
        out["controls"][f"spearman_r_vs_mean_counts_{nm}"] = dv
        log(f"CONTROL depth  r vs mean counts, {nm} = {dv:+.3f}   (x3 arm B: +0.191)")
    out["controls"]["median_r_y1_clean"] = float(np.median(r1[:len(clean)]))
    out["controls"]["median_r_state_clean"] = float(np.median(rs[:len(clean)]))

    log("")
    log("PRE-REGISTERED READ (fixed before this run; see the module docstring):")
    log("   below 0.90 = donor state breaks transfer, and x5's cohort claim downgrades to")
    log("   cohort-or-case-mix; 0.90-0.93 = indistinguishable null; above 0.93 = state does")
    log("   not explain x5's gap, so that gap is clone + protocol + site, i.e. the ASSAY.")
    log("   And a yardstick below 0.90 makes x6 uninterpretable, not a state effect.")
    if yard < 0.90:
        verdict = "uninterpretable_yardstick_too_low"
    elif s_head < 0.90:
        verdict = "state_breaks_transfer__x5_downgrades_to_cohort_or_case_mix"
    elif s_head <= 0.93:
        verdict = "indistinguishable_null"
    else:
        verdict = "state_does_not_explain_x5__gap_is_assay"
    out["controls"]["prereg_verdict_state"] = verdict
    log(f"   in-run yardstick {yard:+.3f} | state transfer {s_head:+.3f}  ->  {verdict}")
    log(f"   gap (yardstick - state) = {yard - s_head:+.3f}")
    log(f"   x5 for comparison: yardstick +0.953 | cross-cohort +0.747 | gap +0.206")
    log(f"   share of x5's gap that donor state could account for: "
        f"{(yard - s_head) / 0.206:+.2f} of it, if the two gaps were additive -- they are")
    log("   not guaranteed to be, and this ratio is descriptive, not a decomposition.")
    dump()

    rows = sorted(out["results"]["matched"],
                  key=lambda d: (d["r_y1_covid"] - d["r_state_healthy"]))
    log("")
    log("markers whose readability SURVIVES the state change best (y1 - state, smallest):")
    for d in rows[:10]:
        log(f"  {d['marker']:16s} y1={d['r_y1_covid']:+.3f} y2={d['r_y2_covid']:+.3f} "
            f"state={d['r_state_healthy']:+.3f}")
    log("")
    log("markers that LOSE the most across the state change (largest y1 - state):")
    for d in rows[-10:][::-1]:
        log(f"  {d['marker']:16s} y1={d['r_y1_covid']:+.3f} y2={d['r_y2_covid']:+.3f} "
            f"state={d['r_state_healthy']:+.3f}")
    log(f"wrote x6_disease_state{suffix}.json")
    return {"seed": a.seed, "yardstick": yard, "state": s_head, "gap": yard - s_head,
            "verdict": verdict, "h_cells": int(h_cells),
            "covid_side_cells": [int(x) for x in covid_cells],
            "subsets": {k: sorted(v) for k, v in subsets.items()}}


X5_GAP = 0.206


def main():
    a = build_parser().parse_args()
    seeds = [int(x) for x in a.seeds.split(",") if x.strip()] or [a.seed]
    os.makedirs(a.outdir, exist_ok=True)
    per = []
    for i, sd in enumerate(seeds):
        a.seed = sd
        log("#" * 78)
        log(f"SEED {sd}  ({i + 1} of {len(seeds)}) -- independent donor draw")
        log("#" * 78)
        r = run_once(a, suffix=(f"_seed{sd}" if len(seeds) > 1 else ""))
        if r is None:
            continue
        per.append(r)
    if not per:
        return 0
    if len(per) == 1:
        return 0

    gaps = [p["gap"] for p in per]
    yards = [p["yardstick"] for p in per]
    states = [p["state"] for p in per]
    mg = float(np.mean(gaps))
    log("")
    log("#" * 78)
    log(f"REPLICATES over {len(per)} independent donor draws")
    log("#" * 78)
    for p in per:
        log(f"  seed {p['seed']}: yardstick {p['yardstick']:+.3f} | state {p['state']:+.3f}"
            f" | gap {p['gap']:+.3f}   [{p['verdict']}]")
    log(f"  yardstick: mean {np.mean(yards):+.3f}  median {np.median(yards):+.3f}  "
        f"min {min(yards):+.3f}  max {max(yards):+.3f}")
    log(f"  state    : mean {np.mean(states):+.3f}  min {min(states):+.3f}  max {max(states):+.3f}")
    log(f"  GAP      : mean {mg:+.3f}  min {min(gaps):+.3f}  max {max(gaps):+.3f}"
        f"   (x5's comparable gap = {X5_GAP:+.3f})")
    log("")
    log("PRE-REGISTERED REPLICATE READ (fixed in the docstring before seeds 1.. existed):")
    log("   mean(gap) < 0.05 and max(gap) < 0.106  -> state does NOT account for x5's gap")
    log("   mean(gap) >= 0.10                      -> state is a substantial part of it")
    log("   otherwise                              -> partial / ambiguous")
    if mg < 0.05 and max(gaps) < X5_GAP - 0.10:
        verdict = "state_does_not_explain_x5__gap_is_assay"
    elif mg >= 0.10:
        verdict = "state_substantial__x5_downgrades_to_cohort_or_case_mix"
    else:
        verdict = "partial_or_ambiguous"
    log(f"   -> {verdict}")
    med_y = float(np.median(yards))
    floor_note = ("the 0.90 floor imported from x5's single all-130-donor draw is NOT a "
                  "property of this COVID-only geometry; report as a design fact"
                  if med_y < 0.90 else
                  "the 0.90 floor holds in this geometry; v2's low yardstick was a draw")
    log(f"   SECONDARY yardstick median {med_y:+.3f}: {floor_note}")
    log("   v2's own verdict (uninterpretable_yardstick_too_low) is unchanged by this.")
    with open(os.path.join(a.outdir, "x6b_replicates.json"), "w") as fh:
        json.dump({"seeds": seeds, "per_seed": per,
                   "gap": {"mean": mg, "min": min(gaps), "max": max(gaps), "all": gaps},
                   "yardstick": {"mean": float(np.mean(yards)), "median": med_y,
                                 "min": min(yards), "max": max(yards), "all": yards},
                   "state": {"mean": float(np.mean(states)), "all": states},
                   "x5_gap": X5_GAP, "prereg_verdict_replicates": verdict,
                   "yardstick_floor_note": floor_note}, fh, indent=2)
    log("wrote x6b_replicates.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
