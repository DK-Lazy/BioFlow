# Handoff -- written 2026-12-15 ~19:55 UTC (supersedes the 19:00 version)

## One thing is running: x9, on Kaggle GPU. Nothing else is in flight.

**Kaggle notebook `g112211/x9-composition-and-site`, version 1, GPU T4 x2, launched
~19:52 UTC.** Expect roughly 3 hours (x7 did 7 training runs in 1 h 04 m; x9 plans up to 19,
and arm C's query sets are smaller after composition matching). Kaggle does not stream
these logs -- an hour of silence is normal, do not relaunch on that basis.

It runs three arms plus the owed trainer-noise probe, all pre-registered in
`review/x9_composition_and_site_prereg.md` and pushed before launch (`9516003`, `e9d02d4`).

- **Arm C -- composition.** x7 equalised query cell *count* by uniform sampling, which
  preserves each set's own composition; it never made compositions equal. Arm C resamples
  `S_B`, `S_D` and the healthy query to **one shared per-cell-type allocation vector**
  (target = `S_D`, key `initial_clustering`, types with >= 50 cells in all three sets),
  so the three queries are identical in cells *and* in per-type counts. Gap survives ->
  state. Gap collapses -> composition. Until this is read, **"case mix" is the honest word
  and "disease state" is not.**
- **Arm S -- the Site swap, as a falsification test.** COVID on both sides; only the query
  donors' collection site changes. The x8 reading *predicts this comes back small*. If it
  returns another +0.18, the geometry manufactures a gap whenever the query changes at all
  and x8 is not evidence about disease state. Sizing is by a rule fixed before the run:
  the site pair maximising `K = min(18, floor(n_COVID(A)/4), n_COVID(B))`; below `K=8` the
  arm reports `site_arm_infeasible_by_supply` rather than being forced.
- **Arm K** runs only if `K_site < 18`: the x7/x8 state geometry at exactly `K_site`, so
  arm S is read against a like-for-like noise floor instead of x8's K=18 number.
- **Trainer-noise probe.** x7's repeat shared `scvi.settings.seed` and came back
  bit-identical, so it measured **determinism**, not run-to-run noise. Arm C draw 0 is
  repeated with every draw identical and `scvi.settings.seed = 777`.

## How to read it when it lands (do not improvise a reading)

1. Open the notebook's **Output** tab. Expect `x9_C_seed{0..5}.json`,
   `x9_C_seed0_trainer777.json`, `x9_S_seed{0..5}.json`, possibly `x9_K_seed{0..5}.json`,
   `x9_summary.json`, plus the dry-run `x9_plan*.json`. `x9_summary.json` carries
   `K_site`, the site pair, the COVID-per-site table and any per-run `failures`.
2. Then run **`steps/x9_pool.py`** -- CPU, seconds, no GPU quota. Fork the x8 notebook
   (`g112211/x8-pooled-marker`), add this x9 notebook as an input (Editor -> `Add Input` ->
   paste the full notebook URL -> the result card's **right-edge circular button**;
   clicking the card title navigates away and loses the editor), and run
   `python x9_pool.py --x9dir /kaggle/input/notebooks/g112211/x9-composition-and-site
   --outdir /kaggle/working`.
3. **Read nothing off the per-draw gaps.** That estimator is noise-attenuated and returned
   `underpowered` twice (x6b, x7). The verdicts come from `x9_pool.py`, which applies the
   pre-registered rules and nothing else.

If an arm's draws are missing or a guard fails, `x9_pool.py` reports that arm as unread and
stops for it; the other arms still read. Per-run failures inside the GPU job are caught and
recorded in `x9_summary.json["failures"]` so one bad arm cannot cost the others.

## Where the paper stands (unchanged by x9 until it is read)

`x5`: within Stephenson a marker's RNA readability reproduces across disjoint donors
(+0.953); across to GSE314416 it drops to +0.747. Gap **+0.206**. "Cohort" bundled four
things:

1. ~~**Antibody clone.**~~ **CLOSED** -- 106 of 107 markers share clone and ADT barcode;
   `AB_ITGAM` is `immaterial` (x5c).
2. **Protocol / chemistry / depth / site / pooling.** **Arm S is testing the site part
   now**, as a falsification test, not a fishing trip.
3. **Donor disease state / case mix.** Pooled **+0.1799**, marker CI [+0.113, +0.267],
   `state_substantial` (x8); donor-level CI [+0.046, +0.229], `underpowered` (x7). Both
   stand; they bound different things.
4. **Cell-type composition.** **Arm C is testing it now.** It is confounded *inside* item
   3, not downstream of it.

## Environment facts (unchanged)
- Kaggle logs do not stream from these notebooks; stdout lands when the run ends.
- Kaggle prints 3 decimals; read the JSON for anything reproducibility depends on.
- Fork via the notebook page's `more_vert` -> "Copy & edit notebook";
  `https://www.kaggle.com/kernels/fork/<versionId>` is 404.
- The Kaggle editor's cell is inside an iframe: locators do not reach it. Click by
  coordinate, `Meta+a`, then `keyboard.insertText`. The title box and `Save Version` are
  ordinary DOM and take locators.
- GPU quota before x9: 06:11 of 30 h used this week.
- `deepseek_run` / `deepseek_check` with `wait_seconds > 60` times out at the bridge and
  can take the job with it. Keep every wait <= 55 s.
- Cloud container and the Mac VM cannot reach Ensembl/NCBI/EBI/CELLxGENE/Kaggle; only the
  DeepSeek Harness and Kaggle itself can. BioLegend is 403 from the Harness.
- No Kaggle API token, by the user's standing instruction. Browser only.

## Owed, and now paid or in flight
- Run-to-run trainer noise: **in flight**, folded into x9 as the arm-C draw-0 repeat.

## Still parked, do not raise unless the user does
protein_liability / the Atlas paper, CD38 Table 2, cognate covariates, isotype re-runs,
manuscript v6.3.
