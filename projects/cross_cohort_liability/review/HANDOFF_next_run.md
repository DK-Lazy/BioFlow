# Handoff for the next run (written 2026-12-15 05:0x UTC)

The scheduled task's own prompt is stale: it describes three jobs that all finished on
14 December. Read this file first, and check `git log` against whatever head the prompt
names before trusting it. Head when this was written: `82ceeb0`, pushed to `main`.

## The live thing: Kaggle Version 6, running since ~04:52 UTC

`notebook4a7660383a`, version name **"x1 extract ADT block"**, Accelerator **None** (CPU, so
no GPU quota), internet on. It runs
`projects/cross_cohort_liability/steps/x1_extract_adt_block.py` at head and takes roughly
3-4 h: ~3 h of that is the 7.19 GB download, which v5 did in 3 h 03 m on a single stream.

Expected in `/kaggle/working`:

```
adt_counts.npy            647366 x 192 float32, ~497 MB
gene_subset_csr.npz       ~2117 genes (2000 by dispersion + the cognate list), CSR
adt_features.tsv          var position, name, nnz, mean for each of the 192
gene_subset_features.tsv  column, var position, name, nnz, mean, var, requested flag
cell_meta.tsv             647366 rows: the 25 obs columns + total_rna_counts,
                          n_genes_detected, total_adt_counts
x1_extract_receipt.json   sha256 of the source and of every output, shapes, timings
```

**Check these before trusting the run**, in this order:

1. `x1_extract_receipt.json` → `sha256_matches_x0_run5` must be `true`. That pins this
   download to the one v5 recorded (`ec48f328…b334`). If it is false, the deposited file
   changed and nothing downstream should be built on it until that is understood.
2. `shape.n_antibody` must be 192 and `shape.n_gene` 24,737. Those come from
   `var/feature_types`, re-read in this run rather than carried from x0.
3. `adt.cells_with_any_adt`. The step exits 1 if this is 0, which would mean the antibody
   columns are empty in `layers/raw`; the fix is `--layer X`, not a new cohort.
4. `genes.requested_missing` — cognate genes that are not in `var/_index`. A long list here
   means the gene symbols and the file's feature axis disagree, which is a crosswalk
   problem, not an extraction problem.

If the run failed: the log is in the Kaggle Output/Logs tab. Do not re-download to
diagnose; the receipt and the log say enough.

## Settled on 15 December — do not repeat

- **The panel crosswalk — DONE.** `review/x0_panel_crosswalk_verdict_20261215.md`.
  112 of our 140 channels match a file feature (100 high-confidence, 12 needs-review);
  105 of the 112 carry overlapping UniProt accessions, 7 rest on token identity alone.
  Pre-registered threshold is 40, so **Stephenson stays and COMBAT is not needed.**
- **The 115 figure is retired.** It described the paper's table, not the file. Do not quote
  it again; 112 is the file's number.
- The crosswalk outputs are in the repo at `projects/cross_cohort_liability/crosswalk/`,
  carried over from the Mac by value and verified byte-identical by sha256. The builder,
  the per-token resolutions and the UniProt response cache stay on the Mac under
  `~/DeepSeek-Harness-Tasks/panel_crosswalk/` and are **not** backed up.
- Everything in the 14 December handoff is still settled: the ADT answer, nt_fetch, the
  citeseq census, the failed positional join, x0 v1-v5.

## Then, in order

1. Accept or reject the x1 outputs against the four checks above.
2. **The measurement step — the GPU one.** Per-marker ceiling-normalised RNA imputability
   on this cohort via totalVI, compared against our 42 reliable markers. Inputs are
   `adt_counts.npy` + `gene_subset_csr.npz` + `cell_meta.tsv`, which means the 7.19 GB
   never moves again. GPU quota is essentially untouched: 2.7233 h settled in total.
3. Before that step is written, two decisions have to be made and recorded, not assumed:
   - **the cognate transcript for the 7 token-only markers** (HLA-ABC, HLA-DR, CD45RA,
     CD45RO, IgM, IgD, CD158b). None of them is a single gene product. Either name the
     transcript per marker with a stated reason, or exclude them and say so. They must not
     silently inherit a gene.
   - **the multi-gene markers** `AB_CD3` and `AB_CD8`: CD3D/E/G and CD8A/B. Same problem,
     smaller. Analysable, but not interpretable as a clean single-gene readout.

## Carried forward, unchanged

- The overlap is a match on **target identity**, never on antibody **clone**. Two
  antibodies against the same protein can differ in clone and affinity, which is a real
  confounder for a between-cohort comparison. No crosswalk and no cohort swap fixes it.
  It is a stated limitation.
- Cell counts per sample appear in no metadata anywhere; panel version is unknown.
- `deepseek_run` / `deepseek_check` with `wait_seconds` above ~60 **times out at the
  bridge, and the timeout kills the job**. This was proven twice on 15 December: a `nohup`
  launch and a foreground launch both died around token 90 of 286. The working pattern is
  a short `wait_seconds` (≤55) to capture the `job_id`, then `deepseek_check` to poll.
- The DeepSeek sandbox is **workspace-write only**: it cannot write to
  `~/Documents/deepseek-harness`, and `/bin/ps` is blocked. The Mac's Linux VM
  (`device_bash`) sees only the mounted folders and cannot see
  `~/DeepSeek-Harness-Tasks` at all. The two cannot exchange files through the
  filesystem; print the file and re-write it, then verify the sha256.
- Kaggle editor on a Mac: select-all is `Meta+a`. `Control+a` is beginning-of-line and
  corrupts the cell.
- A delayed firing can overlap the next scheduled one. Check `git fetch` right before a push.
