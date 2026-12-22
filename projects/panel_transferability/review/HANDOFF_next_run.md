# HANDOFF — updated 2026-12-22 ~23:5x UTC

## State in one line
Paper 2 (`panel_transferability`) has p1/p2/p3 run, judged and frozen, five figures, **four**
hostile referee passes, and `manuscript/draft_v0.5.md`, which acts on all four. p4 is
pre-registered, audited, amended twice pre-launch and **still not run**. **No blocking finding is
outstanding against v0.5** — but that sentence was also written about v0.4 and was false within the
hour, so treat it as "nothing is known to be outstanding", not as a clean bill.

## What happened on 2026-12-22, in five runs
1. **21:17 UTC** — hostile pass on v0.1 → `review/v0_1_referee_pass_20261222.md`. Four figures.
2. **~21:5x** — `draft_v0.2.md`: depth attribution withdrawn; asserted a mechanism — **wrong**.
3. **~22:0x** — `draft_v0.3.md`: located the fall in `t2`, concluded over-correction and a lower
   bound. Also **wrong**.
4. **~17:3x–18:3x** — third pass + fig5 + p4 audit + p4 fixes → `draft_v0.4.md`, which **withdraws
   the mechanism** instead of supplying a fourth.
5. **~18:4x–23:5x (this run)** — fourth pass → `review/v0_4_referee_pass_20261222.md` →
   `draft_v0.5.md`.

## The fourth pass: §2.7's reasoning survived; the prose around it did not
`review/v0_4_referee_pass_20261222.md` (5 MAJOR, 10 MINOR, 5 NOTE; fresh context). It re-derived
**all** of §2.7 independently — the one-parameter split family, the forced sign of `t2`, the
within-site residual identity — and could not break any of it. **Withdrawing rather than replacing
was the right move and it worked.** This is the first pass in four that found no reasoning error in
§2.7, and that is itself the finding.

Its four blocking findings were **propagation defects**, not reasoning defects: §2.7 was rewritten
for v0.4 and three dependent passages were not. I re-derived the load-bearing arithmetic myself
before touching prose, per the working control:

- **§2.5's null bullet and §5.5 still carried v0.3's withdrawn explanation of the negative
  within-site null, verbatim**, asserting the sign was "accounted for" and that "noise cannot
  produce it" while §2.7, §2.6 and §3.2 three pages away said it was withdrawn and unexplained.
  `git diff` confirms neither section was touched for v0.4.
- **§1.2 item 4 still sold §2.7 as "tests the depth account's own prediction … and finds the two
  move alike"** — a refutation §2.7 explicitly disclaims. The exact "withdrawal propagated as a
  positive finding" failure.
- **One regression v0.4 introduced.** v0.4 strengthened §2.7's identity claim to "exact to ~10⁻¹⁶
  on all 106 markers" *and deleted* v0.3's parenthetical that scoped it. Re-derived here from the
  frozen tables: the algebraic identity is exact to **2.22e-16**; it reproduces the **pooled-order**
  normalised shift to **4.83e-07**; against **p3's per-draw-ratio primary** — the quantity §2.7
  exists to explain — it differs by up to **0.0220194**, i.e. **18.3 %** of that vector's sd
  (0.120353). This is why `t1+t2` gives +0.3920 where p3's primary gives +0.3909. v0.5 states the
  scope limit in the text of §2.7 instead of a deleted parenthetical.

## The one substantive change, and the one word that was too strong
v0.4 promoted §2.4's partial Spearman to "the ratio-free depth removal available here" and called it
**untouched** by §2.7. On §2.7's *algebra* that is correct and survived the pass (reproduced to 16
digits: +0.5023534896960745 on 107 markers). But the partial conditions on
`ceiling_shift = ceiling_T − ceiling_S_B` — **the same two estimated ceilings that form the
divisor**. Conditioning on a noisy covariate is **incomplete adjustment**, not variance inflation:
it biases the partial **upward**, toward the unadjusted +0.7240. The reliability of the ceiling
shift is not computable from any frozen output (no per-draw ceilings), so the bias can be stated and
never corrected. **v0.5 reports +0.5024 as an upper bound, not a point estimate**, in §2.4, §2.7,
§2.8, §3.1, §5.7, §5.8 and the abstract. Also newly disclosed: the partial is on **107** markers in
p2's pooling order; on p3's **106**-marker subset it is **+0.5255**, +0.023 higher.
**p1 is untouched and has now survived four passes unchanged.**

## Also fixed in v0.5 (all verified against the frozen tables)
- Abstract said "readability is positive on all 106 markers". False: `r_mf_S_B` is **negative on 5
  of 106** (min −0.137960); only `r_mf_T` is positive on all (min **+0.002187**). Corrected — and
  it is `r_T`'s positivity the sign identity actually needs.
