# Hostile referee pass on draft v0.4 — 22 December 2026

Written against `manuscript/draft_v0.4.md` at repository head `bfec87b`, in a fresh context, by a
referee with no prior involvement in v0.1, v0.2 or v0.3. The three prior passes
(`review/v0_1_…`, `v0_2_…`, `v0_3_referee_pass_20261222.md`) are taken as read; this pass does not
re-report their findings except where a finding was **not** in fact fixed, which is stated as such.

Nothing in `results/`, `review/` or `manuscript/` was modified, re-hashed or regenerated. All
recomputation was done in a scratch directory outside the repository, in-container on CPU, from the
frozen `.tsv`/`.json` extracts and `steps/operator_decomposition.py` only. The working tree was
clean at the start of this pass and is clean at the end of it apart from this file.

**No new analysis is proposed anywhere below.** Every fix is prose-only or a one-clause limitation.
The depth question is not re-opened and no fourth look is requested, taken, or implied.

---

## BLOCKING: YES — five MAJOR findings, four of them blocking.

**§2.7's own position survives this pass.** This must be said first and plainly, because it is the
most important result of the pass and because three consecutive versions have been wrong here. I
re-derived every quantity §2.7 asserts, independently and from the frozen tables, and then attacked
the withdrawal itself from both sides — too broad and not broad enough. **The withdrawal is
correctly scoped and the section's inference is, for the first time, sound.** There is no fourth
mechanism hiding in it, and I did not manufacture one. The three MAJOR findings that block v0.4 are
not in §2.7's reasoning; they are **unpropagated leftovers of v0.3's withdrawn mechanism in §2.5
and §5.5**, a **deleted disclosure** that makes one of §2.7's own sentences false, and a
**consequence of the withdrawal that §1.2 has not absorbed**. The paper now states in §2.5 and §5.5
exactly the thing §2.7, §2.6 and §3.2 say it has withdrawn.

Blocking: MAJOR 1, MAJOR 2, MAJOR 3, MAJOR 5. MAJOR 4 is not blocking (an omitted limitation on a
quantity the withdrawal has made load-bearing), but it is the answer to question (a) and should go
in before submission.

---

# MAJOR

## MAJOR 1 (BLOCKING) — §2.5's "Null" bullet still carries v0.3's withdrawn explanation of the negative within-site null, verbatim

**Lines 319–326**, §2.5, fourth gate bullet:

> "§2.7 identifies the pathway the tables do support, and it is **systematic rather than noise**:
> the between-set ceiling-difference term, which in the within-site contrast correlates with the
> transfer within-site shift at **−0.4817**. That is a mechanism, not a measurement — isolating it
> needs the per-draw ceilings of the second reference-site set, which no frozen table carries — so
> the sign is **accounted for and not established**."

**What is claimed.** That §2.7 supplies a systematic pathway, named and signed, which accounts for
the −0.2159 null.

**Why it is wrong.** This is word-for-word v0.3 (`draft_v0.3.md` lines 300–303); `git diff` of v0.3
against v0.4 shows the §2.5 bullet was never touched. v0.4 withdraws exactly this claim in three
other places:

- §2.7, lines 424–431: "v0.3 presented this row as the systematic pathway that explains §2.5's
  negative null. **It is not a pathway; it is the null rewritten.**" and "Split-half ceiling
  estimation error also lands wholly in this residual and is not covered by the additive-noise
  simulation v0.2 used."
- §2.6, lines 353–355: "that reading is withdrawn (§2.7), and the within-site null's negative value
  **remains unexplained rather than explained**."
- §3.2, lines 541–547: "**Not an explanation of the negative within-site null.** … §2.7 withdraws
  it … The sign stands as an unexplained observation."

The authors' own handoff (`review/HANDOFF_next_run.md`, lines 47–50) lists "the explanation of the
negative within-site null (which now stands as an unexplained observation)" among what v0.4
withdraws. §2.5 is therefore an oversight, not a disagreement — but as it stands the paper asserts
and withdraws the same mechanism four sections apart, and §2.5 is the section a referee reads first
when checking the null.

