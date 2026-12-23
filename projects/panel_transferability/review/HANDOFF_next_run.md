# HANDOFF — updated 2026-12-23 (UTC)

## State in one line
Paper 2 (`panel_transferability`) has p1/p2/p3 run, judged and frozen, five figures, **five**
hostile referee passes, and `manuscript/draft_v0.6.md`, which acts on all five. **p4 was run once
and its outputs were lost before they were frozen; they are unrecoverable, and no p4 number is in
the paper.** One decision is waiting for the user (below) and nothing should be re-run until it is
taken. No blocking finding is outstanding against v0.6 — but that sentence was written about v0.4
and v0.5 too and was false within the hour both times, so read it as "nothing is known to be
outstanding".

## READ THIS BEFORE TOUCHING KAGGLE
The previous run believed p4's outputs were "persisted as notebook Version 7 (Quick Save)". **They
were not.** Checked directly: Version 7 ran **10.5 s** and produced **0 B** — it is an `nbconvert`
render, not the p4 execution. p4 ran in an **interactive session**, which is now **Cancelled**;
`/kaggle/working` went with it. **A Quick Save does not persist `/kaggle/working`. Only Save & Run
All (Commit) attaches output files to a version.** Any future single-run experiment must either
commit the notebook or retrieve its outputs *before* the session ends. Full account, with the
surviving evidence and its hashes: **`review/p4_run_status_20261222.md`**.

## What happened on 2026-12-22 → 23, in six runs
1. **21:17 UTC** — hostile pass on v0.1 → `review/v0_1_referee_pass_20261222.md`. Four figures.
2. **~21:5x** — `draft_v0.2.md`: depth attribution withdrawn; asserted a mechanism — **wrong**.
3. **~22:0x** — `draft_v0.3.md`: located the fall in `t2`, concluded over-correction — **wrong**.
4. **~17:3x–18:3x** — third pass + fig5 + p4 audit → `draft_v0.4.md`, which **withdraws** the
   mechanism instead of supplying a fourth.
5. **~18:4x–23:5x** — fourth pass → `draft_v0.5.md`; p4 launched and run; outputs **not** retrieved.
6. **~00:4x–01:3x (this run)** — p4 freeze **attempted and abandoned** (outputs gone); run record
   recovered and preserved; fifth pass → `review/v0_5_referee_pass_20261222.md` → `draft_v0.6.md`.

## The fifth pass: v0.5's propagation was right; the two things v0.5 *added* were not
`review/v0_5_referee_pass_20261222.md` (5 MAJOR — 3 blocking — 11 MINOR, 4 EDITORIAL, 7 NOTE; fresh
context). It confirmed what the fourth pass asked for: **§2.5's null bullet, §5.5 and §1.2 item 4
were correctly rewritten, the withdrawal was propagated and NOT over-propagated, and §2.7 survives a
fifth independent re-derivation.** p1 is untouched and has now survived five passes unchanged.

The three blocking findings were all in v0.5's **additions**, and v0.6 acts on all three:

- **The "upper bound" label reached every quotation of +0.5024 and none of the inferences.** §2.4
  still rested half the exclusion of `reranking_is_capture_depth` on the partial's **lower** bound
  (+0.312) — the one direction an upward displacement voids — while asserting three times that the
  exclusion was untouched. v0.6: the exclusion is carried by the pre-registered **primary (+0.181)
  on its own**, with p3's +0.215 beside it; no conclusion rests on the partial's lower limit.
- **§2.4 had acquired `+0.5255`, traceable to no recorded run.** It existed only as a scratch
  computation inside `v0_4_referee_pass_20261222.md` MAJOR 4(ii). It contradicted the draft's own
  traceability guarantee, p2's pre-registration ("it uses **all 107 markers**") and §2.8's "run once,
  and frozen". The pooling-order explanation given for it was also a category error — **the partial
  forms no ratio and has no pooling order**, so the +0.023 was a single-marker leverage effect sold
  as reassurance. **Deleted**; the set mismatch is now disclosed as unquantified. This was a breach
  of the single-run discipline and is recorded as one.
- **§5.7 signed the partial's bias as "known — upward"** on an independence assumption this ceiling
  violates (the ceiling is a split-half of the **same** ADT counts that enter `r_MF`), with no
  evidence in the paper, and against `p2_verdict_20261216.md`, which concludes the opposite about
  the same statistic and was not cited. v0.6 states the direction as **expected but unproven** and
  cites the verdict it disagrees with.

Two non-blocking fixes also in: §2.7's within-site withdrawal now runs on the **forced-sign** ground
instead of "it is the same residual each time" (which the spread printed beside it refutes — ρ(`t2`,
within transfer) = −0.4817/−0.4813/−0.4900); and §3.1 item 2 no longer claims the converse its own
preceding sentence disowns. All 11 MINORs are addressed, including three that had been reported
three passes running (marker-set labels in §2.6 and the abstract, and the truncated p2 prereg quote).

