# HANDOFF — updated 2026-12-23 (UTC)

## State in one line
Paper 2 (`panel_transferability`) has p1/p2/p3 run, judged and frozen, five figures, **six** hostile
referee passes, and `manuscript/draft_v0.7.md`, which acts on all six. **p4 was run once and its
outputs were lost before they were frozen; they are unrecoverable, and no p4 number is in the
paper.** One decision is waiting for the user (below) and nothing should be re-run until it is taken.
No blocking finding is outstanding against v0.7 — but that sentence was written about v0.4, v0.5 and
v0.6 too and was false within the hour all three times, so read it as "nothing is known to be
outstanding".

## READ THIS BEFORE TOUCHING KAGGLE
A **Quick Save does not persist `/kaggle/working`. Only Save & Run All (Commit) attaches output files
to a version.** p4's "Version 7" was a 10.5 s / 0 B `nbconvert` render, not the p4 execution; p4 ran
in an interactive session that is now Cancelled, and `/kaggle/working` went with it. Any future
single-run experiment must either commit the notebook or retrieve its outputs *before* the session
ends. Full account with surviving evidence and hashes: **`review/p4_run_status_20261222.md`**.

## What happened on 2026-12-22 → 23, in seven runs
1. **21:17 UTC** — hostile pass on v0.1 → `v0_1_referee_pass_20261222.md`. Four figures.
2. **~21:5x** — `draft_v0.2.md`: depth attribution withdrawn; asserted a mechanism — **wrong**.
3. **~22:0x** — `draft_v0.3.md`: located the fall in `t2`, concluded over-correction — **wrong**.
4. **~17:3x–18:3x** — third pass + fig5 + p4 audit → `draft_v0.4.md`, which **withdraws** the
   mechanism instead of supplying a fourth.
5. **~18:4x–23:5x** — fourth pass → `draft_v0.5.md`; p4 launched and run; outputs **not** retrieved.
6. **~00:4x–01:3x** — p4 freeze attempted and abandoned (outputs gone); run record preserved; fifth
   pass → `draft_v0.6.md`.
7. **~20:3x–21:1x (this run)** — sixth pass → `review/v0_6_referee_pass_20261222.md` → **`draft_v0.7.md`**.

