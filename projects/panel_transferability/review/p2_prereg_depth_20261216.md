# p2 pre-registration — is the cross-site re-ranking a capture-depth effect?

Written 2026-12-16 ~06:4x UTC, **before any p2 statistic has been computed**, and pushed to
GitHub before the analysis is run. Analysis script: `steps/p2_depth_decomposition.py` (CPU,
in-container, frozen inputs only — no Kaggle, no network, no new data).

## This pre-registration is NOT blind, and here is exactly what was known when it was written

p1 is already run, judged and frozen. Its secondary statistics were read before this document
was written. Specifically, the following were in view:

- `spearman_ceiling_shift_vs_d_mf_site` = **+0.6533631**
- `spearman_ceiling_shift_vs_d_site_totalvi` = **+0.6827916**
- the p1 primary, `rho_raw` +0.7239660 / `rho_corrected` +0.7463651, CI [+0.6224, +0.8431]
- the first three data rows of `results/p1_model_free_S.tsv`, hence three `ceiling_S_B` values
  (+0.389149, +0.424753, +0.546790) and three `ceiling_T` values (+0.484304, +0.697600,
  +0.682905). **The ceiling distribution over all 107 markers has not been inspected.**

Those two ceiling correlations are the *reason* this analysis exists: ρ≈0.65–0.68 means roughly
40–47% of the rank variance in the per-marker site shift is shared with the per-marker change in
the ADT ceiling. That is a competing, purely technical explanation of paper 1's headline, and it
has to be tested rather than left in a secondary table. What is **not** known, and is what this
run decides, is whether anything survives when the ceiling is removed. No p2 statistic exists yet.

## The competing explanations

The ADT ceiling of marker *m* in query set *Q* is the maximum rank correlation the assay can
support for that marker in those cells given its observed counting depth. If site B captures
marker *m* more deeply than site A, *m* becomes more readable at B for a reason that has nothing
to do with whether its transcript predicts its protein.

- **H_depth:** the cross-site re-ranking is the per-marker change in capture depth, re-expressed.
  Normalise readability by its ceiling and the re-ranking disappears.
- **H_beyond:** capture depth shifts and readability shifts are correlated because both respond
  to site, but the re-ranking is not reducible to depth. Ceiling-normalised readability still
  re-ranks, and the two estimators still agree after depth is partialled out.

These are not exhaustive and not exclusive — a partial outcome (some but not all) is the
expected one and is given its own verdict label below.

## Inputs, all frozen, none recomputed

`results/p1_model_free_S.tsv`, 107 markers, columns `r_mf_S_B`, `r_mf_T`, `d_mf_site`,
`d_site_totalvi`, `ceiling_S_B`, `ceiling_T`. Nothing in `results/` is rewritten or re-hashed.
The `%+.6f` field width of that TSV is carried as-is; p2 inherits paper 1's convention of
reporting rounding rather than patching it.

    ceiling_shift_m = ceiling_T_m - ceiling_S_B_m

## Primary statistic

Ceiling-normalised model-free readability and its site shift:

    n_mf_S_B_m = r_mf_S_B_m / ceiling_S_B_m
    n_mf_T_m   = r_mf_T_m   / ceiling_T_m
    d_norm_site_m = n_mf_T_m - n_mf_S_B_m

**Primary = Spearman across markers between `d_norm_site` and `d_site_totalvi`** (frozen totalVI
side, untouched). Raw Spearman, **not** disattenuated: the across-draw reliability of
`d_norm_site` cannot be computed from the frozen files, which hold pooled per-marker values only.
The primary is therefore a **lower bound** on the true association, and a high value is
conservative while a low value is ambiguous between "no association" and "too noisy to see" —
the same asymmetry p1 declared for its own estimator.

CI: bootstrap over **markers**, 10,000 resamples, rng 20261216 (p1's seed, reused deliberately
so the resampling is not shopped).

| CI95 on the primary | verdict |
|---|---|
| entirely above +0.40 | `reranking_survives_depth_normalisation` |
| entirely below +0.15 | `reranking_is_capture_depth` |
| spanning either bound | `depth_decomposition_inconclusive` |

## Ratio guard, declared before the ceiling distribution is inspected

A ratio with a small denominator is unstable. **Markers with `ceiling_S_B` < 0.10 or `ceiling_T`
< 0.10 are excluded from the primary**, named individually in the output, and counted in the
verdict line. The floor is set a priori: a ceiling below 0.10 means the assay cannot support the
ratio for that marker at all. If the guard removes **more than 25 of 107 markers** the primary is
reported as `ratio_guard_removed_too_many` with no verdict, because at that point the surviving
set is a biased subpanel rather than the panel.

## Secondary, with thresholds

1. **Partial Spearman** of `d_mf_site` against `d_site_totalvi`, controlling `ceiling_shift`
   (Spearman partial via ranks, residualising both on the rank of `ceiling_shift`). This is the
   same p1 primary with depth removed; it uses all 107 markers, no ratio and no guard, so it is
   the robustness check on the primary rather than a second question. Reported with its own
   bootstrap CI, same seed and resamples. **If the primary and this statistic disagree in
   direction of verdict, the verdict is `depth_decomposition_inconclusive` regardless of either
   CI** — declared now so the disagreement cannot be resolved after the fact.
2. **Depth-alone share:** Spearman(`ceiling_shift`, `d_site_totalvi`) recomputed here as an
   identity check against the frozen +0.6827916, and the same against `d_mf_site`
   (frozen +0.6533631). Any deviation beyond the TSV's `%+.6f` width is a retrieval or
   arithmetic fault and voids the run.

## Secondary, descriptive, no thresholds

- Mean `d_norm_site` against mean |`d_norm_site`| — the re-ranking-vs-attenuation signature of
  paper 1 §2.6 applied to the normalised estimator.
- Direction of `ceiling_shift`: how many of the 107 markers are captured more deeply at T than at
  S_B, and whether the shift is broadly one-signed (a library-depth difference) or mixed (a
  panel-composition difference).

## Limitations fixed before the run

- **No within-site null for the normalised estimator.** The frozen TSV carries `ceiling_S_B` and
  `ceiling_T` but no `ceiling_S_D`, so `d_norm_within` cannot be formed. p1's null contrast
  (+0.0772, near zero) covers the unnormalised estimator only. A normalised null needs a re-run
  that emits `ceiling_S_D`; **until it exists, no p2 verdict may be read as excluding a
  donor-swap artefact in the normalised estimator.** This is the single largest hole in p2 and is
  stated in the verdict document, not only here.
- **No disattenuation**, as above. The primary is a lower bound.
- The ceiling itself is an estimate, computed per marker per set inside p1's run, and its own
  sampling error is not propagated. Ratio and residual both inherit it.
- Same scope as p1: 107 markers, one cohort, one site pair, one direction (Newcastle →
  Cambridge).

## What a verdict may not be read as

`reranking_is_capture_depth` does **not** retract p1. p1 asked where the re-ranking lives — in the
query cells or in the transfer geometry — and answered "in the cells". A depth effect is *in the
cells*: it is a property of how those cells were captured, not of the fit-here-score-there
procedure. A `reranking_is_capture_depth` verdict would narrow p1's finding to a technical
mechanism and would make the cross-site panel-transferability benchmark a measure of antibody
capture depth. That is a demotion of the *interpretation*, not a contradiction of p1's result,
and the write-up must say so in those terms.

`reranking_survives_depth_normalisation` does not establish a biological mechanism either. It
rules out one technical explanation, the one with the strongest prior. Others — panel version,
clone affinity (paper 1's known open confounder), cell-composition differences — are untouched
by this run.
