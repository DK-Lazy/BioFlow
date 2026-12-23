# HANDOFF — updated 2026-12-23 (UTC)

## State in one line
Paper 2 (`panel_transferability`) has p1/p2/p3 run, judged and frozen, five figures, **seven**
hostile referee passes, and `manuscript/draft_v0.8.md`, which acts on all seven. **p4 was run once
and its outputs were lost before they were frozen; they are unrecoverable, and no p4 number is in
the paper.** One decision is still waiting for the user (below) and nothing should be re-run until
it is taken. No blocking finding is outstanding against v0.8 — but that sentence was written about
v0.4, v0.5, v0.6 and v0.7 too and was false within the hour all four times, so read it as "nothing
is known to be outstanding".

## READ THIS BEFORE TOUCHING KAGGLE
A **Quick Save does not persist `/kaggle/working`. Only Save & Run All (Commit) attaches output
files to a version.** p4's "Version 7" was a 10.5 s / 0 B `nbconvert` render, not the p4 execution;
p4 ran in an interactive session that is now Cancelled, and `/kaggle/working` went with it. Any
future single-run experiment must either commit the notebook or retrieve its outputs *before* the
session ends. Full account with surviving evidence and hashes:
**`review/p4_run_status_20261222.md`**.

## What happened on 2026-12-22 → 23, in eight runs
1. **21:17 UTC** — hostile pass on v0.1 → `v0_1_referee_pass_20261222.md`. Four figures.
2. **~21:5x** — `draft_v0.2.md`: depth attribution withdrawn; asserted a mechanism — **wrong**.
3. **~22:0x** — `draft_v0.3.md`: located the fall in `t2`, concluded over-correction — **wrong**.
4. **~17:3x–18:3x** — third pass + fig5 + p4 audit → `draft_v0.4.md`, which **withdraws** the
   mechanism instead of supplying a fourth.
5. **~18:4x–23:5x** — fourth pass → `draft_v0.5.md`; p4 launched and run; outputs **not** retrieved.
6. **~00:4x–01:3x** — p4 freeze attempted and abandoned (outputs gone); run record preserved; fifth
   pass → `draft_v0.6.md`.
7. **~20:3x–21:1x** — sixth pass → `draft_v0.7.md`.
8. **~21:3x–22:4x (this run)** — seventh pass → `review/v0_7_referee_pass_20261222.md` →
   **`draft_v0.8.md`**.

## The seventh pass: v0.7's own rebuttal paragraph was the defect
`review/v0_7_referee_pass_20261222.md` (3 MAJOR — 2 blocking — 8 MINOR, 4 EDITORIAL, 6 NOTE; fresh
context). It re-derived §2.7 in full for the seventh time and **every term reproduced**; re-confirmed
**p4 containment is complete** and §2.9's hashes, byte counts and compute inventory. Both blocking
findings and the non-blocking MAJOR were **independently re-derived by the acting session from the
frozen TSVs before any prose was changed**, and all three stood. v0.8 acts on all three plus every
surviving MINOR and EDITORIAL:

- **MAJOR 1 (headline) — v0.7's changelog rebuttal of the sixth pass accused that pass of an error
  it did not make.** v0.7 wrote that the pass "read §2.7's forced-sign ground as resting on
  `r_MF(S_D)`" and that "the pass's count of 5 was `r_MF(S_B)`'s and its minimum was `r_MF(S_D)`'s".
  Both false. `v0_6_referee_pass` states the across-site ground correctly as `r_MF(T) > 0` on 106 of
  106, min +0.002187 — identical to §2.7 — and applies "101 of 106" to the *within-site* analogue,
  which does rest on `r_MF(S_D)`. Re-derived this run from `results/p1_model_free_S.tsv`:

  | column | 107 markers | 106-marker primary (`AB_GGT1` excluded) |
  |---|---|---|
  | `r_mf_T` | 0 neg, min +0.002187 (`AB_LAG3`) | 0 neg, min +0.002187 |
  | `r_mf_S_B` | 5 neg, min −0.137960 | 5 neg, min −0.137960 |
  | `r_mf_S_D` | 6 neg, min −0.196076 | **5 neg, min −0.196076** |

  Both of the sixth pass's figures are `r_mf_S_D`'s own and both are correct; `r_mf_S_B` also being
  negative on 5 is a coincidence of this panel. v0.7 re-derived the referee's *numbers* and not the
  referee's *sentences*. Accusation withdrawn; the paragraph now records what the pass said, with
  every figure derived from `results/`.
