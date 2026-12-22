# HANDOFF — updated 2026-12-22 ~21:5x UTC

## Read this first: the scheduled task's own state
The hourly scheduled task fired at 2026-12-16 15:32 UTC, failed with `USAGE_LIMIT_REACHED`, and was
disabled at 15:54; it was re-enabled at some point before 2026-12-22, and two runs have now landed
on 12-22 (the referee pass at 21:17 UTC, this draft at ~21:5x UTC). Re-enabling or disabling it is
the user's call because it spends their account usage. Do not change its state unprompted.

## State in one line
Paper 1 archived. Paper 2 (`panel_transferability`) has p1/p2/p3 run, judged and frozen, four
figures, a hostile referee pass, and **`manuscript/draft_v0.2.md`, which acts on every finding that
pass raised**. There is **no blocking finding outstanding**. The next job is a second referee pass
on v0.2, or submission mechanics (author list, journal target, formatting).

## What the ~21:5x UTC run of 2026-12-22 did
Wrote **`manuscript/draft_v0.2.md`** (619 lines, from v0.1's 476). No new experiment, no Kaggle, no
GPU, no network, no frozen output edited or re-hashed.

1. **Independently recomputed the blocking finding** before writing it into the manuscript, with a
   second script reading the frozen per-marker tables directly
   (`steps/p4_operator_diagnostic_recheck.py`). All seven quantities reproduce `figure_values.json`
   to four decimals: across-site −0.3464, within-site −0.2973, difference −0.0491, CI
   [−0.2665, +0.1580], ratio 1.17×, n = 106. Also confirmed the §2.3 recomputation trap by hand
   (+0.1058 for the wrong pairing, +0.0772 for the right one) and confirmed by grep that no
   transcript-side ceiling exists anywhere (`p1_model_free_readability.py:204` computes the ceiling
   on `prot` only).
2. **Took route (a)**, which the referee pass recommended: report the diagnostic, withdraw the
   attribution, keep the exclusion. Route (b) — calibrating the operator — is a new estimator on the
   same question and p3's single-run rule forbids it on these markers.

### What changed in the manuscript
- **Title**: "is not reducible to antibody capture depth" → "**is not explained by antibody capture
  depth alone**" (Finding 4.2).
- **New §2.7**, "Ceiling normalisation moves a contrast that has almost no depth to remove",
  declared post-hoc, stating that it goes against v0.1's own reading. Old §2.7→§2.8, §2.8→§2.9.
  Nothing referenced those two. §2.6 keeps its number so `fig3`'s label stays correct.
- **The attribution is withdrawn** in the abstract, §2.4 and §3.1.3. "Depth is a large part of the
  site re-ranking" and "the average gain was depth; the re-ranking is what is left" are gone from
  the manuscript and from the project README. The two `inconclusive` verdicts and the twice-repeated
  exclusion of the strong depth hypothesis are unchanged — they turn on where an interval sits, not
  on how far the correlation fell.
- **Scoped to ADT depth** throughout (title, abstract, §1 Q2, §2.4 heading, §3.1.2), with
  **§5.9** added: transcript-side capture depth is never measured, same code path would measure it,
  new question and new pre-registration (Finding 2).
- **§3.2 and §5.10**: shared transcript-channel technical variation named as the principal
  surviving alternative to p1, with the statement that a within-site contrast is structurally blind
  to it (Finding 3).
- **§2.3** now names the file and column for its +0.0772 and the +0.1058 a referee gets from p1's
  table alone (Finding 4.1).
- **§2.5 / §3.2 / §5.5**: the −0.2159 null moves from "unexplained" to "a candidate account exists
  (§2.7) and is not tested here".
- **§5.8**: the operator limitation itself.
- Project README: same withdrawal, plus two transcription errors corrected against
  `results/p2_summary.json` (it said −0.0073 and +0.0905 for the normalised mean and dispersion;
  the frozen values, which the draft always had right, are **−0.0059** and **+0.0909**).

## Next, in order
1. **Second referee pass on v0.2**, aimed at §2.7 itself and at §2.2 (one cohort, one direction,
   K = 10). A fresh-context adversarial reader is the right instrument; the previous pass found a
   load-bearing error six days after the draft looked finished.
2. **Transcript-side ceiling** (§5.9) if the paper is to claim anything about depth beyond ADT.
   Same split-half code path, same frozen draws, CPU, ~minutes. Needs its own pre-registration,
   written and pushed before the run.
3. **Submission mechanics**: author list, journal target, formatting, and a real citation for the
   companion study.
4. If the goal shifts from publishing this to **deciding +0.40**: a wider shared panel, which means
   a different cohort pair and new pre-registrations. Not a re-cut of these markers.

## What is decided and must not be re-opened
- **No fourth look at these 107 markers on the depth question** (p3 pre-registration). §2.7 is a
  re-reading of frozen outputs — no new estimator, no new run — and does not count as a look.
- p2's and p3's verdict documents are never edited. Both looks get reported, in order.
- p1's estimator is deliberately the weakest one measuring the construct: a positive result is
  strong, a negative one ambiguous, and no run may upgrade the negative branch.
- p2/p3 do not retract p1, and **neither does §2.7** — p1 uses raw shifts and no ratio.
- v0.1 stays on disk beside v0.2. The withdrawal is recorded, not erased.

## Retrieval route, traps, parked items
Unchanged; see git history of this file at `f9dad42` for the Kaggle signed-URL route, the
iframe/editor traps, the detached-HEAD trap, and the blocked `GetKernelOutputDataViewExternal`
replay. `deepseek_run`/`deepseek_check` above ~60 s time out at the bridge while the job runs on;
launch long jobs detached with `nohup` so they survive a desktop-app restart.

Parked, do not raise unprompted: x11 (reverse site arm), protein_liability / Atlas, CD38 Table 2,
cognate covariates, isotype re-runs, manuscript v6.3.
