# What a transfer-gap estimator actually measures: collection site dominates disease state and cohort identity in single-cell protein imputability

**Draft v0.4 — 2026-12-16. Not submitted. Every number below is traced to a recorded run; see `review/` for the verdict document of each experiment and `PROVENANCE` at the end of this file.**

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
on the same antibody panel and the same published protocol — opens a gap of **+0.313**,
against a within-site donor-swap null of ≈ 0 at that site (two within-site transfers agree at
+0.98). That is **2.2×** the disease-state gap measured at the same sample size, 1.7× the
pooled state estimate measured at K = 18, and 1.5× the gap measured by crossing to a
physically different cohort. "Site" here is the label and everything nested inside it — the
processing laboratory, the library and sequencing batches, and the local case mix — not a
claim about geography. A site-matched disease-state arm, the only design that could
have rescued a state-specific claim, returns −0.055 at one site and +0.105 at the other: the
two hospitals do not agree in sign. Decomposed by marker, the site gap is diffuse (the
largest single marker carries 7.8% of it, the top ten 35%) and is a **re-ranking rather than a
loss of signal**: across sites each marker's readability moves ~2.9× its within-site null while
the mean change stays near zero, so which proteins look imputable changes while the panel
average does not. That re-ordering is reproducible rather than noise — six donor sets sharing
no donors agree on it at mean pairwise ρ = 0.82, against +0.18 for the matched within-site
null — and the state swap re-orders the panel too, about half as consistently.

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

### 1.1 Related work

**Imputing protein from RNA.** Since CITE-seq made paired measurement routine [Stoeckius2017],
a family of methods has been built to predict surface-protein abundance from the transcriptome:
anchor transfer in Seurat v4 [Hao2021], denoising autoencoders (cTP-net [Zhou2020]), joint
latent-variable models (totalVI [Gayoso2021], implemented in scvi-tools [Gayoso2022]),
transfer-learning networks (sciPENN [Lakkis2022]), and more recently context-agnostic ensembles
over thousands of proteins [Chen2024] and pre-trained generative translators [Liu2025a]. Almost
all of them report, as their headline evaluation, the **per-protein correlation between predicted
and measured abundance on held-out cells**. That quantity is what we call *readability*; this
paper is not a new method, it is a measurement of what the evaluation returns.

**Benchmarks, and what their shift scenarios hold fixed.** The closest prior work is the
benchmark of Li et al. [Li2025], which evaluates cross-omics protein imputation across eleven
CITE-seq/REAP-seq datasets under six scenarios — random holdout, training-size downsampling,
different samples, different tissues, different clinical states, and different protocols — using
per-protein and per-cell Pearson correlation. Related multitask benchmarks [LiuC2025] and the
NeurIPS 2021 multimodal competition [Lance2022] evaluate the same transfer geometry at larger
scale. These studies establish that performance degrades under sample, tissue, state and protocol
shift, and they rank methods under that degradation. What they do not contain — and what, to our
knowledge, no published evaluation of this estimator contains — is a **within-study negative
control that changes the collection site while holding disease state, panel, protocol and study
fixed**. Scenario definitions are built from the labels a deposit carries (sample, tissue,
clinical state, protocol); collection site is usually not one of them. Guidance on method
benchmarking has long insisted that a benchmark's baselines must include the null the metric is
read against [Weber2019]; our result is that for transfer-gap readings, the missing baseline is
site, and it is the largest term.

**Nuisance structure in single-cell data.** That technical grouping variables can swamp the
biological contrast is not new [Leek2010], and the integration literature exists to remove them:
atlas-level benchmarks score batch mixing against biological conservation [Luecken2021], query
mapping is standardly done by surgery onto a reference model [Lotfollahi2021] — the machinery we
use here — and ADT measurements specifically are now harmonized across studies by dedicated
normalization [Zheng2025]. Two points separate our question from that literature. First, "batch"
in these pipelines is whatever key the deposit provides, which in multi-centre cohorts is
typically the 10x lane or the pooled sample, not the hospital. Second, integration asks how to
*remove* a nuisance; we ask what a reported gap *was* once nuisance and biology are both in it,
which requires measuring the nuisance arm on the same estimator rather than correcting it away.
Independent support that per-sample technical offsets dominate comes from calibration work on the
same transcript-to-protein mapping, where one intercept per sample absorbs 74–90% of
between-sample variance [LiS2026].

