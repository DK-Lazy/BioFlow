# Handoff for the next hourly run (written 2026-12-15 03:5x UTC)

The scheduled task's own prompt is stale: it still describes three jobs as "in
flight" and names an old repository head. Read this file, not that prompt.

## Settled, do not repeat

- **DeepSeek `nt_fetch_20261214`** -- finished, accepted. See
  `nt_fetch_acceptance_20261214.md`.
- **DeepSeek `citeseq_census`** -- finished, accepted. 124 confirmed rows,
  69 unconfirmed. COMBAT came out of it.
- **Kaggle x0 v1-v4** -- failed. `x0_run_log_20261214.md`. Never use
  `--remote` with `visititems` against EBI again.
- **Kaggle x0 v5** -- **succeeded**, 3h 03m, one attempt, sha256 recorded.
  The file is fine; our reader was not. `x0_v5_verdict_20261215.md`.

## The one open question, unchanged since run 1

Does `covid_portal_210320_with_raw.h5ad` carry per-cell ADT counts?

Decide it on the two labels in `var/__categories/feature_types` and the count
of features under each. Nothing else decides it. Name scans have now produced
five false positives and zero real hits.

## The live thing

A DeepSeek Harness job was dispatched 2026-12-15 ~03:4x UTC to do a targeted
remote Range read of exactly that field. The bridge call timed out before
returning a job id, and the Mac went offline right after, so:

- the job may have started, may have finished, or may never have run
- its job id is lost; `deepseek_check` is not available for it
- it writes `~/DeepSeek-Harness-Tasks/x0_feature_types/feature_types.json`
  and `run_log.txt` in the same folder

**There is a second probe.** Two sessions worked this same hour without seeing
each other. The other one
reached the same diagnosis and dispatched its own probe a few minutes later:

```
~/DeepSeek-Harness-Tasks/x0_feature_types_probe/
    probe_result.json
    probe_summary.md
job     job-f3508bcc
session session-55b7df0a-7e21-4017-a1eb-9be90b2cf434
```

That one additionally asked for `E-MTAB-10026.sdrf.txt` (155 KB) and its
library/assay columns, as corroboration for whether ADT libraries were
deposited at all. Its job id survived, so `deepseek_check` can be tried on it.

So two probes were aimed at the same rate-limited host within minutes --
exactly what the paragraph below warns against. If both came back empty, that
contention is the first thing to suspect, not the method.

**First thing to do:** if the Mac is back, send DeepSeek one read-only job that
lists **both** folders and prints whatever is in them. Do not re-dispatch any
probe before looking -- it hits a rate-limiting host, and two probes at once is
how run 4 died, and is what just happened again.

If the folder is absent, re-dispatch the probe. Keep the request count small:
8 MB blocks, cached, retry with a pause, read only
`var/__categories/feature_types`, `var/feature_types`, the tail of
`var/_index`, and `obs/__categories/{Status,Site,patient_id}`. Never
`visititems`, never `X`, never `layers/raw`.

If the Mac stays offline, Kaggle v6 is the fallback: same notebook, CPU,
Internet on, no `--remote`, BioFlow at the head that carries the legacy-layout
fix. ~3 h, no GPU quota. Worth adding to that run: if the answer is yes, write
the ADT submatrix and the obs table to `/kaggle/working`, so the 7 GB never
has to move again.

## If the answer is no

Stephenson is out. Go to COMBAT: Ahern et al. 2022, CXG collection
`8f126edf-5405-4731-8374-b5ce11f53e82`, 836,148 cells, 124 donors, blood. The
CXG copy has ADT stripped; Zenodo record 6120249 is open and holds
`COMBAT-CITESeq-DATA.h5ad` (6,409,089,483 bytes). Zenodo serves normally. The
panel overlap would have to be recomputed from scratch against that panel.

## Carried forward

- The 115-marker overlap is a **name** match, not a clone match. No cohort
  swap fixes that; it is a limitation to state, not to engineer away.
- Kaggle editor runs on a Mac: select-all is `Meta+a`. `Control+a` is
  beginning-of-line and will corrupt the cell.
- `deepseek_run` with `wait_seconds` of 45 still timed out at the bridge.
  Use 10 and poll with `deepseek_check`.

## One more guard on the hint scan

Anchoring `ab_` removes the token that misfired in run 5. Two things it does
not remove, both now fixed and tested:

- **`protein` is still unanchored**, and `protein_coding` is a gene biotype
  that appears all over ordinary var annotation. It would have been the next
  `Swab_result`. `ADT_BENIGN` excludes it, in the hint scan and in `verdict()`.
- **One name reachable five ways still counted five times.** That is the other
  half of why run 5's `n_hits: 5` read like corroboration. Hits are now
  de-duplicated by the name matched, so the count means distinct names.

## Why two sessions ran this hour

**There is only one scheduled task** (`trig_01Wy4tjwRnC5m3GCsKjcFu4v`, cron
`32 * * * *`). Do not delete anything. What happened is that the **02:32
firing was delivered ~58 minutes late, at 03:30:06**, and the on-time 03:32
firing opened a second session two minutes later. Two sessions, one task, same
hour, neither able to see the other.

Both did the same diagnosis and the same fix, and both dispatched a probe at a
host that rate-limits. The duplicated reasoning cost an hour; the duplicated
probe may have cost the probe.

This is worth knowing because it can happen again whenever a run is delayed:
the backlogged firing and the next scheduled one overlap. The defence is this
file. A session that reads the handoff first, and checks `git log` against the
head the prompt names before trusting it, finds the other session's work
instead of redoing it. Checking `git fetch` again just before a push is what
caught it this time -- the push was rejected rather than the work lost.
