# Where a transfer gap lives: the site re-ranking of RNA-to-protein readability is in the query cells, and is not explained by antibody capture depth alone

**Draft v0.8 — 2026-12-23. Not submitted.** Every number below is traced to a recorded run and a
pre-registered read; see `review/` for the pre-registration, amendment and verdict document of
each experiment, `results/` for the frozen extracts, and `PROVENANCE` at the end of this file.
Three pre-registered looks were taken and all three are reported here, in order, including the
two that returned `inconclusive`. A fourth (p4, the transcript channel) was pre-registered and run
once, but its outputs were lost before being frozen; **no p4 number is reported anywhere in this
paper** — see §5.9 and `review/p4_run_status_20261222.md`.

**What changed, in three steps, all in one section.** A hostile referee pass on v0.1
(`review/v0_1_referee_pass_20261222.md`) found that ceiling normalisation moves the within-site
null almost as far as it moves the across-site primary. v0.1 had read the fall of the primary under
normalisation as the depth component being removed; **that reading is withdrawn and stays
withdrawn.** v0.2 withdrew it and offered a mechanism — that the fall is the ratio operator
re-weighting markers, independently of contrast. A second pass
(`review/v0_2_referee_pass_20261222.md`) refuted that mechanism from the same frozen tables and
located the fall in a between-set ceiling-difference term; v0.3 adopted that, and concluded that the
operator **over-corrects**, making the normalised primary a **lower bound**. A third pass
(`review/v0_3_referee_pass_20261222.md`) refuted *that*, again from the same tables, and its two
load-bearing findings were re-derived independently before being acted on: the split v0.3 relied on
is one member of a one-parameter family whose members disagree about which term carries the fall,
and the two correlations supporting "over-corrects" are forced by the sign of a divisor.

**v0.4 therefore stops replacing the mechanism and withdraws it.** §2.7 now claims no mechanism for
the fall and no direction for its bias; the "lower bound", the over-correction, and the explanation
of the negative within-site null are all withdrawn, and the fall is reported as real, frozen and
uninterpretable as a depth measurement. One claim is *added*, and it makes the paper's position
stronger rather than weaker: §2.4's **partial** correlation (+0.5024, CI [+0.3119, +0.6614]) is a
pre-registered, frozen, ratio-free depth removal that none of this bears on — v0.3 wrongly listed it
among the affected quantities and among the moves that could not help.

**v0.5 acts on a fourth pass, which is the first to leave §2.7's reasoning standing.**
`review/v0_4_referee_pass_20261222.md` (5 MAJOR, 10 MINOR, 5 NOTE) re-derived all of §2.7
independently and confirmed the withdrawal: withdrawing rather than replacing was the right move,
and no fourth mechanism is smuggled in. Its blocking findings are **propagation defects**, not
reasoning defects — §2.7 was rewritten for v0.4 and three dependent passages were not. v0.5 fixes
them: §2.5's null bullet and §5.5 still carried v0.3's withdrawn explanation of the negative
within-site null *verbatim*, contradicting §2.7 on the same page; §1.2 item 4 still sold §2.7 as a
refutation of the depth account that §2.7 explicitly disclaims. One finding is a **regression v0.4
introduced**: v0.4 strengthened the identity claim to "exact to ~10⁻¹⁶ on all 106 markers" while
*deleting* v0.3's disclosure that the identity holds for the pooled-order shift and not for p3's
per-draw-ratio primary. Re-derived here before acting: the algebraic identity is exact to
2.2 × 10⁻¹⁶, reproduces the pooled-order quantity to 4.8 × 10⁻⁷, and differs from p3's primary by
up to **0.0220**, 18.3 % of its sd. §2.7 now states that scope limit in the text. One substantive
addition: §2.4's partial correlation conditions on the *same estimated ceilings* that form the
divisor, which is incomplete adjustment and displaces it upward, so §5.7 reports +0.5024 as
qualified rather than as a point estimate — the claim that §2.7 does not bear on it survives, but
"untouched" was one word too strong. **The negative within-site null is now reported as an
unexplained observation everywhere it appears, the abstract included.**

**v0.6 acts on a fifth pass, which found that v0.5 had introduced two defects of its own in the
passages it rewrote by hand.** `review/v0_5_referee_pass_20261222.md` (5 MAJOR, 11 MINOR, 4
EDITORIAL, 7 NOTE) confirmed that v0.5's propagation was complete and correctly scoped, and that
§2.7 survives a fifth independent re-derivation. Its three blocking findings are all in what v0.5
*added*. (i) The "upper bound" label reached every **quotation** of +0.5024 and none of the
**inferences** that use its interval: §2.4 still rested half of the exclusion of
`reranking_is_capture_depth` on that statistic's lower bound, which is the one direction an upward
displacement voids. The exclusion is now carried explicitly by the pre-registered primary (+0.181)
alone, and no conclusion rests on the partial's lower limit. (ii) §2.4 had acquired a second,
106-marker
partial value traceable to no recorded run and to no pre-registered read — it existed only as a
scratch computation inside v0.4's referee document — and the pooling-order explanation given for it
was a category error, since the partial forms no ratio and has no pooling order. The number and its
explanation are **deleted**; the set mismatch is now disclosed as unquantified, because quantifying
it would be a further look. (iii) §5.7 signed the partial's bias as "known" on an independence
assumption this ceiling violates — the ceiling is a split-half of the same ADT counts that enter
`r_MF` — and against `review/p2_verdict_20261216.md`, which reaches the opposite conclusion about
the same statistic and was not cited. §5.7 now states the direction as expected but unproven, and
cites the verdict it disagrees with. Two further corrections: §2.7's within-site withdrawal is
restated on the **residual-identity** ground — that row is obtained as a residual and is therefore
an identity — rather than on "it is the same residual each time", which the spread printed beside it
refutes; the forced-sign argument carries the *across-site* correlations, not this row; and §3.1
item 2 no longer claims the converse its own preceding
sentence disowns.

**v0.7 acted on a sixth pass, which found that v0.6 had in turn introduced four blocking defects
of its own — one by pasting the fifth referee's suggested wording in without checking it, one by
discarding it and writing a worse sentence in its place.**
`review/v0_6_referee_pass_20261222.md` (5 MAJOR, 4 of them blocking, 11 MINOR, 4 EDITORIAL, 8 NOTE)
re-derived §2.7 in full from the frozen TSVs and reproduced every term; it also confirmed that p4
containment is complete, that the SHA-256s and byte counts in §2.9 match the files on disk, and that
v0.5's three blocking findings are substantively fixed. The defects v0.7 corrects are:

- **§3.1 item 2 had inverted p2's verdict and attributed the inversion to it**, reading "a large
  part
  of the re-ranking is demonstrably *not* ADT capture depth" where `review/p2_verdict_20261216.md`
  says "capture depth is **a large part** of the cross-site re-ranking and is demonstrably not all
  of
  it". Subject and predicate had been exchanged in the paper's favour, and the clause that followed
  contradicted itself. The verdict is now quoted **in full, including its closing clause** (v0.7
  restored the subject and predicate but stopped the quotation at "not all of it"; see the v0.8
  note below), and labelled as that document's
  qualitative reading of a primary whose own verdict component is `inconclusive`, so that it does
  not
  become the quantification item 3 and §3.2 withhold.
- **The untraceable 106-marker partial, deleted from §2.4 in v0.6, had been reprinted four digits
  and
  all in this changelog** — immediately after the guarantee on line 3 that every number traces to a
  recorded run. It appears in no `results/` file and in no `figure_values.json`; its only source was
  a
  scratch computation inside a referee document. The withdrawal is recorded here by description. **A
  number may enter this manuscript only from `results/` or `figure_values.json`; referee documents
  are
  a source of findings, never of numbers.**
- **§2.6 had acquired a clause making ceiling normalisation a precondition for reading the shift as
  "a property of the cells"**, which qualifies p1 — the headline — from inside a depth section, and
  contradicts §4.2's statement that ceilings are never substituted into the §2.2 primary, and the
  claims §2.2 and §3.2 rest on it. The cited §5.11 supports only the *biological* version of that
  claim, and the clause is
  now scoped to it.

One further correction: this changelog had described §2.7's within-site withdrawal as restated on
the
**forced-sign** ground. It was not, and could not be — the forced-sign argument carries the
across-site correlations; the within-site row is a residual and is withdrawn as an identity. The
changelog now names the ground the text actually uses.

