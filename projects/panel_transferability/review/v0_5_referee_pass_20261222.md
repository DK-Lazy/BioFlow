# Hostile referee pass on draft v0.5 — 22 December 2026

Written against `manuscript/draft_v0.5.md` at repository head `7247e96`, in a fresh context, by a
referee with no prior involvement in v0.1–v0.4. The four prior passes (`review/v0_1_…` through
`v0_4_referee_pass_20261222.md`) are taken as read; this pass does not re-report their findings
except where a finding was **not** in fact fixed, or was fixed in a way that introduced a new
defect, which is stated as such.

Nothing in `results/`, `review/*_verdict_*`, `review/*_prereg_*` or `manuscript/` was modified,
re-hashed or regenerated. All recomputation was done in a scratch directory outside the repository,
in-container on CPU, from the frozen `.tsv`/`.json` extracts and `steps/operator_decomposition.py`
only.

**No new analysis is proposed anywhere below.** Every fix is prose-only or a deletion. The depth
question is not re-opened. One number in v0.5 — §2.4's `+0.5255` — would require a new look to
verify; **I deliberately did not compute it**, and say so in MAJOR 2 and NOTE 3.

---

## BLOCKING: YES — five MAJOR findings, three of them blocking.

**§2.7's reasoning survives a fifth pass, and the propagation v0.4's referee demanded is present.**
This must be said first. I re-derived every quantity §2.7 asserts from the frozen tables and could
not break the one-parameter-family argument or the forced-sign argument. §2.5's null bullet, §5.5
and §1.2 item 4 **have** been rewritten, the withdrawn explanation is gone from all three, and I
attacked the rewrite from the over-propagation side as well — looking for a claim withdrawn that
still stands — and found none. The exclusion of the strong depth hypothesis is nowhere withdrawn,
p1 is nowhere qualified, the −0.4817 number is kept as a number with only its interpretation
withdrawn, and the "upper bound" label is attached to the partial correlation and to no other
quantity. **The withdrawal was propagated, and it was not over-propagated.**

The blocking findings are instead in the **two things v0.5 added by hand**: the upper-bound
re-framing is incomplete in the one place where it actually bites (MAJOR 1), and §2.4 has acquired a
statistic that is traceable to no run and to no pre-registration (MAJOR 2). The pattern of the
previous four rounds holds: **v0.5 fixed its predecessor's errors and introduced two of its own, in
the passages it rewrote.**

Blocking: MAJOR 1, MAJOR 2, MAJOR 3. MAJOR 4 and MAJOR 5 are not blocking but should go in before
submission.

---

# MAJOR

## MAJOR 1 (BLOCKING) — the "upper bound" re-framing is propagated to every *quotation* of +0.5024 and to none of the *inferences* that use its interval; §2.4 still rests half the exclusion of `reranking_is_capture_depth` on a lower bound the same draft now says is biased in the wrong direction

**Sections.** §2.4 lines 303–305 (the inference); the affirmative denials at §1.2 line 214, §2.7
lines 491–493, §5.8 lines 748–750; the qualified quotations at abstract line 114, §2.7 lines
499–503, §2.8 lines 531–532, §3.1.3 lines 572–573, §5.7 lines 731–732.

**Propagation audit, which is what I was asked for.** The *label* has been propagated correctly and
completely: the partial is called an upper bound in §2.7, §2.8, §3.1.3, §5.7, §5.8 and the abstract,
and §2.4 line 312 points at §5.7. It is applied to the partial and to nothing else — not to p2's
primary, not to p3's primary, not to p1. **Direction and scope of the label are right; the
consequences of it have not been drawn anywhere.**