- **MAJOR 2 — §3.1 item 2 quoted p2's verdict with the clause withholding quantification cut off,
  no ellipsis, while the changelog certified it "quoted as written".** The verdict ends
  "…demonstrably not all of it, **and this run cannot say how much of the remainder is real**".
  Restored in full; "license" replaced with "establish" + attribution to the verdict document.
- **MAJOR 3 (not blocking) — the PROVENANCE table's p3 row named a commit the emission run did not
  clone.** Emission cloned `b544c8b` (06:40:21), ran 5 m 16 s; `003deae` is 06:44:30, ~4 min into
  it, and is the *analysis* run's HEAD. §4.6 and §5.3 already said this correctly. Cell now carries
  both commits and the timing.
- Also cleared: all 8 MINOR and 4 EDITORIAL, including four findings on their **fourth or fifth**
  consecutive pass (unlabelled 107/106 ceiling-shift means, the variance ratio printed outside its
  own range, the ellipsis where nothing was elided, the status block still headed v0.5), plus the
  blocking-count and mechanism mis-statement, three mis-cited cross-references, §2.6's necessity
  claim cited to a §5.11 that asserts only insufficiency, and §2.9's "two hours later"
  (1 h 38 m on the commit clock). NOTE 4's clause was taken: §2.9's "second CPU run" is named as
  p3's emission run, and `PROVENANCE_p1_v5.md`'s superseded closing sentence is recorded in the
  draft, **not** edited in `results/`.

### One finding examined and not adopted — do not let a later pass "fix" it
v0_6 MAJOR 5 asked §5.7 for a warrant for the partial's "expected" upward direction. §5.7 names the
mechanism by which independence fails but no ground for the *sign*, and says so. The pass offered a
ground from already-frozen quantities (§1 Q2). **The sentence is left unsigned because nothing in
the paper rests on the direction; the decline is recorded as editorial, not as a rebuttal.** v0.7
had recorded it as a rebuttal, which was MINOR 4.

## THE DECISION WAITING FOR THE USER — do not pre-empt it
p4's rule: *"p4 gets one run. If a gate voids it, the fix is a new pre-registration with its own
number, not a quiet re-launch."* **No gate voided this run** — all three passed, verdict
`transcript_depth_site_effect_inconclusive`. The rule addresses void runs, not a successful run
whose artifacts were lost. Two readings, in full in `p4_run_status_20261222.md`:

- **(A) Do not re-run.** An unrecoverable run is spent; the question re-opens, if at all, under a new
  pre-registration **p5**. §5.9 stays qualitative. Letter of the rule; status quo in v0.6–v0.8.
- **(B) Re-execute p4 to recover the artifacts.** Script is fully seeded and deterministic and the
  verdict is already on record in commit `c62969e`, so it cannot be outcome-shopped; a re-run is a
  reproduction, not a second look. If taken: record it openly as a recovery re-execution, use **Save
  & Run All**, check recovered files against `e4fbe37b…` / `ee949eed…`. If `D_rna` differs at all,
  that is a non-determinism finding to report, not to adopt quietly.

**Nothing re-runs until the user picks.** The container cannot reach the cohort; this is Kaggle, CPU.