I confirm the arithmetic is unchanged and exact: ρ(`t2w`, `d_within_site_totalvi`) = **−0.4817241**
for `d = c_B`. It is also, as §2.7 now says, a residual: `t2w ≡ d_norm_within − d_mf_within/d` to
9.54e-18, and its value moves only 0.0087 across the three shared denominators (−0.4817, −0.4813,
−0.4900) because it is the same residual each time.

**Smallest fix.** Replace the four sentences from "§2.7 identifies the pathway…" to "…accounted for
and not established" with: *"§2.7 examines the only pathway the frozen tables could express — the
between-set ceiling-difference term — and finds it is obtained as a residual of the very quantity
it would explain, hence an identity rather than a witness. The sign stands as an unexplained
observation (§2.7, §3.2)."* Delete "−0.4817" from this bullet; it survives correctly in §2.7 and in
§3.2's withdrawal.

---

## MAJOR 2 (BLOCKING) — §5.5 carries the same withdrawn explanation, and additionally asserts the one thing §2.7 now contradicts

**Lines 649–654**, §5.5:

> "§2.7 identifies the systematic pathway that accounts for the sign — the within-site
> ceiling-difference term, −0.4817 against the transfer within-site shift — and **notes that noise
> cannot produce it**. That is an account, not a demonstration: isolating the term requires the
> per-draw ceilings of the second reference-site set, which no frozen output carries."

**What is claimed.** Same as MAJOR 1, plus the stronger claim that §2.7 rules out noise.

**Why it is wrong.** Also unchanged from v0.3 (`git diff` shows §5.5 untouched; the only §5 hunk is
§5.8). The clause "notes that noise cannot produce it" is now **false about §2.7's own text**:
v0.4's §2.7 says the opposite in line 430–431 — "Split-half ceiling estimation error also lands
wholly in this residual and is **not covered** by the additive-noise simulation v0.2 used." §5.8,
which was propagated by hand, says the fall "is not interpretable … in either direction"; §5.5,
three paragraphs earlier in the same section, says a direction and a mechanism are available. The
one limitation in §5 that the negative null is about is the one that was missed.

**Smallest fix.** Replace from "§2.7 identifies the systematic pathway…" to the end of §5.5 with:
*"We do not know why. §2.7 shows that the only pathway the frozen tables can express is obtained as
a residual of the null itself, and that split-half estimation error in the three ceiling
denominators lands wholly in that residual and is untested. The sign stands as an unexplained
observation; isolating any real pathway needs the per-draw ceilings of the second reference-site
set, which no frozen output carries."*

---

## MAJOR 3 (BLOCKING) — §2.7 now asserts an exact identity for a quantity it is not exact for, because v0.4 deleted the one sentence that disclosed the gap

**Line 394** (and the table at lines 400–405), §2.7:

> "For *any* choice of `d` this is an identity, exact to ~10⁻¹⁶ on all 106 markers"

with the table's `across: t1 + t2` column reading **+0.3920** in all three rows, three paragraphs
below the section's own observation table (line 373) which gives the normalised across-site ρ as
**+0.3909**.

**What is claimed.** That the decomposition is an exact identity for the quantity under discussion,
i.e. the §2.5 primary.

**Why it is wrong.** The identity is exact for p2's **pooled-order** `d_norm_site`, not for p3's
**per-draw-order** `d_norm_site`, which is the +0.3909/+0.4067 primary §2.7 exists to explain.
Recomputed on the 106 markers:

| quantity | value I obtained |
|---|---|
| max abs(`t1`+`t2` − p2-order `d_norm_site`) | **4.83e-07** (the TSV's `%+.6f` print width) |
| max abs(`t1`+`t2` − p3-order `d_norm_site`) | **0.02202** |
| sd of p3-order `d_norm_site` | 0.12035 |
| discrepancy as a fraction of that sd | **18.3 %** |
| ρ(`t1`+`t2`, transfer site shift) | +0.3920447 |
| ρ(p3-order `d_norm_site`, transfer site shift) | +0.3909061 |

v0.3's referee raised this (MAJOR 4.1) and noted that v0.3 at least **disclosed** it: `draft_v0.3.md`
lines 385–386 read "(`t1 + t2` gives +0.3920 against p3's +0.3909 because p3 takes the ratio per
draw and averages, while this split is on pooled values; §4.4.)". **v0.4 deleted that parenthesis**
and strengthened the identity claim from v0.3's "exact to 2.2 × 10⁻¹⁶" for one split to "for *any*
choice of `d` … exact to ~10⁻¹⁶". A finding that was partially cleared in v0.3 is therefore
uncleared and worse in v0.4. It is the one exactness claim §2.7 makes about itself, in a paper whose
selling point is traceability, and the 0.0220 figure is one `max()` away for any referee.
`manuscript/figures/figure_values.json` records both numbers (`fig5_across_t1_plus_t2` 0.3920447,
`fig5_across_norm_per_draw` 0.3909061), so the figure is honest and the prose is not.

