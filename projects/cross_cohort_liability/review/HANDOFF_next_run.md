# HANDOFF -- written 2026-12-15 ~21:45 UTC, after x9 was read

## State in one line
x9's falsification arm fired. The pre-registered rule withdrew the paper's central
claim. Read `review/x9_verdict_20261215.md` first -- it is the whole story.

## Nothing is running
No Kaggle job, no DeepSeek task. GPU quota used this week ~07:45 / 30h.
Kaggle: `g112211/x9-composition-and-site` (GPU, 1h34m) and `g112211/x9-pool` (CPU, 64s),
both successful. BioFlow HEAD at the time of writing: `5c58354`.

## The one open question, and it is a counting question
**How many healthy controls sit at each collection site (Ncl / Cambridge / Sanger)?**
28 healthy donors exist; their site distribution has never been logged. Everything
downstream forks on it:

- A site with >= ~8-10 healthy donors -> **x10 is possible**: a site-matched state arm
  (COVID reference and healthy query from the SAME site), the only experiment that can
  still separate disease state from site. Pre-register it the way arm C and arm S were
  pre-registered, including the supply floor, BEFORE running.
- No site reaches that -> **x10 does not exist in this cohort**, and section 5 of the
  verdict (site >> state > composition, against a ~0 within-site null) is the paper.

How to get the count cheaply: the metadata lives in the Stephenson h5ad obs
(`Site`, `Status`, donor key as used in `steps/x9_composition_and_site.py`). A CPU-only
Kaggle job that loads obs alone answers it; do NOT re-run anything on GPU for this.
x9's per-draw JSONs log only the *set* of sites each subset touches, not counts, so they
cannot answer it.

## Rules that earned their keep -- keep them
- Read with x8's **pooling** estimator (Fisher-z per marker across draws, correlate once,
  bootstrap over markers, jackknife over draws). Never the mean of per-draw gaps; that
  estimator returned `underpowered` twice.
- The marker-level CI bounds **marker** sampling only. It is not a donor-level CI. Say so
  every time it is quoted.
- Pre-register the read, push it, then run. x9 is why this matters: arm S's verdict was
  decided before the number existed, so there was nothing to argue about afterwards.
- Size a falsification arm against a **like-for-like noise floor** (arm K at K_site), not
  against a number measured at a different K.

## Closed, do not re-open
- Trainer noise: measured, small (|delta| 0.0067 vs across-draw SD 0.0778). x7's debt paid.
- Pipeline determinism: confirmed in x7.
- The x6b "yardstick ceiling" and "Spearman(yardstick, gap) = -1.0" scares: both were
  three-point sampling artefacts, settled in x7/x8.

## Parked, do not raise unprompted
protein_liability / Atlas, CD38 Table 2, cognate covariates, isotype re-runs,
manuscript v6.3.
