#!/usr/bin/env python3
"""x5: does per-marker RNA readability travel to a SECOND COHORT, or is it cohort-bound?

This is the step the whole project exists to run. Everything before it was built to make
this number interpretable.

The question
------------
For each of the 107 markers, x3 arm B gives a per-marker readability r: how well the
protein can be predicted from RNA alone, protein never entering the model. x4/x4b showed
that this per-marker vector reproduces across DISJOINT DONORS inside Stephenson. x5 asks
whether it reproduces across a different cohort, a different lab, a different panel lot and
a different CellRanger annotation -- GEO GSE314416, 18 donors, 26 multiplexed libraries,
169,222 cells, built into x1's exact gene space by x5a.

The design, and why it is this design
-------------------------------------
The cross-cohort number is meaningless on its own: a correlation of 0.90 could mean
"readability travels perfectly and 0.90 is just what 18 donors a side buys you", or it
could mean "there is a real cohort effect". x4b settled what 18 donors a side buys you:
median +0.931, range 0.903-0.947, measured with two independent fits on disjoint 18-donor
halves. So x5's job is to run the SAME geometry with ONE variable changed -- the scoring
set is cohort 2 instead of another 18 Stephenson donors.

    MATCHED arm (the headline). Four DISJOINT 18-donor subsets of Stephenson,
    S_A S_B S_C S_D (72 of the 130 donors), and two reference fits:

        fit on S_A  ->  surgery onto S_B        ->  y1        (within-cohort)
        fit on S_C  ->  surgery onto S_D        ->  y2        (within-cohort)
        fit on S_C  ->  surgery onto cohort 2   ->  r_cross   (cross-cohort)

        in-run yardstick   = Spearman(y1, y2)        <- shares NO cells with itself
        headline           = Spearman(y1, r_cross)   <- shares NO cells either

    Why four subsets and not two. The obvious design -- fit S_A, score S_B for the
    within number; fit S_B, score cohort 2 for the cross number -- makes the two
    correlated vectors share S_B's cells, and shared data inflates a correlation. x4b's
    yardstick has its own sharing structure (r_1to2 and r_2to1 share BOTH halves), so a
    cross-cohort number built with a different amount of sharing is not strictly
    comparable to 0.931 even though every other knob matches. With four subsets, y1 and
    y2 share nothing, y1 and r_cross share nothing, and the two correlations differ in
    exactly ONE respect: whether the second vector was scored on 18 more Stephenson
    donors or on cohort 2. That is the comparison the paper needs, and it is measured
    inside this one run rather than against a number from another one.

    It also costs almost nothing: r_cross reuses the S_C fit, so the whole matched arm is
    two reference fits and three surgeries.

    FULL arm (secondary, explicitly NOT yardstick-matched):
        fit reference on ALL Stephenson donors -> surgery onto cohort 2 -> r_cross_full
    This is the best-powered cross-cohort estimate, and it is the number a reader will want,
    but its comparison partner (r_within, fit on S_A, a subset of the full fit) shares
    donors with it, so Spearman(r_within, r_cross_full) is NOT comparable to the 0.93
    yardstick. It is reported as a secondary descriptive quantity, labelled as such.

The decision rule, fixed here before the run
--------------------------------------------
Pre-registered in review/HANDOFF_next_run.md from the x4b verdict:

    matched Spearman materially below 0.90  -> COHORT EFFECT: readability is a property of
                                               the cohort as much as of the gene.
    0.90 - 0.93                             -> indistinguishable from same-cohort
                                               reproducibility at the same donor count.
                                               This is a NULL, not a weak positive.
    above 0.93                              -> readability travels.

And one more rule, fixed here, before this run, because the four-subset design makes it
testable: if the IN-RUN yardstick Spearman(y1, y2) itself lands below 0.90, then the design
has no discriminating power at this donor count and x5 is UNINTERPRETABLE -- not a cohort
effect. A low headline is only evidence of a cohort effect when the in-run yardstick,
measured on the same cells with the same estimator and the same (absent) sharing, is high.
The x4b figure of 0.931 remains the external pre-registered threshold; the in-run yardstick
is what says whether that threshold transfers to this geometry.

And the design cost, which goes in the limitations section and not in a drawer: a moderate
cohort effect -- one that only pushes the correlation to ~0.92 -- is not detectable by this
design. The discriminating band is narrow because the yardstick at 18 donors is 0.93.

The annotation trap this step has to avoid
------------------------------------------
x5a found that 52 of the 2,061 reference genes are absent from cohort 2 -- identically in
all 26 libraries, so it is a CellRanger annotation-version difference, not sampling. The
whole-matrix coverage tripwire (100) passed, but a tripwire on the matrix says nothing
about an individual marker. A marker whose cognate gene is among those 52 has literally no
RNA to be read from in cohort 2, so its r WILL collapse -- for an annotation reason that
is indistinguishable, by eye, from a cohort effect. Averaging such markers into the
headline Spearman would manufacture exactly the finding the paper is trying to test for.

So every marker's cognate genes are checked against `present_in_cohort2` before anything is
fitted, and markers are partitioned:

    clean    -- every cognate gene present in cohort 2   -> headline
    partial  -- some cognate genes present (composites)  -> reported, excluded from headline
    absent   -- no cognate gene present in cohort 2      -> reported, excluded from headline

The headline Spearman is computed on `clean` only. The all-marker Spearman is also printed,
because the gap between the two is the size of the artifact and belongs in the paper.

What cohort 2 cannot do
-----------------------
Cohort 2's libraries are 3-6 donor multiplexed pools and the deposit carries no per-cell
donor assignment, so `cell_meta.tsv` has `sample_id` (26 GSMs) but no `patient_id`. 18 is
the sample size of the comparison, not a per-cell label. scVI's batch key on the cohort-2
side is therefore `sample_id`, which is homologous to what x4 did with Stephenson's 143
sample_ids. Per-donor stratification inside cohort 2 is impossible without genotype
demultiplexing, and this script does not pretend otherwise.

Nothing here re-opens a frozen decision: marker membership, cognate assignment, the
Spearman-Brown ceiling and arm B's definition all come from x2/x3/x4 unchanged.
"""
import argparse, json, os, time
import numpy as np

