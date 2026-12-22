# p4 pre-registration — is there a transcript-side capture-depth effect at all, and is it a site property?

Written 2026-12-22, **before p4 has produced a single number**, and pushed before the analysis is
run. Analysis script: `steps/p4_transcript_ceiling.py` (CPU, run where the cohort counts are
mounted — Kaggle, not the container; the container cannot reach the data).

## This pre-registration is blind, and here is exactly what was in view when it was written

**No transcript-side ceiling value, and no RNA-side depth statistic of any kind, existed anywhere
in this project when this document was written.** That is not a claim about restraint; it is a
property of the repository. Every call to the split-half ceiling routine in the whole repository
(`projects/cross_cohort_liability/steps/x2_totalvi_imputability.py:148`) is on a protein count
vector: `p1_model_free_readability.py:204` (`prot`), `x2_totalvi_imputability.py:258`
(`obs_prot`), `x5_cross_cohort.py:216` (observed protein). There is no file, column, log line or
verdict document in which a transcript ceiling appears. The quantity this document pre-registers
does not yet exist, so it cannot have been seen.

What **was** in view, and was read before this document was written:

- `manuscript/draft_v0.2.md` in full, including **§5.9**, which names this experiment as the
  obvious next one and as a new question needing its own pre-registration.
- The three prior pre-registrations (`p1_prereg_model_free_20261216.md`,
  `p2_prereg_depth_20261216.md`, `p3_prereg_per_draw_20261216.md`), both amendments
  (`p1_amendment_01_20261216.md`, `p3_amendment_01_20261216.md`), all three verdict documents,
  `v0_1_referee_pass_20261222.md`, `HANDOFF_next_run.md` and the project README.
- The frozen p1/p2/p3 tables and summaries in `results/`, in particular the **ADT**-channel depth
  descriptives that anchor this document's decision bound: mean ADT ceiling shift **+0.2027**
  across sites with **100 of 107** markers captured more deeply at the other site, against
  **+0.0158** within site with **70 of 107** — 13× larger across sites (§2.6).
- p1's logged undefined marker-draws: `AB_GGT1`, constant cognate sum in `S_B` of draws 0, 2
  and 4 (§5.6). A constant cognate sum makes this experiment's quantity undefined too, so
  `AB_GGT1` is expected to be named by the guard below. That expectation is stated in advance
  rather than discovered in the output.

## This is a different question from p2 and p3, and here is the line

p3's pre-registration forbids a fourth look at the depth question on these 107 markers, and
`HANDOFF_next_run.md` records that rule as not re-openable. p4 is written so that it does not
take one.

- **p2 and p3 asked:** does the site re-ranking of readability survive normalisation by a depth
  ceiling? Their primary is a correlation **between a depth-adjusted readability shift and the
  transfer estimator's readability shift**. Both returned `depth_decomposition_inconclusive`.
- **p4 asks:** does the transcript channel have a capture-depth effect at all, and is that effect
  a property of the collection site rather than of which donors were drawn? Its primary involves
  **no readability, no transfer estimator, no re-ranking and no ratio**. It is the descriptive
  question of §2.6 — "capture depth is a property of the site, not of the donors" — asked of the
  **other count channel**, which has never been measured.

**The statistics that would make this a fourth look are named here and are not computed.** p4 does
not compute, and `steps/p4_transcript_ceiling.py` does not contain, any statistic relating the
transcript ceiling or its shift to `d_site`, `d_within_site`, `d_mf_site`, `d_mf_within`,
`d_norm_site`, `d_norm_within`, `r_test`, `r_y1_covid` or `r_y2_covid`. It reads none of those
columns. A transcript-ceiling-normalised readability is **not** formed; no readability is divided
by anything in this experiment. Any future run that wants those quantities needs its own
pre-registration, and p3's rule means it cannot have these 107 markers.

What p4 can therefore deliver is a **precondition**, not an answer to p2/p3: if the transcript
channel has no site-specific depth effect, §5.9's alternative explanation of paper 2's headline is
weakened without any re-look at the headline; if it has one, §5.9 stands and is quantified, and
the remedy is a different cohort pair. Either way the depth *attribution* stays withdrawn and both
`inconclusive` verdicts stay on the record, unedited.