**Two findings in the sixth pass were not acted on in the manuscript, and the reasons are recorded
so that a later pass does not spend a round re-opening them.** (i) The pass accepted §2.7's
across-site forced-sign ground exactly as printed — `r_MF(T) > 0` on 106 of 106, minimum
**+0.002187** — and made a separate point about the *within-site* analogue: had the restatement
v0.6's changelog claimed been made, it would have rested on `r_MF(S_D)`, which is negative on **5 of
the 106** primary markers (minimum **−0.196076**), so it would have held on 101 of 106 and not on
all of them. That is correct, and it is not a defect in §2.7, because §2.7 makes no within-site
forced-sign claim: it withdraws that row as a residual identity. Re-derived here from
`results/p1_model_free_S.tsv`: `r_MF(T)` is positive on all 107 markers, minimum +0.002187 (at
`AB_LAG3`), so §2.7's "106 of 106" stands as printed; `r_MF(S_B)` is negative on 5 (minimum
−0.137960) and `r_MF(S_D)` on 5 of the 106 primary markers, 6 of 107, the extra marker being
`AB_GGT1`, which p3's primary excludes. Should a within-site restatement ever be made it must be
stated at 101 of 106, with `ceiling_S_D`'s absence disclosed. The abstract, not §2.7, is where
`r_MF(S_B)`'s five negatives are disclosed. (ii) The same pass asked §5.7 for a warrant for calling
the partial's upward displacement "expected". §5.7 names the mechanism by which the independence
premise fails — error shared between covariate and correland — but that mechanism is not a ground
for the *sign*, and §5.7 says as much in the same sentence: the direction "is not established" and
the paper "offers no demonstration of its sign". The pass offered a ground from quantities already
frozen and already printed at §1 Q2 (`ceiling_shift` correlates +0.6534 with `d_mf_site` and +0.6828
with `d_site_totalvi`). We have left the sentence unsigned rather than adopt it, because nothing in
the paper rests on the direction; the decline is editorial, not a rebuttal. `ceiling_S_D`'s absence
from the frozen tables, also raised, is disclosed in §2.7, §3.2, the FIGURES note and the figure
script.

**v0.8 acts on a seventh pass, which found that v0.7's three defects were all in prose v0.7 wrote
by hand, and that the worst of them was in the changelog paragraph above — the paragraph whose
stated purpose was to stop a later pass "fixing" a non-error.**
`review/v0_7_referee_pass_20261222.md` (3 MAJOR, 2 of them blocking, 8 MINOR, 4 EDITORIAL, 6 NOTE)
re-derived §2.7 in full for the seventh consecutive time and every term reproduced; it re-confirmed
p4 containment, §2.9's hashes and byte counts, and the compute inventory. The three defects v0.8
corrects are:

- **v0.7's rebuttal of the sixth pass was itself wrong, and accused that pass of an error it did not
  make.** v0.7 wrote that the pass "read §2.7's forced-sign ground as resting on `r_MF(S_D)`" and
  that "the pass's count of 5 was `r_MF(S_B)`'s and its minimum was `r_MF(S_D)`'s". Neither is true.
  `review/v0_6_referee_pass_20261222.md` states the across-site ground correctly as `r_MF(T) > 0` on
  106 of 106, minimum +0.002187 — identical to §2.7 — and applies "101 of 106" to the *within-site*
  analogue, which does rest on `r_MF(S_D)`. Re-derived in this version from
  `results/p1_model_free_S.tsv`: on p3's 106-marker primary set `r_MF(S_D)` is negative on **5**
  with
  minimum **−0.196076**, so both of that pass's figures are that column's own and both are correct;
  `r_MF(S_B)` is also negative on 5, which is a coincidence of this panel and was mistaken for the
  source of the count. v0.7 re-derived the referee's numbers and not the referee's sentences. The
  accusation is withdrawn and the paragraph above now records what the pass said. Note also that
  v0.7 printed "negative on 6 of 107" as a figure attributed to a referee document, eighteen lines
  after the rule that referee documents are a source of findings and never of numbers; every figure
  in that paragraph is now re-derived from `results/` and the derivation is stated.
- **§3.1 item 2 quoted p2's verdict with the clause that withholds quantification cut off, and
  without an ellipsis.** The verdict reads "…demonstrably not all of it, **and this run cannot say
  how much of the remainder is real**"; v0.7 stopped at "not all of it" while this changelog
  certified the result as "quoted as written". The clause that was cut is the one refusing a share,
  and the truncation ran in the paper's favour under the heading "What we claim", eight lines above
  item 3's statement that the two looks bound the depth component from neither side. The verdict is
  now quoted in full, and the verb "license" is replaced: the two looks *establish* that both
  intervals lie above +0.15 and both cross +0.40, and the one-line reading is attributed to the
  verdict document rather than presented as what the looks license.
- **The PROVENANCE table's p3 row named a commit the emission run did not clone** and certified that
  the amendment was "pushed before run", which `results/PROVENANCE_p3.md` and this paper's own §4.6
  and §5.3 both contradict. The emission run cloned `b544c8b` (06:40:21) and ran 5 m 16 s; `003deae`
  is 06:44:30, about four minutes into it, and is the analysis run's HEAD. The cell now carries both
  commits and the timing, matching what §4.6 and §5.3 already said.

Everything the sixth pass raised below MAJOR had survived v0.7 untouched; v0.8 clears those too —
the mis-stated blocking count and mechanism, three mis-cited cross-references in the changelog
(§2.7 for a disclosure that is the abstract's, §4.3 for `ceiling_S_D`, §2.2 and §3.2 for a statement
only §4.2 makes), §2.6's necessity claim cited to a §5.11 that asserts only insufficiency, the
unlabelled 107/106 ceiling-shift means six lines apart, the status block still headed v0.5, a
variance ratio printed outside its own range, an ellipsis printed where nothing was elided, and
"two hours later" where the commit clock says an hour and a half. **The rule earned this round: a
paragraph written to defend the manuscript against a referee is itself unrefereed prose, and is the
most dangerous kind, because its purpose is to stop the next reader from checking it. Any rebuttal
of a referee finding must quote that finding and re-derive it in both directions before it is
printed.**

**Three unsupported positive claims have been withdrawn in succession, all from the same section,
and one over-strong qualification has been corrected — each found by a fresh-context reader and not
by the session that wrote it. What has survived all seven passes unchanged is p1's
estimate — the headline — which uses raw shifts and no ratio. The sixth pass found no defect in
§2.2, but it did find two passages elsewhere that had begun to qualify p1 from outside it, and both
were corrected in v0.7; the seventh found no defect in §2.2 either, and none of its three findings
touches a frozen number.**
No frozen output was edited, re-hashed or recomputed at any point; §2.7 is algebra on the frozen
per-marker tables and consumes no pre-registered look. v0.1, v0.2 and v0.3 stay on disk beside this
file, as do v0.4 through v0.7: withdrawals are recorded, not erased.

---

## Abstract

Methods that impute surface-protein abundance from single-cell RNA are benchmarked by *transfer*:
fit on one set of cells, score on another, and read the per-marker drop in agreement. A companion
study of one CITE-seq cohort (Stephenson et al., E-MTAB-10026) showed that swapping only the
**collection site** — COVID-19 donors on both sides, one hospital against another, inside one
study, one panel, one protocol — opens a gap of +0.313 against a within-site donor-swap null of
≈ 0, and that this gap is a **re-ranking** of which markers look readable rather than a uniform
loss: each marker moves ~2.9× its within-site null while the panel mean barely moves, and six
donor sets sharing no donors agree on the re-ranking at ρ = 0.82. That result leaves two
questions open, and both of them decide whether per-marker transfer numbers can be read at all.

**Does the re-ranking live in the query cells, or in the fit-here-score-there geometry?** We
re-measured per-marker readability with an estimator that has **no reference set, no fitting and
no transfer** — a cognate-transcript Spearman computed inside each query set — on exactly the
donor sets the transfer experiment used. It recovers the transfer estimator's per-marker site
shift at Spearman ρ = +0.724 raw, **+0.746** after correcting both vectors for their own
across-draw noise, 95% CI **[+0.622, +0.843]**, clearing a pre-registered +0.40 bound. The same
correlation computed on the matched **within-site** donor swap is +0.077. The ordering is a
property of the cells; the transfer design reports it rather than manufacturing it. Three
quarters of the transfer design's headline gap (+0.232 of +0.313) is recoverable with no model
at all.

**Is that re-ranking simply a change in per-marker antibody capture depth?** In the frozen
extract, the per-marker change in the ADT ceiling correlates with the per-marker site shift at
ρ ≈ 0.65–0.68 — 43–47% of the rank variance. We therefore pre-registered two successive looks
at depth. Normalising each marker's readability by its own ceiling leaves the two estimators
agreeing at ρ = **+0.369**, CI [+0.181, +0.537] (partial ρ = +0.502, CI [+0.312, +0.661], itself
incompletely adjusted — see below and §5.7); a
second look that added the two quantities the first lacked — the reliability of the normalised
estimator and its within-site null — gives disattenuated ρ = **+0.407**, CI [+0.215, +0.583].
Both looks **exclude** the strong hypothesis that the re-ranking *is* ADT capture depth (both
intervals lie entirely above the pre-registered +0.15 bound) and neither clears +0.40. We report
that pair **as the result**. The limit on *resolving* the remainder is **panel width**: 107 shared
markers — 106 after the ratio guard — give an interval 0.37 wide, and the normalised estimator's
across-draw reliability is already +0.959, so no further analysis of these markers will narrow it.
Width is a statement about power and is separate from where the point estimate sits; §2.7 declines
to put a direction on the latter, so the two limitations are reported separately and neither is
offered as a remedy for the other.

