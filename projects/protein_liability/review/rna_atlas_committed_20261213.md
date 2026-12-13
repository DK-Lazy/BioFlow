# `rna_atlas.tsv` is in the repository, and it checks out — 13 December 2026

`review/rna_atlas_retrieval_20261213.md` left this one click short: the file had been written to
`/kaggle/working` in notebook `g112211/notebookdc4aa9ff54`, its sha256 recorded, and the Download action had
raised a save dialog that nobody was there to answer. The dialog was answered since. The file was in
`~/Downloads` at the start of this run, 46,544 bytes.

## The transfer is clean

| | value |
|---|---|
| sha256 of the file in `~/Downloads` | `9a0c2b04d29e422b127256202b28e0b7c325e24c07c95bf52a4852d8afd784b3` |
| sha256 recorded on Kaggle before the transfer | **identical** |
| bytes | 46,544 — as recorded |
| lines | 141 — a header plus 140 channels |
| columns | the same 17, in the same order |

The hash recorded in the earlier note did the job it was recorded for. Committed as `results/rna_atlas.tsv`.

## It agrees with what was already committed

Two independent cross-checks, neither of which could have been arranged by a mangled transfer.

**Against `ceiling_atlas.tsv`.** The two tables share three covariates and a join key. All **140 of 140**
`feature` values match with no residue on either side, and on every one of the 140 rows:

| column | rows compared | max abs difference |
|---|---|---|
| `mean_count` | 140 | 4.889e-12 |
| `detection` | 140 | 7.222e-13 |
| `repeat_r` | 140 | 8.882e-16 |

That is floating-point round-trip, not agreement to a tolerance. `feature` is confirmed as a clean join key for
the whole panel, which is what s5 needs if it is fitted on the committed tables.

**Against `rna_atlas_reliable_markers.tsv`.** All **38 of 38** transcribed rows map to exactly one feature, and
every value in all seven numeric columns agrees with the full-precision value rounded to 3 dp. Thirty-four
matched by name normalisation; the remaining four (`CD278 (ICOS)`, `CD49f`, `integrin beta7`,
`CD127 (IL-7Ra)`) were matched and checked by hand, the normaliser having failed on parenthetical aliases and
the three-species prefix rather than on the data. The transcription from the run log introduced no errors.

## Every derived figure in `rna_atlas_summary.json` reproduces

Recomputed from the committed file, applying the summary's own stated rule
(non-isotype and `repeat_r_lo` > 0.5):

| quantity | summary | recomputed |
|---|---|---|
| channels / isotype / non-isotype | 140 / — / — | 140 / 7 / 133 |
| reliable markers | 42 | **42** |
| median `rna_gain` (reliable) | 0.0464 | 0.0464 |
| median `repeat_gain` (reliable) | 0.7728 | 0.7728 |
| reliable with `rna_gain_lo` > 0 | 8 | 8 |
| Spearman `cell_r_wellA` vs gain | 0.110 | +0.110 |
| Spearman `repeat_r` vs gain | 0.077 | +0.077 |
| six manuscript endpoints | see summary | all six match to < 5e-6 |

The summary was written off a run log; it is now reproducible from a file in the repository.

## The four rows that were cut off are recovered

The summary said the reliable-marker table lists 38 of 42 because "4 lowest rows, including KLRG1 at -0.168,
were cut off in the log view". That is exactly right, and the four are:

| `rna_gain` | feature |
|---|---|
| -0.6544 | `anti-mouse/human-CD44-TotalSeqC` |
| -0.4157 | `anti-human-CX3CR1-TotalSeqC` |
| -0.3586 | `anti-human-CD26-TotalSeqC` |
| -0.1683 | `anti-human-KLRG1-(MAFA)-TotalSeqC` |

No new derived table was added for them: with `rna_atlas.tsv` committed, the reliable set is one filter away, and
a second rounded copy would be one more thing to keep in step. `rna_atlas_reliable_markers.tsv` is kept as the
historical record with its partial status now stated in the summary.

## One finding that is not about the transfer: CD38 fails the project's own reliability cut

**CD38 is one of the six manuscript endpoints, carries the second-largest `rna_gain` in the whole panel
(0.49457), and is not in the 42-marker reliable set.** Its `repeat_r_lo` is 0.48352 — **0.01648 below** the
`> 0.5` threshold. The other five endpoints are all inside the set.

This was invisible while the reliable table was a 38-row transcription keyed on short names and the full
`repeat_r_lo` column lived only in a notebook output. It is not an error in anything committed, and it does not
change any number: the gain is what it is. What it changes is what may be said about it. Any sentence that
presents the six endpoints as reliable markers, or that leans on CD38's gain as a headline, now needs the
caveat, because the project's own pre-registered cut excludes it by a margin narrower than most of the
confidence intervals around it. Recorded in `rna_atlas_summary.json` under `cd38_caveat` so it travels with the
numbers.

Whether the manuscript's Table 2 framing needs changing is the user's call, not something to decide here — but
it should be decided before the freeze, because `s6_freeze` is next on the critical path.

## What was not done

No decision was taken on the three open questions in `review/s5_blocker_corrected_20261213.md`. No s5 code was
written, `protocol.json` was not touched, and no exposure ledger was created — the ledger still has no durable
home, which is problem 1 of `review/exposure_ledger_findings_20261213.md` and still the user's call.
