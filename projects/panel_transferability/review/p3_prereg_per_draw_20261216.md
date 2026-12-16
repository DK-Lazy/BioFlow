# p3 pre-registration — the two quantities p2 was missing

Written 2026-12-16 ~07:0x UTC, **before the p3 run exists**. p2 is run, judged and frozen; its
verdict is `depth_decomposition_inconclusive`.

## This is a declared second look, and the rules against shopping it

p3 re-reads **the same hypothesis** as p2 (H_depth vs H_beyond) with two quantities p2 could not
compute. That is a second look at one hypothesis, and the following are fixed now so it cannot
become a search for a better answer:

1. **The thresholds are p2's, unchanged**: CI entirely above **+0.40** → survives; entirely below
   **+0.15** → is depth; spanning either → inconclusive. Bootstrap 10,000 over markers, seed
   20261216.
2. **`review/p2_verdict_20261216.md` is never edited.** p2's inconclusive verdict stands on the
   record whatever p3 returns, and any manuscript reports both looks, in order, with the fact
   that the first was inconclusive.
3. **p3 gets one run.** If its gates void it, the fix is a new pre-registration with its own
   number, not a quiet re-launch.
4. The estimator, the donor sets, the seeds, the cell floor and the pooling are **p1's,
   untouched**. p3 adds output columns and downstream arithmetic. It does not re-specify the
   measurement.

## What p2 could not compute, and why one re-run yields both

p1's script already computes per-draw readability **and** per-draw ceilings for all three query
sets — `S_B`, `S_D`, `T` — inside the run. It pooled them and wrote out only `ceiling_S_B` and
`ceiling_T`. The two holes in p2 are therefore an **emission** gap, not a measurement gap:

- **The across-draw reliability of `d_norm_site`**, without which the p2 primary is attenuated
  downward by an unknown amount. p1's own primary moved +0.7240 → +0.7464 under disattenuation.
- **The within-site null for the normalised estimator**, `d_norm_within`, without which nothing
  excludes a donor-swap artefact in `d_norm_site`. p1's null for the *un*normalised estimator was
  +0.0772; it does not transfer.

`steps/p1_model_free_readability.py` has been given a `--per-draw-out` flag (+25 lines, nothing
removed) that writes one additional table — `draw`, `set`, `marker`, `r`, `ceiling` — from values
the run already holds. Everything p3 needs is recomputable in-container from that one file, so
the estimator never has to be re-run again for this question.

## Identity gate on the re-run, declared in three tiers

The re-run must reproduce p1 v5. Because it is a Kaggle re-run and library drift is possible:

| tier | condition | consequence |
|---|---|---|
| 1 | `p1_model_free_S.tsv` **and** `p1_summary.json` byte-identical to the frozen copies | proceed |
| 2 | not byte-identical, but `rho_raw`, `rho_corrected`, `rel_model_free` and `construct` all agree to **1e-6** | proceed, with the full diff recorded in the provenance and named in the verdict |
| 3 | beyond that | **void**; the diff is reported as a finding about the estimator's reproducibility and is not patched |

The frozen copies are not rewritten or re-hashed under any tier.

## Primary statistic

    n_mf_Q_m      = r_mf_Q_m / ceiling_Q_m        for Q in {S_B, S_D, T}, per draw
    d_norm_site   = pooled n_mf_T - pooled n_mf_S_B
    d_norm_within = pooled n_mf_S_D - pooled n_mf_S_B

pooled by Fisher z over the six draws where p1 pools, and the ratio taken **per draw before
pooling**, because that is the order in which the reliability has to be measurable.

**Primary = Spearman(`d_norm_site`, `d_site_totalvi`) disattenuated:**

    rho_corrected = rho_raw / sqrt( rel_totalvi * rel_norm )

`rel_totalvi` is frozen at **+0.9646618**. `rel_norm` is the Spearman-Brown across-draw
reliability of `d_norm_site`, computed by the identical procedure p1 used for `rel_MF`, with
p1's pairwise-drop handling for undefined markers. CI: bootstrap over markers, 10,000 resamples,
seed 20261216, recomputing `rho_raw` and both reliabilities inside each resample — as in p1.

Note what the primary is **not**: it is not p2's primary with a bigger number attached. p2's
primary was pooled-ratio-then-correlate with no correction. p3's is per-draw-ratio-then-pool,
corrected. The pre-registration records that these differ and that **p3's `rho_raw` is reported
beside p2's +0.3687082**, so the effect of the order change is visible rather than absorbed.

## Gates that void the primary

1. **Stability gate.** `rel_norm` < **+0.30** → `normalised_estimator_too_unstable_to_decide`, no
   primary. `rel_norm` is reported either way; it is itself the answer to whether a
   ceiling-normalised per-marker audit is possible at this sample size.
2. **Null gate, new in p3 and the reason p3 exists.** If the CI on
   Spearman(`d_norm_within`, `d_within_site_totalvi`) has a lower bound above **+0.30**, the two
   estimators share a donor-swap artefact and the primary is reported as
   `null_contrast_too_high`, **no verdict**. The bar is set at +0.30 against p1's observed
   +0.0772 for the unnormalised pair. Same bootstrap, same seed.
3. **Construct gate**, inherited: Spearman(`n_mf_S_B`, `r_y1_covid`) below +0.30 →
   `construct_gate_failed`. Normalising could in principle break the correspondence with totalVI
   that p1's +0.7449 established for the unnormalised estimator.

## Secondary, no thresholds

- `rel_norm` against p1's `rel_MF` +0.9753459: does normalisation cost reproducibility?
- The partial correlation of p2 (+0.5024) recomputed per draw, with its own reliability — the
  disattenuated version of p2's secondary.
- Mean and mean-absolute `d_norm_site` recomputed under the per-draw ratio order, against p2's
  −0.0059 / +0.0909.
- Per-draw `ceiling_S_D`, and whether the near-one-signed depth shift p2 found between S_B and T
  (100 of 107 markers higher at T, mean +0.2027) also appears between S_B and S_D, where it
  should not if it is a site property.

## Limitations carried forward unchanged

107 markers, one cohort, one site pair, one direction (Newcastle → Cambridge). The ceiling is an
estimate whose own sampling error is not propagated into the ratio. Clone affinity, panel version
and cell composition remain open and are not addressed here.