**We do not read the fall from +0.737 to +0.391 — measured on the 106 markers of p3's primary set,
not the 107 of the headline — as the depth component being removed**, and a
post-hoc analysis of the operator on the frozen tables is why (§2.7). Dividing by a per-set ceiling
can be split exactly into a same-denominator term and a remainder, but the split is a one-parameter
family: which term is charged with the fall depends only on which ceiling is written in the shared
denominator, moving the remainder's across-site contribution between −0.700 and −0.527 while their
sum stays fixed. The two correlations that would make the remainder look like an over-correction are
forced by algebra — target-set readability `r_MF(T)` is positive on all 106 markers (minimum
+0.0022; the reference-set `r_MF(S_B)` is *not*, being negative on 5), so the remainder's sign is
the ceiling shift's sign reversed on 106 of 106 — and the within-site row is a residual, hence an
identity. **We therefore claim no mechanism for the fall, and no direction for its bias**; the
normalised primary is not presented as a bound in either direction. Normalisation moves the two
contrasts by −0.346 and −0.297, a difference of **−0.049**, 95% CI **[−0.267, +0.158]**: an
underpowered calibration whose point estimate is in the direction a depth account predicts and whose
interval admits anything from no depth effect to most of the fall. The exclusion of the strong depth
hypothesis rests on where the intervals sit relative to +0.15, and is carried by the pre-registered
primary (+0.181) on its own. A ratio-free depth removal is also pre-registered and frozen: the
partial ρ = **+0.502**, CI [+0.312, +0.661], which conditions on an estimated ceiling shift and is
therefore incompletely adjusted, so it may be displaced upward by an unquantified amount (§5.7); no
conclusion here rests on its lower limit.
One observation in this paper is **unexplained**: the within-site null of the normalised estimator
is **−0.2159**, CI [−0.3888, −0.0327], excluding zero on the side its gate did not anticipate.
Three accounts of that sign have been offered across versions of this paper and all three are
withdrawn. We report it as an unexplained frozen observation rather than offer a fourth.

The depth effect is itself a **site** property: the mean per-marker ceiling shift is **+0.203**
across sites (100 of 107 markers captured more deeply at the other site) against **+0.016** for a
within-site donor swap — 13× larger in the mean. That ratio is descriptive and is not a
prediction about a rank statistic: two thirds of the across-site ceiling shift is common mode
(on the 106 markers of §2.7's decomposition: mean +0.2032, sd +0.1497) and therefore invisible to a
per-marker Spearman. Ceiling normalisation
removes the panel's *mean* shift (+0.0479 → −0.0059 pooling r then dividing, −0.0073 taking the
ratio per draw) and leaves its *dispersion* untouched (+0.0917 → +0.0909 and +0.0905
respectively — the first of each pair on 107 markers, the second on 106); we report that arithmetic
and, after §2.7, decline to read it as an attribution of
the mean to depth.
Throughout, **depth means ADT depth**: the ceiling is a split-half of the antibody counts only,
and the transcript channel both estimators read has no depth statistic anywhere in this study.

---

## 1. Introduction

A transfer gap is the workhorse evaluation of RNA-to-protein imputation [Stoeckius2017; Hao2021;
Zhou2020; Gayoso2021; Lakkis2022; Chen2024; Liu2025a]: fit a model on one group of cells, score
it on another, and read the per-marker correlation between predicted and measured abundance.
Benchmarks of the family evaluate degradation under sample, tissue, state and protocol shift
[Li2025; Lance2022], and a companion study of ours adds the arm those designs omit — a
within-study swap of the **collection site**, with disease state, antibody panel, protocol and
study held fixed — and finds it to be the largest term, 2.2× the disease-state gap measured at
the same sample size.

The companion study's sharpest finding is not the size of that gap but its **shape**. Across a
site swap, each marker's readability moves about 2.9× as far as it moves across a within-site
donor swap, while the mean change stays near zero: *which* proteins look imputable changes, and
the panel average does not. That re-ordering reproduces across six donor sets sharing no donors
(mean pairwise ρ = +0.82 against +0.18 for the matched within-site null), so it is not estimation
noise. The practical consequence is severe — no statistic that averages over a panel can see it,
and a per-protein imputability ranking derived at one collection site does not transfer to
another — and it rests on an estimator whose own geometry is under suspicion.

This paper asks the two questions that decide what that re-ranking is.

**Q1. Where does it live?** Two possibilities with opposite consequences. *In the cells:* the
query donors genuinely differ in which proteins their RNA predicts, the transfer estimator is
faithfully reporting it, and per-marker transfer numbers are real measurements of a site-specific
state. *In the procedure:* fitting on one donor set and scoring another manufactures a
reproducible marker ordering that is a property of the fit, not of the query cells — in which
case per-marker conclusions from this design are artefacts however reproducible they look, and
reproducibility across draws, the check a referee asks for, does not detect it.

**Q2. Is it depth?** The ADT ceiling of a marker in a set of cells is the largest rank
correlation the assay can support given how many molecules were actually counted. `r_MF` has two
count channels and this ceiling covers one of them; the transcript-side channel is untested here
and is carried as a limitation (§5.9), so "depth" in this paper means **antibody capture
depth**. If one site
captures a marker more deeply, that marker becomes more readable there for a reason that has
nothing to do with whether its transcript predicts its protein. The companion study's own frozen
secondaries put Spearman(ceiling shift, site shift) at +0.653 and +0.683 — 43–47% of the rank
variance shared with a purely technical quantity. This is the first thing a referee asks, and it
threatens the companion result and this one together.

### 1.1 Related work

The methods literature is surveyed in the companion study and is not repeated. Two strands bear
directly on the present questions.

**Reference-free readability.** Correlating a protein with its own cognate transcript is the
oldest and weakest measurement in this area, and it is usually reported as a motivating
observation rather than used as an instrument. We use it here precisely *because* it is weak: it
has no reference set, no latent space, no fitted map, and therefore cannot express any property
of the fit-here-score-there geometry. A positive agreement between it and a trained transfer
estimator is strong evidence; a negative one is ambiguous between "the model invented the
ordering" and "the reference-free estimator is too noisy to see it". We pre-registered that
asymmetry before running, and the verdict landed on the strong branch.

**Depth and ceilings in ADT data.** That antibody-derived tags carry per-marker, per-batch
counting-depth structure is well established, and dedicated normalisation exists to harmonise it
across studies [Zheng2025]; calibration work on the same transcript-to-protein mapping finds one
intercept per sample absorbing 74–90% of between-sample variance [LiS2026]. The split-half
ceiling we divide by is the within-study, within-marker version of that correction. What is new
here is not the correction but the **decomposition**: asking how much of a reported transfer gap
survives it, under a pre-registered bound, with the matched within-site null measured on the same
normalised scale.

### 1.2 What this paper adds

1. A **reference-free replication** of a transfer estimator's per-marker site re-ranking on the
   identical donor sets (ρ_corrected +0.746, CI [+0.622, +0.843]), with the matched within-site
   null at +0.077. This is the control that distinguishes a measurement from a geometry.
2. A **two-look, pre-registered depth decomposition** that excludes the strong depth hypothesis
   twice, with estimators of different error structure, and clears neither +0.40 bound — reported
   as the finding rather than resolved by a third look, which the pre-registration forbids.
3. The observation that **ADT capture depth is a site property**, 13× larger across sites than
   within, and that normalising by it removes the panel's mean shift while leaving its dispersion
   intact.
4. A **post-hoc audit of the normalisation operator itself** (§2.7), whose result is a
   **withdrawal**: the fall of the primary under ceiling normalisation is real and frozen but
   **cannot be read as a depth measurement in either direction**, because the exact split of the
   operator is a one-parameter family and the correlations that appeared to interpret it are
   forced by algebra. It is *not* a refutation of the depth account — nothing in that account
   predicts how far a correlation moves — and it does not touch the exclusion of the strong depth
   hypothesis, which is decided by where an interval sits. Three successive versions of this paper
   asserted a mechanism here and each was wrong on its own frozen numbers; we report that history
   rather than a fourth mechanism.
5. A reproducibility statement stronger than this area's convention: the primary estimator was
   re-run from a fresh clone in a second session about an hour and a half later and reproduced
   **byte for byte**,
   bootstrap intervals included (identical SHA-256 on both outputs).

---

## 2. Results

### 2.1 Design

All three experiments run on the **same six disjoint donor draws** the companion study's site arm
used (K = 10 donors per side, Newcastle → Cambridge, query sets cut to that study's recorded cell
floors: 29,612 / 31,814 / 34,432 / 28,296 / 20,035 / 30,664 cells, with the reference-site query,
the within-site null query and the other-site query equal in size in every draw), on the identical
107-marker panel in the identical order. Each experiment's read — thresholds, verdict strings,
guards, the single-run rule — was written to `review/*_prereg.md` and pushed to the public
repository **before** the corresponding run was launched, and the verdict documents apply those
rules verbatim. Where a pre-registration was not blind, it says in its own text exactly which
numbers were in view when it was written; those declarations are reproduced in §5.

### 2.2 A reference-free estimator recovers the transfer re-ranking (p1)

For each marker *m* and query set *Q* we compute

    r_MF(Q)_m = Spearman( log1p( Σ_{g ∈ G(m)} counts_g ), log1p( ADT counts_m ) )  over cells of Q

with `G(m)` the cognate gene set frozen in the companion study's marker decision table (sets of
size 1–3). There is no reference set, no model and no transfer. Per-marker values are pooled over
the six draws by Fisher z, the same pooling the transfer arm uses, and the site shift is
`d_MF_site = r_MF(T) − r_MF(S_B)`.

| | |
|---|---|
| construct gate — Spearman(model-free r on S_B, transfer r on the same query) | **+0.7449** (gate > +0.30) — passes |
| stability gate — across-draw reliability of `d_MF_site` (Spearman–Brown, six draws) | **+0.9753** (mean pairwise ρ +0.8683; gate > +0.30) — passes |
| **primary** ρ(transfer `d_site`, model-free `d_MF_site`), raw | **+0.7240** |
| **primary, disattenuated** | **+0.7464**, 95% CI **[+0.6224, +0.8431]** |
| pre-registered bound | CI entirely above +0.40 → `reranking_is_in_the_cells` |
| **verdict** | **`reranking_is_in_the_cells`** |

