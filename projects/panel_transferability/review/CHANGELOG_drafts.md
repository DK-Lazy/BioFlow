# Draft changelog and version history — `panel_transferability`

**What this file is.** Up to and including `manuscript/draft_v0.8.md`, this material sat at the head
and foot of the manuscript itself: a ~235-line narrative of eight versions' withdrawn mechanisms and
referee-pass bookkeeping, above the Abstract and below the figure notes. In `draft_v0.9.md` it is
here instead, **verbatim and unaltered**, for two reasons.

1. It is not part of a paper. No journal receives it, and the manuscript could not be submitted
   with it in place.
2. It had become the paper's largest source of defects. Of the eighth pass's four MAJOR findings,
   three were defects in this apparatus and none was in the science: a false certification about
   which earlier findings were cleared (MAJOR 2), a false claim about which version introduced the
   seventh pass's findings (MAJOR 3), and two real §2.9 corrections recorded nowhere (MAJOR 4).
   Rounds 6 and 7 each lost findings the same way. Prose that narrates its own correctness is
   unrefereed prose with a built-in reason not to check it.

Nothing is erased. `draft_v0.1.md` through `draft_v0.8.md` stay on disk beside `v0.9`, the seven
referee passes and the eighth stay in `review/`, and the text below is the front and foot matter of
`draft_v0.8.md` as it stood, moved and not edited.

---

## v0.9 — 2026-12-23

Acts on `review/v0_8_referee_pass_20261222.md` (4 MAJOR, 2 blocking; 12 MINOR, 4 EDITORIAL, 6 NOTE;
fresh context). Both blocking findings were **independently re-derived by the acting session from
`git log --diff-filter=A` and from `draft_v0.8.md` against `v0_6_referee_pass_20261222.md` before
any prose was changed**, and both stood.

- **MAJOR 1 (blocking) — §2.9 named `258ecbe` (05:01:45) as the commit p1's outputs were frozen
  behind. That commit adds one file, the p1 verdict document, and contains zero files under
  `results/`.** The outputs were first committed in **`b383d65` at 05:44:08** ("p1: freeze v5's
  outputs and re-verify them in-container"). The claim contradicted the paper's own PROVENANCE note
  900 lines later, which says `258ecbe` is the verdict commit "written *from* that run's output",
  and the inherited "frozen an hour and a half earlier" is **56 minutes** on the correct anchor.
  Fixed. The clause came verbatim from `v0_7_referee_pass` EDITORIAL and was adopted unchecked
  eighteen lines below this changelog's own statement of the rule against doing that: the referee's
  *finding* ("two hours" is wrong) was right, the referee's *sentence* was not. The run-to-run gap
  of ~1 h 38 m, which is what §2.9 is actually evidencing, was and is correct.
- **MAJOR 2 (blocking) — the v0.8 changelog certified that "everything the sixth pass raised below
  MAJOR" was cleared. Eight of that pass's eleven MINOR findings were still open**, one on its
  fifth consecutive appearance and one on its fourth, and the list the sentence then gave was the
  *seventh* pass's findings. **All eight are cleared in v0.9** (v0_6 MINOR 2, 3, 4, 5, 6, 7, 10,
  11); each is listed below. The certification sentence is not replaced by a better one — it is
  gone, with the rest of this apparatus.
- **MAJOR 3 and MAJOR 4** were defects of this apparatus — a false claim that all three seventh-pass
  findings were introduced by v0.7 (the PROVENANCE p3 cell was byte-identical in v0.1–v0.7), and two
  correct §2.9 additions logged nowhere. Both are resolved by the move: the manuscript no longer
  carries claims about its own revision history, and this file states the history once.

The eight sixth-pass MINOR findings cleared in v0.9, each as that pass specified:

| | location | change |
|---|---|---|
| v0_6 MINOR 2 | §2.7 | parenthesis deleted; it called the old `+0.6828 → §2.4` attribution wrong and repeated it as true in the same breath |
| v0_6 MINOR 3 | Abstract | dispersion set-labels disambiguated: both starting values are 107-marker; in each list the two normalised values are the 107- and the 106-marker figure |
| v0_6 MINOR 4 | Abstract | "(107 markers)" and "(106 markers)" on first mention of +0.369 and +0.407 |
| v0_6 MINOR 5 | §2.4 | "p3's disattenuated +0.215" → "the lower limit of p3's disattenuated interval (+0.215)"; +0.215 is a confidence limit, p3's disattenuated ρ is +0.4067 |
| v0_6 MINOR 6 | §5.8 | "the pre-registered primary" → "p2's pre-registered primary (lower bound +0.181)", in a paragraph naming three primaries |
| v0_6 MINOR 7 | §5.8 | the limitation is scoped to the *interpretation of the fall*, not to where the intervals sit, which is the reconciliation §2.7 supplies and §5.8 omitted |
| v0_6 MINOR 10 | 5 sites | the partial's pre-registered component `inconclusive` now travels with +0.5024 everywhere it is elevated, not only in the §2.4 table |
| v0_6 MINOR 11 | §2.4 | third difference named (+0.4067 is disattenuated, +0.5024 is raw; p3 raw is +0.3909) and the section pointer corrected from §2.8 to §2.5 |

Also recorded, not fixed: `review/p3_amendment_01_20261216.md` stamps itself "~07:3x UTC" while its
commit is 06:44:30 and its own text says v6 was still running; ~07:3x is when `draft_v0.1` was
committed. This is the **third** frozen-document self-description discrepancy (with
`PROVENANCE_p1_v5.md`'s commit id and its superseded closing sentence), and like the other two it is
recorded here and in §5.3, not edited in `review/`. Found as `v0_8_referee_pass` MINOR 6.

**What the eighth pass verified as correct**, having re-derived it: every cell of v0.8's sign-count
restatement (`r_mf_T` 0 negative / min +0.002187 on both marker sets, `r_mf_S_B` 5 / −0.137960 on
both, `r_mf_S_D` 6 on 107 and 5 on the 106-primary / −0.196076, the dropped negative being exactly
`AB_GGT1`, which is the only marker with `in_primary == 0` and the only one with fewer than 4 of 6
usable draws); v0.8's account of what the sixth pass said, verbatim; §3.1's restored quotation of
p2's verdict, character for character; the PROVENANCE p3 row in every component; §2.9's emission-run
identification, both kernel session ids, both hashes and byte counts; and §2.7 on its **eighth** full
re-derivation, every term, including v0.8's one new arithmetic claim (3.077 and 2.184). No number in
the prose failed to trace to `results/` or `figure_values.json`. p4 containment remains complete.

---

# Front matter of `draft_v0.8.md`, moved verbatim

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

# Foot matter ("Status of this draft") of `draft_v0.8.md`, moved verbatim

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