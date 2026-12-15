# Handoff -- written 2026-12-15 ~19:00 UTC (supersedes the 18:55 version)

## Nothing is running. Both x7 and x8 are finished, read and written up.

- **x7** -> `x7_verdict_20261215.md`. `underpowered`: mean(gap) +0.130, SD 0.124, donor-level
  CI [+0.046, +0.229]. Matching query cell counts did **not** shrink the spread (0.124 vs
  x6b's 0.123), so the variance is the donor draw. x6b's Spearman(yardstick, gap) = -1.000
  was a three-point artefact; with six draws it is -0.086 and x6's difference-in-differences
  premise stands.
- **x8** -> `x8_verdict_20261215.md`. 37.6 s of **CPU**, no GPU quota. Pooling x7's
  per-marker r across the six draws before correlating gives **POOLED_GAP +0.1799**,
  marker-level CI [+0.1131, +0.2672] -> **`state_substantial`**, jackknife `draw_stable`.
  Its pooled yardstick is **+0.9535 against x5's +0.9528** -- an agreement nobody designed,
  from disjoint subsets, which is the strongest evidence so far that the pooled estimator is
  measuring the same quantity x5 did.

**The result in one line: within a single cohort, case mix alone opens a gap of +0.180
against the +0.206 that x5 measured across to a different cohort.** Roughly seven-eighths
of the "cohort effect" is not the cohort.

## The next experiment, and why it is the right one

The reading above makes two falsifiable predictions. Run the cheaper one first.

1. **Cell-type composition (was item 4, now the priority).** Disease state and composition
   are confounded *inside* each other here: COVID and healthy query sets differ in which
   cell types they contain, and x8 cannot separate the two. Until this is separated, "case
   mix" is an honest description and "disease state" is not. The arm to build: the same
   geometry, but with the healthy query set reweighted or subsampled to the COVID query's
   cell-type composition (`initial_clustering` / `full_clustering` are in Stephenson's obs).
   If the gap survives composition matching, it is state. If it collapses, it is composition.
2. **Within-cohort `Site` arm (item 2) as a falsification test, not a fishing trip.** This
   reading predicts it comes back **small**. If a `Site` arm returns another +0.18, then the
   geometry manufactures a gap whenever the query set changes at all, and x8's result means
   nothing. This must be run before any of this is written up.

**Do not run either on the raw x6/x7 per-draw geometry and then read the mean of per-draw
gaps.** That estimator is noise-attenuated and returned `underpowered` twice. Use the x8
pooling step as the read: six draws, pool per marker, correlate once, marker bootstrap plus
leave-one-draw-out. Six draws of T4 is ~70 min and the pooled read is 40 s of CPU on top.

## Owed, small, cheap, not yet done
- **A real run-to-run noise probe.** x7's repeat shared `scvi.settings.seed` and came back
  bit-identical, so it measured determinism. One run of a single draw with the same donors
  and a *different* scvi seed bounds trainer noise properly. ~12 min of T4; fold it into the
  next GPU job.

## Where the paper stands

`x5`: within Stephenson, a marker's RNA readability reproduces across disjoint donors
(+0.953); across to GSE314416 it drops to +0.747. Gap **+0.206**. "Cohort" bundled four
things:

1. ~~**Antibody clone.**~~ **CLOSED.** 106 of 107 markers share clone and the exact 15-nt
   ADT barcode; the one exception (`AB_ITGAM`) is `immaterial` (x5c).
2. **Protocol / chemistry / depth / site / pooling.** Untouched. Now a **falsification
   test**: the x8 reading predicts a within-cohort `Site` arm comes back small. Stephenson's
   obs carries `Site`. Read it with the x8 pooling step, not the per-draw mean.
3. **Donor disease state / case mix.** **Pooled +0.1799, marker CI [+0.113, +0.267],
   `state_substantial`** (x8); donor-level CI [+0.046, +0.229], `underpowered` (x7). Both
   are reported; they bound different things and neither replaces the other.
4. **Cell-type composition.** **Promoted to the top of the queue** -- it is confounded
   *inside* item 3, not downstream of it.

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
