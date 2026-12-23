# Hostile referee pass on draft v0.7 — 22 December 2026

Written against `manuscript/draft_v0.7.md` at repository head `1638169`, in a fresh context, by a
referee with no prior involvement in v0.1–v0.6. The six prior passes (`review/v0_1_…` through
`v0_6_referee_pass_20261222.md`) were read only to avoid duplicating findings; none of their claims
is taken as a fact here, and the two that v0.7's changelog rebuts were re-derived from the frozen
tables in both directions before this pass took a position on them.

Nothing in `results/`, `manuscript/`, `review/*_prereg_*`, `review/*_verdict_*` or
`review/p4_run_record_20261222/` was modified, re-hashed or regenerated. All recomputation was in a
scratch directory outside the repository, in-container on CPU, from the frozen `.tsv`/`.json`
extracts, `manuscript/figures/figure_values.json` and `git log` only.

**No new analysis is proposed anywhere below.** Every fix is prose-only, a deletion or a
cross-reference correction. The depth question is not re-opened and no new look at these 107 markers
was taken. The sign counts and minima below are recounts of columns already frozen in
`results/p1_model_free_S.tsv`, which §2.7 already declares itself to be algebra over.

---

## BLOCKING: YES — three MAJOR findings, two of them blocking.

**What survives, said first.** §2.7 survives a **seventh** independent re-derivation. I rebuilt the
whole one-parameter family from `results/p1_model_free_S.tsv` + `results/p3_normalised.tsv` and every
number it asserts reproduces to the digits printed: the identity errors (5.55e-17 as remainder,
2.22e-16 in closed form), the invariant sum (+0.3920 across, −0.2159 within), `t1`-alone
+0.7757/+0.7491/+0.7681, `t2`-alone −0.7001/−0.5273/−0.6309, the attribution spreads 0.0266 / 0.1728
/ 0.0230 / 0.0087, ρ(`t1`,`t2`) = −0.8118, var 0.0448 / 0.0318 / 0.0146, ρ(`t2`, ceiling shift) =
−0.8013, ρ(ceiling shift, transfer shift) = +0.6812 on 106 and +0.6828 on 107, the mean-`r_T`
substitution −0.6293, and the pooled-order scope limit (4.83e-07 against the pooled-order sibling,
max deviation 0.02202 against p3's primary = 18.3 % of sd 0.12035). §2.2, §2.3, §2.5, §2.6's table
and §4.7 all reproduce. p4 containment is complete (NOTE 2). The §2.9 hashes and byte counts match
the files on disk (NOTE 3), and §2.9's reproduction claim, which I set out to falsify, is in fact
documented (NOTE 4).

**The blocking findings are, for a seventh consecutive version, in what the current version wrote by
hand — and both are in the changelog and the discussion sentence v0.7 added to act on the sixth
pass.** The failure mode has shifted one step: v0.6 pasted a referee's wording in unchecked; v0.7
re-derived the referee's *numbers* (correctly — `r_MF(T)` really is positive on all 107, minimum
+0.002187) but did not re-read the referee's *sentences*, and on that basis records a correct finding
as a non-error while publishing a false accusation of vector-confusion against a document on disk
(MAJOR 1). And where it did adopt the sixth pass's supplied wording, it truncated it at exactly the
clause that made the wording safe (MAJOR 2).

Blocking: MAJOR 1, MAJOR 2. MAJOR 3 is a provenance-table defect that should go in before
submission but misleads no reader about the science, because the table's two errors are both
contradicted by correct statements in §4.6 and §5.3.

**Counts: 3 MAJOR (2 blocking), 8 MINOR, 4 EDITORIAL, 6 NOTE.**

---

# MAJOR

## MAJOR 1 (BLOCKING) — the changelog's rebuttal of the sixth pass is itself wrong: it attributes to that pass a misreading the pass did not make, miscites the pass's figures, and accuses it of conflating `r_MF(S_B)` with `r_MF(S_D)` when both of the pass's figures are `r_MF(S_D)`'s own and both are correct

**Section.** Front matter, lines 106–116 (new in v0.7). The paragraph is introduced as a record kept
"so that a later pass does not 'fix' a non-error", so its own accuracy is load-bearing by design.

