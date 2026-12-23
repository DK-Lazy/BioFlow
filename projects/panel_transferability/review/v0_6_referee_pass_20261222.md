# Hostile referee pass on draft v0.6 — 22 December 2026

Written against `manuscript/draft_v0.6.md` at repository head `793dfcc`, in a fresh context, by a
referee with no prior involvement in v0.1–v0.5. The five prior passes (`review/v0_1_…` through
`v0_5_referee_pass_20261222.md`) are taken as read; this pass does not re-report their findings
except where a finding was **not** fixed, was fixed in a way that introduced a new defect, or was
fixed by applying a prior pass's suggested wording without checking it against the rest of the
paper — which is this round's dominant failure mode.

Nothing in `results/`, `manuscript/`, `review/*_prereg_*`, `review/*_verdict_*` or
`review/p4_run_record_20261222/` was modified, re-hashed or regenerated. All recomputation was done
in a scratch directory outside the repository, in-container on CPU, from the frozen `.tsv`/`.json`
extracts, `manuscript/figures/figure_values.json` and `git log` only.

**No new analysis is proposed anywhere below.** Every fix is prose-only or a deletion. The depth
question is not re-opened and no new look at these 107 markers was taken. I did not recompute
`+0.5255` — see MAJOR 2; it does not need recomputing to be a finding.

---

## BLOCKING: YES — five MAJOR findings, four of them blocking.

**What survives, said first.** §2.7 survives a sixth independent re-derivation: I rebuilt the whole
one-parameter family from the frozen tables and every number it asserts reproduces (NOTE 1), the
identity, the invariance of the sum, the attribution spreads, the forced-sign count and the variance
decomposition included. v0.5's three blocking findings are substantively fixed: the "upper bound"
label is gone from every quotation of +0.5024 (it now appears nowhere in the paper outside the
changelog), §2.4 no longer rests the exclusion on the partial's lower bound, §5.7 no longer calls
the bias direction "known" and now cites the verdict it disagrees with, and §5.7's quotation of
`review/p2_verdict_20261216.md` is verbatim and fairly framed. p4 containment is complete: not one
p4 number appears anywhere in the draft (NOTE 2), and §5.9 matches `p4_run_status_20261222.md` in
every particular I could check.

**The blocking findings are in what v0.6 wrote by hand.** The pattern of five rounds holds for a
sixth. Two are in passages v0.6 rewrote to fix a prior finding — §3.1 item 2, where the supplied
wording was discarded and a worse sentence written in its place (MAJOR 1), and §2.6, where the
supplied wording was pasted in without being read against §2.2 and §3.2 (MAJOR 4). The other two are
in the v0.6 changelog, which is new prose describing deletions and has never been refereed: it
claims a correction to §2.7 that was not made and misidentifies the sentence it claims to have
replaced (MAJOR 3), and it re-prints the one number the same paragraph certifies as untraceable
(MAJOR 2).

Blocking: MAJOR 1, MAJOR 2, MAJOR 3, MAJOR 4. MAJOR 5 is not blocking but should go in before
submission.

**Counts: 5 MAJOR (4 blocking), 11 MINOR, 4 EDITORIAL, 8 NOTE.**

---

# MAJOR

## MAJOR 1 (BLOCKING) — §3.1 item 2 attributes to p2's verdict a sentence that reverses it, and in reversing it upgrades two `inconclusive` verdicts into a quantified positive claim the paper refuses to make two items later