15 of 15 draw pairs were usable in both arms and 0 of 10,000 bootstrap resamples were skipped.
Disattenuation divides by √(rel_transfer × rel_MF) with rel_transfer = +0.9647 frozen from the
companion study and rel_MF = +0.9753 measured here; the correction is small because both vectors
are highly reliable, and it is the point of the design — an uncorrected low correlation cannot
distinguish "the model invented the ordering" from "the reference-free estimator is too noisy to
see it".

**The ordering totalVI reports is a property of the query cells.** The companion study's
re-ranking survives the one check that could have made it an artefact of transfer geometry.

Two secondaries carry nearly as much weight as the primary:

- **Model-free gap +0.2319** against the transfer gap's +0.3126. Three quarters of the transfer
  design's headline number is recoverable with no model at all.
- **Mean shift +0.0479 against mean |shift| +0.0917**, and a within-site mean |shift| of +0.0136.
  The re-ranking-rather-than-attenuation signature the companion study found in the trained
  estimator appears in the reference-free one too, on the same markers.

### 2.3 The null contrast that makes §2.2 mean anything

The same correlation computed on the **within-site donor swap** — identical estimators, identical
pooling, no site change — is **+0.0772**. *Recomputation note:* this pairs `d_mf_within` of
`results/p1_model_free_S.tsv` against `d_within_site_totalvi`, which lives in
`results/p3_normalised.tsv`; p1's own table does not carry the within-site transfer shift, and
pairing `d_mf_within` against p1's across-site `d_site_totalvi` instead gives +0.1058, which is a
different and meaningless quantity. The two estimators do not share a generic donor-swap
artefact; their agreement is specific to the site contrast. This control was pre-registered to be
read *alongside* the primary rather than after it, because a high primary with a high null would
have meant only that both estimators inherit structure from the same reference readability
profile.

### 2.4 ADT capture depth: the strong hypothesis is excluded, the remainder is not resolved (p2)

The ceiling of marker *m* in set *Q* is a split-half reliability of that marker's own counts —
binomially halve the counts, correlate the halves on the log1p scale, and step the result back up
to full depth by Spearman–Brown. Normalised readability and its site shift are

    n_MF(Q)_m = r_MF(Q)_m / ceiling(Q)_m ,   d_norm_site_m = n_MF(T)_m − n_MF(S_B)_m

| statistic | ρ | 95% CI | pre-registered component |
|---|---|---|---|
| **primary** — ρ(`d_norm_site`, transfer `d_site`), 107 markers | **+0.3687** | **[+0.1809, +0.5370]** | inconclusive |
| **secondary** — the companion primary with ceiling shift partialled out | **+0.5024** | **[+0.3119, +0.6614]** | inconclusive |
| reference — the unnormalised primary of §2.2 | +0.7240 / +0.7464 corrected | [+0.6224, +0.8431] | — |

**Verdict `depth_decomposition_inconclusive`.** Both intervals cross +0.40 from below, so
`reranking_survives_depth_normalisation` was not earned; both lie **entirely above** +0.15 (lower
bounds +0.181 and +0.312), so `reranking_is_capture_depth` is **excluded** — and see §5.7: the
second of these two lower bounds is the partial's, which is expected to be displaced upward, so
**the exclusion is carried by the primary on its own** (+0.181), with p3's disattenuated +0.215
beside it. The verdict document's two-component reading is reproduced here as frozen; this paper
does not lean on the partial's lower bound. An identity check recomputed the two frozen
ceiling–shift correlations from the extract with 0.0 absolute deviation before any new statistic
was computed, and the ratio guard dropped no marker. One scope note on the secondary, because §2.8
and §3.1 juxtapose it with p3's +0.4067: it is computed on **all 107** markers, as
`review/p2_prereg_depth_20261216.md` specifies, and forms no ratio, so it has no pooling order and
is **not set-matched** to p3's 106-marker per-draw-ratio primary. How much of the gap to +0.4067 is
the marker set and how much is the construction is **not quantified here**, because quantifying it
would be a further look at these markers.

The descriptive half of this experiment carries **no pre-registered threshold and is not a
verdict**; v0.1 quoted a slogan from it in the abstract and that has been removed. The arithmetic
itself stands: **100 of 107 markers are captured more deeply at the other site**, mean ceiling
shift **+0.2027**, and normalisation moves the *mean* site shift from **+0.0479 to −0.0059**
while the *dispersion* does not move at all (+0.0917 → +0.0909). What it licenses is narrow — the
operator removes a panel-level offset and does not compress the spread — and in particular it does
not establish that the offset it removes *is* depth. §2.7 is why.

### 2.5 The second look, with the two quantities the first lacked (p3)

p2's primary was a raw Spearman and therefore a lower bound: the across-draw reliability of the
normalised estimator could not be computed from the frozen file, which holds pooled per-marker
values only, and the normalised estimator had no within-site null. Inspection of the p1 script
showed that it already computed per-draw correlations and ceilings for all three sets internally
and wrote only the pooled columns — an **output gap, not a measurement gap**, closed by adding a
`--per-draw-out` flag (+25 lines, nothing deleted) and re-running on CPU.

| | value | 95% CI |
|---|---|---|
| primary, raw | +0.3909061 | — |
| **primary, disattenuated** | **+0.4066816** | **[+0.2154467, +0.5827407]** |

**`depth_decomposition_inconclusive`, a second time.** The point estimate now sits +0.0067 above
the +0.40 bound and the interval still straddles it. The depth hypothesis is excluded a second time
and more firmly (lower bound +0.215 against the +0.15 bound).

Its gates are results in their own right:

- **Stability.** `rel_norm` = **+0.9587** (15 of 15 draw pairs), against +0.9753 for the
  unnormalised estimator. **Ceiling normalisation costs almost no reproducibility** — the
  instrument is not the bottleneck.
- **Construct.** +0.6460 (gate +0.30), against +0.7449 unnormalised. The drop is real and is
  reported rather than smoothed over.
- **Null.** Spearman(normalised within-site shift, transfer within-site shift) = **−0.2159**,
  CI **[−0.3888, −0.0327]**, against a +0.30 gate: the normalised estimator and the transfer
  estimator do **not** share a donor-swap artefact, which was p2's own declared largest hole.
  Reported rather than glossed: that interval **excludes zero on the negative side**, where the
  unnormalised null of §2.3 sat at +0.0772. A mild *anti*-correlation in the within-site contrast
  is not the signature a shared artefact would leave, but it is not a clean zero either. It must
  not be described as "approximately zero". v0.1 reported the sign as unexplained and v0.2 offered
  an
  account that its own referee pass refuted (v0.2's account turned on additive noise attenuating a
  near-zero correlation toward zero rather than through it; see §5.5 for why that does not settle
  the sign for every kind of noise, in particular not for split-half ceiling estimation error). v0.3
  in turn offered the between-set
  ceiling-difference term as the pathway the tables do support, citing its **−0.4817** against the
  transfer within-site shift. That account is **withdrawn** (§2.7): within site that term is
  recoverable only as the residual `d_norm_within − t1`, so `t1 + t2 ≡ d_norm_within` holds by
  construction and the correlation is the null rewritten, not a second witness to it. Split-half
  ceiling estimation error also lands wholly in that residual and is not covered by v0.2's
  additive-noise simulation. **The sign of this null is therefore an unexplained observation.** It
  is frozen, it clears the pre-registered gate in the direction the gate was set for, it excludes
  zero on the side the gate did not anticipate, and this paper offers no account of why.
- **Ratio guard.** One marker was dropped by name, `AB_GGT1`, with 3 usable draws against the 4
  required — the same marker the companion study logged as having a constant cognate sum in three
  of six draws. The other 106 have all six.

**Pooling order, reported side by side as the amendment requires.** Pooling r and dividing by
pooled ceiling gives ρ_raw = +0.36870824271635416, identical to p2's frozen value; taking the
ratio per draw and averaging gives +0.39090611381212687. The order change is worth +0.022 and is
reported, not absorbed. That p2's primary is reproduced to the last digit by a different script
reading a different file is a transcription check across 1,926 marker-draws.

### 2.6 Capture depth is a property of the site, not of the donors

| contrast | mean ceiling shift | markers captured more deeply |
|---|---|---|
| **other site − reference site** | **+0.2027** | 100 of 107 |
| **within site, different donors** | **+0.0158** | 70 of 107 |

The depth difference is **13× larger across sites than within**, on the same panel, the same
protocol and the same study. Whatever the ceiling is tracking is **predominantly, not exclusively**,
a property of where the blood was collected and processed rather than of which donors happened to be
drawn — which is why it has to be normalised away before the remainder can be read as a
*biological* property of the cells — and §5.11 is why removing it would still not be enough. That
requirement falls on the biological reading
alone and not on §2.2's primary, into which no ceiling is substituted (§4.2). §2.7 and §5.11 are
in any case the reasons this paper does not take that last step, and §5.10 names a non-biological
alternative no contrast here can exclude. Two qualifications belong here rather than three pages
later. The 13× is a ratio of
**means**, and a mean is common mode: two thirds of the across-site shift is common mode
(on the 106 markers of §2.7's decomposition: mean +0.2032, sd +0.1497,
mean²/(mean²+var) = 0.648; the table above is on all 107, mean +0.2027, sd +0.1491), and a
per-marker rank statistic sees only the
remaining third, so this ratio is not a prediction about how far a correlation should move. And the
within-site ceiling difference, small as its mean is, is **not** small per marker — the per-marker
spread is what a rank statistic sees. v0.3 cited §2.7 here as showing that this spread is what
carries the within-site contrast to −0.22; that reading is withdrawn (§2.7), and the within-site
null's negative value remains unexplained rather than explained.

