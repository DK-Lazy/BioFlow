# What a transfer-gap estimator actually measures: collection site dominates disease state and cohort identity in single-cell protein imputability

**Draft v0.1 — 2026-12-16. Not submitted. Every number below is traced to a recorded run; see `review/` for the verdict document of each experiment and `PROVENANCE` at the end of this file.**

---

## Abstract

Methods that impute surface-protein abundance from single-cell RNA are routinely benchmarked
by *transfer*: fit on one set of cells, score on another, and read the drop in the per-marker
agreement as evidence that something about the second set — a different cohort, a different
batch, a different disease state — makes protein less readable from RNA. We set out to use
that geometry to ask whether a surface protein's RNA readability is a property of the gene or
of the cohort. Measured in one CITE-seq cohort of 130 donors and 107 antibody markers
(Stephenson et al., E-MTAB-10026), the per-marker readability profile reproduces across
disjoint sets of *people* at Spearman ρ = 0.97 (ρ = 0.93 at the 18-donor sample size the
cross-cohort comparison can afford), and loses about a fifth of its rank structure when
carried to a second published cohort (ρ = 0.75, gap +0.206).

The result does not survive its own control. Swapping only the **collection site** — COVID-19
donors on both sides of the transfer, one hospital against another, inside the same study,
the same panel lot and the same protocol — opens a gap of **+0.313**, against a within-site
donor-swap null of ≈ 0 (two within-site transfers agree at +0.98). That is 1.7× the
disease-state gap measured at the same sample size, and 1.5× the gap measured by crossing to
a physically different cohort. A site-matched disease-state arm, the only design that could
have rescued a state-specific claim, returns −0.055 at one site and +0.105 at the other: the
two hospitals do not agree in sign.

We therefore report this as a **calibration result about the estimator rather than a finding
about protein biology**. In this family of transfer-gap designs, the dominant term is where
the blood was collected; a cross-study comparison can return *less* than a site swap inside a
single study; and a disease-state gap that looks substantial disappears once site is held
fixed. Any claim that batch, cohort or disease state limits protein imputability, when it
rests on a transfer gap, needs a within-study site swap as its null before it can be read.

---

## 1. Introduction

CITE-seq measures RNA and a panel of surface proteins in the same cell, which makes it
possible to ask, per protein, how much of its abundance is recoverable from the transcriptome.
That quantity — call it the marker's *readability* — is used both as a biological statement
(which proteins are transcriptionally controlled and which are not) and as a benchmark for
imputation methods.

The practical question a method user has is whether readability transfers. If a marker is
readable in your data, is it readable in mine? The standard way to answer this is a transfer
experiment, and the standard way to read it is a difference: correlate the per-marker
readability vector obtained from one donor set with the vector obtained from another, and
compare that correlation to the correlation two reference sets obtain between themselves. The
difference between the two — the **transfer gap** — is treated as the effect of whatever
distinguishes the query set.

This paper is about what that difference actually contains. We built the geometry to answer a
biological question (is readability a property of the gene or of the cohort?), pre-registered
each read before each run, and ran the falsification arm the design demanded. The
falsification arm fired. What follows is the calibration result that survived, and it is more
useful to the field than the claim it replaced.

---

## 2. Results

### 2.1 The estimator and its null

All measurements use one estimator throughout. An scVI model is fitted on RNA **alone** from a
reference donor set; held-out cells from a query donor set are embedded through that model
with scArches surgery; and a ridge regression from the latent space to log1p protein, fitted
on reference cells only, predicts each marker. Protein never enters the model (§4.2 — this
was not true of our first attempt, and the correction is the subject of §4.3). Readability is
the per-marker Pearson correlation between predicted and observed protein on query cells,
over 107 markers.

A transfer gap needs a null: what does this estimator return when *nothing but the people*
changes? Two disjoint halves of the 130 donors, each scoring the other half's cells, rank the
107 markers identically at **ρ = 0.973**. The null is sample-size dependent and was measured
as such: ρ = 0.931 (spread 0.044) at K = 18 donors per side, 0.960 at K = 35, 0.973–0.977 at
K = 65. Within a single collection site, two COVID→COVID transfers agree at **+0.9825**.

**Swapping donors costs almost nothing.** That is the floor every number below is read
against.

### 2.2 The ladder

Table 1 and Figure 1 give every arm we ran, ordered by what the query swap changes.

