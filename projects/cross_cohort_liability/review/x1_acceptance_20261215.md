# x1 accepted — 2026-12-15 ~06:45 UTC

Kaggle `notebook4a7660383a` **Version 6** ("x1 extract ADT block"), Accelerator None,
finished **successful** in **1 h 11 m 48 s** (4308.2 s) — not the 3-4 h the handoff
predicted. The download ran at 1.4-1.8 MB/s early and finished well inside an hour; the
v5 estimate was built from one slow stream.

Run at BioFlow `82ceeb0`. Six output files in `/kaggle/working`.

## The six checks

| # | check | value | verdict |
|---|---|---|---|
| 1 | `sha256_matches_x0_run5` | `true`, `ec48f328…b334` | pass — same bytes as v5 |
| 2 | `shape.n_antibody` / `n_gene` | 192 / 24737 (of 24929) | pass |
| 3 | `adt.cells_with_any_adt` | 643 071 of 647 366 (99.34 %) | pass |
| 4 | `genes.requested_missing` | `[]`, `n_requested_found` 117 | pass — crosswalk is clean |
| 5 | `IGHM` / `IGHD` present? | **open** | needs `gene_subset_features.tsv` |
| 6 | donor count: 120 vs 130/143 | **open** | needs `cell_meta.tsv` |

`antibody_contiguous: true`, `median_adt_counts_per_cell` 1602, `genes.n_kept` 2061
(2000 by dispersion + 117 requested, 56 of which were already in the dispersion set).
Outputs: `adt_counts.npy` 497 MB, `gene_subset_csr.npz` 448 MB, `cell_meta.tsv` 148 MB,
plus the two feature tables and the receipt. The 7.19 GB source was deleted inside the run.

Checks 5 and 6 are left open deliberately: both are one-line reads of files that only exist
inside Kaggle, and x2's dry run has to read those same files anyway. Downloading 1 GB to the
Mac to answer two questions that the next step answers for free is not worth it.

## What x2 will report, and what it can already be predicted to find

Replaying `build_marker_table` against the crosswalk bounds the answer before the run:

- 112 panel markers carry a `file_name`; 5 are excluded by the frozen decision table
  (HLA-ABC, HLA-DR, CD158b, CD45RA, CD45RO).
- Since `requested_missing` is empty, **every accession-derived cognate gene is in the
  extract**, so no marker can be lost to a missing gene. That fixes the count at
  **105 included**, plus IgM and IgD if `IGHM`/`IGHD` cleared the top-2000 dispersion cut.
- So the result is 105, 106 or 107 markers, and check 5 decides which.

## Three corrections made to `x2_totalvi_imputability.py` before it is ever run

It was written while x1 was still running and had never been executed.

1. **It would have crashed on the GPU.** `setup_anndata` registers on the AnnData *instance*
   it is handed; the step called it on `adata[~mask].copy()` and then constructed
   `TOTALVI(adata[~mask].copy())` — a second, unregistered copy. One object now.
2. **The dry run was not dry.** It loaded `adt_counts.npy`, the CSR and all of
   `cell_meta.tsv` as Python lists (over a GB) to build a table that needs only the two
   feature tsvs. Split into `read_feature_names` / `load_matrices`, with a streaming
   `scan_meta` that settles the donor count in one pass. The dry run now also prints the
   `IGHM`/`IGHD` membership outright — checks 5 and 6, before any GPU.
3. **`--max-epochs 200` was wrong for this size.** At 647 366 cells scvi's own heuristic is
   ~12 epochs; 200 would be hours of quota for no gain. Default is now 0 = let scvi decide,
   with `early_stopping=True`.

None of this touches the frozen decisions, the ceiling definition, or the exclusion list.
