# x8 pre-registration -- pooled per-marker estimator over x7's six draws
Written 2026-12-15 18:40 UTC. **No x8 number exists yet.** Nothing below may be changed
once a number has been seen; if a rule turns out to be wrong, the fix is a new
pre-registration and a new run, not an edit of this file.

## Why
x7 returned `underpowered`: mean(gap) +0.130, SD 0.124, CI [+0.046, +0.229]. The variance
is in the donor draw, not in the cell counts (x7 equalised those and the SD did not move).
Averaging six noisy Spearmans is the worst way to use the data. Each of x7's six
independent runs wrote a per-marker r for all 107 markers in each of three arms. Averaging
**per marker, across draws**, and correlating afterwards, attacks the noise where it lives.

This costs no GPU and no new training: it reads x7's own output JSONs on Kaggle.

## Input
`/kaggle/input/notebooks/g112211/x7-state-transfer-cellmatched/x7_state_seed{0,1,2,3,4,5}.json`
-- the six independent draws. `x7_state_seed0b.json` (the repeat) is used only for the
determinism check and never enters the estimator.
Fields used, from `results.matched`: `marker`, `r_y1_covid`, `r_y2_covid`,
`r_state_healthy`. 107 markers per file, in the x5 order.

## Estimator (fixed now)
1. Per marker m and arm a in {y1, y2, state}, pool across the six draws with a Fisher
   z-transform: `r_bar(m,a) = tanh( mean_d( artanh( r(m,a,d) ) ) )`. r is clipped to
   +/-0.999999 before artanh. The plain arithmetic mean is computed too and reported as a
   sensitivity, not as the headline.
2. `POOLED_YARDSTICK = Spearman( r_bar(.,y1), r_bar(.,y2) )`
3. `POOLED_STATE     = Spearman( r_bar(.,y1), r_bar(.,state) )`
4. `POOLED_GAP = POOLED_YARDSTICK - POOLED_STATE`

## Reads (fixed now, in this order)

### GUARD (runs first; a failure stops everything)
- All seven files must carry the same 107 marker names in the same order.
- `seed0` and `seed0b` per-marker r must agree to 1e-9 in all three arms. x7 set
  `scvi.settings.seed`, so a disagreement means the run was not deterministic after all and
  every x7 number is softer than x7 reported. If it fails, x8 reports the max abs
  difference and stops.
- Recomputing each draw's own yardstick/state/gap from its per-marker r must reproduce the
  value that draw wrote into its own `controls` block to 1e-6. This is the transcription
  guard; a failure means the extract is wrong and nothing is reported.

### PRIMARY -- marker-level bootstrap on POOLED_GAP
10,000 resamples of the 107 markers with replacement (seed 20261215), percentile CI.
- CI entirely **below 0.05** -> after pooling, disease state does not account for x5's gap.
- CI entirely **above 0.10** -> disease state is a substantial component of x5's +0.206,
  and x5's "cohort" reading downgrades to cohort-or-case-mix.
- CI **spanning** either bound -> inconclusive even after pooling; the data x7 paid for
  cannot answer this and the design must change.

**This CI bounds marker sampling only. It says nothing about donor sampling.** It is not a
replacement for x7's donor-level CI and must never be reported as if it were.

### SECONDARY -- leave-one-draw-out jackknife
Recompute POOLED_GAP six times, each time dropping one draw. Report min, max, SD.
- Jackknife range **> 0.10** -> the pooled estimate is driven by individual draws;
  the verdict is `draw_fragile`, the PRIMARY CI is declared NOT the operative uncertainty,
  and both numbers are reported side by side.
- Range **<= 0.10** -> the pooled estimate is stable against dropping any one draw. This is
  still not a donor-level CI.

### TERTIARY -- is pooling doing anything?
Report the per-marker SD across draws, per arm (median over the 107 markers), and the ratio
of POOLED_GAP's jackknife SD to x7's across-draw gap SD of 0.1244. Descriptive, no
threshold, no verdict attached.

### Descriptive, no threshold
POOLED_GAP beside x5's +0.206 and beside x7's mean +0.130.

## What x8 cannot do
It cannot make x7 powered. Six draws are six draws, they share donors, and no estimator
recovers information that was never sampled. x8 answers one question: whether a better
estimator gets a usable answer out of data already paid for, before 19 GPU-hours are spent
brute-forcing the draw count.
