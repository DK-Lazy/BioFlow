"""x1: pull the ADT block, the obs table and a gene subset out of E-MTAB-10026, once.

The deposited matrix is 7.19 GB and takes ~3 h to fetch from ftp.ebi.ac.uk. x0 established
what is in it: 24,929 features on one axis, of which 192 are `Antibody Capture` and 24,737
are `Gene Expression`, for 647,366 cells. Everything downstream needs a small part of that:
the 192 antibody columns, the per-cell annotation, and a few thousand genes. This step
extracts exactly that and writes it out, so the 7.19 GB never has to move again.

Why a separate step, and why CPU: the download dominates (3 h) and the extraction is two
linear passes over the CSR arrays. No part of this benefits from a GPU -- the GPU step is
the measurement that comes after, and it runs against this step's output.

Two passes, deliberately:
  pass 1  streams `indices`/`data` linearly and accumulates per-gene nnz, sum and sum of
          squares. That is what the variance-stabilising HVG rank needs, and it costs one
          read of the nnz arrays.
  pass 2  walks rows via `indptr` and writes the 192 dense antibody columns, the selected
          gene columns as CSR, and the per-cell totals.

A one-pass version would have to choose genes before it has seen them, which means choosing
them from a list someone remembered. The gene list this project cares about -- the cognate
genes of the matched markers -- comes from the UniProt crosswalk and is passed in with
--genes-file; those are force-included on top of the HVG rank, and the receipt records which
requested genes were not found in the file rather than silently dropping them.

Usage:
    python x1_extract_adt_block.py --outdir /kaggle/working --genes-file cognate_genes.txt
    python x1_extract_adt_block.py --outdir /kaggle/working --h5ad /path/already/downloaded.h5ad
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from x0_stephenson_inventory import (  # noqa: E402
    ACCESSION,
    download,
    log,
    mirror_urls,
)

H5AD_PATH = "covid_portal_210320_with_raw.h5ad"
DECLARED_BYTES = 7_187_322_881
DECLARED_SHA256 = "ec48f328f2e884c23376c8aa1f26041e11625762be5c30b0bd0869aa8bb1a334"
N_HVG_DEFAULT = 4000


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def decode_array(arr) -> list[str]:
    return [v.decode() if isinstance(v, bytes) else str(v) for v in arr[...]]


def feature_split(f) -> dict:
    """Return antibody and gene column positions, read from var/feature_types.

    This is the field x0 established as decisive. It is read here again rather than
    assumed, because the alternative is an analysis written against a remembered number.
    """
    var = f["var"]
    names = np.asarray(decode_array(var["_index"]))
    codes = np.asarray(var["feature_types"][...])
    cats = None
    if "__categories" in var and "feature_types" in var["__categories"]:
        cats = [c.decode() if isinstance(c, bytes) else str(c)
                for c in var["__categories"]["feature_types"][...]]
    elif hasattr(var["feature_types"], "attrs") and "categories" in var["feature_types"].attrs:
        ref = var["feature_types"].attrs["categories"]
        cats = [c.decode() if isinstance(c, bytes) else str(c) for c in f[ref][...]]
    if cats is None:
        raise SystemExit("var/feature_types has no category labels in either layout; refusing to guess")

    label_of = {i: lab for i, lab in enumerate(cats)}
    labels = np.array([label_of.get(int(c), f"code_{int(c)}") for c in codes])
    ab = np.flatnonzero(labels == "Antibody Capture")
    gene = np.flatnonzero(labels == "Gene Expression")
    if ab.size == 0:
        raise SystemExit("no Antibody Capture features in var/feature_types; this is the wrong file")
    log(f"features: {ab.size} Antibody Capture, {gene.size} Gene Expression, "
        f"{names.size} total; antibody positions {ab.min()}-{ab.max()}")
    return {
        "names": names,
        "categories": cats,
        "ab_pos": ab,
        "gene_pos": gene,
        "contiguous_ab": bool(ab.size and ab.max() - ab.min() + 1 == ab.size),
    }


def pass1_gene_stats(grp, n_feat: int, n_cells: int, chunk: int = 1 << 24) -> dict:
    """Per-feature nnz, sum and sum of squares, from a linear read of indices/data."""
    indices, data = grp["indices"], grp["data"]
    nnz = int(indices.shape[0])
    cnt = np.zeros(n_feat, dtype=np.int64)
    s1 = np.zeros(n_feat, dtype=np.float64)
    s2 = np.zeros(n_feat, dtype=np.float64)
    t0 = time.time()
    for start in range(0, nnz, chunk):
        stop = min(start + chunk, nnz)
        idx = np.asarray(indices[start:stop], dtype=np.int64)
        val = np.asarray(data[start:stop], dtype=np.float64)
        cnt += np.bincount(idx, minlength=n_feat)
        s1 += np.bincount(idx, weights=val, minlength=n_feat)
        s2 += np.bincount(idx, weights=val * val, minlength=n_feat)
        if start % (chunk * 16) == 0:
            log(f"  pass1 {stop/nnz:6.1%} of {nnz:,} nnz, {time.time()-t0:.0f}s")
    mean = s1 / n_cells
    var = np.maximum(s2 / n_cells - mean * mean, 0.0)
    log(f"  pass1 done in {time.time()-t0:.0f}s")
    return {"nnz_per_feature": cnt, "mean": mean, "var": var, "nnz": nnz}


def pick_genes(stats: dict, split: dict, n_hvg: int, requested: list[str]) -> dict:
    """Rank genes by dispersion on raw counts, then force-include the requested symbols."""
    gene_pos = split["gene_pos"]
    names = split["names"]
    mean = stats["mean"][gene_pos]
    var = stats["var"][gene_pos]
    with np.errstate(divide="ignore", invalid="ignore"):
        disp = np.where(mean > 0, var / mean, 0.0)
    expressed = stats["nnz_per_feature"][gene_pos] >= 10
    score = np.where(expressed & (mean > 0), disp, -np.inf)
    order = np.argsort(-score)
    hvg = gene_pos[order[: min(n_hvg, int(np.isfinite(score).sum()))]]

    by_name = {}
    for p in gene_pos:
        by_name.setdefault(str(names[p]), int(p))
    found, missing = [], []
    for sym in requested:
        p = by_name.get(sym)
        (found.append(p) if p is not None else missing.append(sym))
    keep = np.unique(np.concatenate([hvg, np.asarray(found, dtype=np.int64)])) if found \
        else np.unique(hvg)
    log(f"genes: {len(hvg)} by dispersion + {len(found)} requested "
        f"({len(missing)} requested not in var/_index) -> {keep.size} kept")
    return {"keep": keep, "requested_found": found, "requested_missing": missing,
            "n_hvg": int(len(hvg))}


def pass2_extract(grp, split: dict, keep_genes: np.ndarray, n_cells: int,
                  row_chunk: int = 20000) -> dict:
    """Walk rows and write the dense antibody block, the gene subset and per-cell totals."""
    indptr = np.asarray(grp["indptr"][...], dtype=np.int64)
    indices, data = grp["indices"], grp["data"]
    n_feat = split["names"].size

    ab_pos = split["ab_pos"]
    ab_col = np.full(n_feat, -1, dtype=np.int64)
    ab_col[ab_pos] = np.arange(ab_pos.size)
    gene_col = np.full(n_feat, -1, dtype=np.int64)
    gene_col[keep_genes] = np.arange(keep_genes.size)
    is_gene = np.zeros(n_feat, dtype=bool)
    is_gene[split["gene_pos"]] = True

    adt = np.zeros((n_cells, ab_pos.size), dtype=np.float32)
    total_rna = np.zeros(n_cells, dtype=np.float64)
    n_genes_det = np.zeros(n_cells, dtype=np.int32)
    total_adt = np.zeros(n_cells, dtype=np.float64)
    sub_indptr = np.zeros(n_cells + 1, dtype=np.int64)
    sub_idx: list[np.ndarray] = []
    sub_val: list[np.ndarray] = []

    t0 = time.time()
    for r0 in range(0, n_cells, row_chunk):
        r1 = min(r0 + row_chunk, n_cells)
        lo, hi = int(indptr[r0]), int(indptr[r1])
        if hi == lo:
            sub_indptr[r0 + 1:r1 + 1] = sub_indptr[r0]
            continue
        idx = np.asarray(indices[lo:hi], dtype=np.int64)
        val = np.asarray(data[lo:hi], dtype=np.float32)
        rows = np.repeat(np.arange(r0, r1), np.diff(indptr[r0:r1 + 1]))

        # bincount, not np.add.at: this matrix has ~10^9 stored values, and np.add.at
        # runs an unbuffered scatter that takes hours at that size. bincount over the
        # chunk-local row index is the same sum in a vectorised pass.
        width = r1 - r0
        m_ab = ab_col[idx] >= 0
        if m_ab.any():
            adt[rows[m_ab], ab_col[idx[m_ab]]] = val[m_ab]
            total_adt[r0:r1] += np.bincount(rows[m_ab] - r0,
                                            weights=val[m_ab].astype(np.float64),
                                            minlength=width)
        m_g = is_gene[idx]
        if m_g.any():
            total_rna[r0:r1] += np.bincount(rows[m_g] - r0,
                                            weights=val[m_g].astype(np.float64),
                                            minlength=width)
            n_genes_det[r0:r1] += np.bincount(rows[m_g] - r0,
                                              minlength=width).astype(np.int32)
        m_keep = gene_col[idx] >= 0
        kept_rows = rows[m_keep]
        sub_idx.append(gene_col[idx[m_keep]].astype(np.int32))
        sub_val.append(val[m_keep])
        per_row = np.bincount(kept_rows - r0, minlength=r1 - r0).astype(np.int64)
        sub_indptr[r0 + 1:r1 + 1] = sub_indptr[r0] + np.cumsum(per_row)
        if r0 % (row_chunk * 10) == 0:
            log(f"  pass2 {r1/n_cells:6.1%} of {n_cells:,} cells, {time.time()-t0:.0f}s")
    log(f"  pass2 done in {time.time()-t0:.0f}s")
    return {
        "adt": adt,
        "gene_csr": (np.concatenate(sub_val) if sub_val else np.zeros(0, np.float32),
                     np.concatenate(sub_idx) if sub_idx else np.zeros(0, np.int32),
                     sub_indptr),
        "total_rna_counts": total_rna,
        "n_genes_detected": n_genes_det,
        "total_adt_counts": total_adt,
    }


def read_obs(f, n_cells: int) -> dict:
    """Decode the obs table, including the legacy obs/__categories/<col> layout."""
    obs = f["obs"]
    # read_legacy_categories() takes the whole file and returns {"obs": {col: {...}}};
    # what is wanted here is {col: [labels]}, so the labels are read directly. Reusing it
    # with the wrong argument shape is how patient_id first came out as the integer 0.
    cats: dict[str, list[str]] = {}
    if "__categories" in obs:
        cats = {col: decode_array(obs["__categories"][col]) for col in obs["__categories"].keys()}
    for col in obs.keys():
        ds = obs[col]
        if col in cats or col == "__categories" or not hasattr(ds, "attrs"):
            continue
        if "categories" in ds.attrs:  # AnnData >= 0.8: labels sit beside the codes
            try:
                cats[col] = decode_array(f[ds.attrs["categories"]])
            except (KeyError, TypeError, ValueError):
                pass
    cols: dict[str, list] = {}
    for key in obs.keys():
        if key == "__categories":
            continue
        ds = obs[key]
        if not hasattr(ds, "shape") or ds.shape == () or ds.shape[0] != n_cells:
            continue
        raw = ds[...]
        if key in cats and np.issubdtype(np.asarray(raw).dtype, np.integer):
            labels = cats[key]
            cols[key] = [labels[int(c)] if 0 <= int(c) < len(labels) else "" for c in raw]
        elif np.asarray(raw).dtype.kind in "SO":
            cols[key] = decode_array(ds)
        else:
            cols[key] = np.asarray(raw).tolist()
    log(f"obs: {len(cols)} columns decoded over {n_cells:,} cells")
    return cols


def write_tsv(path: str, header: list[str], rows) -> None:
    with open(path, "w") as fh:
        fh.write("\t".join(header) + "\n")
        for r in rows:
            fh.write("\t".join("" if v is None else str(v) for v in r) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--workdir", default=None, help="where to put the 7.19 GB (default: outdir)")
    ap.add_argument("--h5ad", default=None, help="skip the download and use this local file")
    ap.add_argument("--genes-file", default=None, help="one gene symbol per line, force-included")
    ap.add_argument("--n-hvg", type=int, default=N_HVG_DEFAULT)
    ap.add_argument("--layer", default="layers/raw",
                    help="CSR group to extract from; 'X' for the processed matrix")
    ap.add_argument("--keep-h5ad", action="store_true")
    args = ap.parse_args()

    import h5py  # imported late so --help works without it

    os.makedirs(args.outdir, exist_ok=True)
    workdir = args.workdir or args.outdir
    os.makedirs(workdir, exist_ok=True)
    receipt: dict = {"step": "x1_extract_adt_block", "accession": ACCESSION,
                     "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                     "argv": sys.argv[1:], "layer": args.layer}

    if args.h5ad:
        path = args.h5ad
        receipt["download"] = {"skipped": True, "path": path, "bytes": os.path.getsize(path)}
        log(f"using local file {path} ({os.path.getsize(path):,} bytes)")
        receipt["download"]["sha256"] = sha256_file(path)
    else:
        path = os.path.join(workdir, H5AD_PATH)
        receipt["download"] = download(mirror_urls(ACCESSION, H5AD_PATH), path)

    got = receipt["download"].get("bytes") or os.path.getsize(path)
    if got != DECLARED_BYTES:
        log(f"WARNING: {got:,} bytes, expected {DECLARED_BYTES:,}")
        receipt["size_mismatch"] = True
    if receipt["download"].get("sha256") and receipt["download"]["sha256"] != DECLARED_SHA256:
        log("WARNING: sha256 differs from the one x0 run 5 recorded")
        receipt["sha256_mismatch"] = True
    receipt["sha256_matches_x0_run5"] = receipt["download"].get("sha256") == DECLARED_SHA256

    requested = []
    if args.genes_file and os.path.exists(args.genes_file):
        with open(args.genes_file) as fh:
            requested = [ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")]
        log(f"requested gene list: {len(requested)} symbols from {args.genes_file}")
    receipt["requested_genes"] = {"n": len(requested), "file": args.genes_file}

    with h5py.File(path, "r") as f:
        split = feature_split(f)
        grp = f[args.layer]
        shape = [int(v) for v in grp.attrs.get("shape", grp.attrs.get("h5sparse_shape", []))]
        if not shape:
            raise SystemExit(f"{args.layer} carries no shape attribute; refusing to guess")
        n_cells, n_feat = shape
        if n_feat != split["names"].size:
            raise SystemExit(f"{args.layer} has {n_feat} columns, var/_index has {split['names'].size}")
        receipt["shape"] = {"n_cells": n_cells, "n_features": n_feat,
                           "n_antibody": int(split["ab_pos"].size),
                           "n_gene": int(split["gene_pos"].size),
                           "antibody_contiguous": split["contiguous_ab"]}

        stats = pass1_gene_stats(grp, n_feat, n_cells)
        receipt["nnz"] = int(stats["nnz"])
        picked = pick_genes(stats, split, args.n_hvg, requested)
        out = pass2_extract(grp, split, picked["keep"], n_cells)
        obs = read_obs(f, n_cells)

    ab_names = [str(split["names"][p]) for p in split["ab_pos"]]
    gene_names = [str(split["names"][p]) for p in picked["keep"]]

    adt_path = os.path.join(args.outdir, "adt_counts.npy")
    np.save(adt_path, out["adt"])
    val, idx, iptr = out["gene_csr"]
    genes_path = os.path.join(args.outdir, "gene_subset_csr.npz")
    np.savez_compressed(genes_path, data=val, indices=idx, indptr=iptr,
                        shape=np.array([n_cells, len(gene_names)], dtype=np.int64))

    write_tsv(os.path.join(args.outdir, "adt_features.tsv"),
              ["var_position", "name", "n_cells_nonzero", "mean_count"],
              [[int(p), str(split["names"][p]), int(stats["nnz_per_feature"][p]),
                round(float(stats["mean"][p]), 6)] for p in split["ab_pos"]])
    write_tsv(os.path.join(args.outdir, "gene_subset_features.tsv"),
              ["column", "var_position", "name", "n_cells_nonzero", "mean_count",
               "var_count", "requested"],
              [[i, int(p), str(split["names"][p]), int(stats["nnz_per_feature"][p]),
                round(float(stats["mean"][p]), 6), round(float(stats["var"][p]), 6),
                int(p in set(picked["requested_found"]))]
               for i, p in enumerate(picked["keep"])])

    obs_cols = list(obs.keys())
    meta_path = os.path.join(args.outdir, "cell_meta.tsv")
    with open(meta_path, "w") as fh:
        fh.write("\t".join(["cell_index"] + obs_cols +
                           ["total_rna_counts", "n_genes_detected", "total_adt_counts"]) + "\n")
        for i in range(n_cells):
            row = [str(i)] + [str(obs[c][i]).replace("\t", " ") for c in obs_cols] + [
                f"{out['total_rna_counts'][i]:.0f}", str(int(out["n_genes_detected"][i])),
                f"{out['total_adt_counts'][i]:.0f}"]
            fh.write("\t".join(row) + "\n")

    receipt["outputs"] = {}
    for name in ("adt_counts.npy", "gene_subset_csr.npz", "adt_features.tsv",
                 "gene_subset_features.tsv", "cell_meta.tsv"):
        p = os.path.join(args.outdir, name)
        receipt["outputs"][name] = {"bytes": os.path.getsize(p), "sha256": sha256_file(p)}
    receipt["genes"] = {"n_kept": len(gene_names), "n_hvg": picked["n_hvg"],
                        "n_requested_found": len(picked["requested_found"]),
                        "requested_missing": picked["requested_missing"]}
    receipt["adt"] = {"n_features": len(ab_names), "first": ab_names[:5], "last": ab_names[-5:],
                      "cells_with_any_adt": int((out["total_adt_counts"] > 0).sum()),
                      "median_adt_counts_per_cell": float(np.median(out["total_adt_counts"]))}
    receipt["obs_columns"] = obs_cols

    with open(os.path.join(args.outdir, "x1_extract_receipt.json"), "w") as fh:
        json.dump(receipt, fh, indent=2, default=str)
    log(json.dumps({k: receipt[k] for k in ("shape", "genes", "adt")}, indent=2, default=str))

    if not args.keep_h5ad and not args.h5ad and os.path.exists(path):
        os.remove(path)
        log("removed the 7.19 GB source; the extracted outputs are the durable artefact")

    if receipt["adt"]["cells_with_any_adt"] == 0:
        log("FAIL: the antibody columns are all zero in this layer. Try --layer X.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