## The quantity

For each marker *m*, each query set *Q* ∈ {`S_B`, `S_D`, `T`} and each of the six draws, the
**transcript ceiling**

    c_RNA(Q)_m = ceiling( sum over G(m) of integer transcript counts , rng )[0]

computed by the **identical routine** p1 uses for the ADT ceiling —
`x2_totalvi_imputability.ceiling`, imported, not reimplemented: halve the integer counts
binomially, Spearman the two halves on the `log1p` scale, and step back from half depth to full
depth by Spearman–Brown, `r_full = 2 r_half / (1 + r_half)` for `r_half > 0` and `r_half`
unchanged otherwise. `G(m)` is the same frozen cognate gene set, in the same order, that p1's
`r_MF` sums; the marker list and its order are asserted, not assumed.

**Why the sum is halved rather than each cognate gene.** The x-channel of `r_MF` is the summed
cognate count, so its split-half must be a split-half of that sum. Halving the sum and summing
independent halves of each gene are the same thing: a sum of independent `Binom(c_g, ½)` is
`Binom(Σ c_g, ½)`. The routine is therefore applied to the summed vector unchanged, which is also
what makes it the same code path rather than a parallel one.

**Pooling order, stated as an order.** ceiling per marker per set **per draw** → arithmetic mean
across the six draws (`nanmean` over the usable draws) → difference across sets → mean across
markers. The across-draw pooling is the **arithmetic mean, not Fisher z**, for two reasons, both
decided now: it is what p1 already does for its own pooled ceilings
(`p1_model_free_readability.py:284`, `np.nanmean`), so this is the same operation on the other
channel; and `arctanh` is **undefined at 1**, while a Spearman–Brown-corrected split-half reaches
exactly 1.0 whenever the two halves are perfectly rank-concordant, which a deeply counted marker
over ~30,000 cells can attain. Fisher-z pooling here would be the p3-amendment defect again, in a
different place. It is not used.

Then, per marker,

    c_rna_shift_site_m   = pooled c_RNA(T)_m   − pooled c_RNA(S_B)_m
    c_rna_shift_within_m = pooled c_RNA(S_D)_m − pooled c_RNA(S_B)_m      the matched donor-swap control

## Primary statistic

**Primary = D_rna, the site-minus-within difference of mean transcript-ceiling shifts**, over the
markers surviving the definedness guard:

    D_rna = mean_m( c_rna_shift_site_m ) − mean_m( c_rna_shift_within_m )

**Denominator, stated explicitly.** Both means are taken over the **same** surviving marker set,
with the **same** denominator *n_surv* — the count of markers that pass the guard below. No
quantity in p4 is a ratio of two estimates, and nothing is divided by a ceiling, so there is no
small-denominator path and no ratio guard. Because both terms share a denominator and a marker
set, `D_rna` is identically `mean_m( c_rna_shift_site_m − c_rna_shift_within_m )`: it is a
**paired** contrast, and the bootstrap over markers resamples the pair.

**Bounds, checked over the whole range the quantity can take.** `ceiling` returns a value in
[−1, +1] for every input (Spearman–Brown of a non-positive `r_half` is returned unchanged and is
in [−1, 0]; for `r_half` ∈ (0, 1], `2r/(1+r)` ∈ (0, 1]). An arithmetic mean of such values is in
[−1, +1]; a difference of two is in [−2, +2]; a difference of two such differences, and hence
`D_rna`, is in **[−4, +4]**. Every intermediate quantity is finite over that whole range, no
transform with a restricted domain is applied to any of them, and no denominator can approach
zero. There is no value the data can take that makes the primary undefined.

**nan handling, stated explicitly, including the case the routine does not return `nan` for.**
`c_RNA` for a marker in a set in a draw is undefined, and is recorded as `nan`, in exactly two
situations:

