# HANDOFF -- written 2026-12-15 ~22:45 UTC, right after x10 was launched

## State in one line
x10, the site-matched state arm, is **running on Kaggle GPU**. It is the last experiment
that can rescue the state claim x9 withdrew. Nothing else is in flight.

## What is running
**Kaggle `g112211/x10-site-matched-state` v1, GPU T4 x2, submitted 22:40 UTC, Running.**
12 training runs (M_Ncl K=10 and M_Cambridge K=9, six draws each), expect ~1 hour; x9 did
19 runs in 1h34m. A CPU `--dry-run` runs first inside the same job and `set -e` aborts the
job if it fails, so an early failure costs minutes, not an hour. Kaggle does not stream
logs for batch runs -- silence is not a reason to restart.

Quota before this run: 07:45 / 30h this week.
BioFlow HEAD when it was launched: `5cf64c8`.

## How to read it, next run
1. Open the notebook's **Output** tab. Expect `x10_M{Ncl,Cambridge}_seed{0..5}.json`,
   `x10_plan_*.json` from the dry run, and `x10_summary.json` (site supply table, the
   instances actually run, and any per-run `failures`).
2. Then run **`steps/x10_pool.py`** (CPU, seconds, no GPU quota): fork the x10 notebook,
   attach x10 as an input, and run
   `python "$S/steps/x10_pool.py" --x10dir /kaggle/input/notebooks/g112211/x10-site-matched-state --outdir /kaggle/working`.
   It applies `review/x10_site_matched_state_prereg.md` verbatim and prints the per-instance
   verdicts and the joint rule. **Do not read the per-draw gaps by hand.**
3. Write the verdict doc, push, and only then decide what follows.

## The joint rule, because it is the one that will be tempting to soften
A state claim needs **both** instances to return `state_survives_site_matching`.
Both collapse -> the state claim is dead and section 5 of the x9 verdict (site >> state
against a ~0 within-site null) is the paper. One of each -> `site_dependent_state_effect`,
which is the x9 conclusion restated, not a state claim. Inconclusive with none collapsing
-> x10 did not decide; **do not add seeds to chase it** (x7's reason), and the honest
report is that this cohort cannot answer the question at K = 9-10.

A surviving gap is worded "state and/or cell-type composition, with site held fixed".
x10 deliberately does not match composition -- x9's arm C showed matching it starves the
query sets (2,374-5,944 cells against a 20,000 floor), and inside one site it is worse.

## What was written this run
- `steps/x10_site_matched_state.py` -- the two instances. Reuses x9's `load_context` and
  the shared x2/x4b/x5/x6 helpers, so the status rule, the site rule and the transfer
  geometry cannot drift; `run_once` is a separate function rather than a parameter added to
  x9's, which is the one place divergence could creep in. It asserts single-site
  containment of all five donor subsets before any training.
- `steps/x10_pool.py` -- the pre-registered read, including a site-containment guard that
  re-checks the same thing from the saved JSONs, the x8 pooling estimator, the marker
  bootstrap and the joint rule.
Both smoke-tested off-cohort before launch: K sizing reproduced the pre-registered 10 and
9 from a synthetic cohort with the counted supply, containment and disjointness assertions
held across draws, and the pooling read ran end to end on synthetic per-marker input.

## Rules that earned their keep -- keep them
- Read with x8's **pooling** estimator (Fisher-z per marker across draws, correlate once,
  bootstrap over markers, jackknife over draws). Never the mean of per-draw gaps.
- The marker-level CI bounds **marker** sampling only. Not a donor-level CI. Say so every
  time it is quoted -- at K = 9-10 it matters more than it did at K = 18.
- Pre-register the read, push it, then run.
- Quote the corrected cohort counts: **90 COVID, 23 healthy, 17 excluded**, not the old
  "92 + 28".

## Closed, do not re-open
Trainer noise (measured, small). Pipeline determinism (x7). The x6b yardstick-ceiling and
Spearman = -1.0 scares (three-point artefacts, settled in x7/x8).

## Parked, do not raise unprompted
protein_liability / Atlas, CD38 Table 2, cognate covariates, isotype re-runs,
manuscript v6.3.
