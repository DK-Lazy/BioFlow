# Handoff for the next run (rewritten 2026-12-15 ~09:10 UTC)

The scheduled task's own prompt is stale by four days. Read this file and `git log` first.

## State

- **x1 done and accepted** (Kaggle `notebook4a7660383a` v6). `review/x1_acceptance_20261215.md`.
- **x2 REJECTED** — a successful run of the wrong measurement (protein leaked into the
  encoder at inference). Numbers kept as evidence in `results/x2_imputability.tsv`.
  **Do not cite any imputability figure from x2.** `review/x2_verdict_leakage_20261215.md`,
  with one correction applied in the x3 verdict below.
- **x3 RAN AND IS ACCEPTED, arm B only** (Kaggle `g112211/x3-rna-only-imputability-leak-removed`
  v1, 2400.3 s, output `x3_imputability.json`). Full argument:
  `review/x3_verdict_20261215.md`. In one line: the depth control collapsed from +0.791 to
  **+0.191** in arm B, so the leak is gone; **arm A is discarded** (still +0.472 on depth,
  p=3e-7, and 3 markers still above their ceiling); the atlas gate that reads as a failure
  (−0.420) has **no power at n=14** (95 % CI [−0.777, +0.143]) and is retired as a gate.

## Nothing is running on Kaggle

GPU quota barely touched: x2 ~25 min, x3 40 min.

## Next, in order

1. **`steps/x4_donor_split_reproducibility.py` — written, not yet run. This is the
   go/no-go for the whole project.** x3's holdout was a random 10 % of *cells*, so the
   held-out cells belong to donors the model trained on. That is within-donor
   interpolation, and it is not comparable to anything cross-cohort. x4 splits the 130
   patients into two disjoint, cell-count-balanced halves, fits arm B on each half's
   donors only, scores it on the other half's cells, and reports
   `Spearman(r_1to2, r_2to1)` over the 107 markers — both sides donor-blocked, same
   estimator, n=107.
   - **High** → the per-marker estimate is real, and a later low cross-cohort correlation
     is a genuine cohort effect. That is the paper.
   - **Low** → the estimate is donor-set noise and no cross-cohort comparison can mean
     anything. Stop here, before a second cohort is located and a second GPU budget spent.
   The missing-protein audit and the COVID/control split (`Status_on_day_collection_summary`)
   ride along in the same pass — both were owed and both bear on the cohort term.
   Run it the way x3 was run: clone BioFlow into `/tmp` in the notebook, add
   `notebook4a7660383a` as the input, GPU T4 x2. Pass `--x3` pointing at x3's output to get
   the inflation estimate for free. `--dry-run` first; it stops before training and writes
   the donor split.

2. **Cohort 2 is LOCATED: "Babdor" is GEO `GSE314416`.** Full argument and evidence:
   `review/cohort2_located_20261215.md`. 110 healthy participants, 108 samples
   (54 ADT + 54 GEX `.h5`), 140-feature TotalSeq-C Antibody Capture panel, all open and
   all fetched at HTTP 200. Confirmed two ways: the 140 is the 140 in the frozen
   crosswalk's "112 of 140", and 54+54 is exactly GSE314416's sample count.
   **Three things must be settled before any GPU is spent on it:**
   - **28 of the 54 ADT files (pools DB1–DB7) contain ZERO stored values** — feature names
     and barcodes but no counts, 50–85 KB each against 618 KB–1.15 MB for the populated
     DB8–DB14. Reading those zeros as measurements would push every per-marker correlation
     toward zero and look exactly like the cohort effect the project wants to find. The
     missing counts are probably in Zenodo record **19029108**,
     `sobjs_all_both_corr_clust.rds`, **11 GB** (plus a 918 MB MOFA object). Settle this
     first.
   - **"41 donors" is wrong**, the way "120" was wrong for Stephenson. Read the count off
     the files, for whichever subset is usable.
   - **Cohort 2 is all-healthy**, so cohort and disease state are confounded. The clean
     design is Stephenson-controls vs GSE314416-healthy, with Stephenson-COVID vs
     Stephenson-controls as the internal contrast — which needs the Stephenson split that
     x4 reads. Another reason x4 comes first.
   The 140 marker names are on disk at
   `~/DeepSeek-Harness-Tasks/cohort2_locate/raw/babdor_adt_feature_names_0.txt`; **8 are
   isotype controls**, so the real antibody count is 132. Recompute the crosswalk from
   those names, not from the paper.
   Fallbacks (CXG `ed9185e3-…`, CXG `b0cf0afa-…`) were not reached by the task, but their
   raw metadata is already downloaded in `cohort2_locate/raw/` and needs no network.

