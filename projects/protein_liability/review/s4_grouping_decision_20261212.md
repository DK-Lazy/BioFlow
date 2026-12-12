# Decision: PTPRC channels are one protein unit, not three — 12 December 2026

## The decision

CD45, CD45RA and CD45RO are three antibody channels against **one protein**, PTPRC (P08575). The Atlas asks
whether a protein's sequence predicts how imputable it is from RNA, so the unit of observation has to be the
protein: three channels sharing one sequence would receive identical ESM-2 embeddings while differing widely in
measured imputability (CD45RA 0.097, CD45RO 0.044). Left ungrouped, the model would be handed one sequence paired
with three different answers, and the fit would be scored as though it had three independent chances.

**They are grouped.** `s4_protein_units_20261212.tsv` carries one row per protein unit, with the member channels
listed in `channels` and the group marked in `channel_group`.

## What it costs — which turns out to be almost nothing

This was flagged earlier as a blocker on the grounds that it might affect whether the hypothesis is testable at
all. Measuring it settles that, and the honest answer is that the worry was overweighted:

| | channels | units |
|---|---|---|
| Reviewed map, excluding isotype controls and the 3 EXCLUDE rows | 130 | — |
| After grouping by accession | — | **128** |

**PTPRC is the only accession in the whole map carrying more than one channel.** Grouping therefore costs two
observations out of 130 — about 1.5% — and 128 independent proteins remain. It does not threaten the study.

That is worth stating plainly: the decision itself was not a close call, and the consequence could have been
quantified with a single query before the GPU line was held up over it. It was not, and that was a misjudgement
about which questions need a human.

## How the three channels are handled downstream

- **Sequence features (s4):** computed once for P08575, as for any other unit.
- **Measurement outcome (s5):** the three channels' imputability values are kept separately in the measurement
  table and summarised to the unit; the unit is not given three rows.
- **Scoring (s7):** one unit, one observation. The within-unit spread across CD45/CD45RA/CD45RO is informative in
  its own right — it is direct evidence that **epitope and isoform choice moves imputability while sequence is
  held fixed** — so it is reported as a descriptive observation rather than discarded.

That last point is the useful residue. A single protein measured three ways, with imputability ranging from 0.044
to 0.097, is a bound on how much of the variation any sequence-only model can possibly explain. It belongs in the
Atlas write-up whatever the main result turns out to be.

## Bookkeeping fixed in the same pass

`marker_map_reviewed_20261212.tsv` had `review_status = DRAFT_UNREVIEWED` on all 140 rows while every row also
carried a filled `review_decision` (123 ACCEPT_DRAFT, 5 REMAP, 6 FLAG_PAN, 3 ISOFORM_GROUP, 3 EXCLUDE). The two
columns contradicted each other. `review_status` is now set to `REVIEWED` wherever a decision exists.
