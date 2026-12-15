"""
x5a -- build cohort 2 (GEO GSE314416, pools DB8-DB14) into x1's shape.

WHY THIS EXISTS
---------------
x4 established that per-marker RNA-only imputability reproduces across disjoint donors
(rho = +0.973 at 65 donors a side, +0.977 on a second split). x4b then measured the same
yardstick as a function of donor count and got +0.931 (0.903-0.947) at 18 donors a side,
which is cohort 2's real usable donor count. The gate is cleared: a cross-cohort number
is now interpretable, benchmarked against 0.93 with a floor of 0.90.

x5 is that cross-cohort step. It cannot run until cohort 2's cells exist in the same shape
and the same GENE SPACE as cohort 1, because the estimator x4 proved is: fit scVI on
Stephenson, scArches-surgery onto the new batch with RNA only, ridge, score. The surgery
needs the query matrix to carry the reference's genes, in the reference's order.

So this step does exactly one thing: download the deposited DB8-DB14 files from GEO and
write cohort 2 out as x1 writes cohort 1. No modelling, no GPU.

WHAT IT PRODUCES  (all in --outdir, same names and formats as x1)
----------------------------------------------------------------
  adt_counts.npy            dense  (n_cells, 140)   int32  -- deposited ADT order
  gene_subset_csr.npz       CSR    (n_cells, G)            -- G and the ORDER are x1's
  adt_features.tsv          name column = the 140 deposited names
  gene_subset_features.tsv  copied from x1, plus a `present_in_cohort2` column
  cell_meta.tsv             sample_id (ADT GSM), pool, timepoint, barcode, totals
  x5a_build_receipt.json    every file's sha256, the pairing table, the gene audit

WHAT IT REFUSES TO DO
---------------------
- It does not invent a donor column. Cohort 2's libraries are multiplexed pools of 3-6
  donors and the deposit carries no per-cell donor assignment; `cohort2/donors.tsv` names
  the donors of a pool, not of a cell. `cell_meta.tsv` therefore has `pool` and `sample_id`
  and NO `patient_id`. 18 donors is the sample size of the comparison, not a cell label.
  If a later step needs per-cell donors it must demultiplex by genotype first.
- It does not drop genes to make the query fit. Reference genes missing from cohort 2 are
  kept as all-zero columns and COUNTED in the receipt. If that count is not small, the
  cross-cohort comparison is confounded by gene coverage and x5 must not be run on it;
  --max-missing-genes is the pre-registered tripwire and it exits non-zero.
- It does not touch pools DB1-DB7. Those 28 ADT deposits have feature names, barcodes and
  zero counts (see review/cohort2_inventory_verdict_20261215.md). Treating them as measured
  would push every marker's correlation toward zero and look exactly like the cohort effect
  this project is trying to detect.

PAIRING
-------
Each pool-timepoint library is deposited as two GSMs: one Gene Expression, one Antibody
Capture. They are paired HERE by `!Sample_title` after stripping the library-type suffix,
never by GSM adjacency, and the pairing is then checked against barcode overlap: a pair
whose barcode Jaccard is below --min-barcode-overlap is dropped and reported, not patched.
"""
import argparse, io, json, os, re, sys, time, urllib.request

import numpy as np

T0 = time.time()
def log(m): print(f"[{time.time()-T0:7.1f}s] {m}", flush=True)

ACC_URL = "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={acc}&targ=self&form=text&view=brief"
POOLS_KEEP = {"DB8", "DB9", "DB10", "DB11", "DB12", "DB13", "DB14"}


def fetch(url, tries=4, sleep=3.0):
    last = None
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except Exception as e:                                   # noqa: BLE001
            last = e
            time.sleep(sleep * (k + 1))
    raise SystemExit(f"GEO unreachable after {tries} tries: {url}\n  {last}")


def soft_fields(acc):
    """The brief SOFT record for one accession, as {key: [values]}."""
    txt = fetch(ACC_URL.format(acc=acc)).decode("utf-8", "replace")
    out = {}
    for line in txt.splitlines():
        if not line.startswith("!"):
            continue
        if "=" not in line:
            continue
        k, v = line[1:].split("=", 1)
        out.setdefault(k.strip(), []).append(v.strip())
    return out


def title_stem(title):
    """Strip the library-type marker so a GEX and an ADT library of one pool agree."""
    s = title.strip()
    s = re.sub(r"[\s_\-]*\(?(gene\s*expression|gex|rna|antibody\s*capture|adt|citeseq|cite-seq|hto|protein)\)?\s*$",
               "", s, flags=re.I)
    return s.strip(" _-").lower()


