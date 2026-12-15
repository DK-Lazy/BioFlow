# x9 pre-registration — composition arm, Site falsification arm, trainer-noise probe

Written 2026-12-15, **before x9 has produced a single number**, and pushed to GitHub before
the Kaggle run is launched. Scripts: `steps/x9_composition_and_site.py` (GPU, the three
arms) and `steps/x9_pool.py` (CPU, the read). `x9_pool.py` applies the rules below and
invents no other reading.

## Why these two arms and not more seeds

x8 returned POOLED_GAP **+0.1799**, marker CI [+0.1131, +0.2672], `state_substantial`,
against x5's cross-cohort **+0.206**. Within one lab, one protocol, one panel, one
chemistry, swapping the query donors from COVID to healthy reproduces about seven eighths
of what x5 called the cohort effect. That reading is only worth writing up if two things
hold, and both are falsifiable now.

## Arm C — composition held fixed

COVID and healthy query sets differ in **which cell types they contain**, not only in donor
disease state. x7's `cut_mask_to` equalised cell *count* by uniform sampling, which
preserves each set's own composition in expectation; it never made the compositions equal.
Composition is confounded *inside* case mix, not downstream of it, so until it is separated
"case mix" is honest and "disease state" is not.

Arm C resamples all three query sets (`S_B`, `S_D`, the healthy query) to **one shared
per-cell-type allocation vector**, so they are identical in total cells *and* in per-type
counts by construction. Target proportions come from `S_D`, restricted to cell types with
≥ 50 cells in every query set and renormalised over those; the allocation is the largest
vector proportional to that target which every set can supply. Matching key:
`initial_clustering` (pre-registered as primary). `full_clustering` composition is logged
for every matched set, unmatched, so residual fine-grained imbalance is measurable.

**Primary**, on POOLED_GAP_C (marker bootstrap, 10,000 resamples, rng 20261215):

| CI | verdict |
|---|---|
| entirely below 0.05 | `composition_explains_state_gap` |
| entirely above 0.10 | `state_survives_composition_matching` |
| spanning either bound | `inconclusive_after_pooling` |

Descriptive, no threshold: POOLED_GAP_C / 0.1799, the attenuation against x8's unmatched
gap.

## Arm S — the Site swap, as a falsification test

The x8 reading **predicts this arm comes back small**. Both sides are COVID; only the
collection site of the query donors changes. If it returns another ~+0.18, this geometry
manufactures a gap whenever the query set changes at all, and x8's number is not evidence
about disease state. This runs **before** anything is written up.

Sizing is decided by supply, by a rule fixed here: the ordered pair of distinct sites
maximising `K = min(18, floor(n_COVID(A)/4), n_COVID(B))`, ties alphabetical. If
`K_site < 8` the arm is declared `site_arm_infeasible_by_supply` and skipped — the test
does not exist on this cohort and that is reported, not worked around.

| CI | verdict |
|---|---|
| entirely below 0.05 | `site_small_as_predicted` — the x8 reading survives |
| entirely above 0.10 | `geometry_manufactures_gap` — x8 is void as state evidence; the paper's central claim is **withdrawn, not reworded** |
| spanning either bound | `inconclusive_after_pooling` |

**Limitation stated before the run:** arm S varies site **and the local case mix of that
site**; the two sites' COVID donors are not severity-matched and x9 does not match them.
The falsification logic survives this asymmetrically. Small → strong, because the arm moved
site *and* some case mix and still returned nothing. Large → ambiguous between site and the
case mix inside it, and x8 is **not** rescued by that ambiguity: a gap this geometry
produces from a COVID-to-COVID query swap cannot be attributed to disease state either way.
Per-draw severity composition of every query set is logged.

## Arm K — like-for-like reference for arm S

A gap measured at K=8 is noisier than one measured at K=18, so arm S cannot be compared
against x8's +0.1799 unless `K_site == 18`. If `K_site < 18`, arm K re-runs the x7/x8 state
geometry at exactly `K_site`, and **that** is the number arm S is read against; x8 becomes a
descriptive reference only. If `K_site == 18`, arm K is skipped.

## Secondary and tertiary, both arms

- **Secondary** — leave-one-draw-out jackknife on POOLED_GAP. Range > 0.10 →
  `draw_fragile`, and the primary CI is not the operative uncertainty.
- **Tertiary — the noise probe owed since x7.** x7's repeat shared `scvi.settings.seed`,
  came back bit-identical, and therefore measured **determinism**, not run-to-run noise.
  Arm C draw 0 is repeated with every donor draw, cell draw and composition allocation
  identical and `scvi.settings.seed = 777`. If |Δgap| exceeds half the across-draw SD of
  the arm-C gap, the replicate statistics are measuring the trainer and **both primaries
  are reported as trainer-limited**.

## Guards (a failure stops the arm, it is not patched)

1. 107 markers, identical order, in every file of an arm.
2. Each draw's gap recomputed from its own per-marker r must match the value the run wrote
   to its JSON within 1e-6.
3. Arm C: per-type counts identical across the three query sets in every draw (asserted
   in-run and re-checked at read time), plus the dropped fraction per set per draw.
4. Arm C below 20,000 matched cells per query → `composition_underpowered_by_supply`,
   reported as such rather than lowering the type threshold until it passes.

## What is **not** reopened

Markers, cognate genes, the ceiling, the 14-epoch budget, the x5 marker partition, the
clone crosswalk (closed by x5c). References are not composition-matched — arm C fixes the
*query* composition, which is what the gap is made of, and that asymmetry is logged.

## What would make x9 unreadable

Reading any arm with the mean of per-draw gaps. That estimator is noise-attenuated and
already returned `underpowered` twice (x6b, x7). Every arm here is read with x8's pooling
step.
