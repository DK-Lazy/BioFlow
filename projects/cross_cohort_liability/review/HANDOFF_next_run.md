# Handoff for the next run (rewritten 2026-12-15 ~06:00 UTC)

The scheduled task's own prompt is stale by two days: it describes three jobs that all
finished on 14 December and an ADT question that is closed. Read this file first, and check
`git log` against whatever head the prompt names.

## The live thing: Kaggle Version 6, still running

`notebook4a7660383a`, version **"x1 extract ADT block"**, Accelerator **None** (CPU, no GPU
quota), internet on. Started ~04:52 UTC; confirmed **Running** at 05:35 UTC. It runs
`steps/x1_extract_adt_block.py` at head. ~3 h of its 3-4 h is the 7.19 GB download (v5 did
it in 3 h 03 m on one stream), so expect it to land **~08:00-09:00 UTC**.

Expected in `/kaggle/working`: `adt_counts.npy` (647366 x 192 f32, ~497 MB),
`gene_subset_csr.npz` (~2117 genes), `adt_features.tsv`, `gene_subset_features.tsv`,
`cell_meta.tsv` (647366 x 28), `x1_extract_receipt.json`.

**Check these before trusting it**, in this order:

1. `sha256_matches_x0_run5` must be `true` — pins this download to v5's (`ec48f328…b334`).
2. `shape.n_antibody` == 192, `shape.n_gene` == 24737, both re-read from `var/feature_types`.
3. `adt.cells_with_any_adt` != 0. The step exits 1 if it is; the fix is `--layer X`, not a
   new cohort.
4. `genes.requested_missing` — a long list is a crosswalk problem, not an extraction one.
5. **New:** does `gene_subset_features.tsv` contain `IGHM` and `IGHD`? See the decision doc.
6. **New:** `cell_meta.tsv` donor count. The x0 inventory found `patient_id` with **130**
   categories and `sample_id` with **143**, but the project has been carrying "120
   individuals (92 COVID + 28 control)" from the paper. Those do not agree. Settle it from
   the file and correct whichever is wrong — do not average them or quote both.

## Settled on 15 December — do not repeat

- **The panel crosswalk — DONE.** 112 of 140 match (100 high-confidence, 12 needs-review);
  105 carry overlapping UniProt accessions, 7 rest on token identity. Threshold was 40, so
  **Stephenson stays and COMBAT is not needed.** `review/x0_panel_crosswalk_verdict_20261215.md`.
- **The 115 figure is retired.** It described the paper's table, not the file. 112 is the
  file's number.
- **The two owed decisions are now made and frozen**, before any imputability number
  existed: `review/x2_ambiguous_marker_decisions_20261215.md`. In short — of the 7
  token-only markers, **IgM→IGHM and IgD→IGHD are in**; HLA-ABC, HLA-DR and CD158b are out
  because their ambiguity is donor-genotype dependent and therefore leaks into the cohort
  term itself; CD45RA and CD45RO are out because they are one gene (PTPRC) under 3'
  chemistry and would enter the same number twice. `AB_CD3` → CD3D+CD3E+CD3G and `AB_CD8` →
  CD8A, each with pre-registered sensitivity variants.
- **The catch inside that decision:** `cognate_genes.txt` is derived from the accession
  evidence column, so the 7 token-only markers contributed *no genes at all*. `IGHM` and
  `IGHD` were therefore never requested and are in the extract only if they cleared the
  top-2000 dispersion cut. If either is missing it is excluded and named as excluded — a
  second 7.19 GB download for two markers is not justifiable.
- Everything in the 14 December handoff stays settled: the ADT answer, nt_fetch, the
  citeseq census, the failed positional join, x0 v1-v5.

## Then, in order

1. Accept or reject x1 against the six checks above.
2. Submit `steps/x2_totalvi_imputability.py` on **Kaggle GPU**. It was written 15 Dec while
   x1 was still running and has **never been run against real x1 outputs** — run it with
   `--dry-run` first, which builds the marker table and stops before touching a GPU. Verify
   the `cell_meta.tsv` header matches `--batch-key sample_id --donor-key patient_id`, then
   run for real. GPU quota is essentially untouched: 2.7233 h settled in total.
   - It needs x1's outputs as a Kaggle Dataset (or re-attached notebook output), not a
     re-download.
3. Compare the per-marker result against the existing 42 reliable markers.

## Carried forward, unchanged

- The overlap is a match on **target identity**, never on antibody **clone**. Two antibodies
  against one protein can differ in clone and affinity, which is a real confounder for a
  between-cohort comparison. No crosswalk and no cohort swap fixes it. Stated, not engineered away.
- Cell counts per sample appear in no metadata; panel version is unknown.
- `deepseek_run` / `deepseek_check` with `wait_seconds` above ~60 **times out at the bridge,
  and the timeout kills the job**. Short `wait_seconds` (≤55) to capture the `job_id`, then poll.
- The DeepSeek sandbox is workspace-write only and cannot see `~/Documents/deepseek-harness`;
  `device_bash` cannot see `~/DeepSeek-Harness-Tasks`. They cannot exchange files through the
  filesystem — print and re-write, then verify the sha256. (`~/DeepSeek-Harness-Tasks` is also
  not a connected folder for this session; `device_list_dir` gives names only.)
- Kaggle editor on a Mac: select-all is `Meta+a`. `Control+a` corrupts the cell.
- A delayed firing can overlap the next. `git fetch` right before a push.
