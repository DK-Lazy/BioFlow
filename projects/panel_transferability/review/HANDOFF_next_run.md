# HANDOFF — written 2026-12-16 ~05:5x UTC

## State in one line
**Nothing is running.** Paper 1 (`projects/cross_cohort_liability`) is **archived** at
`manuscript/draft_v0.4.md`. Paper 2 is `projects/panel_transferability`: pre-registered, its
first experiment (p1) run, judged, and now **frozen and re-verified in-container** at
`results/`. The next open item is the **design** of the second experiment, and it is no longer
the one the previous handoff assumed — see below.

## What this run did
Retrieved Kaggle `fork-of-x9-pool` **v5**'s two output files and froze them verbatim:

- `results/p1_model_free_S.tsv` (9,913 B, 107 markers)
- `results/p1_summary.json` (2,631 B)
- `results/PROVENANCE_p1_v5.md` — run identity, how the files were retrieved, the fidelity
  checks on the retrieval, the full re-verification table, and **what the re-verification
  cannot cover**.

Headline: every statistic the TSV alone determines reproduces in-container, `rho_raw`
+0.723965987 and `rho_corrected` +0.746365053 to **0.00e+00**. The only deviations are 1.0e-06
on `d = T − S_B` and ~1.8e-08 on the three means, both of which are the TSV's own `%+.6f` field
width, not a disagreement. Reported, not patched. Verdict `reranking_is_in_the_cells` stands.
The reliabilities, the bootstrap CI and `null_contrast_spearman` are **not** recomputable from
the frozen files; that is stated in the provenance rather than glossed.

## Retrieval, for the next run
The route that works: open the notebook's **Output** tab in the built-in browser, click the
file in the list, then its download control. That control does **not** save to `~/Downloads` —
it navigates the tab to the file's signed
`storage.googleapis.com/kaggle-script-versions/<sessionId>/output/<name>` URL, where it is
served as plain text that `document.body.innerText` returns whole. Session id for v5 is
`383549030`. Verify any retrieval the way this one was verified: byte count against Kaggle's
stated size, and for JSON a `json.dumps(..., indent=2, sort_keys=True)` round trip.

Still blocked, do not retry: replaying `datasets.DatasetService/GetKernelOutputDataViewExternal`
from page script. **Auto mode refused it** ("Undermining Oversight"), as it did two sessions ago.
It was not worked around.

## The second experiment: the obvious design is confounded
The previous handoff proposed running the same model-free decomposition on **x9 arm K**, the
state arm. **Do not launch that as written.** Paper 1's own record says arm K's state swap is
**site-uncontrolled** — `review/x10_site_matched_state_prereg.md` is explicit that the state
arms (x7, x8, x9 arms C and K) draw healthy and COVID query donors without holding collection
site fixed, which is why x10 was built. A model-free decomposition on arm K would therefore
measure a state-plus-site contrast and could not be compared cleanly with p1's site result.

The site-matched alternative, **x10**, has its own problem: at matched site the state gap is
−0.0550 (M_Cambridge, `state_collapses_when_site_held_fixed`) and +0.1045 with a CI straddling
the threshold (M_Ncl, `inconclusive_after_pooling`). **There may be almost no re-ranking left to
decompose.** Decomposing a gap that is not reliably different from zero would produce an
uninterpretable ratio, which is exactly the x6 failure mode paper 1 already hit once.

So the next run's first job is a **design decision**, not a launch. The three live options:
1. Run p2 on **arm K anyway**, pre-registering it as a state-*and*-site contrast and using it
   only to ask whether the model-free estimator tracks totalVI *whatever* the contrast is —
   i.e. a generality check on the estimator, not a claim about disease state.
2. Run p2 on **x10's M_Ncl instance**, the only site-matched state instance with a positive gap,
   and pre-register the real risk that the gap is too small to decompose.
3. Drop the state arm and ask paper 2's question somewhere it can be answered sharply.
Nothing has been pre-registered for any of these; pick in the open, before numbers.

What is already in hand for 1 and 2: arm K's frozen tables live in paper 1's
`results/x9_per_marker_K.tsv` and `x9_draw_consistency_K.tsv`, same 107 markers in the same
order as arm S, same column names. Their frozen-input check constants, recomputed this run, are
**yardstick +0.9837085, test +0.8404064, gap +0.1433022, shift reliability +0.7975582**
(arm S's, for comparison and as hardcoded in p1: +0.9824938, +0.6699289, +0.9646618).
Note the consequence for option 1: arm K's totalVI reliability is +0.798 against arm S's +0.965,
so disattenuation is a much bigger correction there and the CI will be correspondingly wider.
**x10's per-marker and per-draw extracts are not frozen in this repo** — option 2 needs them
pulled out of x10's run first, the way x9's were.

`steps/p0_dump_x9_draws.py` already takes `--arm`, but its structural assertions are arm-S only
(T entirely at site B, S_* entirely at site A). Any other arm needs its own guard written, and
for arm K the guard must *record* that the subsets span sites rather than assert that they do not.

## What is already decided and must not be re-opened
- p1's donor sets are x9's, read out of x9's own recorded JSONs by `steps/p0_dump_x9_draws.py`.
- p1's cell-level subsample is its own seeded draw at x9's recorded floor (`--no-cell-floor`
  is the sensitivity, not yet run).
- The estimator is deliberately the weakest one that measures the same construct: a positive
  result is strong, a negative one ambiguous. The pre-registration forbids upgrading the
  negative branch into "the model made it up".

## Traps carried forward
- **The local checkout starts on a detached HEAD with a stale `main`**, so `git push origin main`
  fails as non-fast-forward. `git checkout -B main <sha>` fixes it. Hit again this run.
- `fork-of-x9-pool` mounts both x1's extracts (`notebook4a7660383a`) and x9's output.
- Editing a Kaggle cell: the editor is in an iframe, locators do not reach it; `tab.click(x,y)`
  then `keyboard.insertText(...)`, and verify with a screenshot before saving.

## Parked, do not raise unprompted
x11 (reverse site arm, Cambridge → Newcastle at K=9). protein_liability / Atlas, CD38 Table 2,
cognate covariates, isotype re-runs, manuscript v6.3.
