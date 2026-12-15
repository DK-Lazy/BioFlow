#!/usr/bin/env python3
"""x3: RNA-only protein imputability, with the leakage that invalidated x2 removed.

Why this file exists
--------------------
x2 (Kaggle notebook7f192fac9f, 2026-12-15 07:29 UTC) ran to completion and its numbers are
NOT usable. totalVI's encoder takes concat(RNA, protein); `get_normalized_expression` was
handed `adata[mask]` with the held-out cells' own protein counts still in `.obsm`, so the
"denoised" protein was reconstructed partly from the protein it was being scored against.
Holding out whole cells stops the model FITTING on them; it does not stop the protein being
an INPUT at inference.

Three independent signatures in the x2 output, all consistent and none explainable by a
genuine cohort effect:
  * Spearman(r_raw, mean ADT counts) = 0.791 over 107 markers -- the score tracks ADT
    sequencing depth.
  * Against the protein_liability atlas's independent RNA-predictability estimate on the 14
    shared markers, Spearman = -0.675 (raw) / -0.798 (ceiling-normalised). A valid measure
    of the same construct is positive; near zero would be a cohort effect; strongly negative
    is a different quantity.
  * CD5 (atlas rna_r 0.118, rna_gain -0.078) scored 0.875; CD52 (0.133, -0.037) scored
    0.841. Both are high-count markers whose RNA is known not to predict their protein.

x2 is kept unmodified as the record of that run.

A second, smaller defect, fixed here: x2's ceiling is the split-half correlation of two
HALF-depth copies, which estimates the reliability of a half-depth measurement, not of the
full-depth one it is divided into. It needs the Spearman-Brown step
    r_full = 2 * r_half / (1 + r_half)
Without it the ceiling is biased low and imputability biased high: 87 of 107 markers came
out above 1.0, i.e. predicted better than the protein predicts itself.

What this measures
------------------
Two arms on the SAME held-out cells, because the fix itself needs testing rather than
assuming:

  A  totalvi_zeroed : totalVI as in x2, but the held-out cells' protein is set to zero
     before inference, so the encoder cannot read it. Cheap, but zero protein is
     out-of-distribution for an encoder trained only on cells that had protein.
  B  rna_latent     : scVI on RNA ALONE -> latent z for held-out cells (protein never
     enters the model at any point) -> ridge from z to log1p(protein), fitted on TRAIN
     cells only, applied to held-out cells. No leakage by construction.

If A and B agree, leakage was the whole story and the totalVI path is sound once the
protein is withheld. If A stays inflated, zeroing is out-of-distribution and B is the
measurement. Either way the run decides it instead of the author guessing.

The pass/fail control is printed by the script, not left to the reader: Spearman against
mean ADT counts (should collapse from 0.79) and against the atlas's rna_r on the shared
markers (should turn positive).

Marker membership and cognate assignment are unchanged from x2 and are still read from
crosswalk/our_panel_to_file.tsv plus the frozen decision table in
review/x2_ambiguous_marker_decisions_20261215.md. No decision is re-opened here.
"""
import argparse, json, os, time
import numpy as np

T0 = time.time()
def log(m): print(f"[{time.time()-T0:7.1f}s] {m}", flush=True)

from x2_totalvi_imputability import (EXCLUDE, COGNATE_OVERRIDE, SENSITIVITY, COMPOSITE,
                                     read_tsv, col, scan_meta, read_feature_names,
                                     build_marker_table, load_matrices)