**Site as a design variable.** The discipline we are importing is standard elsewhere. In
multi-site neuroimaging, scanner/site is treated as a first-class nuisance variable with its own
estimated effect and explicit harmonization, because site effects were shown to be comparable to
or larger than the biological effects under study [Fortin2017; Fortin2018]. Single-cell genomics
has measured centre- and protocol-level variation using a shared reference sample distributed
across laboratories [Mereu2020], but a shared reference sample answers a different question from a
per-patient transfer: it cannot tell you how much of a *cohort* gap is site. The cohort we use
[Stephenson2021] is one of the few deposits that makes the site arm constructible at all, because
it records the collecting centre per donor alongside per-cell donor identity.

### 1.2 What this paper adds

Three things that, as far as we can establish, are not in the literature above. (i) A
**within-study collection-site swap** measured on the same estimator, panel and geometry as the
state and cohort arms, which supplies the missing null. (ii) The **ordering** that results —
site ≫ cohort > state — including the counter-intuitive finding that crossing to a different
published cohort returns *less* than swapping hospitals inside one study. (iii) A
**pre-registered falsification** of our own state-specific claim, reported as a withdrawal
rather than a qualification.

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
changes? Two disjoint halves of the 130 donors, each scoring the other half's cells, reproduce the
ranking of the 107 markers at **ρ = 0.973**. The null is sample-size dependent and was measured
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
| **cohort** (second published dataset) | 18 | +0.2056 | — | x5 (its own read is +0.206; +0.2056 is x8's recomputation under the pooling estimator) |
| **site**, disease state held at COVID | 10 | **+0.3126** | [+0.2021, +0.4524] | x9 arm S |

Read top to bottom, the ordering is:

> **site +0.313 ≫ cohort +0.206 > state, K = 18 +0.180 > state, K = 10 +0.143 >
> site-matched state, Newcastle +0.105 > composition-matched state +0.087 >
> donor-swap null ≈ 0 > site-matched state, Cambridge −0.055.**

The two site-matched instances fall on opposite sides of the null; they are a pair, not a
rung, and §2.5 reads them together.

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
(`inconclusive_after_pooling`); Cambridge returns **−0.0550** [−0.1236, +0.0049]
(`state_collapses_when_site_held_fixed`) — within Cambridge, the healthy query transfers
*better* than the within-site COVID→COVID yardstick does. The joint verdict is
`inconclusive_after_pooling`: the state claim does not stand, and x10 is also not a clean
kill. No seeds were added to chase it.

That last sentence needs its yardstick quoted, because the two sites do not supply the same
one. Cambridge's within-site yardstick is **+0.8342**; Newcastle's is **+0.9833**. Cambridge's
negative gap is therefore measured against a yardstick already 0.15 below the other site's,
which makes it a much weaker statement than "the query transfers better" sounds. It is also a
result in its own right, pointing the same way as §2.4: **the within-site donor-swap null is
itself site-dependent.** The floor quoted in §2.1 — swapping donors costs almost nothing — is
a Newcastle number. At Cambridge the same swap costs 0.17.

With site held fixed, the state gap is at most about a third of the site gap, **and the two
sites do not agree in sign**. What the estimator answers depends on which hospital you measure
it in.

### 2.6 The shape of the site gap: diffuse, reproducible, and a re-ranking rather than a loss

A gap carried by three markers and a gap carried by the whole panel are the same number and
very different results. We therefore decomposed arm S by marker, **post hoc and without
pre-registration**, attaching no verdict: the analysis recomputes each arm's pooled gap and
aborts unless it matches the frozen value (it reproduced +0.3126 and +0.1433).

The gap is **diffuse**. Leave-one-marker-out on the pooled gap gives a largest single-marker
influence of +0.0244, that is **7.8%** of the gap; the ten largest together carry **35.1%**;
54 of 107 markers contribute positively. Dropping the single largest contributor (PECAM1)
still leaves **+0.288**. No small set of markers manufactures the result. The state arm is, if
anything, the more concentrated of the two (top ten: 48.3%).

The more informative half of the decomposition is the **direction**. Across the site swap the
mean per-marker change in readability is **−0.027** — near zero — while the mean *absolute*
change is **0.114**, against **0.039** for the within-site donor swap. Each marker moves about
**2.9×** as far as its own null, and yet the average marker barely moves: 62 markers lose
readability and 45 gain it.

This rules out the **attenuation** explanation. Extra noise, a lower ceiling or fewer usable
cells would depress readability roughly uniformly, and the mean change would track the mean
absolute change. It does not.

It does not, on its own, rule out the **noise** explanation, which we therefore tested
separately. Pure estimation noise in the per-marker correlations has the same signature as a
re-ordering — mean zero, inflated spread — so the question is whether the **same** markers
move the **same** way in independent donor sets. x9 ran six disjoint donor draws per arm, and
the per-marker shift vectors of those draws agree at a mean pairwise **ρ = +0.8198** (all
fifteen pairs positive, +0.743 to +0.876; Spearman–Brown reliability of the six-draw mean
+0.965). The matched null is the same quantity for the within-site donor swap, which inherits
the same structure from the reference readability profile while changing no site: it agrees at
**+0.1829**, an excess of **+0.637** for the site swap (Figure 3, right panel). Estimation
noise agrees at zero. **Changing the collection site changes which proteins are readable from
RNA, not how much signal there is**, and it changes them reproducibly. A per-protein
imputability ranking derived at one collection site does not transfer to another, and because
the mean is nearly unchanged, no summary statistic that averages over markers will reveal it.

Two qualifications belong with that number. The matched null is +0.18 and not 0, so the
excess, not the raw agreement, is the quantity we claim. And re-ordering is not peculiar to
site: the state arm re-orders the panel too (+0.3964, excess +0.511), about half as
consistently. The general behaviour of this estimator under transfer is to re-order the panel;
what distinguishes the site swap is that it does so both furthest and most reproducibly.

One relation runs through both vectors and is worth stating because it looks like an
explanation and is not. Markers that are more readable in the reference lose more across sites
(Spearman(reference r, site shift) = **−0.482**, 23% of the rank variance), which is the shape
regression toward the mean would take. But the within-site donor swap gives **+0.541** — the
opposite sign, on the same markers, against the same reference — and a ceiling or
regression-to-the-mean artefact cannot produce opposite signs in the two vectors. Why the
within-site swap carries a positive relation at all is not explained here and we did not
pursue it.

The extremes have a visible lineage structure — the largest losses are myeloid without
exception (PECAM1 −0.464, ITGAM −0.424, CLEC12A −0.413, CD33 −0.409, CD36 −0.368, CD64
−0.361) and the largest gains are lymphoid (CD27 +0.266, CD28 +0.262, CD22 +0.214, IL7R
+0.202, CD19 +0.185, CD20 +0.171). **We record this as an observation and do not test it**: it
is a hand-assigned label read off a post-hoc ranking. It is also exactly what the limitation
declared before arm S ran predicts, since that arm varies site *and* the local case mix of
that site, and it therefore supports no biological reading of the site gap.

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
5. **The gap is a re-ordering, and that is general.** Under transfer this estimator
   re-orders which proteins look readable rather than uniformly degrading them, for the state
   swap as well as the site swap; the site swap simply does it furthest and most
   reproducibly (§2.6).
6. **Even the null is site-dependent.** The within-site donor swap costs 0.02 at Newcastle
   and 0.17 at Cambridge (§2.5). A transfer gap read against a null measured at one site can
   be wrong about its own floor.

The practical consequence is a null that is currently missing from this literature. A
transfer-gap argument for a batch, cohort or state effect on protein imputability is
uninterpretable without a **within-study site swap** measured on the same estimator, the same
panel and the same geometry. Where site is not recorded — which is common — the gap cannot be
attributed at all. Concretely, we would add one scenario to the shift list that benchmarks of
this task now use [Li2025; LiuC2025]: *same study, same state, same panel, different collecting
centre*. On these data it would have moved the headline from a cohort effect to a site effect.

### 3.2 What we are *not* claiming

We are not claiming that site is biologically causal, and we are not claiming that
"collection site" names a mechanism. In a multi-centre CITE-seq study the site label indexes
the collecting hospital *and* everything nested inside it: the processing laboratory, the
library-preparation days, the 10x lanes, the sequencing runs, and the local case mix. Arm S
measures that bundle. For the practical claim that is enough — a nuisance term you cannot
decompose is still the largest one, and still the one no benchmark controls for — but nothing
here licenses reading the result as an effect of geography, or of any single one of those
components. Site in this cohort varies with the local case mix, and the two sites' COVID donors are not severity-matched; that ambiguity was
pre-declared as non-exculpatory, because a gap produced by a COVID→COVID query swap cannot be
read as disease state whichever of the two is doing the work. Nor are we claiming that the
surviving gaps are "disease state": the honest wording for them is **"state and/or cell-type
composition, with site held fixed"**, because the site-matched arm deliberately does not match
composition (matching it starves the query sets below the pre-registered cell floor).

We are not claiming the lineage structure in §2.6. The myeloid-down / lymphoid-up pattern at
the extremes of the site swap is an eyeball reading of a hand-assigned label on a post-hoc
ranking, reported because it is visible and because it is what the pre-declared site/case-mix
confound predicts. Testing it would need a pre-registered marker-to-lineage mapping, which we
did not do.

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

**5.6 The site arm is measured in one direction only.** Arm S transfers from a Newcastle
reference to a Cambridge query. The reverse was not run, and it cannot be run as a
like-for-like replicate: the arm needs four disjoint reference/yardstick donor sets plus a
query, Newcastle's 43 COVID donors accommodate that at K = 10 (4 × 10 = 40), and Cambridge's
36 do so only at K = 9 (4 × 9 = 36 exactly). Since the null falls with K, and since
Cambridge's within-site yardstick is the lower of the two (§2.5), a reverse arm would need
its own yardstick and would not be directly comparable to +0.3126. We therefore report the
site gap as directional, and regard the reverse arm as the first follow-up inside this cohort.

**5.7 A second recorded script defect.** `steps/x9_per_marker_site.py`, which produced the
§2.6 extracts, names its shift column `d_site` and logs it as "site swap" in **both** arms; in
arm K that column is the disease-state swap. The correction is stated in both frozen TSV
headers and in the verdict document. As with §5.5, the script was deliberately not edited
afterwards, so the file in the repository is byte-for-byte the one that produced the frozen
numbers; the label is to be fixed only together with a re-run.

**5.8 Composition is inside state, not downstream of it.** Cell-type composition moves with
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
run's own control values and exits non-zero otherwise. Section 2.6 is computed from `results/x9_per_marker_S.tsv` and
`results/x9_per_marker_K.tsv`, frozen extracts of the twelve x9 per-draw JSONs (each source
file's SHA-256 is in the headers), produced by `steps/x9_per_marker_site.py` on Kaggle
`g112211/fork-of-x9-pool` v1 (CPU, 27.4 s) and verified twice — the script aborts unless it
reproduces the frozen arm gaps, and the transcribed tables were re-checked independently,
reproducing +0.3126 and +0.1433 to 0.00e+00. The across-draw consistency figures in §2.6 and Figure 3 are computed from
`results/x9_draw_consistency_S.tsv` and `results/x9_draw_consistency_K.tsv`, frozen extracts of
the same twelve x9 per-draw JSONs (SHA-256 in the headers), produced by
`steps/x9_draw_consistency.py` on Kaggle `g112211/fork-of-x9-pool` v2 (CPU, 26.1 s) and
verified the same way: the script aborts unless it reproduces the frozen arm gaps, and the
transcribed tables were re-checked independently in a separate environment. Arm S reproduces
exactly; five of arm K's fifteen pairwise values reproduce only to 4e-4 because two markers
collide after the tables' six-decimal rounding in one draw, which is recorded in
`review/x9_draw_consistency_verdict_20261216.md` rather than patched.
`manuscript/figures/make_figures.py` asserts the x9 arm-S control values (+0.9825 / +0.6699)
and the across-draw agreements before drawing Figure 3. Both post-hoc analyses are **post hoc
and not pre-registered**, are labelled as such wherever they appear, and attach no verdict;
they changed no pre-registered number. No recorded run output was edited and
no frozen file was re-hashed at any point in this project.

## REFERENCES

Bibliography in `manuscript/references.bib`, 21 entries, every one resolved by DOI against
OpenAlex on 2026-12-16 through the reference-lookup tool. No reference in this draft was written
from memory; citation keys in the text are the keys in that file. Two entries are preprints and
are labelled as such ([Lance2022], [LiS2026]).

**Status of this draft:** v0.4 — v0.3 revised after a self-contained referee pass
(`review/v0_3_referee_pass_20261216.md`): every Table 1 figure re-checked against its verdict
document, every §2.6 statistic recomputed from the frozen extracts, both figures regenerated
byte-for-byte, then a hostile read of the claim. The pass changed no measurement. It fixed one
arithmetic error in the abstract (2.2×, not 1.7×, at matched sample size), one false
inequality in the §2.2 chain, one unsupported claim ("the same panel lot"), the abbreviated
pre-registration verdict strings in §2.5, and the stale version header and status block. It
added the Cambridge yardstick (§2.5, §3.1), the statement that "site" is an index and not a
mechanism (§1 abstract, §3.2), the single-direction limitation (§5.6) and the second recorded
script defect (§5.7). It added one new figure (Figure 3) and the
across-draw consistency test the hostile read demanded: the §2.6 re-ranking claim is now
supported against the noise explanation rather than only against the attenuation explanation,
at the cost of two qualifications the draft now carries (the matched null is +0.18, and the
state arm re-orders too).
v0.1, v0.2 and v0.3 are left frozen as separate files. Not yet written: author list, journal
target, and formatting to that journal's style.
