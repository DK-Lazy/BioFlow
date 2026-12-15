#!/usr/bin/env python3
"""x4: is the per-marker readability estimate reproducible across DISJOINT DONORS?

Why this file exists
--------------------
x3 removed the leakage that invalidated x2, and arm B (scVI on RNA alone -> latent ->
ridge to log1p(protein), protein never entering the model) is the surviving measurement.
Two things in the x3 output say x4 has to happen before anything cross-cohort.

1.  **The atlas control could not be run, and was misread as a failure.**
    x3 printed `Spearman(atlas rna_r, r_B) = -0.420` against a pre-registered "must be
    positive". But that correlation is over the 14 markers shared with the atlas, and at
    n=14 its 95 % CI is [-0.777, +0.143] (p = 0.135). It does not exclude zero, it does
    not exclude a strong positive, and it does not exclude a strong negative. The gate had
    no power; reading -0.420 as a refutation is as wrong as reading it as a confirmation.
    Arm A's -0.644 (p = 0.013) is significant, but arm A still tracks ADT depth at +0.472
    (p = 3e-7), so arm A is not the measurement -- exactly the outcome x3 said it would
    accept ("if A stays inflated, zeroing is out-of-distribution and B is the measurement").

    Beyond power, the atlas comparison is structurally unable to answer this project's
    question. The atlas's `rna_r` was produced by a different estimator on different data.
    A difference between it and arm B confounds cohort with method, and no sample size
    fixes that. The cross-cohort comparison has to be the SAME estimator on both sides.

2.  **x3's holdout was random over cells, not over donors.** The 64,736 held-out cells came
    from the same 130 patients as the training cells, so arm B's ridge was applied to new
    cells of donors it had already seen. That estimates within-donor interpolation. The
    claim the project wants to make is about transfer to *other people* -- which is what a
    second cohort is. Measured the way x3 measured it, the within-cohort number is not
    comparable to any cross-cohort number, because only one of the two is donor-blocked.

What this measures
------------------
The 130 patients are split into two disjoint halves, H1 and H2, balanced on cell count.
Arm B is then fitted twice, each time seeing only one half's donors:

    fit on H1's cells  ->  score on H2's cells  ->  r_1to2[marker]
    fit on H2's cells  ->  score on H1's cells  ->  r_2to1[marker]

Both are donor-blocked out-of-sample estimates and they share no donor. So

    Spearman(r_1to2, r_2to1)  over the 107 markers

is the reproducibility of the per-marker estimate across disjoint sets of people, measured
with the identical pipeline on both sides and with n = 107 rather than 14. That number is
the yardstick: no cross-cohort correlation can be read as "cohort effect" until it is
compared against how well the measurement reproduces across donors WITHIN one cohort.

This is a go/no-go, and both outcomes are informative:
  * high reproducibility -> the per-marker estimate is a real, stable quantity, and a low
    cross-cohort correlation later would then be a genuine cohort effect -- the paper.
  * low reproducibility  -> the per-marker estimate is donor-set noise, and no cross-cohort
    comparison can mean anything. The project stops here rather than after a second cohort
    has been located and a second GPU budget spent.

Epochs are pinned to match x3 so the two are comparable. Each half therefore sees fewer
gradient steps than x3's full-data model, which makes the absolute r values here
conservative relative to x3's r_B. The headline is unaffected: both halves are treated
identically, so the between-half comparison is fair.

Two cheap audits ride along, because they need the same single pass over cell_meta.tsv and
both bear on the cohort term the project is trying to measure:
  * the missing-protein audit -- which of the 107 markers are all-zero in which samples.
    scvi warned about this in x2 and x3 and `override_missing_proteins` was deliberately
    left unset. A marker absent from a subset of donors loads onto the cohort term.
  * the COVID/control split, read from Status_on_day_collection_summary. 130 patients,
    split so far unknown.

Nothing here re-opens a frozen decision. Marker membership, cognate assignment and the
Spearman-Brown ceiling all come from x2/x3 unchanged.
"""
import argparse, json, os, time
import numpy as np

T0 = time.time()
def log(m): print(f"[{time.time()-T0:7.1f}s] {m}", flush=True)

from x2_totalvi_imputability import (read_tsv, col, scan_meta, read_feature_names,
                                     build_marker_table, load_matrices)
from x3_rna_only_imputability import ceiling_full_depth