## THE DECISION WAITING FOR THE USER — do not pre-empt it
p4's rule: *"p4 gets one run. If a gate voids it, the fix is a new pre-registration with its own
number, not a quiet re-launch."* **No gate voided this run** — all three passed and the verdict was
`transcript_depth_site_effect_inconclusive`. The rule addresses void runs, not a successful run whose
artifacts were lost. Two readings, set out in full in `p4_run_status_20261222.md`:

- **(A) Do not re-run.** An unrecoverable run is spent; the question re-opens, if at all, under a new
  pre-registration **p5**. §5.9 stays qualitative. This is the letter of the rule and is the status
  quo in v0.6.
- **(B) Re-execute p4 to recover the artifacts.** The script is fully seeded and deterministic and
  the verdict is already on record in commit `c62969e`, so it cannot be outcome-shopped; a re-run is
  a reproduction, not a second look. If taken: record it openly as a recovery re-execution, use
  **Save & Run All**, and check the recovered files against `e4fbe37b…` / `ee949eed…`. If `D_rna`
  differs at all, that is a non-determinism finding to report, not to adopt quietly.

**Nothing re-runs until the user picks.** The container cannot reach the cohort; this is Kaggle, CPU.

## Next, in order
1. **The user's decision on p4 (A or B).** Everything about §5.9 waits on it.
2. **A sixth referee pass on v0.6.** Aim it at what v0.6 changed by hand — §2.4's verdict paragraph,
   §5.7, §5.8, §2.7's within-site row, §3.1 items 2 and 3, and the abstract's new marker-set labels.
   **Every version so far has introduced a new error while fixing the previous one's, v0.5 included,
   and v0.6 changed roughly fifteen passages by hand.** Also check the v0.6 changelog paragraph
   itself, which is new prose describing deletions.
3. **Submission mechanics**: author list, journal target, formatting, a real citation for the
   companion study. Still the largest remaining block and still not started.

## Lesson worth keeping, now with five data points
Rounds 1–3: errors in the *interpretation* of frozen numbers. Round 4: failure to *propagate* a
withdrawal. Round 5: a number imported from a **review document** into the manuscript, and a bias
signed on an assumption the data violate. Every one was found by a fresh-context adversarial reader,
never by the session that wrote the prose. The working control holds and should not be relaxed:
referee pass as a separate agent against the frozen outputs, **and** the acting session re-deriving
the load-bearing findings itself before touching prose. New rule earned this round: **a number may
enter the manuscript only from `results/`. Referee documents are not a source of numbers** — they
are a source of findings.

## What is decided and must not be re-opened
- **No fourth look at these 107 markers on the depth question** (p3 pre-registration). §2.7 is
  algebra on frozen outputs and does not count as a look. p4 asks a different question.
- p2's and p3's verdict documents are never edited. Both looks get reported, in order.
- p1's estimator is deliberately the weakest one measuring the construct: a positive result is
  strong, a negative one ambiguous, and no run may upgrade the negative branch.
- p2/p3 do not retract p1, and neither does §2.7, and neither does p4.
- v0.1–v0.5 stay on disk beside v0.6. Withdrawals are recorded, not erased.
- Commit messages are not edited. `78fda90`'s is wrong about two README numbers and stands.
- **Frozen outputs are never edited to resolve a discrepancy.** The `PROVENANCE_p1_v5.md` commit-id
  error is recorded in the draft, not fixed in `results/`.
- **Nothing is written to `results/p4_*`** and no `p4_verdict` document is written, unless and until
  a run produces files matching `e4fbe37b…` / `ee949eed…`, or the user chooses (B) and new files are
  frozen under a recorded recovery re-execution.

## Retrieval route, traps, parked items
Kaggle Output tab → file → `get_app` gives a signed `storage.googleapis.com` URL; the rendered
notebook is an iframe at `kaggleusercontent.com/kf/<sessionId>/.../__results__.html`, findable in
`page.content()`. Hand either URL to **DeepSeek Harness** (`curl -sS -L -o <name> '<url>'` into
`/Users/douglaskwok/Documents/deepseek-harness`), then `device_stage_files` it in — the container's
egress proxy and the Mac's `device_bash` both cannot reach those hosts. Signed URLs expire in 3600 s.
`browser.show()` returns false in a scheduled run (no desktop chat open); pages still work, but the
pane warns they may pause — reload and re-read rather than trusting a first empty render.
`deepseek_run`/`deepseek_check` above ~60 s time out at the bridge while the job runs on; launch long
jobs detached with `nohup`. **The working tree arrives detached at the fetched commit — check
`git status -sb` before committing.** Still blocked, do not retry: replaying
`GetKernelOutputDataViewExternal` from page script (auto mode refuses it).

**The scheduled task** fired 2026-12-16 15:32 UTC, failed with `USAGE_LIMIT_REACHED`, was disabled at
15:54 and has since been re-enabled. Its state is the user's call; do not change it unprompted.
Work that can run in parallel should be dispatched to subagents in one message.

Parked, do not raise unprompted: x11 (reverse site arm), protein_liability / Atlas, CD38 Table 2,
cognate covariates, isotype re-runs, manuscript v6.3.