**Smallest fix.** Restore v0.3's parenthesis after the table, amended for the new table:
*"(All three splits sum to +0.3920 rather than §2.5's +0.3909: the identity holds exactly for the
pooled-order `d_norm_site` of p2, and differs from p3's per-draw-order primary by up to 0.0220 per
marker, 18 % of its sd; §4.4.)"* And change line 394's "this is an identity, exact to ~10⁻¹⁶ on all
106 markers" to "…an identity in the pooled-order quantity, exact to ~10⁻¹⁶ on all 106 markers".

---

## MAJOR 4 (not blocking) — the answer to question (a): §2.4's partial correlation is untouched by §2.7's *algebra*, but §2.7's withdrawal makes it load-bearing and it has no limitation covering error in the covariate it conditions on

**Sections.** Abstract lines 26–29 and 93–94; §2.7 lines 448–453; §2.8 lines 476–480; §3.1.3 lines
518–520; §5.8 lines 675–679.

**What is claimed.** That the partial Spearman (+0.5024, CI [+0.3119, +0.6614], 107 markers) "is not
subject to any of the above, because it never forms a ratio", and that "§2.7 does not bear on it".

**Is that true?** On §2.7's three load-bearing items, **yes, and I could not break it.** I checked
each:

1. *Non-uniqueness of the split.* Specific to a two-term decomposition of `r_T/c_T − r_B/c_B`. A
   partial correlation admits no such family. Does not apply.
2. *Algebraically forced sign of `t2`.* Comes from `t2 = r_T(c_B − c_T)/(c_B c_T)` with `r_T > 0`
   (verified: min +0.002187, sign agreement 106/106). There is no divisor in the partial and no sign
   is forced. Does not apply.
3. *The within-site row being a residual.* Arises from the absence of `ceiling_S_D`. The partial is
   an across-site statistic and uses no within-site ceiling. Does not apply.

I verified the statistic itself: partial Spearman(`d_mf_site`, `d_site_totalvi` | `ceiling_shift`) =
**+0.5023534896960745** on 107 markers, matching the frozen value to 16 digits. The claim is
narrowly correct and §5.8's correction of v0.3's misclassification is right.

**What is nevertheless wrong.** Two things, and the first is the substantive one.

**(i) The partial and the operator share one input — the same estimated ceilings — and error in
that input biases the partial in a *known direction*, which the paper nowhere states.** The
partial's covariate is `ceiling_shift = ceiling_T − ceiling_S_B`: the same two pooled split-half
ceilings that form the divisor in §2.4's `n_MF`. §5.7 states that the ceiling is "a noisy per-marker
statistic" and that "dividing by a noisy denominator inflates the variance of the normalised shift",
and then confines itself to the normalised primary: "no attempt is made here to correct **the
normalised primary** for error in its own denominator". Conditioning on a noisy covariate is the
other consequence of the same noise, and it is not a variance inflation — it is **incomplete
adjustment**, which biases the partial *upward*, toward the unadjusted +0.7240. Demonstrated
referee-side on the frozen table (200 replicates per level, Gaussian noise added to the covariate
only, nothing in the paper changed):

| noise added to `ceiling_shift` | mean partial ρ |
|---|---|
| 0 (the frozen value) | **+0.5024** |
| 0.25 × its sd | +0.5297 |
| 0.50 × its sd | +0.5823 |
| 1.00 × its sd | +0.6570 |