### 2.7 Ceiling normalisation moves both contrasts; no term of the operator can be charged with the fall

**Post-hoc. Not pre-registered, declared as such.** This section has now been wrong twice, and the
record of both is kept here rather than quietly repaired. v0.2 reported the table below, withdrew
v0.1's depth attribution on the strength of it — correctly — and attributed the fall to the ratio
operator re-weighting markers irrespective of contrast; that mechanism was refuted. v0.3 replaced
it with a second mechanism: that the operator acts through the ceiling-difference term and
*over-corrects*, so that the normalised primary is a lower bound. **That mechanism is withdrawn
here too.** What replaces it is not a third mechanism but a negative result: the decomposition v0.3
relied on is one member of a one-parameter family, the members disagree about which term carries
the fall, and the correlations v0.3 read as evidence of over-correction are forced by algebra.

**The observation, which stands.** Normalisation moves both contrasts, and by similar amounts:

| contrast | unnormalised ρ | normalised ρ | change |
|---|---|---|---|
| **across site** (the primary) | +0.7373 | +0.3909 | **−0.3464** |
| **within site** (the null) | +0.0814 | −0.2159 | **−0.2973** |

Both rows are on the 106 markers of p3's primary, so they are directly comparable; the across-site
unnormalised value is +0.7373 rather than §2.2's +0.7240 only because `AB_GGT1` is dropped. The two
changes differ by **−0.0491**, 95% CI **[−0.2665, +0.1580]** (bootstrap over markers, 10,000
resamples, seed 20261216, the seed every interval in this paper uses). Figure 4 shows the two
contrasts as near-parallel lines.

**What that comparison is and is not.** It is an attempt to calibrate the operator against a
contrast with less depth in it, and it is **underpowered**: the point estimate lies in the
direction a depth account predicts and the interval admits anything from no depth effect at all to
most of the fall. It is *not* a refutation of the depth account. Nothing in the depth account
predicts how far a correlation moves: §2.6's 13× is a ratio of means, and a per-marker Spearman
cannot see a common mode.

**Why the operator cannot be decomposed into an informative part and a depth part.** Write the
normalised site shift with the two denominators separated over an arbitrary shared denominator `d`:

    d_norm_site = (r_T − r_B)/d  +  [ (r_T/c_T − r_B/c_B) − (r_T − r_B)/d ]  ≡  t1 + t2

For *any* choice of `d` this is an **algebraic** identity in `r_T/c_T − r_B/c_B`, exact to
2.2 × 10⁻¹⁶ on all 106 markers (`d = c_B`, with `t2` in its closed form `r_T(1/c_T − 1/c_B)`;
5.6 × 10⁻¹⁷ with `t2` taken as the remainder, for each of the three `d` below), with `t1` the
same-denominator term (cross-marker re-weighting
only) and `t2` the remainder. One scope limit belongs here and not in a footnote: the quantity the
identity reproduces is the **pooled-order** normalised shift (pool `r`, then divide), which it
matches to 4.8 × 10⁻⁷. p3's primary takes the **ratio per draw and then averages** (§4.4), and
against *that* vector the same sum differs by up to **0.0220**, i.e. **18.3 %** of its standard
deviation (0.1204) — which is also why `t1 + t2` correlates with the transfer shift at +0.3920
where p3's primary gives +0.3909. §2.7 is therefore algebra on the pooled-order sibling of the
primary, not on the primary itself, and every statement below inherits that limit. v0.3 took `d =
c_B`,
in which case `t2` is exactly the between-set ceiling difference `r_T(1/c_T − 1/c_B)`, and reported
that `t1` alone *raises* the across-site agreement while `t2` carries the whole fall. Both halves of
that reading are artefacts of the choice of `d`:

| `d` | across: `t1` alone | across: `t1 + t2` | within: `t1` alone | within: `t1 + t2` |
|---|---|---|---|---|
| `c_B` (v0.3's) | +0.7757 | +0.3920 | +0.0733 | −0.2159 |
| `c_T` | +0.7491 | +0.3920 | +0.0963 | −0.2159 |
| `(c_B + c_T)/2` | +0.7681 | +0.3920 | +0.0837 | −0.2159 |
| **attribution spread** | **0.0266** | **0 (invariant)** | **0.0230** | **0 (invariant)** |

The sum is invariant, as an identity must be. The charge laid against `t2` is not: across site,
`t2` alone gives **−0.7001, −0.5273 or −0.6309** depending only on which ceiling is written in the
denominator of `t1` — a spread of **0.1728**, against **0.0266** for `t1`. The two terms are not
independent pieces of the operator but a near-cancelling pair, Spearman(`t1`, `t2`) = **−0.8118**,
with var(`t1`) = 0.0448 and var(`t2`) = 0.0318 against var(`t1` + `t2`) = **0.0146** — each term
carries 3.1 and 2.2 times the variance of their sum respectively. "The entire fall is `t2`" is
therefore a
statement about a bookkeeping choice, not about the operator.

**The two correlations v0.3 read as over-correction are algebraically forced.** `r_T` is positive on
all 106 markers (minimum +0.002187), so `sign(t2) = −sign(c_T − c_B)` on **106 of 106** by algebra
alone, whatever the data. ρ(`t2`, ceiling shift) = **−0.8013** is therefore close to a sign
identity. And ρ(`t2`, transfer site shift) = **−0.7001** is this paper's own frozen
ρ(ceiling shift, transfer site shift) = **+0.6828 on all 107 markers** (§1 Q2,
`p2_summary.json`) and **+0.6812** on p3's 106-marker primary set (earlier versions attributed the
107-marker value to §2.4, which reports
**+0.6828** on all 107) with the sign flipped by the reciprocal:
replacing `r_T` with its panel mean still gives **−0.6293**, so `r_T` carries almost none of it.
Neither correlation is evidence that the operator over-corrects; both are what a divisor does to the
sign of a quantity it divides by. An exactly correct depth removal would display the same two signs.

**The within-site row is an accounting identity, not a second witness.** No frozen table carries
`ceiling_S_D`, so within site `t1` is `d_mf_within/d` and `t2` is obtained as the *residual*
`d_norm_within − t1`. Then `t1 + t2 ≡ d_norm_within` by construction, to 10⁻¹⁸, and `t2`'s apparent
stability across `d` (spread **0.0087**, against 0.0230 for `t1`) is mechanical rather than
evidential: it is a residual recomputed against a shifting `t1`, so its near-constancy is a property
of that arithmetic rather than a measurement. It is **not** the same residual each time — ρ(`t2`,
within-site transfer shift) is −0.4817 / −0.4813 / −0.4900 for the three `d` — and the withdrawal
below does not rest on its being so. v0.3 presented this row as the systematic pathway
that explains §2.5's negative null. It is not a pathway; it is the null rewritten. Split-half
ceiling estimation error also lands wholly in this residual and is not covered by the additive-noise
simulation v0.2 used.

**What follows.**

- **No mechanism is claimed for the fall.** The fall is frozen, reproduces, and is not attributable
  from these quantities. v0.1's depth attribution stays withdrawn — now for the strongest of the
  three reasons offered so far: not that it was asserted without a mechanism, and not that the
  mechanism was the wrong one, but that **no attribution is available** from the operator's algebra.
- **The "lower bound" claim is withdrawn.** It derived from over-correction, which is withdrawn
  above; and its own justification — that an inserted term anti-correlated with the target can only
  depress the association — is contradicted by the within-site row, where the same construction
  carries +0.0733 to −0.2159, a depression larger than the entire signal, straight through zero. The
  direction of the bias is unknown, and the sign would follow only if the true depth contribution
  were ≈ 0, which §3.2 explicitly declines to assume.
- **The exclusion of the strong depth hypothesis is unaffected.** It turns on where the normalised
  intervals sit relative to +0.15, not on how far the correlation fell, and both looks are reported
  as they were. It is neither strengthened nor weakened by this section.
- **A non-divisor depth removal already exists in this paper, and it is pre-registered.** §2.4's
  partial Spearman — the p1 primary with the ceiling shift partialled out, specified in p2's
  pre-registration as "the same p1 primary with depth removed; **it uses all 107 markers**, no
  ratio and no guard, so it is the robustness check on the primary rather than a second question" —
  is
  **+0.5024, CI [+0.3119, +0.6614]** on all 107 markers. It is frozen, it predates every version of
  this section, and it is not subject to any of the above, because it never forms a ratio. Where
  this
  section bears on "the normalised quantities", it does not bear on that one. It is not thereby
  *unqualified*: it conditions on the same two estimated ceilings that form the divisor, which is
  incomplete adjustment rather than variance inflation and is **expected, though not established, to
  displace it upward** (§5.7). That is a separate limitation reached by a different route, and it is
  the reason v0.4's word "untouched" has been dropped.