def lib_kind(fields):
    """gex | adt | unknown, read from the record rather than guessed from the GSM number."""
    blob = " ".join(fields.get("Sample_characteristics_ch1", []) +
                    fields.get("Sample_library_strategy", []) +
                    fields.get("Sample_title", []) +
                    fields.get("Sample_description", [])).lower()
    adt = any(w in blob for w in ("antibody capture", "antibody-capture", "adt", "totalseq", "protein"))
    gex = any(w in blob for w in ("gene expression", "gene-expression", "gex", "transcriptome", "rna"))
    if adt and not gex:
        return "adt"
    if gex and not adt:
        return "gex"
    return "unknown"


def pool_of(fields):
    blob = " ".join(fields.get("Sample_characteristics_ch1", []) + fields.get("Sample_title", []))
    m = re.search(r"\bDB(\d{1,2})\b", blob)
    return f"DB{int(m.group(1))}" if m else None


def suppl_h5(fields):
    urls = [u for k, v in fields.items() if k.startswith("Sample_supplementary_file") for u in v]
    return [u.replace("ftp://", "https://") for u in urls if u.lower().endswith(".h5")]


def read_10x_h5(path):
    """CellRanger .h5 -> (csc-ish arrays, feature names, feature types, barcodes).

    Returns the matrix as (data, indices, indptr, shape) exactly as deposited: 10x stores
    features x barcodes in CSC, so indptr walks barcodes.
    """
    import h5py
    with h5py.File(path, "r") as f:
        g = f["matrix"]
        data = g["data"][:]
        indices = g["indices"][:]
        indptr = g["indptr"][:]
        shape = tuple(int(x) for x in g["shape"][:])
        names = [b.decode("utf-8", "replace") for b in g["features"]["name"][:]]
        ftype = ([b.decode("utf-8", "replace") for b in g["features"]["feature_type"][:]]
                 if "feature_type" in g["features"] else ["" for _ in names])
        barcodes = [b.decode("utf-8", "replace") for b in g["barcodes"][:]]
    return data, indices, indptr, shape, names, ftype, barcodes


def per_cell_matrix(data, indices, indptr, shape, rows_keep):
    """Sparse (n_barcodes, len(rows_keep)) from the deposited features x barcodes CSC.

    Kept sparse on purpose: densifying the gene block would cost ~1 GB across the cohort
    for a matrix that is ~95% zeros.
    """
    import scipy.sparse as sp
    M = sp.csc_matrix((data, indices, indptr), shape=shape)
    return M[np.asarray(rows_keep, dtype=np.int64), :].T.tocsr()