def balanced_donor_split(donors, counts, rng):
    """Split donor ids into two halves with near-equal total cell count.

    Greedy largest-first assignment to the lighter side. Deterministic given the seed:
    ties in cell count are broken by a seeded shuffle before sorting, not by donor id,
    so the split does not track anything alphabetical about the ids.
    """
    order = list(rng.permutation(len(donors)))
    order.sort(key=lambda i: -counts[i])
    h1, h2, n1, n2 = [], [], 0, 0
    for i in order:
        if n1 <= n2:
            h1.append(donors[i]); n1 += counts[i]
        else:
            h2.append(donors[i]); n2 += counts[i]
    return set(h1), set(h2), n1, n2


def fit_predict_armB(genes, gene_names, adt, kidx, obs, batch_key, fit_mask, score_mask,
                     max_epochs, tag):
    """Arm B exactly as x3 defines it, but fitted only on `fit_mask` cells.

    Why there is a surgery step here and not in x3
    ----------------------------------------------
    x3 held out random CELLS, so every held-out cell came from a `sample_id` the model had
    already seen and `get_latent_representation` just worked. Holding out DONORS breaks
    that: the scoring half's samples are categories absent from the trained model's
    registry, and scvi refuses the transfer outright --

        ValueError: Category AP1 not found in source registry.

    This is not an accident of the split; it is the cross-cohort problem arriving early.
    A second cohort is, by definition, entirely unseen batches. So the fix has to be the
    one the cross-cohort step will also use, or the yardstick would be measured with a
    different estimator than the thing it is meant to calibrate.

    The fix is scArches surgery: `prepare_query_anndata` pads the registry with the unseen
    categories and `load_query_data` freezes the reference weights, leaving only the new
    batch embeddings free. Those are then fitted on the scoring half's **RNA alone**. The
    reference latent space is unchanged, so the ridge -- which is still fitted only on the
    fitting half's donors -- is applied in the space it was learned in.

    This does not reintroduce the x2 leak. Protein never enters any model at any point:
    not the reference fit, not the surgery, not the embedding of the scored cells. The
    only thing taken from the scoring half is its gene counts, which is exactly what one
    has for a new cohort.
    """
    import anndata as ad, scvi
    import scipy.sparse as sp
    from sklearn.linear_model import Ridge
    rad = ad.AnnData(X=sp.csr_matrix(genes), obs=obs.copy())
    rad.var_names = gene_names
    tr = rad[fit_mask].copy()
    scvi.model.SCVI.setup_anndata(tr, batch_key=batch_key)
    mod = scvi.model.SCVI(tr)
    mod.train(max_epochs=(max_epochs or None), early_stopping=True)
    log(f"{tag}: scVI trained on {int(fit_mask.sum()):,} cells, "
        f"{len(mod.history['elbo_train'])} epochs")
    z_fit = mod.get_latent_representation(tr)

    q = rad[score_mask].copy()
    n_new = len(set(q.obs[batch_key].astype(str)) - set(tr.obs[batch_key].astype(str)))
    log(f"{tag}: scoring half carries {n_new} {batch_key} levels the model never saw; "
        f"running scArches surgery on RNA only")
    scvi.model.SCVI.prepare_query_anndata(q, mod)
    qmod = scvi.model.SCVI.load_query_data(q, mod)
    qmod.train(max_epochs=(max_epochs or None), early_stopping=True,
               plan_kwargs={"weight_decay": 0.0})
    log(f"{tag}: surgery fitted, {len(qmod.history['elbo_train'])} epochs "
        f"(reference weights frozen; protein never entered)")
    z_sc = qmod.get_latent_representation(q)

    y_fit = np.log1p(adt[fit_mask][:, kidx])
    rid = Ridge(alpha=1.0).fit(z_fit, y_fit)
    log(f"{tag}: ridge fitted on {int(fit_mask.sum()):,} cells; "
        f"scoring {int(score_mask.sum()):,} cells of donors it has never seen")
    return rid.predict(z_sc)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--indir", default="/kaggle/input/x1")
    ap.add_argument("--crosswalk", required=True)
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--x3", default="", help="x3_imputability.json, to quantify how much "
                                             "x3's cell-random holdout inflated r_B")
    ap.add_argument("--batch-key", default="sample_id")
    ap.add_argument("--donor-key", default="patient_id")
    ap.add_argument("--status-key", default="Status_on_day_collection_summary")
    ap.add_argument("--max-epochs", type=int, default=14,
                    help="pinned to x3's value so the two runs are comparable")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    os.makedirs(a.outdir, exist_ok=True)

    adt_names, gene_names = read_feature_names(a.indir)
    table = build_marker_table(a.crosswalk, adt_names, gene_names)
    inc = [t for t in table if t["status"] == "included"]
    keep = [t["marker"] for t in inc]
    kidx = [adt_names.index(m) for m in keep]
    log(f"markers: {len(inc)} included, {len(table)-len(inc)} excluded")

    mh, n_meta, levels = scan_meta(os.path.join(a.indir, "cell_meta.tsv"),
                                   [a.batch_key, a.donor_key])
    donors = levels[a.donor_key]
    log(f"cell_meta: {n_meta} rows; {len(levels[a.batch_key])} {a.batch_key}, "
        f"{len(donors)} {a.donor_key}")

    mh, mr = read_tsv(os.path.join(a.indir, "cell_meta.tsv"))
    batch = np.array(col(mh, mr, a.batch_key))
    donor = np.array(col(mh, mr, a.donor_key))

    # --- audit 2: the COVID/control split, from the file -------------------------------
    status_summary = {}
    if a.status_key in mh:
        st = col(mh, mr, a.status_key)
        per_donor = {}
        for d, s in zip(donor, st):
            per_donor.setdefault(d, set()).add(s)
        tally = {}
        for d, ss in per_donor.items():
            k = "|".join(sorted(ss))
            tally[k] = tally.get(k, 0) + 1
        status_summary = dict(sorted(tally.items(), key=lambda kv: -kv[1]))
        log(f"STATUS ({a.status_key}) by donor: {status_summary}")
    else:
        log(f"STATUS: column {a.status_key!r} not in cell_meta.tsv; "
            f"columns are {mh}")

    cnt = {}
    for d in donor:
        cnt[d] = cnt.get(d, 0) + 1
    counts = [cnt[d] for d in donors]
    h1, h2, n1, n2 = balanced_donor_split(donors, counts, rng)
    m1 = np.fromiter((d in h1 for d in donor), bool, len(donor))
    m2 = ~m1
    log(f"donor split: H1 {len(h1)} donors / {int(m1.sum()):,} cells   "
        f"H2 {len(h2)} donors / {int(m2.sum()):,} cells   (no donor is in both)")
    assert not (h1 & h2), "donor appears in both halves"

    if a.dry_run:
        log("dry run: stopping before training")
        json.dump({"donors": len(donors), "h1": sorted(h1), "h2": sorted(h2),
                   "n_cells_h1": int(m1.sum()), "n_cells_h2": int(m2.sum()),
                   "status_by_donor": status_summary},
                  open(os.path.join(a.outdir, "x4_split.json"), "w"), indent=2)
        return 0

    adt, genes = load_matrices(a.indir, n_meta, adt_names, gene_names)

    # --- audit 1: markers all-zero in whole samples -------------------------------------
    samples = sorted(set(batch))
    sidx = {s: i for i, s in enumerate(samples)}
    bi = np.fromiter((sidx[b] for b in batch), np.int32, len(batch))
    missing = {}
    for j, m in enumerate(keep):
        v = adt[:, kidx[j]]
        tot = np.bincount(bi, weights=v, minlength=len(samples))
        zero = [samples[i] for i in range(len(samples)) if tot[i] == 0]
        if zero:
            missing[m] = zero
    log(f"MISSING-PROTEIN AUDIT: {len(missing)} of {len(keep)} markers are all-zero in at "
        f"least one of the {len(samples)} samples")
    for m, z in sorted(missing.items(), key=lambda kv: -len(kv[1]))[:15]:
        log(f"  {m:16s} zero in {len(z):3d} samples")

    import pandas as pd
    obs = pd.DataFrame({a.batch_key: pd.Categorical(batch)})

    from scipy.stats import spearmanr
    p_2 = fit_predict_armB(genes, gene_names, adt, kidx, obs, a.batch_key, m1, m2,
                           a.max_epochs, "H1->H2")
    p_1 = fit_predict_armB(genes, gene_names, adt, kidx, obs, a.batch_key, m2, m1,
                           a.max_epochs, "H2->H1")

    results = []
    for j, t in enumerate(inc):
        m = t["marker"]
        o2 = adt[m2][:, kidx[j]]
        o1 = adt[m1][:, kidx[j]]
        c2, _ = ceiling_full_depth(o2, rng)
        c1, _ = ceiling_full_depth(o1, rng)
        r12 = float(spearmanr(np.log1p(o2), p_2[:, j]).statistic)
        r21 = float(spearmanr(np.log1p(o1), p_1[:, j]).statistic)
        results.append({
            "marker": m, "genes": t["genes"], "composite": t["composite"],
            "mean_counts": float(np.concatenate([o1, o2]).mean()),
            "n_samples_all_zero": len(missing.get(m, [])),
            "ceiling_h2": c2, "ceiling_h1": c1,
            "r_1to2": r12, "r_2to1": r21,
            "imputability_1to2": (r12 / c2) if c2 == c2 and c2 > 0 else None,
            "imputability_2to1": (r21 / c1) if c1 == c1 and c1 > 0 else None,
            "abs_diff_r": abs(r12 - r21),
        })

    mc = [r["mean_counts"] for r in results]
    v12 = [r["r_1to2"] for r in results]
    v21 = [r["r_2to1"] for r in results]
    ctrl = {
        "spearman_r1to2_vs_r2to1": float(spearmanr(v12, v21).statistic),
        "pearson_r1to2_vs_r2to1": float(np.corrcoef(v12, v21)[0, 1]),
        "spearman_r1to2_vs_mean_counts": float(spearmanr(v12, mc).statistic),
        "spearman_r2to1_vs_mean_counts": float(spearmanr(v21, mc).statistic),
        "median_r_1to2": float(np.median(v12)),
        "median_r_2to1": float(np.median(v21)),
        "median_abs_diff_r": float(np.median([r["abs_diff_r"] for r in results])),
    }
    log("")
    log("=" * 78)
    log(f"HEADLINE  reproducibility across disjoint donors over {len(results)} markers:")
    log(f"          Spearman(r_1to2, r_2to1) = {ctrl['spearman_r1to2_vs_r2to1']:+.3f}   "
        f"Pearson = {ctrl['pearson_r1to2_vs_r2to1']:+.3f}")
    log(f"          median r: H1->H2 {ctrl['median_r_1to2']:.3f}   "
        f"H2->H1 {ctrl['median_r_2to1']:.3f}   median |diff| "
        f"{ctrl['median_abs_diff_r']:.3f}")
    log("          This is the yardstick. A cross-cohort correlation is only evidence of a")
    log("          COHORT effect if it is materially below this number; if it is near it,")
    log("          readability travels, and if this number is itself low there is nothing")
    log("          to compare because the per-marker estimate is donor-set noise.")
    log("=" * 78)
    for arm, v in (("1to2", v12), ("2to1", v21)):
        log(f"CONTROL depth r_{arm} vs mean counts = "
            f"{ctrl[f'spearman_r{arm}_vs_mean_counts']:+.3f}   "
            f"(x3 arm B cell-random: +0.191; x2 leaked: +0.791)")

    if a.x3 and os.path.exists(a.x3):
        x3 = json.load(open(a.x3))
        rb = {d["marker"]: d.get("r_B") for d in x3["results"] if d.get("r_B") is not None}
        sh = [(rb[r["marker"]], r) for r in results if r["marker"] in rb]
        if sh:
            x = [u for u, _ in sh]
            for arm, keyn in (("1to2", "r_1to2"), ("2to1", "r_2to1")):
                y = [d[keyn] for _, d in sh]
                s = float(spearmanr(x, y).statistic)
                ctrl[f"spearman_x3rB_vs_r{arm}"] = s
                ctrl[f"median_drop_x3rB_minus_r{arm}"] = float(np.median(np.array(x) - np.array(y)))
                log(f"VS x3  Spearman(x3 r_B, r_{arm}) = {s:+.3f} over {len(sh)} markers; "
                    f"median drop {ctrl[f'median_drop_x3rB_minus_r{arm}']:+.3f}  "
                    f"(how much x3's cell-random holdout inflated it)")

    results.sort(key=lambda d: -min(d["r_1to2"], d["r_2to1"]))
    out = {"n_cells": int(n_meta), "n_donors": len(donors),
           "n_donors_h1": len(h1), "n_donors_h2": len(h2),
           "n_cells_h1": int(m1.sum()), "n_cells_h2": int(m2.sum()),
           "donors_h1": sorted(h1), "donors_h2": sorted(h2),
           "batch_key": a.batch_key, "donor_key": a.donor_key,
           "max_epochs": a.max_epochs, "seed": a.seed,
           "status_by_donor": status_summary,
           "missing_protein_audit": {k: v for k, v in missing.items()},
           "n_samples": len(samples),
           "controls": ctrl, "results": results}
    with open(os.path.join(a.outdir, "x4_donor_split.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    log("")
    for d in results[:10]:
        log(f"  {d['marker']:16s} r_1to2={d['r_1to2']:+.3f} r_2to1={d['r_2to1']:+.3f} "
            f"|diff|={d['abs_diff_r']:.3f}")
    log(f"wrote x4_donor_split.json: {len(results)} markers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
