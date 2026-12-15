# Handoff for the next run (written 2026-12-15 04:0x UTC)

The scheduled task's own prompt is stale. Read this file first, and check
`git log` against whatever head the prompt names before trusting it.

## Settled — do not repeat any of this

- **DeepSeek `nt_fetch_20261214`** — finished, accepted. `nt_fetch_acceptance_20261214.md`.
- **DeepSeek `citeseq_census`** — finished, accepted. 124 confirmed, 69 unconfirmed. COMBAT came out of it.
- **Kaggle x0 v1–v4** — failed on access pattern. `x0_run_log_20261214.md`. Never `--remote` with `visititems` against EBI.
- **Kaggle x0 v5** — download succeeded, 3h 03m, sha256 recorded. `x0_v5_verdict_20261215.md`.
- **The ADT question — ANSWERED, yes.** `x0_answered_adt_present_20261215.md`.
  `var/__categories/feature_types` = ["Antibody Capture", "Gene Expression"];
  `var/feature_types` codes: 192 antibodies, 24,737 genes; antibodies are
  contiguous at var positions 24737–24928. The paper's Supplementary Table 1
  independently lists 192 antibodies. Two routes, same number.
- **The 192 antibody names** are in `x0_feature_types_probe/adt_names.txt`
  (`AB_CD80`, `AB_PDCD1LG2`, `AB_Mouse IgG1_K_Iso`, …), with positions in
  `adt_positions.tsv`. One HTTP request was needed; the rest came from
  `block_cache/`. Do not re-fetch them.
- **Positional join between file names and paper table — TESTED AND FAILED.**
  `panel_crosswalk/positional_check.md`. Agreement holds only to position 41;
  24 exact, 6 alias, 162 differ. File isotypes at 42–45, paper isotypes at
  189–192 — disjoint. Do not try to repair this alignment by shifting.

## The number that is now wrong

The **115-marker overlap must not be quoted for the file.** It was computed
against the paper's Supplementary Table names, and the matrix stores different
names in a different order. Until the UniProt crosswalk below lands, this
project has **no** established overlap figure for the deposited matrix.

## The live thing

A detached job is building the real crosswalk:

```
~/DeepSeek-Harness-Tasks/panel_crosswalk/
    build_crosswalk.py      launched with nohup, survives a harness restart
    crosswalk_run.log       line-by-line progress, flushed
    tokens.tsv
    uniprot_cache/          one file per query, so a re-run repeats no request
    uniprot_resolutions.tsv
    our_panel_to_file.tsv   <- the deliverable
    unresolvable_by_design.tsv
    crosswalk_summary.md
```

It resolves both naming systems to UniProt accessions through the EBI Proteins
API, whose records carry an explicit **CD antigen** name — that is the bridge
between `CD273` and `PDCD1LG2`, and it is stored as evidence per row rather
than taken from anyone's memory. ~300 tokens, 0.5 s apart.

**Read `crosswalk_run.log` and the output files before re-dispatching anything.**
Two DeepSeek jobs have now been killed mid-flight by Claude desktop app
restarts (the bridge forgets the job id — `deepseek_check` then answers
`unknown job_id`), and in both cases the work itself was the thing at risk.
That is why this one is detached: the app can restart without killing it.

If the log stopped partway, re-running `build_crosswalk.py` is cheap — the
UniProt cache makes it resume rather than refetch.

## Then, in order

1. Extract the 192-column ADT block plus the obs table once on Kaggle (CPU) and
   write them to `/kaggle/working`, so the 7.19 GB never moves again.
2. The measurement step — per-marker ceiling-normalised RNA imputability on this
   cohort, compared with our 42 reliable markers. **This is the GPU step.**
   Quota is essentially untouched: 2.7233 h settled in total.

## If the crosswalk comes back too small

The pre-registered external-cohort threshold is 40 non-overlapping markers.
If the accession join lands below that, the fallback is COMBAT: Ahern et al.
2022, CXG collection `8f126edf-5405-4731-8374-b5ce11f53e82`, 836,148 cells,
124 donors; the CXG copy has ADT stripped but Zenodo record 6120249 is open and
holds `COMBAT-CITESeq-DATA.h5ad` (6,409,089,483 bytes). Zenodo serves normally.

## Carried forward, unchanged

- The overlap is a match on **target identity**, never on antibody **clone**.
  Two antibodies against the same protein can differ in clone and affinity,
  which is a real confounder for a between-cohort comparison. No cohort swap
  fixes it; it is stated as a limitation, not engineered away.
- Kaggle editor on a Mac: select-all is `Meta+a`. `Control+a` is
  beginning-of-line and corrupts the cell.
- `deepseek_run` / `deepseek_check` with `wait_seconds` above ~60 time out at
  the bridge while the job keeps running. Use a short wait and poll.
- A delayed firing can overlap the next scheduled one, putting two sessions on
  the same work. This file is the defence. Check `git fetch` again right before
  a push.