1. **The summed cognate count is constant across that set's cells.** This is declared undefined
   *by this document*, whatever the arithmetic returns, because the routine does **not** return
   `nan` for it unless the constant is zero: for a constant non-zero count the two binomial
   halves are perfectly anti-correlated by construction (`b = c − a` with `c` fixed), so the
   split-half Spearman is exactly **−1** and Spearman–Brown, which is applied only for
   `r_half > 0`, leaves it at −1. That −1 is an artefact of a degenerate input, not a ceiling,
   and a finite −1 entering a mean is precisely the class of silent corruption p1's and p3's
   amendments exist for. The script therefore tests the input for constancy **before** reading
   the routine's return value. This is the `AB_GGT1` case.
2. **Either binomial half is constant**, so that the split-half Spearman is undefined and the
   routine returns `nan` of its own accord.

A **negative but non-degenerate** split-half (`r_half ≤ 0` from a non-constant input) is **kept
as the routine returns it**, uncorrected, because that is what the reused code path does for the
ADT channel and p4 does not get to quietly improve the estimator it is reproducing. The count of
such marker-draws is reported as a descriptive so the decision is auditable.

Undefined entries are **never silently dropped**: they are logged by marker, set and draw with
the reason, written to the summary, and handled by the guard below. They are excluded from the
`nanmean` of that marker-and-set, exactly as p1's amendment 01 requires for the across-draw
matrix.

**CI:** bootstrap over **markers**, 10,000 resamples, rng seed **20261216** — the same seed as
every other interval in this paper, reused deliberately so the resampling cannot be shopped —
recomputing both means inside each resample. A resample of finite per-marker values is always
defined, so none should be skipped; the count of skipped resamples is reported anyway, and if it
is non-zero the CI is flagged unreliable, as in p1's amendment.

| CI95 on `D_rna` | verdict |
|---|---|
| entirely above **+0.05**, or entirely below **−0.05** | `transcript_depth_is_a_site_property` |
| entirely inside (**−0.05**, **+0.05**) | `transcript_depth_shift_is_not_site_specific` |
| any other position | `transcript_depth_site_effect_inconclusive` |

These three cases are exhaustive over the real line. **The verdict is sign-agnostic and the sign
is not in the string**: a transcript channel captured systematically *less* deeply at the other
site is as much a site property as one captured more deeply. The signed value of `D_rna`, both
component means, and the direction counts are printed beside the verdict so the sign is read off
the output rather than off the label.

**Where ±0.05 comes from, fixed before any p4 number exists.** It is anchored on the **ADT**
channel's within-site figure, which is published: a donor swap alone moves the mean ADT ceiling by
**+0.0158**. +0.05 is roughly three times that — the smallest site-attributable mean shift that is
not plausibly a donor-swap fluctuation on this design, on the one channel where the design's own
noise floor has been measured. It is deliberately **not** anchored on the ADT across-site +0.2027:
this pre-registration does not presume the transcript channel behaves like the antibody channel,
which is the whole point of asking.

## Gates that void the primary, declared before any transcript count is summed

1. **Headroom gate.** If the **median pooled `c_RNA` across all surviving markers and all three
   sets** is above **+0.95**, the verdict is `transcript_ceiling_saturated_no_headroom` and there
   is **no primary**. Justification, a priori: above 0.95 the largest *upward* mean shift the
   quantity can express is below the +0.05 decision bound, so the sign-agnostic primary could
   clear its bound in one direction only, and an asymmetric test read against a symmetric bound is
   uninterpretable. A saturated transcript ceiling is itself a result — it says the summed cognate
   counts are deep enough at this cell count that transcript-side depth cannot be the mechanism
   §5.9 fears — and it is reported as one, with the full distribution, not as a failure.
2. **Definedness guard.** A marker is excluded from the primary if, in **any** of the three sets,
   it has fewer than **4 of 6** usable (finite) draws. Excluded markers are **named individually**
   in the TSV, the summary and the printed verdict line. This is p3's rule, unchanged, applied to
   a quantity that is not a ratio. If more than **25 of 107** markers are excluded, the verdict is
   `transcript_ceiling_guard_removed_too_many` with **no primary**, because at that point the
   surviving set is a biased subpanel rather than the panel — p2's rule, unchanged.