## Next, in order
1. **The user's decision on p4 (A or B).** Everything about §5.9 waits on it.
2. **An eighth referee pass on v0.8.** Aim it at what v0.8 changed by hand: the **rewritten rebuttal
   paragraph** (which is a rebuttal of a rebuttal and therefore the same trap one level deeper — it
   now prints a 2×3 table of sign counts, every cell of which must be re-derived), §3.1 item 2's
   restored quotation and its new "establish" verb, the **new v0.8 changelog**, the PROVENANCE p3
   cell, §2.9's new "that second run was p3's emission run" clause, and §2.6's "and §5.11 is why
   removing it would still not be enough". Seven for seven on "the fixing version introduces the
   next error".
3. **Submission mechanics**: author list, journal target, formatting, a real citation for the
   companion study. Still the largest remaining block and **still not started** — this is now the
   only item that is not a referee loop, and the loop has converged to one MAJOR per round in prose
   nobody but the referee reads. Consider whether round eight is worth more than starting §3.

## Lesson worth keeping, now with seven data points
Rounds 1–3: errors in the *interpretation* of frozen numbers. Round 4: failure to *propagate* a
withdrawal. Round 5: a number imported from a **review document**. Round 6: the referee's own
suggested wording pasted in unchecked — twice, one inverting a frozen verdict. Round 7: **the
paragraph written to defend the manuscript against the referee** — an accusation of an error the
referee had not made, printed in the one paragraph whose stated purpose was to stop the next reader
checking it. Every one was found by a fresh-context adversarial reader, never by the session that
wrote the prose.

**Rules earned, cumulative:**
- A number may enter the manuscript only from `results/` or `figure_values.json`. Referee documents
  are a source of findings, never of numbers.
- The same goes for a referee's *prose*. A suggested sentence is a finding to be re-derived, not a
  patch to be applied. Check any quotation of a frozen verdict against the verdict document before
  adopting it, whoever drafted it — and quote it **whole**, or mark the elision.
- A referee pass can be wrong. Re-derive its attacks too. The acting session must re-derive in both
  directions.
- **New this round: a paragraph rebutting a referee is itself unrefereed prose, and the most
  dangerous kind, because its purpose is to stop the next reader from checking it. Any rebuttal must
  quote the finding it rebuts and re-derive it in both directions before it is printed.**

## What is decided and must not be re-opened
- **No fourth look at these 107 markers on the depth question** (p3 pre-registration). §2.7 is
  algebra on frozen outputs and does not count as a look. p4 asks a different question.
- p2's and p3's verdict documents are never edited. Both looks get reported, in order.
- p1's estimator is deliberately the weakest one measuring the construct: a positive result is
  strong, a negative one ambiguous, and no run may upgrade the negative branch.
- p2/p3 do not retract p1, and neither does §2.7, and neither does p4.
- v0.1–v0.7 stay on disk beside v0.8. Withdrawals are recorded, not erased.
- Commit messages are not edited. `78fda90`'s is wrong about two README numbers and stands.
- **Frozen outputs are never edited to resolve a discrepancy.** Both the `PROVENANCE_p1_v5.md`
  commit-id error and its superseded "that re-run has not been done" are recorded in the draft, not
  fixed in `results/`.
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
jobs detached with `nohup`. **The working tree may arrive detached at the fetched commit — check
`git status -sb` before committing** (it did again this run). Still blocked, do not retry: replaying
`GetKernelOutputDataViewExternal` from page script (auto mode refuses it). Also refused this run:
`git reset --hard origin/main` (auto mode, destructive) — `git fetch` plus a status check does the
job and is not refused.

**The scheduled task** fired 2026-12-16 15:32 UTC, failed with `USAGE_LIMIT_REACHED`, was disabled at
15:54 and has since been re-enabled. Its state is the user's call; do not change it unprompted.
Work that can run in parallel should be dispatched to subagents in one message.

Parked, do not raise unprompted: x11 (reverse site arm), protein_liability / Atlas, CD38 Table 2,
cognate covariates, isotype re-runs, manuscript v6.3.