**Passage (lines 107–112).**

> (i) The pass read §2.7's forced-sign ground as resting on `r_MF(S_D)`, which is negative on 6 of 107
> markers, and concluded the sign is forced on 101 of 106 rather than all of them. The ground is
> `r_MF(T)`, not `r_MF(S_D)`: re-derived here, `r_MF(T)` is positive on **all 107** markers, minimum
> **+0.002187**, so the claim as printed in §2.7 stands, and §2.7 already discloses that `r_MF(S_B)`
> is negative on 5. The pass's count of 5 was `r_MF(S_B)`'s and its minimum was `r_MF(S_D)`'s.

**Re-derivation, in both directions.** From `results/p1_model_free_S.tsv` (107 rows), with the
106-marker primary set taken from `in_primary == 1` in `results/p3_normalised.tsv` (the one marker
outside it is `AB_GGT1`):

| column | set | n < 0 | minimum | argmin |
|---|---|---|---|---|
| `r_mf_T` | 107 | **0** | **+0.002187** | `AB_LAG3` |
| `r_mf_T` | 106 | 0 | +0.002187 | `AB_LAG3` |
| `r_mf_S_B` | 107 | 5 | −0.137960 | `AB_CD69` |
| `r_mf_S_B` | 106 | **5** | −0.137960 | `AB_CD69` |
| `r_mf_S_D` | 107 | 6 | −0.196076 | `AB_CD69` |
| `r_mf_S_D` | **106** | **5** | **−0.196076** | `AB_CD69` |

`AB_GGT1` has `r_mf_T` = +0.089613, which is why dropping it does not move the minimum.

So the changelog's own arithmetic is right: `r_MF(T)` is positive on all 107, minimum +0.002187, and
§2.7's "106 of 106" therefore holds a fortiori. **Everything the changelog says about the sixth pass
is wrong.** Checked character by character against `review/v0_6_referee_pass_20261222.md`
MAJOR 3(iii), lines 157–162:

> **(iii) Had the restatement been made as described, it would not hold at the stated strength.**
> Across site the forced-sign argument is exact: `r_MF(T) > 0` on 106 of 106, minimum +0.002187, so
> `sign(t2) = −sign(c_T − c_B)` whatever the data. Within site the corresponding term is
> `r_MF(S_D)(1/c_SD − 1/c_SB)`, and recomputed from `results/p1_model_free_S.tsv`, `r_mf_S_D` is
> **negative on 5 of the 106** primary markers (minimum −0.196076). The sign is forced on 101 of 106,
> not 106 of 106 …

