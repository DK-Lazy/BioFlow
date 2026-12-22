# HANDOFF — updated 2026-12-22 ~18:3x UTC

## State in one line
Paper 2 (`panel_transferability`) has p1/p2/p3 run, judged and frozen, **five** figures, **three**
hostile referee passes, and `manuscript/draft_v0.4.md`, which acts on all three. p4 is
pre-registered, audited line by line and **amended twice pre-launch** — it is launch-ready and
**not yet run**. No blocking finding is outstanding against v0.4.

## What happened on 2026-12-22, in four runs
1. **21:17 UTC** — hostile pass on v0.1 → `review/v0_1_referee_pass_20261222.md`. Four figures drawn.
2. **~21:5x** — `draft_v0.2.md`: v0.1's depth attribution withdrawn; asserted a mechanism (the ratio
   operator re-weights markers irrespective of contrast) which was **wrong**.
3. **~22:0x** — second pass → `draft_v0.3.md`: located the fall in the between-set
   ceiling-difference term `t2`, concluded the operator **over-corrects** and that the normalised
   primary is a **lower bound**. Also **wrong**.
4. **~17:3x–18:3x (this run)** — third pass + fig5 + p4 audit + p4 fixes, four subagents in
   parallel, then `draft_v0.4.md`.

## The third pass, and why v0.4 stops replacing the mechanism
`review/v0_3_referee_pass_20261222.md` (437 lines, fresh context): 6 MAJOR, 7 MINOR, 4 NOTE. Its
arithmetic verdict is that §2.7's *arithmetic* is again exact and its *inference* is again wrong, in
the same shape, for the third consecutive version. **I re-derived its two load-bearing findings
myself, from the frozen tables, before changing any prose:**

- **The split is not unique.** It is a one-parameter family in the shared denominator `d` of `t1`.
  Three choices, all exact (identity error 5.6e-17), all with the **same sum**:

  | `d` | across `t1` alone | across `t2` alone | within `t1` alone |
  |---|---|---|---|
  | `c_B` (v0.3's) | +0.7757 | **−0.7001** | +0.0733 |
  | `c_T` | +0.7491 | **−0.5273** | +0.0963 |
  | `(c_B+c_T)/2` | +0.7681 | **−0.6309** | +0.0837 |
  | spread | 0.0266 | **0.1728** | 0.0230 |

  Sums are invariant: across +0.3920, within −0.2159, every split. Spearman(`t1`,`t2`) = −0.8118,
  var 0.0448 / 0.0318 against var(sum) **0.0146** — a near-cancelling pair, not two pieces.
  "The entire fall is `t2`" is a statement about bookkeeping.
- **The two correlations supporting "over-corrects" are algebraically forced.** `r_T` > 0 on all 106
  markers (min **+0.002187**), so sign(`t2`) = −sign(`c_T`−`c_B`) on **106 of 106** by algebra.
  ρ(`t2`, ceiling shift) = −0.8013 is a sign identity; ρ(`t2`, transfer shift) = −0.7001 is the
  paper's own frozen ρ(ceiling shift, transfer shift) = **+0.6812** sign-flipped, and replacing
  `r_T` by its panel mean still gives **−0.6293**. An exactly correct depth removal shows both signs.
- **The within-site row is an accounting identity.** `t2w` is back-solved as
  `d_norm_within − t1w` (no frozen `ceiling_S_D` exists), so `t1w+t2w ≡ d_norm_within` to 9.5e-18;
  its stability across `d` (spread 0.0087) is mechanical, not evidential.

**v0.4 withdraws the mechanism instead of supplying a fourth.** Withdrawn: "over-corrects", "lower
bound", and the explanation of the negative within-site null (which now stands as an unexplained
observation). The fall is reported as real, frozen and **uninterpretable as a depth measurement, in
either direction**. One claim is *added* and it strengthens the paper: §2.4's **partial** Spearman
(+0.5024, CI [+0.3119, +0.6614], on 107 markers) is a pre-registered, frozen, **ratio-free** depth
removal that none of §2.7 bears on — v0.3 wrongly listed it both among the affected quantities
(§5.8) and among the moves that could not help (§2.8). Both corrected.
**p1 is untouched and has now survived three passes unchanged.**