- **The abstract never mentioned the −0.2159 within-site null at all**, so the paper's one
  unexplained observation was invisible there. Now stated, as unexplained, with the CI.
- §2.7 cited ρ(ceiling shift, transfer) = +0.6812 as "this paper's own frozen" value pointing at
  §2.4, where the frozen value is **+0.6828** on 107. Both now labelled by marker set.
- §2.6's "a re-ranking of biology", §3.1.2's overstated "It is not ADT capture depth" (two
  `inconclusive` verdicts do not license the converse) and its typographically broken sentence.
- `steps/operator_decomposition.py`'s docstring still asserted the withdrawn "the fall comes from
  t2, not from t1". Corrected with the history kept. **Verified the script's 21 emitted values are
  unchanged** (identity 2.22e-16, across_t1_only +0.7757, rho_t2_vs_transfer −0.7001). Not hashed in
  any provenance table, so this is safe; `results/` was not touched.
- **Provenance discrepancy found in a frozen file.** `results/PROVENANCE_p1_v5.md` names `258ecbe`
  as the HEAD the p1 run cloned while describing it as "the commit carrying the amended script".
  `git log`: `258ecbe` is the **verdict** commit (05:01:45), written *from* the run's output;
  `107fef0` is the **amendment** commit (04:54:30) carrying the amended script. The draft's table
  states `107fef0` and is right. `results/` is frozen → recorded as a footnote in the draft, **not
  corrected in the frozen file**.
- README said four figures; there are five.

## Next, in order
1. **Run p4** on Kaggle. CPU, minutes. Reviewed, amended twice, blind; nothing is owed before
   launch. The script takes input paths as arguments; the container cannot reach the cohort. **Do
   not** correlate `c_rna_shift_site` against `d_site_totalvi` or `d_mf_site` — that is the
   forbidden fourth look on these 107 markers, whatever any future reasoning.
2. **A fifth referee pass on v0.5.** Aim it at the passages v0.5 changed by hand — §2.5, §5.5, §1.2
   item 4 — and at whether the new "upper bound" framing of the partial has itself been propagated
   consistently or over-propagated. Note the pattern: **every version so far has introduced a new
   error while fixing the previous one, and v0.5 changed nine passages by hand.**
3. **Submission mechanics**: author list, journal target, formatting, a real citation for the
   companion study. Now the largest remaining block of work and it has not started.

## Lesson worth keeping, now with four data points
Three errors were in the *interpretation* of frozen numbers; the fourth round's were in the
*propagation* of a withdrawal into sections that were not reopened. Both were found by a
fresh-context adversarial reader, never by the session that wrote the prose. The working control
holds: referee pass as a separate agent against the frozen outputs, **and** the acting session
re-deriving the load-bearing findings itself before touching prose. A withdrawal is cheaper than a
fourth mechanism — but a withdrawal must be propagated, and §2.7's withdrawal was not. **When a
section is rewritten, grep the whole draft for the claim that was withdrawn before committing.**

## What is decided and must not be re-opened
- **No fourth look at these 107 markers on the depth question** (p3 pre-registration). §2.7 is
  algebra on frozen outputs and does not count as a look. p4 asks a different question.
- p2's and p3's verdict documents are never edited. Both looks get reported, in order.
- p1's estimator is deliberately the weakest one measuring the construct: a positive result is
  strong, a negative one ambiguous, and no run may upgrade the negative branch.
- p2/p3 do not retract p1, and neither does §2.7.
- v0.1–v0.4 stay on disk beside v0.5. Withdrawals are recorded, not erased.
- Commit messages are not edited. `78fda90`'s is wrong about two README numbers and stands.
- **Frozen outputs are never edited to resolve a discrepancy.** The `PROVENANCE_p1_v5.md` commit-id
  error above is recorded in the draft, not fixed in `results/`.

## Retrieval route, traps, parked items
Unchanged; see git history of this file at `f9dad42` for the Kaggle signed-URL route, the
iframe/editor traps, the detached-HEAD trap, and the blocked `GetKernelOutputDataViewExternal`
replay. `deepseek_run`/`deepseek_check` above ~60 s time out at the bridge while the job runs on;
launch long jobs detached with `nohup`. **The working tree arrives detached at the fetched commit —
check `git status -sb` before committing.**

**The scheduled task** fired 2026-12-16 15:32 UTC, failed with `USAGE_LIMIT_REACHED`, was disabled
at 15:54 and has since been re-enabled. Its state is the user's call; do not change it unprompted.
Work that can run in parallel should be dispatched to subagents in one message.

Parked, do not raise unprompted: x11 (reverse site arm), protein_liability / Atlas, CD38 Table 2,
cognate covariates, isotype re-runs, manuscript v6.3.
