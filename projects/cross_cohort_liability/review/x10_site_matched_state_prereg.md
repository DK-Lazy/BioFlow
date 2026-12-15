# x10 pre-registration -- the site-matched state arm

Written 2026-12-15 ~21:50 UTC, after the x9 verdict and after `x10_site_supply` returned
the counts, and **before any x10 code exists**. Everything that decides the answer is
fixed here. Kaggle `g112211/x10-site-supply` v1, CPU, 18.5 s, BioFlow HEAD `b250860`.

## Why this experiment

x9's arm S swapped the collection site with disease state held at COVID on both sides and
returned POOLED_GAP **+0.3126** [+0.2021, +0.4524] -- `geometry_manufactures_gap`, against
arm K's like-for-like state gap of **+0.1433** at the same K. The pre-registered rule
withdrew the paper's central claim. The reason it had to be withdrawn rather than reworded
is that the state arms (x7, x8, x9 arms C and K) draw healthy and COVID query donors from
wherever they happen to live, so every "state" gap carries an uncontrolled site difference
that is demonstrably about twice its size.

x10 removes it. Draw **both** sides of the state comparison from **one site**. State is
then swapped with site held fixed, exactly as arm C held composition fixed.

## Supply, counted before the design was fixed

| site | healthy | COVID | excluded | site-matched K |
|---|---|---|---|---|
| Ncl | 12 | 43 | 17 | **10** |
| Cambridge | 11 | 36 | 0 | **9** |
| Sanger | 0 | 11 | 0 | infeasible (no healthy donors) |
| total | 23 | 90 | 17 | |

No donor's cells span more than one site, so the modal-site rule x9 used is exact here and
the site label carries no ambiguity. K = min(healthy_at_site, floor(COVID_at_site / 4)),
because the geometry needs four disjoint COVID subsets plus one healthy query set.

Note for the record: earlier project notes said "92 COVID + 28 healthy". Under the status
classification x6 fixed and x9 used, the metadata gives **90 COVID, 23 healthy, 17
excluded** (LPS and Non_covid, all at Ncl). The old figures counted some excluded donors.
Nothing before x10 depended on those two numbers, but the new ones are the ones to quote.

## Design

Two **independent instances**, one per feasible site, run in the same job:

- **M_Ncl**, K = 10. `S_A..S_D` four disjoint COVID sets from Ncl; `T` ten healthy donors
  from Ncl, disjoint from all of them.
- **M_Cam**, K = 9. The same, entirely within Cambridge.

Everything else is x7/x8/arm-K geometry unchanged: totalVI per draw, `max_epochs 14`, the
same 107 clean markers in the same order, six draws per instance (seeds 0-5), yardstick
= agreement between two within-site COVID->COVID transfer profiles, test = the same
reference against the healthy query, gap = yardstick - test.

**Composition is NOT matched, and that is a decision, not an oversight.** x9's arm C
matched composition and in doing so cut the query sets to 2,374-5,944 cells against a
pre-registered floor of 20,000, which is why it returned `inconclusive_after_pooling`. At
K = 9-10 within a single site the supply is smaller still, so a composition-matched x10
would be guaranteed uninterpretable before it ran. Composition is **logged** per draw,
coarse and fine, exactly as x9 logged it, so the residual imbalance is measurable.

**Read with the x8 pooling estimator, never the mean of per-draw gaps**: pool each
marker's r across the six draws through Fisher z, correlate once, bootstrap over markers
(10,000 resamples, rng 20261215), jackknife by leaving one draw out.

## Reading rules, fixed before any number exists

Per instance, on its POOLED_GAP:

- CI entirely **below 0.05** -> `state_collapses_when_site_held_fixed`
- CI entirely **above 0.10** -> `state_survives_site_matching`
- CI spanning either -> `inconclusive_after_pooling`

**Joint rule, and it is the one that matters.** A state claim requires **both** instances
to return `state_survives_site_matching`. Anything else:

- both collapse -> **the state claim is dead.** Section 5 of the x9 verdict (site >> state,
  against a ~0 within-site null) is the result and the paper.
- one survives, one collapses -> `site_dependent_state_effect`. That is not a state claim
  either; it is a statement that whatever the gap measures depends on which hospital you
  measure it in, which is the x9 conclusion restated.
- any instance inconclusive and none collapsing -> `inconclusive_after_pooling`, and the
  honest report is that x10 did not decide. **Do not add seeds to chase it.** x7 established
  that the variance lives in donor sampling, not cell count, and that adding draws to a
  design whose SD does not fall is the wrong move. If x10 is inconclusive at these K, the
  cohort cannot answer the question and the answer is "this cohort cannot answer it".

Secondary, both instances: leave-one-draw-out jackknife, range > 0.10 -> `draw_fragile`.

No trainer-noise probe. x9 measured it (|delta| 0.0067 against an across-draw SD of
0.0778) and that question is closed.

## How it is read against what already exists

- **M_Ncl is at K = 10, the same K as x9's arms S and K**, so it is directly comparable to
  both without a noise-floor correction: arm K +0.1433 (state, site uncontrolled), arm S
  +0.3126 (site, state controlled). M_Ncl is state with site controlled, the missing cell
  of that table.
- **M_Cam is at K = 9** and is read on its own against its own yardstick. It is not
  rescaled to K = 10 and it is not pooled with M_Ncl. Two independent replications that
  agree are the evidence; averaging them away is not.
- x8's +0.1799 and x5's +0.206 are **descriptive references only** -- both are measured at
  a different K and with site uncontrolled.

## Limitations, written before the numbers exist

1. **K drops from 18 to 9-10.** Donor-sampling noise rises accordingly. The per-draw
   spread will be wider than x7's, and the marker-level CI still bounds **marker**
   sampling only -- it is not a donor-level CI, and must not be quoted as one. This is the
   reason the "inconclusive -> stop" rule above is written now rather than argued later.
2. **Within a site, healthy and COVID donors still differ in cell-type composition**, and
   x10 does not match it for the supply reason given above. So a surviving gap is
   "state-or-composition with site held fixed", not "state" alone. x9's arm C suggests
   composition carries roughly half of the unmatched state gap (0.49 of x8's +0.1799,
   descriptive, underpowered). A surviving x10 therefore licenses "state and/or cell-type
   composition", and the paper must say so.
3. **Severity mix inside each site is not matched** and is logged, as in x9.
4. Ncl is the only site with excluded donors (17 LPS/Non_covid). They are excluded by the
   x6 status rule before any draw, as always.

## Cost

12 GPU runs (2 instances x 6 draws). x9 did 19 runs in 1 h 34 m on T4 x2, so expect
roughly **1 hour**. Weekly GPU use before x10 is about 7 h 45 m of 30 h.

## Order of operations, non-negotiable

1. This file is pushed. (Done when the commit carrying it reaches origin/main.)
2. The script is written, pushed, and **only then** run.
3. The read is done by a pooling script that applies the rules above verbatim, the way
   `x9_pool.py` did for x9. No reading is invented after the numbers are seen.
