# x5c verdict: dropping AB_ITGAM does not move x5 — `immaterial` — 2026-12-15 ~17:55 UTC

Rule fixed beforehand in `review/x5c_itgam_sensitivity_prereg.md`. No model refitted, no GPU.

| set | yardstick rho(y1,y2) | headline rho(y1,r_cross) | gap |
|---|---|---|---|
| 107 markers (as reported by x5 v2) | +0.9528105958 | +0.7472325085 | +0.2055780873 |
| 106 markers (AB_ITGAM dropped) | +0.9519963725 | +0.7435776003 | +0.2084187722 |
| delta | -0.0008 | **-0.0037** | **+0.0028** |

d_headline = 0.003655, d_gap = 0.002841, gap(106) = +0.208 > 0.15 -> branch 1, **`immaterial`**.

The 107-marker numbers stay the reported ones. The 106-marker values belong in the methods as
a one-line sensitivity. Note the direction: dropping the one mismatched antibody makes the
cross-cohort gap slightly **larger**, not smaller, so the mismatch was if anything diluting
the effect rather than creating it.

## Transcription guard

The recompute reproduces the x5 run's own `controls` block to 1e-6 on the 107-marker set
(0.9528105958188837 / 0.7472325084739121 from the JSON). That is the evidence that the frozen
extract in `results/x5_per_marker_107.tsv` is a faithful copy and not a retyping error; the
script exits non-zero if it ever stops matching.

## Provenance

Extract taken read-only from the Kaggle `g112211/x5-cross-cohort` v2 output
`x5_cross_cohort.json`, served file text 94,287 bytes,
SHA-256 `239674b2fb4052f0edbf52b8f6569c8a7a64d2ebfae21391469e446680e79953`. Nothing on Kaggle
was edited or re-run. Three markers (AB_MSR1, AB_MMR, AB_CD209) carry NaN in `ceiling_c2` in
the source JSON; that column is unused here and is left blank in the extract rather than
filled in.

## What this closes and what it does not

Closes: the open debt recorded in `review/clone_confounder_resolved_20261215.md` section
"a liability I did not act on unilaterally". The clone confounder is now closed for all 107
markers **and** shown not to depend on the one marker that failed the clone check.

Does not close: items 2, 3, 4 of the x5 bundle (protocol/chemistry/depth/site/pooling;
donor disease state; cell-type composition). Those are x7's business and onward.