This is not a defect in the partial and not a reason to doubt it — the paper's conclusion from it
("bounded away from zero, not resolvable to +0.40") is unaffected, and the direction of the bias is
*against* the paper's own cautious reading, so stating it costs the paper nothing. It matters
because v0.4 has promoted this statistic from a secondary robustness check to **the depth removal of
record** ("the pre-registered partial correlation is the depth removal available here", line 466;
the abstract's closing sentence), and the reliability of `ceiling_shift` is not computable from any
frozen output — no table carries per-draw ceilings — so the bias can only be *stated*, never
removed. A withdrawal that elevates a quantity must carry that quantity's limitations with it, and
this one was left behind in §5.7's exclusive focus on the divisor.

**Explicitly: the fix is one clause of prose and is not a fourth look.** Append to §5.7: *"The same
estimation error affects §2.4's partial correlation, which conditions on the ceiling *shift* rather
than dividing by the ceiling: a covariate measured with error is adjusted for incompletely, which
displaces the partial toward the unadjusted association rather than away from it. The reliability of
the ceiling shift is not computable from any frozen output, so this is stated and not corrected."*
No new estimator, no new statistic in the paper, no new look at the depth question.

**(ii) The partial is quoted beside the normalised primary without either of the two differences
that separate them being stated.** §2.8 (line 478) and §5.8 (lines 675–679) and the abstract
juxtapose +0.5024 and +0.4067. The first is on **107** markers in **p2's pooling order**; the second
is on **106** in **p3's**. §2.5 reports that the pooling order alone is worth +0.022 on the
normalised primary; I find the marker set alone is worth about the same on the partial — recomputed
on p3's 106-marker set the partial is **+0.5254930**, i.e. +0.023 above the quoted +0.5024. Neither
difference is disclosed where the two are compared. Smallest fix: in §2.8, after "(§2.4, ρ = +0.5024,
CI [+0.3119, +0.6614])", add "— on all 107 markers and in p2's pooling order, so it is not
set-matched to §2.5's +0.4067".

---

## MAJOR 5 (BLOCKING) — §1.2's "what this paper adds" still sells §2.7 as a falsification of the depth account, which §2.7 explicitly disclaims

**Lines 185–188**, §1.2 item 4:

> "A **post-hoc diagnostic of the normalisation operator itself** (§2.7), which **tests the depth
> account's own prediction** — that normalising should move the across-site contrast and not the
> within-site one — and **finds the two move alike**."

**What is claimed.** That a prediction of the depth account was tested and did not hold.

**Why it is wrong.** §2.7, lines 383–387, denies that this is a test at all:

> "It is an attempt to calibrate the operator against a contrast with less depth in it, and it is
> **underpowered** … It is *not* a refutation of the depth account. **Nothing in the depth account
> predicts how far a correlation moves**: §2.6's 13× is a ratio of means, and a per-marker Spearman
> cannot see a common mode."

The abstract (lines 88–91) matches §2.7 and reports the difference of the two moves as **−0.049,
CI [−0.267, +0.158]** — "anything from no depth effect to most of the fall". §1.2.4 reports the
point estimate's *qualitative* direction as a finding, with no interval and no mention of the
power problem, in the paper's list of contributions. This is v0.2's Finding 2 — "delete 'the
prediction fails'" — cleared everywhere except here; `git diff` shows §1.2 was not touched between
v0.2 and v0.4. It is also a direct instance of the risk this pass was aimed at: **a withdrawal
propagated as if it were a positive finding.** A reader who reads only the abstract and §1.2 comes
away believing §2 contains a falsification of the depth account that §2 says it does not contain.

I verified the diagnostic reproduces exactly: moves −0.3464141 and −0.2973375, difference
−0.0490766, bootstrap CI over markers (10,000 resamples, seed 20261216) **[−0.2664763, +0.1579798]**
— identical to the draft and to `steps/operator_decomposition.py`.

**Smallest fix.** Rewrite item 4 as: *"A **post-hoc diagnostic of the normalisation operator
itself** (§2.7), reporting that normalisation moves the across-site and within-site contrasts by
similar amounts (−0.346 and −0.297, difference −0.049, CI [−0.267, +0.158]) — an underpowered
calibration, not a test of the depth account — and that no term of the operator can be charged with
the fall. We report it against our own three earlier readings of the same numbers."*

