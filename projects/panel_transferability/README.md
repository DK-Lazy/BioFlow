# panel_transferability — paper 2

**The question.** `projects/cross_cohort_liability` (archived at draft v0.4) established that
swapping the collection site in an RNA→protein transfer design opens a gap of +0.3126 against a
within-site null of ≈ 0, that the gap is a **re-ranking** of which markers look readable rather
than a uniform loss of signal, and that the re-ranking is reproducible across six donor sets
sharing no donors (ρ = 0.82, matched null +0.18). It did not establish **where the re-ranking
lives**.

Two possibilities, and they have opposite consequences for every benchmark in this family:

1. **In the cells.** The query donors genuinely differ in which proteins their RNA predicts, and
   the transfer estimator is faithfully reporting it. Then per-marker transfer numbers are real
   measurements of a site-specific biology/technical state, and the field's practice of
   averaging them over a panel throws away the only part that carries information.
2. **In the procedure.** Fitting on one donor set and scoring another manufactures a
   reproducible marker ordering that is a property of the fit, not of the query cells. Then
   per-marker conclusions from this design are artefacts, however reproducible they look — and
   reproducibility across draws, the check a referee would ask for, does not detect it.

**The test.** Measure the same per-marker readability with an estimator that has no reference
set and therefore cannot transfer at all — a model-free cognate-transcript correlation computed
inside each query set — on exactly the donor sets x9 used, and ask whether it re-ranks the same
markers the same way.

## Status

| exp | question | verdict | where |
|---|---|---|---|
| **p1** | is the site re-ranking in the query cells, or in the fit-here-score-there geometry? | **`reranking_is_in_the_cells`** — ρ_corrected **+0.7464**, CI [+0.6224, +0.8431]; a model-free estimator that never transfers recovers totalVI's per-marker site shift | `review/p1_verdict_20261216.md`, frozen at `results/p1_*` |
| **p2** | is that re-ranking just a change in per-marker ADT capture depth? | **`depth_decomposition_inconclusive`** — the strong depth hypothesis is excluded (both CIs entirely above the +0.15 bound) but +0.40 is not cleared. **v0.2 withdraws the further reading that "depth is a large part" of it** — see the §2.7 diagnostic | `review/p2_verdict_20261216.md`, frozen at `results/p2_*` |
| **p3** | the same question with the two quantities p2 lacked: the reliability of the normalised estimator, and its within-site null | **`depth_decomposition_inconclusive`** again — disattenuated ρ **+0.4067**, CI [+0.2154, +0.5827]; the null gate is cleared at **−0.2159** (no shared donor-swap artefact), `rel_norm` **+0.9587**, and v6 reproduced p1 **byte-identically** | `review/p3_verdict_20261216.md`, frozen at `results/p3_*` |

**Draft.** `manuscript/draft_v0.2.md` (2026-12-22) is current; `draft_v0.1.md` (2026-12-16) is kept
beside it. v0.1's statistics were re-checked against the frozen summaries (32 of 32) and 13 of them
re-derived from the per-marker tables by the referee pass (`review/v0_1_referee_pass_20261222.md`).
**v0.2 acts on that pass**: the depth *attribution* is withdrawn (§2.7, a post-hoc diagnostic
recomputed independently for v0.2 by `steps/p4_operator_diagnostic_recheck.py`), the title and
abstract are rescoped to ADT depth, and §5.8–§5.10 add the operator, transcript-side-depth and
surviving-alternative limitations. Four figures are in `manuscript/figures/`. Not yet done: author
list, journal target, formatting.

**Where paper 2 stands.** The re-ranking is in the query cells (p1, decisively). It is *not*
simply capture depth — that is excluded twice, at +0.15, by independent estimators. Whether what
survives depth normalisation is strong enough to clear +0.40 is **unsettled, and the limit is the
panel**: 107 markers give an interval 0.37 wide. Two pre-registered looks have been spent; a
third on the same markers is forbidden by p3's pre-registration and would not narrow anything.

The depth effect itself is real and is a **site** property: mean ceiling shift **+0.2027** across
sites (100 of 107 markers deeper at the other site) against **+0.0158** within site — 13× larger.
Normalisation removes the *mean* site shift (+0.0479 → **−0.0059**) and leaves the *dispersion*
intact (+0.0917 → **+0.0909**), and costs almost no reproducibility (`rel_norm` +0.9587 against
+0.9753). (Those two figures read −0.0073 and +0.0905 here until 2026-12-22; both were transcription
errors against `results/p2_summary.json`, which the draft always quoted correctly.) What that
arithmetic does **not** license is calling the removed mean "depth": normalisation moves the
within-site null by −0.297 against the primary's −0.346, in a contrast with 13× less depth to
remove, so the fall is the ratio operator and not a depth component. The strong depth hypothesis is
still excluded twice, and p1 is untouched — it uses raw shifts and no ratio.
