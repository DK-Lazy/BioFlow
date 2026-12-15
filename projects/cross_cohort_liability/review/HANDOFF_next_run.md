# Handoff for the next run (rewritten 2026-12-15 ~10:30 UTC)

The scheduled task's own prompt is stale by four days. Read this file and `git log` first.
Nothing it says about "three running tasks" is current; all three finished long ago.

## FIRST THING: read x4's result

**`g112211/x4-donor-split-reproducibility` version 2 is RUNNING** (GPU T4 x2, started
~10:14 UTC, past 820 s and healthy). This is the go/no-go for the whole project. Do not
start anything else until you have read it.

Read, in this order:
1. The **Logs tab's** `HEADLINE` block. The number is
   `Spearman(r_1to2, r_2to1)` over 107 markers.
2. The two `CONTROL depth` lines. They must stay near x3 arm B's **+0.191**, not climb
   toward x2's leaked **+0.791**.
3. The `VS x3` lines, which say how much x3's cell-random holdout inflated `r_B`.
4. `x4_donor_split.json` in the Output tab, plus the missing-protein audit and the
   COVID/control tally that ride along in the log.

How to read the headline:
- **High** → the per-marker estimate is a real, stable quantity. A low cross-cohort
  correlation later is then a genuine cohort effect. That is the paper. Go to cohort 2.
- **Low** → the estimate is donor-set noise, no cross-cohort comparison can mean anything,
  and the project stops here rather than after a second GPU budget is spent. Both outcomes
  are informative; do not go looking for a reading that rescues it.

If version 2 failed, read the traceback before changing anything. Version **1 already
failed once**, at 494 s, and the reason is written up below because it is substantive.

## What this run did

### x4 run 1 failed, and the failure was the interesting part

Run 1 died with:

    ValueError: Category AP1 not found in source registry.
    Cannot transfer setup without `extend_categories = True`.

x3 held out random **cells**, so every held-out cell belonged to a `sample_id` the trained
model already had in its registry and `get_latent_representation` just worked. Holding out
**donors** means the scoring half's samples are categories the model never saw, and scvi
refuses the transfer.

That is not an accident of the split. **It is the cross-cohort problem arriving one step
early** — a second cohort is, by definition, entirely unseen batches. So the fix had to be
the one the cross-cohort step will also use, or x4 would measure the yardstick with a
different estimator than the number it is meant to calibrate.

The fix (`485887b`) is scArches surgery: `prepare_query_anndata` pads the registry,
`load_query_data` freezes the reference weights, and only the new batch embeddings are
fitted — on the scoring half's **RNA alone**. The reference latent space is unchanged, so
the ridge, still fitted only on the fitting half's donors, is applied in the space it was
learned in.

**This does not reintroduce the x2 leak.** Protein enters no model at any point: not the
reference fit, not the surgery, not the embedding of the scored cells. The only thing taken
from the scoring half is its gene counts, which is exactly what one has for a new cohort.
The `CONTROL depth` lines are there to catch it if that reasoning is wrong.

### Cohort 2: there is no small route to the missing counts

Full argument: `review/cohort2_adt_rescue_20261215.md`. In one line: **no sub-2 GB route to
the DB1-DB7 per-cell ADT counts exists.**

- Zenodo 19029108 has 8 files, 31.27 GB. The only per-cell ADT is
  `sobjs_all_both_corr_clust.rds`, **11,028,788,502 bytes**. Version v1 is the same.
- The one small ADT file, `allgenes_pseudobulk_adt_followup.rds` (1,750,111 bytes), was
  opened: it is **sample-level pseudobulk**, DSB-normalised and scaled, covering 17
  baseline samples. Not per-cell. It cannot be substituted.
- GEO has no second route: all 108 samples have exactly **one** supplementary file each,
  and **0 of the 56 DB1-DB7 samples has a second**. `GSE314416_RAW.tar` (1.25 GB) is a
  repackaging whose size matches the filelist sum to within tar padding. GSE314416 is a
  SubSeries of GSE314923; the only sibling, GSE314922, is bulk RNA-seq.
- No figshare / Synapse / OSF / bucket link appears anywhere — not in the record, either
  version, the code repository, or the paper's data-availability statement.
- Emptiness confirmed directly with h5py: DB1 ADT `len(data)=0`, `indptr` 19,912 zeros;
  DB10 ADT 565,536 stored values. The DB1 **GEX** file has `Gene Expression` features only.

