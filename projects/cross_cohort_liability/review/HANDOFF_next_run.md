# Handoff for the next run (rewritten 2026-12-15 ~06:50 UTC)

The scheduled task's own prompt is stale by two days. Read this file and `git log` first.

## State

- **x1 is done and accepted.** Kaggle `notebook4a7660383a` v6, successful, 1 h 12 m.
  Checks 1-4 pass; see `review/x1_acceptance_20261215.md`. Two checks stay open and are
  answered by x2's dry run: whether `IGHM`/`IGHD` survived the dispersion cut, and the
  donor count (paper says 120; the x0 inventory saw 130 `patient_id` / 143 `sample_id`).
- **`steps/x2_totalvi_imputability.py` has been corrected** — it would have crashed on the
  GPU (unregistered AnnData copy), its dry run loaded a gigabyte it did not need, and its
  200-epoch default was wrong for 647k cells. Details in the acceptance doc. Still never
  run against real outputs until the Kaggle job below lands.

## The live thing

Kaggle notebook running `x2_totalvi_imputability.py` with x1's v6 output attached as input.
It runs `--dry-run` first and then the real GPU pass in the same session.

Read, in order:
1. `IGHM` / `IGHD` membership lines, and `cell_meta: … n sample_id, n patient_id`.
   **Settle the donor count from the file** and correct whichever figure is wrong in the
   project docs — do not average and do not quote both.
2. `markers: N included, 5 excluded`. N must be 105, 106 or 107 (see acceptance doc). Any
   other number means the crosswalk join moved and the run is not trustworthy.
3. `x2_imputability.json` — per-marker `r_raw`, `ceiling`, `imputability`.

Then compare against the 42 reliable markers from the protein_liability atlas
(`projects/protein_liability/results/rna_atlas_reliable_markers.tsv`). That comparison is
the paper's actual claim: whether RNA-readability is a property of the gene or of the cohort.

## Settled — do not repeat

- The panel crosswalk: 112 of 140 match. Threshold was 40, so Stephenson stays and COMBAT is
  not needed. The 115 figure is retired; 112 is the file's number.
- The two ambiguous-marker decisions, frozen before any number existed:
  `review/x2_ambiguous_marker_decisions_20261215.md`.
- Everything in the 14 December handoff: the ADT answer, nt_fetch, the citeseq census, the
  failed positional join, x0 v1-v5.

## Carried forward, unchanged

- The overlap is a match on **target identity**, never on antibody **clone**. Two antibodies
  against one protein can differ in clone and affinity — a real confounder for a
  between-cohort comparison. Stated, not engineered away.
- Cell counts per sample appear in no metadata; panel version is unknown.
- `deepseek_run` / `deepseek_check` with `wait_seconds` above ~60 times out at the bridge and
  the timeout kills the job. Short waits (≤55) to capture the `job_id`, then poll.
- The DeepSeek sandbox and `device_bash` cannot exchange files; print and re-write, verify sha256.
- Kaggle on a Mac: select-all is `Meta+a`. `Control+a` corrupts the cell. The editor is in an
  iframe — locators do not reach it; use `tab.click(x,y)` plus `keyboard.insertText`.
- Kaggle username is **g112211** (`/code/g112211/<slug>`), not `dklazy`.
- A delayed firing can overlap the next. `git fetch` right before a push.