**(i) The one inference that uses the partial's interval position is left standing unqualified.**
§2.4 lines 303–305: "both lie **entirely above** +0.15 (lower bounds +0.181 and +0.312), so
`reranking_is_capture_depth` is **excluded**." The second of those lower bounds is the partial's.
`review/p2_verdict_20261216.md` grounds the exclusion on exactly that pair ("the lower bounds being
+0.181 and +0.312"). An upward bias is **precisely** the direction that voids an "entirely above a
floor" inference: if +0.5024 is displaced upward by an unquantified amount, the depth-adjusted
association it estimates may sit lower, and nothing in the draft bounds how much lower. The paper
asserts three times — §1.2 line 214, §2.7 lines 491–493, §5.8 lines 748–750 — that the exclusion "is
decided by where an interval sits" and is untouched. For the partial component that is now false on
the draft's own reasoning, and the draft never notices because it only ever re-reads the *point
estimate*.

**(ii) The label is attached to a point estimate while its two-sided interval is quoted unaltered
in six places.** "+0.5024, CI [+0.3119, +0.6614] — an **upper bound**" is not a coherent object. A
95% interval around an estimator biased upward by an unquantified amount does not cover the target
at 95%, and its *lower* limit is the limit with no surviving interpretation at all. Every downstream
use of the partial in this draft uses the interval, not the point estimate: the +0.15 exclusion uses
the lower limit, the "not resolvable to +0.40" reading uses the upper. The re-framing has to reach
the interval or it reaches nothing.

**The exclusion itself is probably safe — but not for the reason the draft gives.** It survives on
p2's primary (lower bound +0.181) and p3's disattenuated primary (+0.215), which are the two
pre-registered looks §3.1.2 actually cites. Those are ratio-formed, and §2.7/§5.8 decline to sign
their bias in either direction — so the honest statement is that the exclusion rests on two
statistics of unknown bias direction plus one now known to be biased in the unhelpful direction, not
on "where an interval sits" simpliciter.

**Fix,** either of:
- (a) Preferred. In §2.4, after "lower bounds +0.181 and +0.312", add: "— and see §5.7: the second of
  these is biased upward, so the exclusion is carried by the primary. The verdict document's
  two-component reading is reproduced as frozen; this paper does not lean on the partial's lower
  bound." Then change §5.8's "It does not weaken the exclusion" to "It does not weaken the exclusion,
  which the primary carries on its own."
- (b) Retract the words "upper bound" everywhere and write instead "may be displaced upward by an
  unquantified amount; the direction is stated in §5.7 and cannot be corrected here". This keeps the
  honesty and stops the draft asserting a bound it then uses as a two-sided estimate.

---

## MAJOR 2 (BLOCKING) — §2.4 now reports `+0.5255`, a statistic traceable to no recorded run and no pre-registered read, which contradicts the draft's own traceability guarantee, p2's pre-registration, §2.8 and §5.7; and the reason given for it is a category error

**Section.** §2.4 lines 307–312 (new in v0.5).

**What is claimed.** "On p3's 106-marker subset the same partial is **+0.5255**, +0.023 higher — the
same order of magnitude as the pooling-order effect disclosed in §2.5, and not a difference either
number's interval resolves."

**Provenance.** `+0.5255` exists in exactly one place in this repository:
`review/v0_4_referee_pass_20261222.md`, MAJOR 4(ii), as "+0.5254930" — a **referee-side scratch
computation**, in a review document, with no CI, no verdict component and no frozen output. It is in
no `results/` file and in no verdict. Four statements in the draft are inconsistent with carrying it:

- Front matter lines 3–4: "Every number below is traced to a recorded run and a pre-registered read."
- `review/p2_prereg_depth_20261216.md` lines 85–88, specifying the secondary: the partial "is the
  same p1 primary with depth removed; **it uses all 107 markers**, no ratio and no guard". A
  106-marker version is outside the pre-registered specification of the statistic.
- §2.8 lines 526–528: "a **partial** correlation is not a further look to be taken, because it was
  already pre-registered in p2, **run once, and frozen**." §2.4 now reports it run twice.
- §5.7 line 733: "This is prose about an existing frozen statistic and is **not a further look** at
  these markers." True of §5.7; untrue of §2.4's new number.

I did **not** recompute `+0.5255`. Verifying it would require computing a partial correlation between
the depth quantities on a marker subset of this panel, which is the move p3's pre-registration
forbids. The finding does not need the recomputation: whatever its value, it is not traceable to a
frozen file, and that is the defect.

**The explanation given for it is also wrong.** The paragraph frames the gap as a pooling-order
effect — "it is computed on 107 markers in p2's pooling order, where p3's primary is on 106 in the
per-draw-ratio order … the same order of magnitude as the pooling-order effect disclosed in §2.5".
**The partial has no pooling order.** It forms no ratio; all three of its inputs — `d_mf_site`,
`d_site_totalvi`, `ceiling_shift` — are pooled-`r` quantities from p1/p2, and there is no per-draw
variant of it anywhere. The +0.023 is therefore attributable entirely to **deleting one marker**
(`AB_GGT1`). That the numerical coincidence with §2.5's +0.022 pooling-order effect is a coincidence
is bad enough; worse, the paragraph presents it as reassurance when a single-marker deletion moving a
107-marker partial by 0.023 is a **leverage** observation, and the draft's own §5.6 makes `AB_GGT1`
the one marker whose treatment differs between sections.

**Fix.** Delete `+0.5255` and the clause that explains it. Keep the disclosure the fourth pass
actually asked for and nothing more: "— on all 107 markers and in p2's pooling order, so it is not
set-matched to §2.5's +0.4067." If the set sensitivity is to be mentioned at all, it must be
mentioned as unquantified, because quantifying it is a further look.

---

## MAJOR 3 (BLOCKING) — §5.7 signs the bias "in a known direction" with no evidence in the paper, on an independence assumption this ceiling's construction violates, and against the frozen p2 verdict, which says the opposite about the same statistic and is not cited

**Section.** §5.7 lines 724–733 (new in v0.5).

**(i) No evidence appears in the paper.** §5.7 asserts "biases the partial in a known direction —
**upward**, toward the unadjusted +0.7240" and offers a one-line textbook appeal. The only
demonstration anywhere is the noise-injection table in `review/v0_4_referee_pass_20261222.md` MAJOR
4(i), which is not a frozen output, is not cited in the draft, and cannot be cited in a manuscript. A
referee reads a signed bias claim with nothing behind it.

**(ii) The assumption behind it fails on these data.** Incomplete-adjustment attenuation gives a
*known* direction only when the covariate's measurement error is classical — independent of both
variables. Here `ceiling(Q)_m` is a split-half reliability of **the same ADT counts** whose Spearman
against the cognate transcripts **is** `r_MF(Q)_m` (§4.2 and §4.3 read the same count matrix for the
same marker in the same cells). The covariate's error is therefore not independent of the error in
`d_mf_site`, one of the two variables being correlated. The v0.4 pass's simulation added
*independent* Gaussian noise to `ceiling_shift` — i.e. assumed exactly the condition that is not met.
With shared sampling error between covariate and variable, residual-confounding bias is not
sign-determined.

**(iii) A never-edited verdict document says the opposite, about this statistic, and is not
reconciled.** `review/p2_verdict_20261216.md`, "Why the primary is lower than the secondary": "the
partial correlation residualises on the ceiling's *rank* and is **far less sensitive to it**" and
"both are attenuated **downward** by an unknown amount … the true value sits above these intervals."
v0.5 now tells the reader the same statistic is biased **upward** by ceiling error. Both can be true
of different mechanisms (disattenuation versus residual confounding), but a paper that reports its
frozen verdicts verbatim cannot assert the reverse of one of them in a limitation without saying it
is doing so.

**(iv) Inconsistent standard of evidence within one draft.** §2.7 refuses to sign the operator's bias
precisely because it cannot establish a direction, and §5.8 makes "we cannot say in which direction it
errs" a headline limitation. Two sections later, a bias is signed on an unverified premise. A referee
will put those two paragraphs side by side.

**Fix.** Keep the limitation, drop the certainty: "Conditioning on a covariate measured with error
adjusts for it incompletely, which displaces the partial toward the unadjusted association rather
than away from it **when that error is independent of the quantities correlated**. Here it is not
fully independent — the ceiling is a split-half of the same ADT counts that enter `r_MF` — so the
displacement is expected to be upward but is not established, and `review/p2_verdict_20261216.md`
reaches the opposite conclusion about the partial's sensitivity to ceiling error by a different
route. Neither can be settled from any frozen output, and no correction is attempted." Then MAJOR 1
becomes a one-line change rather than a re-framing.

---

## MAJOR 4 (not blocking) — §2.7's within-site withdrawal is right in outcome and wrong in its stated reason, and one sentence of it contradicts the number printed in the same clause

**Sections.** §2.7 lines 470–477 (pre-existing, unchanged since v0.4 — missed by all four prior
passes), propagated verbatim into v0.5's new text at §2.5 lines 357–359 and §3.2 lines 596–599.

**(a) "It is the same residual each time" is false, and the draft prints the refutation beside it.**
Line 472–473: "`t2`'s apparent stability across `d` (spread **0.0087**, against 0.0230 for `t1`) is
mechanical rather than evidential: **it is the same residual each time**." Within site `t1 =
d_mf_within/d` and `t2 = d_norm_within − t1`, so `t2` moves whenever `d` moves. Recomputed from the
frozen tables, ρ(`t2`, `d_within_site_totalvi`) = **−0.4817 / −0.4813 / −0.4900** for `d` = `c_B` /
`c_T` / `(c_B+c_T)/2`. A spread of 0.0087 is *produced by* `t2` not being the same residual each
time. The sentence asserts a nonzero spread and denies its cause in the same clause.

**(b) "The correlation is the null rewritten" is a non sequitur, and §2.7 does not apply it to the
across-site row.** `t1 + t2 ≡ d_norm_site` holds by construction in the **across**-site row too —
that is exactly what the invariant column of §2.7's table demonstrates — and §2.7 does not dismiss
the across-site `t2` on that ground; it dismisses it on the forced-sign ground. Nor is a residual a
proxy: for `d = c_B` the within-site remainder **is** `r_SD(1/c_SD − 1/c_SB)` exactly, the genuine
between-set ceiling-difference term, not an approximation to it. The withdrawal is nonetheless
correct — for the across-site reason applied within site: that term's sign is forced by the sign of a
divisor, whatever the data, so its anti-correlation with the transfer within-site shift is not
evidence of a pathway. As drafted, the paper's one surviving §2.7 argument runs on two different
standards for the two rows, and gives the weaker one where it matters most, because this is the
justification §2.5, §3.2 and §5.5 all now cite for calling the sign unexplained.

**Fix.** Replace "it is not a pathway; it is the null rewritten" with the forced-sign reason, which
is available and stronger; and delete "it is the same residual each time" or replace it with "it is a
residual recomputed against a shifting `t1`, so its near-constancy is a property of that arithmetic
rather than a measurement."

---

## MAJOR 5 (not blocking) — §3.1 item 2, rewritten in v0.5 to stop claiming the converse, still claims the converse in its fourth sentence

**Section.** §3.1 lines 558–564.

The heading and first three sentences are now right: "The strong depth hypothesis is excluded; the
remainder is not resolved … we do not claim the converse — that depth is immaterial." The next
sentence, carried over from v0.4, reads: "The technical explanation a referee reaches for first,
that the frozen secondaries licensed depth at 43–47 % of rank variance, **does not account for the
re-ranking**."

"Does not account for the re-ranking" **is** the converse the sentence before refuses.
`review/p2_verdict_20261216.md` states the licensed reading in terms: "capture depth is **a large
part** of the cross-site re-ranking and is demonstrably not all of it." Two `inconclusive` verdicts
license "not all of it" and nothing stronger. This is the one place where a verdict-exceeding claim
survived a hand rewrite of the very passage that was rewritten to remove verdict-exceeding claims
(v0.4's MINOR 9).

**Fix.** "…does not account for **all** of the re-ranking, and the verdicts do not say how much of it
it does account for."

---

# MINOR

## MINOR 1 — §2.7's new cross-reference points at a section that does not carry the number
Line 464–465: "ρ(ceiling shift, transfer site shift) = **+0.6812** on p3's 106-marker primary set
(**§2.4 reports +0.6828 on all 107**)". §2.4 reports no such value: lines 305–307 mention the
identity check without stating either correlation. +0.6828 appears in §1 (Q2, as "+0.683") and in the
abstract (as "0.65–0.68"), and is frozen in `p2_summary.json`. Both recomputed here and correct
(+0.6811951 on 106, +0.6827916 on 107). v0.4's MINOR 4 asked for the marker-set labels; v0.5 supplied
them and attached a pointer to the wrong section. **Fix:** "(+0.6828 on all 107 markers — §1 Q2,
`p2_summary.json` — and +0.6812 on these 106)".

## MINOR 2 — v0.4's MINOR 5 is not fixed; this is the third consecutive pass to report it
§2.6 line 388 gives "mean **+0.2032**, sd **+0.1497**, mean²/(mean²+var) = 0.648" two sentences below
a table giving **+0.2027** and **100 of 107**; the abstract lines 121–124 repeats the mix in one
sentence. Recomputed: 107 markers → 0.202684 / 0.149074 (ddof 1) / 0.648946; 106 markers → 0.203222 /
0.149678 / 0.648312. The prose is the 106-marker value. Raised as v0.3 MINOR 2, again as v0.4 MINOR 5
with a suggested wording, and not acted on either time. **Fix:** the wording v0.4 supplied — "(on the
106 markers of §2.7's decomposition: mean +0.2032, sd +0.1497)".

## MINOR 3 — v0.4's MINOR 6 is not fixed; also third pass
Abstract lines 125–127: "+0.0479 → −0.0059 pooling r then dividing, −0.0073 taking the ratio per
draw" and "+0.0917 → +0.0909 and +0.0905". All five reproduce (−0.0059130 / −0.0073420 / +0.0917296 /
+0.0908794 / +0.0904663), but −0.0059/+0.0909 are 107-marker and −0.0073/+0.0905 are 106-marker, still
unlabelled. **Fix:** "(107 and 106 markers respectively)".

## MINOR 4 — v0.4's MINOR 7 is not fixed, and MAJOR 2 makes the omitted clause load-bearing
§2.7 lines 495–496 still quote p2's pre-registration as "the same p1 primary with depth removed, no
ratio and no guard", cutting the clause "**it uses all 107 markers** … so it is the robustness check
on the primary rather than a second question". The truncated words are now the exact words §2.4's
new +0.5255 contradicts. Separately, the partial's own pre-registered verdict component —
`inconclusive`, its interval crossing +0.40 — is still not repeated at abstract line 114, §2.7 line
497, §2.8 line 528 or §3.1.3 line 572, where the statistic is elevated.

## MINOR 5 — v0.4's MINOR 1 is half-fixed: §2.6 still asserts what §5.11 denies
Lines 384–386 now read "…before the remainder can be called **biological** — though §2.7 and §5.11
are the reasons this paper does not take that last step". The hedge was added; the assertion was not
removed. §5.11: "Normalising by the ceiling removes a technical quantity; **it does not license
calling the remainder biological**." As written §2.6 still tells the reader that normalisation is the
step that would license a biological reading. **Fix:** v0.4's wording — "before the remainder can be
read as a property of the cells (§5.11)".

## MINOR 6 — §2.5's null bullet keeps unhedged the one phrase §5.5 goes out of its way to disown
Lines 354–355: "(no amount of added noise drives a near-zero correlation negative; noise attenuates
it toward zero)", stated flat. §5.5 lines 708–711: "split-half ceiling estimation error lands wholly
in that residual and is *not* covered by v0.2's additive-noise simulation, **so 'noise cannot produce
it' is not established either**." §2.5 does concede the same point five lines later, so the bullet is
self-inconsistent rather than in conflict with §5.5 — but a reader of §2.5 alone takes away the
general claim. **Fix:** "(v0.2's account turned on additive noise attenuating a near-zero correlation
toward zero rather than through it; see §5.5 for why that does not settle the sign for every kind of
noise)".

## MINOR 7 — the abstract qualifies the partial on its second appearance and not its first
Line 86 gives "(partial ρ = +0.502, CI [+0.312, +0.661])" unqualified, immediately beside +0.407;
line 114 then calls the same number an upper bound. The §2.4 table row (line 300) also carries no
marker and points nowhere; the pointer is seven lines further down at line 312. First mention should
carry the qualification or a pointer.

## MINOR 8 — the abstract's "+0.737 to +0.391" is a 106-marker fall in an abstract whose headline is 107-marker
Line 98. Both reproduce (+0.7373202, +0.3909061 on the 106 of p3's primary), and §2.7 line 414–415
explains the set change — in §2.7. The abstract has just given the primary as +0.724/+0.746 on 107 and
never says the fall is measured elsewhere. Same family as MINOR 2 and MINOR 3.

## MINOR 9 — "for *any* choice of `d` … exact to 2.2 × 10⁻¹⁶" attaches a `d`-specific figure to a `d`-general claim
Line 432–433. 2.220446e-16 is reproduced exactly, but only for `d = c_B` with `t2` in its closed form
`r_T(1/c_T − 1/c_B)` — which is the script's definition and is the only `d` for which that closed form
is `t2`. Computed as the remainder, for all three `d`, the maximum absolute identity error is
**5.55e-17**. The claim is conservative, so nothing downstream is wrong; the attribution is loose.
**Fix:** "exact to 2.2 × 10⁻¹⁶ on all 106 markers (`d = c_B`, `t2` in closed form; 5.6 × 10⁻¹⁷ with
`t2` taken as the remainder, for each of the three `d` below)".

## MINOR 10 — the draft states that p4 has not been run; the repository says it has
§5.9 line 762 ("it has not been run"), §3.1.2 line 564 ("the transcript channel is untested"), and the
status note lines 853–854 ("p4 … not yet run"). `git log` carries `c62969e` "p4 ran: the transcript
channel's site depth shift is bounded away from zero, inconclusive at the bound", committed after
`7247e96` (this draft), and `review/HANDOFF_next_run.md` lines 82–123 record a completed single
pre-registered run, three gates passed, verdict `transcript_depth_site_effect_inconclusive`,
`D_rna` = +0.0443, CI [+0.0276, +0.0602]. **No p4 number may be cited** — `results/p4_*` does not
exist and the handoff's own numbers are read off a screen log and marked "not citable" — but the
paper must not assert the run has not happened. The front matter's "Three pre-registered looks were
taken" (line 6) is the same staleness. **Fix at the freeze**, in the commit that writes
`results/p4_*` and `review/p4_verdict_20261222.md`: "run once and reported separately; §5.9 is not
revised from it here."

## MINOR 11 — the "four withdrawals" count flattens a distinction the paper is otherwise careful about
Line 50: "**Four** unsupported positive claims have now been withdrawn in succession, three of them
from the same section." The fourth is the demotion of v0.4's word "untouched" to an upper bound — a
qualification being strengthened, not an unsupported positive claim being withdrawn, and not part of
the §2.7 mechanism sequence. Counting it with the other three inflates the series by one. **Fix:**
"Three unsupported positive claims have been withdrawn in succession, all from the same section, and
one over-strong qualification has been corrected."

---

# EDITORIAL

- **Hand edits broke the file's line wrapping.** Lines 386, 440, 532, 563 and 748 run well past the
  column the rest of the draft keeps, each at the exact point where v0.5 spliced new text into an old
  sentence. Harmless, but they are a map of the passages that changed and should be re-wrapped before
  anyone diffs this against v0.6.
- **§2.4 line 307: "Two scope notes on the secondary", followed by three** (marker set, pooling order,
  upper bound). If MAJOR 2 is fixed it becomes two again.
- **Line 456–457: "each term carries two to three times the variance of their sum."** var(`t1`)/var(sum)
  = 0.044799/0.014559 = **3.08**, just outside the stated range; var(`t2`)/var(sum) = 2.18. "Two to
  three" → "between two and three times" is still wrong; use "roughly two to three times" or give the
  ratios.
- **§2.5 line 369–370 prints ρ to seventeen significant figures** ("+0.36870824271635416") to make a
  transcription point. That is the right thing to do there, and §2.5's table at lines 333–334 printing
  seven ("+0.3909061") is also fine, but the draft should say once, in §4.5, that full precision is
  printed where a reproduction claim is being made and four decimals elsewhere.

---

# NOTE

## NOTE 1 — §2.7 survives its fifth pass, and the propagation is both complete and correctly scoped
This is the most important result of the pass. I re-derived the whole of §2.7 from the frozen tables
and attacked the withdrawal from both sides.

*Under-propagation (what v0.4's referee found):* **cleared.** §2.5's null bullet, §5.5 and §1.2 item 4
no longer carry v0.3's ceiling-difference explanation; all three now say the sign is unexplained;
§2.6 lines 391–393 and §3.2 lines 595–601 agree with them; the abstract names the null at lines
115–118 with its interval and calls it unexplained, which it did not in v0.4. No sentence anywhere in
v0.5 says the negative within-site null is accounted for.

*Over-propagation (what I was asked to look for):* **none found.** Specifically, these all still
stand and were not swept up in the withdrawal — (a) the −0.4817 correlation is retained as a frozen
number with only its interpretation withdrawn, which is correct; (b) the exclusion of
`reranking_is_capture_depth` is nowhere withdrawn or hedged into nonexistence; (c) p1's primary and
§2.3's null are untouched, and p1 is not qualified by any §2.7 sentence; (d) §2.6's 13× and the
mean/dispersion arithmetic are retained as arithmetic with the attribution declined, which is the
right split; (e) the "upper bound" label is attached to the partial correlation and to nothing else —
I checked every occurrence of +0.5024, +0.3687, +0.4067, +0.7240 and +0.7464 in the file.

*The reasoning itself:* the one-parameter-family argument and the forced-sign argument both hold, and
I could not construct a fourth mechanism out of the frozen tables. MAJOR 4 is a defect in **how the
within-site row's withdrawal is justified**, not in whether it should be withdrawn.

## NOTE 2 — statistics I recomputed, and that reproduce as stated
From the three frozen TSVs, the three summary JSONs, `steps/operator_decomposition.py` and `git log`.

p1 primary +0.7239660 / +0.7463651, CI [+0.6223648, +0.8430531] ✅; `rel_MF` +0.9753459, construct
+0.7448814 ✅; model-free gap +0.2319011 against +0.3125649 ✅; mean `d_mf_site` +0.0479098, mean abs
+0.0917296, within mean abs +0.0135805 ✅; §2.3 null +0.0772401 and the mismatched pairing +0.1057870
✅; p2 primary +0.36870824271635416 and partial +0.5023534896960745 ✅; ρ(ceiling shift, `d_mf_site`)
+0.6533631 and ρ(…, `d_site_totalvi`) +0.6827916, ρ² 42.69 %/46.62 % ("43–47 %") ✅; mean ceiling shift
+0.2026843, 100/7/0 of 107 ✅; −0.0059130/+0.0908794 ✅; p3 +0.39090611381212687 / +0.4066816, CI
[+0.2154467, +0.5827407], width 0.3672940 ("0.37"), +0.0066816 above +0.40 ✅; `rel_norm` +0.9586820,
construct +0.6459984, null −0.2159004 CI [−0.3887838, −0.0326650] ✅; −0.0073420/+0.0904663 ✅;
`AB_GGT1` 3 usable draws, the other 106 all six, 1,926 marker-draws ✅; min ceiling 0.175747 against the
0.10 floor, guard drops nothing in p2 ✅; +0.0157523 → "+0.0158", 70 of 107, 13× = 12.87 ✅.

§2.7 in full: identity 2.220446e-16 closed-form / 5.55e-17 as remainder ✅; across `t1` alone
+0.7757/+0.7491/+0.7681, spread 0.026642 ✅; `t1+t2` +0.3920 invariant across all three `d` ✅; `t2`
alone −0.7001/−0.5273/−0.6309, spread 0.172839 ✅; within `t1` +0.0733/+0.0963/+0.0837, spread 0.023014
✅; within `t2` spread 0.008666 ✅; var 0.044799/0.031796/0.014559 ✅; ρ(`t1`,`t2`) −0.8118246 ✅;
ρ(`t2`, ceiling shift) −0.8013049 ✅; ρ(`t2`, transfer) −0.7001385 ✅; −0.6292516 with `r_T` at its panel
mean ✅; `r_mf_T` > 0 on 106/106 and 107/107, min +0.002187 ✅; `r_mf_S_B` negative on **5** of 106, min
−0.137960 ✅ (abstract line 104–105 correct, and v0.4's MINOR 2 properly fixed); max|`t1+t2` − p2-order
`d_norm_site`| = 4.8256e-07 ("4.8 × 10⁻⁷") ✅; max|`t1+t2` − p3-order primary| = 0.0220194, sd 0.1203526,
18.296 % ("0.0220, 18.3 %, sd 0.1204") ✅; the observation table +0.7373202 / +0.3909061 / +0.0814371 /
−0.2159004 and the moves −0.3464 / −0.2973 / −0.0491 ✅.

**Nothing in the draft fails to trace arithmetically, except `+0.5255`, which traces to a review
document rather than a run** (MAJOR 2). This is the fifth consecutive pass at which the arithmetic is
sound and the defects are in what the numbers are said to mean.

## NOTE 3 — forbidden moves: p1's negative branch is intact; the single-run discipline has one breach
(a) **p1's asymmetry is nowhere upgraded.** §1.1 lines 184–187, §3.2 lines 584–587 and §5.4 lines
698–701 all state it as pre-registered, and no sentence in v0.5 reads a negative as "the model made it
up". v0.5's changes to §3.1.2 move in the safe direction. (b) **p2/p3 nowhere retract p1**; §3.2's
third bullet and §2.7's "It does not touch p1" are both correct, and the partial's new qualification
is confined to the partial. (c) **One breach of the single-run discipline: §2.4's +0.5255** (MAJOR 2).
§2.7 remains correctly declared post-hoc and consumes no look; §5.7's and §5.8's new prose really is
prose about frozen statistics; §2.7's closing paragraph still refuses the operator-correction
estimator under the same rule. I did not compute +0.5255, or any correlation between the depth
quantities that the draft does not already print, and every correlation I did recompute was already
asserted in the draft or in a prior pass.

## NOTE 4 — the new PROVENANCE footnote is correct in every particular, and the reproduction claims hold
Lines 785–790. Verified against `git log`: `258ecbe` is the p1 **verdict** commit, 2026-12-16
05:01:45; `107fef0` is the **amendment** commit, 04:54:30; `review/p1_verdict_20261216.md` line 4 says
the run cloned `107fef0`, so the table is right and the frozen file is wrong — and
`results/PROVENANCE_p1_v5.md` line 17 is self-contradictory on its own face ("`258ecbe` (the commit
carrying the amended script; the verdict document was committed at `258ecbe`…)"). Recording it in the
draft rather than editing `results/` is the correct handling. Also verified: `75f6567` is the p2
pre-registration, `003deae` the p3 amendment plus script, both before their runs; §2.9's two SHA-256s
and byte counts match the files on disk today (`aae69b86…77d3c5`, 9,913 bytes; `b8a5de81…95df1a`,
2,631 bytes); five figure files exist and the FIGURES table lists five; README line 43 says five;
`steps/operator_decomposition.py`'s docstring no longer asserts the withdrawn attribution (v0.4's
MINOR 8 cleared) and still emits the same values.

## NOTE 5 — what I could not break, stated explicitly because the brief asks for it
Three things resisted everything I tried. **First, §2.7.** Five passes, three of which broke it; this
one did not, and neither did the fourth. I take its position as settled on the evidence in this
repository. **Second, the direction of the partial's bias as a qualitative matter** — MAJOR 3 attacks
the word "known" and the missing reconciliation with p2's verdict, not the plausibility of an upward
displacement; given that `ceiling_shift` correlates positively with both variables (+0.6534 and
+0.6828), upward is the direction I would also expect, and I could not construct a case for the
opposite sign. The defect is that the draft asserts it as established and then uses it asymmetrically.
**Third, the exclusion of `reranking_is_capture_depth` itself.** MAJOR 1 breaks the draft's *stated
grounds* for it, not the conclusion: p2's primary lower bound +0.181 and p3's +0.215 carry it without
the partial, and nothing in v0.5 or in §2.7 bears on where those two intervals sit.

## NOTE 6 — the handoff's standing claim, again
`review/HANDOFF_next_run.md` line 7–9 reads "No blocking finding is outstanding against v0.5 — but
that sentence was also written about v0.4 and was false within the hour". It was false again. Three of
the five MAJOR findings above are blocking. The handoff's lines 47–57, which record the upper-bound
change and the +0.5255 disclosure as done, are what MAJORs 1, 2 and 3 are measured against, and
line 56's "in §2.4, §2.7, §2.8, §3.1, §5.7, §5.8 and the abstract" is an accurate account of where the
*label* went and an inaccurate account of what was thereby fixed. Update it in the same commit as the
v0.6 fixes.

## NOTE 7 — scope of this pass
Five MAJOR, eleven MINOR, four editorial, seven NOTE. None requires a run, a new estimator, a new
pre-registration, or a further look at the depth question on these 107 markers — and one of the
findings (MAJOR 2) is that v0.5 took such a look. The largest single change is two sentences in §2.4
plus the deletion of one number. If MAJORs 1, 2 and 3 are made, §2.4's new paragraph becomes one
clause, §5.7's new paragraph loses one word, and the paper's position is unchanged in substance —
which is the point.