1. **The pass did not read §2.7's ground as `r_MF(S_D)`.** Its first sentence states the across-site
   ground as `r_MF(T) > 0` on 106 of 106, minimum +0.002187 — *identical to §2.7's printed claim and
   to the changelog's own re-derivation*. Its "101 of 106" is explicitly about the **within-site**
   term of a restatement the v0.6 changelog had claimed to have made ("Had the restatement been made
   as described"), where the corresponding factor genuinely is `r_MF(S_D)`. There is no misreading to
   rebut.
2. **The figures attributed to the pass are not the pass's figures.** The pass wrote "negative on 5 of
   the 106". The changelog reports it as "negative on 6 of 107". 6 of 107 is a true statement about
   `r_mf_S_D` (table above) but it is this changelog's number, not the pass's, and printing it inside
   a quotation-like paraphrase of a frozen review document misrepresents that document.
3. **The accusation of vector-confusion is false.** "The pass's count of 5 was `r_MF(S_B)`'s and its
   minimum was `r_MF(S_D)`'s" asserts that the pass mixed two columns. It did not: on the 106-marker
   primary set `r_mf_S_D` is negative on exactly **5** with minimum **−0.196076**, so count and
   minimum are both `r_mf_S_D`'s own and both are correct. That `r_mf_S_B` is *also* negative on 5 is
   a coincidence of the panel, not evidence of a mix-up — and the minimum the changelog concedes to
   `r_MF(S_D)` (−0.196076) is incompatible with the count it assigns to `r_MF(S_B)`, so the sentence
   is not even internally consistent: a column whose minimum is −0.196 is not a column with no
   negatives to count.

**Why this is blocking and not a MINOR.** Three reasons, each sufficient.

- It is a **public accusation of error against a frozen document** that is checkable in four lines of
  pandas and is wrong. A referee who runs those four lines concludes that the paper rebuts findings
  without reading them — which is exactly the charge the paper levels at v0.1–v0.3 and exactly the
  discipline the status block claims to have adopted ("a referee's proposed sentence is now
  re-derived before it is adopted, exactly as a referee's number already was", line 974). The number
  was re-derived; the sentence was not.
- The paragraph's stated purpose is to stop a later pass "fixing" a non-error. As written it does the
  opposite: it tells pass seven that the within-site forced-sign question was examined and closed,
  when what was actually examined was the across-site claim nobody disputed. The actionable residue
  of MAJOR 3(iii) — *if* a within-site forced-sign restatement is ever made, it must be stated at 101
  of 106 and with `ceiling_S_D`'s absence disclosed — is discarded for a reason that does not apply.
- It **sits inside the same paragraph-pair as the new provenance rule it breaks.** Line 93: "A number
  may enter this manuscript only from `results/` or `figure_values.json`; referee documents are a
  source of findings, never of numbers." Eighteen lines later the changelog prints "negative on 6 of
  107" *as a referee document's number*, when the referee document contains no such figure. The
  direction of the breach is the mirror image of v0.6's MAJOR 2 and no less a breach for it.

**Fix.** Replace lines 107–112 with a record of what the pass actually said and what v0.7 actually
concluded — no accusation, and no figure attributed to the pass that the pass does not contain:

> (i) The pass accepted §2.7's across-site forced-sign ground as printed (`r_MF(T) > 0` on 106 of
> 106, minimum +0.002187) and raised a separate point: that the *within-site* analogue of that
> argument, had the v0.6 changelog's claimed restatement been made, would rest on `r_MF(S_D)`, which
> is negative on 5 of the 106 primary markers, so it would hold on 101 of 106 and not on all of them.
> That is correct, and it is not a defect in §2.7, because §2.7 makes no within-site forced-sign
> claim — it withdraws the within-site row as a residual identity. Re-derived here from
> `results/p1_model_free_S.tsv`: `r_MF(T)` is positive on all 107 markers, minimum +0.002187, so
> §2.7's "106 of 106" stands; `r_MF(S_B)` is negative on 5 and `r_MF(S_D)` on 5 of the 106 (6 of
> 107). No change to §2.7 is warranted; should a within-site restatement ever be made, it must be
> stated at 101 of 106 with `ceiling_S_D`'s absence disclosed.

---

## MAJOR 2 (BLOCKING) — §3.1 item 2 quotes p2's verdict with the clause that withholds quantification removed, no ellipsis, and the changelog certifies the result as "quoted as written"; as truncated it asserts, under "What we claim", a share for depth that §2.4, §2.7 and item 3 all refuse, and that neither of the two looks licenses

**Section.** §3.1 item 2, lines 653–657 (new in v0.7, replacing the sentence v0_6 MAJOR 1 flagged);
changelog lines 83–88.

**Passage (lines 653–657).**

> What the two looks license is narrower. p2's verdict puts it in one line
> — **capture depth is a large part of the cross-site re-ranking and is demonstrably not all
> of it** — and that is the verdict document's qualitative reading of a primary whose own
> verdict component is `inconclusive`. This paper reproduces that wording and not a
> quantification: the share depth carries is withheld in item 3 below.

**The source, character by character** (`review/p2_verdict_20261216.md`, the line after the verdict
table):

> The honest one-line reading: **capture depth is a large part of the cross-site re-ranking and is
> demonstrably not all of it, and this run cannot say how much of the remainder is real.**

The quoted span is exact to the character, and the verdict component really is `inconclusive` in both
`p2_verdict_20261216.md`'s table and `results/p2_summary.json` (`primary.verdict_component`). v0.7
fixed v0.6's subject/predicate inversion. What it did not do is quote the sentence.

