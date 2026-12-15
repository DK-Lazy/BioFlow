#!/usr/bin/env python3
"""x2: per-marker ceiling-normalised RNA imputability on Stephenson E-MTAB-10026.

Consumes only what x1 wrote, so the 7.19 GB source is never touched again:

    adt_counts.npy            n_cells x 192 float32
    gene_subset_csr.npz       n_cells x n_gene CSR (data/indices/indptr/shape/names)
    adt_features.tsv          the 192 antibody feature names, in column order
    gene_subset_features.tsv  the gene names, in column order
    cell_meta.tsv             per-cell obs, including patient_id and sample_id

What it measures, per marker m with cognate transcript set G(m):

    held-out Spearman r between the totalVI-denoised protein and the observed protein,
    divided by the marker's own ceiling -- the same correlation computed between two
    disjoint random halves of that marker's own counts. The ceiling is what the marker's
    own counting noise permits; dividing by it is what makes markers comparable, and it is
    the whole reason this is "ceiling-normalised" rather than a raw correlation.

Marker membership and cognate assignment are NOT decided here. They are read from
crosswalk/our_panel_to_file.tsv plus the frozen decision table in
review/x2_ambiguous_marker_decisions_20261215.md, encoded below as COGNATE_OVERRIDE /
EXCLUDE so that the decision is auditable and was made before any number existed.

NOTE: written 2026-12-15 while x1 was still running. It has never been run against real x1
outputs. Column names in cell_meta.tsv are taken from the x0 v5 inventory (patient_id,
sample_id); verify against the real header before trusting a run.
"""
import argparse, json, os, sys, time
import numpy as np

T0 = time.time()
def log(m): print(f"[{time.time()-T0:7.1f}s] {m}", flush=True)

# --- the frozen decisions (review/x2_ambiguous_marker_decisions_20261215.md) -------------
EXCLUDE = {
    "AB_HLA-ABC":  "polymorphic locus; reference-mapping bias is ancestry- and so cohort-dependent",
    "AB_HLA-DR":   "polymorphic locus plus DRB3/4/5 copy-number variation across donors",
    "AB_CD158b":   "KIR locus; gene presence itself varies by donor haplotype",
    "AB_CD45RA":   "PTPRC splice isoform; 3' chemistry cannot resolve it from CD45RO",
    "AB_CD45RO":   "PTPRC splice isoform; 3' chemistry cannot resolve it from CD45RA",
}
COGNATE_OVERRIDE = {
    "AB_CD3": ["CD3D", "CD3E", "CD3G"],   # sum; sensitivity: each alone
    "AB_CD8": ["CD8A"],                   # superset subunit; sensitivity: CD8A+CD8B
    "AB_IgM": ["IGHM"],                   # in only if IGHM survived the HVG cut
    "AB_IgD": ["IGHD"],                   # in only if IGHD survived the HVG cut
}
SENSITIVITY = {
    "AB_CD3": {"CD3D_only": ["CD3D"], "CD3E_only": ["CD3E"], "CD3G_only": ["CD3G"]},
    "AB_CD8": {"CD8A_plus_CD8B": ["CD8A", "CD8B"]},
}
COMPOSITE = {"AB_CD3", "AB_CD8"}


def read_tsv(path):
    with open(path) as fh:
        header = fh.readline().rstrip("\n").split("\t")
        rows = [ln.rstrip("\n").split("\t") for ln in fh]
    return header, rows


def col(header, rows, name):
    i = header.index(name)
    return [r[i] for r in rows]


def read_feature_names(d):
    """Just the two feature tables. Cheap: this is all the marker table needs."""
    gh, gr = read_tsv(os.path.join(d, "gene_subset_features.tsv"))
    ah, ar = read_tsv(os.path.join(d, "adt_features.tsv"))
    return col(ah, ar, "name"), col(gh, gr, "name")


def scan_meta(path, keys):
    """Stream cell_meta.tsv once and count distinct values of `keys`.

    647k x 28 is ~150 MB on disk; holding it as Python lists costs over a GB for no
    reason when all the dry run needs is the header and the cardinalities. Settling the
    donor count is one of this step's jobs (the x0 inventory said 130 patient_id / 143
    sample_id against the paper's 120), so it happens before any GPU is touched.
    """
    with open(path) as fh:
        header = fh.readline().rstrip("\n").split("\t")
        missing = [k for k in keys if k not in header]
        if missing:
            raise SystemExit(f"cell_meta.tsv has no column(s) {missing}; it has {header}")
        idx = {k: header.index(k) for k in keys}
        seen = {k: set() for k in keys}
        n = 0
        for ln in fh:
            f = ln.rstrip("\n").split("\t")
            for k, i in idx.items():
                seen[k].add(f[i])
            n += 1
    return header, n, {k: sorted(v) for k, v in seen.items()}


