# HANDOFF — updated 2026-12-23 (UTC), run 9

## State in one line
Paper 2 (`panel_transferability`) has p1/p2/p3 run, judged and frozen, five figures, **eight**
hostile referee passes, and `manuscript/draft_v0.9.md`, which acts on all eight. **p4 was run once
and its outputs were lost before they were frozen; no p4 number is in the paper.** v0.9 made one
structural change: **the self-audit apparatus is out of the manuscript** (below). Two decisions wait
on the user and nothing should be re-run until the first is taken.

## What run 9 did
1. Dispatched the eighth hostile pass in fresh context → `review/v0_8_referee_pass_20261222.md`
   (4 MAJOR, 2 blocking; 12 MINOR, 4 EDITORIAL, 6 NOTE). Both blocking findings were
   **independently re-derived before any prose changed** and both stood.
2. Wrote `manuscript/draft_v0.9.md`: MAJOR 1 fixed, the eight open sixth-pass MINOR findings
   cleared, MAJOR 2/3/4 resolved structurally.
3. Moved the apparatus to **`review/CHANGELOG_drafts.md`** (verbatim; nothing erased).
4. Opened the submission block for the first time → **`review/SUBMISSION_prep_20261223.md`**.

## The structural change, and why — read before "restoring" anything
`draft_v0.8.md` carried ~235 lines of status block and changelog, above the Abstract and below the
figure notes: a narrative of eight versions' withdrawn mechanisms and referee bookkeeping. In v0.9
that text is in `review/CHANGELOG_drafts.md`, **verbatim and unaltered**, and the manuscript opens
with a 17-line provenance note.

Two reasons. (a) No journal receives it; the paper could not be submitted with it in place.
(b) **It had become the paper's dominant source of defects.** Of round 8's four MAJOR findings,
*three* were defects in the apparatus and none was in the science: a false certification that eleven
findings were cleared when three were (MAJOR 2), a false claim about which version introduced the
seventh pass's findings (MAJOR 3), and two real §2.9 corrections logged nowhere (MAJOR 4). Rounds 6
and 7 lost findings the same way. Prose whose stated purpose is to certify its own correctness is
unrefereed prose with a built-in reason not to check it, and it was generating roughly one MAJOR per
round on its own. Drafts v0.1–v0.8 stay on disk; withdrawals are recorded, not erased.

**Do not move it back into the manuscript.** If a later pass finds the manuscript under-documented,
the fix is a pointer to `review/`, not a restored narrative.