**Table 1 — transfer gaps by what is swapped.** CIs are 10,000-resample bootstraps over the
107 markers; they bound **marker** sampling, not donor sampling (§5.1).

| what the query swap changes | K | gap | marker-level 95% CI | run |
|---|---|---|---|---|
| donors only, site and state held | 10 | ≈ 0 (yardstick +0.9825) | — | x9 arm S yardstick |
| state, **site held**, Cambridge | 9 | **−0.0550** | [−0.1236, +0.0049] | x10 M_Cambridge |
| state, **site held**, Newcastle | 10 | **+0.1045** | [+0.0604, +0.1683] | x10 M_Ncl |
| state, cell-type composition held | 18 | +0.0874 | [+0.0526, +0.1383] | x9 arm C |
| state, nothing held | 10 | +0.1433 | [+0.0826, +0.2269] | x9 arm K |
| state, nothing held | 18 | +0.1799 | [+0.1131, +0.2672] | x8 pooled |
| **cohort** (second published dataset) | 18 | +0.2056 | — | x5 |
| **site**, disease state held at COVID | 10 | **+0.3126** | [+0.2021, +0.4524] | x9 arm S |

Read top to bottom, the ordering is:

> **site swap +0.313 ≫ cohort swap +0.206 > state swap +0.180 / +0.143 > composition-matched
> state swap +0.087 > site-matched state swap +0.105 / −0.055 ≈ donor-swap null ≈ 0.**

### 2.3 The cohort result, and why it does not mean what it looks like

Carrying the estimator to a second published cohort (GSE314416, healthy donors, 18 per side)
drops the agreement from the in-run yardstick **+0.953** to **+0.747**, a gap of **+0.206**
(Figure 2). The pre-registered verdict string was `cohort_effect`, and the most obvious
technical explanation was measured and excluded: of the 2,061 reference genes, 52 are absent
from cohort 2 (a CellRanger-version difference), and **none** of them is the cognate gene of
any analysed marker, so the clean-only and all-marker correlations are identical to three
decimals. The second obvious explanation — different antibodies against the same target —
was also closed, by joining the two panels on 15-nt ADT barcode and BioLegend DNA_ID rather
than on marker name: of 100 high-confidence pairs, **99 are the same clone**, and dropping
the single mismatched one (CD11b: ICRF44 vs M1/70) moves the gap by +0.003, i.e. the wrong
way (§4.5).

So the cross-cohort gap is not annotation and is not reagent. It was at that point attributed
to the remaining bundle: protocol, chemistry, depth, site, pooling, donor disease state, and
cell-type composition. Reproducing most of it *inside* a single cohort by swapping disease
state alone (+0.180 of the +0.206) appeared to identify case mix as the active ingredient.

### 2.4 The falsification arm: site

That reading predicts that a within-cohort **site** arm comes back small. It was pre-registered
as a falsification test before it ran, with the rule that a large site gap voids the state
interpretation rather than qualifying it.

Four disjoint COVID-19 donor sets from Newcastle supply the reference and the yardstick; ten
COVID-19 donors from Cambridge supply the test query. Disease state is COVID on both sides;
the panel, the protocol, the annotation and the study are identical by construction. Two
within-Newcastle COVID→COVID transfers agree at **+0.9825**. Against the Cambridge query the
same reference drops to **+0.6699** — a gap of **+0.3126** [+0.2021, +0.4524].

**A swap that changes nothing but which hospital collected the blood produces a larger gap
than the disease-state swap at the same sample size (2.2×), than the pooled state estimate
(1.7×), and than crossing to a different published cohort entirely (1.5×).** The
pre-registered consequence — the state claim is withdrawn, not reworded — was applied.

### 2.5 The rescue arm: state with site held fixed

One design could still have saved a state-specific claim: draw the COVID reference and the
healthy query from the **same** site. Donor supply allows two independent instances
(Newcastle 12 healthy / 43 COVID, K = 10; Cambridge 11 / 36, K = 9; the third site has no
healthy donors). The pre-registration required **both** instances to survive.

Neither did. Newcastle returns **+0.1045** [+0.0604, +0.1683], straddling the 0.10 threshold
(`inconclusive`); Cambridge returns **−0.0550** [−0.1236, +0.0049] (`collapses`) — within
Cambridge, the healthy query transfers *better* than the within-site COVID→COVID yardstick
does. The joint verdict is `inconclusive_after_pooling`: the state claim does not stand, and
x10 is also not a clean kill. No seeds were added to chase it.