def load_matrices(d, n_meta, adt_names, gene_names):
    import scipy.sparse as sp
    adt = np.load(os.path.join(d, "adt_counts.npy"))
    z = np.load(os.path.join(d, "gene_subset_csr.npz"), allow_pickle=True)
    shape = tuple(z["shape"])
    genes = sp.csr_matrix((z["data"], z["indices"], z["indptr"]), shape=shape)
    if adt.shape[0] != shape[0] or n_meta != shape[0]:
        raise SystemExit(f"row mismatch: adt {adt.shape[0]}, genes {shape[0]}, meta {n_meta}")
    if adt.shape[1] != len(adt_names) or shape[1] != len(gene_names):
        raise SystemExit("feature-count mismatch between matrix and feature table")
    log(f"adt {adt.shape}  genes {shape}  meta {n_meta} rows")
    return adt, genes


def build_marker_table(crosswalk_tsv, adt_names, gene_names):
    """Which markers enter, and with which cognate genes. Decisions are applied, not made."""
    h, rows = read_tsv(crosswalk_tsv)
    gene_set = set(gene_names)
    adt_set = set(adt_names)
    out = []
    for r in rows:
        rec = dict(zip(h, r))
        fname = rec.get("file_name", "")
        if not fname or fname not in adt_set:
            continue
        if fname in EXCLUDE:
            out.append({"marker": fname, "status": "excluded",
                        "reason": EXCLUDE[fname], "genes": []})
            continue
        if fname in COGNATE_OVERRIDE:
            want = COGNATE_OVERRIDE[fname]
        else:
            # genes parsed out of the retrieved-accession evidence column
            ev = rec.get("cd_antigen_evidence", "")
            want = sorted({tok.split("(")[1].split(")")[0]
                           for tok in ev.split("|") if "(" in tok and ")" in tok})
        have = [g for g in want if g in gene_set]
        if not have:
            out.append({"marker": fname, "status": "excluded",
                        "reason": f"no cognate gene in the extracted subset (wanted {want})",
                        "genes": []})
            continue
        out.append({"marker": fname, "status": "included",
                    "reason": "", "genes": have,
                    "dropped_genes": [g for g in want if g not in gene_set],
                    "composite": fname in COMPOSITE or len(have) > 1})
    return out


