# Pre-registration: x5 sensitivity to dropping AB_ITGAM — written 2026-12-15 ~17:45 UTC, BEFORE any number exists

## Why this exists

The clone audit (`review/clone_confounder_resolved_20261215.md`) found that of the 107 markers
x5 scored, 106 use the same antibody clone AND the same 15 nt ADT barcode in both cohorts.
The one exception is `AB_ITGAM` (CD11b): Panel A is ICRF44, Panel B is the anti-mouse/human
M1/70 clone, different barcode.

By the crosswalk's own rule that pair is a **matching error**, not merely a clone difference:
it was matched on CD number, not on precise antibody name. It should never have entered the
107. It was not removed retroactively, because x2–x6 are all frozen on that same 107-marker
set and silently changing the set would de-align them.

The honest fix is a declared sensitivity analysis, reported beside the 107-marker number.

## What is computed

No model is refitted. No GPU. x5's own `x5_cross_cohort.json` already carries per-marker
`r_y1_within`, `r_y2_within`, `r_cross_c2` for all 107 markers. The sensitivity is the same
two Spearman correlations recomputed over the 106 markers that remain after dropping
`AB_ITGAM`:

- yardstick  rho(r_y1_within, r_y2_within)   — reported for 107 as +0.953
- headline   rho(r_y1_within, r_cross_c2)    — reported for 107 as +0.747
- gap        yardstick - headline            — reported for 107 as +0.206

## The reading rule, fixed before the numbers

Let d_head = |rho_head(106) - rho_head(107)|, d_gap = |gap(106) - gap(107)|.

1. `immaterial` — d_head <= 0.02 AND d_gap <= 0.02 AND gap(106) still > 0.15.
   -> The 107-marker numbers stand as the reported ones; the 106-marker values go into the
   methods as a one-line sensitivity. AB_ITGAM did not carry the x5 result.

2. `material` — d_head > 0.02 OR d_gap > 0.02.
   -> The 106-marker numbers become primary for x5 and everything downstream that quotes the
   x5 gap must be re-quoted. x6/x6b/x7 are NOT refitted on 106 (they are separate geometries
   with their own yardsticks); the x5 comparison value they are read against is updated.

3. `sign_flip` — gap(106) <= 0.15 while gap(107) = +0.206.
   -> A single marker carried the cross-cohort collapse. The x5 `cohort_effect` verdict is
   withdrawn pending a refit, and that is reported as the finding.

Expected outcome, stated now so it cannot be claimed afterwards: `immaterial`. One marker in
107 moving a Spearman by more than 0.02 would be surprising. The point of running it is that
"surprising" is not "impossible", and the claim "the clone confounder is closed" is only
honest if the one marker that fails it is shown not to matter.

## Provenance requirement

The 107 per-marker rows are extracted from the Kaggle x5 v2 output JSON and frozen into
`results/x5_per_marker_107.tsv` with a recorded SHA-256 before the recompute runs. The
recompute script reads that frozen file, not the live page.
