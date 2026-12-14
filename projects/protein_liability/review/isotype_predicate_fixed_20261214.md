# The isotype predicate is fixed in s1, and the correction needs no re-run — 14 December 2026

`review/s5_done_and_isotype_bug_20261214.md` found that `results/ceiling_atlas.tsv` flags **8** channels as
isotype controls where `results/rna_atlas.tsv` flags **7**, the extra one being `anti-human-IgM-TotalSeqC` — an
antibody *against* human IgM, a real B-cell marker. It also said fixing it properly meant correcting the
predicate in s1 **and re-running**, and that the re-run was the user's call because it re-reads cd4.

The re-run is not needed. Both halves of that are now settled.

## The predicate is fixed

`steps/s1_ceiling_atlas.py` matched `isotype|IgG|IgM|Ctrl`; every other step (`s2_rna_atlas.py`,
`atlas_common.py`, `s3a_marker_map_draft.py`) matches `isotype` alone. s1 is now the same, with a comment saying
why the three extra alternatives were wrong. This was a one-line code defect, reversible, and it changes no
scientific conclusion, so it was fixed without asking.

## Why no re-run is required

In s1, `iso` is read in exactly **two** places: the `isotype_control` column written into each output row, and
the summary counters derived from that column. It does **not** enter any numeric computation. In particular the
panel-sum normalisation uses `C.surface_panel_sum`, a precomputed column from
`confirmation_adt.tsv.gz`, **not** a sum over the non-isotype channels — unlike `atlas_common.py`, where the
predicate does feed the normaliser.

So every per-channel quantity in `ceiling_atlas.tsv` — `mean_count`, `detection`, `repeat_gain`, `repeat_r`,
`repeat_r_lo`, `repeat_r_hi` — is **bit-for-bit independent of the flag**. A re-run would reproduce all of them
unchanged and alter only the flag column and three summary fields. cd4 does not have to be re-read.

## The correction, verified against the committed table

Applying both predicates to the 140 feature names in the committed `ceiling_atlas.tsv`:

| | old predicate | corrected |
|---|---|---|
| channels flagged | 8 | **7** |
| matches the committed `isotype_control` column | yes, all 140 rows | — |
| only row that differs | `anti-human-IgM-TotalSeqC` | |
| `isotype_max_r` | 0.4869025045689568 (IgM's) | **0.4718157752321300** |
| channel setting that maximum | `anti-human-IgM-TotalSeqC` | `Mouse-IgG1,-kappa-isotype-Ctrl-TotalSeqC` |

The old predicate reproduces the committed column on all 140 rows, which confirms the committed table was
produced by the code as it stood and that nothing else drifted. The seven corrected flags are exactly the seven
channels carrying the literal `Isotype-Ctrl` token, and they are the same seven `rna_atlas.tsv` flags.

`anti-human-IgM-TotalSeqC` has `repeat_r_lo = 0.2224`, far below the 0.5 cut, so the **42-marker reliable set is
unchanged** and so is everything built on it, s5's baseline included.

## What was deliberately not done

`results/ceiling_atlas.tsv` and `results/ceiling_atlas_summary.json` were **not** edited. They are the output of
a recorded run and quietly correcting a results file would destroy the only evidence that the run produced it.
The corrected values are stated above and in the earlier note; the code that would regenerate them is now
correct. Whether to re-run s1 to refresh the files is still the user's call, but it is now a cosmetic call about
provenance tidiness, not a blocked one — the numbers it would change are the three listed here.
