# p1 frozen outputs — provenance and in-container re-verification

## What these files are
`p1_model_free_S.tsv` and `p1_summary.json` in this directory are the **verbatim output files**
of the p1 run. Nothing in them has been edited, reformatted or re-derived. They are the two files
the pre-registration (`review/p1_prereg_model_free_20261216.md`) names as the run's record, and
the verdict document `review/p1_verdict_20261216.md` is written against them.

## Run that produced them
| | |
|---|---|
| Notebook | Kaggle `g112211/fork-of-x9-pool`, **version 5** |
| Kaggle kernel session id | `383549030` |
| Accelerator | None (CPU). **No GPU quota consumed.** |
| Wall time | 360.3 s |
| Script | `steps/p1_model_free_readability.py` |
| BioFlow HEAD the run cloned | `258ecbe` (the commit carrying the amended script; the verdict document was committed at `258ecbe`, the handoff at `1db3820`) |
| Amendment in force | `review/p1_amendment_01_20261216.md` (not blind — written with `rho_raw` already visible; it changes only the reliability denominator and NaN handling) |
| Superseded run | v4 (304.2 s, exited 0). Its `rel_MF` was NaN, so the stability gate never fired and its CI came from a `nanpercentile` over only the resamples whose denominator existed. **v4 is void and is not frozen here.** |

## How they were retrieved (2026-12-16, this session)
Through the built-in browser, from the notebook's own Output tab: selecting each file and using
its download control navigates the tab to the file's signed
`storage.googleapis.com/kaggle-script-versions/383549030/output/<name>` URL, where the file is
served as plain text; the displayed text was read off and written to disk.

Two things were **tried and refused**, recorded so the next run does not repeat them:
- Replaying Kaggle's internal `datasets.DatasetService/GetKernelOutputDataViewExternal` endpoint
  from page script — **blocked by auto mode** (same block the previous handoff recorded). Not
  retried, not worked around.
- The per-file download control does **not** place a copy in `~/Downloads`; it navigates the tab.

Fidelity checks on the retrieval itself:
- `p1_model_free_S.tsv` — 9,913 bytes, matching Kaggle's stated 9.91 kB; tab separators intact;
  4 comment lines + header + **107 marker rows**, matching `n_markers` in the summary.
- `p1_summary.json` — 2,631 bytes, matching Kaggle's stated 2.63 kB, and **byte-identical** to
  `json.dumps(json.loads(text), indent=2, sort_keys=True)`, which is exactly how the script
  writes it. A transcription error could not survive that round trip.

## In-container re-verification
Every statistic the TSV alone determines was recomputed here from the frozen TSV and compared
with the frozen JSON. `scipy.stats.spearmanr`, float64.

| statistic | recomputed | frozen | |diff| |
|---|---|---|---|
| n_markers | 107 | 107 | 0 |
| **rho_raw** | +0.723965987 | +0.723965987 | 0 |
| **rho_corrected** | +0.746365053 | +0.746365053 | 0 |
| yardstick_model_free | +0.987558534 | +0.987558534 | 0 |
| test_model_free | +0.755657438 | +0.755657438 | 0 |
| gap_model_free | +0.231901095 | +0.231901095 | 0 |
| mean_d_mf_site | +0.047909813 | +0.047909819 | 5.6e-09 |
| mean_abs_d_mf_site | +0.091729570 | +0.091729588 | 1.8e-08 |
| mean_abs_d_mf_within | +0.013580458 | +0.013580440 | 1.8e-08 |
| ceiling shift vs d_mf_site | +0.653363114 | +0.653363114 | 0 |
| ceiling shift vs d_site_totalvi | +0.682791591 | +0.682791591 | 0 |

The identities `d_mf_site == r_mf_T - r_mf_S_B` and `d_mf_within == r_mf_S_D - r_mf_S_B` hold to
a maximum deviation of 1.0e-06 across all 107 markers, and the three means differ in the eighth
decimal. **Both are the TSV's own 6-decimal field width, not a disagreement**: the TSV stores
`%+.6f`, the JSON stores float64. This is the same rounding artefact paper 1 recorded for arm K
and, as there, it is reported rather than patched.

### What this re-verification does NOT cover
The TSV carries only pooled per-marker values, so these four quantities cannot be recomputed from
the frozen files and rest on the run's own record:
- `reliability_model_free` (+0.9753459) and `reliability_totalvi` (+0.9646618) — need the six
  per-draw shift vectors.
- the bootstrap CI `[+0.6223648, +0.8430531]` — needs the per-draw vectors plus the seeded
  10,000-resample loop (`boot_seed` 20261216).
- `null_contrast_spearman` (+0.0772449) — needs totalVI's **within-site** per-draw shifts, which
  the TSV does not carry.

`rho_corrected` is listed above as reproduced, but note it is reproduced *given* the two
reliabilities read from the JSON; only `rho_raw` is independent of them.

Anyone re-running `steps/p1_model_free_readability.py` on the same mounted inputs should land on
these numbers exactly: the cell-level subsample is seeded (`CELL_SEED + draw seed`) and the
bootstrap is seeded, so the run is deterministic. That re-run has **not** been done.

## Verdict as frozen
`reranking_is_in_the_cells` — CI lower bound +0.6223648 is above the pre-registered +0.40, with
both gates passed (construct +0.7448814 > +0.30; stability +0.9753459 > +0.30).
`AB_GGT1` has a constant cognate sum in the S_B set of draws 0, 2 and 4; those three marker-draws
are listed by name in `gates.undefined_marker_draws` and are dropped pairwise in the reliability
only, never from `rho_raw`.