---

# MINOR

## MINOR 1 — §2.6 still says normalisation licenses a biological reading, which §5.11 and §3.2 deny

**Lines 345–347:** "a property of where the blood was collected and processed rather than of which
donors happened to be drawn — **which is why it has to be normalised away before the remainder can
be called a re-ranking of biology**." §5.11 says in terms: "Normalising by the ceiling removes a
technical quantity; **it does not license calling the remainder biological**", and §3.2's fourth
bullet refuses a biological reading outright. The clause is pre-existing (unchanged since v0.1) but
v0.4 makes it newly false: §2.7 now holds that the operator's effect is not attributable at all, so
normalisation cannot be the step that licenses anything. **Fix:** replace "before the remainder can
be called a re-ranking of biology" with "before the remainder can be read as a property of the
cells (§5.11)".

## MINOR 2 — the abstract's reason for the forced sign is false as stated

**Line 85:** "**readability is positive on all 106 markers**, so the remainder's sign is the ceiling
shift's sign reversed on 106 of 106". Only `r_T` is positive on all 106 (min +0.002187, verified);
`r_mf_S_B` is **negative on 5 of 106** (min −0.13796), as is `r_mf_S_D` (5 of 106, min −0.196076).
§2.7 line 415 states it correctly as "`r_T` is positive on all 106 markers"; the abstract generalised
it to "readability" and thereby states a false premise for a conclusion that is nonetheless right.
**Fix:** "the other site's readability is positive on all 106 markers".

## MINOR 3 — the abstract no longer reports the negative within-site null at all

v0.3's abstract carried it ("carries the within-site null to −0.216"); v0.4 removed that sentence
together with the withdrawn mechanism, and no replacement was put in. The −0.2159 and its interval
now appear nowhere in the abstract, so the paper's own control excluding zero **on the side the
pre-registration did not anticipate**, unexplained, is invisible to anyone reading the abstract —
while §2.5, §2.6, §2.7, §3.2 and §5.5 all discuss it. Given that §3.2 and §5.5 call it the paper's
one unexplained observation, the abstract should name it. **Fix:** after "gives disattenuated
ρ = +0.407, CI [+0.215, +0.583]" add: "Its within-site null is **−0.216**, CI [−0.389, −0.033] — it
clears the gate but excludes zero on the unanticipated side, and we report it as unexplained."

## MINOR 4 — §2.7 cites +0.6812 as "this paper's own frozen" value and points to §2.4, where the frozen value is +0.6828

**Line 419:** "ρ(`t2`, transfer site shift) = −0.7001 is this paper's own frozen ρ(ceiling shift,
transfer site shift) = **+0.6812** (§2.4) with the sign flipped". Recomputed: +0.6811951 on p3's
**106** markers; the frozen, pre-registered, identity-checked value in `p2_summary.json`, §1 and
§2.4 is **+0.6827916** on 107. +0.6812 is a recomputation made for §2.7 and is frozen nowhere.
**Fix:** "…= +0.6828 on the panel (§2.4), +0.6812 on these 106 markers, with the sign flipped".

## MINOR 5 — v0.3's MINOR 2 is not fixed: §2.6 still switches marker set mid-paragraph, and the abstract now does it too

§2.6's table gives mean ceiling shift **+0.2027** with **100 of 107**; two sentences later the same
paragraph gives "mean **+0.2032**, sd **+0.1497**, mean²/(mean²+var) = 0.648". Recomputed: 107
markers → 0.202684 / 0.149074 / 0.648946; 106 → 0.203222 / 0.149678 / 0.648312. The prose is the
106-marker value, emitted by `steps/operator_decomposition.py` (`ceiling_shift_mean` 0.20322227,
`ceiling_shift_sd` 0.14967802). The abstract inherits the mix in one sentence: "mean **+0.203**,
sd **+0.150**" (106) beside "100 of **107** markers" (107). v0.3's referee asked for one set or a
label; neither was done. **Fix:** label both, e.g. "(on the 106 markers of §2.7's decomposition:
mean +0.2032, sd +0.1497)".

## MINOR 6 — v0.3's MINOR 3 is not fixed: the abstract's pooling-order sentence still mixes marker sets

