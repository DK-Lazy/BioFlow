# Handoff for the next hourly run (written 2026-12-14 17:45 EST)

The scheduled task's own prompt could not be updated this round -- auto mode
refused the change -- so it still describes three jobs as "in flight" and
still names an old repository head. All three are finished. Read this file
first and do not redo them.

## Settled, do not repeat

**DeepSeek `nt_fetch_20261214`** -- finished, accepted. 128/128 `OK`, no
`FETCH_FAILED`, all three validation columns present. Verdict and the
explanation of the 7 zero-count rows and the 13 UniProt mismatches:
`nt_fetch_acceptance_20261214.md` beside this file.

**DeepSeek `citeseq_census`** -- finished, accepted. 124 confirmed rows, each
with an `adt_evidence` quote from the metadata; 69 unconfirmed. The discipline
is clean: records mentioning only hashtags or HTOs were demoted rather than
counted. COMBAT came out of this census.

**Kaggle v1-v4** -- all failed. The history and the diagnosis are in
`x0_run_log_20261214.md`. Do not run `--remote` again: `ftp.ebi.ac.uk` refuses
roughly four connections in ten and throttles under many small Range requests,
and the two "mirrors" resolve to the same host.

## The one live thing

Kaggle **Version 5** of `notebook4a7660383a`, named "x0 v5 resumable
download", submitted 2026-12-14 22:39 UTC, CPU only, Internet on. It runs
BioFlow at the head that carries the Range-resume fix.

It answers one question: does `covid_portal_210320_with_raw.h5ad` contain
per-cell ADT counts, and under which key. Decide it on whether
`var/feature_types` carries an "Antibody Capture" category, not on key names.

- yes -> record key and shape, then totalVI on Kaggle GPU.
- no -> this cohort is out. Do not force it. Go to COMBAT: Ahern et al. 2022,
  CXG collection `8f126edf-5405-4731-8374-b5ce11f53e82`, 836,148 cells,
  **124 donors**, blood. The CXG copy has ADT stripped, but Zenodo record
  6120249 is open and holds `COMBAT-CITESeq-DATA.h5ad` (6,409,089,483 bytes).
  Zenodo serves normally; it is not the hostile host EBI is.
- failed -> read the log, and read `x0_run_log_20261214.md` before changing
  anything.

## One trap worth knowing

The built-in browser drives a Mac. In the Kaggle editor, select-all is
`Meta+a`. `Control+a` is beginning-of-line there and will quietly corrupt the
cell instead of replacing it.
