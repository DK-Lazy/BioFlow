# Referee pass on `manuscript/draft_v0.3.md` -- 2026-12-16

Route (a) of the v0.3 judgement, taken without a reply as that document said it would be: a
self-contained referee pass over the draft -- every number re-checked against the verdict
documents and the frozen extracts, then a hostile read of the claim itself. Findings are
ordered by severity, not by where they appear in the draft.

**What was verified clean.** Every figure in Table 1 traces to its verdict document:
x9 (+0.3126 [+0.2021, +0.4524], +0.1433 [+0.0826, +0.2269], +0.0874, yardstick +0.9825,
test +0.6699), x10 (+0.1045 [+0.0604, +0.1683], -0.0550 [-0.1236, +0.0049]), x8 (+0.1799
[+0.1131, +0.2672], yardstick +0.9535 vs x5's +0.9528), x5 (+0.953 / +0.747 / +0.206),
x4b (0.931 at K=18, spread 0.044; 0.960 at K=35; 0.9725/0.977 at K=65), x7 (+0.130
[+0.046, +0.229], `underpowered`), x9's trainer probe (0.0067 against draw SD 0.0778).
Every §2.6 statistic was recomputed in the container from the frozen TSVs and reproduces:
top-1 influence +0.024352 = 7.8% of the gap, top-10 35.1%, 54/107 positive, mean shift
-0.0273, mean |shift| 0.1138, within-site null 0.0386 (ratio 2.95), 62 worse / 45 better,
arm K top-10 48.3% and 48/107 positive. `manuscript/figures/make_figures.py` re-ran and
reproduced both PNGs byte-for-byte (identical MD5) with its x5 control assertions passing.

---

## C1 (blocking). "A re-ranking rather than a loss of signal" does not yet exclude noise

This is the paper's strongest sentence and the one a referee will attack first. The argument
in §2.6 is: mean per-marker shift ~0, mean |shift| ~3x the within-site null, therefore the
site swap re-ranks the panel rather than degrading it. The inference as stated is:

> uniform attenuation would move the mean with the mean absolute; the mean did not move;
> therefore the shift is a re-ordering.

The middle term is sound and the conclusion does not follow. **Pure estimation noise in the
per-marker r has exactly the same signature** -- mean 0, inflated spread. The data as
presented separate attenuation from (systematic re-ranking OR noise); they do not separate
the last two from each other. The only evidence in the draft that bears on it is the lineage
structure at the extremes of §2.6, which §3.2 then explicitly declines to use.

The test that decides it is cheap and uses nothing new: x9 ran **six disjoint donor draws**
per arm, so ask whether the *same* markers move the *same* way in independent draws. Under
noise the between-draw agreement is 0; under a systematic site effect it is positive.
`d_within_site` -- the donor swap inside the reference site -- is the matched null for that
agreement, because it carries the identical ceiling/regression structure (a marker with a
high reference r has more room to fall) while changing no site. Only the excess is
attributable to the site swap.

Written this run as `steps/x9_draw_consistency.py`: same twelve frozen x9 JSONs, same
guards as `x9_per_marker_site.py` plus the frozen-gap abort, CPU only, post hoc and carrying
no verdict. Smoke-tested in the container on synthetic data with a planted systematic shift
(recovers mean pairwise Spearman +0.76 for the planted vector against -0.02 for the matched
null), so the test has the sensitivity the question needs. **Until it runs, §2.6 and the
abstract must say what the evidence supports -- that uniform attenuation is excluded -- and
not more.**

## C2 (blocking). The Cambridge yardstick is degraded, and the draft does not say so

§2.5 reports that within Cambridge the healthy query transfers *better* than the within-site
COVID->COVID yardstick (gap -0.0550). What it omits is that Cambridge's own yardstick is
**+0.8342**, against Newcastle's **+0.9833** (both in `review/x10_verdict_20261215.md`). A
negative gap measured against a yardstick that is itself 0.15 below the other site's is a
much weaker statement than the draft's wording implies.

It is also a result the draft is throwing away: **the within-site donor-swap null is itself
site-dependent.** The paper's floor, "swapping donors costs almost nothing" (§2.1, +0.9825),
is a Newcastle number. In Cambridge the same swap costs 0.17. That belongs in §2.5, in §5,
and arguably in §3.1 -- it is further evidence for the central claim, obtained for free.

## C3 (serious). The site gap is measured in one direction only

Arm S is Newcastle reference -> Cambridge query. A referee will ask whether the reverse
returns the same +0.31, and the draft neither answers it nor flags it. Supply arithmetic:
arm S needs four disjoint reference/yardstick donor sets plus a query; Newcastle has 43 COVID
donors (4 x 10 = 40, fits at K=10), **Cambridge has 36 (4 x 9 = 36 exactly, so K=9 only)**.
The reverse arm is therefore constructible but *not* as a like-for-like replicate -- the null
falls with K, so it would need its own within-Cambridge yardstick, which x10 already suggests
is low. Recorded as the named follow-up; the draft must stop implying direction is immaterial.

## B1 (overclaim). "The same panel lot"

The abstract claims the site swap holds "the same panel lot" fixed. Nothing in this project
establishes lot identity -- the deposit records 192 Antibody Capture features and the paper's
supplementary table lists antibodies, neither records reagent lot numbers, and no verdict
document asserts it. Downgrade to "the same panel and the same published protocol".

## B2 (overclaim). "Collection site" is an index, not a mechanism

The draft is careful about one confound (local case mix, §3.2 / §5.3) and silent about the
rest. Nested inside the site label in a multi-centre CITE-seq study are the processing
laboratory, the library-prep days, the 10x lanes and the sequencing runs. The honest reading
of arm S is *the site label and everything nested in it*, and the title's "collection site
dominates" needs that definition stated once, early. This does not weaken the practical
claim -- a nuisance you cannot name is still the largest term -- but as written a referee can
read the paper as claiming geography.

## A. Internal consistency (clerical, all must be fixed)

- **A1.** `draft_v0.3.md` carries the header "**Draft v0.2** -- 2026-12-16".
- **A2.** Its closing status block still reads v0.2 and lists as "not yet written" the
  per-marker breakdown that §2.6 now contains, including the claim that the per-marker r
  values "have not been extracted into `results/`". They have.
- **A3.** Abstract: "1.7x the disease-state gap measured at the same sample size" is wrong.
  1.7x is against the K=18 pooled estimate (+0.1799); at the same sample size (arm K, K=10,
  +0.1433) it is **2.2x**. §2.4 states both correctly.
- **A4.** The §2.2 ladder chain asserts "composition-matched state swap +0.087 > site-matched
  state swap +0.105 / -0.055". False as an inequality: 0.087 < 0.105.
- **A5.** §2.1 says two donor halves "rank the 107 markers **identically** at rho = 0.973".
  0.973 is not identical.
- **A6.** §2.5 abbreviates the pre-registered verdict strings to `collapses` and
  `inconclusive`. The draft's own §4.5 claims the verdict documents apply them verbatim, so
  quote them verbatim: `state_collapses_when_site_held_fixed`, `inconclusive_after_pooling`.
- **A7.** The cohort gap appears as +0.2056 (Table 1) and +0.206 (abstract, §2.3). Both are
  recorded values -- x5's own read is +0.206, x8's recomputation +0.2056 -- but the draft
  should say which is which once rather than alternating silently.
- **A8.** §5.5 records one script defect; the second known one is missing. The `d_site`
  column of `steps/x9_per_marker_site.py` is labelled "site swap" in both arms although in
  arm K it is the state swap (`review/x9_per_marker_verdict_20261216.md` §7). It is recorded
  in the TSV headers and the script was deliberately left unedited; the draft should say so
  in §5 alongside the other one.

## D. Minor

- **D1.** §2.6 has no figure. The re-ranking is the one claim in the paper that a reader
  cannot check from a table, and it is exactly what a figure shows well.
- **D2.** No other number, citation key or provenance statement failed a check.

## What this pass did NOT do

It did not re-open anything on the closed list, did not add seeds, did not edit a recorded
run output, and did not re-hash a frozen file. It is a read of the draft, plus one new
post-hoc script that consumes only already-frozen inputs.

---

## Outcome, same run

- **C1 RESOLVED, and the claim survived.** `steps/x9_draw_consistency.py` ran on Kaggle
  `g112211/fork-of-x9-pool` v2 (CPU, 26.1 s). The site swap's per-marker shift agrees across
  six disjoint donor draws at mean pairwise rho **+0.8198** (15/15 pairs positive) against
  **+0.1829** for the matched within-site null, excess **+0.6369**. Noise is excluded. Two
  qualifications were added to the draft: the matched null is not 0, and the state arm
  re-orders the panel too (+0.3964, excess +0.5113). Read:
  `review/x9_draw_consistency_verdict_20261216.md`.
- **C2, C3, B1, B2, A1-A8, D1 all applied** in `manuscript/draft_v0.4.md`; D1 is
  `figures/fig3_site_reranking.png`, built under the same assert-or-exit discipline as
  Figure 2. Figures 1 and 2 regenerate byte-for-byte unchanged.
- v0.1, v0.2 and v0.3 remain frozen as separate files. No recorded run output was edited and
  no frozen file was re-hashed.
