# Handoff -- written 2026-12-15 ~18:55 UTC (supersedes the 18:30 version)

## Status change since 18:30

- **x7 FINISHED and is read.** `Successfully ran in 3,819 s`, GPU T4 x2, 15 output files.
  Full reading in `x7_verdict_20261215.md`. Headline: **`underpowered`** --
  mean(gap) +0.130, SD 0.124, CI [+0.046, +0.229], spanning both pre-registered bounds.
  Two things matter more than the verdict:
  1. **Matching the query cell counts did not shrink the spread** (SD 0.124 vs x6b's
     0.123). Cell count was never the variance source; the donor draw is. By the rule
     written down before the run, that means **the design changes, not the seed count**.
     ~96 draws (~19 h of T4) is the brute-force price and it is not worth paying.
  2. **x6b's Spearman(yardstick, gap) = -1.000 was an artefact of three points.** With six
     draws it is **-0.086**. x6's difference-in-differences premise stands after all. The
     reversal is reported with the same weight as the original finding.
- **x8 is RUNNING.** Kaggle `g112211/x8-pooled-marker` v1 "x8 v1 pooled marker over x7 six
  draws (CPU)", **Accelerator = None** (no GPU quota spent), internet on, launched
  ~18:51 UTC. It reads x7's own output JSONs (added as a notebook input) and pools each
  marker's r across the six draws before correlating. Expect a few minutes, not an hour.
  Pre-registration: `x8_pooled_marker_prereg.md`, written and pushed before the run.

## Read this first: x8

Order is fixed in the pre-registration and must be honoured:
1. **GUARD.** Same 107 markers in the same order in all seven files; seed 0 vs its repeat
   agreeing to 1e-9 (x7 set `scvi.settings.seed`, so a disagreement means x7 was not
   deterministic and every x7 number is softer than reported); each draw's gap recomputed
   from its own per-marker r matching its own `controls` block to 1e-6. A guard failure
   stops x8 and nothing is reported.
2. **PRIMARY.** Marker-level bootstrap CI on POOLED_GAP. Below 0.05 / above 0.10 / spanning
   -> `state_does_not_account` / `state_substantial` / `inconclusive_after_pooling`.
   **This CI bounds marker sampling only.** It is not a donor-level CI and must never be
   written up as if it replaced x7's [+0.046, +0.229].
3. **SECONDARY.** Leave-one-draw-out jackknife. Range > 0.10 -> `draw_fragile`, and the
   PRIMARY CI is then explicitly not the operative uncertainty.
4. **TERTIARY.** Descriptive only; no verdict attached.

If x8 comes back `inconclusive_after_pooling` or `draw_fragile`, the honest conclusion is
that the K=18 five-disjoint-subset geometry cannot answer the disease-state question with
the data bought so far, and the next move is a **different design**, not more draws. The
candidate worth thinking about first: the geometry needs five disjoint 18-donor sets, which
is what caps K at 18. A design that needs fewer disjoint sets buys a larger K from the same
90 COVID / 23 healthy donors, and K is what the per-marker noise scales with.

## Owed, small, cheap, not yet done
- **A real run-to-run noise probe.** x7's repeat used the same `scvi.settings.seed`, so it
  measured determinism, not noise. One extra run of a single draw with the same donors and
  a *different* `scvi.settings.seed` bounds trainer noise properly. Fold it into whatever
  GPU job goes out next; it is ~12 min of T4.

## Where the paper stands

`x5`: within Stephenson, a marker's RNA readability reproduces across disjoint donors
(+0.953); across to GSE314416 it drops to +0.747. Gap **+0.206**. "Cohort" bundled four
things:

1. ~~**Antibody clone.**~~ **CLOSED.** 106 of 107 markers share clone and the exact 15-nt
   ADT barcode; the one exception (`AB_ITGAM`) is `immaterial` (x5c).
2. **Protocol / chemistry / depth / site / pooling.** Untouched; leading candidate. A
   within-cohort `Site` arm is possible (Stephenson's obs carries `Site`) but must not be
   run on the x6/x7 geometry until the power problem is solved, or it returns
   `underpowered` too.
3. **Donor disease state.** Point estimate **+0.130** of x5's +0.206, CI [+0.046, +0.229],
   `underpowered`. If this survives, most of what x5 called "cohort" is case mix -- which
   is the paper's sharpest available claim and the reason it is worth getting right.
4. **Cell-type composition.** Untouched, downstream of 2 and 3.

## Environment facts (unchanged unless noted)
- **Kaggle logs do not stream from these notebooks**; stdout lands only when the run ends.
  An hour of "no output" is normal, not a hang. Do not relaunch on that basis.
- Kaggle prints 3 decimals. Read the JSON for anything reproducibility depends on.
- **NEW: adding a notebook's output as an input.** Editor -> `Add Input` -> paste the
  notebook's full URL in "Search keyword or URL" (keyword search returns public notebooks,
  not yours) -> the result card's **right-edge circular button** adds it. Clicking the
  card's *title* navigates away and loses the editor.
- Fork via the notebook page's `more_vert` -> "Copy & edit notebook";
  `https://www.kaggle.com/kernels/fork/<versionId>` is 404.
- Kaggle editor on a Mac: `Meta+a` selects all inside a cell; the title box needs a
  triple-click. `Save Version` sits at the right edge and may be off-pane for locators --
  click it by coordinate.
- `deepseek_run` / `deepseek_check` with `wait_seconds > 60` times out at the bridge **and
  can take the job with it**. Keep every wait <= 55 s.
- Cloud container and the Mac VM cannot reach Ensembl/NCBI/EBI/CELLxGENE/Kaggle; only the
  DeepSeek Harness and Kaggle itself can. BioLegend is 403 from the Harness (Cloudflare).
- No Kaggle API token, by the user's standing instruction. Browser only.

## Still parked, do not raise unless the user does
protein_liability / the Atlas paper, CD38 Table 2, cognate covariates, isotype re-runs,
manuscript v6.3.