T0 = time.time()
def log(m): print(f"[{time.time()-T0:7.1f}s] {m}", flush=True)

from x2_totalvi_imputability import (read_tsv, col, scan_meta, read_feature_names,
                                     build_marker_table, load_matrices)
from x3_rna_only_imputability import ceiling_full_depth
from x4b_donor_count_power import equal_size_donor_split


def resolve_c2_adt(marker, c2_adt_set, file_to_our):
    """Find this marker's column name in cohort 2's ADT table.

    The two cohorts name the same antibody differently, and x5's first run died on it:
    Stephenson's extracted block uses the crosswalk's `file_name` (AB_CD86), while
    GSE314416 deposits the crosswalk's `our_name` (anti-human-CD86-TotalSeqC) in
    /matrix/features/name. cohort2/feature_check.md establishes set equality and
    order-identity between the deposited names and the 140 `our_name` values, so the
    crosswalk IS the mapping -- no fuzzy matching, no stripping of prefixes, no guessing.
    Returns the cohort-2 name and which rule found it, or (None, None).
    """
    if marker in c2_adt_set:
        return marker, "same_name"
    on = file_to_our.get(marker)
    if on and on in c2_adt_set:
        return on, "crosswalk_our_name"
    return None, None


def annotation_partition(inc, c2_gene_present, c2_adt_names, file_to_our):
    """Split the included markers by whether cohort 2 can even see their cognate RNA.

    Done before any model is fitted, so the partition cannot be influenced by a result.
    """
    clean, partial, absent, no_adt = [], [], [], []
    for t in inc:
        nm, rule = resolve_c2_adt(t["marker"], c2_adt_names, file_to_our)
        if nm is None:
            no_adt.append(t); continue
        t["c2_adt_name"] = nm
        t["c2_adt_match_rule"] = rule
        have = [g for g in t["genes"] if c2_gene_present.get(g, False)]
        t["genes_present_c2"] = have
        t["genes_absent_c2"] = [g for g in t["genes"] if g not in have]
        if len(have) == len(t["genes"]):
            t["c2_annotation"] = "clean"; clean.append(t)
        elif have:
            t["c2_annotation"] = "partial"; partial.append(t)
        else:
            t["c2_annotation"] = "absent"; absent.append(t)
    return clean, partial, absent, no_adt