def read_tsv(path):
    with open(path) as fh:
        head = fh.readline().rstrip("\n").split("\t")
        rows = [ln.rstrip("\n").split("\t") for ln in fh if ln.strip()]
    return head, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--series", default="GSE314416")
    ap.add_argument("--x1-dir", required=True,
                    help="x1's output dir; its gene_subset_features.tsv fixes the gene space")
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--workdir", default="/kaggle/temp/cohort2")
    ap.add_argument("--min-barcode-overlap", type=float, default=0.5,
                    help="Jaccard between a pair's ADT and GEX barcodes; below this the pair is dropped")
    ap.add_argument("--max-missing-genes", type=int, default=100,
                    help="pre-registered tripwire: more reference genes absent from cohort 2 than this "
                         "and the comparison is a gene-coverage comparison, so exit non-zero")
    ap.add_argument("--dry-run", action="store_true",
                    help="metadata and pairing only; downloads nothing")
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    os.makedirs(a.workdir, exist_ok=True)

    # ---- the gene space is cohort 1's, read before anything else -----------------------
    gh, grows = read_tsv(os.path.join(a.x1_dir, "gene_subset_features.tsv"))
    gi = gh.index("name")
    ref_genes = [r[gi] for r in grows]
    log(f"reference gene space: {len(ref_genes)} genes from {a.x1_dir}")

    # ---- the series' samples ----------------------------------------------------------
    sfields = soft_fields(a.series)
    gsms = [g for v in sfields.get("Series_sample_id", []) for g in v.split()]
    log(f"{a.series}: {len(gsms)} samples")
    if not gsms:
        raise SystemExit("GEO returned no Series_sample_id; refusing to guess accessions")

    recs = {}
    for n, g in enumerate(gsms, 1):
        f = soft_fields(g)
        recs[g] = {"title": (f.get("Sample_title") or [""])[0],
                   "kind": lib_kind(f), "pool": pool_of(f),
                   "desc": " | ".join(f.get("Sample_description", []))[:300],
                   "h5": suppl_h5(f)}
        if n % 20 == 0:
            log(f"   metadata {n}/{len(gsms)}")

    keep = {g: r for g, r in recs.items() if r["pool"] in POOLS_KEEP}
    log(f"DB8-DB14: {len(keep)} samples "
        f"({sum(1 for r in keep.values() if r['kind']=='adt')} adt, "
        f"{sum(1 for r in keep.values() if r['kind']=='gex')} gex, "
        f"{sum(1 for r in keep.values() if r['kind']=='unknown')} unknown)")

    stems = {}
    for g, r in keep.items():
        stems.setdefault(title_stem(r["title"]), {}).setdefault(r["kind"], []).append(g)
    pairs, unpaired = [], []
    for stem, byk in sorted(stems.items()):
        if len(byk.get("adt", [])) == 1 and len(byk.get("gex", [])) == 1:
            pairs.append({"stem": stem, "adt": byk["adt"][0], "gex": byk["gex"][0],
                          "pool": keep[byk["adt"][0]]["pool"]})
        else:
            unpaired.append({"stem": stem, **{k: v for k, v in byk.items()}})
    log(f"pairs: {len(pairs)}   unpaired stems: {len(unpaired)}")
    for u in unpaired:
        log(f"   UNPAIRED {u}")

    if a.dry_run:
        json.dump({"pairs": pairs, "unpaired": unpaired,
                   "n_reference_genes": len(ref_genes)},
                  open(os.path.join(a.outdir, "x5a_pairing.json"), "w"), indent=2)
        log("dry run: stopping before any download")
        return 0

    # ---- download and assemble ---------------------------------------------------------
    gpos = {g: i for i, g in enumerate(ref_genes)}
    adt_names = None
    adt_blocks, gene_rows, meta = [], [], []
    seen_ref_genes = np.zeros(len(ref_genes), bool)
    dropped = []

    for p in pairs:
        urls = {k: keep[p[k]]["h5"] for k in ("adt", "gex")}
        if not urls["adt"] or not urls["gex"]:
            dropped.append({**p, "why": "no .h5 supplementary file listed"})
            log(f"   DROP {p['stem']}: missing .h5 url")
            continue
        paths = {}
        for k in ("adt", "gex"):
            dest = os.path.join(a.workdir, f"{p[k]}_{k}.h5")
            if not os.path.exists(dest):
                with open(dest, "wb") as fh:
                    fh.write(fetch(urls[k][0]))
            paths[k] = dest

        ad, ai, ap_, ash, anames, atype, abc = read_10x_h5(paths["adt"])
        gd, ggi, ggp, gsh, gnames, gtype, gbc = read_10x_h5(paths["gex"])

        sa, sg = set(abc), set(gbc)
        jac = len(sa & sg) / max(1, len(sa | sg))
        if jac < a.min_barcode_overlap:
            dropped.append({**p, "why": f"barcode Jaccard {jac:.3f} < {a.min_barcode_overlap}",
                            "n_adt_barcodes": len(sa), "n_gex_barcodes": len(sg)})
            log(f"   DROP {p['stem']}: barcode Jaccard {jac:.3f}")
            continue

        ab_rows = [i for i, t in enumerate(atype) if "antibody" in t.lower()] or list(range(ash[0]))
        names_here = [anames[i] for i in ab_rows]
        if adt_names is None:
            adt_names = names_here
        elif names_here != adt_names:
            dropped.append({**p, "why": "ADT feature list differs from the first pair's"})
            log(f"   DROP {p['stem']}: ADT feature list differs")
            continue

        gx_rows = [i for i, n in enumerate(gnames) if n in gpos]
        for i in gx_rows:
            seen_ref_genes[gpos[gnames[i]]] = True

        import scipy.sparse as sp
        A = per_cell_matrix(ad, ai, ap_, ash, ab_rows)           # (n_adt_bc, 140) sparse
        G = per_cell_matrix(gd, ggi, ggp, gsh, gx_rows)          # (n_gex_bc, len(gx_rows))
        gcol = np.array([gpos[gnames[i]] for i in gx_rows], np.int64)

        ai_of = {b: i for i, b in enumerate(abc)}
        gi_of = {b: i for i, b in enumerate(gbc)}
        shared = [b for b in gbc if b in ai_of]                  # GEX order, intersected
        if not shared:
            dropped.append({**p, "why": "no shared barcodes"})
            continue

        Asub = np.asarray(A[np.array([ai_of[b] for b in shared], np.int64), :].todense(),
                          dtype=np.int32)
        Gsub = G[np.array([gi_of[b] for b in shared], np.int64), :].tocsr()
        # scatter this library's gene columns into the reference gene space, sparsely
        P = sp.csr_matrix((np.ones(len(gcol), np.int32),
                           (np.arange(len(gcol), dtype=np.int64), gcol)),
                          shape=(len(gcol), len(ref_genes)))
        full = (Gsub @ P).tocsr()
        full.data = full.data.astype(np.int32)

        rna_tot = np.asarray(full.sum(axis=1)).ravel()
        n_det = np.diff(full.indptr) if full.format == "csr" else None
        adt_tot = Asub.sum(axis=1)

        adt_blocks.append(Asub)
        gene_rows.append(full)
        for j, b in enumerate(shared):
            meta.append({"sample_id": p["adt"], "gex_gsm": p["gex"], "pool": p["pool"],
                         "library": p["stem"], "barcode": b,
                         "total_rna_counts": int(rna_tot[j]),
                         "n_genes_detected": int(n_det[j]),
                         "total_adt_counts": int(adt_tot[j])})
        log(f"   {p['stem']:40s} {p['pool']:5s} cells {len(shared):6,d}  "
            f"ADT {Asub.shape[1]}  ref-genes present {len(gx_rows)}")

    if not adt_blocks:
        raise SystemExit("nothing assembled: every pair was dropped (see the log)")

    import scipy.sparse as sp
    adt = np.vstack(adt_blocks)
    genes = sp.vstack(gene_rows).tocsr()
    n_cells = adt.shape[0]
    missing = int((~seen_ref_genes).sum())
    log(f"assembled {n_cells:,} cells from {len(adt_blocks)} libraries; "
        f"ADT {adt.shape}; genes {genes.shape}; reference genes never seen: {missing}")

    csr = genes
    np.save(os.path.join(a.outdir, "adt_counts.npy"), adt)
    np.savez_compressed(os.path.join(a.outdir, "gene_subset_csr.npz"),
                        data=csr.data, indices=csr.indices, indptr=csr.indptr,
                        shape=np.array([n_cells, len(ref_genes)], dtype=np.int64))

    with open(os.path.join(a.outdir, "adt_features.tsv"), "w") as fh:
        fh.write("var_position\tname\tn_cells_nonzero\tmean_count\n")
        for i, nm in enumerate(adt_names):
            fh.write(f"{i}\t{nm}\t{int((adt[:, i] > 0).sum())}\t{adt[:, i].mean():.6f}\n")
    with open(os.path.join(a.outdir, "gene_subset_features.tsv"), "w") as fh:
        fh.write("column\tname\tpresent_in_cohort2\tn_cells_nonzero\tmean_count\n")
        nz = np.asarray((csr > 0).sum(axis=0)).ravel()
        mn = np.asarray(csr.sum(axis=0)).ravel() / max(1, n_cells)
        for i, nm in enumerate(ref_genes):
            fh.write(f"{i}\t{nm}\t{int(seen_ref_genes[i])}\t{int(nz[i])}\t{mn[i]:.6f}\n")
    cols = ["sample_id", "gex_gsm", "pool", "library", "barcode",
            "total_rna_counts", "n_genes_detected", "total_adt_counts"]
    with open(os.path.join(a.outdir, "cell_meta.tsv"), "w") as fh:
        fh.write("\t".join(["cell_index"] + cols) + "\n")
        for i, m in enumerate(meta):
            fh.write("\t".join([str(i)] + [str(m[c]) for c in cols]) + "\n")

    import hashlib
    receipt = {"series": a.series, "pairs": pairs, "dropped": dropped, "unpaired": unpaired,
               "n_cells": n_cells, "n_adt_features": len(adt_names),
               "n_reference_genes": len(ref_genes), "reference_genes_missing": missing,
               "adt_names_first5": adt_names[:5], "adt_names_last5": adt_names[-5:],
               "note": "no per-cell donor column: cohort 2 libraries are multiplexed pools "
                       "and the deposit carries no per-cell donor assignment",
               "outputs": {}}
    for nm in ("adt_counts.npy", "gene_subset_csr.npz", "adt_features.tsv",
               "gene_subset_features.tsv", "cell_meta.tsv"):
        pth = os.path.join(a.outdir, nm)
        h = hashlib.sha256()
        with open(pth, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        receipt["outputs"][nm] = {"bytes": os.path.getsize(pth), "sha256": h.hexdigest()}
    json.dump(receipt, open(os.path.join(a.outdir, "x5a_build_receipt.json"), "w"), indent=2)

    log("")
    log("=" * 78)
    log(f"HEADLINE  cohort 2 assembled: {n_cells:,} cells, {len(adt_blocks)} libraries, "
        f"{len(adt_names)} ADT features")
    log(f"          reference genes absent from cohort 2: {missing} of {len(ref_genes)} "
        f"(tripwire {a.max_missing_genes})")
    log(f"          libraries dropped: {len(dropped)}; unpaired title stems: {len(unpaired)}")
    log("          NO per-cell donor column exists; 18 donors is the sample size, not a label.")
    log("=" * 78)
    if missing > a.max_missing_genes:
        log("TRIPWIRE: too many reference genes are absent. A cross-cohort correlation computed "
            "on this matrix would partly be a gene-coverage comparison. Do not run x5 on it.")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
