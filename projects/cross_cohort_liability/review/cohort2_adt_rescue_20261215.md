# There is no small route to the DB1-DB7 ADT counts -- 2026-12-15 ~10:00 UTC

## The question

28 of GSE314416's 54 ADT files (pools DB1-DB7) carry feature names and barcodes but zero
stored counts. Before any GPU is spent on cohort 2, one thing had to be settled: is there a
route to those counts that does not require the 11 GB Seurat object?

## The answer: no

Checked exhaustively (Zenodo REST, both record versions and the concept DOI, GEO SOFT and
FTP for the series and its SuperSeries, and the project's public code repository):

- **Zenodo 19029108 holds 8 files, 31.27 GB total.** The only per-cell ADT is
  `sobjs_all_both_corr_clust.rds`, **11,028,788,502 bytes**. Nothing else in the record is
  per-cell ADT: `cytof.tar` (19.04 GB) is mass cytometry; `mofa_model_final_object_v1.rds`
  (918 MB) is a MOFA model; the two `processed_*_data.RData` files were opened and contain
  stool metabolomics, species, Olink and CyTOF only; the two pseudobulk RNA files carry no
  ADT. Version v1 (18012243) has the same 11 GB file and no smaller one.
- **No other deposit exists.** The record's `related_identifiers` names only the paper DOI.
  No figshare, Synapse, OSF, Box, Dropbox or bucket link appears in the record, its
  description, either version, the code repository, or the paper's data-availability
  statement.
- **GEO has no second route.** All 108 samples have exactly one supplementary file each;
  **0 of the 56 DB1-DB7 samples has a second matrix file**. The series-level `suppl/`
  directory holds only `GSE314416_RAW.tar` (1.25 GB, a repackaging of the same 108 files --
  its size matches the filelist sum to within tar padding, so it cannot contain populated
  DB1-DB7 ADT), a 3.7 kB feature reference and two cell-metadata `.rds`. GSE314416 is a
  SubSeries of **GSE314923**; the only sibling is **GSE314922**, which is bulk RNA-seq.

## The one sub-2 GB ADT file, and why it does not help

`allgenes_pseudobulk_adt_followup.rds`, **1,750,111 bytes**, was downloaded and opened:
25 cell-type matrices of 138 ADT features x up to 34 sample columns. It is
**sample-level pseudobulk**, DSB-normalised and scaled -- not per-cell counts -- and it
covers 17 baseline samples, a subset of DB1-DB7. This project's estimator needs per-cell
counts. It cannot be substituted.

## The emptiness is confirmed independently

Two `.h5` files freshly downloaded and opened with h5py:

| sample | pool | bytes | `/matrix/shape` | len(data) | nonzero |
|---|---|---:|---|---:|---:|
| GSM9396036 | DB1 ADT | 82,950 | [140, 19911] | 0 | **0** |
| GSM9396044 | DB10 ADT | 644,501 | [140, 4482] | 565,536 | 565,536 |

DB1's `indptr` is 19,912 zeros and `data`/`indices` are zero-length. Its 140 feature names
match the TotalSeq-C reference exactly, which is what makes the file look usable. The DB1
**GEX** file carries `Gene Expression` features only, so it does not hold the ADT either.

## What this means, and what is NOT yet decided

The honest options are three, and **none of them is chosen yet, because x4 decides whether
cohort 2 matters at all**:

1. **Use DB8-DB14 only** -- 26 populated ADT files, roughly half the donors, real counts,
   no 11 GB download. The obvious default. The usable donor count must be read off those
   26 files; it is not 41 and not 110.
2. **Take the 11 GB `.rds`.** Not refuted, just expensive and untested: it is an R object,
   and no ranged or streaming extraction was attempted.
3. **A fallback cohort.** CXG `ed9185e3-...` and `b0cf0afa-...` raw metadata is already on
   disk at `~/DeepSeek-Harness-Tasks/cohort2_locate/raw/` and needs no network.

Deciding between these before x4 reports would be spending judgement on a cohort that may
turn out to be irrelevant.

## Not checked

The 11 GB `.rds`, `cytof.tar`, the MOFA object and the three `RAW.tar` archives were never
downloaded (50 MB cap on the task). Claims about them rest on file listings, sizes and the
public analysis code, not on opening them. No partial or ranged extraction of the 11 GB
object was attempted. Raw material is in `~/DeepSeek-Harness-Tasks/cohort2_adt_rescue/`.