## p4 is launch-ready. Three amendments' worth of work went in; read them before you run it.
`steps/p4_transcript_ceiling.py` + `review/p4_prereg_transcript_ceiling_20261222.md`, plus
`p4_amendment_01` (the ADT-shift flag deleted, so the single-run rule is unimpeachable) and
`p4_amendment_02` (five pre-launch fixes). All amendments were made while **no p4 number existed
anywhere**, so the pre-registration is still blind. What 02 fixed, all unfixable after a run:
- a gate-voided run used to still write a `# PRIMARY` line and a `primary` block — the prereg says a
  voided run has **no primary**. Now `primary: null`, no header line, `PRIMARY none` in the log.
- `ci_unreliable` used a 5% threshold where the prereg says **non-zero**.
- the prereg **falsely claimed p4 scores p1's cells**. `Generator.binomial` consumption is
  value-dependent, so only `S_B` reproduces p1's subsample; `S_D` and `T` diverge (verified: 53/500
  and 45/500 overlap). Wording corrected; the primary is unaffected because all three sets are drawn
  inside p4 at the same floor from the same donors.
- the non-positive split-half count included marker-draws that were correctly discarded (988 → 976).
- `M == 107` and `K == 10` are now asserted, not read.

**Launch it**: Kaggle, CPU, minutes. The script takes input paths as arguments; the container cannot
reach the cohort. Verified end-to-end on a 107-marker synthetic fixture, bit-for-bit reproducible,
both voiding gates exercised. **Do not** correlate `c_rna_shift_site` against `d_site_totalvi` or
`d_mf_site` — that is the forbidden fourth look on these 107 markers, whatever any future reasoning.

## Next, in order
1. **Run p4** on Kaggle. It is reviewed, amended and blind; nothing further is owed before launch.
2. **A fourth referee pass on v0.4**, aimed at §2.7 *again*. Three passes have each found a
   load-bearing error there. v0.4's position is a withdrawal rather than a claim, which is harder to
   falsify — so aim the pass at whether the withdrawal is **too broad**: specifically at whether the
   partial correlation really is untouched, and at §2.6, §3.1 and §5.8 where §2.7's consequences
   were propagated by hand this run.
3. **Submission mechanics**: author list, journal target, formatting, a real citation for the
   companion study. This is now the largest remaining block of work.

## Lesson worth keeping, now with three data points
Every error has been in the *interpretation* of frozen numbers, never in arithmetic, and every one
was found by a fresh-context adversarial reader rather than by the session that wrote the prose.
Three times the fixing session introduced a new error of the same kind in the same section. The
working control is: referee pass as a separate agent against the frozen outputs, **and** the acting
session re-deriving the load-bearing findings itself before touching prose. Do both.
A withdrawal is cheaper than a fourth mechanism. If §2.7 tempts a fifth, suspect the temptation.

## What is decided and must not be re-opened
- **No fourth look at these 107 markers on the depth question** (p3 pre-registration). §2.7 is
  algebra on frozen outputs and does not count as a look. p4 asks a different question.
- p2's and p3's verdict documents are never edited. Both looks get reported, in order.
- p1's estimator is deliberately the weakest one measuring the construct: a positive result is
  strong, a negative one ambiguous, and no run may upgrade the negative branch.
- p2/p3 do not retract p1, and neither does §2.7.
- v0.1, v0.2 and v0.3 stay on disk beside v0.4. Withdrawals are recorded, not erased.
- Commit messages are not edited. `78fda90`'s message is wrong about two README numbers being
  transcription errors (they are p3's pooling order) and stands as written; the README states both.

## Retrieval route, traps, parked items
Unchanged; see git history of this file at `f9dad42` for the Kaggle signed-URL route, the
iframe/editor traps, the detached-HEAD trap, and the blocked `GetKernelOutputDataViewExternal`
replay. `deepseek_run`/`deepseek_check` above ~60 s time out at the bridge while the job runs on;
launch long jobs detached with `nohup`.

**The scheduled task** fired 2026-12-16 15:32 UTC, failed with `USAGE_LIMIT_REACHED`, was disabled
at 15:54 and has since been re-enabled. Its state is the user's call; do not change it unprompted.
Work that can run in parallel should be dispatched to subagents in one message — this run used four
(third pass, fig5, p4 audit, p4 fixes) and the two that reviewed each other's work caught three
defects in the audit itself.

Parked, do not raise unprompted: x11 (reverse site arm), protein_liability / Atlas, CD38 Table 2,
cognate covariates, isotype re-runs, manuscript v6.3.