- **It does not touch p1.** §2.2's primary uses raw, unnormalised shifts and no ratio. The headline
  does not pass through this operator and its estimate has now survived seven hostile passes
  unchanged. The sixth pass found §2.6 qualifying it by a side door; see the v0.7 note above.
- **It was reachable from v0.1 and we did not reach it, three times.** Every number in this section
  was in the frozen tables before any referee pass. v0.1 read the fall as a depth component; v0.2
  blamed re-weighting; v0.3 blamed the ceiling-difference term. Each version "fixed" its
  predecessor's error in the same section and introduced a new one of the same kind — an
  interpretation of frozen numbers that the arithmetic did not support. All three are recorded above
  rather than presented as planned.

Correcting the operator — estimating a depth contribution and subtracting it — needs the per-draw
ceilings of the second reference-site set, which were never written out, and on these 107 markers a
new estimator on this question is forbidden by p3's single-run rule (§2.8). The pre-registered
partial correlation is the depth removal available here; a divisor-free re-derivation belongs to a
different cohort pair.

### 2.8 What is unsettled, and why a third look would not settle it

Two pre-registered looks, the second with measurement error removed, landed on the same side of
the same threshold with an interval 0.37 wide. **That width is set by the panel** — 107 shared
markers, 106 after p3's ratio guard — not by the estimator: `rel_norm` is +0.9587, so there is
almost no attenuation left to remove, and
bootstrap resampling is over markers. Analysing these markers again — a third estimator, a
different pooling, a further re-weighting — cannot narrow it, and p3's pre-registration forbids a
third look at this question on this panel. One move must be excluded from that list: a **partial**
correlation is not a further look to be taken, because it was already pre-registered in p2, run
once, and frozen (§2.4, ρ = +0.5024, CI [+0.3119, +0.6614]). v0.3 listed it among the moves that
cannot help; that was wrong. It does not narrow the interval either — its width is set by the same
panel — but it is the one depth removal here that forms no ratio, and §2.7 does not bear on it.
It is not unqualified: it conditions on an estimated ceiling shift, which is incomplete adjustment
and may displace it upward by an unquantified amount (§5.7). The honest statement of the result is
therefore about
power: **what survives depth normalisation is bounded away from zero and not resolvable to the
+0.40 bound on a 107-marker panel.** Widening the panel means a different cohort pair; the
crosswalk for this pair is already near its ceiling at ~122 shared targets.

### 2.9 Byte-identical reproduction

The second CPU run re-executed the §2.2 estimator from a fresh clone of the repository in a
separate session about an hour and a half later — the outputs of the first run were frozen behind
`258ecbe` at 05:01:45 UTC and the second run's notebook cloned `b544c8b` at 06:40:21, kernel
sessions 383549030 and 383584886 respectively (`results/PROVENANCE_p1_v5.md`,
`results/PROVENANCE_p3.md`) — and re-emitted its two outputs. **That second run was p3's emission
run** (§2.5, Kaggle v6): its only diff against v5 was the `--per-draw-out` flag, which adds a file
and touches nothing else, so reproducing p1's two outputs byte-identically was p3's own tier-1
identity gate rather than a separate experiment. `results/PROVENANCE_p1_v5.md` closes with "That
re-run has **not** been done", which was true when p1 was frozen an hour and a half earlier and is
superseded by the gate recorded in `results/PROVENANCE_p3.md`; as with that file's HEAD
discrepancy, the correction is recorded here and the frozen file is not edited. Against the copy
frozen from the
first run: `p1_model_free_S.tsv`, 9,913 bytes both times, SHA-256 `aae69b86…77d3c5` both times;
`p1_summary.json`, 2,631 bytes both times, SHA-256 `b8a5de81…95df1a` both times. **Byte for byte,
bootstrap confidence intervals included.**

---

## 3. Discussion

### 3.1 What we claim

For this estimator family, on this cohort and this site pair:

1. **The per-marker site re-ranking is in the query cells.** An estimator with no reference set
   recovers it at ρ_corrected +0.746 while the matched within-site null stays at +0.077. The
   companion study's re-ranking is a measurement, not an artefact of fitting here and scoring
   there. Equally: three quarters of its headline gap needs no model, so a reader who distrusts
   the deep model can reproduce most of the effect with a correlation.
2. **The strong depth hypothesis is excluded; the remainder is not resolved.** Two
   pre-registered looks, with different error structures, both put the depth-normalised
   association entirely above +0.15, so the re-ranking is **not** simply ADT capture depth. What
   neither look earned is the +0.40 bound, so we do not claim the converse — that depth is
   immaterial. What the two looks establish is narrower still: both intervals lie entirely above
   +0.15 and both cross +0.40. `review/p2_verdict_20261216.md`'s own one-line reading of that pair
   is quoted here in full, as that document's qualitative reading and not as this paper's
   quantification — **capture depth is a large part of the cross-site re-ranking and is
   demonstrably not all of it, and this run cannot say how much of the remainder is real** — of a
   primary whose own verdict component is `inconclusive`. The share depth carries is withheld in
   item 3 below. ADT depth is also only one of two depth pathways in this estimator, and the only
   one this paper measures; the transcript channel is not measured here (§5.9).
3. **ADT depth is itself a site effect, and how much of the re-ranking it carries is not
   quantified here.** The ceiling shift is 13× larger across sites than within in the mean, so a
   per-marker transfer reading taken without a per-marker, per-set ceiling is reporting a mixture
   with a technical term in it. How large that term is we do not know, and dividing by a ceiling
   does not tell us: §2.7 shows the fall of the correlation under normalisation cannot be read as
   that term's size, and — after the third referee pass — cannot be signed either, so it bounds the
   depth component from neither side. The one depth removal here that forms no ratio is §2.4's
   pre-registered partial correlation, +0.5024, CI [+0.3119, +0.6614], which conditions on an
   estimated ceiling shift and is therefore incompletely adjusted, so it may be **displaced upward
   by an unquantified amount** (§5.7). It is
   a second frozen reading of the same question, not a quantification of the technical term.
4. **The residual is bounded, not resolved, and the bound is the panel.** We state the pair of
   `inconclusive` verdicts as the result. This is what the pre-registrations were written to make
   possible: two looks at one question, both reported, neither upgraded.

### 3.2 What we are not claiming

- **Not that depth is irrelevant.** The strong hypothesis is excluded; a substantial depth
  contribution is not. The point estimate after normalisation is roughly half the unnormalised
  one.
- **Not that the reference-free estimator is a better instrument.** It is deliberately the
  weakest estimator measuring this construct. Its agreement with the trained one is informative in
  one direction only, as pre-registered: a positive result is strong, a negative one ambiguous. No
  reading of these experiments may upgrade a negative branch into "the model made it up".
- **Not a retraction or a weakening of the companion study.** A capture-depth effect located in
  the query cells is still located in the query cells, which is what §2.2 asked about. §2.4–§2.5
  constrain the *interpretation* of the shift, not its existence or its reproducibility.
- **Not a biological reading of the site effect.** "Site" is an index for the collecting centre
  and everything nested inside it — processing laboratory, library and sequencing batch, local
  case mix. Nothing here identifies a mechanism, and the lineage structure the companion study
  observed in the extremes was recorded there as an observation, not a test.
- **Not an explanation of the negative within-site null.** §2.5's −0.2159, CI [−0.3888, −0.0327],
  excludes zero on the negative side, and we do not know why. v0.3 offered the within-site
  ceiling-difference term at −0.4817 as a systematic pathway accounting for the sign; §2.7 withdraws
  it, because no frozen table carries `ceiling_S_D` and that term is obtained as the residual of the
  very quantity it was offered to explain. The sign stands as an unexplained observation. Isolating
  a real pathway needs per-draw ceilings for the second reference-site set, which were never written
  out, and on this panel a new estimator for this question is forbidden.
- **Not that the surviving alternative to §2.2 has been ruled out.** The principal account that
  remains against "the re-ranking is in the query cells" is narrower than the one §2.3 excludes
  and is not addressed by it: both estimators read the **same cognate transcripts**, so any
  site-level change in how well those transcripts are measured — chemistry, sequencing
  saturation, ambient load — degrades both estimators on the same markers and produces agreement
  between them without the ordering being a property of the donors' biology. A within-site
  contrast cannot create such an effect and therefore cannot test it; §2.3's null is well chosen
  for the generic donor-swap artefact it was designed against and structurally blind to this one.
  The title's claim — "in the query cells", not "in the donors' biology" — survives it intact, and
  §3.1.1's "the query donors genuinely differ in which proteins their RNA predicts" should be read
  with that pathway open. See §5.10.

---

## 4. Methods (condensed; full scripts in `projects/panel_transferability/steps/`)

### 4.1 Data and donor sets
Stephenson et al. COVID-19 PBMC CITE-seq, ArrayExpress **E-MTAB-10026** [Stephenson2021], as
prepared by the companion study: 107 analysed antibody markers joined to the deposit's 192
Antibody Capture features by protein identity rather than token identity, in an order held
identical across every run and asserted at read time. The six donor draws, their K = 10 split and
their per-draw cell floors are the companion study's site arm, read from its frozen outputs; the
SHA-256 of each source draw JSON was checked against the frozen set before computation, and the
transfer arm's shift reliability was recomputed from them (mean pairwise ρ +0.8198, Spearman–Brown
+0.9647, matching the frozen verdict).

