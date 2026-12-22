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

**Draft.** `manuscript/draft_v0.3.md` (2026-12-22) is current; v0.1 and v0.2 are kept beside it. v0.1's statistics were re-checked against the frozen summaries (32 of 32) and 13 of them
re-derived from the per-marker tables by the referee pass (`review/v0_1_referee_pass_20261222.md`).
**v0.2 acted on that pass**: the depth *attribution* was withdrawn, the title and abstract
rescoped to ADT depth, and §5.8–§5.10 added. **A second pass
(`review/v0_2_referee_pass_20261222.md`) then refuted v0.2's replacement mechanism**, and **v0.3
acts on it**: §2.7 now carries the exact operator split `d_norm = t1 + t2`, which shows the
cross-marker re-weighting term *raises* the across-site agreement (+0.7373 → +0.7757) and that the
whole fall is the between-set ceiling-difference term, anti-correlated with the transfer shift
(−0.7001) — so the operator over-corrects and the normalised primary is a lower bound. All of §2.7
is re-derived by `steps/operator_decomposition.py`. Four figures are in `manuscript/figures/`; the
§2.7 panel is not yet drawn. Not yet done: author list, journal target, formatting.

**Where paper 2 stands.** The re-ranking is in the query cells (p1, decisively). It is *not*
simply capture depth — that is excluded twice, at +0.15, by independent estimators. Whether what
survives depth normalisation is strong enough to clear +0.40 is **unsettled, and the limit is the
panel**: 107 markers give an interval 0.37 wide. Two pre-registered looks have been spent; a
third on the same markers is forbidden by p3's pre-registration and would not narrow anything.

The depth effect itself is real and is a **site** property: mean ceiling shift **+0.2027** across
sites (100 of 107 markers deeper at the other site) against **+0.0158** within site — 13× larger.
Normalisation removes the *mean* site shift and leaves the *dispersion* intact: +0.0479 →
**−0.0059** and +0.0917 → **+0.0909** pooling `r` then dividing (`p2_summary.json`), −0.0073 and
+0.0905 taking the ratio per draw (`p3_summary.json`). It costs almost no reproducibility
(`rel_norm` +0.9587 against +0.9753). (An earlier edit of this file on 2026-12-22 called the
p3-order pair a transcription error against `p2_summary.json`. **That was wrong** — the two pairs
are two pooling orders, both frozen, and §4.4 of the draft defines both. Corrected here.) What the
arithmetic does **not** license is calling the removed mean "depth": §2.7 shows the operator acts
only through the between-set ceiling difference, inserts a term anti-correlated with the transfer
shift, and so over-corrects — the fall measures no depth component, and bounds it from one side
only. The strong depth hypothesis is still excluded twice, and p1 is untouched — it uses raw shifts
and no ratio.