**Lines 100–103:** "+0.0479 → −0.0059 pooling r then dividing, −0.0073 taking the ratio per draw"
and "+0.0917 → +0.0909 and +0.0905". All four reproduce (−0.0059130, −0.0073420, +0.0908794,
+0.0904663), but −0.0059/+0.0909 are 107-marker and −0.0073/+0.0905 are 106-marker. The pooling-order
labelling is correct; the marker set is still unlabelled. **Fix:** add "(107 and 106 markers
respectively)".

## MINOR 7 — the quotation of p2's pre-registration is truncated at the clause that sets the partial's role

**Lines 449–451:** the partial is described as "specified in p2's pre-registration as 'the same p1
primary with depth removed, no ratio and no guard'". `review/p2_prereg_depth_20261216.md`, lines
84–88, reads: "This is the same p1 primary with depth removed; it uses all 107 markers, no ratio and
no guard, **so it is the robustness check on the primary rather than a second question**." The quote
is accurate as far as it goes, and the promotion v0.4 makes is not inconsistent with it — but the
dropped clause is the one a referee will ask about when the statistic is being elevated to the
paper's depth removal of record. Relatedly, every place that elevates it (abstract line 93, §2.7
line 452, §2.8 line 478, §3.1.3 line 519, §5.8 line 678) quotes the point estimate and interval
without repeating that its own pre-registered verdict component is **`inconclusive`** because the
interval crosses +0.40. §2.4's table does say so. **Fix:** quote the prereg clause in full in §2.7,
and append "— itself an `inconclusive` component, its interval crossing +0.40" to the abstract's
closing sentence.

## MINOR 8 — `steps/operator_decomposition.py`'s docstring still asserts the withdrawn attribution

Lines 16–19 of the script: "(b) is what the v0.2 referee pass showed v0.2's section 2.7 had got
wrong: **the fall of the correlation comes from `t2`, not from `t1`**." That is precisely v0.3's
reading, which §2.7 and MAJOR 3 of v0.3's pass withdrew as a bookkeeping artefact. The draft (line
764) says the script "is retained because every number it emits still reproduces; what changed is
what those numbers are taken to mean" — but the script's own docstring still records the old meaning.
v0.2's Finding 6.1 treated a mis-citing figure docstring as a finding in this project, so the
standard is established. I ran the script (`python3 -I steps/operator_decomposition.py`): all 21
emitted values reproduce exactly, including `identity_max_abs_err` 2.220446e-16 and the bootstrap CI
[−0.2664763, +0.1579798]. **Fix:** two sentences in the docstring recording that the `t1`/`t2`
attribution is withdrawn and that the split is one member of a one-parameter family; change nothing
executable.

## MINOR 9 — §3.1.2's heading asserts a negative the verdicts do not support, in a sentence that is also typographically broken

**Lines 506–511:** "**It is not ADT capture depth.** Two pre-registered looks … both put the
depth-normalised association entirely above +0.15. The technical explanation a referee reaches for
first (the frozen secondaries licensed it at 43–47% of rank variance) — does not account for the
re-ranking." Two problems. (a) Only the *strong* hypothesis is excluded; §3.2's first bullet says so
("a substantial depth contribution is not"), and the verdict is `inconclusive` twice. "It is not ADT
capture depth" and "does not account for the re-ranking" both overstate that, and the title itself
is carefully weaker ("not explained by antibody capture depth **alone**"). (b) The sentence has a
closing em-dash with no opening one and reads as a fragment; it is identical in v0.3, so it predates
this pass. **Fix:** "**It is not ADT capture depth alone.** … The technical explanation a referee
reaches for first — the frozen secondaries licensed it at 43–47 % of rank variance — does not
account for the re-ranking on its own."

## MINOR 10 — two frozen provenance documents disagree about which commit the p1 run cloned

