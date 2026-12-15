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


def load_inputs(d):
    import scipy.sparse as sp
    adt = np.load(os.path.join(d, "adt_counts.npy"))
    z = np.load(os.path.join(d, "gene_subset_csr.npz"), allow_pickle=True)
    shape = tuple(z["shape"])
    genes = sp.csr_matrix((z["data"], z["indices"], z["indptr"]), shape=shape)
    gh, gr = read_tsv(os.path.join(d, "gene_subset_features.tsv"))
    gene_names = col(gh, gr, "name")
    ah, ar = read_tsv(os.path.join(d, "adt_features.tsv"))
    adt_names = col(ah, ar, "name")
    mh, mr = read_tsv(os.path.join(d, "cell_meta.tsv"))
    if adt.shape[0] != shape[0] or len(mr) != shape[0]:
        raise SystemExit(f"row mismatch: adt {adt.shape[0]}, genes {shape[0]}, meta {len(mr)}")
    if adt.shape[1] != len(adt_names) or shape[1] != len(gene_names):
        raise SystemExit("feature-count mismatch between matrix and feature table")
    log(f"adt {adt.shape}  genes {shape}  meta {len(mr)} x {len(mh)}")
    return adt, genes, adt_names, gene_names, mh, mr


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
    """
    from scipy.stats import spearmanr
    c = np.rint(counts).astype(np.int64)
    a = rng.binomial(c, 0.5)
    b = c - a
    r = spearmanr(np.log1p(a), np.log1p(b)).statistic
    return float(r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--indir", default="/kaggle/input/x1")
    ap.add_argument("--crosswalk", required=True, help="our_panel_to_file.tsv")
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--batch-key", default="sample_id")
    ap.add_argument("--donor-key", default="patient_id")
    ap.add_argument("--max-epochs", type=int, default=200)
    ap.add_argument("--holdout-frac", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true",
                    help="build the marker table and stop; no GPU, no training")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    os.makedirs(a.outdir, exist_ok=True)

    adt, genes, adt_names, gene_names, mh, mr = load_inputs(a.indir)
    table = build_marker_table(a.crosswalk, adt_names, gene_names)
    inc = [t for t in table if t["status"] == "included"]
    exc = [t for t in table if t["status"] == "excluded"]
    log(f"markers: {len(inc)} included, {len(exc)} excluded")
    for t in exc:
        log(f"  excluded {t['marker']}: {t['reason']}")

    with open(os.path.join(a.outdir, "x2_marker_table.json"), "w") as fh:
        json.dump(table, fh, indent=2)
    if a.dry_run:
        log("dry run: marker table written, stopping before training")
        return 0

    for k in (a.batch_key, a.donor_key):
        if k not in mh:
            raise SystemExit(f"cell_meta.tsv has no column {k}; it has {mh}")
    batch = np.array(col(mh, mr, a.batch_key))
    donor = np.array(col(mh, mr, a.donor_key))
    log(f"{len(set(batch))} {a.batch_key}, {len(set(donor))} {a.donor_key}")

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

    scvi.model.TOTALVI.setup_anndata(adata[~mask].copy(), batch_key=a.batch_key,
                                     protein_expression_obsm_key="protein_expression")
    model = scvi.model.TOTALVI(adata[~mask].copy())
    model.train(max_epochs=a.max_epochs)
    log("trained")

    _, den_prot = model.get_normalized_expression(adata[mask].copy(), n_samples=10,
                                                  return_mean=True)
    obs_prot = adt[mask][:, kidx]

    from scipy.stats import spearmanr
    results = []
    for j, t in enumerate(inc):
        r_raw = float(spearmanr(np.log1p(obs_prot[:, j]),
                                np.asarray(den_prot)[:, j]).statistic)
        ceil = ceiling(obs_prot[:, j], rng)
        results.append({
            "marker": t["marker"], "genes": t["genes"],
            "composite": t["composite"], "dropped_genes": t.get("dropped_genes", []),
            "r_raw": r_raw, "ceiling": ceil,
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