### 4.2 Reference-free readability
Per marker and per query set, Spearman between `log1p` of the summed cognate transcript counts and
`log1p` of the observed ADT counts of that marker, over the cells of that set; cognate sets are
frozen from the companion study's marker decision table (sizes 1–3). Raw Spearman, not
ceiling-normalised, because the transfer arm's `r` is a raw Spearman; ceilings are computed and
logged per marker per set and are never substituted into the §2.2 primary. Pooling across the six
draws is by Fisher z, the same estimator the transfer arm uses.

### 4.3 Ceiling
Split-half reliability of a marker's own counts: the integer counts are halved binomially, the two
halves correlated by Spearman on the `log1p` scale, and the result stepped up from half depth to
full depth by Spearman–Brown, `r_full = 2 r_half / (1 + r_half)`. This is the largest rank
correlation the assay can support for that marker in those cells given how many molecules were
counted; dividing by it is what stops the analysis re-discovering library size.

### 4.4 Normalisation and pooling order
§2.4 normalises pooled `r` by pooled ceiling; §2.5 takes the ratio within each draw and averages
arithmetically across draws. The second order was fixed by amendment before any §2.5 number
existed, because the pre-registration's original Fisher-z pooling of a *ratio* is undefined: an
`arctanh` of a value above 1 is undefined, and `r/ceiling > 1` is an ordinary consequence of
estimation error, so the original specification would have silently turned those markers into
`inf`/`nan`. Both orders are reported in §2.5.

### 4.5 Uncertainty
Bootstrap over **markers**, 10,000 resamples, rng seed 20261216 reused across all three
experiments so that the resampling cannot be shopped, recomputing the statistic and both
reliabilities inside each resample. Across-draw reliability is Spearman–Brown over the six draws'
pairwise agreements. Disattenuation divides by √(product of the two reliabilities).

### 4.6 Pre-registration, amendments and the single-run rule
Each experiment's thresholds, verdict strings, guards and single-run rule were pushed to the
public repository before the run. Two amendments were written during the series and both are in
the repository: the first restates a denominator and `nan` handling after a run whose stability
gate failed to fire on a `nan` (that run is kept in the history and recorded as a void read); the
second replaces the Fisher-z pooling of a ratio as described in §4.4 and was written while the
corresponding run was executing and unread. §5 states for each document which numbers were in view
when it was written.

### 4.7 Compute
All three experiments ran on CPU. The two Kaggle runs took 360.3 s and 5 m 16 s with the
accelerator set to None; the two in-container analyses took 5 s and 63 s. **No GPU quota was
consumed by any experiment in this paper.**

---

## 5. Limitations

**5.1 One cohort, one site pair, one direction, K = 10.** Newcastle → Cambridge inside
E-MTAB-10026. The reverse direction is not measured. Nothing here establishes that the ordering of
effects generalises to another cohort, another panel or another protocol. **Every interval in this
paper is conditional on this one site pair.** The six draws are disjoint in donors but are drawn
from the same two donor pools, so the across-draw reliabilities (+0.9753, +0.9587, +0.9647) measure
robustness to *donor* resampling with the site contrast held fixed by design, and the bootstrap is
over markers and adds no site component. Neither is evidence about a second site pair, and §2.9's
byte-identical re-run is a determinism claim, not a replication claim.

**5.2 The panel is the binding constraint.** A 107-marker panel, 106 after p3's ratio guard, gives
a bootstrap interval 0.37 wide on the depth-normalised association. This is a sample-size limit on
*markers*, and it cannot
be relieved by a better estimator — the normalised estimator's reliability is already +0.9587. The
only move that narrows it is a cohort pair with a wider shared panel, which means different data.

**5.3 Two of the three pre-registrations were not blind, and say so.** p1's pre-registration was
blind to everything. Its disattenuation factor was not: `rho_raw` (+0.7240) and the construct gate
were in view when the amendment was written, and the pre-registration's blindness therefore holds
for `rho_raw`, the construct gate and the decision bounds, not for the correction. p2's
pre-registration was written after p1 was judged and lists, by value, every p1 number in view —
the two ceiling–shift correlations, the p1 primary and interval, and three rows of the extract —
while the ceiling distribution over all 107 markers had not been inspected. p3's amendment was
written while its run was executing and before any of its numbers was read.

**5.4 The reference-free estimator is one-directional evidence.** Stated in §3.2 and repeated
here because it is the single easiest misreading of this paper: a positive agreement is strong,
a negative agreement would have been ambiguous between "the ordering is manufactured by transfer"
and "this estimator is too noisy to detect it". Only the strong branch was obtained.

**5.5 The within-site null of the normalised estimator is negative.**
−0.2159, CI [−0.3888, −0.0327]. It clears the pre-registered gate in the direction the gate was
set for, and it excludes zero on the side the gate did not anticipate. v0.2 offered an
additive-noise account and its referee
pass refuted it; v0.3 offered the within-site ceiling-difference term (−0.4817 against the transfer
within-site shift) and §2.7 withdraws that too, because within site the term exists only as the
residual of the quantity it is meant to explain. **We have no account of the sign.** Note in
particular that split-half ceiling estimation error lands wholly in that residual and is *not*
covered by v0.2's additive-noise simulation, so "noise cannot produce it" is not established
either. The negative null stands as an unexplained frozen observation, and is reported as one in
§2.5, §2.6, §2.7, §3.2 and the abstract.

**5.6 `AB_GGT1`.** Constant cognate sum in the reference-site query in three of six draws — 3
marker-draws out of 1,926. In §2.2 it is excluded pairwise from the reliability only and retained
in the primary through a `nanmean`; in §2.5 the ratio guard drops it by name for having 3 usable
draws against 4 required, leaving 106 markers in that primary. Both treatments are logged by name
in the respective verdict documents. Nothing was dropped silently.

**5.7 Ceilings are estimated, not known.** The split-half ceiling is itself a noisy per-marker
statistic, and dividing by a noisy denominator inflates the variance of the normalised shift. The
across-draw reliability of the normalised shift (+0.9587) bounds how much damage this does on
these data but does not remove it, and no attempt is made here to correct the normalised primary
for error in its own denominator. The same noise reaches §2.4's **partial** correlation by a
different route, and this matters because v0.4 promoted that statistic to the one ratio-free depth
removal available here. The partial conditions on `ceiling_shift = ceiling_T − ceiling_S_B`, the
same two estimated ceilings that form the divisor. Conditioning on a noisy covariate is
**incomplete adjustment**, not variance inflation: it leaves part of the covariate's association
unremoved and displaces the partial toward the unadjusted association rather than away from it —
**when the covariate's error is independent of the quantities being correlated.** Here it is not
fully independent: `ceiling(Q)` is a split-half of the **same** ADT counts whose Spearman against
the cognate transcripts *is* `r_MF(Q)` (§4.2 and §4.3 read the same matrix, for the same marker, in
the same cells), so the error in the covariate is shared with the error in `d_mf_site`. With shared
error the displacement is **expected to be upward but is not established**, and this paper offers
no demonstration of its sign. Two further cautions are owed. `review/p2_verdict_20261216.md`
reaches the **opposite** conclusion about the same statistic by a different route — that the
partial "residualises on the ceiling's *rank* and is far less sensitive to it", and that both
statistics are attenuated *downward* — and that document is never edited; disattenuation and
residual confounding are different mechanisms and both may operate, but a paper that reproduces its
frozen verdicts verbatim should say plainly that it is asserting the reverse of one of them here.
And the reliability of the ceiling shift is not computable from any frozen output (no per-draw
ceilings exist), so **no correction is attempted and none is possible here**. The honest reading of
**+0.5024** is that it may be displaced upward by an unquantified amount, in a direction that is
expected but unproven; no conclusion in this paper rests on its lower limit (§2.4). This is prose
about an existing frozen statistic and is not a further look at these markers.

**5.8 The fall of the primary under normalisation is not a depth measurement, and we cannot say in
which direction it errs.** This is the limitation §2.7 establishes, and it is weaker than the
limitation v0.3 claimed in this slot. v0.3 stated that the operator over-corrects and that the
normalised primary is therefore a lower bound. Both are withdrawn: the decomposition they rested on
is one of a one-parameter family whose members disagree about which term carries the fall, and the
anti-correlation they rested on is forced by the sign of a divisor. What remains is that the fall is
**not interpretable as the size of a depth component**, in either direction, and that is the reason
the paper reports no figure for how much of the re-ranking is depth. It bears on the
**ratio-formed**
quantities of §2.4 and §2.5 — the normalised primary and the within-site null — and not on §2.2, and
not on §2.4's **partial** correlation, which forms no ratio and was pre-registered and frozen before
any version of §2.7 existed. (v0.3 listed the partial correlation among the affected quantities;
that was wrong.) The partial is reached by a *different* route, however, and v0.4's word
"untouched" was too strong: it conditions on the same estimated ceilings that form the divisor, so
it is incompletely adjusted and may be displaced upward by an unquantified amount (§5.7). It does
not weaken the exclusion of the strong depth hypothesis — **which the pre-registered primary carries
on its own**, so the exclusion does not depend on the partial's lower limit — and, unlike v0.3's
version of this limitation, it does not strengthen it either.