3. **Only then the cross-cohort comparison**, with the x4 yardstick in hand.

## Settled — do not repeat or re-open

- **Arm B is the measurement. Arm A is out.** Do not report `r_A` / `imputability_A`.
- **The atlas control is a recorded number, not a gate.** Besides having no power at n=14,
  the atlas's `rna_r` comes from a different estimator on different data, so any difference
  confounds cohort with method. No sample size fixes that. The cross-cohort comparison must
  be the same estimator on both sides.
- **x2's second leakage diagnostic is retired.** The negative atlas correlation was listed
  as proof of leakage; arm B cannot leak by construction and the negative correlation
  survives in it. The leakage case rests on the depth signature alone, which is sufficient.
- **Donor count is 130** (`patient_id`), 143 `sample_id`, 647,366 cells, read from the
  file. The paper's "120 individuals" does not describe the deposited matrix. Correct 120
  wherever it still appears; do not average and do not quote both.
- The atlas reliable set is **38** markers, not 42. **14** of them are in the 107.
- Panel crosswalk: 112 of 140 match, threshold was 40, Stephenson stays, COMBAT not needed.
  The 115 figure is retired.
- The two ambiguous-marker decisions: `review/x2_ambiguous_marker_decisions_20261215.md`.
  107 included / 5 excluded is correct.
- Everything in the 14 December handoff: the ADT answer, nt_fetch, the citeseq census.

## Also landed, outside this project

- **nt_fetch_20261214 is complete and clean**: 128/128 OK, 0 FETCH_FAILED, all three
  validation columns present, CDS mod-3 and translation-length checks 128/128.
  **13 of 128 do not match the UniProt input sequence** and are listed with deltas in
  `~/DeepSeek-Harness-Tasks/nt_fetch_20261214/summary.md` — mostly isoform or
  immunoglobulin-segment mismatches (CR1 Δ450, CR2 Δ59, ITGA6 Δ−57, CD163 Δ−35). It belongs
  to the paused `protein_liability` project; nobody has acted on it.
- **citeseq_census is complete**: 124 confirmed rows (every one with an `adt_evidence`
  quote from the source metadata), 69 unconfirmed, GEO capped at 100 hits per query,
  BioStudies exhausted for `CITE-seq`, CXG 57 of 414 collections detail-fetched.

## Carried forward, unchanged

- The panel overlap is a match on **target identity**, never on antibody **clone**. Real
  confounder for a between-cohort comparison. Stated, not engineered away.
- Cell counts per sample appear in no metadata; panel version is unknown.
- `deepseek_run` / `deepseek_check` with `wait_seconds` above ~60 times out at the bridge.
  Short waits (≤55) to capture the `job_id`, then poll. **Confirmed the hard way on
  15 Dec: a 240 s `deepseek_check` timed out, the bridge forgot the `job_id`, and the job
  could then only be followed by file mtimes.** The process itself survived. Never exceed 55.
- Kaggle on a Mac: select-all is `Meta+a`. The editor is in an iframe — locators do not
  reach it; use `tab.click(x,y)` plus `keyboard.insertText`. Clone BioFlow into `/tmp` in
  the notebook rather than typing long scripts.
- Kaggle username is **g112211** (`/code/g112211/<slug>`).
- A notebook's output file opens in a browser tab rather than downloading; read it with
  `page.evaluate(() => document.body.innerText)` and parse there. The run log, however, is
  inside an iframe — read it from the **Logs tab's ariaSnapshot**, not from `innerText`.
- A delayed firing can overlap the next. `git fetch` right before a push.
