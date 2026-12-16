# ARCHIVED — 2026-12-16

**Deliverable:** `manuscript/draft_v0.4.md`. Frozen. Not submitted.

v0.4 was read adversarially end to end (`review/v0_3_referee_pass_20261216.md`), every Table 1
figure traced to its verdict document, every §2.6 statistic recomputed in-container from the
frozen extracts, and the one blocking finding the referee pass opened — whether the per-marker
re-ranking could be estimation noise — was answered by a run of its own
(`review/x9_draw_consistency_verdict_20261216.md`: it cannot).

## What the paper claims

A pre-registered falsification that fired. Transfer-gap designs for RNA→protein imputability
measure collection site before they measure anything biological: site +0.3126 against a
disease-state gap of +0.1433 at the same sample size and a cross-cohort gap of +0.206, with a
within-site donor-swap null of ≈ 0. The site gap is diffuse across markers and is a
**re-ranking, not a loss of signal**, and that re-ranking is reproducible across six donor sets
sharing no donors (ρ = 0.82 against a matched null of +0.18).

## Why it is archived now rather than extended

Nothing else in this cohort is computable that the paper needs. What is missing is the user's
to supply: author list, target journal, journal formatting. The standing instruction is to ship
papers rather than to perfect one.

## The one follow-up, parked and not started

**x11, the reverse site arm.** Cambridge reference → Newcastle query at K=9 (Cambridge has 36
COVID donors = 4×9 exactly), with its own within-Cambridge yardstick. The design is worked out
in §5.6 of the draft. It is the experiment a referee will ask for. It is one GPU run. It is not
needed for the paper to stand, because §5.6 declares the limitation rather than hiding it, and
it cannot be a like-for-like replicate because the null moves with K.

## Do not re-open

Everything in the "Closed" list of `review/HANDOFF_next_run.md`. In particular: trainer noise,
pipeline determinism, antibody clone, the annotation gate, a second cohort for the site result,
literature positioning, and whether the re-ranking is noise.

## Successor

`projects/panel_transferability/` asks the question this paper's result makes unavoidable and
does not answer: the re-ranking is real and reproducible — **is it in the cells, or is the
transfer procedure manufacturing it?**
