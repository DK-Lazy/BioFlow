# The s5 blocker was misstated — what actually blocks it, and what does not — 13 December 2026

`review/s5_blocked_20261212.md` says s5 "needs imputability measured on the four unexposed lineages — CD8, NK,
B, monocytes", and recommends exporting those four lineages from the Seurat archive to unblock it. The protocol
does not say that, and the recommendation is aimed at the wrong step. This note corrects the record; the earlier
note is left in place with a pointer, because what it establishes about the archive is still true and still
needed — just one step later than it claims.

## What the protocol actually declares

From `protocol.json`, verbatim fields:

| step | `requires` | `reads_outcomes_of` | `scores_on` |
|---|---|---|---|
| `s5_measurement_baseline` | `s2_rna_atlas` | `cd4` | — |
| `s7_score` | `s6_freeze` | — | `cd8`, `nk`, `b`, `mono` |

s5 is the **measurement-only baseline**, and the hypothesis names its covariates: mean ADT count, detection
rate, repeat-capture reliability, cognate-gene detection. It is fitted on development data. cd4 is development
data and has been read since 2026-12-03, so s5 costs no exposure — which is exactly why it is safe to do now.

The four lineages are **s7's** input, not s5's. s7 is the confirmatory score, and the ledger is supposed to
refuse it on any slice that has been read.

**The consequence that matters:** `s6_freeze` requires `s4_sequence_features` and `s5_measurement_baseline`
only. s4 is finished and verified. So the freeze does not depend on the Seurat export at all. The export is
needed at the final scoring step, not before the freeze. The earlier note put the project's one hard data
dependency two steps earlier than it belongs, which makes the whole project look stalled when the critical path
in front of it is s5 → s6.

## What does block s5

Three things, none of them the four lineages.

**1. s5 has no implementation.** `steps/` holds s0, s1, s2, s2b, s3a, s4a, s4b, s4c and two helpers. There is no
s5 script. This was not stated anywhere; the earlier note describes s5 as waiting on data, which reads as though
the code were ready.

**2. s2's data path is not reachable from this session** — and that, not the lineages, is the real data
blocker if s5 is written to follow s2. `s2_rna_atlas.py` needs `--repo` (an RNA_Research checkout with GEX),
`--b3` (`b3_run.py` loaders) and `--devadt` (`dev_adt.h5`). None is reachable:

- the parent-repo copy attached to the project, `RNA_Research-main.zip`, is **31,585 bytes and holds 12 files,
  all of them results** under `results/cd4/` plus a README. No `pipeline/`, no `b3_run.py`, no `dev_adt.h5`.
- the two connected Mac folders hold no such files either. Searched both for `b3_run*`, `dev_adt*`,
  `*RNA_Research*`, `confirmation_adt*` and `support_manifest*`: the only hits are
  `deepseek-harness/s3_rerun/confirmation_adt_features.txt` and a results mirror under
  `deepseek-harness/default-workspace/RNA_Research_Lab/`, which is the same CD4 results set. The largest file
  anywhere in the harness folder is a 201 MB Electron bundle.

**3. One of the four named covariates exists nowhere reachable** — see the next section.

## Most of what s5 needs already exists, from runs that are already finished

This is the part the earlier note missed, and it is why s5 is much closer than it looks.

`results/ceiling_atlas.tsv` is committed and carries, for **all 140 channels with no missing values**,
`mean_count`, `detection` and `repeat_r` — three of the four baseline covariates, already computed.

The outcome lives with them. s2's own output file `rna_atlas.tsv` has **17 columns**:

```
feature  isotype_control  mean_count  detection  rna_gain  rna_gain_lo  rna_gain_hi
repeat_gain  repeat_gain_lo  repeat_gain_hi  rna_r  rna_r_lo  rna_r_hi
repeat_r  repeat_r_lo  repeat_r_hi  cell_r_wellA
```

So the three covariates and the outcome `rna_gain` sit in one table, at full precision, for the whole panel.
Read today from the Kaggle output viewer of `g112211/notebook2bb1a118d4` scriptVersionId 377882573, file
`results_s2/s2/rna_atlas.tsv`, 46,544 bytes — the first 50 rows were inspected and the column list above is
that file's own header row. `feature` is a clean join key: the three feature names checked against
`ceiling_atlas.tsv` all matched, and `ceiling_atlas.tsv` has 140 unique `feature` values.

**But that file is not in the repository.** What is committed is
`results/rna_atlas_reliable_markers.tsv` — 38 of 42 reliable markers, rounded to 3 dp, transcribed from a run
log, with the short marker name (`CD62L`) rather than the feature name as its key. `rna_atlas_summary.json`
says so itself: "Full-precision rna_atlas.tsv (140 channels) is in the notebook output results_s2/s2/." The
outcome variable of the entire confirmatory design currently exists only as a Kaggle notebook output.

**The fourth covariate, cognate-gene detection, is in none of these files** and is not derivable from them. It
needs the GEX matrix, which is blocker 2.

## What this changes about what to ask for

The earlier note's recommendation — export CD8, NK, B and monocytes from the Seurat archive — is still the right
request, and the reasons it gives for preferring a Kaggle dataset over moving an 11 GB archive still hold. What
changes is **when it is needed**: at s7, after the freeze, not now. Treating it as the current blocker has the
project waiting on an export it will not use for two more steps.

Three things are genuinely open now, and all three are the user's call rather than something to decide here:

1. **Does cognate-gene detection stay in the baseline?** If yes, s5 needs the GEX path, and getting `b3_run.py`,
   `dev_adt.h5` and a GEX-fetched checkout somewhere reachable is the real blocker to clear — the same class of
   request as the lineage export, but a different set of files. If it is dropped or deferred, s5 becomes a
   three-covariate baseline computable from outputs that already exist. This changes what the primary metric
   partials out, so it is a change to the hypothesis, not a convenience.
2. **Should `rna_atlas.tsv` be committed?** It is one notebook on Kaggle — attach 377882573's output as an
   input and copy the file out, the same pattern that verified the s4 embeddings. Pulling it in through the
   browser today did not work: the per-file download link redirects to cross-origin storage, which an in-page
   read cannot see, and a further attempt at the output viewer's API was declined by the approval layer. Worth
   doing regardless of question 1, because the project's outcome variable should not live only in a notebook
   output.
3. **Is s5 written against the existing tables, or against s2's raw data path?** Question 1 largely settles
   this, but it is worth stating as a choice: a baseline fitted on a committed 140-row table is reproducible
   from the repository, one fitted through `b3_run` is not reproducible by anyone who lacks the archive.

## What was not done

Nothing in `protocol.json` was touched, no s5 code was written, and `s5_blocked_20261212.md` was not rewritten —
only a pointer was added at its top. Writing s5 would have meant choosing its covariate set, and that is
question 1.
