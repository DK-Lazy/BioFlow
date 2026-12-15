# Cohort 2 is GSE314416, it is open, and half its deposited ADT matrices are empty

2026-12-15 ~09:05 UTC. Settled from files fetched by the DeepSeek Harness task in
`~/DeepSeek-Harness-Tasks/cohort2_locate/`; every claim below traces to a logged HTTP 200
in that folder's `fetch_log.tsv` (188 lines) or to a file on disk there.

## "Babdor" is GSE314416

NCBI `Babdor[All Fields]` against `gds` returns four series. Three are unrelated
(GSE307398, a colorectal-cancer trial) or are the bulk/SuperSeries companions. The one
that matches is:

- **GSE314416** — *Immune-microbiome coordination defines interferon setpoints in healthy
  humans [CITE-seq and WMS]*, Homo sapiens, **108 samples**, the ImmunoMicrobiome study of
  **110 healthy participants**. Parent SuperSeries GSE314923 (216 samples); bulk RNA-seq
  companion GSE314922.

Two independent confirmations that this is the project's "Babdor":

1. **The panel is 140 features.** Every ADT file reports `n_features = 140`, feature type
   `Antibody Capture`. The frozen crosswalk in this project says "112 of 140 match" — the
   140 is this panel. Nothing else in the project has 140 features; Stephenson has 192.
2. **The sample arithmetic.** 54 ADT files + 54 GEX files = 108, exactly GSE314416's
   sample count. Sample IDs run GSM9396035–GSM9396142, named `XHLT2-POOL-DB<1..14>-SCG<1..4>`.

GSE314416 was already sitting in the completed census (`citeseq_census/census.tsv`) as
"110 healthy participants, panel unstated", unranked because the panel size was missing.
Nobody connected it to the name "Babdor".

## Two numbers in the project are wrong

- **Cohort 2 is ~110 donors, not 41.** The project has carried "Babdor (41 供体)" since the
  first handoff. The deposit describes 110 healthy participants. 41 appears nowhere.
  Treat 41 the way 120 was treated for Stephenson: as a figure that does not describe the
  deposited data. The exact donor count must be read off the files, not off a paper.
- **Cohort 2 is all-healthy.** Stephenson is 92 COVID + controls. So "cohort" and "disease
  state" are confounded in the obvious comparison. This is not fatal and may be an
  advantage: once x4 reads Stephenson's `Status_on_day_collection_summary`, the clean
  contrast is **Stephenson controls vs GSE314416 healthy** (cohort effect with disease held
  fixed), with **Stephenson COVID vs Stephenson controls** as the internal disease contrast
  in the same cohort. That is a better design than the one the project had. It also means
  the comparison cannot be run until the Stephenson split is known — another reason x4
  comes first.

## The trap: 28 of 54 deposited ADT matrices contain no counts

The harness downloaded all 54 ADT `.h5` files (all HTTP 200, open, no application needed)
and parsed each. The parse summary is in `cohort2_locate/raw/babdor_adt_parse_summary.json`.

| pools | files | `n_data` (stored non-zeros) | file size | barcodes |
|---|---:|---|---|---|
| DB1–DB7 | **28** | **0** | 50–85 KB | 5,400–20,600 |
| DB8–DB14 | **26** | 535,000–1,050,000 | 618 KB–1.15 MB | 4,200–8,400 |

The DB1–DB7 files carry 140 feature names and a full barcode list and **no data**. The file
sizes corroborate the parse independently: a 140 × 16,000 ADT matrix with real counts
cannot be 75 KB. Note the inversion — the empty files have *more* barcodes (16–20 k) than
the populated ones (4–8 k), which is what unfiltered barcode lists look like next to
filtered matrices.

**Consequence if this is not caught:** anyone building cohort 2 from the GEO ADT files
would silently lose roughly half the donors, or — worse — read 140 × 16,000 zeros as
measurements, which would drive every per-marker correlation toward zero and look exactly
like the "cohort effect" the project is trying to detect. This is the single most dangerous
thing found this run.

**Where the missing counts probably are:** Zenodo record **19029108**, file
`sobjs_all_both_corr_clust.rds`, **11,028,788,502 bytes** (HTTP 200, logged), plus
`mofa_model_final_object_v1.rds` (918 MB). An 11 GB processed Seurat object is the likely
home of the complete ADT assay. It is an `.rds`, so reading it needs R or `anndata2ri`/
`rpy2`, and 11 GB does not fit in a Kaggle notebook's working disk alongside anything else.

## What has to be settled before cohort 2 is used

1. Whether DB1–DB7's ADT counts exist anywhere downloadable — the Zenodo rds, a different
   GEO supplementary file, or not at all. **Do not proceed on the assumption that they do.**
2. The real donor count, read from the files, for whichever subset turns out usable. If
   only DB8–DB14 are usable, cohort 2 may be well under 110, and the design has to be
   re-costed against that before any GPU is spent.
3. The marker crosswalk against Stephenson, recomputed from the actual 140 names
   (`cohort2_locate/raw/babdor_adt_feature_names_0.txt`), not from the paper. **8 of the
   140 are isotype controls** (Mouse IgG1/IgG2a/IgG2b κ, Rat IgG1/IgG2a/IgG2b κ, Armenian
   Hamster IgG), so the real antibody count is 132. Several more are not surface-marker
   targets in the project's sense (Ig light chain κ and λ, TCR α/β, TCR Vα7.2, TCR Vδ2),
   and the names carry Billipore-style prefixes and CD-number aliases
   (`anti-human-CD279-TotalSeqC` = PD-1, `anti-human-CD274-(B7-H1,-PD-L1)` = CD274) that
   the existing crosswalk's target-identity matching must handle.

## State of the harness task

The task was launched at 08:37 UTC and was still writing `fetch_log.tsv` at 08:47. Its
three deliverables (`summary.md`, `babdor_findings.md`, `fallbacks.tsv`) had **not** been
written as of 08:50, so the Part 2 fallback verification and the Part 3 overlap count are
not done. Its raw evidence is all on disk and is what this note is built from.

A procedural note, because it cost a job handle: `deepseek_check` was called with
`wait_seconds = 240`. The documented bridge limit is ~60 s. The call timed out, the bridge
forgot the `job_id`, and the task could only be followed afterwards by looking at file
mtimes. The underlying process survived. **Never pass more than 55.**

## Fallbacks, still unverified

The task had not reached them. From the census, in order: CXG
`ed9185e3-5b82-40c7-9824-b2141590c7f0` (46 donors, 188 markers, blood, GEO GSE161918) and
CXG `b0cf0afa-…` (Hao 2021, 8 donors, 228 markers, PBMC). Raw metadata for both, plus
GSE161918's and GSE164378's file lists and GSE164378's antibody table
(`GSE164378_Antibody_HTO_info.xlsx`), is already downloaded in `cohort2_locate/raw/` and
needs no new network access to evaluate.
