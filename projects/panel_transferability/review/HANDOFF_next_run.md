# HANDOFF — updated 2026-12-22 ~22:0x UTC

## State in one line
Paper 2 (`panel_transferability`) has p1/p2/p3 run, judged and frozen, four figures, **two** hostile
referee passes, and `manuscript/draft_v0.3.md`, which acts on both. A pre-registration for a new
experiment (p4, transcript-side ceiling) exists, **unreviewed and unrun**. No blocking finding is
outstanding against v0.3.

## What happened on 2026-12-22, in three runs
1. **21:17 UTC** — hostile referee pass on v0.1 → `review/v0_1_referee_pass_20261222.md`. Four
   findings; the blocking one: ceiling normalisation moves the within-site null almost as far as the
   primary. Four figures drawn.
2. **~21:5x UTC** — `draft_v0.2.md`: v0.1's depth attribution withdrawn, title and abstract rescoped
   to ADT depth, §5.8–§5.10 added. **v0.2 also asserted a mechanism for the fall — that the ratio
   operator re-weights markers irrespective of contrast — which was wrong.**
3. **~22:0x UTC (this run)** — two subagents in parallel, then `draft_v0.3.md`.

## The second referee pass, and what v0.3 did about it
`review/v0_2_referee_pass_20261222.md` (370 lines, fresh context, 29 statistics recomputed, all
reproduce). Its MAJOR finding refutes v0.2's §2.7 from the same frozen tables. **I verified the
refutation myself before acting on it**; every number below is reproduced by
`steps/operator_decomposition.py`, which replaces the misleadingly named
`steps/p4_operator_diagnostic_recheck.py` (deleted; the `p4_` prefix now means experiment p4 only).

The operator splits exactly — error 2.2e-16 on all 106 markers:

    d_norm_site = (r_T - r_B)/c_B  +  r_T (1/c_T - 1/c_B)  =  t1 + t2

| contrast | raw | t1 alone | t1 + t2 |
|---|---|---|---|
| across site | +0.7373 | **+0.7757** | +0.3920 |
| within site | +0.0814 | **+0.0733** | −0.2159 |

`t1` — the cross-marker re-weighting v0.2 blamed — **raises** the across-site agreement. The whole
fall in both contrasts is `t2`, the between-set ceiling **difference**, which correlates with the
transfer site shift at **−0.7001** and with the ceiling shift at **−0.8013** (within site, as a
residual, **−0.4817**). So the operator does act through the depth-carrying channel, but as a
divisor it **over-corrects**: it inserts a term anti-correlated with the target. Consequences, all
in v0.3: the normalised primary is a **lower bound** (mechanism, not assertion); v0.1's attribution
stays withdrawn for a demonstrated reason; the negative within-site null has a **systematic**
pathway at last (noise cannot drive a near-zero correlation negative — the pass simulated it);
the "~13×" framing is dropped as a prediction (it is a ratio of means, and two thirds of the
across-site ceiling shift is common mode: mean +0.2032, sd +0.1497), and kept where §2.6 uses it
descriptively. **p1 is untouched by all of this and has now survived two passes unchanged.**

Minor findings also cleared in v0.3: 40–47% → 43–47% (ρ² of +0.6534 is 42.7%); "107 markers give
0.37 wide" → 106 after the ratio guard; abstract now quotes both pooling orders instead of mixing
them; "+0.724 → +0.391" → "+0.7373 → +0.3909"; §5.1 states that every interval is conditional on one
site pair and that §2.9 is determinism, not replication; the status line no longer calls a
same-hand transcription check an independent recomputation.

## One thing I got wrong in run 2 and corrected in run 3
Run 2 "corrected" two numbers in this project's README (−0.0073 → −0.0059, +0.0905 → +0.0909) and
its commit message called them transcription errors against `p2_summary.json`. **They were not
errors.** They are p3's pooling order (`p3_summary.json`: `mean_d_norm_site` −0.007342,
`mean_abs_d_norm_site` +0.090466); §4.4 of the draft defines both orders. The README now states both
pairs and records the mistake. Commit `78fda90`'s message is wrong on this point and stands as
written — commit messages are not edited here.

