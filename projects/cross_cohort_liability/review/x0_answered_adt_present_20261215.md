# The ADT question is answered: Stephenson carries 192 antibody features — 15 December 2026

After five Kaggle runs and a 7.19 GB transfer that all failed to answer it, the question was
settled in minutes by a targeted HTTP Range read of two fields. The file was never the problem.

## The answer

From `x0_feature_types_probe/probe_summary.md`, read over 1 MiB Range blocks:

```
var/__categories/feature_types  = ["Antibody Capture", "Gene Expression"]
var/feature_types (int8, 24929) : code 0 -> 192, code 1 -> 24737
var/_index tail                 : AB_RANKL, AB_CD163, AB_CD83, AB_GITR, AB_KDR, AB_IL4R,
                                  AB_CXCR4, AB_CD2, AB_CD226, AB_ITGB1, ... AB_CD38, AB_CD45 ...
```

So `covid_portal_210320_with_raw.h5ad` carries **192 Antibody Capture features** on the same
24,929-feature axis as the 24,737 genes, for all 647,366 cells. `has_adt` is true, and it is
true on the field the step was written to read, not on a name scan.

**Independent corroboration.** The paper's Supplementary Table 1 lists 192 antibodies. The
matrix contains 192 Antibody Capture features. Two sources that were obtained by different
routes — a publisher's XLSX and an HDF5 categorical — agree on the same number. That agreement
is worth more than either number alone.

## A correction that matters for the analysis

The 115-marker overlap recorded in `x0_why_this_cohort_20261214.md` was computed against the
**paper's** antibody names (`anti-human CD38`, `anti-human CD274 (B7-H1, PD-L1)`). The names
actually stored in the matrix are of the form `AB_CD38`, `AB_CD45`, `AB_IgG_Fc`, `AB_SLC3A2` —
and some are gene symbols (`AB_ITGB1`, `AB_SLC3A2`, `AB_KDR`) where the paper used CD numbers.

The analysis joins on what is in the file, not on what is in the table. So the overlap has to
be recomputed against `var/_index`, and the 115 figure must not be carried forward as if it
already described the file. It may go up or down. Until it is recomputed it is not a number
this project may quote for the file.

## Why four runs failed and the fifth did not answer

Recorded here so the pattern is not repeated rather than rediscovered:

- Runs 1-4 failed on **access pattern**, not on the host. Sequential reading of the whole file
  succeeded on the first attempt and needed no resume. Scattered small Range reads — which is
  what `visititems` generates — were throttled to death by `ftp.ebi.ac.uk`.
- Run 5 downloaded the file correctly and still did not answer, because the reader looked for
  the AnnData >= 0.8 per-column `categories` dataset while this file uses the older layout,
  where labels live in `<grp>/__categories/<col>` and the column holds int8 codes.
- Run 5's `n_hits: 5` was five matches of one substring: `Sw-ab_-result`, because `ab_` had no
  boundary in front of it. The count read like corroboration and was not.

The general lesson is the one this project keeps meeting: a name scan is not a measurement.
The decisive field was always `var/feature_types`, and nothing else was ever going to settle it.

## Two probes, one answer

Two sessions ran in the same hour, because the 02:32 firing was delivered ~58 minutes late and
overlapped the on-time 03:32 one. Both reached this diagnosis independently and both dispatched
a probe at the same rate-limited host. Only one survived: `x0_feature_types/` holds nothing but
an empty `.pylibs`, so that job never ran. `x0_feature_types_probe/` has the result above.

Had both probes run at once against a host that drops a large fraction of connections, the
likely outcome was two failures and a sixth inconclusive run.

## The positional shortcut was tested and failed

The matrix's first 20 antibody names line up with the paper's Supplementary Table position by
position (`CD273 (B7-DC, PD-L2)` against `AB_PDCD1LG2`, `CD11b` against `AB_ITGAM`, `CD154`
against `AB_CD40LG`), which suggested the two lists were the same panel order in two naming
conventions. If true, that would have given an evidence-based crosswalk with no gene mapping
needed.

It is not true, and the full check (`panel_crosswalk/positional_check.md`) says so: agreement
holds only to position 41. Of 192 positions, 24 agree exactly, 6 agree through a literal
parenthetical alias, and 162 differ. The decisive evidence is the isotype controls, which sit at
positions 42-45 in the file and 189-192 in the table -- disjoint sets. Position 42 pairs the
file's `AB_Mouse IgG1_K_Iso` against the table's `anti-human CD20`; position 46 pairs `AB_CD20`
against `anti-human CD31`. Those are different antibodies, not two spellings of one target.

So the lists are the same panel in different orders, and the join has to be made on target
identity. The inference from the first twenty rows was mine, and it was wrong; the check that
refuted it cost one job and would have cost the whole analysis if it had been skipped.

## Next

1. Recompute the panel overlap against `var/_index` by resolving both naming systems to UniProt
   accessions through the EBI Proteins API, whose records carry an explicit CD antigen name.
   That keeps the CD-number/gene-symbol bridge out of anyone's memory and in a retrieved record
   that a reader can check. In progress.
2. Extract the 192-column ADT block and the obs table once, and write them out, so the 7 GB
   never has to be fetched again.
3. Then the measurement step, which is the one that needs a GPU.
