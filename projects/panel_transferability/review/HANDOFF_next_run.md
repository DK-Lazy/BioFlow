# HANDOFF — updated 2026-12-22 ~21:2x UTC

## Read this first: why nothing happened for six days
The hourly scheduled task **fired at 2026-12-16 15:32 UTC, failed with
`USAGE_LIMIT_REACHED`, and was disabled at 15:54**. It is still disabled. No work was lost and
nothing is broken — the mechanism that runs the work was switched off and nobody noticed for six
days. Re-enabling it is the user's call because it spends their account usage, and their other
projects share that limit. Do not re-enable it unprompted.

## State in one line
Paper 1 archived. Paper 2 (`panel_transferability`) has p1/p2/p3 run, judged and frozen, a full
draft `manuscript/draft_v0.1.md`, **a hostile referee pass with one blocking finding**, and
**four figures**. The next job is **draft v0.2**, which must act on that finding.

## What the 2026-12-22 run did
1. **Hostile referee pass** → `review/v0_1_referee_pass_20261222.md`. Independently recomputed 13
   descriptive statistics from the frozen per-marker tables (not the summaries) — all reproduce
   exactly, including the −0.2159 null and the 100-of-107 count.
2. **Four figures** → `manuscript/figures/`, with `make_figures.py` and `figure_values.json`
   recording every plotted quantity. In-container, CPU, 24 s. No Kaggle, no GPU, no network.

## The blocking finding — act on this before anything else
**Ceiling normalisation moves the within-site null almost as much as it moves the primary.**

| contrast | raw ρ | normalised ρ | change |
|---|---|---|---|
| across site (primary) | +0.7373 | +0.3909 | **−0.3464** |
| within site (null) | +0.0814 | −0.2159 | **−0.2973** |

Difference of the two changes **−0.0491**, 95% CI **[−0.2665, +0.1580]** (bootstrap over the 106
markers, seed 20261216). The paper's own §2.6 says the ceiling shift is **13× larger across sites
than within**, so if normalisation removed depth the across-site drop should dwarf the within-site
one. The observed ratio is **1.17×**. Figure 4 shows it as two near-parallel lines.

Consequences:
- §2.4's and the abstract's "**depth is a large part of the site re-ranking**" is **not
  established**. Rewrite it in v0.2.
- §2.5/§5.5's "unexplained" negative null now has a candidate explanation — the same
  operator-induced shift landing a near-zero contrast below zero.
- **p1 is untouched.** It uses raw shifts and no ratio. The headline survives intact.
- The exclusion of the strong depth hypothesis gets *stronger*, not weaker.

The referee document lists two routes: (a) report the diagnostic and rescope the wording — cheap
and honest; (b) calibrate the operator against the within-site contrast — new analysis, new
pre-registration, and p3's single-run rule may forbid it on this panel. **(a) is the recommended
route.** Do not leave v0.1's wording standing.

## The other three findings
2. **MAJOR — the depth decomposition is ADT-only.** `r_MF` has two count channels and only the
   antibody one has a ceiling. No transcript-side depth statistic exists anywhere in the project.
   The title is exact; the abstract and §3.1.2 overreach. Fix by scoping, or compute the same
   split-half ceiling on cognate transcript counts (same code path, CPU) as a new experiment.
3. **MODERATE — p1's null is structurally blind to the live alternative.** Both estimators read
   the same transcripts, so site-level transcript-quality change hits both for the same markers.
   A within-site contrast cannot create that effect and so cannot test it. State it in §3.2/§5 as
   the principal surviving alternative.
4. **MINOR — §2.3's null is not recomputable from p1's table** (needs `d_within_site_totalvi`
   from p3's); the title's "is not reducible to" overclaims; §2.4's descriptive paragraph is
   flagged not-a-verdict and then quoted in the abstract.

## Figures (done)
`fig1_model_free_recovers_reranking.png` (§2.2 + the §2.3 null, two panels),
`fig2_normalisation_mean_vs_spread.png` (§2.4), `fig3_depth_is_a_site_property.png` (§2.6),
`fig4_normalisation_moves_both_contrasts.png` (**the referee finding; this one is now central**).
`fig3`'s within-site bar is quoted from the p2 verdict and labelled on the figure as not
recomputable from the frozen table.

## What is decided and must not be re-opened
- **No fourth look at these 107 markers on the depth question** (p3 pre-registration). A different
  question is fine; the same one is not. Note the referee diagnostic above is a *re-reading of
  frozen outputs*, not a new look at the question — it introduces no new estimator and no new run.
- p2's and p3's verdict documents are never edited. Both looks get reported, in order.
- p1's estimator is deliberately the weakest one measuring the construct: a positive result is
  strong, a negative one ambiguous, and no run may upgrade the negative branch.
- p2/p3 do not retract p1.

## Retrieval route, traps, parked items
Unchanged; see git history of this file at `f9dad42` for the Kaggle signed-URL route, the
iframe/editor traps, the detached-HEAD trap, and the blocked `GetKernelOutputDataViewExternal`
replay. `deepseek_run`/`deepseek_check` above ~60 s time out at the bridge while the job runs on.
Two DeepSeek jobs were lost on 12-15 to Claude desktop app restarts (the bridge forgets the job
id); launch long jobs detached with `nohup` so they survive.

Parked, do not raise unprompted: x11 (reverse site arm), protein_liability / Atlas, CD38 Table 2,
cognate covariates, isotype re-runs, manuscript v6.3.