**No decision was made between the three options, deliberately**, because x4 decides whether
cohort 2 matters at all:
1. **DB8-DB14 only** — 26 populated files, roughly half the donors, real counts, no 11 GB
   download. The obvious default. Read the usable donor count off those files; it is
   neither 41 nor 110.
2. **Take the 11 GB `.rds`.** Not refuted, just expensive and untested — it is an R object
   and no ranged or streaming extraction was attempted.
3. **A fallback cohort.** CXG `ed9185e3-…` and `b0cf0afa-…` raw metadata is already on disk
   at `~/DeepSeek-Harness-Tasks/cohort2_locate/raw/` and needs no network.

## Settled — do not repeat or re-open

- **Arm B is the measurement. Arm A is out.** Do not report `r_A` / `imputability_A`.
- **The atlas control is a recorded number, not a gate.** No power at n=14 (95 % CI
  [−0.777, +0.143]), and its `rna_r` comes from a different estimator on different data, so
  any difference confounds cohort with method. No sample size fixes that.
- **x2 is rejected** — a successful run of the wrong measurement (protein leaked into the
  encoder at inference). Numbers kept as evidence in `results/x2_imputability.tsv`. **Do not
  cite any imputability figure from x2.**
- **x2's second leakage diagnostic is retired.** The negative atlas correlation survives in
  arm B, which cannot leak by construction. The leakage case rests on the depth signature
  alone, which is sufficient.
- **Donor count is 130** (`patient_id`), 143 `sample_id`, 647,366 cells, read from the file.
  The paper's "120 individuals" does not describe the deposited matrix.
- The atlas reliable set is **38** markers, not 42. **14** of them are in the 107.
- Panel crosswalk: 112 of 140 match. The 115 figure is retired. **8 of cohort 2's 140 are
  isotype controls**, so its real antibody count is 132; recompute from the deposited names
  at `~/DeepSeek-Harness-Tasks/cohort2_locate/raw/babdor_adt_feature_names_0.txt`, not from
  the paper.
- 107 included / 5 excluded is correct (`review/x2_ambiguous_marker_decisions_20261215.md`).
- **"Babdor" is GEO `GSE314416`**; 110 healthy participants, all-healthy, so cohort and
  disease state are confounded. The clean design is Stephenson-controls vs GSE314416-healthy
  with Stephenson-COVID vs Stephenson-controls as the internal contrast.
- nt_fetch_20261214 (128/128 OK, 13 UniProt mismatches with deltas) and citeseq_census
  (124 confirmed / 69 unconfirmed) are complete and belong to the paused `protein_liability`
  project. Nobody has acted on them; nobody should until that project resumes.

## Carried forward, unchanged

- Panel overlap is a match on **target identity**, never on antibody **clone**. Real
  confounder. Stated, not engineered away.
- Cell counts per sample appear in no metadata; panel version is unknown.
- `deepseek_run` / `deepseek_check` with `wait_seconds` above ~60 times out at the bridge
  and the bridge then forgets the `job_id`. **Never exceed 55.** Short waits to capture the
  `job_id`, then poll.
- Kaggle: username **g112211**. Select-all is `Meta+a`. The editor is in an iframe —
  locators do not reach it; use `tab.click(x,y)` plus `keyboard.insertText`. Clone BioFlow
  into `/tmp` in the notebook rather than typing long scripts.
- **How to launch a Kaggle run (this worked, use it again):** open the previous notebook,
  `⋮ → Copy & edit notebook` (the fork **endpoint** 404s, the menu item does not), rename
  via the title textbox, add inputs via `Add Input` — private notebooks need the
  **"Your Work"** filter, the "Notebook" filter alone returns 0 results — click into the
  cell, `Meta+a`, `insertText`, check `Settings → Accelerator`, then
  `Save Version → Save & Run All (Commit)`. To rerun after a BioFlow push, just open
  `/edit` and Save Version again; the cell re-clones HEAD.
- The run log is readable from the Logs tab by `page.evaluate` over the element containing
  the most timestamp-shaped strings; the ariaSnapshot does **not** capture the log rows.
- A delayed firing can overlap the next. `git fetch` right before a push.

## Pushed this run

BioFlow `b929160` → **`485887b`**.