**(a) The omission is the clause that does the work, and it is unmarked.** "…and this run cannot say
how much of the remainder is real" is the verdict's own refusal to quantify. It is deleted with no
ellipsis, so a reader cannot see that anything was removed, and the changelog (line 86) states "The
verdict is now quoted as written." It is not. The sixth pass's supplied fix (v0_6 MAJOR 1, "Fix")
retained that clause verbatim — "…and these runs cannot say how much of the remainder is real" — so
this is the referee's own wording adopted with its limiter cut off, one version after the paper
declared that pattern closed.

**(b) As truncated it is a quantification, and it is the one the paper withholds three ways.** The
remaining sentence assigns *a large part* of the re-ranking to depth. That is a statement about the
share, i.e. a lower bound on the depth component, and:

- §3.1 item 3, eight lines down: "How large that term is we do not know, and dividing by a ceiling
  does not tell us … it bounds the depth component from **neither side**."
- §2.7: "**We therefore claim no mechanism for the fall, and no direction for its bias**", and the
  abstract's "We do not read the fall from +0.737 to +0.391 … as the depth component being removed."
- §2.4: the descriptive half "carries **no pre-registered threshold and is not a verdict**; v0.1
  quoted a slogan from it in the abstract and that has been removed", and "it does not establish that
  the offset it removes *is* depth."