**5.9 Transcript-side capture depth is never measured.** `r_MF` is a Spearman between `log1p`
cognate transcript counts and `log1p` ADT counts. The ceiling of §4.3 is a split-half of the ADT
counts only; no transcript-side ceiling, and no RNA-side depth statistic of any kind, exists in
this project or in any of its pre-registrations. If a cognate transcript is captured at a
different depth at the two sites, `r_MF` moves for that marker for a reason that is technical,
site-specific and **not removed by dividing by the ADT ceiling** — and the same applies to totalVI,
which reads those transcripts too. The obvious next experiment is the same split-half ceiling
computed on the cognate transcript counts per marker per set: identical code path, the same frozen
draws, CPU. It is a new question and has its own pre-registration,
`review/p4_prereg_transcript_ceiling_20261222.md`, written blind and before any transcript-ceiling
value existed anywhere. **That single pre-registered run was executed once, on 2026-12-22, and its
two output files were lost before they were frozen** — the Kaggle interactive session that held them
was cancelled and the notebook snapshot did not capture them. What survives is the run's printed
log,
preserved at `review/p4_run_record_20261222/`, and it is **not** a substitute for the outputs:
`results/` carries no p4 file. **This paper therefore reports no p4 result and quotes no p4 number,
and §5.9 is not revised from it.** The status of that run, and whether the question is re-opened
under a new pre-registration, is recorded in `review/p4_run_status_20261222.md`.

**5.10 The null of §2.3 is structurally blind to the principal surviving alternative.** Stated in
§3.2 and repeated here: shared transcript-channel technical variation at the site level would
produce agreement between the two estimators without the ordering being biological, and no
within-site contrast can test it. It is the alternative a referee will find unprompted, and we
state it rather than leave it to them.

**5.11 Depth and biology are not separable by this design.** Capture depth at a site is itself
plausibly a consequence of how cells were handled at that site, which is also what would change
the biology being read. Normalising by the ceiling removes a technical quantity; it does not
license calling the remainder biological.

---

## PROVENANCE

| experiment | run | runtime | accelerator | repository HEAD at run | verdict document | frozen extracts |
|---|---|---|---|---|---|---|
| p1 | Kaggle `fork-of-x9-pool` v5 | 360.3 s | None (CPU) | `107fef0` | `review/p1_verdict_20261216.md` | `results/p1_model_free_S.tsv`, `results/p1_summary.json`, `results/PROVENANCE_p1_v5.md` |
| p2 | in-container CPU | 5.0 s | — | `75f6567` (pre-reg pushed before run) | `review/p2_verdict_20261216.md` | `results/p2_depth.tsv`, `results/p2_summary.json`, `results/PROVENANCE_p2.md` |
| p3 | Kaggle `fork-of-x9-pool` v6 + in-container analysis | 5 m 16 s + 63 s | None (CPU) | `b544c8b` (emission; pre-registration pushed at that commit) → `003deae` (analysis). Amendment `003deae` landed 4 min after the emission run launched and was unread at the time (§4.6, §5.3) | `review/p3_verdict_20261216.md` | `results/p3_normalised.tsv`, `results/p3_summary.json`, `results/PROVENANCE_p3.md` |

Discrepancy in a frozen provenance file, recorded here rather than corrected there:
`results/PROVENANCE_p1_v5.md` names `258ecbe` as the HEAD the p1 run cloned, while describing it as
"the commit carrying the amended script". It cannot be both. `258ecbe` is the **p1 verdict** commit
(05:01:45), written *from* that run's output; `107fef0` is the amendment commit (04:54:30) that
carries the amended script. The table above therefore states `107fef0`, agreeing with
`review/p1_verdict_20261216.md`. `results/` is frozen and is not edited to match.

Void read kept in the history: p1 version 4 (304.2 s, successful) printed the same verdict string
with a `nan` stability denominator and is recorded as void in `review/p1_amendment_01_20261216.md`.
Its `rho_raw` and construct gate are identical to v5's; the defect was confined to the denominator.

The companion study is frozen at `projects/cross_cohort_liability/manuscript/draft_v0.4.md` with
its own provenance table; every number attributed to it here is read from that draft or from the
frozen extracts it cites, and nothing in `projects/cross_cohort_liability/results/` was modified,
re-hashed or recomputed for this paper.

## REFERENCES

Bibliography in `manuscript/references.bib`, carried over from the companion study, 21 entries,
each resolved by DOI against OpenAlex on 2026-12-16 through the reference-lookup tool. No
reference is written from memory; citation keys in the text are the keys in that file. Two entries
are preprints and are labelled as such ([Lance2022], [LiS2026]).

## FIGURES

In `manuscript/figures/`, with `make_figures.py` and `figure_values.json` recording every plotted
quantity. All five are drawn in-container on CPU from the frozen per-marker tables.

| figure | section | what it shows |
|---|---|---|
| `fig1_model_free_recovers_reranking.png` | §2.2, §2.3 | the primary scatter and the within-site null beside it |
| `fig2_normalisation_mean_vs_spread.png` | §2.4 | the site-shift distribution before and after normalisation |
| `fig3_depth_is_a_site_property.png` | §2.6 | across-site against within-site ceiling shift |
| `fig4_normalisation_moves_both_contrasts.png` | **§2.7** | the two contrasts' near-parallel fall under normalisation |
| `fig5_operator_split_is_not_unique.png` | **§2.7** | the same fall under three exact splits: the sum is invariant, the attribution is not |

`fig3`'s within-site bar (+0.0158) is `mean_ceiling_shift_S_D_minus_S_B` of
`results/p3_summary.json`,
reported in `review/p3_verdict_20261216.md`; it is not recomputable from the per-marker tables,
because no frozen table carries `ceiling_S_D`, and the figure says so. (v0.2 and the figure script
mis-cited it to the p2 verdict, which states twice that the quantity cannot exist there.) `fig5` is
the companion panel to `fig4`: it plots the three shared-denominator choices as three
exact routes to one shared endpoint, the near-cancellation of the two terms, and the attribution
spread (0.1728 on the remainder against 0.0266 on the same-denominator term). It deliberately does
**not** plot the remainder against the ceiling shift or against the transfer shift, because those
two correlations are algebraically forced (§2.7).

**Status of this draft:** v0.8 — seven hostile referee passes acted on, in the order they arrived.
The first three each found a load-bearing error in §2.7, in each case an interpretation of frozen
numbers that the arithmetic did not support, and in each case in the section the previous version
had just "fixed"; v0.4 responded by withdrawing the mechanism rather than replacing it. **The
fourth pass is the first to leave §2.7's reasoning standing**, having re-derived all of it
independently; its blocking findings were propagation defects in §2.5, §5.5 and §1.2, which had
kept v0.3's withdrawn explanation while §2.7 disowned it, plus one regression v0.4 itself
introduced (an identity claim strengthened while the disclosure that scoped it was deleted; now
restored and quantified, 0.0220 = 18.3 % of sd). v0.5 acts on all of them and adds one substantive
qualification: §2.4's partial correlation conditions on the estimated ceilings that form the
divisor, so it is incompletely adjusted (§5.7). v0.6, on the fifth pass, keeps that qualification
but strips the certainty v0.5 attached to its direction, and removes the two defects v0.5 itself
introduced. The third pass's two
load-bearing findings — that the split is not unique, and that the two correlations supporting
"over-corrects" are algebraically forced — were **re-derived independently in the session that acted
on them**, from the frozen tables, before any prose was changed: three shared-denominator choices
give identical sums (identity error ~10⁻¹⁶) and `t2`-alone values of −0.7001, −0.5273 and −0.6309;
`r_T` > 0 on 106 of 106 markers (minimum +0.002187), so sign(`t2`) = −sign(`c_T` − `c_B`) on 106 of
106; ρ(ceiling shift, transfer shift) = +0.6812 against ρ(`t2`, transfer shift) = −0.7001, and
−0.6293 with `r_T` replaced by its panel mean. `steps/operator_decomposition.py` is retained because
every number it emits still reproduces; what changed is what those numbers are taken to mean. This
remains a transcription and algebra check by the same hand, not an independent replication — the
seven referee passes, each run in a fresh context against the frozen outputs, are what independence
there is, and all seven were necessary — the fourth caught three contradictions that the three
previous passes and the session that wrote v0.4 all read past; the fifth caught two defects
**introduced by v0.5 itself** in the passages v0.5 rewrote by hand: an incompletely propagated
qualification, and a statistic imported into §2.4 from a referee's scratch computation that was
traceable to no recorded run; the sixth caught four **introduced by v0.6**, one of which was
the fifth referee's own suggested wording pasted in unchecked and one of which was that wording
discarded and a worse sentence written in its place — which is why a referee's proposed
sentence is now re-derived before it is adopted, exactly as a referee's number already was; and the
seventh caught three **introduced by v0.7**, the first of them in v0.7's own changelog, in the
paragraph written to stop a later pass "fixing" a non-error. Both of
v0.5's are removed in v0.6; the second is recorded as a breach of the
single-run discipline in `review/v0_5_referee_pass_20261222.md` NOTE 3 and is not repeated.
Not yet done: author list; journal target; formatting to that journal's style. p4 was
pre-registered,
reviewed and amended twice pre-launch (`review/p4_amendment_01_20261222.md` and `_02_`) and **run
once; its outputs were lost before being frozen and no p4 number is reported here**
(`review/p4_run_status_20261222.md`). The companion study is cited above as "the companion study"
and needs a real citation once it is submitted.