def fit_reference(genes, gene_names, obs, batch_key, fit_mask, max_epochs, tag):
    """Arm B's reference half: scVI on RNA alone, fitted on `fit_mask` cells only."""
    import anndata as ad, scvi
    import scipy.sparse as sp
    rad = ad.AnnData(X=sp.csr_matrix(genes), obs=obs.copy())
    rad.var_names = gene_names
    tr = rad[fit_mask].copy()
    scvi.model.SCVI.setup_anndata(tr, batch_key=batch_key)
    mod = scvi.model.SCVI(tr)
    mod.train(max_epochs=(max_epochs or None), early_stopping=True)
    log(f"{tag}: scVI trained on {int(fit_mask.sum()):,} cells, "
        f"{len(mod.history['elbo_train'])} epochs")
    return mod, tr, mod.get_latent_representation(tr)


def score_query(mod, ref_obs_batch_levels, q_genes, gene_names, q_obs, batch_key,
                max_epochs, tag):
    """scArches surgery onto an unseen set of batches, RNA only, reference weights frozen.

    Identical to x4's surgery -- that is the point. The within-cohort yardstick and the
    cross-cohort number must come off the same estimator or the comparison measures the
    estimator, not the cohort.
    """
    import anndata as ad, scvi
    import scipy.sparse as sp
    q = ad.AnnData(X=sp.csr_matrix(q_genes), obs=q_obs.copy())
    q.var_names = gene_names
    n_new = len(set(q.obs[batch_key].astype(str)) - set(ref_obs_batch_levels))
    log(f"{tag}: query carries {n_new} {batch_key} levels the reference never saw; "
        f"scArches surgery on RNA only")
    scvi.model.SCVI.prepare_query_anndata(q, mod)
    qmod = scvi.model.SCVI.load_query_data(q, mod)
    qmod.train(max_epochs=(max_epochs or None), early_stopping=True,
               plan_kwargs={"weight_decay": 0.0})
    log(f"{tag}: surgery fitted, {len(qmod.history['elbo_train'])} epochs "
        f"(reference weights frozen; protein never entered)")
    return qmod.get_latent_representation(q)


def ridge_predict(z_fit, y_fit, z_q):
    from sklearn.linear_model import Ridge
    return Ridge(alpha=1.0).fit(z_fit, y_fit).predict(z_q)