**Section.** §3.1 item 2, lines 603–604 (new in v0.6; replaces the sentence v0.5's MAJOR 5 flagged).

**Passage.**

> What the two looks license is narrower, and is the wording of p2's verdict: a large part of the
> re-ranking is demonstrably **not** ADT capture depth, and not all of it.

**What is wrong.** This is not the wording of p2's verdict; it is its inverse.
`review/p2_verdict_20261216.md` reads, in the line the draft is paraphrasing:

> The honest one-line reading: **capture depth is a large part of the cross-site re-ranking and is
> demonstrably not all of it, and this run cannot say how much of the remainder is real.**

The verdict assigns *a large part* to depth. The draft assigns *a large part* to not-depth. The
subject and the predicate have been exchanged, in the direction that favours the paper, and the
exchange is presented as a quotation of a frozen document. The trailing clause "and not all of it"
is the verdict's own clause left stranded after the swap, where it now parses as "a large part is
not all of it" and says nothing.

**It also contradicts the two items on either side of it.** §3.1 item 3, nine lines down: "How large
that term is we do not know, and dividing by a ceiling does not tell us." §3.2 first bullet: "The
strong hypothesis is excluded; a substantial depth contribution is not." §2.4's own scope note:
"How much of the gap … is **not quantified here**." Two `inconclusive` verdicts license "not all of
it" and nothing stronger; "a large part … is demonstrably not ADT capture depth" is a quantification
and it is the one the pre-registrations were written to withhold.

**History.** v0.5's MAJOR 5 reported the predecessor of this sentence, quoted the verdict's line in
full, and supplied the fix: "…does not account for **all** of the re-ranking, and the verdicts do
not say how much of it it does account for." v0.6 did not apply it; it deleted the sentence and
wrote a new one with a worse defect. This is now the fifth consecutive version in which a hand
rewrite of a verdict-exceeding passage produced a new verdict-exceeding passage.

**Fix.** Quote the verdict as written, or drop the attribution:

> What the two looks license is the wording of p2's verdict — capture depth is a large part of the
> cross-site re-ranking and is demonstrably not all of it, and these runs cannot say how much of the
> remainder is real.

---

## MAJOR 2 (BLOCKING) — the untraceable `+0.5255` is deleted from §2.4 and re-printed in the front matter, so the number v0.6 certifies as traceable to no run is still in the manuscript, eighteen lines after the sentence guaranteeing that none is

**Section.** Front matter, line 60 (new in v0.6).

**Passage.**

> (ii) §2.4 had acquired **+0.5255**, a 106-marker partial traceable to no recorded run and to no
> pre-registered read — it existed only as a scratch computation inside v0.4's referee document …
> The number and its explanation are **deleted**.

**What is wrong.** They are not deleted. The explanation is deleted and the number is moved. `0.5255`
occurs nowhere in `results/`, nowhere in `manuscript/figures/figure_values.json` and in no verdict or
pre-registration; its only source in this repository is
`review/v0_4_referee_pass_20261222.md` MAJOR 4(ii), as "+0.5254930" — a referee-side scratch
computation with no CI, no verdict component and no frozen output. The project's standing rule is
that a manuscript number traceable only to a review document is blocking, and v0.5's NOTE 3(c)
recorded this one as the series' single breach of the single-run discipline. v0.6 acknowledges all
of that and then prints the digits anyway.

**The placement makes it worse than it was in §2.4.** Front matter lines 3–4: "Every number below is
traced to a recorded run and a pre-registered read." `+0.5255` is now the first numeric claim after
that guarantee rather than a buried scope note, and it reaches a reader who has not yet met §2.4.
§2.8's restored "run once, and frozen" is true of the body and false of page one.

**The withdrawal is fully recordable without it.** Standing practice is that withdrawn claims are
recorded, not erased — but what is recorded here is a *defect of provenance*, and the defect is
nameable without reproducing its product. Compare v0.1's withdrawn depth attribution, recorded
throughout §2.7 by description.

**Fix.** Strike four digits:

> (ii) §2.4 had acquired a second, 106-marker partial correlation traceable to no recorded run and
> to no pre-registered read — it existed only as a scratch computation inside v0.4's referee
> document — and the pooling-order explanation given for it was a category error, since the partial
> forms no ratio and has no pooling order. The number and its explanation are **deleted**; its value
> is not reproduced here.

---

## MAJOR 3 (BLOCKING) — the v0.6 changelog claims §2.7's within-site withdrawal has been "restated on the forced-sign ground"; it has not been restated at all, the sentence it claims to have replaced is not the sentence that carried the withdrawal, and the forced-sign ground is weaker within site than the claim implies

**Sections.** Front matter lines 69–72 (new in v0.6); §2.7 lines 507–517 (the paragraph it
describes).

**Passage.**

> Two further corrections: §2.7's within-site withdrawal is restated on the **forced-sign** ground
> rather than on "it is the same residual each time", which the spread printed beside it refutes

**(i) The restatement was not made.** §2.7's within-site paragraph still withdraws on exactly the
ground v0.5's MAJOR 4(b) called a non sequitur, word for word at line 515: "It is not a pathway; it
is the null rewritten." Nothing about forced signs appears in that paragraph, or anywhere between
line 507 and line 517. The forced-sign argument lives only in the preceding paragraph, about the
across-site row, where it rests on `r_MF(T) > 0` on 106 of 106. v0.5's MAJOR 4 fix was in two parts
— replace the stated reason, and delete or rewrite "it is the same residual each time". v0.6 did the
second part (lines 511–514, correctly, with the three correlations printed) and reports the first as
done.

**(ii) The sentence named is the wrong sentence.** "It is the same residual each time" was the stated
reason for `t2`'s *stability across `d`*, not the stated reason for the *withdrawal*. The changelog
pairs the new ground against the wrong predecessor, so a reader checking the change against §2.7
finds the replaced clause intact and concludes the opposite of what happened.

**(iii) Had the restatement been made as described, it would not hold at the stated strength.**
Across site the forced-sign argument is exact: `r_MF(T) > 0` on 106 of 106, minimum +0.002187, so
`sign(t2) = −sign(c_T − c_B)` whatever the data. Within site the corresponding term is
`r_MF(S_D)(1/c_SD − 1/c_SB)`, and recomputed from `results/p1_model_free_S.tsv`, `r_mf_S_D` is
**negative on 5 of the 106** primary markers (minimum −0.196076). The sign is forced on 101 of 106,
not 106 of 106 — and `ceiling_S_D` exists in no frozen table, so within site the term cannot be
evaluated in closed form at all. A restatement is still available and still stronger than "the null
rewritten", but it has to be stated at 101 of 106 and with the missing ceiling disclosed.

**Fix.** Either make the change and state it at its real strength — replace line 515's "It is not a
pathway; it is the null rewritten" with: "It is not a pathway: for `d = c_B` the within-site
remainder is `r_MF(S_D)(1/c_SD − 1/c_SB)`, whose sign is forced by the ceiling difference on the 101
of 106 markers where `r_MF(S_D) > 0`, so its anti-correlation with the transfer within-site shift is
not evidence of a pathway — and `ceiling_S_D` appears in no frozen table, so the term is recoverable
only as the residual `d_norm_within − t1`" — or correct the changelog to:
"…and §2.7's within-site row no longer claims `t2` is the same residual each time, which the spread
printed beside it refutes; the stated ground of the withdrawal (MAJOR 4(b)) is unchanged and remains
weaker than the across-site ground."

---

## MAJOR 4 (BLOCKING) — §2.6's new clause makes ceiling normalisation a precondition for reading the shift as a property of the cells, which is a qualification of p1 made in a depth section, denied by §2.2, §3.2 and p2's own verdict, and not supported by the §5.11 it cites

**Section.** §2.6, lines 418–419 (new in v0.6, applying v0.5's MINOR 5 suggested wording).

**Passage.**

> Whatever the ceiling is tracking is **predominantly, not exclusively**, a property of where the
> blood was collected and processed rather than of which donors happened to be drawn — which is why
> it has to be normalised away before the remainder can be read as a property of the cells (§5.11)

**What is wrong.** p1 reads the re-ranking as a property of the query cells from **raw, unnormalised**
shifts, with no ceiling in the estimator at all — §4.2: "ceilings are computed and logged per marker
per set and are **never substituted** into the §2.2 primary." §2.6 now tells the reader that
normalisation is the step that licenses that reading. Three places in this repository say the
opposite:

- §2.2, line 294: "**The ordering totalVI reports is a property of the query cells.**"
- §3.2, third bullet: "A capture-depth effect located in the query cells **is still located in the
  query cells**, which is what §2.2 asked about."
- `review/p2_verdict_20261216.md`, "Relation to p1": "a capture-depth effect **is a property of the
  query cells**, not of the transfer procedure."

So the clause concedes, in one subordinate phrase of the depth section, the thing the paper's title
asserts and the thing §3.2 was written to protect. Under the project's standing rule that p2/p3 do
not retract p1, a clause that makes p1's reading conditional on p2's operator is a soft retraction.

**The cross-reference does not support it either.** §5.11, cited, says only: "Normalising by the
ceiling removes a technical quantity; it does not license calling the remainder **biological**."
§5.11 says nothing about "a property of the cells", and the two are precisely the distinction §3.2's
fourth bullet and the title's "in the query cells, not in the donors' biology" are built on. The
substitution collapses it.

**How it got in.** v0.5's MINOR 5 objected that the predecessor clause ("before the remainder can be
called biological") asserted what §5.11 denies, and supplied "before the remainder can be read as a
property of the cells (§5.11)" as the fix. v0.6 pasted it in. The suggested wording was never checked
against §2.2 or §3.2, and it moved the defect from a conflict with §5.11 to a conflict with the
headline. This is the second finding in this pass (with MAJOR 1) produced by applying a prior pass's
wording unread.

**Fix.** Drop the precondition and keep what the section actually licenses — the mixture point §3.1
item 3 already makes:

> …rather than of which donors happened to be drawn — which is why a per-marker transfer reading
> taken without a per-marker, per-set ceiling is reporting a mixture with a technical term in it
> (§3.1.3). It is not a precondition for §2.2's reading, which uses raw shifts and no ceiling; and
> §2.7 and §5.11 are the reasons this paper does not read the normalised remainder as biological.

---

## MAJOR 5 (not blocking) — §5.7 withdraws the only premise that produced the direction of the partial's bias and keeps the word "expected", with no replacement warrant, while §2.7 and §5.8 refuse to sign a bias on exactly that standard of evidence

**Section.** §5.7, lines 769–778 (new in v0.6, applying v0.5's MAJOR 3 suggested wording); the word
"upward" then propagates to the abstract (line 142), §2.4 (line 335), §2.7 (line 542), §2.8 (line 571), §3.1.3
(line 614) and §5.8 (line 803).

**Passage.**

> …it leaves part of the covariate's association unremoved and displaces the partial toward the
> unadjusted association rather than away from it — **when the covariate's error is independent of
> the quantities being correlated.** Here it is not fully independent … With shared error the
> displacement is **expected to be upward but is not established**, and this paper offers no
> demonstration of its sign.

**What is wrong.** The independence clause is the *entire* stated warrant for "upward". The next
sentence withdraws it. No replacement is offered, and "expected" is left carrying a direction that
nothing in the paper now supports — which is the structure of v0.5's MAJOR 3(i) ("a signed bias claim
with nothing behind it") surviving its own fix. v0.5's MAJOR 3(iv) is also unaddressed in substance:
§5.8's headline is "we cannot say in which direction it errs" and §2.7's central move is refusing to
sign a bias it cannot establish, and two sections later a direction is named six times.

**The warrant exists and is in the paper.** `ceiling_shift` correlates positively with both of the
quantities it is partialled out of — +0.6534 with `d_mf_site` and +0.6828 with `d_site_totalvi`,
both printed at §1 Q2 and frozen in `p1_summary.json`/`p2_summary.json`. That is the ground v0.5's
own NOTE 5 gives for expecting an upward displacement, and the draft never invokes it. One clause
converts an unsupported expectation into a stated, traceable one.

**Fix.**

> With shared error the displacement is not sign-determined in general; here it is expected to be
> upward, because `ceiling_shift` correlates positively with both quantities it is partialled out of
> (+0.6534 and +0.6828, §1 Q2), but it is not established and this paper offers no demonstration of
> it.

---

# MINOR

## MINOR 1 — §2.6 still mixes 107- and 106-marker ceiling-shift statistics unlabelled; fourth consecutive pass
Line 421–422 gives "(mean **+0.2032**, sd **+0.1497**, mean²/(mean²+var) = 0.648)" three lines below
a table giving **+0.2027** and **100 of 107**. Recomputed: 107 markers → 0.202684 / 0.149074 (ddof 1)
/ 0.648946; 106 markers → 0.203222 / 0.149678 / 0.648312. The prose is the 106-marker value, as it
was in v0.3, v0.4 and v0.5. v0.6 fixed the abstract (line 155, correctly, and the label is right) and
left §2.6, which is where v0.3 MINOR 2, v0.4 MINOR 5 and v0.5 MINOR 2 all pointed. **Fix:** paste the
abstract's own new parenthetical — "(on the 106 markers of §2.7's decomposition: mean +0.2032, sd
+0.1497, mean²/(mean²+var) = 0.648)".

## MINOR 2 — §2.7's cross-reference is half-fixed and re-asserts, as a present-tense fact, the error it was fixing
Lines 499–503: "…= **+0.6828 on all 107 markers** (§1 Q2, `p2_summary.json`) and **+0.6812** on p3's
106-marker primary set (earlier versions attributed the 107-marker value to §2.4, **which reports
+0.6828 on all 107**)". §2.4 reports no such value; lines 343–345 mention the identity check without
stating either correlation. The parenthesis therefore calls the old attribution wrong and repeats it
as true in the same breath. Both values recomputed and correct (+0.6827916 on 107, +0.6811951 on
106). **Fix:** delete the parenthesis; the clause before it already carries the correct citation.

## MINOR 3 — the abstract's new marker-set label is ambiguous and false on its most natural reading
Line 155–156: "(+0.0917 → +0.0909 and +0.0905 respectively — **the first of each pair on 107 markers,
the second on 106**)". If "pair" is the arrow pair, then for "+0.0479 → −0.0059" the label makes
−0.0059 a 106-marker value; it is 107 (`p2_summary.json`, `n_markers` 107, `n_kept` 107). The label
is only true if "pair" means the two *normalised* values in each list. **Fix:** "— in each list the
two normalised values are the 107-marker and the 106-marker figure respectively; both starting
values are 107-marker".

## MINOR 4 — the abstract labels the marker set of the fall and not of the two depth primaries eleven lines above it
Lines 110–114 give "+0.369, CI [+0.181, +0.537]" (107 markers) beside "+0.407, CI [+0.215, +0.583]"
(106) with no set label, in the same abstract that now carefully labels "+0.737 to +0.391" as
106-marker (line 124, new in v0.6) and the dispersion figures as 107/106 (line 156). v0.5's MINOR 8
was applied to one of the three places the mix occurs. **Fix:** "(107 markers)" and "(106 markers)"
on first mention of each.

## MINOR 5 — §2.4 calls a confidence limit a point estimate
Line 336: "with **p3's disattenuated +0.215** beside it". p3's disattenuated ρ is **+0.4066816**;
+0.2154467 is the lower limit of its interval. The sentence is comparing lower limits, so the intent
is clear and the arithmetic is right, but the label is wrong in a paper whose v0.6 edits are entirely
about naming statistics precisely. **Fix:** "with the lower limit of p3's disattenuated interval
(+0.215) beside it".

## MINOR 6 — §5.8's "the pre-registered primary" names neither statistic nor number, in a paragraph that has just named three primaries
Lines 803–805: "It does not weaken the exclusion of the strong depth hypothesis — **which the
pre-registered primary carries on its own**". The same paragraph refers to §2.2's primary, §2.4's
primary and §2.5's primary. A reader can take this for p1's +0.7240, which bears on no depth
question at all. §2.4 line 336 supplies the number; §5.8 does not. **Fix:** "which p2's
pre-registered primary (lower bound +0.181) carries on its own".

## MINOR 7 — §5.8 rests the exclusion on a statistic it has named three lines earlier as one the limitation bears on, without repeating the distinction that reconciles them
Lines 797–805: the limitation "bears on the **ratio-formed** quantities of §2.4 and §2.5 — the
normalised primary and the within-site null", and then the exclusion is carried by that same
normalised primary. §2.7's bullet supplies the reconciliation ("It turns on where the normalised
intervals sit relative to +0.15, **not on how far the correlation fell**"); §5.8, which is the
limitation's own section, omits it. **Fix:** "…bears on the *interpretation of the fall* in the
ratio-formed quantities of §2.4 and §2.5 — not on where their intervals sit —".

## MINOR 8 — the v0.6 changelog cannot count its own findings, and misattributes one of them to v0.5's additions
Line 52: "found that v0.5 had introduced **two** defects of its own". Line 55: "Its **three** blocking
findings are all in what v0.5 *added*." Line 916: "the fifth caught **two** defects introduced by
v0.5 itself." Separately, the passage MAJOR 1 of that pass breaks — §2.4's "lower bounds +0.181 and
+0.312, so `reranking_is_capture_depth` is excluded" — is **pre-existing** text, which v0.5's
addition rendered false; the pass says so in terms ("The blocking findings are instead in the two
things v0.5 added by hand"). **Fix:** "three blocking findings, all of them consequences of the two
things v0.5 added by hand".

## MINOR 9 — the status block still calls this draft v0.5 and still says four passes
Line 892: "**Status of this draft:** v0.5 — four hostile referee passes acted on, in the order they
arrived." The same paragraph then describes v0.6 and five passes (lines 905–910), and the body says
"survived **five** hostile passes" at line 546. **Fix:** "v0.6 — five hostile referee passes acted
on".

## MINOR 10 — the partial's own pre-registered verdict component is still absent everywhere the statistic is elevated; third consecutive pass
`inconclusive`, its interval crossing +0.40, appears only in the §2.4 table (line 329). It is still
not repeated at abstract line 111, §2.7 line 538, §2.8 line 571 or §3.1.3 line 613, each of which
calls +0.5024 "the one ratio-free depth removal" without saying it cleared no bound either. This is
the second half of v0.5's MINOR 4, whose first half (the truncated pre-registration quote) v0.6 did
fix. **Fix:** "+0.5024, CI [+0.3119, +0.6614], pre-registered component `inconclusive`".

## MINOR 11 — §2.4's scope note names two sources for a gap that has three, and cites a section that does not contain the comparison
Lines 345–347: "How much of the gap to +0.4067 is **the marker set** and how much is **the
construction** is not quantified here." A third difference goes unnamed: +0.4067 is disattenuated and
+0.5024 is not (p3 raw is +0.3909061). Compare like with like and the gap is +0.5024 against +0.3909.
Also line 343: "because **§2.8** and §3.1 juxtapose it with p3's +0.4067" — §2.8 quotes +0.5024 and no
p3 value; the juxtaposition with +0.4067 is in §2.5 and §3.1. **Fix:** name the third difference, or
compare against p3's raw +0.3909; and correct the section pointer.

---

# EDITORIAL

- **"each term carries two to three times the variance of their sum"** (line 491–492) is still
  outside its own range: var(`t1`)/var(sum) = 0.044799/0.014559 = **3.08**, var(`t2`)/var(sum) =
  2.18. Raised as v0.5 EDITORIAL, not acted on. Use "roughly two to three times", or print 3.1 and
  2.2.
- **§4.5 still carries no statement of the precision convention.** v0.5 EDITORIAL asked for one
  sentence saying that full precision is printed where a reproduction claim is made (§2.5's
  seventeen significant figures at line 403) and four decimals elsewhere. Not acted on.
- **The line wrapping is worse, not better.** v0.6 added about twenty new lines past 100 columns
  (153, 154, 156, 389, 418–420, 467–468, 496, 509, 513, 564, 573, 612, 638, 640, 728, 747–749), each
  at the exact point where v0.6 spliced new text into an old sentence. v0.5's EDITORIAL asked for a
  re-wrap *before anyone diffs v0.5 against v0.6*; the splice points are once again a map of the hand
  edits. Re-wrap before the v0.7 diff.
- **§2.7 line 537 inserts an ellipsis where nothing is elided.** The source
  (`review/p2_prereg_depth_20261216.md` lines 86–88) reads "no ratio and no guard, **so** it is the
  robustness check on the primary rather than a second question"; the draft prints "no ratio and no
  guard … so it is". The quotation is otherwise exact and the restoration of "it uses all 107
  markers" is correct (v0.5 MINOR 4 fixed). Delete the ellipsis.

---

# NOTE

## NOTE 1 — §2.7 survives a sixth independent re-derivation; everything in it reproduces
Rebuilt from `results/p1_model_free_S.tsv`, `p2_depth.tsv`, `p3_normalised.tsv` only, without reading
`steps/operator_decomposition.py`. Identity error **2.2204e-16** with `t2` in closed form at `d = c_B`
and **5.551e-17** with `t2` as the remainder for each of the three `d` — so v0.6's new parenthetical
at line 467–468, which is MINOR 9 of the last pass applied, is exactly right. Pooled-order match
**4.8256e-07**; divergence from p3's per-draw primary **0.0220194** against sd **0.1203526** =
**18.296 %**. Across `t1` alone +0.7757/+0.7491/+0.7681, spread 0.026642; `t1+t2` **+0.3920447**
invariant to 1e-16 across all three `d`; `t2` alone −0.7001/−0.5273/−0.6309, spread 0.172839. Within
`t1` +0.0733/+0.0963/+0.0837, spread 0.023014; within `t2` −0.481724/−0.481341/−0.490007, spread
0.008666. var 0.044799/0.031796/0.014559; ρ(`t1`,`t2`) −0.811825; ρ(`t2`, ceiling shift) −0.801305;
ρ(`t2`, transfer) −0.700139; −0.629252 with `r_T` at its panel mean; `r_mf_T` > 0 on 106/106, min
+0.002187; `r_mf_S_B` < 0 on 5. The observation table +0.737320/+0.390906/+0.081437/−0.215900 and the
moves −0.3464/−0.2973/−0.0491. Also re-derived outside §2.7: p1 primary +0.7239660, §2.3 null
+0.0772401 and the mismatched pairing **+0.1057870**, the 107-marker partial **+0.5023535**, ceiling
shift 100/7 of 107 and mean +0.202684, ρ² 42.69 %/46.62 % ("43–47 %"), p3 width 0.367294 ("0.37") and
+0.0066816 above +0.40, the pooling-order gap +0.022198, `AB_GGT1` 3 usable draws, 1,926 marker-draws.
**Nothing in the draft fails to trace arithmetically except `+0.5255` (MAJOR 2).** Sixth consecutive
pass at which the arithmetic is sound and the defects are in what the numbers are said to mean.

## NOTE 2 — p4 containment is complete
Grepped the draft for every p4 quantity recorded in `review/HANDOFF_next_run.md` — `D_rna`, +0.0443,
+0.0276, +0.0602, the verdict string `transcript_depth_site_effect_inconclusive`, the two lost files'
SHA-256s and byte counts — and for any `results/p4_*` reference. **None appears.** §5.9 is qualitative
throughout; its only numerals are "once", "2026-12-22" and "two output files". Every factual claim in
it matches `review/p4_run_status_20261222.md`: run executed once under the pre-registration; outputs
lost with a cancelled Kaggle interactive session; Quick Save snapshots the notebook render and not
`/kaggle/working`; what survives is the printed log, present as the two files in
`review/p4_run_record_20261222/`; `results/` carries no p4 file. The front matter (lines 7–9), §3.1
item 2 and the status note are consistent with §5.9 and with each other. v0.5's MINOR 10 is fixed.

## NOTE 3 — forbidden moves, re-audited
(a) **p1's one-directional asymmetry is nowhere upgraded.** §1.1 lines 213–216, §2.2 lines 288–292,
§3.2 second bullet and §5.4 all state it as pre-registered, and no sentence in v0.6 reads a negative
branch as "the model made it up". §3.1 item 2's rewrite, whatever else is wrong with it (MAJOR 1),
does not touch this. (b) **p2, p3, §2.7 and p4 nowhere retract p1 — with one exception, §2.6's new
clause (MAJOR 4).** §2.7's "It does not touch p1" and §3.2's third bullet are both intact and correct.
(c) **Both looks are still reported, in order, and neither supersedes the other.** §2.5's "excluded a
second time and more firmly" is a statement about where a lower bound sits, not a correction of p2,
and p2's frozen value is still reproduced to seventeen figures in §2.5. (d) **No new look was taken
in v0.6.** §2.7 remains declared post-hoc; §5.7 and §5.8 are prose about frozen statistics; the
deletion of +0.5255 from §2.4 removes the series' one breach from the body.

## NOTE 4 — the reproduction and provenance claims re-verified, and they hold
`sha256sum` on the two frozen p1 outputs today: `aae69b86ea05…8377d3c5` on `p1_model_free_S.tsv`,
9,913 bytes, and `b8a5de81d2fc…b495df1a` on `p1_summary.json`, 2,631 bytes — both match §2.9's
prefixes and byte counts. `git log --date=iso`: `258ecbe` is the p1 verdict commit at 2026-12-16
**05:01:45**, `107fef0` the amendment commit at **04:54:30**, `75f6567` the p2 pre-registration
06:36:09, `003deae` the p3 amendment 06:44:30 — the PROVENANCE footnote's reasoning and the two times
it prints are correct. Five figure files exist and the FIGURES table lists five.

## NOTE 5 — the exclusion is now better supported than v0.6 says, and one clause would say so
With §2.4 resting `reranking_is_capture_depth`'s exclusion on p2's primary alone, the relevant
question is the direction of *that* statistic's bias. §5.7's first three sentences answer it: dividing
by a noisy denominator inflates the variance of the normalised shift, i.e. attenuates the
correlation **toward zero**. Attenuation is conservative for a floor: the true value of a statistic
whose lower bound sits at +0.181 sits no lower. The draft never connects the two, and §2.4 reads as
though the exclusion lost a leg. It did not — it lost the leg whose bias ran the wrong way and kept
the one whose bias runs the safe way. One clause in §2.4, no new analysis.

## NOTE 6 — two frozen artefacts disagree at 1e-6 about the same quantity, and the draft does not say which it quotes
`p1_summary.json`'s `null_contrast_spearman` is **+0.07724485**, while
`manuscript/figures/figure_values.json`'s `fig1_rho_within` is **+0.07724014**, which is what I
recompute from the per-marker table. Same for `fig2_mean_raw` (+0.047909813) against `p1_summary`'s
`mean_d_mf_site` (+0.047909819). Both agree to four decimals, so §2.3's "+0.0772" and the abstract's
"+0.077" are right whichever source is meant, and nothing downstream moves. Pre-existing, not
reported by any prior pass. Worth one line in PROVENANCE at the freeze, not a change to either file.

## NOTE 7 — bibliography, audited at the file level
`manuscript/references.bib` holds **21** entries, as the REFERENCES section says; every entry carries
a DOI; the keys cited in the text (`Stoeckius2017`, `Hao2021`, `Zhou2020`, `Gayoso2021`,
`Lakkis2022`, `Chen2024`, `Liu2025a`, `Li2025`, `Lance2022`, `Zheng2025`, `LiS2026`,
`Stephenson2021`: twelve keys in four citation groups) and all resolve to entries in the file. The claim "Two
entries are preprints and are labelled as such ([Lance2022], [LiS2026])" is accurate: bioRxiv and
Research Square respectively, both flagged in the entry. Nine entries are uncited, which the draft
does not claim otherwise. I made **no external lookups in this pass** — the per-claim audit below is
against the entries and the project's own frozen material only.

## NOTE 8 — companion-study numbers, unchanged from prior passes
+0.82, +0.18, 2.9×, 2.2× and "~122 shared targets" trace to
`projects/cross_cohort_liability/manuscript/draft_v0.4.md` and not to `results/`, are attributed to
the companion study in the text, and are covered by the PROVENANCE paragraph. v0.3 and v0.4's passes
resolved this; I re-checked only that the attributions are still present.

---

# Cited evidence audit

Five claims drawn at random from the draft and checked against the source they are attributed to.

| # | draft passage | attributed to | does the source say it? |
|---|---|---|---|
| 1 | §3.1.2: "the wording of p2's verdict: a large part of the re-ranking is demonstrably **not** ADT capture depth" | `review/p2_verdict_20261216.md` | **No — reversed.** Source: "capture depth is a large part of the cross-site re-ranking and is demonstrably not all of it." MAJOR 1. |
| 2 | §5.7: the verdict says the partial "residualises on the ceiling's *rank* and is far less sensitive to it", and "both statistics are attenuated *downward*" | `review/p2_verdict_20261216.md` | **Yes, verbatim** ("Why the primary is lower than the secondary"): "…residualises on the ceiling's *rank* and is far less sensitive to it"; "so both are attenuated downward by an unknown amount". Fairly framed as a disagreement. |
| 3 | §2.7: the partial is "the same p1 primary with depth removed; **it uses all 107 markers**, no ratio and no guard … so it is the robustness check on the primary rather than a second question" | `review/p2_prereg_depth_20261216.md` | **Yes**, lines 86–88, exact but for a spurious ellipsis replacing ", " (EDITORIAL 4). §2.4's "as the pre-registration specifies" is supported. |
| 4 | §5.9: the run's outputs "were lost before they were frozen — the Kaggle interactive session that held them was cancelled and the notebook snapshot did not capture them" | `review/p4_run_status_20261222.md` | **Yes**, in every particular: Version 7 ran 10.5 s and produced 0 B; Output Data tab empty; session "Cancelled"; "a Quick Save … does not persist `/kaggle/working`". |
| 5 | §1.1: "dedicated normalisation exists to harmonise it across studies [Zheng2025]"; "[LiS2026] … one intercept per sample absorbing 74–90 % of between-sample variance" | `references.bib` | **Entries match the use.** Zheng2025 is *ADTnorm: robust integration of single-cell protein measurement across CITE-seq datasets* (Nat Commun 2025, DOI 10.1038/s41467-025-61023-6) — supports the claim as stated. LiS2026 is a Research Square preprint whose own `note` reads "cited for its per-sample intercept variance decomposition", consistent with the 74–90 % attribution; the figure itself was **not** re-verified against the preprint in this pass. |

---

# Scope of this pass

Five MAJOR, eleven MINOR, four editorial, eight NOTE. None requires a run, a new estimator, a new
pre-registration, or a further look at the depth question on these 107 markers. Every blocking fix is
a deletion or a substitution of at most four sentences: four digits out of the front matter (MAJOR 2),
one sentence rewritten in §3.1 item 2 (MAJOR 1), one clause in §2.6 (MAJOR 4), and either one sentence
in §2.7 or one in the changelog (MAJOR 3). The paper's position is unchanged in substance by all of
them, which is again the point — and the recurring lesson of this round is narrower than the previous
ones: **every blocking finding is in prose v0.6 wrote while acting on the fifth pass** — two in
passages rewritten to clear a finding, two in the changelog that reports the rewriting. A suggested
fix in a referee document is a suggestion about one passage; it is not a check on the rest of the
paper, and it carries no more authority than the sentence it replaces. §2.6 is the clearest case: the
wording was supplied by the last pass, applied verbatim, and contradicts the paper's title.