## p4, pre-registered but NOT reviewed and NOT run
`review/p4_prereg_transcript_ceiling_20261222.md` + `steps/p4_transcript_ceiling.py`, written blind
by a subagent in this run, before any transcript-ceiling value existed anywhere. It asks a
deliberately *different* question from p2/p3 — "is there a transcript-side depth effect at all, and
is it a site property" — with a paired primary `D_rna = mean(c_rna_shift_site) −
mean(c_rna_shift_within)`, bound ±0.05, no ratio anywhere, arithmetic pooling (Fisher z is undefined
at 1 and a Spearman–Brown split-half can hit exactly 1).

**Before it is launched, the next run must do three things.** (a) Read the pre-registration and the
script line by line; I have not. (b) Decide the one judgement call the subagent flagged: the script
has an optional flag computing a descriptive Spearman between the two channels' ceiling *shifts*.
It touches no readability and no threshold, but it is the closest p4 comes to p3's forbidden fourth
look — **my inclination is to delete the flag** and keep the single-run rule unimpeachable. (c) Note
that correlating `c_rna_shift_site` against `d_site_totalvi` or `d_mf_site` **is** the fourth look
and is forbidden on these 107 markers, whatever any future run's reasoning. Revising the
pre-registration before any p4 number exists is legitimate and leaves its blindness intact; revising
it afterwards does not.

## Next, in order
1. **Review p4 as above, then run it** — Kaggle, CPU, minutes. The script takes input paths as
   arguments and asserts the panel order and draw manifest; the container cannot reach the cohort.
2. **The §2.7 figure panel** — the `t1`/`t2` split. In-container, CPU, from the frozen tables.
3. **A third referee pass on v0.3**, aimed at §2.7 again. Two passes have each found a load-bearing
   error in the section that the previous version had just "fixed". Assume a third exists.
4. **Submission mechanics**: author list, journal target, formatting, a real citation for the
   companion study.

## Lesson worth keeping
Both errors were in the *interpretation* of frozen numbers, not in arithmetic, and both were found
by a fresh-context adversarial reader and not by the session that wrote the prose. Running the
referee pass as a separate agent against the frozen outputs is the control that works here; the
session that produced an argument does not catch its own load-bearing error.

## What is decided and must not be re-opened
- **No fourth look at these 107 markers on the depth question** (p3 pre-registration). §2.7 is
  algebra on frozen outputs — no new estimator, no new run — and does not count as a look.
- p2's and p3's verdict documents are never edited. Both looks get reported, in order.
- p1's estimator is deliberately the weakest one measuring the construct: a positive result is
  strong, a negative one ambiguous, and no run may upgrade the negative branch.
- p2/p3 do not retract p1, and neither does §2.7.
- v0.1 and v0.2 stay on disk beside v0.3. Withdrawals are recorded, not erased.

## Retrieval route, traps, parked items
Unchanged; see git history of this file at `f9dad42` for the Kaggle signed-URL route, the
iframe/editor traps, the detached-HEAD trap, and the blocked `GetKernelOutputDataViewExternal`
replay. `deepseek_run`/`deepseek_check` above ~60 s time out at the bridge while the job runs on;
launch long jobs detached with `nohup`.

**The scheduled task** fired 2026-12-16 15:32 UTC, failed with `USAGE_LIMIT_REACHED`, was disabled
at 15:54 and has since been re-enabled. Its state is the user's call; do not change it unprompted.
Work that can run in parallel should be dispatched to subagents in one message rather than done
serially in one run — the user asked for that explicitly on 12-22.

Parked, do not raise unprompted: x11 (reverse site arm), protein_liability / Atlas, CD38 Table 2,
cognate covariates, isotype re-runs, manuscript v6.3.