**(c) The two looks do not license it, so the framing sentence is false on its own terms.** "What the
two looks license is narrower. p2's verdict puts it in one line —" presents the quoted line as the
two looks' licence. The two looks establish exactly two things: both intervals lie above +0.15
(not-all-of-it) and both cross +0.40 (not-resolved). I can find no route from those two facts to "a
large part", and the paper closes the only candidate route itself: inside
`p2_verdict_20261216.md` the "large part" reading is supported by the mean-shift descriptive
secondary (+0.0479 → −0.0059), which that same document rules out as a verdict ("may not be quoted
as the verdict") and which §2.4 says does not establish that the offset is depth; the other candidate
route, reading the fall +0.737 → +0.391 as the depth share, is what §2.7 withdraws. So §3.1 item 2
reaches the slogan §2.4 records as a defect, by the two routes §2.7 and the verdict document each
close, and places it under **"What we claim"**.

**What is *not* wrong, so that pass eight does not over-correct.** Attributing the sentence to the
verdict document and labelling it qualitative is legitimate; the paper reproduces its frozen verdicts
and may reproduce their readings. The defect is the truncation, the "quoted as written" certificate,
and the word "license". Restoring the clause fixes all three at once.

**Fix.** Restore the verdict's final clause and drop the licensing verb:

> What the two looks license is narrower: both intervals lie above +0.15 and both cross +0.40.
> `review/p2_verdict_20261216.md`'s own one-line reading of that pair is quoted here in full as that
> document's qualitative reading, and not as this paper's quantification — "capture depth is a large
> part of the cross-site re-ranking and is demonstrably not all of it, and this run cannot say how
> much of the remainder is real" — of a primary whose verdict component is `inconclusive`. The share
> depth carries is withheld in item 3 below.

And in the changelog, line 86, replace "quoted as written" with "quoted in full, including its
closing clause".

---

## MAJOR 3 (not blocking) — the PROVENANCE table's p3 row states a repository HEAD the emission run did not clone and certifies that the amendment was "pushed before run", which `results/PROVENANCE_p3.md` and the paper's own §4.6 and §5.3 both contradict

**Section.** PROVENANCE table, line 898. Pre-existing, reported by no prior pass.

**Passage.**

> | p3 | Kaggle `fork-of-x9-pool` v6 + in-container analysis | 5 m 16 s + 63 s | None (CPU) |
> `003deae` (pre-reg + amendment pushed before run) | …

**Re-derivation.** `git log --date=iso` in this repository:

| commit | time (UTC) | what |
|---|---|---|
| `b544c8b` | 2026-12-16 06:40:21 | p2 verdict — **adds `review/p3_prereg_per_draw_20261216.md`** and the `--per-draw-out` flag |
| `003deae` | 2026-12-16 06:44:30 | **adds `review/p3_amendment_01_20261216.md`** and the analysis script |

and `results/PROVENANCE_p3.md`, "Emission run": "The notebook clones BioFlow at its then-HEAD
**`b544c8b`**". The emission run took 5 m 16 s from a launch at or after 06:40:21, so `003deae`
landed **during** it — which is precisely what the paper says twice elsewhere:

- §4.6: "the second replaces the Fisher-z pooling of a ratio as described in §4.4 and **was written
  while the corresponding run was executing and unread**";
- §5.3: "p3's amendment was written while its run was executing and before any of its numbers was
  read."

So the table is wrong twice about the same row: the emission half cloned `b544c8b`, not `003deae`
(the in-container analysis half did run at `003deae`), and the amendment was **not** pushed before
the emission run. The pre-registration *was* (`b544c8b`, the clone itself), so the honest version is
stronger than it looks — the amendment landing mid-run and unread is a better fact than the amendment
landing before it, and §4.6/§5.3 already say so.

**Why it is a MAJOR and not a MINOR.** This paper's entire warrant is pre-registration timing; a
provenance table that certifies an amendment as pre-run when the frozen provenance file says it was
mid-run is the single claim a hostile referee will check first, and it is the one place the claim is
stated falsely. **Why it is not blocking.** It misleads no reader about the science: the correct
timing is stated twice in the body and in `results/PROVENANCE_p3.md`, and the amendment's content
(the pooling order of §4.4) does not depend on it.

**Fix.** One cell:

> `b544c8b` (emission; pre-registration pushed at that commit) → `003deae` (analysis). Amendment
> `003deae` landed 4 min after the emission run launched and was unread at the time (§4.6, §5.3).

---

# MINOR

## MINOR 1 — the v0.7 changelog cannot count the sixth pass's blocking findings, and misdescribes how two of them arose; this is v0_6's MINOR 8 repeating one version later
Line 75: "a sixth pass, which found that v0.6 had in turn introduced **three** blocking defects of
its own — **two of them by pasting the fifth referee's suggested wording in without checking it**",
and line 972: "the sixth caught **three** introduced by v0.6, two of which were the fifth referee's
own suggested wording pasted in unchecked." `review/v0_6_referee_pass_20261222.md` line 43:
"Blocking: MAJOR 1, MAJOR 2, MAJOR 3, MAJOR 4" — **four**, and its own overview assigns all four to
what v0.6 wrote by hand. The same sentence on line 77 prints "(5 MAJOR, 4 of them blocking, …)", so
the contradiction is three words apart. On the mechanism, that pass says the opposite of what the
changelog reports for one of the two: "§3.1 item 2, where the supplied wording was **discarded** and
a worse sentence written in its place (MAJOR 1), and §2.6, where the supplied wording was **pasted in
without being read** (MAJOR 4)" — one pasted, one discarded. **Fix:** "four blocking defects of its
own — one by pasting the fifth referee's suggested wording in without checking it, one by discarding
it and writing a worse sentence", and make line 972 agree.

## MINOR 2 — the changelog attributes to §2.7 a disclosure that appears only in the abstract
Line 111: "§2.7 already discloses that `r_MF(S_B)` is negative on 5." It does not. The only place
that figure appears is the abstract, line 179: "the reference-set `r_MF(S_B)` is *not*, being negative
on 5". §2.7's forced-sign paragraph (line 545) prints `r_T` only. **Fix:** "the abstract already
discloses" — or add the four words to §2.7, where a reader of that paragraph would want them.

## MINOR 3 — the changelog cites §4.3 for `ceiling_S_D`'s absence; §4.3 does not mention it
Line 116: "`ceiling_S_D`'s absence from the frozen tables … is already disclosed in §2.7, **§4.3** and
the figure script." `ceiling_S_D` occurs in the draft at lines 116, 557 (§2.7), 694 (§3.2) and 938
(FIGURES), and in `make_figures.py` at lines 121, 139 and 218. §4.3 is the ceiling definition and is
silent on it. **Fix:** "§2.7, §3.2, the FIGURES note and the figure script".

## MINOR 4 — the changelog's rebuttal (ii) treats "shared error" as a warrant for the *direction* of the partial's displacement, which is the thing §5.7 says is not established, and omits that the pass supplied a traceable warrant
Lines 112–115: "§5.7 already names the mechanism — error shared between covariate and correland — and
already states in the same sentence that the direction 'is not established'." Shared error is the
mechanism by which the independence premise fails; it is not a reason for the sign. §5.7's sentence
reads "With shared error the displacement is **expected to be upward but is not established**", which
names no ground for "upward" — which is what v0_6 MAJOR 5 said. Declining to act is a defensible
editorial call, since nothing in the paper rests on the direction; the *recorded reason* is not.
Omitted too: that pass supplied a frozen, already-printed warrant (`ceiling_shift` correlates +0.6534
with `d_mf_site` and +0.6828 with `d_site_totalvi`, both in `p1_summary.json`/`p2_summary.json` and
both at §1 Q2), so the one-clause fix needs no new look. **Fix:** record the decline accurately —
"§5.7 names no ground for the direction and says so; the pass offered one from frozen quantities, and
we have left the sentence unsigned rather than adopt it" — or take the clause.

## MINOR 5 — the status block still calls this draft v0.5 and still says four passes, and v0.7's own edit has now put the contradiction inside one paragraph; v0_6 MINOR 9 unfixed
Line 945: "**Status of this draft:** v0.5 — four hostile referee passes acted on, in the order they
arrived." Lines 967–972 of the same paragraph now read "six referee passes … all six were necessary …
the sixth caught three introduced by v0.6", and the body says "survived **six** hostile passes" at
line 595. v0.7 updated the three pass-counts the handoff listed and left the heading of the paragraph
containing one of them. **Fix:** "v0.7 — six hostile referee passes acted on".

## MINOR 6 — §2.6's rescoped clause cites §5.11 for a necessity it does not assert, and that §5.11's own premise arguably denies
Lines 465–466: "which is why it **has to be normalised away before** the remainder can be read as a
*biological* property of the cells (§5.11)." §5.11 says only that normalising "removes a technical
quantity; it does not license calling the remainder biological" — a denial of **sufficiency**. It
says nothing about necessity, and its stated premise ("capture depth at a site is itself plausibly a
consequence of how cells were handled at that site, which is also what would change the biology being
read") cuts the other way: if depth and biology co-vary with handling, normalising depth away removes
part of the biological signal too, so normalisation is not cleanly a precondition either. The
rescoping to "*biological*" fixes v0_6 MAJOR 4's real defect — the clause no longer qualifies §2.2,
and the two following sentences correctly disclaim p1 and point at §4.2 — so this is what is left.
**Fix:** "which is why it would have to be removed before the remainder could be read as a
*biological* property of the cells — and §5.11 is why removing it would still not be enough".

## MINOR 7 — the changelog says the §2.6 clause contradicted "§2.2, §3.2 and §4.2's statement that ceilings are never substituted into the §2.2 primary"; only §4.2 states it
Lines 97–99. §4.2 line 729: "ceilings are computed and logged per marker per set and are never
substituted into the §2.2 primary." §2.2 and §3.2 are consistent with that statement but do not make
it. **Fix:** "contradicts §4.2's statement … and the claims §2.2 and §3.2 rest on it".

## MINOR 8 — §2.6 still mixes 107- and 106-marker ceiling-shift means six lines apart and unlabelled; fifth consecutive pass (v0_6 MINOR 1 unfixed)
The table at line 459 prints the across-site mean as **+0.2027** on 107 markers; line 471 prints
"mean +0.2032, sd +0.1497" for the same quantity with no set label. Recomputed from
`results/p2_depth.tsv`: 107 markers → mean 0.202684, sd 0.149074; the 106 of p3's primary → mean
0.203222, sd 0.149678, mean²/(mean²+var) = 0.6483 (0.6489 on 107). Both printed values are right;
nothing is wrong except that a reader sees one quantity with two values and no reason. The abstract
labels it ("on the 106 markers of §2.7's decomposition"); §2.6 does not. **Fix:** add the same seven
words at line 471.

---

# EDITORIAL

- **§2.7 line 585 still inserts an ellipsis where nothing is elided.** `p2_prereg_depth_20261216.md`
  lines 86–88 read "no ratio and no guard, **so** it is the robustness check"; the draft prints "no
  ratio and no guard … so it is". The quotation is otherwise exact. Raised as v0_6 EDITORIAL, not
  acted on. Delete the ellipsis. (Note the contrast with MAJOR 2: here an ellipsis is printed where
  nothing was cut; there a clause was cut with no ellipsis.)
- **"each term carries two to three times the variance of their sum"** (line 541) is still outside its
  own range: 0.044799/0.014559 = **3.08** and 0.031796/0.014559 = **2.18**. Raised as v0.5 and v0_6
  EDITORIAL, not acted on. Print 3.1 and 2.2.
- **The line wrapping is worse again, for the third version running.** Lines over 100 columns: 77 in
  v0.6, **91** in v0.7, and they cluster on the new prose (30, 39, 41, 44, 60, 62, 71–120 passim, 156, 176,
  200–203, 469, 471, 977) and on the splice points of the sentences v0.7 rewrote. Re-wrap before
  the v0.8 diff.
- **§2.9's "two hours later" is ~1 h 40 m on the commit clock.** p1 v5's outputs were frozen behind
  `258ecbe` at 05:01:45 and the emission run cloned `b544c8b` at 06:40:21. "Roughly two hours" or the
  two kernel session ids (383549030 → 383584886, both in `results/PROVENANCE_p1_v5.md` and
  `PROVENANCE_p3.md`) would be exact.

---

# NOTE

## NOTE 1 — §2.7 survives a seventh independent re-derivation; every term reproduces
Listed in the overview above. Two things in particular that a referee would attack and that hold: the
pooled-order scope limit is real and correctly quantified (the sum reproduces the **pooled-order**
normalised shift to 4.83e-07 and differs from p3's per-draw primary by up to 0.022019, which is
18.3 % of that vector's sd 0.120353), and the across-site `t1 + t2` correlation is +0.3920 against
p3's primary +0.3909, exactly as §2.7 says. The invariance of the sum and the 0.1728-vs-0.0266
attribution spread are the two load-bearing facts of the section and both are exact.

## NOTE 2 — p4 containment is complete
Searched the draft for `D_rna`, `0.044288`, `0.02757`, `0.060210`, `transcript_depth_site_effect`,
`p4_transcript`, `rna_ceiling`, `8335`, `ee949eed`, `e4fbe37b` and `c62969e`: **zero occurrences of
each**. §5.9's account matches `review/p4_run_status_20261222.md` in every particular I could check —
one run, three gates passed, two output files lost before freezing, the printed log preserved at
`review/p4_run_record_20261222/` and explicitly not a substitute, no `results/p4_*` and no p4 verdict
document on disk. The pre-registration is blind and predates any transcript-ceiling value, and
`review/p4_amendment_01_20261222.md` and `_02_` exist as the status block says.

## NOTE 3 — hashes, byte counts and compute inventory re-verified
`sha256sum` today: `aae69b86ea05…8377d3c5` / 9,913 B on `p1_model_free_S.tsv` and
`b8a5de81d2fc…b495df1a` / 2,631 B on `p1_summary.json` — both match §2.9's prefixes and byte counts
and `results/PROVENANCE_p3.md`'s identity gate. §4.7's inventory (two Kaggle runs at 360.3 s and
5 m 16 s, two in-container analyses at 5 s and 63 s, no GPU) matches `PROVENANCE_p1_v5.md` and
`PROVENANCE_p3.md` (62.9 s → 63 s). The PROVENANCE footnote's `258ecbe`/`107fef0` reasoning is
correct on the commit clock (05:01:45 against 04:54:30).

## NOTE 4 — §2.9's reproduction claim looks contradicted by `PROVENANCE_p1_v5.md` and is not; one clause would stop the next referee spending an hour on it
I opened this pass expecting §2.9 to be the headline: `results/PROVENANCE_p1_v5.md` ends "That re-run
has **not** been done", no commit records a second p1 run, §4.7 accounts for exactly four compute
events none of which is one, and `review/HANDOFF_next_run.md` line 83 says "The container cannot
reach the cohort". The claim is nevertheless sound: the "second CPU run" is the **p3 emission run**
(Kaggle v6, kernel session 383584886, clone of `b544c8b`), whose identity gate in
`results/PROVENANCE_p3.md` records v6's two p1 outputs as byte-identical to v5's, `cmp`-verified, at
the same byte counts and digests. `PROVENANCE_p1_v5.md`'s sentence was true when p1 was frozen, two
hours before. §2.5 mentions the re-run in passing ("re-running on CPU") and §2.9 never connects them.
**Suggested clause, no new analysis:** "That run was p3's emission run (§2.5, Kaggle v6): the
`--per-draw-out` flag added a file and touched nothing else, so reproducing p1's two outputs
byte-identically was p3's own tier-1 identity gate." Worth also noting at the freeze that
`PROVENANCE_p1_v5.md`'s closing sentence is superseded — the same courtesy the PROVENANCE footnote
already extends to that file's HEAD discrepancy.

## NOTE 5 — the sixth pass's non-blocking findings were not acted on at all
v0.7's hand edits address MAJOR 1, 2, 3 and 4 of `v0_6_referee_pass_20261222.md` and nothing else: all
11 MINOR and all 4 EDITORIAL survive unchanged in the diff (`diff draft_v0.6.md draft_v0.7.md` has ten hunks —
`3c3 60,61c60,61 70,71c70,72 73a75,118 76,77c121,124 418,420c465,469 546c595,596 603,604c653,657
914,916c967,969 919c972,975` — and touches nothing besides). Four
of them are now on their fourth or fifth consecutive pass (MINOR 1 above, MINOR 10's missing
`inconclusive` label on the partial, and two EDITORIALs). That is a defensible triage for a blocking
round, but the backlog is now large enough that a reader diffing v0.6 against v0.7 will conclude the
MINORs are not being read.

## NOTE 6 — standing invariants audited
- **Numbers trace to `results/` or `figure_values.json`.** Every numeric claim I checked does, with
  the single exception discussed in MAJOR 1 (a count presented as a referee document's). `0.5255` is
  gone from the draft entirely (zero occurrences), closing v0_6 MAJOR 2.
- **p1's estimator may not be upgraded on the negative branch.** §1.1, §3.2 bullet 2 and §5.4 all
  state the asymmetry and none upgrades it.
- **p2/p3/p4 do not retract p1.** §3.2 bullet 3 and §5.9 hold; `p2_verdict_20261216.md`'s "Relation to
  p1 — p2 does not retract anything" is not contradicted anywhere.
- **Withdrawals propagated.** The negative within-site null is reported as unexplained in §2.5, §2.6,
  §2.7, §3.2, §5.5 and the abstract, as §5.5 claims; v0.3's ceiling-difference account is withdrawn
  in all six. The "lower bound", the over-correction and v0.1's depth attribution appear nowhere as
  live claims. One thing to watch in v0.8: MAJOR 2's truncated quotation is the first new passage
  since v0.3 that moves *toward* a quantified depth share, and it is in the section the propagation
  audits treat as settled.

---

# Scope of this pass
Read: `manuscript/draft_v0.7.md` in full and `draft_v0.6.md` for the diff; all three pre-registrations
and the two amendments; all four verdict and status documents; `results/*.tsv`, `results/*.json`,
all three `PROVENANCE_*.md`; `manuscript/figures/figure_values.json`; `steps/p1_model_free_readability.py`
(output block only) and `make_figures.py` (cross-reference check only); `review/HANDOFF_next_run.md`;
`git log --date=iso`. Recomputed: the full §2.7 one-parameter family on all three shared denominators
for both contrasts, the sign counts and minima of `r_mf_S_B`/`r_mf_S_D`/`r_mf_T` on both marker sets,
the ceiling-shift means/sds/common-mode fractions on both sets, §2.2/§2.3/§2.5's descriptive
secondaries and both null contrasts. No external lookups; the bibliography was not re-audited (v0_6
NOTE 7 covers it at file level and nothing in v0.7 touches it).