def ceiling_full_depth(counts, rng):
    """Split-half reliability, Spearman-Brown corrected to full depth.

    Binomially halving gives the reliability of a HALF-depth measurement. The quantity the
    imputability is divided into is the FULL-depth one, so the half-depth figure must be
    stepped up by Spearman-Brown. This is the step x2 omitted.
    """
    from scipy.stats import spearmanr
    c = np.rint(counts).astype(np.int64)
    a = rng.binomial(c, 0.5)
    b = c - a
    r_half = float(spearmanr(np.log1p(a), np.log1p(b)).statistic)
    if not np.isfinite(r_half) or r_half <= 0:
        return float("nan"), r_half
    return 2.0 * r_half / (1.0 + r_half), r_half


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--indir", default="/kaggle/input/x1")
    ap.add_argument("--crosswalk", required=True)
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--atlas", default="", help="rna_atlas_reliable_markers.tsv, for the control")
    ap.add_argument("--batch-key", default="sample_id")
    ap.add_argument("--donor-key", default="patient_id")
    ap.add_argument("--max-epochs", type=int, default=0)
    ap.add_argument("--holdout-frac", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--arms", default="A,B")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    os.makedirs(a.outdir, exist_ok=True)
    arms = [s.strip() for s in a.arms.split(",") if s.strip()]

    adt_names, gene_names = read_feature_names(a.indir)
    table = build_marker_table(a.crosswalk, adt_names, gene_names)
    inc = [t for t in table if t["status"] == "included"]
    log(f"markers: {len(inc)} included, {len(table)-len(inc)} excluded  arms={arms}")

    mh, n_meta, levels = scan_meta(os.path.join(a.indir, "cell_meta.tsv"),
                                   [a.batch_key, a.donor_key])
    log(f"cell_meta: {n_meta} rows; {len(levels[a.batch_key])} {a.batch_key}, "
        f"{len(levels[a.donor_key])} {a.donor_key}")
    if a.dry_run:
        log("dry run: stopping before training")
        return 0

    adt, genes = load_matrices(a.indir, n_meta, adt_names, gene_names)
    mh, mr = read_tsv(os.path.join(a.indir, "cell_meta.tsv"))
    batch = np.array(col(mh, mr, a.batch_key))

    import anndata as ad, pandas as pd, scvi
    import scipy.sparse as sp
    keep = [t["marker"] for t in inc]
    kidx = [adt_names.index(m) for m in keep]
    obs = pd.DataFrame({a.batch_key: pd.Categorical(batch)})
    n = n_meta
    ho = rng.permutation(n)[: int(a.holdout_frac * n)]
    mask = np.zeros(n, bool); mask[ho] = True
    log(f"holdout {mask.sum():,} of {n:,} cells")
    obs_prot = adt[mask][:, kidx]

    # --- the ceiling, once; it does not depend on the arm --------------------------------
    from scipy.stats import spearmanr
    ceil, ceil_half = {}, {}
    for j, m in enumerate(keep):
        c, h = ceiling_full_depth(obs_prot[:, j], rng)
        ceil[m], ceil_half[m] = c, h
    log("ceilings computed (Spearman-Brown corrected)")

    preds = {}

    if "A" in arms:
        adata = ad.AnnData(X=sp.csr_matrix(genes), obs=obs.copy())
        adata.var_names = gene_names
        adata.obsm["protein_expression"] = pd.DataFrame(adt[:, kidx], columns=keep,
                                                        index=adata.obs_names)
        tr = adata[~mask].copy()
        scvi.model.TOTALVI.setup_anndata(tr, batch_key=a.batch_key,
                                         protein_expression_obsm_key="protein_expression")
        mod = scvi.model.TOTALVI(tr)
        mod.train(max_epochs=(a.max_epochs or None), early_stopping=True)
        log(f"A trained: {len(mod.history['elbo_train'])} epochs")
        # THE FIX: the held-out cells' protein is withheld from the encoder.
        q = adata[mask].copy()
        q.obsm["protein_expression"] = pd.DataFrame(
            np.zeros_like(np.asarray(q.obsm["protein_expression"])),
            columns=keep, index=q.obs_names)
        _, dp = mod.get_normalized_expression(q, n_samples=10, return_mean=True)
        preds["A"] = np.asarray(dp)
        log("A predicted with protein zeroed at inference")

    if "B" in arms:
        rad = ad.AnnData(X=sp.csr_matrix(genes), obs=obs.copy())
        rad.var_names = gene_names
        rtr = rad[~mask].copy()
        scvi.model.SCVI.setup_anndata(rtr, batch_key=a.batch_key)
        rmod = scvi.model.SCVI(rtr)
        rmod.train(max_epochs=(a.max_epochs or None), early_stopping=True)
        log(f"B trained: {len(rmod.history['elbo_train'])} epochs")
        z_tr = rmod.get_latent_representation(rtr)
        z_ho = rmod.get_latent_representation(rad[mask].copy())
        from sklearn.linear_model import Ridge
        y_tr = np.log1p(adt[~mask][:, kidx])
        rid = Ridge(alpha=1.0).fit(z_tr, y_tr)
        preds["B"] = rid.predict(z_ho)
        log("B predicted from the RNA-only latent; protein never entered the model")

    # --- score, and print the controls ---------------------------------------------------
    results = []
    for j, t in enumerate(inc):
        m = t["marker"]
        row = {"marker": m, "genes": t["genes"], "composite": t["composite"],
               "ceiling": ceil[m], "ceiling_halfdepth": ceil_half[m],
               "mean_counts": float(obs_prot[:, j].mean())}
        for arm in arms:
            r = float(spearmanr(np.log1p(obs_prot[:, j]), preds[arm][:, j]).statistic)
            row[f"r_{arm}"] = r
            row[f"imputability_{arm}"] = (r / ceil[m]) if ceil[m] == ceil[m] and ceil[m] > 0 else None
        results.append(row)

    mc = [r["mean_counts"] for r in results]
    ctrl = {}
    for arm in arms:
        rr = [r[f"r_{arm}"] for r in results]
        ctrl[f"spearman_r{arm}_vs_mean_counts"] = float(spearmanr(rr, mc).statistic)
        log(f"CONTROL depth  arm {arm}: Spearman(r, mean counts) = "
            f"{ctrl[f'spearman_r{arm}_vs_mean_counts']:+.3f}   (x2 leaked: +0.791)")
    if a.atlas and os.path.exists(a.atlas):
        ah, ar = read_tsv(a.atlas)
        am = {r[ah.index("marker")]: float(r[ah.index("rna_r")]) for r in ar}
        idx = {r["marker"][3:]: r for r in results}
        sh = [(am[k], idx[k]) for k in am if k in idx]
        log(f"CONTROL atlas: {len(sh)} shared markers")
        for arm in arms:
            s = float(spearmanr([x for x, _ in sh], [d[f"r_{arm}"] for _, d in sh]).statistic)
            ctrl[f"spearman_r{arm}_vs_atlas_rna_r"] = s
            log(f"CONTROL atlas  arm {arm}: Spearman(atlas rna_r, r) = {s:+.3f}   "
                f"(x2 leaked: -0.675; must be positive)")
    if "A" in arms and "B" in arms:
        s = float(spearmanr([r["r_A"] for r in results], [r["r_B"] for r in results]).statistic)
        ctrl["spearman_rA_vs_rB"] = s
        log(f"CONTROL arms agree: Spearman(r_A, r_B) = {s:+.3f}")

    key = f"imputability_{arms[0]}"
    results.sort(key=lambda d: (d[key] is None, -(d[key] or 0)))
    with open(os.path.join(a.outdir, "x3_imputability.json"), "w") as fh:
        json.dump({"n_cells": int(n), "n_holdout": int(mask.sum()), "arms": arms,
                   "batch_key": a.batch_key, "donor_key": a.donor_key, "seed": a.seed,
                   "controls": ctrl, "results": results}, fh, indent=2)
    for d in results[:10]:
        log("  " + d["marker"].ljust(16) + "  ".join(
            f"{arm}: r={d[f'r_{arm}']:.3f} imp={d[f'imputability_{arm}']:.3f}" for arm in arms))
    log(f"wrote x3_imputability.json: {len(results)} markers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