With site held fixed, the state gap is at most about a third of the site gap, **and the two
sites do not agree in sign**. What the estimator answers depends on which hospital you measure
it in.

---

## 3. Discussion

### 3.1 The claim we can make

For this family of transfer-gap estimators, on these data:

1. **Donor identity is nearly free.** Swapping people, holding site and state, costs ≈ 0.02 of
   rank agreement.
2. **Collection site is the dominant term.** +0.313, with the disease state held fixed.
3. **A cross-study comparison can return less than a within-study site swap.** +0.206 < +0.313.
   "Cross-cohort" is therefore not an upper bound on a within-cohort nuisance; it is a
   particular, and here *weaker*, instance of one.
4. **A disease-state gap that looks substantial (+0.180, CI entirely above 0.10) does not
   survive site matching** at the sample sizes this cohort affords.

The practical consequence is a null that is currently missing from this literature. A
transfer-gap argument for a batch, cohort or state effect on protein imputability is
uninterpretable without a **within-study site swap** measured on the same estimator, the same
panel and the same geometry. Where site is not recorded — which is common — the gap cannot be
attributed at all.

### 3.2 What we are *not* claiming

We are not claiming that site is biologically causal. Site in this cohort varies with the
local case mix, and the two sites' COVID donors are not severity-matched; that ambiguity was
pre-declared as non-exculpatory, because a gap produced by a COVID→COVID query swap cannot be
read as disease state whichever of the two is doing the work. Nor are we claiming that the
surviving gaps are "disease state": the honest wording for them is **"state and/or cell-type
composition, with site held fixed"**, because the site-matched arm deliberately does not match
composition (matching it starves the query sets below the pre-registered cell floor).

We are also not claiming that proteins are generally predictable from RNA. The median
per-marker readability is ≈ 0.30. What reproduces across donors is the *ordering*, not a high
absolute level.

---

## 4. Methods (condensed; full scripts in `projects/cross_cohort_liability/steps/`)

### 4.1 Cohort and panel
Stephenson et al. COVID-19 PBMC CITE-seq, ArrayExpress **E-MTAB-10026**,
`covid_portal_210320_with_raw.h5ad`: 647,366 cells, **143 samples from 130 patients** (the
published "120 individuals" does not describe the deposited matrix), 24,929 features of which
**192 are Antibody Capture** (`var/feature_types`, corroborated by the paper's Supplementary
Table 1 listing 192 antibodies). Disease state is read from
`Status_on_day_collection_summary`: 90 COVID, 23 healthy, 17 excluded. Sites: Newcastle (43
COVID / 12 healthy), Cambridge (36 / 11), Sanger (0 healthy).

Marker panel: our 140 channels were joined to the file's 192 features on **protein identity
resolved through UniProt**, not on token identity — 112 matched (100 high-confidence, 105 of
112 with an overlapping accession on both sides); a positional shortcut suggested by the first
41 rows was tested against the isotype-control positions and **refuted**, so the join is by
target, not by panel order. After dispersion and all-zero exclusions, **107 markers** are
analysed, in an order held identical across every run and asserted at read time.

Cohort 2: **GSE314416**, pools DB8–DB14, 18 donors, built by `steps/x5a_build_cohort2.py`.

### 4.2 Estimator
scVI on RNA alone (2,061 HVGs, `max_epochs = 14`, pinned across all runs); scArches surgery
for the query batch; ridge from latent z to log1p(protein), fitted on reference cells only.
Per-marker readability = Pearson(predicted, observed) on query cells. Reliability ceilings use
a split-half correlation with the **Spearman–Brown** correction. `scvi.settings.seed` is set
per run from x7 onward; the pipeline is then bit-reproducible given a seed (max |Δr| = 0.000e+00
on a repeated draw), and a separate probe with the donor draw held fixed and the trainer seed
changed moves the gap by 0.0067 against an across-draw SD of 0.0778 — trainer noise is small
against draw spread.

