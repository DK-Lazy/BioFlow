# x9 post-hoc II: the cross-site re-ranking is SYSTEMATIC, not noise

Run: Kaggle `g112211/fork-of-x9-pool` **v2**, "x9 draw consistency of the per-marker shift",
**CPU (Accelerator None, no GPU quota)**, successful in 26.1 s, at BioFlow HEAD `d92cfb0`.
Script: `steps/x9_draw_consistency.py`. Frozen output: `results/x9_draw_consistency_S.tsv`,
`results/x9_draw_consistency_K.tsv` (107 markers x 6 draws x 2 shift vectors, with the
SHA-256 of all twelve source JSONs in the headers).

**POST-HOC, not pre-registered. No verdict attached, no threshold applied, nothing frozen
changed.** The script recomputes each arm's pooled gap first and exits non-zero unless it
matches `review/x9_verdict_20261215.md`; it reproduced **arm S +0.3126** (delta 3.51e-05)
and **arm K +0.1433** (delta 2.18e-06).

## 1. The objection this answers

`review/x9_per_marker_verdict_20261216.md` reported that across the site swap the mean
per-marker shift is ~0 while the mean |shift| is ~3x the within-site null, and read that as
a **re-ranking rather than an attenuation**. The referee pass
(`review/v0_3_referee_pass_20261216.md`, finding C1) flagged the inference as incomplete:
mean~0 with inflated spread also describes **pure estimation noise**. The published data
separated attenuation from (systematic re-ranking OR noise); they did not separate the last
two.

The discriminator: x9 ran **six disjoint donor draws** per arm. If the shift is noise, the
per-marker shift vectors of independent draws are uncorrelated. If it is a systematic
property of the site swap, they agree.

The control that makes it readable: `d_within_site` (the donor swap inside the reference
site) carries the same ceiling/regression structure that any shift vector measured against
the same reference profile inherits, while changing no site. Its across-draw agreement is the
matched null; only the **excess** is attributable to the swap.

## 2. Result

Across-draw agreement of the per-marker shift, mean Spearman over the 15 disjoint-donor
draw pairs:

| | arm S (site swap) | arm K (state swap) |
|---|---|---|
| shift vector, mean pairwise rho | **+0.8198** | +0.3964 |
| min / max pair | +0.7426 / +0.8763 | +0.0335 / +0.8459 |
| pairs positive | **15 / 15** | 15 / 15 |
| mean pairwise Pearson | +0.8591 | +0.4235 |
| Spearman-Brown reliability of the 6-draw mean | **+0.9647** | +0.7976 |
| matched null `d_within_site`, mean pairwise rho | +0.1829 | -0.1149 |
| **excess over the matched null** | **+0.6369** | +0.5113 |

**Noise is excluded for the site arm.** Six donor sets that share no donors agree at
rho = +0.82 on which markers move and by how much, every one of the fifteen pairs positive,
and the six-draw mean is reliable at 0.96. A shift vector made of estimation noise agrees at
0. The sentence the draft wanted to make survives: across collection sites the estimator
**re-orders which proteins look RNA-readable**, and the re-ordering is reproducible.

## 3. Three things that qualify it, all recorded

1. **The matched null is not 0; it is +0.18.** Some of the across-draw agreement of *any*
   shift vector comes from structure in the reference readability profile itself, not from
   what the query swap changed. That is why the excess, not the raw +0.82, is the quantity to
   quote.
2. **Re-ranking is not unique to site.** The state swap re-ranks too (+0.40, excess +0.51),
   about half as consistently. The site arm is both the larger gap *and* the more reproducible
   re-ordering, but "transfer gaps re-rank the panel" appears to be the general behaviour of
   this estimator, not a site-specific pathology. The paper should say the general thing and
   then the ordering, not claim the mechanism only for site.
3. **There is a ceiling relation, and it does not explain the result.**
   Spearman(reference readability r_y1, pooled site shift) = **-0.4817** — markers that are
   more readable in the reference lose more across sites, which is 23% of the rank variance
   and is what regression toward the mean would look like. But the matched within-site donor
   swap gives **+0.5411**, the *opposite* sign on the same markers against the same reference.
   A ceiling or regression-to-the-mean artefact cannot produce opposite signs in the two
   vectors, so it does not account for the site result. (Why the within-site swap carries a
   positive relation at all is not explained here and was not pursued.)

## 4. Verification

Both tables were transcribed out of the Kaggle log and **re-verified independently in the
container**. Arm S reproduces exactly: mean pairwise rho +0.8198 / +0.1829, excess +0.6369,
Spearman-Brown +0.9647 / +0.5732, all to 4 decimal places, and the per-marker mean of the six
draws correlates with the independently frozen pooled extract at Spearman 0.9999 /
Pearson 1.0000, on an identical marker order.

Arm K reproduces to 4 decimal places on every summary figure, but **five of its fifteen
pairwise values — exactly the five involving draw 3 — differ from the logged values by up to
4e-4**. Cause found and recorded rather than patched: the frozen TSVs carry values rounded to
six decimals, and in arm K draw 3 two markers collide after rounding in each column
(`d_site_seed3` +0.014091 twice, `d_within_seed3` +0.026105 twice), creating ties that did not
exist in the float64 values the run ranked. Arm S has no such collision anywhere and matches
exactly. Nothing was edited to make this go away.

## 5. What this does to the paper

The §2.6 claim stands and gets its missing leg; the wording has to change in two places.
"Re-ranking rather than a loss of signal" can now be asserted, because the re-ranking is
reproducible across independent donor sets. But the draft must (a) quote the excess over the
matched null rather than the raw agreement, and (b) stop implying the re-ranking is peculiar
to site — the state arm does it too, less consistently.

## 6. Scope, unchanged

Everything here bounds **marker** and **draw** sampling. The donor-level statement remains
x7's **+0.130 [+0.046, +0.229], `underpowered`**.

## 7. Not touched
protein_liability / CD38 / manuscript v6.3 -- parked per the standing handoff.