def per_marker_r(adt_q, kidx_q, pred, rng):
    """Observed-vs-predicted Spearman and the marker's own full-depth ceiling, per marker."""
    from scipy.stats import spearmanr
    out = []
    for j, k in enumerate(kidx_q):
        o = adt_q[:, k]
        c, c_half = ceiling_full_depth(o, rng)
        r = float(spearmanr(np.log1p(o), pred[:, j]).statistic)
        out.append({"r": r, "ceiling": c, "ceiling_half": c_half,
                    "mean_counts": float(o.mean()),
                    "imputability": (r / c) if c == c and c > 0 else None})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--c1-dir", default="/kaggle/input/x1",
                    help="x1's output dir: Stephenson, 192 ADT x 2061 genes")
    ap.add_argument("--c2-dir", required=True,
                    help="x5a's output dir: cohort 2 in x1's gene space")
    ap.add_argument("--crosswalk", required=True)
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--batch-key", default="sample_id")
    ap.add_argument("--donor-key", default="patient_id")
    ap.add_argument("--max-epochs", type=int, default=14,
                    help="pinned to x3/x4/x4b so every number in this project is comparable")
    ap.add_argument("--donors-per-side", type=int, default=18,
                    help="K for the matched arm; 18 is cohort 2's evidenced donor count, "
                         "and the K that x4b measured the yardstick at")
    ap.add_argument("--arms", default="matched,full")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    arms = [s.strip() for s in a.arms.split(",") if s.strip()]
    rng = np.random.default_rng(a.seed)
    os.makedirs(a.outdir, exist_ok=True)

    # --- features and the frozen marker table (cohort 1 side) ---------------------------
    c1_adt_names, c1_gene_names = read_feature_names(a.c1_dir)
    table = build_marker_table(a.crosswalk, c1_adt_names, c1_gene_names)
    inc = [t for t in table if t["status"] == "included"]
    log(f"markers: {len(inc)} included, {len(table)-len(inc)} excluded (frozen decisions)")

    # --- cohort 2 features, and the annotation partition --------------------------------
    c2_adt_names, c2_gene_names = read_feature_names(a.c2_dir)
    gh, grows = read_tsv(os.path.join(a.c2_dir, "gene_subset_features.tsv"))
    if "present_in_cohort2" not in gh:
        raise SystemExit("cohort 2's gene_subset_features.tsv has no present_in_cohort2 "
                         "column; x5 refuses to guess which genes cohort 2 can see")
    present = {n: (p == "1") for n, p in zip(col(gh, grows, "name"),
                                             col(gh, grows, "present_in_cohort2"))}
    n_absent_genes = sum(1 for v in present.values() if not v)
    if c2_gene_names != c1_gene_names:
        raise SystemExit("cohort 2's gene space is not cohort 1's gene space, in order; "
                         "scArches surgery requires identical var_names")
    log(f"gene space: {len(c1_gene_names)} genes, identical and in order; "
        f"{n_absent_genes} absent from cohort 2 (x5a found 52)")

    cwh, cwrows = read_tsv(a.crosswalk)
    file_to_our = {}
    for r in cwrows:
        rec = dict(zip(cwh, r))
        if rec.get("file_name") and rec.get("our_name"):
            file_to_our[rec["file_name"]] = rec["our_name"]
    clean, partial, absent, no_adt = annotation_partition(inc, present, set(c2_adt_names),
                                                          file_to_our)
    by_rule = {}
    for t in clean + partial + absent:
        by_rule[t["c2_adt_match_rule"]] = by_rule.get(t["c2_adt_match_rule"], 0) + 1
    log(f"ADT NAME RESOLUTION cohort1 -> cohort2: {by_rule} "
        f"(cohort 1 uses the crosswalk's file_name, cohort 2 its our_name)")
    log(f"ANNOTATION PARTITION of the {len(inc)} included markers:")
    log(f"  clean   (all cognate genes present in cohort 2): {len(clean)}  <- headline")
    log(f"  partial (some present, composite markers)      : {len(partial)}")
    log(f"  absent  (no cognate gene present in cohort 2)  : {len(absent)}")
    log(f"  no ADT  (marker not in cohort 2's 140 features): {len(no_adt)}")
    for t in partial + absent:
        log(f"    {t['marker']:16s} {t['c2_annotation']:7s} present={t['genes_present_c2']} "
            f"absent={t['genes_absent_c2']}")
    for t in no_adt:
        log(f"    {t['marker']:16s} not among cohort 2's deposited ADT features")
    if not clean:
        raise SystemExit("no annotation-clean marker survives; the headline would be "
                         "entirely an annotation artifact")

    # --- cohort 1 donors and the two disjoint K-donor subsets ---------------------------
    mh1, n1_meta, levels1 = scan_meta(os.path.join(a.c1_dir, "cell_meta.tsv"),
                                      [a.batch_key, a.donor_key])
    donors = levels1[a.donor_key]
    mh1, mr1 = read_tsv(os.path.join(a.c1_dir, "cell_meta.tsv"))
    batch1 = np.array(col(mh1, mr1, a.batch_key))
    donor1 = np.array(col(mh1, mr1, a.donor_key))
    cnt = {}
    for d in donor1:
        cnt[d] = cnt.get(d, 0) + 1
    K = a.donors_per_side
    if 2 * K > len(donors):
        raise SystemExit(f"need {2*K} donors for two disjoint sides of {K}, "
                         f"only {len(donors)} exist")
    # x4b's geometry exactly: subsample 2K donors first, THEN split them K/K.
    # equal_size_donor_split closes a side at K and sends the rest to the other side, so
    # handing it all 130 donors would pile 112 onto one side. x4b avoided this by
    # subsampling; the yardstick this arm is compared against was measured that way, so
    # this arm must be built that way too.
    sub = list(rng.choice(np.array(donors), size=4 * K, replace=False))
    # halve, then halve each half: equal_size_donor_split balances cell count and pins the
    # cardinality, and nesting it keeps x4b's exact rule at every level.
    hL, hR, _, _ = equal_size_donor_split(sub, [cnt[d] for d in sub], rng, 2 * K)
    hL, hR = sorted(hL), sorted(hR)
    sA, sB, _, _ = equal_size_donor_split(hL, [cnt[d] for d in hL], rng, K)
    sC, sD, _, _ = equal_size_donor_split(hR, [cnt[d] for d in hR], rng, K)
    subsets = {"S_A": sA, "S_B": sB, "S_C": sC, "S_D": sD}
    masks = {k: np.fromiter((d in v for d in donor1), bool, len(donor1))
             for k, v in subsets.items()}
    for k, v in subsets.items():
        assert len(v) == K, f"{k} has {len(v)} donors, not K={K}"
    for i, k1n in enumerate(subsets):
        for k2n in list(subsets)[i + 1:]:
            assert not (subsets[k1n] & subsets[k2n]), f"{k1n} and {k2n} share a donor"
    mA, mB, mC, mD = (masks["S_A"], masks["S_B"], masks["S_C"], masks["S_D"])
    log(f"cohort 1: {n1_meta:,} cells, {len(donors)} donors; four disjoint subsets of {K}:")
    for k in subsets:
        log(f"   {k}: {K} donors / {int(masks[k].sum()):,} cells")

    # --- cohort 2 metadata --------------------------------------------------------------
    mh2, n2_meta, levels2 = scan_meta(os.path.join(a.c2_dir, "cell_meta.tsv"),
                                      [a.batch_key])
    log(f"cohort 2: {n2_meta:,} cells, {len(levels2[a.batch_key])} {a.batch_key} levels "
        f"(multiplexed pools; no per-cell donor column exists)")
    if a.donor_key in mh2:
        log(f"NOTE: cohort 2 unexpectedly has a {a.donor_key} column; not used, because the "
            f"deposit carries no per-cell donor assignment")

    if a.dry_run:
        json.dump({"n_cells_c1": int(n1_meta), "n_cells_c2": int(n2_meta),
                   "donors_c1": len(donors), "K": K,
                   "subsets": {k: sorted(v) for k, v in subsets.items()},
                   "cells": {k: int(m.sum()) for k, m in masks.items()},
                   "n_genes_absent_c2": n_absent_genes,
                   "markers": {"clean": [t["marker"] for t in clean],
                               "partial": [t["marker"] for t in partial],
                               "absent": [t["marker"] for t in absent],
                               "no_adt": [t["marker"] for t in no_adt]}},
                  open(os.path.join(a.outdir, "x5_plan.json"), "w"), indent=2)
        log("dry run: partition and split settled, stopping before any training")
        return 0

    # --- matrices -------------------------------------------------------------------------
    adt1, genes1 = load_matrices(a.c1_dir, n1_meta, c1_adt_names, c1_gene_names)
    adt2, genes2 = load_matrices(a.c2_dir, n2_meta, c2_adt_names, c2_gene_names)

    import pandas as pd
    obs1 = pd.DataFrame({a.batch_key: pd.Categorical(batch1)})
    mh2f, mr2 = read_tsv(os.path.join(a.c2_dir, "cell_meta.tsv"))
    batch2 = np.array(col(mh2f, mr2, a.batch_key))
    obs2 = pd.DataFrame({a.batch_key: pd.Categorical(batch2)})

    # marker order is fixed once, by the clean/partial/absent partition, and every arm uses
    # the same order so the r-vectors are aligned by construction rather than by zip()
    scored = clean + partial + absent          # no_adt cannot be scored in cohort 2 at all
    k1 = [c1_adt_names.index(t["marker"]) for t in scored]
    k2 = [c2_adt_names.index(t["c2_adt_name"]) for t in scored]
    log(f"scoring {len(scored)} markers in both cohorts "
        f"({len(clean)} of them annotation-clean)")

    from scipy.stats import spearmanr
    out = {"n_cells_c1": int(n1_meta), "n_cells_c2": int(n2_meta),
           "n_donors_c1": len(donors), "K": K, "arms": arms,
           "max_epochs": a.max_epochs, "seed": a.seed,
           "subsets": {k: sorted(v) for k, v in subsets.items()},
           "n_genes_absent_c2": n_absent_genes,
           "annotation_partition": {
               "clean": [t["marker"] for t in clean],
               "c2_adt_names": {t["marker"]: t["c2_adt_name"]
                                for t in clean + partial + absent},
               "partial": [{"marker": t["marker"], "present": t["genes_present_c2"],
                            "absent": t["genes_absent_c2"]} for t in partial],
               "absent": [{"marker": t["marker"], "wanted": t["genes"]} for t in absent],
               "no_adt_in_cohort2": [t["marker"] for t in no_adt]},
           "controls": {}, "results": {}}

    def dump():
        with open(os.path.join(a.outdir, "x5_cross_cohort.json"), "w") as fh:
            json.dump(out, fh, indent=2)

    def headline(name, va, vb, label_a, label_b):
        """Spearman on annotation-clean markers only, plus the all-marker figure."""
        nclean = len(clean)
        s_clean = float(spearmanr(va[:nclean], vb[:nclean]).statistic)
        s_all = float(spearmanr(va, vb).statistic)
        out["controls"][f"spearman_clean_{name}"] = s_clean
        out["controls"][f"spearman_allmarkers_{name}"] = s_all
        out["controls"][f"n_clean_{name}"] = nclean
        log("=" * 78)
        log(f"{name}: Spearman({label_a}, {label_b})")
        log(f"   clean markers only (n={nclean})  = {s_clean:+.3f}   <- the number that counts")
        log(f"   all scored markers (n={len(va)}) = {s_all:+.3f}   "
            f"(gap = the annotation artifact)")
        log("=" * 78)
        return s_clean

    # ---------------- MATCHED ARM: the headline -----------------------------------------
    r_within = None
    if "matched" in arms:
        def ref_and_score(fit_mask, fit_tag, queries):
            """One reference fit, then one surgery per query. Queries are (tag, genes, obs,
            adt, kidx) and come back as per-marker records in the fixed marker order."""
            mod, tr, z = fit_reference(genes1, c1_gene_names, obs1, a.batch_key,
                                       fit_mask, a.max_epochs, fit_tag)
            levels = set(tr.obs[a.batch_key].astype(str))
            y_fit = np.log1p(adt1[fit_mask][:, k1])
            got = {}
            for tag, qg, qo, qadt, qk in queries:
                zq = score_query(mod, levels, qg, c1_gene_names, qo, a.batch_key,
                                 a.max_epochs, tag)
                got[tag] = per_marker_r(qadt, qk, ridge_predict(z, y_fit, zq), rng)
                log(f"{tag} scored: {qadt.shape[0]:,} cells")
            del mod, tr, z
            return got

        gA = ref_and_score(mA, "S_A ref", [
            ("S_A->S_B", genes1[mB], obs1.loc[mB].reset_index(drop=True),
             adt1[mB], k1)])
        # S_C's fit serves BOTH the second within-cohort vector and the cross-cohort one,
        # which is what makes the four-subset design cost no more than the two-subset one.
        gC = ref_and_score(mC, "S_C ref", [
            ("S_C->S_D", genes1[mD], obs1.loc[mD].reset_index(drop=True),
             adt1[mD], k1),
            ("S_C->cohort2", genes2, obs2, adt2, k2)])

        y1, y2, cross = gA["S_A->S_B"], gC["S_C->S_D"], gC["S_C->cohort2"]
        r_within = [d["r"] for d in y1]
        r_y2 = [d["r"] for d in y2]
        r_cross = [d["r"] for d in cross]
        out["results"]["matched"] = [
            {"marker": t["marker"], "genes": t["genes"],
             "c2_annotation": t["c2_annotation"], "composite": t["composite"],
             "r_y1_within": w["r"], "r_y2_within": v["r"], "r_cross_c2": c["r"],
             "ceiling_y1": w["ceiling"], "ceiling_c2": c["ceiling"],
             "imputability_y1": w["imputability"],
             "imputability_cross_c2": c["imputability"],
             "mean_counts_c1": w["mean_counts"], "mean_counts_c2": c["mean_counts"]}
            for t, w, v, c in zip(scored, y1, y2, cross)]

        yard = headline("inrun_yardstick", np.array(r_within), np.array(r_y2),
                        "y1 (S_A->S_B)", "y2 (S_C->S_D)")
        s_head = headline("matched", np.array(r_within), np.array(r_cross),
                          "y1 (S_A->S_B)", "r_cross (S_C->cohort2)")
        out["controls"]["median_r_y1_clean"] = float(np.median(r_within[:len(clean)]))
        out["controls"]["median_r_y2_clean"] = float(np.median(r_y2[:len(clean)]))
        out["controls"]["median_r_cross_clean"] = float(np.median(r_cross[:len(clean)]))
        for nm, vals, kk in (("y1_within", y1, k1), ("y2_within", y2, k1),
                             ("cross_c2", cross, k2)):
            mc = [d["mean_counts"] for d in vals]
            rr = [d["r"] for d in vals]
            dv = float(spearmanr(rr, mc).statistic)
            out["controls"][f"spearman_r_vs_mean_counts_{nm}"] = dv
            log(f"CONTROL depth  r vs mean counts, {nm} = {dv:+.3f}   "
                f"(x3 arm B: +0.191; x2 leaked: +0.791)")

        log("")
        log("PRE-REGISTERED READ (fixed before this run; see the module docstring):")
        log("   external threshold from x4b at K=18: median 0.931, floor 0.903.")
        log("   materially below 0.90 = cohort effect; 0.90-0.93 = indistinguishable from")
        log("   same-cohort reproducibility (a NULL, not a weak positive); above 0.93 =")
        log("   readability travels. AND: if the in-run yardstick is itself below 0.90 the")
        log("   design has no discriminating power and x5 is UNINTERPRETABLE, not a")
        log("   cohort effect.")
        if yard < 0.90:
            verdict = "uninterpretable_yardstick_too_low"
        elif s_head < 0.90:
            verdict = "cohort_effect"
        elif s_head <= 0.93:
            verdict = "indistinguishable_null"
        else:
            verdict = "travels"
        out["controls"]["prereg_verdict_matched"] = verdict
        log(f"   in-run yardstick {yard:+.3f} | cross-cohort {s_head:+.3f}  ->  {verdict}")
        log(f"   gap (yardstick - cross) = {yard - s_head:+.3f}; this is the cohort term,")
        log("   measured against the same estimator on the same cells with no shared data.")
        dump()
        log("partial results written; the headline survives a later timeout")

    # ---------------- FULL ARM: secondary, not yardstick-matched -------------------------
    if "full" in arms:
        allm = np.ones(len(donor1), bool)
        modF, trF, zF = fit_reference(genes1, c1_gene_names, obs1, a.batch_key, allm,
                                      a.max_epochs, "full ref")
        refF_levels = set(trF.obs[a.batch_key].astype(str))
        z2f = score_query(modF, refF_levels, genes2, c1_gene_names, obs2, a.batch_key,
                          a.max_epochs, "full->cohort2")
        p2f = ridge_predict(zF, np.log1p(adt1[:, k1]), z2f)
        crossf = per_marker_r(adt2, k2, p2f, rng)
        out["results"]["full"] = [
            {"marker": t["marker"], "c2_annotation": t["c2_annotation"],
             "r_cross_c2_full": c["r"], "ceiling_c2": c["ceiling"],
             "imputability_cross_c2_full": c["imputability"]}
            for t, c in zip(scored, crossf)]
        rf = [d["r"] for d in crossf]
        out["controls"]["median_r_cross_full_clean"] = float(np.median(rf[:len(clean)]))
        if r_within is not None:
            headline("full_vs_y1", np.array(r_within), np.array(rf),
                     "y1 (S_A->S_B)", f"r_cross_full (all {len(donors)} donors -> cohort2)")
            log("   NOTE: the full reference contains S_A, so this figure shares both cells")
            log("   and fit noise with y1. It is NOT comparable to the in-run yardstick or")
            log("   to x4b's 0.93. Secondary, descriptive, best-powered. Not the headline.")
        mc = [d["mean_counts"] for d in crossf]
        out["controls"]["spearman_r_vs_mean_counts_cross_full"] = float(spearmanr(rf, mc).statistic)
        dump()

    dump()
    if "matched" in arms:
        rows = sorted(out["results"]["matched"],
                      key=lambda d: -(d["r_y1_within"] + d["r_cross_c2"]))
        log("")
        log("top markers by (y1 + cross):")
        for d in rows[:12]:
            log(f"  {d['marker']:16s} {d['c2_annotation']:7s} "
                f"y1={d['r_y1_within']:+.3f} y2={d['r_y2_within']:+.3f} "
                f"cross={d['r_cross_c2']:+.3f}")
        log("")
        log("markers excluded from the headline for annotation reasons "
            "(their cross number is an annotation artifact, not a cohort effect):")
        for d in out["results"]["matched"]:
            if d["c2_annotation"] != "clean":
                log(f"  {d['marker']:16s} {d['c2_annotation']:7s} "
                    f"y1={d['r_y1_within']:+.3f} cross={d['r_cross_c2']:+.3f}")
    log("wrote x5_cross_cohort.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
