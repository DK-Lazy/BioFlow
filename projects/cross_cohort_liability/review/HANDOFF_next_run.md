# Handoff -- written 2026-12-15 ~18:30 UTC (supersedes the 17:10 version)

## Status change since 17:10

- **x7 is STILL RUNNING** at 3,588 s (~60 min) as of 18:28 UTC, GPU T4 x2, no error.
  Kaggle streams nothing from this notebook until it finishes -- after an hour the log held
  only the 8 startup debugger warnings, and `Output` was 0 B. That is normal for this
  notebook, NOT a hang: x6b behaved the same way. Do not relaunch it. Read it when it ends
  (expect ~18:40-18:55 UTC) exactly as section 1 below says.
- **The AB_ITGAM debt is CLOSED** -- see `x5c_itgam_sensitivity_verdict_20261215.md`.
  Pre-registered, then run: dropping it moves the x5 headline by 0.0037 and the gap by
  0.0028, and the gap gets slightly *larger* without it. Verdict `immaterial`; the
  107-marker numbers stay the reported ones. No GPU was used -- it is a recompute over
  `results/x5_per_marker_107.tsv`, a frozen extract of the x5 v2 output JSON whose
  107-marker Spearmans reproduce the run's own controls block to 1e-6.
- **Scouting fact for whatever follows x7:** Stephenson's per-cell obs carries a **`Site`**
  column (x1 receipt `obs_columns`: Age_interval, Collection_Day, Days_from_onset, Outcome,
  Resample, Sex, **Site**, Smoker, Status, Status_on_day_collection,
  Status_on_day_collection_summary, Swab_result, Worst_Clinical_Status, covid_index,
  full_clustering, initial_clustering, patient_id, sample_id, time_after_LPS, ...).
  That makes a within-cohort **site/protocol transfer arm** possible with the same geometry
  as x6/x7 -- which is now the top remaining candidate for x5's 0.206 gap, since the clone
  explanation is closed. Not written, not launched: x7 decides first whether this geometry
  has the power to answer anything at K=18.

## Read this first
Two things are in flight. Neither needs restarting; both need reading.

### 1. Kaggle `g112211/x7-state-transfer-cellmatched` v1 "x7 v1 cellmatched 6 draws + seed0 repeat"
GPU T4 x2, internet on, submitted 17:03 UTC, queued at the time of writing.
7 runs of ~12 min => expect **80-100 minutes**. Quota before launch: 05:07 / 30 hrs.

**First thing to read: the DRY RUN section, in the first ~2 minutes of the log.** It runs all
seven draws' dry runs before a single epoch of training. It settles, per seed: the state
partition, the five disjoint 18-donor subsets, the drawn healthy side, and the cell cut.
A failure there is a wiring problem -- fix and relaunch; it is not a result.

Then read `x7_replicates.json` and the three pre-registered reads in this order:
  - **TERTIARY first.** Seed 0 is run twice and the two runs share every draw, so their gap
    difference is pure run-to-run training noise. If it exceeds half the across-seed SD, the
    script says VOID and **the primary read does not stand** -- the statistics would be
    measuring the trainer. Honour that.
  - **PRIMARY.** 10,000-resample percentile bootstrap CI on mean(gap). CI wholly below 0.05
    -> state does not explain x5's gap. CI wholly above 0.10 -> state is substantial and x5
    downgrades to cohort-or-case-mix. Anything spanning a bound -> `underpowered`, reported
    as such with the seed count a 0.05-wide CI would need.
  - **SECONDARY.** Spearman(yardstick, gap) across draws. x6b's three gave **-1.000**: the
    worse the draw, the bigger the gap. If |rho| > 0.8 again, x6's premise that the yardstick
    "carries the noise floor and divides out of it" is **false in this geometry**, and more
    seeds will not rescue it. That is a methods finding and is reported whatever the primary
    says.

**Expect `underpowered`.** At x6b's gap SD of 0.123 a 0.05-wide CI needs ~93 draws (~19 h of
T4). The real question x7 asks is whether equalising query cell counts collapses that spread.
If the SD drops a lot, add seeds and finish it. If it does not, this geometry cannot answer
the question at K=18 and the design has to change, not the seed count.

### 2. DeepSeek Harness `~/DeepSeek-Harness-Tasks/clone_crosswalk/` -- DONE, accepted
Nothing running. Outputs verified; see `clone_confounder_resolved_20261215.md`. The TSVs are
on the Mac only and are **not** in the repo: they must arrive byte-exact against the sha256
values recorded there, not by retyping. Transfer them in small pieces (the way
`cohort2/PROVENANCE.md` describes) before anything in a manuscript cites them.

## Where the paper stands

`x5` measured it: within Stephenson, a marker's RNA readability reproduces across disjoint
donors (+0.953); across to GSE314416 it drops to +0.747. Gap **+0.206**.
"Cohort" bundled four things. One is now gone:

1. ~~**Antibody clone.**~~ **CLOSED.** 106 of the 107 analysed markers share the antibody
   clone AND the exact 15-nt ADT barcode. The single exception is `AB_ITGAM` (CD11b):
   ICRF44 vs M1/70, different barcodes -- the pair x0 had already flagged. Clone is not the
   explanation. This was the biggest open threat to the paper and it is settled.
2. **Protocol / chemistry / depth / site / pooling.** Untouched. Now the leading candidate.
3. **Donor disease state.** x6b returned `partial_or_ambiguous`; x7 is the retry.
4. **Cell-type composition.** Untouched, downstream of 3 and of pooling.

## Owed, small, not yet done
- **x5 sensitivity re-run excluding `AB_ITGAM`**, reported beside the 107-marker number.
  Its reagent genuinely differs, so it does not belong in a cross-cohort readability
  comparison. Do NOT just drop it from the marker list: every frozen x2-x6 result uses the
  107, and a quiet edit would desynchronise them. Declare it as a sensitivity analysis.

## Environment facts, re-confirmed this run
- `deepseek_run` / `deepseek_check` with `wait_seconds > 60` times out at the bridge **and
  can take the job with it**: a 240 s call killed the running job and lost its job_id
  ("Jobs are forgotten when the Claude app restarts"). **Keep every wait at <= 55 s.** The
  job's downloaded files survived on disk, so a relaunch that says "reuse what is already in
  the folder" costs little.
- BioLegend is **HTTP 403 (Cloudflare) from the Harness**, all 14 direct requests. Internet
  Archive served the files instead. UniProt answered 200 this time, unlike earlier runs.
- Kaggle editor, on a Mac: `Meta+a` selects all inside a cell (`Control+a` silently does
  nothing); the title box needs a **triple-click**, not `Meta+a`.
- `https://www.kaggle.com/kernels/fork/<versionId>` is **404**. Fork via the notebook page's
  `more_vert` -> "Copy & edit notebook"; inputs and accelerator carry over.
- Kaggle prints log numbers to 3 decimals. **Do not conclude reproducibility from them** --
  read the output JSON. On the 3-decimal prints x6b seed 0 looked like it reproduced v2's
  yardstick exactly; the JSONs show both arms drifted.

## Still parked, do not raise unless the user does
protein_liability / the Atlas paper, CD38 Table 2, cognate covariates, isotype re-runs,
manuscript v6.3.