The draft's PROVENANCE table (line 712) gives p1's "repository HEAD at run" as **`107fef0`**, matching
`review/p1_verdict_20261216.md` line 4 ("cloning BioFlow at `107fef0`"). The frozen extract cited in
the same row, `results/PROVENANCE_p1_v5.md` line 17, says "BioFlow HEAD the run cloned: **`258ecbe`**
(the commit carrying the amended script)". They cannot both be right, and `258ecbe` cannot be right:
`git log` dates `107fef0` at 04:54:30 ("p1 amendment 01: the reliability denominator was undefined")
and `258ecbe` at 05:01:45 ("p1 verdict…"), i.e. the verdict commit is seven minutes *later* and was
written *from* the run's output. `107fef0`, not `258ecbe`, is the commit carrying the amended script.
The draft is right and the frozen provenance file's parenthetical is wrong. Because `results/` is
frozen, the correction belongs in the draft. **Fix:** a footnote on the PROVENANCE table: "`results/
PROVENANCE_p1_v5.md` records the cloned HEAD as `258ecbe`; that is the verdict commit, made seven
minutes after the run and from its output. The amended script is at `107fef0`, which is what
`p1_verdict` and this table record."

---

# NOTE

## NOTE 1 — §2.7's position survives, and this is the first clean pass on it in four versions

Stated separately so it cannot be lost among the findings above. I attacked the withdrawal from both
directions and it holds.

**Is it too broad?** No. The three things §2.7 withdraws are each shown, not asserted, and I
re-derived all three:

| §2.7's claim | my recomputation |
|---|---|
| the split is a one-parameter family; members disagree on which term carries the fall | `d = c_B` / `c_T` / `(c_B+c_T)/2` → `t1` alone **+0.7757 / +0.7491 / +0.7681** (spread 0.0266), `t2` alone **−0.7001 / −0.5273 / −0.6309** (spread **0.1728**), sum invariant at +0.3920 in all three, identity error ≤ 5.6e-17 |
| the terms are a near-cancelling pair, not two pieces | Spearman(`t1`,`t2`) = **−0.8118246**; var 0.0448 / 0.0318 against var(sum) **0.01456** |
| `sign(t2) = −sign(c_T − c_B)` by algebra | **106 of 106** markers; min `r_T` = **+0.002187** |
| ρ(`t2`, ceiling shift) = −0.8013 is near a sign identity | **−0.8013049** |
| ρ(`t2`, transfer shift) is the frozen +0.68 sign-flipped by the reciprocal | **−0.7001385**; mean-`r_T` surrogate **−0.6292516** |
| the within-site row is a residual, hence an identity | `t1w + t2w ≡ d_norm_within` to **9.54e-18**; `t2w` spread across `d` **0.0087** against 0.0230 for `t1w` |

**Is it not broad enough?** The honest answer is that I looked for a fourth mechanism smuggled in
under the withdrawal and there is none. The section claims no mechanism, puts no sign on the bias,
keeps the exclusion of the strong hypothesis where it belongs (the position of two intervals
relative to +0.15, untouched by any of this), declines to read §2.4's descriptive arithmetic as an
attribution, and does not upgrade p1. The one place the withdrawal is over-sold is §1.2.4
(MAJOR 5), and the three places it was under-propagated are §2.5, §5.5 (MAJORs 1–2) and §2.6's
biology clause (MINOR 1) — all prose, none of them a defect in §2.7's reasoning. **§2.7 itself is
clean.** Given that each of the three previous versions introduced a new error of the same kind in
this section while fixing the last, the right reading of this pass is that withdrawing the mechanism
rather than replacing it was the correct move and worked.

## NOTE 2 — statistics I recomputed and that reproduce as stated

From `results/p1_model_free_S.tsv`, `p2_depth.tsv`, `p3_normalised.tsv`, the three summary JSONs and
`steps/operator_decomposition.py`. Deliberately overlapping the prior passes only where a v0.4
sentence needed re-checking.

p1 primary raw +0.7239660 ✅; disattenuated +0.7463651 ✅; `rel_MF` +0.9753459 from mean pairwise
+0.8683088, n=6 ✅; `rel_totalvi` +0.9646598 from +0.8198 ✅; construct gate +0.7448814 ✅ (JSON);
model-free gap +0.2319011 and ratio 0.7419 ("three quarters") ✅; mean `d_mf_site` +0.0479098,
mean abs +0.0917296, within mean abs +0.0135805 ✅; §2.3 null +0.0772401 ✅; mismatched pairing
+0.1057870 ✅; p2 primary +0.36870824271635416 ✅ (to the last digit, both scripts); partial
+0.5023534896960745 ✅; ρ(ceiling shift, `d_mf_site`) +0.6533631 and ρ(…, `d_site_totalvi`)
+0.6827916 ✅, ρ² = 42.69 % / 46.62 % ("43–47 %") ✅; mean ceiling shift +0.2026843 with 100 of 107 ✅;
−0.0059130 / +0.0908794 ✅; p3 primary +0.39090611381212687 and +0.4066816 ✅; CI width 0.3672940
("0.37") ✅; +0.0066816 above +0.40 ✅; `rel_norm` +0.9586820 from +0.7945383 ✅; normalised null
−0.2159004, CI [−0.3887838, −0.0326650] ✅; −0.0073420 / +0.0904663 ✅; `AB_GGT1` 3 usable draws,
106 markers with six, 1,926 marker-draws ✅; smallest ceiling anywhere 0.175747 against the 0.10 floor
✅; within-site mean ceiling shift +0.0157523 → "+0.0158" and 70 of 107 ✅, 13× ratio 12.867 ✅; §2.7's
+0.7373202 / +0.3909061 / +0.0814371 / −0.2159004, moves −0.3464141 / −0.2973375, difference
−0.0490766, CI [−0.2664763, +0.1579798] ✅; all twelve `fig5_*` values in `figure_values.json` ✅;
`p1_model_free_S.tsv` 9,913 bytes SHA-256 `aae69b86…77d3c5` and `p1_summary.json` 2,631 bytes
`b8a5de81…95df1a` on disk today ✅; §2.1's six cell floors ✅; the companion numbers +0.3126, 2.2×,
2.9×, ρ = 0.82 trace to `projects/cross_cohort_liability/manuscript/draft_v0.4.md` and "~122 shared
targets" to `projects/cross_cohort_liability/review/x0_why_this_cohort_20261214.md` ✅.

**Nothing in the draft fails to trace arithmetically.** The findings above are one deleted
disclosure, two unpropagated withdrawals, one over-sold contribution, one missing limitation, and
eight labelling or scope faults. Every number is right. This is the fourth consecutive pass at which
that has been true, and the fourth at which the defects are in what the numbers are said to mean.

## NOTE 3 — no pre-registration drift, and no fourth look anywhere

I looked for the three forbidden moves specifically. (a) p1's negative branch is nowhere upgraded:
§1.1, §3.2 bullet 2 and §5.4 state the asymmetry as pre-registered and no sentence reads a negative
as "the model made it up". (b) The depth question is not re-opened: §2.7 is declared post-hoc in its
first line, consumes no look, and §2.8 restates the single-run rule and correctly excludes the
already-frozen partial correlation from the list of forbidden further looks (that exclusion is
right, and v0.3's referee was right to demand it). §2.7's closing paragraph refuses the
operator-correction estimator under the same rule. (c) p2/p3 are nowhere presented as retracting p1.
Seed 20261216 is used throughout; the void p1 v4 read is still in the history with its defect named;
`AB_GGT1`'s two treatments are both logged by name. The working tree was clean at `bfec87b` — v0.3's
MINOR 6 (the uncommitted `fig5`) is cleared, the figure is committed as
`fig5_operator_split_is_not_unique.png`, the FIGURES table lists five figures, and
`figure_values.json` matches HEAD.

## NOTE 4 — the handoff's standing claim is now false

`review/HANDOFF_next_run.md` line 7 reads "No blocking finding is outstanding against v0.4." Four of
the five MAJOR findings above are blocking, and the handoff's own lines 47–50 — which state that the
explanation of the negative within-site null is withdrawn — are what MAJORs 1 and 2 are measured
against. The handoff should be updated in the same commit as the v0.5 fixes.

## NOTE 5 — scope of this pass

Fifteen findings, all prose-level fixes. None requires a run, a new estimator, a new
pre-registration, or a further look at the depth question on these 107 markers. The largest single
change is four sentences in §2.5. If MAJORs 1, 2, 3 and 5 are made and the ten MINOR items cleared,
I have nothing further against v0.5 on the evidence in this repository — and §2.7, the section that
blocked the last three versions, needs no change beyond MAJOR 3's one restored parenthesis.