3. **Draw-identity gate.** The donor sets, the K = 10 split and the per-draw cell floors are p1's,
   read from the frozen `x9_draws.json`. The script asserts that each draw's three query sets are
   disjoint, are K donors each, sit at the sites the manifest says, and that the realised cell
   count after the floor cut equals `n_common_query_cells` exactly for all three sets of all six
   draws. Any failure is `draw_identity_failed`, **void, no verdict**, reported as a finding about
   retrieval and not patched. Nothing in `results/` is rewritten or re-hashed under any outcome.

## Secondary, descriptive, no thresholds

Reported because they are what makes the primary readable; none of them can change the verdict,
and all are computed **after** the verdict string is fixed and printed.

1. **The distribution of `c_RNA`** per set: n, mean, median, IQR, min, max, and the count of
   markers above 0.95. This is the evidence behind the headroom gate and the answer to "is there a
   transcript-side depth effect at all" in its most direct form.
2. **Direction counts**: how many markers have `c_rna_shift_site` > 0, and how many have
   `c_rna_shift_within` > 0 — the transcript analogue of §2.6's "100 of 107" and "70 of 107".
3. **Mean signed against mean absolute shift**, for both contrasts: paper 2 §2.6's
   offset-versus-re-ranking signature applied to the transcript ceiling itself. A large mean
   absolute shift with a near-zero mean would say the transcript channel re-ranks in depth without
   shifting overall, which the primary alone cannot distinguish from no effect.
4. **Across-draw reliability of `c_rna_shift_site`**, by p1's exact procedure — pairwise-complete
   mean Spearman over the 15 draw pairs, `MIN_PAIR_MARKERS` 50, `MIN_USABLE_PAIRS` 10, then
   Spearman–Brown. **It is not a gate**, because the primary is a mean of differences and not a
   correlation, so nothing is disattenuated by it and nothing divides by it. It is reported
   because it answers, on its own, whether a per-marker transcript-depth audit is possible at this
   sample size.
5. **`c_RNA` against cognate-set size** (1–3, frozen from x2): the one structural covariate of the
   summed x-channel that has nothing to do with site. Reported with it: the count of marker-draws
   whose split-half was non-positive and was kept as the routine returned it, out of the 1,926
   marker-draws (107 markers x 3 sets x 6 draws), so the retention decision above is auditable.
6. *Withdrawn before the run by* **`review/p4_amendment_01_20261222.md`** *(2026-12-22, before
   any p4 number existed).* It specified one post-verdict descriptive Spearman between
   `c_rna_shift_site` and the frozen ADT `ceiling_shift`. The flag, its code path and its
   argparse entry are deleted from `steps/p4_transcript_ceiling.py`; p4 computes no comparison
   with the ADT channel of any kind. Secondaries 1–5 are unchanged and keep their numbers.

**The ADT ceiling decides nothing here, and after amendment 01 it is not read at all.** No ADT
ceiling value is opened, held or compared at any point in the run — not before the verdict, not
after it. The transcript channel is judged against the within-site donor swap of the
**transcript** channel and against a bound fixed in this document, never against the antibody
channel's behaviour.

## Single-run rule

**p4 gets one run.** If a gate voids it, the fix is a **new pre-registration with its own number**,
not a quiet re-launch, not a parameter change, not a second seed. The thresholds (±0.05), the
headroom gate (0.95), the guard (4 of 6 draws, 25 markers), the seed (20261216), the resample
count (10,000) and the six verdict strings are fixed by this document and are not revisited after
any p4 number is seen. If a defect in the *specification* is found — the class of thing p1's and
p3's amendments exist for — it is written as a numbered p4 amendment that states truthfully what
was in view when it was written, as those two do.

**The verdict strings, in full, as the script prints them:** `transcript_depth_is_a_site_property`,
`transcript_depth_shift_is_not_site_specific`, `transcript_depth_site_effect_inconclusive`,
`transcript_ceiling_saturated_no_headroom`, `transcript_ceiling_guard_removed_too_many`,
`draw_identity_failed`.

