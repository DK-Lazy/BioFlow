# HANDOFF — written 2026-12-16 ~07:1x UTC

## State in one line
**Nothing is running.** Paper 1 archived at `cross_cohort_liability/manuscript/draft_v0.4.md`.
Paper 2 is `panel_transferability`: **p1 run, judged, frozen, re-verified**; **p2 run, judged,
frozen** (`depth_decomposition_inconclusive`); **p3 pre-registered and not run** — and p3 is a
single Kaggle CPU re-run away, with the script change already written and pushed.

## What this run did

Picked the second experiment, and **did not pick any of the three options the last handoff
listed.** Reason, in the open: the frozen p1 TSV carries `ceiling_S_B` and `ceiling_T` per
marker, and p1's own secondaries put Spearman(ceiling shift, site shift) at **+0.653** against
the model-free shift and **+0.683** against totalVI's. Roughly 40–47% of the rank variance in
paper 1's headline is shared with a change in per-marker antibody capture depth. That is the
first thing a referee asks, it threatens both papers, and it was answerable **in-container from
frozen files with no Kaggle and no GPU quota**. The three listed options (arm K generality,
x10's M_Ncl, something else) are all downstream of it: if the re-ranking had turned out to be
depth, arm K generality would have been moot.

p2 pre-registered (`review/p2_prereg_depth_20261216.md`, pushed at `75f6567` **before** the
analysis ran, and declaring itself **not blind** with every p1 number that was in view named),
then run: 5.0 s CPU, exit 0.

## p2's result

| statistic | ρ | CI95 | component |
|---|---|---|---|
| **Primary** Spearman(`d_norm_site`, `d_site_totalvi`), ceiling-normalised, 107 markers | **+0.3687** | **[+0.1809, +0.5370]** | inconclusive |
| **Secondary** partial Spearman(`d_mf_site`, `d_site_totalvi` \| `ceiling_shift`) | **+0.5024** | **[+0.3119, +0.6614]** | inconclusive |
| p1 primary, reference | +0.7240 raw / +0.7464 corrected | [+0.6224, +0.8431] | — |

**Verdict `depth_decomposition_inconclusive`.** Both CIs span +0.40 from below, so "survives" is
not earned. Both lie entirely above +0.15, so `reranking_is_capture_depth` — the strong depth
hypothesis — is **excluded**. The components agreed in label, so the pre-declared disagreement
rule did not fire. Honest line: **depth is a large part of the re-ranking and provably not all of
it, and p2 cannot say how much of the remainder is real.**

Identity gate passed at **0.0** absolute deviation on both frozen ceiling secondaries. Ratio
guard dropped **0** markers (no ceiling below 0.10). 0/10,000 bootstrap resamples skipped.

The load-bearing descriptive: **100 of 107 markers captured more deeply at T**, mean ceiling
shift **+0.2027**, and normalisation takes mean `d_site` from **+0.0479 to −0.0059** while
dispersion holds at **+0.0909**. The mean uplift was depth; the re-ranking is what is left. That
has **no pre-registered threshold** and must not be quoted as the verdict.

## Next run's first job: launch p3. It is prepared, not run.

`review/p3_prereg_per_draw_20261216.md` is written and pushed. What it needs:

1. **Re-run Kaggle `g112211/fork-of-x9-pool`** (CPU, Accelerator None — p1 v5 took 360.3 s and
   spent no GPU quota; ~21 h GPU remains this week and p3 needs none) with the **already-pushed**
   `--per-draw-out` flag on `steps/p1_model_free_readability.py`. The flag adds **+25 lines,
   removes nothing**, and writes one extra table (`draw`, `set`, `marker`, `r`, `ceiling`) from
   values the run already holds in `per_draw` / `per_draw_ceil`. p1's own two outputs are
   untouched by the flag **on purpose**: the identity gate is that they come back byte-identical
   to the frozen copies (tier 1), or agree to 1e-6 on four named statistics (tier 2), or the run
   is void and the diff is reported rather than patched (tier 3).
2. Retrieve the new table the way v5's outputs were retrieved — Output tab → click file → its
   download control navigates the tab to the signed
   `storage.googleapis.com/kaggle-script-versions/<sessionId>/output/<name>` URL where
   `document.body.innerText` returns it whole. Verify by byte count against Kaggle's stated size.
3. Compute in-container: `rel_norm`, the disattenuated primary, and the **normalised within-site
   null** — the two things p2 lacked. Thresholds, seed and bootstrap are p2's, unchanged, plus a
   new **null gate**: null-contrast CI lower bound above +0.30 → `null_contrast_too_high`, no
   verdict (p1's unnormalised null was +0.0772).

**p2's verdict document is never edited**, whatever p3 returns. Both looks get reported, in
order, with the fact that the first was inconclusive. p3 gets **one** run; if its gates void it,
the fix is a new pre-registration with its own number, not a quiet re-launch.

## Still open behind p3
The three options from the previous handoff are still live and still unregistered: (1) arm K as
a state-*and*-site contrast, a generality check on the estimator only; (2) x10's M_Ncl, whose
per-marker and per-draw extracts are **not** frozen in this repo and whose gap may be too small
to decompose (−0.0550 / +0.1045 with a CI on the threshold); (3) somewhere sharper. Arm K's
frozen check constants, recomputed two runs ago: yardstick +0.9837085, test +0.8404064, gap
+0.1433022, shift reliability +0.7975582 (arm S: +0.9824938 / +0.6699289 / +0.9646618 — note arm
K's totalVI reliability +0.798 makes disattenuation a much bigger correction and the CI much
wider there).

## What is decided and must not be re-opened
- p1's donor sets are x9's, read from x9's own recorded JSONs by `steps/p0_dump_x9_draws.py`.
- The model-free estimator is deliberately the weakest one measuring the same construct: a
  positive result is strong, a negative one ambiguous. No run may upgrade the negative branch
  into "the model made it up".
- p2 does **not** retract p1. A capture-depth effect is *in the query cells*, which is what p1
  asked about; p2 bears on the mechanism, not on p1's answer.

## Traps carried forward
- **The local checkout can start detached with a stale `main`**; `git checkout -B main <sha>`, or
  `git fetch && git checkout main && git reset --hard origin/main`, fixes the non-fast-forward.
- Pushing prints `remote: This repository moved` — harmless, the push lands; verify with
  `git rev-parse origin/main`.
- `fork-of-x9-pool` mounts both x1's extracts (`notebook4a7660383a`) and x9's output.
- Kaggle's editor is in an iframe, locators do not reach it: `tab.click(x,y)` then
  `keyboard.insertText(...)`, verify with a screenshot before saving. Long scripts go into
  BioFlow and are cloned to `/tmp` inside the notebook, not typed.
- Replaying `datasets.DatasetService/GetKernelOutputDataViewExternal` from page script is
  **blocked by auto mode** ("Undermining Oversight") and was not worked around. Do not retry.
- `steps/p0_dump_x9_draws.py` takes `--arm` but its structural assertions are arm-S only. Any
  other arm needs its own guard, and for arm K the guard must *record* that the subsets span
  sites rather than assert that they do not.

## Parked, do not raise unprompted
x11 (reverse site arm, Cambridge → Newcastle at K=9). protein_liability / Atlas, CD38 Table 2,
cognate covariates, isotype re-runs, manuscript v6.3.
