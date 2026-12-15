# Cohort 2 is 18 donors, not 110 — and that is now the binding constraint — 2026-12-15 ~11:30 UTC

Source: DeepSeek Harness job `job-9e16cf49`, `~/DeepSeek-Harness-Tasks/cohort2_build/`.
Deliverables copied into `../cohort2/` by value with the sha256 each was transferred under.
Raw downloads, the SOFT record and the HEAD log stay on the Mac; that folder is not backed up.

## Accepted, with the criteria that were set before reading it

| acceptance criterion | result |
|---|---|
| every one of the 26 DB8–DB14 ADT files has a row with shape / nnz / sha256 | yes, 26 rows, all `OK` |
| failures recorded as FAILED with HTTP status, never as empty successes | no failures; all 26 GETs and all 108 HEADs returned 200, sizes matched the FTP filelist |
| donor count read off the metadata, not inferred from pool labels | yes — and the method is disclosed, see below |
| feature check answers set equality rather than asserting a match | yes, 140/140 exact, identical order in all 26 files |

The numbers that came back:

- **26 / 26 DB8–DB14 ADT files usable.** 140 × (4,202–8,385) each, 20,840,320 stored nonzero
  entries, 169,222 barcodes in total. No empty file among them.
- **Panel: exact set equality** with the 140 `our_name` values in the frozen crosswalk, same order,
  and `/matrix/features/id` equals `/matrix/features/name` in every file.
- **All 107 markers are reachable** in cohort 2 through the crosswalk. Zero lost.
- **7 isotype controls, not 8.** The earlier note of 8 was wrong; the 7 are listed in
  `../cohort2/feature_check.md` and carry `reason = isotype_control` in the crosswalk.

So the panel side is as good as it could possibly be. The donor side is not.

## The finding: 18 donors, and they are the same people as the empty pools

**DB8–DB14 covers 18 distinct donors** — HS6, HS10, HS12, HS16, HS22, HS24, HS28, HS30, HS32,
HS46, HS47, HS48, HS68, HS75, HS86, HS88, HS93, HS94 — and **all 18 also appear in the DB1–DB7
pools**, which contain 110 distinct donors in total. Overlap 18, union 110.

They are the same people, re-run. That settles the question this task existed to answer, and the
answer is the bad one: **the empty DB1–DB7 deposits cost us 92 donors, not merely replicates.**
Cohort 2 as deposited is 18 people.

Every number the project has carried for this cohort has now been wrong once:

| claimed | actual |
|---|---|
| 41 donors (early notes) | no basis found |
| 110 donors (series summary) | 110 exist; 18 have per-cell ADT |
| 8 isotypes | 7 |

## The caveat that keeps 18 from being final

The donor ids are **not** in `characteristics_ch1`, which carries only `tissue`, `batch` and
`library type`. They were parsed out of the free-text `!Sample_description` pool lines, e.g.

> `Pool of XHLT2-HS32-BLE1, XHLT2-HS6-BLE1, XHLT2-HS94-AAE6`

That is the only donor-bearing wording in the GEO record, and the parse is disclosed rather than
hidden. But the same record's extract protocol says

> `Thawed PBMC suspensions from 14-16 individuals were pooled together`

and the DB8–DB14 pool lines list only **3–6** donors per pool. Those two statements cannot both
be complete. Either the protocol sentence is boilerplate carried over from the baseline pools, or
the `Pool of ...` lines name only the follow-up subset and each library really does contain more
people than it lists. DB4's lines are internally inconsistent too (HS33 in 4 of 8 descriptions),
which is evidence that these lines are hand-maintained free text.

**So 18 is a well-evidenced lower bound, not a verified count.** Settling it for real needs the
metadata `.rds` or genotype demultiplexing, neither of which was done.

## What this does to the plan

It does not kill cohort 2. It makes the next question a different one, and a cheap one.

x4 measured the yardstick at **65 donors a side** and got +0.973. That number says nothing about
what the same estimator does at **18**. If the per-marker r-vector at 18 donors is largely
donor-set noise, then a low cross-cohort correlation would be a sample-size artefact dressed up
as a cohort effect — which is this project's recurring failure mode, and the one the empty ADT
files would have caused too.

So the next run is **not** x5. It is `steps/x4b_donor_count_power.py`, written this round:
re-measure the yardstick inside Stephenson at K = 18 and K = 35 donors a side, three replicates
each, everything else pinned to x4. K=18 is cohort 2's evidenced count; K=35 covers the case where
the pool lines are incomplete and the true count is larger.

Pre-registered reading, written down before the run:

- **yardstick at K=18 high and tight (≥0.9, spread <0.1)** → 18 donors suffice; cohort 2 as
  deposited can carry the comparison; proceed to x5.
- **materially below 0.973, or scattered across replicates** → 18 donors cannot carry it. Then the
  honest moves, in order, are the 11 GB Zenodo `.rds` that holds the per-cell counts for the other
  92 donors, or a fallback cohort. **Not** running x5 anyway and writing a limitations paragraph.

Cost: 6 × 2 model fits on roughly 90k–180k cells each, well under one T4 session, and it spends
GPU on the question that decides whether the next GPU spend means anything.

## Not done this round

- x4b was written but **not launched**. The Kaggle notebook editor lives in an iframe that
  Playwright locators cannot enter, so launching needs screenshot-and-blind-click editing; I spent
  the round on the inventory that was actually blocking and left the launch as the next run's
  first act.
- The x4 seed-replicate (same split size, different seed) is still undone. x4b supersedes part of
  its value — it measures split-to-split spread at K=18 and K=35 — but not at K=65, where the
  headline 0.973 lives.
- The 14–16 vs 3–6 donors-per-pool contradiction was not resolved. It needs the metadata `.rds`.