## The sixth pass: v0.6 broke three things, two of them by pasting the fifth referee's own wording
`review/v0_6_referee_pass_20261222.md` (5 MAJOR — 4 blocking — 11 MINOR, 4 EDITORIAL, 8 NOTE; fresh
context). It re-derived §2.7 in full from the frozen TSVs and **every term reproduced**; confirmed
**p4 containment is complete** (grepped `D_rna`, the three effect sizes, the verdict string and the
lost files' hashes — nothing); confirmed §2.9's SHA-256s and byte counts match the files on disk and
the PROVENANCE commit times are right; and confirmed v0.5's three blocking findings are substantively
fixed. v0.7 acts on three blocking findings plus one residue:

- **§3.1 item 2 had inverted p2's verdict and attributed the inversion to it.** Draft: "a large part
  of the re-ranking is demonstrably **not** ADT capture depth". `p2_verdict_20261216.md`: "capture
  depth is **a large part** of the cross-site re-ranking and is demonstrably not all of it." Subject
  and predicate exchanged in the paper's favour, and the trailing clause contradicted itself. Now
  quoted as written and labelled as that document's qualitative reading of a primary whose verdict
  component is `inconclusive`, so it does not become the quantification item 3 and §3.2 withhold.
- **The untraceable 106-marker partial, deleted from §2.4 in v0.6, had been reprinted four digits and
  all in v0.6's own changelog** — right after the line-3 guarantee that every number traces to a
  recorded run. Deleted; the withdrawal is recorded by description.
- **§2.6 had acquired a clause making ceiling normalisation a precondition for reading the shift as
  "a property of the cells"** — qualifying p1, the headline, from inside a depth section, against
  §2.2, §3.2 and §4.2 ("never substituted into the §2.2 primary"). Scoped to the *biological* reading,
  which is all the cited §5.11 supports.
- **Residue:** v0.6's changelog called §2.7's within-site withdrawal "restated on the forced-sign
  ground". It was not and could not be — forced-sign carries the across-site correlations; the
  within-site row is a residual, withdrawn as an identity. Changelog now names the actual ground.

### Two findings examined and NOT acted on — do not let a later pass "fix" these
Recorded in v0.7's changelog so this is not re-litigated:
- **The pass's MAJOR 3 numeric attack was wrong.** It read §2.7's forced-sign ground as resting on
  `r_MF(S_D)` and concluded the sign is forced on "101 of 106". The ground is **`r_MF(T)`**.
  Re-derived in this run from `results/p1_model_free_S.tsv`: `r_MF(T)` is positive on **all 107**
  markers, **min +0.002187, zero negatives** — §2.7's claim stands as printed, and §2.7 already
  discloses that `r_MF(S_B)` is negative on 5. The pass had taken the count 5 from `r_MF(S_B)` and
  the minimum −0.196076 from `r_MF(S_D)`. (For the record: `r_MF(S_B)` neg on 5 of 107, min
  −0.137960; `r_MF(S_D)` neg on 6 of 107, min −0.196076.) `ceiling_S_D`'s absence from the frozen
  tables, also raised, is already disclosed in §2.7, §4.3 and the figure script.
- **MAJOR 5 on §5.7 asked for a warrant §5.7 already gives.** It names the mechanism (error shared
  between covariate and correland) and says in the same sentence that the direction "is not
  established" and that the paper "offers no demonstration of its sign". No change warranted.

## THE DECISION WAITING FOR THE USER — do not pre-empt it
p4's rule: *"p4 gets one run. If a gate voids it, the fix is a new pre-registration with its own
number, not a quiet re-launch."* **No gate voided this run** — all three passed, verdict
`transcript_depth_site_effect_inconclusive`. The rule addresses void runs, not a successful run whose
artifacts were lost. Two readings, in full in `p4_run_status_20261222.md`:

- **(A) Do not re-run.** An unrecoverable run is spent; the question re-opens, if at all, under a new
  pre-registration **p5**. §5.9 stays qualitative. Letter of the rule; status quo in v0.6 and v0.7.
- **(B) Re-execute p4 to recover the artifacts.** Script is fully seeded and deterministic and the
  verdict is already on record in commit `c62969e`, so it cannot be outcome-shopped; a re-run is a
  reproduction, not a second look. If taken: record it openly as a recovery re-execution, use **Save
  & Run All**, check recovered files against `e4fbe37b…` / `ee949eed…`. If `D_rna` differs at all,
  that is a non-determinism finding to report, not to adopt quietly.

**Nothing re-runs until the user picks.** The container cannot reach the cohort; this is Kaggle, CPU.

## Next, in order
1. **The user's decision on p4 (A or B).** Everything about §5.9 waits on it.
2. **A seventh referee pass on v0.7.** Aim it at what v0.7 changed by hand: §3.1 item 2's new
   verdict quotation and its "`inconclusive`" framing, §2.6's rescoped clause and the two sentences
   that now follow it, the three updated pass-counts (§intro, §2.7's p1 bullet, §5.12's independence
   paragraph), and **the v0.7 changelog, which is new prose describing deletions and which also
   argues that two referee findings were wrong** — that argument is itself unrefereed and is the
   single most likely place for this round's new error. Six for six on "the fixing version
   introduces the next error".
3. **Submission mechanics**: author list, journal target, formatting, a real citation for the
   companion study. Still the largest remaining block and still not started.

## Lesson worth keeping, now with six data points
Rounds 1–3: errors in the *interpretation* of frozen numbers. Round 4: failure to *propagate* a
withdrawal. Round 5: a number imported from a **review document**. Round 6: **the referee's own
suggested wording pasted into the manuscript without being checked** — twice, and one of those
inverted a frozen verdict. Every one was found by a fresh-context adversarial reader, never by the
session that wrote the prose.

**Rule earned last round:** a number may enter the manuscript only from `results/` or
`figure_values.json`. Referee documents are a source of findings, never of numbers.
**Rule earned this round:** the same now goes for a referee's *prose*. A suggested sentence is a
finding to be re-derived, not a patch to be applied. Check any quotation of a frozen verdict against
the verdict document before adopting it, whoever drafted it.
**Also earned:** a referee pass can be wrong on the numbers. Re-derive its attacks too — two of this
round's findings dissolved on re-derivation, and acting on MAJOR 3 would have corrupted a correct
passage. The acting session must re-derive in both directions.

## What is decided and must not be re-opened
- **No fourth look at these 107 markers on the depth question** (p3 pre-registration). §2.7 is
  algebra on frozen outputs and does not count as a look. p4 asks a different question.
- p2's and p3's verdict documents are never edited. Both looks get reported, in order.
- p1's estimator is deliberately the weakest one measuring the construct: a positive result is
  strong, a negative one ambiguous, and no run may upgrade the negative branch.
- p2/p3 do not retract p1, and neither does §2.7, and neither does p4.
- v0.1–v0.6 stay on disk beside v0.7. Withdrawals are recorded, not erased.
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
jobs detached with `nohup`. **The working tree may arrive detached at the fetched commit — check
`git status -sb` before committing.** Still blocked, do not retry: replaying
`GetKernelOutputDataViewExternal` from page script (auto mode refuses it).

**The scheduled task** fired 2026-12-16 15:32 UTC, failed with `USAGE_LIMIT_REACHED`, was disabled at
15:54 and has since been re-enabled. Its state is the user's call; do not change it unprompted.
Work that can run in parallel should be dispatched to subagents in one message.

Parked, do not raise unprompted: x11 (reverse site arm), protein_liability / Atlas, CD38 Table 2,
cognate covariates, isotype re-runs, manuscript v6.3.