### 4.3 The leakage correction (why the first measurement was discarded)
Our first measurement used totalVI and handed held-out cells to
`get_normalized_expression` **with their own protein counts still in `.obsm`**. Holding out
cells stops the model fitting on them; it does not stop protein being an *input* at inference.
The signature was unambiguous: Spearman(readability, mean ADT counts) = **+0.791** (n = 107),
and the markers an independent atlas found *least* RNA-predictable scored *highest*. Zeroing
the protein at inference is out-of-distribution and only partly corrects it (+0.472). Fitting
on RNA alone, with protein never entering the model, brings the depth dependence to **+0.191**
and ceiling violations from 87/107 to **0/107**. All reported numbers use the RNA-only arm.

### 4.4 Pooling estimator and reads
From x8 onward the primary read pools **per marker across independent draws** through a
Fisher-z transform and correlates once, rather than averaging per-draw Spearmans (which
attenuates unequally and biases the gap down). Uncertainty: a 10,000-resample bootstrap over
the 107 markers, plus a leave-one-draw-out jackknife. The pooled yardstick reproduced an
independently computed single-draw yardstick to 0.0007 (+0.9535 vs +0.9528), which is the
evidence that the two estimate the same quantity. Pooling removed ≈ 7/8 of the draw spread
for 37 s of CPU, against the ≈ 19 GPU-hours brute-forcing the draw count would have cost.

### 4.5 Pre-registration and the clone check
Each experiment's read — thresholds, verdict strings, guards — was written to
`review/*_prereg.md` and pushed to the public repository **before** the corresponding run was
launched; the verdict documents apply them verbatim. Antibody clones were compared across the
two panels on 15-nt ADT barcode + BioLegend DNA_ID from two independently obtained sources
(an archived BioLegend barcode workbook and the Stephenson supplementary table): 99/100 high
-confidence pairs are the same clone.

---

## 5. Limitations

**5.1 The marker-level CI bounds marker sampling only.** It is not a donor-level CI. The only
honest donor-level statement is the one made at K = 18 by a six-draw bootstrap on the
unmatched state arm: +0.130 [+0.046, +0.229], verdict `underpowered`. Both numbers are
reported; neither replaces the other. At K = 9–10 this matters more, not less.

**5.2 The discriminating band is narrow by construction.** The within-cohort null falls with
sample size (0.973 → 0.931 at K = 18), so a cross-cohort comparison at K = 18 must be read
against ≈ 0.93, not against 0.97. A moderate cohort effect — one that pushes ρ to 0.92 — is
not resolvable by this design. Only a strong one is.

**5.3 Site and case mix are not separable in this cohort.** See §3.2.

**5.4 The site result is not replicated in a second cohort, and cannot be here.** Cohort 2 is
a multiplexed-pool deposit with no per-cell donor column and no site variation, so neither the
donor geometry nor a site swap can be built in it. Replication requires a CITE-seq dataset
with per-cell donor and site labels; we regard that as the single most valuable follow-up.

**5.5 A defect in the pre-registered case table, recorded rather than patched.** The
site-matched arm's pre-registration enumerated three non-surviving outcomes; the observed
outcome (one instance collapsed, one inconclusive) is none of them. The script falls through to
the correct stored verdict, but its log line asserts "none collapsed", which is false for that
run. Numbers, thresholds and stored verdicts are unaffected. The recorded output was not edited
and the script was not re-run.

**5.6 Composition is inside state, not downstream of it.** Cell-type composition moves with
disease, and the healthy pool is 23 donors deep. The composition-matched arm is underpowered
by supply (query sets 2,374–5,944 cells against a 20,000 floor) and is reported as a hint.

---

## PROVENANCE

Every figure in Table 1 is transcribed from a recorded Kaggle run and its verdict document in
`projects/cross_cohort_liability/review/`: x2 (leakage), x3 (RNA-only), x4/x4b (null and its
sample-size dependence), x5/x5a/x5c (cross-cohort, cohort-2 build, clone sensitivity), x6b/x7
(power), x8 (pooling), x9 (composition and site), x10 (site-matched state). Figure 2 is
computed from `results/x5_per_marker_107.tsv`, a read-only frozen extract whose source SHA-256
is in its header; `manuscript/figures/make_figures.py` asserts that it still reproduces the x5
run's own control values and exits non-zero otherwise. No recorded run output was edited and
no frozen file was re-hashed at any point in this project.

**Status of this draft:** v0.1, structure and numbers only. Not yet written: related work and
positioning against the imputation-benchmark literature; a per-marker breakdown of which
markers drive the site gap; author list, journal target and formatting.
