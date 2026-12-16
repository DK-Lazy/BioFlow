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

Status: pre-registered, nothing run. See `review/p1_prereg_model_free_20261216.md`.
