# Handoff for the next run (rewritten 2026-12-15 ~08:10 UTC)

The scheduled task's own prompt is stale by three days. Read this file and `git log` first.

## State

- **x1 is done and accepted** (Kaggle `notebook4a7660383a` v6). See `review/x1_acceptance_20261215.md`.
- **x2 ran to completion and is REJECTED.** Not a failed job — a successful job measuring the
  wrong thing. totalVI's encoder was handed the held-out cells' own protein at inference, so
  the score is largely protein autoencoding. Full argument and the three diagnostics:
  `review/x2_verdict_leakage_20261215.md`. Numbers kept as evidence in
  `results/x2_imputability.tsv`. **Do not cite any imputability figure from x2.**
- **`steps/x3_rna_only_imputability.py` is the corrected measurement** — two arms (A: totalVI
  with the held-out protein zeroed; B: scVI RNA-only latent → ridge). It imports its helpers
  from x2, so both files must stay present. It is running now; see below.

## Nothing is running

x1 and x2 have both landed. Read `review/x1_acceptance_20261215.md` and
`review/x2_first_run_20261215.md` — the second has both the first (wrong) and the corrected
numbers, and says why the first was wrong.

**Where it stands:** Stephenson now has 107 markers with a ceiling-normalised imputability
(Kaggle `notebook7f192fac9f` v4, output `x2_imputability.json`). The donor count is settled
from the file: **130 patients, 143 samples, 647 366 cells** — the paper's 120 does not
describe this matrix. `IGHM` and `IGHD` both survived the dispersion cut, so IgM and IgD are
in and the count is 107, not 105.

## Next, in order

1. **The missing-protein audit.** scvi warned that some of the 107 markers are all-zero in
   some of the 143 samples. Count which and how many. This is the panel-version question
   finally showing up in the data, and a marker absent from a subset of donors loads onto
   the cohort term the paper is trying to measure. `override_missing_proteins` was
   deliberately left unset.
2. **The COVID/control split**, read from `Status_on_day_collection_summary` in
   `cell_meta.tsv`. 130 patients, split unknown.
3. **Babdor.** The same ceiling-normalised measurement on the second cohort, then the
   comparison against Stephenson and against the 42 reliable markers in
   `projects/protein_liability/results/rna_atlas_reliable_markers.tsv`. That comparison is
   the paper.

## Settled — do not repeat or re-open

- **Donor count is 130** (`patient_id`), 143 `sample_id`, 647,366 cells, read from the file.
  The paper's "120 individuals" does not describe the deposited matrix. Correct 120 wherever
  it still appears; do not average and do not quote both.
- The atlas reliable set is **38** markers, not 42. **14** of them are in the 107. That 14 is
  the whole cross-cohort comparison set.
- Panel crosswalk: 112 of 140 match, threshold was 40, Stephenson stays, COMBAT not needed.
  The 115 figure is retired.
- The two ambiguous-marker decisions, frozen before any number existed:
  `review/x2_ambiguous_marker_decisions_20261215.md`. 107 included / 5 excluded is correct.
- Everything in the 14 December handoff: the ADT answer, nt_fetch, the citeseq census.

## Carried forward, unchanged

- The overlap is a match on **target identity**, never on antibody **clone**. Real confounder
  for a between-cohort comparison. Stated, not engineered away.
- Cell counts per sample appear in no metadata; panel version is unknown.
- `deepseek_run` / `deepseek_check` with `wait_seconds` above ~60 times out at the bridge and
  the timeout kills the job. Short waits (≤55) to capture the `job_id`, then poll.
- Kaggle on a Mac: select-all is `Meta+a`. The editor is in an iframe — locators do not reach
  it; use `tab.click(x,y)` plus `keyboard.insertText`. Clone BioFlow into `/tmp` in the
  notebook rather than typing long scripts.
- Kaggle username is **g112211** (`/code/g112211/<slug>`).
- A notebook's output file opens in a browser tab rather than downloading; read it with
  `page.evaluate(() => document.body.innerText)` and parse there.
- GPU quota is barely touched: x2 cost 25 min.
- A delayed firing can overlap the next. `git fetch` right before a push.