## What a verdict may and may not be read as

`transcript_depth_is_a_site_property` establishes that the transcript channel carries a
site-specific capture-depth effect. It does **not** establish that any part of paper 2's
re-ranking is that effect; the statistic that would speak to that is named above and is not
computed, by design. It makes §5.9's limitation concrete and quantified, and it means the remedy
is a cohort pair on which a transcript-side ceiling can be normalised away under a fresh
pre-registration — not a re-cut of these markers.

`transcript_depth_shift_is_not_site_specific` is the **weaker and more useful** of the two
decisive outcomes for this paper, and it must not be over-read. It would say that the mean
transcript ceiling does not shift between sites beyond what a donor swap does. It does **not** say
that individual markers' transcript depth does not shift — secondary 3 is reported precisely
because a mean can be flat while the per-marker spread is not — and it does not retire §5.9, which
also covers per-marker and multi-gene transcript effects that a mean shift cannot see.

`transcript_depth_site_effect_inconclusive` is the expected outcome on a 107-marker panel and is
reported as the result, in the series' established manner: §2.8 already states that interval width
on this panel is set by the marker count. Reporting a third `inconclusive` is not a failure of the
run; concealing one would be a failure of the series.

**No p4 verdict retracts, amends or reopens p1, p2 or p3.** p1 uses raw shifts, no ratio and no
ceiling of either channel. p2's and p3's verdict documents are never edited. The withdrawn depth
attribution of v0.2 §2.7 stays withdrawn whatever p4 returns, and p4 supplies no number that could
restore it.

## Limitations fixed before the run

- **Same scope as the rest of paper 2:** 107 markers, one cohort (E-MTAB-10026), one site pair,
  one direction (Newcastle → Cambridge), K = 10. The reverse direction is not constructible here.
- **The transcript ceiling is an estimate**, with its own sampling error, and that error is not
  propagated into the shift or the primary. Unlike p2 and p3, nothing is divided by it, so the
  variance inflation of a noisy denominator does not arise; the cost is confined to the shift.
- **The cell subsample.** *Wording corrected before the run by* **`review/p4_amendment_02_20261222.md`**
  *(2026-12-22, before any p4 number existed); the earlier wording claimed more than the code can
  deliver.* p4 reads p1's donor sets and p1's per-draw cell floors and builds p1's generator
  (`default_rng(20261216 + seed)`), drawing each set's subsample before that set's per-marker
  binomials, in p1's set order. **Only the first set's cells are p1's cells.** `numpy`'s
  `Generator.binomial` consumes a value-dependent amount of the bit stream, so once the panel's
  binomials for `S_B` have been drawn on **transcript** counts rather than on p1's **antibody**
  counts, the generator state no longer matches p1's state at the same point, and the subsamples
  taken after it are a different draw. Stated exactly: **`S_B`'s cells are p1's cells; `S_D` and
  `T` are an independent subsample, at p1's per-draw floor, from p1's donor sets.** Exact matching
  of all three sets is **not claimed and is not achievable here** — it would require replaying
  p1's antibody binomial consumption, which p4 does not do. **The primary is unaffected.** All
  three sets are drawn inside p4, at the same per-draw floor, from the same donor sets at the same
  sites, so `c_rna_shift_site` and `c_rna_shift_within` are contrasts between sets of p4's own
  cells, drawn alike; nothing in `D_rna` is a comparison against a p1 quantity. The binomial halves
  are in every case an independent realisation. Both the floor and the realised counts are logged.
- **The summed cognate x-channel is the weakest transcript-depth statistic available**, exactly as
  `r_MF` is the weakest readability statistic. Depth in a cognate sum of 1–3 genes is not depth in
  the library, and this experiment deliberately measures the channel the estimator actually reads
  rather than a library-size proxy.
- **`AB_GGT1` is expected to be named by the guard**, for the reason p1 logged in 2026-12-16. It
  is stated here so that its appearance in the output is a confirmation and not a discovery.
