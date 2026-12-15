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

## The live thing

**x3 is RUNNING on Kaggle GPU T4 x2**, started 2026-12-15 ~08:20 UTC, in its own notebook
`g112211/x3-rna-only-imputability-leak-removed` (a fork of the x2 notebook, so the x1 output
is attached the same way). It runs `--dry-run` then both arms. Two arms plus a ridge is
longer than x2's 25 min; budget ~an hour. **Read its Logs first; do not launch another.**

A separate firing also has `notebook7f192fac9f` **v4** running — that is x2 with only the
Spearman-Brown ceiling fixed. It is still leaked and its numbers are still not usable. Let it
finish, but do not build on it.

Read the two CONTROL lines in the x3 log before anything else:

1. `CONTROL depth`  — Spearman(r, mean counts). x2 leaked at **+0.791**. If it is still
   above ~+0.5 the leak is not fixed and the run is rejected again.
2. `CONTROL atlas`  — Spearman(atlas `rna_r`, r) over the 14 shared markers. x2 was
   **−0.675**. It must be **positive**. Negative again means the quantity is still wrong.

Only if both move does `x3_imputability.json` mean anything. Then `CONTROL arms agree`
decides which arm is the measurement: if A ≈ B keep totalVI, if A is inflated relative to B
use B and say why.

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