def ceiling(counts, rng):
    """Split-half reliability of one marker: binomially halve its own counts and correlate.

    This is the marker's own ceiling -- the most any denoiser could recover given how many
    molecules were actually counted. A marker with 3 counts a cell has a low ceiling no
    matter how predictable it is from RNA, and dividing by it is what stops this analysis
    from simply re-discovering library size.

    The halves each carry half the marker's molecules, so their correlation is the
    reliability of a HALF-depth measurement, not of the measurement actually being scored.
    Spearman-Brown puts it back on full depth: r_full = 2r / (1 + r). Without it every
    imputability came out above 1 -- the denoiser appeared to beat a ceiling that had been
    set for an assay half as deep as the real one. Both numbers are returned so the
    correction is visible rather than buried.
    """
    from scipy.stats import spearmanr
    c = np.rint(counts).astype(np.int64)
    a = rng.binomial(c, 0.5)
    b = c - a
    r_half = float(spearmanr(np.log1p(a), np.log1p(b)).statistic)
    r_full = (2.0 * r_half / (1.0 + r_half)) if r_half > 0 else r_half
    return r_full, r_half


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--indir", default="/kaggle/input/x1")
    ap.add_argument("--crosswalk", required=True, help="our_panel_to_file.tsv")
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--batch-key", default="sample_id")
    ap.add_argument("--donor-key", default="patient_id")
    ap.add_argument("--max-epochs", type=int, default=0,
                    help="0 = scvi's own n-cell heuristic (~12 epochs at 647k cells); "
                         "a fixed 200 would be hours of GPU for no gain")
    ap.add_argument("--holdout-frac", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true",
                    help="build the marker table and stop; no GPU, no training")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    os.makedirs(a.outdir, exist_ok=True)

    adt_names, gene_names = read_feature_names(a.indir)
    table = build_marker_table(a.crosswalk, adt_names, gene_names)
    inc = [t for t in table if t["status"] == "included"]
    exc = [t for t in table if t["status"] == "excluded"]
    log(f"markers: {len(inc)} included, {len(exc)} excluded")
    for t in exc:
        log(f"  excluded {t['marker']}: {t['reason']}")

    # the two markers the decision table let in are the two whose genes were never
    # requested, so say plainly whether they survived the dispersion cut
    for m, g in (("AB_IgM", "IGHM"), ("AB_IgD", "IGHD")):
        log(f"  decision check: {g} in extract = {g in set(gene_names)} (marker {m})")

    mh, n_meta, levels = scan_meta(os.path.join(a.indir, "cell_meta.tsv"),
                                   [a.batch_key, a.donor_key])
    log(f"cell_meta: {n_meta} rows x {len(mh)} cols; "
        f"{len(levels[a.batch_key])} {a.batch_key}, {len(levels[a.donor_key])} {a.donor_key}")

    with open(os.path.join(a.outdir, "x2_marker_table.json"), "w") as fh:
        json.dump({"markers": table,
                   "meta": {"n_cells": n_meta, "columns": mh,
                            "n_" + a.batch_key: len(levels[a.batch_key]),
                            "n_" + a.donor_key: len(levels[a.donor_key])}},
                  fh, indent=2)
    if a.dry_run:
        log("dry run: marker table written, stopping before training")
        return 0

    adt, genes = load_matrices(a.indir, n_meta, adt_names, gene_names)
    mh, mr = read_tsv(os.path.join(a.indir, "cell_meta.tsv"))
    batch = np.array(col(mh, mr, a.batch_key))
    donor = np.array(col(mh, mr, a.donor_key))

    import anndata as ad, pandas as pd, scvi
    import scipy.sparse as sp
    keep = np.array([t["marker"] for t in inc])
    kidx = [adt_names.index(m) for m in keep]
    obs = pd.DataFrame({a.batch_key: pd.Categorical(batch),
                        a.donor_key: pd.Categorical(donor)})
    adata = ad.AnnData(X=sp.csr_matrix(genes), obs=obs)
    adata.var_names = gene_names
    adata.obsm["protein_expression"] = pd.DataFrame(adt[:, kidx], columns=keep,
                                                    index=adata.obs_names)

    # hold out whole cells, so a marker is never scored on cells the model fitted it on
    n = adata.n_obs
    ho = rng.permutation(n)[: int(a.holdout_frac * n)]
    mask = np.zeros(n, bool); mask[ho] = True
    log(f"holdout {mask.sum():,} of {n:,} cells")

    # one object: setup_anndata registers on the AnnData instance it is handed, so a
    # second .copy() would hand the model an unregistered object and fail at construction
    train_adata = adata[~mask].copy()
    scvi.model.TOTALVI.setup_anndata(train_adata, batch_key=a.batch_key,
                                     protein_expression_obsm_key="protein_expression")
    model = scvi.model.TOTALVI(train_adata)
    model.train(max_epochs=(a.max_epochs or None), early_stopping=True)
    log(f"trained: {len(model.history['elbo_train'])} epochs")

    _, den_prot = model.get_normalized_expression(adata[mask].copy(), n_samples=10,
                                                  return_mean=True)
    obs_prot = adt[mask][:, kidx]

    from scipy.stats import spearmanr
    results = []
    for j, t in enumerate(inc):
        r_raw = float(spearmanr(np.log1p(obs_prot[:, j]),
                                np.asarray(den_prot)[:, j]).statistic)
        ceil, ceil_half = ceiling(obs_prot[:, j], rng)
        results.append({
            "marker": t["marker"], "genes": t["genes"],
            "composite": t["composite"], "dropped_genes": t.get("dropped_genes", []),
            "r_raw": r_raw, "ceiling": ceil, "ceiling_split_half_uncorrected": ceil_half,
            "imputability": (r_raw / ceil) if ceil and ceil > 0 else None,
            "mean_counts": float(obs_prot[:, j].mean()),
        })
    results.sort(key=lambda d: (d["imputability"] is None, -(d["imputability"] or 0)))
    with open(os.path.join(a.outdir, "x2_imputability.json"), "w") as fh:
        json.dump({"n_cells": int(n), "n_holdout": int(mask.sum()),
                   "batch_key": a.batch_key, "donor_key": a.donor_key,
                   "seed": a.seed, "results": results}, fh, indent=2)
    for d in results[:10]:
        log(f"  {d['marker']:16s} r={d['r_raw']:.3f} ceil={d['ceiling']:.3f} "
            f"imp={d['imputability'] if d['imputability'] is None else round(d['imputability'],3)}")
    log(f"wrote x2_imputability.json: {len(results)} markers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
