# p1 pre-registration — is the site re-ranking in the cells or in the transfer procedure?

Written 2026-12-16, **before p1 has produced a single number**, and pushed to GitHub before any
Kaggle run is launched. Scripts: `steps/p0_dump_x9_draws.py` (CPU, reads the frozen x9 run) and
`steps/p1_model_free_readability.py` (CPU, the estimator and the read).

## The comparison

x9's arm S, frozen, pooled over six disjoint donor draws by Fisher z
(`projects/cross_cohort_liability/results/x9_per_marker_S.tsv`), gives for each of 107 markers:

    r_y1_covid  totalVI fit on S_A, scored on S_B   (reference-site query)
    r_y2_covid  totalVI fit on S_C, scored on S_D   (reference-site query, the null)
    r_test      totalVI fit on S_C, scored on T     (other-site query)
    d_site      = r_test - r_y1_covid               the per-marker site shift

This run computes, on **the same donor sets**, a readability that involves no fitting and no
reference set at all:

    r_MF(Q)_m = Spearman( log1p( sum of cognate transcript counts over G(m) ),
                          log1p( observed ADT counts of marker m ) )  over the cells of Q

for Q in {S_B, S_D, T}, with G(m) the cognate gene set frozen in x2's decision table and the
identical marker list and order. Raw Spearman, not ceiling-normalised, because x9's `r` is raw
Spearman; the ceiling is computed and logged per marker per set as a secondary, never
substituted into the primary. Per-marker values are pooled over the six draws by Fisher z, the
same estimator x9_pool.py uses. Then

    d_MF_site_m    = r_MF(T)_m   - r_MF(S_B)_m
    d_MF_within_m  = r_MF(S_D)_m - r_MF(S_B)_m      the matched within-site null

**Primary statistic:** Spearman across the 107 markers between `d_site` (totalVI, frozen) and
`d_MF_site` (model-free, this run), **corrected for attenuation** by the across-draw reliability
of each vector:

    rho_corrected = rho_raw / sqrt( rel_totalVI * rel_MF )

`rel_totalVI` is already measured and frozen at **+0.9647** (Spearman-Brown over the six draws,
`review/x9_draw_consistency_verdict_20261216.md`). `rel_MF` is computed here by the identical
procedure on `d_MF_site`. The correction is the point: an uncorrected low correlation cannot
distinguish "the model invented the ordering" from "the model-free estimator is too noisy to see
it", and that is the whole decision.

CI: bootstrap over **markers**, 10,000 resamples, rng 20261216, recomputing `rho_raw` and both
reliabilities inside each resample.

| CI on rho_corrected | verdict |
|---|---|
| entirely above +0.40 | `reranking_is_in_the_cells` |
| entirely below +0.15 | `reranking_not_recoverable_model_free` |
| spanning either bound | `inconclusive` |

## What each verdict may and may not be read as

`reranking_is_in_the_cells` is the strong, one-sided one: a correlation that survives when one
side of it was computed with no reference set means the ordering exists in the query cells and
transfer is reporting it, not creating it.

`reranking_not_recoverable_model_free` is **two-sided and must stay that way in the write-up**.
It is consistent with the transfer procedure manufacturing the ordering, and equally consistent
with the ordering being real but carried by multi-gene structure that a single cognate-sum
correlation cannot see. This pre-registration does not get to pick. Any later run that tries to
separate those two must be its own pre-registered arm.

## Gates that void the primary, declared before the run

1. **Construct gate.** If Spearman across markers between `r_MF(S_B)` and `r_y1_covid` is below
   **+0.30**, the model-free estimator is not measuring the same thing as totalVI at the level of
   marker readability, the comparison of their *shifts* is meaningless, and the primary is
   reported as `construct_gate_failed` with no verdict.
2. **Stability gate.** If `rel_MF` is below **+0.30**, the model-free shift vector has too little
   reproducible structure for disattenuation to be meaningful (the correction divides by a number
   that is mostly noise). Verdict `model_free_estimator_too_unstable_to_decide`, no primary.
   `rel_MF` is reported either way, because it is itself a result: it says whether a model-free
   per-marker audit is even possible at this sample size.

## Secondary, descriptive, no thresholds

- `gap_MF` = Spearman(r_MF(S_B), r_MF(S_D)) − Spearman(r_MF(S_B), r_MF(T)), the model-free
  analogue of x9's +0.3126, with its own within-site null.
- Mean `d_MF_site` against mean |`d_MF_site`|, the re-ranking-vs-attenuation signature x9 §2.6
  applies to totalVI.
- Spearman(`d_MF_within`, `d_within_site`), the same primary comparison on the null contrast.
  A high primary with an equally high null correlation would mean both estimators share a
  donor-swap artefact rather than a site effect; it is read alongside the primary, not after it.
- Per-marker ceilings in each query set, and whether ceiling differences between S_B and T track
  `d_MF_site` (the counting-depth explanation of a shift).

## Limitations fixed before the run

- The cell-level subsample to the common cell floor is drawn by **this** run's rng, not x9's,
  whose cell indices were never recorded — only the donor sets and the floor count were. Donor
  composition is therefore identical to x9 and cell selection is an independent draw of the same
  size. Both the floor count and the realised counts are logged, and the primary is recomputed
  on the full uncut query sets as a sensitivity.
- The model-free estimator uses the cognate gene set only. It is deliberately the weakest
  possible estimator of the same construct; that is what makes a positive result strong and a
  negative result ambiguous, as stated above.
- 107 markers, one cohort, one site pair, one direction (Newcastle → Cambridge). The reverse
  direction is not constructible at this K and is not attempted here.