## Round 8's one real science-side defect (MAJOR 1), for the record
§2.9 said p1's outputs "were frozen behind `258ecbe` at 05:01:45 UTC". `git ls-tree -r 258ecbe`
contains **zero** files under `results/`; that commit adds one file, the p1 verdict document. The
outputs were first committed in **`b383d65` at 05:44:08** ("p1: freeze v5's outputs and re-verify
them in-container"), and the inherited "frozen an hour and a half earlier" is **56 minutes** on the
correct anchor. The clause was pasted verbatim from `v0_7_referee_pass`'s EDITORIAL section —
**eighteen lines below this same changelog's own statement of the rule against exactly that.** The
referee's *finding* ("two hours later" is wrong) was correct; the referee's *sentence* was not. The
run-to-run gap of ~1 h 38 m, which is what §2.9 is evidencing, was and is correct. Fixed in v0.9;
§2.9 now agrees with the PROVENANCE note instead of contradicting it.

## Round 8 verified as CORRECT (re-derived, not taken on trust)
Every cell of the sign-count restatement (`r_mf_T` 0 neg / min +0.002187 both sets; `r_mf_S_B` 5 /
−0.137960 both; `r_mf_S_D` **6 on 107, 5 on the 106-primary** / −0.196076, the dropped negative being
exactly `AB_GGT1`, which is the only marker with `in_primary == 0` and the only one with fewer than
4 of 6 usable draws, on the ground `p3_amendment_01` pre-registered blind). v0.8's account of what
the sixth pass said, verbatim. §3.1's restored quotation of p2's verdict, character for character.
The PROVENANCE p3 row in every component. §2.9's emission-run identification, both kernel session
ids, both hashes, both byte counts. **§2.7 on its eighth full re-derivation, every term**, including
v0.8's one new arithmetic claim (3.077 and 2.184). No number in the prose failed to trace to
`results/` or `figure_values.json`. p4 containment complete (11 search terms, zero hits).

## Third frozen-document discrepancy, recorded not fixed
`review/p3_amendment_01_20261216.md` stamps its header "~07:3x UTC" while its commit is 06:44:30 and
its own text says v6 was still running; ~07:3x is when `draft_v0.1` was committed. Recorded in §5.3
and in `CHANGELOG_drafts.md`, alongside `PROVENANCE_p1_v5.md`'s HEAD label and its superseded
closing sentence. **The frozen documents are not edited.**

## THE USER'S 2026-12-23 ANSWER — both decisions are now taken; do not re-open either
The user was asked both decisions below, live, at the end of run 9. The answer: **submission is not
imminent**, a provisional citation of the companion study is acceptable in the working draft, and
the remaining choices were **delegated to the acting session's judgment**. Taken accordingly:

- **Companion study → DEFERRED with a flagged placeholder.** `references.bib` gained entry 22,
  `@unpublished{CompanionMS2026}`, with an **unfilled author field** (the author list is still
  undecided) and a note saying in terms that it is not citable in a submitted version. The draft
  carries the key in the abstract and §1.1 and says the same thing in §PROVENANCE and §REFERENCES.
  **The draft is internally consistent and still not submittable.** Routes (i) preprint paper 1,
  (ii) co-submit, (iii) make paper 2 self-contained remain the user's pick when submission
  approaches. **Do not treat the placeholder as a resolved citation, and do not fill the author
  field.**
- **p4 → reading (A).** Do not re-run. §5.9 stays qualitative. The transcript question re-opens, if
  at all, under a new pre-registration **p5**. The decisive point: Kaggle's container image is
  unpinned, so a re-execution diverging in the last digits would hand the project a **second
  observation of a deliberately single-look question**, unrecoverably, in exchange for artifacts
  the paper does not cite. If the user ever wants §5.9 quantitative, **the route is p5, not a p4
  re-run.** Nothing was run and nothing was written to `results/p4_*`, so this is reversible.
- **Journal target → no pick, and no formatting work.** Submission is not imminent; formatting is
  cheap only once. **Genome Biology Short Report** is recorded as a working assumption for planning
  only. Do not format against it.
- **Author list, affiliations, ORCIDs, corresponding author, funding, competing interests, AI
  disclosure → still USER-only and still outstanding.** Nothing was invented.

The original statement of both decisions is kept below, because the companion-study routes and the
p4 (A)/(B) reasoning are still the material a later run needs.

## THE TWO DECISIONS AS THEY WERE PUT TO THE USER — for reference, now answered above
**(1) p4 (unchanged from run 8).** Its rule: *"p4 gets one run. If a gate voids it, the fix is a new
pre-registration with its own number, not a quiet re-launch."* No gate voided the run — all three
passed, verdict `transcript_depth_site_effect_inconclusive` — but its artifacts are unrecoverable.
**(A)** an unrecoverable run is spent, §5.9 stays qualitative, the question re-opens only under a new
pre-registration **p5**; or **(B)** re-execute as a recorded *recovery re-execution* (script is
seeded and deterministic, verdict already on record in `c62969e`, so it cannot be outcome-shopped);
use **Save & Run All**, check against `e4fbe37b…` / `ee949eed…`, and report any `D_rna` difference as
a non-determinism finding rather than adopting it. Full account:
`review/p4_run_status_20261222.md`. **p4 is not on the submission critical path** — the paper reports
no p4 number either way.

**(2) The companion study — this one blocks submission entirely.** Paper 2's abstract rests on
paper 1's +0.313 site-swap gap, and paper 1 (`projects/cross_cohort_liability/`, `draft_v0.4.md`) is
**not submitted and not preprinted**, so the premise currently resolves to a manuscript no referee
can read. Routes (i) preprint paper 1 and cite by DOI — **recommended**; (ii) co-submit as a pair;
(iii) make paper 2 self-contained. Full reasoning, plus the journal-target assessment and everything
else submission needs, in **`review/SUBMISSION_prep_20261223.md`**.

## Next, in order
**Submission is not imminent (user, 2026-12-23), so the submission block is no longer the priority.**
The order is now:

1. **A ninth referee pass, aimed differently.** Eight passes have audited provenance and arithmetic
   and the arithmetic has held for eight rounds. Round 9 should read §§1–5 **as a journal referee
   would** — is the argument sufficient, what is the reader asked to accept on one cohort and one
   site pair, does §1.2's "what this paper adds" survive contact with `Li2025` and `LiuC2025` — not
   audit the changelog, which is no longer in the manuscript. Diminishing returns on the old aim are
   now visible: round 8 found one real defect and three bookkeeping defects. **Aim it at §§1–5 and
   at the new v0.9 edits** (the placeholder citation and the three notes about it, §2.9's corrected
   freeze commit, §5.3's third-discrepancy paragraph, the eight cleared sixth-pass MINORs, and the
   22-entry reference note) — the fixing version has introduced the next error eight times out of
   eight.
2. **Then, and only if the user raises it: submission mechanics.** The critical path is in
   `SUBMISSION_prep_20261223.md`. Author list, journal target and the companion-study route are all
   **USER** items; the Zenodo release tag, the abstract cut (**~1,041 words → 200–350**, a 3× to 15×
   cut) and moving §5's eleven limitations to a supplement are not, and can proceed once the target
   is confirmed. Do not start formatting before the target is picked.
3. **Nothing else is pending.** If a future run finds no referee pass worth running and the user has
   raised nothing, say so plainly rather than manufacturing work.

## Lesson worth keeping, now with eight data points
Rounds 1–3: errors interpreting frozen numbers. Round 4: a withdrawal not propagated. Round 5: a
number imported from a review document. Round 6: the referee's own suggested wording pasted in
unchecked. Round 7: the paragraph written to defend the manuscript *against* the referee. Round 8:
**the paragraph certifying that the previous round's findings were fixed** — eight of eleven were
open — plus a referee's *sentence* pasted in unchecked eighteen lines below the rule forbidding it.

**Rules earned, cumulative:**
- A number may enter the manuscript only from `results/` or `figure_values.json`. Referee documents
  are a source of findings, never of numbers.
- The same goes for a referee's *prose*. A suggested sentence is a finding to be re-derived, not a
  patch to be applied. Quote a frozen verdict whole, or mark the elision.
- A referee pass can be wrong. Re-derive its attacks too, in both directions.
- A paragraph rebutting a referee is itself unrefereed prose, and the most dangerous kind.
- **New this round: do not certify your own corrections in the manuscript.** A sentence of the form
  "everything pass N raised is cleared" is unverifiable at the point of writing and was false in
  three consecutive rounds. State what changed, item by item, in `review/`, where the next pass can
  check it against the findings — and keep self-audit out of the paper entirely.

## What is decided and must not be re-opened
- **No fourth look at these 107 markers on the depth question** (p3 pre-registration). §2.7 is
  algebra on frozen outputs and does not count as a look. p4 asks a different question.
- p2's and p3's verdict documents are never edited. Both looks get reported, in order.
- p1's estimator is deliberately the weakest one measuring the construct: a positive result is
  strong, a negative one ambiguous, and no run may upgrade the negative branch.
- p2/p3 do not retract p1, and neither does §2.7, and neither does p4.
- v0.1–v0.8 stay on disk beside v0.9. Withdrawals are recorded, not erased.
- Commit messages are not edited. `78fda90`'s is wrong about two README numbers and stands.
- **Frozen outputs are never edited to resolve a discrepancy.** All three self-description
  discrepancies are recorded in the draft and the changelog, not fixed in `results/` or `review/`.
- **Nothing is written to `results/p4_*`** and no `p4_verdict` document is written, unless the user
  chooses (B) and new files are frozen under a recorded recovery re-execution.
- v0_6 MAJOR 5 (a warrant for the partial's "expected" upward sign in §5.7) was examined and
  **deliberately not adopted**; the sentence is intentionally unsigned because nothing rests on the
  direction. Recorded as editorial, not as a rebuttal. Do not let a later pass "fix" it.
- **The self-audit apparatus stays out of the manuscript.**
- **p4 is settled as (A)** (user-delegated, run 9). Not to be re-run. A later run wanting the
  transcript question quantified writes a **p5** pre-registration and puts it to the user; it does
  not re-launch p4.
- **`CompanionMS2026` is a placeholder, not a citation.** Its author field stays unfilled until the
  user fixes the author list.

## Environment, traps, parked items
Kaggle Output tab → file → `get_app` gives a signed `storage.googleapis.com` URL; the rendered
notebook is an iframe at `kaggleusercontent.com/kf/<sessionId>/.../__results__.html`, findable in
`page.content()`. Hand either URL to **DeepSeek Harness** (`curl -sS -L -o <name> '<url>'` into
`/Users/douglaskwok/Documents/deepseek-harness`), then `device_stage_files` it in — the container's
egress proxy and the Mac's `device_bash` both cannot reach those hosts. Signed URLs expire in 3600 s.
**A Quick Save does not persist `/kaggle/working`; only Save & Run All (Commit) attaches output files
to a version** — this is how p4's outputs were lost (`review/p4_run_status_20261222.md`).
`browser.show()` returns false in a scheduled run; pages still work but may pause — reload rather
than trusting a first empty render. `deepseek_run`/`deepseek_check` above ~60 s time out at the
bridge while the job runs on; launch long jobs detached with `nohup`. **The working tree may arrive
detached at the fetched commit — check `git status -sb` before committing** (it did again this run;
`git checkout -B main origin/main` reattaches it). Parallel work goes to subagents in one message.
Still blocked, do not retry: replaying `GetKernelOutputDataViewExternal` from page script.

**The scheduled task** fired 2026-12-16 15:32 UTC, failed with `USAGE_LIMIT_REACHED`, was disabled at
15:54 and has since been re-enabled. Its state is the user's call; do not change it unprompted.

Parked, do not raise unprompted: x11 (reverse site arm), protein_liability / Atlas, CD38 Table 2,
cognate covariates, isotype re-runs, manuscript v6.3.
