# x9 post-hoc: the site gap is diffuse, and it is a RE-RANKING, not an attenuation

Run: Kaggle `g112211/fork-of-x9-pool` v1, "x9 per-marker site decomposition", **CPU
(Accelerator None, no GPU quota)**, successful in 27.4 s, at BioFlow HEAD `a84a715`.
Script: `steps/x9_per_marker_site.py`. Frozen output: `results/x9_per_marker_S.tsv`,
`results/x9_per_marker_K.tsv` (107 markers each, with the SHA-256 of all twelve source
JSONs in the headers).

**This is post-hoc and not pre-registered.** It attaches no verdict and changes nothing.
The arm-level read stays exactly as frozen in `review/x9_verdict_20261215.md`. The script
asserts this itself: it recomputes each arm's pooled gap and exits non-zero unless it
matches the frozen value. It reproduced **arm S +0.3126** (delta 3.5e-05) and **arm K
+0.1433** (delta 2.2e-06), and both tables were re-verified in the container after
transcription, reproducing both gaps to **0.00e+00**.

## 1. The question this answers

The draft asserts a site gap of +0.3126 but says nothing about its shape. A gap carried by
three markers and a gap carried by the whole panel are the same number and very different
results: the first is fragile and probably a panel artefact, the second is a property of
the estimator. The question was which.

## 2. It is diffuse

Leave-one-marker-out on the pooled gap, arm S:

| | arm S (site) | arm K (state) |
|---|---|---|
| largest single-marker influence | +0.0244 (**7.8%** of the gap) | +0.0113 (7.9%) |
| top-10 markers together | **35.1%** of the gap | 48.3% |
| markers with positive influence | **54 / 107** | 48 / 107 |

Dropping the single largest contributor (PECAM1) leaves the site gap at **+0.288**. No
marker, and no small set of markers, manufactures it. If anything the *state* gap is the
more concentrated of the two (top-10 carries 48.3% against 35.1%).

## 3. The sharper finding: it re-ranks the panel, it does not degrade it

Per-marker shift in pooled readability r, arm S:

- mean **-0.0273**, median -0.0204 — near zero
- mean **|shift| 0.1138**, SD 0.1495 — large
- 62 markers worse, 45 better

Against its own null, the within-site donor swap, whose mean |shift| is **0.0386**: the
site swap moves each marker **2.95x** as far, while the *average* marker barely moves.

That rules out the benign reading. Added noise, a lower ceiling, or fewer usable cells
would push readability down roughly uniformly and the mean shift would track the mean
absolute shift. Here they do not: swapping the collection site **changes which proteins are
readable from RNA**, roughly as many up as down. The quantity the transfer-gap estimator
reports across sites is a reordering of the panel, not a loss of signal.

## 4. The direction has a visible lineage structure -- observed, NOT tested

Arm S, the extremes:

- **Biggest drops:** PECAM1 (-0.464), ITGAM (-0.424), CLEC12A (-0.413), CD33 (-0.409),
  CD36 (-0.368), CD64 (-0.361), CR1 (-0.252), ITGAX (-0.230) -- myeloid, every one.
- **Biggest gains:** CD27 (+0.266), CD28 (+0.262), DPP4 (+0.260), CD22 (+0.214),
  IL7R (+0.202), CD21 (+0.194), BAFFR (+0.186), CD19 (+0.185), CD20 (+0.171) -- lymphoid,
  T and B.

**This is an eyeball reading of a hand-assigned lineage label on a post-hoc ranking, and it
is not tested here.** It is recorded because it is visible and because it is exactly what
the limitation pre-declared in `x9_composition_and_site_prereg.md` predicts: arm S varies
the collection site **and** the local case mix of that site, and two hospitals' COVID
intakes differing in myeloid representation would produce precisely this. So it does not
rescue a biological reading of the site gap -- it is the confound showing its face. Anyone
wanting to make the lineage claim must pre-register a marker-to-lineage mapping and test
it; nothing here licenses it.

Arm K's drops are myeloid too (CD64, PECAM1, CD38, CD1d, SIGLEC1, CD14), but its gains are
small and have no lineage pattern (CD226, CD47, ITGA6, CD99, SELP).

## 5. What this does to the paper

It strengthens the calibration claim and makes it more concrete, without changing a number:

> The cross-site transfer gap is not carried by a few markers and is not a loss of signal.
> Across sites the estimator re-ranks which surface proteins look RNA-readable, moving each
> marker ~3x its within-site donor-swap null while the average marker hardly moves at all.

A per-protein imputability ranking published from one collection site therefore does not
transfer to another, and the failure is invisible to any summary that reports a mean.

## 6. Scope, unchanged

Leave-one-marker-out and every spread figure here bound **marker** sampling only. The
donor-level statement remains x7's **+0.130 [+0.046, +0.229], `underpowered`**. Quote both,
never one in place of the other.

## 7. A wart, left alone on purpose

The run's log labels the `d_site` column "site swap" in **both** arms; in arm K that column
is the disease-state swap. It is a cosmetic label in a script written for arm S. The frozen
TSVs keep the column name the run emitted and state the correction in their headers.
`steps/x9_per_marker_site.py` was **not** edited afterwards, so the repo's script is byte-for-byte
the one that produced the frozen numbers. The next run that touches this file should fix
the label.

## 8. Not touched
protein_liability / CD38 / manuscript v6.3 -- parked per the standing handoff.
