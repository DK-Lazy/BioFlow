# Feature check: GSE314416 DB8-DB14 ADT files vs BioFlow crosswalk

## Sources read
- BioFlow repo cloned shallow at commit `21aad56522a011ef917c67eb4cf34e257fb94d71`
  into `bioflow/`.
- `bioflow/projects/cross_cohort_liability/crosswalk/our_panel_to_file.tsv`
  (140 data rows + header; 140 unique `our_name` values).
- `bioflow/projects/cross_cohort_liability/results/x2_imputability.tsv`
  (107 data rows + header; 107 unique `marker` ids in its first column).
- The 26 downloaded ADT `.h5` files in `raw/adt/` (see `adt_inventory.tsv`;
  all 26 have `/matrix/features/name` with 140 entries).

The deposited feature names were read from `/matrix/features/name` in every
DB8-DB14 `.h5` file (UTF-8-decoded). `/matrix/features/id` is byte-for-byte
equal to `/matrix/features/name` in all 26 files.

## Are the deposited names identical to the 140 `our_name` values?
**Yes — exact set equality.**

- Deposited features per file: 140 (140 unique).
- Crosswalk `our_name` column: 140 (140 unique).
- Deposited names with no `our_name` counterpart: **none (0)**.
- `our_name` values with no deposited counterpart: **none (0)**.
- The order is also identical: the 140 names decoded from the first file equal
  the 140 `our_name` values in row order, and all 26 files have the same
  140-name list in the same order.

## Do all 26 files carry the identical feature list in the identical order?
**Yes.** Comparing the full ordered list of 140 names from all 26 DB8-DB14 ADT
files gives 0 differences. No duplicate names occur in any file.

## Isotype controls
**7 of the 140 deposited features are isotype controls** (case-insensitive match
on `isotype`, `IgG1`, `IgG2a`, `IgG2b`, or `Ctrl`):

1. `Mouse-IgG1,-kappa-isotype-Ctrl-TotalSeqC`
2. `Mouse-IgG2a,-kappa-isotype-Ctrl-TotalSeqC`
3. `Mouse-IgG2b,-kappa-isotype-Ctrl-TotalSeqC`
4. `Rat-IgG2b,-kappa-Isotype-Ctrl-TotalSeqC`
5. `Rat-IgG1,-kappa-isotype-Ctrl-TotalSeqC`
6. `Rat-IgG2a,-kappa-isotype-Ctrl-TotalSeqC`
7. `Armenian-Hamster-IgG-Isotype-Ctrl-TotalSeqC`

In the crosswalk these 7 rows have a blank `file_name` and `reason = isotype_control`.

## Reachability of the 107 `x2_imputability.tsv` marker ids in cohort 2
The crosswalk has 112 rows with a non-blank `file_name` (and 28 with a blank
`file_name`). Matching each of the 107 marker ids in the first column of
`x2_imputability.tsv` against the non-blank `file_name` values:

- **Reachable via the crosswalk: 107 / 107.**
- **Not reachable: 0.**
- Not-reachable list: **(empty)**.

Each of the 107 marker ids has a non-blank crosswalk `file_name`, and the
corresponding crosswalk `our_name` is one of the 140 deposited feature names
(earlier check: exact set equality above), so all 107 are present in the cohort 2
ADT feature lists. For context, the 5 non-blank crosswalk `file_name` values
that are not among the 107 are `AB_CD158b`, `AB_CD45RA`, `AB_CD45RO`,
`AB_HLA-ABC`, and `AB_HLA-DR`; they were not requested and are not part of the
107.

## Reproduction
Commands/scripts used: `analyze_features.py` (writes `raw/feature_analysis.json`).
No files in `bioflow/` were edited or deleted; `git -C bioflow status --short`
is clean.
