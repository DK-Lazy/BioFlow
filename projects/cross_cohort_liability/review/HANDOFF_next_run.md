# HANDOFF -- written 2026-12-16 ~01:10 UTC, after manuscript v0.1 was drafted

## State in one line
**Nothing is running** (Kaggle and DeepSeek both empty). The experimental line on this cohort
is closed by x10; the deliverable now is the paper, and **v0.1 of it exists**:
`manuscript/draft_v0.1.md` plus two figures built by `manuscript/figures/make_figures.py`.

## What was done this run
Read the x9/x10 verdicts and the whole chain back to x0, then wrote the draft the x10 verdict
said was the only remaining move. No new experiment, no GPU, no DeepSeek job. Kaggle quota
untouched at ~08:42 / 30h this week.

- `manuscript/draft_v0.1.md` -- title, abstract, intro, results (Table 1 = the full ladder),
  discussion, condensed methods, limitations, provenance. ~2,900 words. The claim is the
  calibration one: **site swap +0.313 > cohort swap +0.206 > state swap +0.180 > composition-
  matched +0.087 > site-matched state +0.105 / -0.055 ~ donor-swap null ~0**, so a transfer-gap
  argument for a batch/cohort/state effect is uninterpretable without a within-study site swap.
- `manuscript/figures/make_figures.py` -> `fig1_transfer_gap_ladder.png` (the ladder with
  marker-level CIs) and `fig2_per_marker_transfer.png` (107 markers, within-cohort vs
  cross-cohort scatter). Fig 2 is computed from `results/x5_per_marker_107.tsv` and the script
  **asserts** it still reproduces the x5 run's own controls (0.9528105958 / 0.7472325085) and
  exits non-zero otherwise. Fig 1 values are transcribed from the verdict docs, each row
  carrying the run that produced it in the source.

## What the draft deliberately does not do
- No related-work section and no positioning against the imputation-benchmark literature. That
  needs a real literature pass (reference-lookup tools / DeepSeek), not memory. **This is the
  largest remaining hole and the obvious next task.**
- No per-marker analysis of *which* markers drive the site gap. The per-draw per-marker r for
  the site arm are on Kaggle in the x9 outputs and cost no GPU to reuse -- that is the one
  cheap extra result worth having before submission.
- No author list, no journal target, no formatting. User's call.

## Numbers that must not drift in later drafts
130 patients / 143 samples / 647,366 cells; 90 COVID, 23 healthy, 17 excluded; 192 Antibody
Capture features; 112 panel matches (100 high-confidence); **107 markers analysed**.
Null: 0.973 at K=65, 0.931 at K=18, within-site COVID->COVID +0.9825.
Marker-level CIs bound **marker** sampling only; the donor-level statement is x7's
+0.130 [+0.046, +0.229], `underpowered`. Quote both, never one in place of the other.

## Closed, do not re-open
Trainer noise (measured, small). Pipeline determinism (x7/x8). Antibody clone (99/100 same
clone; CD11b sensitivity `immaterial`). Annotation gate (contributes zero). The x6b
yardstick-ceiling and Spearman=-1.0 scares. Adding seeds (ruled out by pre-registration and x7).
A second cohort for the site result -- cohort 2 has no per-cell donor column and no site
variation, so it cannot be built there.

## Parked, do not raise unprompted
protein_liability / Atlas, CD38 Table 2, cognate covariates, isotype re-runs, manuscript v6.3.

## The decision waiting for the user
Either (a) finish this paper -- literature pass, the per-marker site breakdown, then a full
draft; or (b) archive v0.1 as it stands and start the next paper. With no reply the next run
should take (a), starting with the literature pass, because an unpositioned draft cannot be
submitted and the gap is cheap to close.
