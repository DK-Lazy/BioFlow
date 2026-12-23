# Hostile referee pass on draft v0.8 — 22 December 2026

Written against `manuscript/draft_v0.8.md` at repository head `cc797b6`, in a fresh context, by a
referee with no prior involvement in v0.1–v0.7. The seven prior passes (`review/v0_1_…` through
`v0_7_referee_pass_20261222.md`) were read only to avoid duplicating cleared findings and to check
for regressions; none of their claims is taken as a fact here. Where v0.8's changelog rebuts or
characterises an earlier pass, that pass's text was quote-checked verbatim and its figures
re-derived from `results/` in both directions before this pass took a position.

Nothing in `results/`, `manuscript/`, `review/*_prereg_*`, `review/*_amendment_*`,
`review/*_verdict_*` or `review/p4_run_record_20261222/` was modified, re-hashed or regenerated.
All recomputation was in a scratch directory outside the repository, in-container on CPU, from the
frozen `.tsv`/`.json` extracts, `manuscript/figures/figure_values.json` and `git log` only. No
experiment was re-run, no network call was made, Kaggle was not touched, and no new look at these
107 markers was taken. The depth question is not re-opened. Every fix proposed below is prose-only:
a deletion, a re-wording, or a cross-reference correction.

**v0_6 MAJOR 5 (a warrant for the partial's "expected" upward sign in §5.7) is not re-raised.** The
decline is recorded accurately in v0.8's changelog — "we have left the sentence unsigned rather than
adopt it, because nothing in the paper rests on the direction; the decline is editorial, not a
rebuttal" — which is exactly what v0_7 MINOR 4 asked for. Correctly closed.

---

## BLOCKING: YES — four MAJOR findings, two of them blocking.

### What survives, said first

- **The 2×3 sign-count derivation that is the centrepiece of the rewritten rebuttal paragraph is
  correct in every cell.** Re-derived independently from `results/p1_model_free_S.tsv` and
  `results/p3_normalised.tsv` (script and table in NOTE 1). `r_MF(T)`: 0 negative, minimum
  +0.002187 at `AB_LAG3`, on both 107 and the 106-marker primary. `r_MF(S_B)`: 5 negative, minimum
  −0.137960, on both sets. `r_MF(S_D)`: 6 negative on 107, **5** on the 106-marker primary, minimum
  −0.196076 on both, and the one marker that drops out of the negative set is exactly `AB_GGT1`.
  106 − 5 = 101, so "101 of 106" is right. Every figure the paragraph prints is its column's own.
- **The exclusion is the right marker on the right pre-registered ground.** `AB_GGT1` is the only
  marker with `in_primary == 0` in `results/p3_normalised.tsv`, the only one with fewer than 6
  usable draws (3), and `review/p3_amendment_01_20261216.md` pre-registers precisely that rule —
  "a marker with **fewer than 4 of 6 usable draws** is excluded from the primary and **named
  individually**" — and names `AB_GGT1`'s three undefined marker-draws (S_B of draws 0, 2 and 4)
  before any p3 number existed. §5.6's account of it is exact, including "3 marker-draws out of
  1,926".
- **The rebuttal's characterisation of what `v0_6_referee_pass_20261222.md` said is true, verbatim.**
  That pass's MAJOR 3(iii) reads: "Across site the forced-sign argument is exact: `r_MF(T) > 0` on
  106 of 106, minimum +0.002187 … Within site the corresponding term is `r_MF(S_D)(1/c_SD − 1/c_SB)`,
  and recomputed from `results/p1_model_free_S.tsv`, `r_mf_S_D` is **negative on 5 of the 106**
  primary markers (minimum −0.196076). The sign is forced on 101 of 106, not 106 of 106". v0.8's
  "states the across-site ground correctly as `r_MF(T) > 0` on 106 of 106, minimum +0.002187 …
  and applies '101 of 106' to the *within-site* analogue, which does rest on `r_MF(S_D)`" is a
  faithful account. The two strings v0.8 quotes from v0.7 ("read §2.7's forced-sign ground as
  resting on `r_MF(S_D)`"; "the pass's count of 5 was `r_MF(S_B)`'s and its minimum was
  `r_MF(S_D)`'s") are both in `draft_v0.7.md` as printed. The withdrawal of the accusation is
  warranted and correctly scoped. **The round-7 defect is repaired and no new error was introduced
  into that paragraph.**
- **§3.1 item 2's restored quotation is character-for-character correct.**
  `review/p2_verdict_20261216.md` line 25–26: "capture depth is a large part of the cross-site
  re-ranking and is demonstrably not all of it, and this run cannot say how much of the remainder
  is real." The draft reproduces it exactly (bolding added, terminal full stop absorbed into the
  sentence). The new verb is also sound: both intervals do lie entirely above +0.15
  (+0.1809 and +0.2154) and both do cross +0.40 ([+0.1809, +0.5370] and [+0.2154, +0.5827]), so
  "establish" attaches only to what is read off the frozen intervals, and the one-line reading is
  now attributed to the verdict document rather than to the looks.
- **The PROVENANCE table's p3 row is right in every component.** `git log`: `b544c8b` 2026-12-16
  06:40:21 UTC, and that commit is the one that **adds** `review/p3_prereg_per_draw_20261216.md`
  (`git log --diff-filter=A`), so "pre-registration pushed at that commit" is literally true even
  though the commit's subject line is p2's verdict. `003deae` 06:44:30 UTC **adds**
  `review/p3_amendment_01_20261216.md` and the analysis script, 4 m 09 s after `b544c8b`, i.e.
  about four minutes into a run of 5 m 16 s — so "landed 4 min after the emission run launched and
  was unread at the time" matches `results/PROVENANCE_p3.md`, §4.6 and §5.3. Runtimes "5 m 16 s +
  63 s" match 5 m 16 s and 62.9 s. The v0_7 MAJOR 3 defect is fully cleared.
- **§2.6's new clause is supported by the §5.11 it now cites.** §5.11: "Normalising by the ceiling
  removes a technical quantity; it does not license calling the remainder biological." That is
  exactly "§5.11 is why removing it would still not be enough". The miscitation v0_7 MINOR 6 found
  is cleared.
- **§2.9's new identification of the second run is correct.** `results/PROVENANCE_p3.md` records the
  emission run as Kaggle v6, kernel session `383584886`, diff +1 −1 against v5 (the
  `--per-draw-out` flag), and records the byte-identity of `p1_model_free_S.tsv` (9,913 B /
  `aae69b86…77d3c5`) and `p1_summary.json` (2,631 B / `b8a5de81…95df1a`) as its **tier-1 identity
  gate**. `results/PROVENANCE_p1_v5.md` gives kernel session `383549030` for the p1 run. So "that
  second run was p3's emission run", the two session ids, the gate characterisation and both
  hashes/byte counts are all correct. (One clause in that sentence is not — see MAJOR 1.)
- **§2.7 survives an eighth independent re-derivation; every term reproduces.** Rebuilt the whole
  one-parameter family from the frozen TSVs: identity error 5.551e-17 as remainder and 2.220e-16 in
  closed form; invariant sum +0.3920 across / −0.2159 within; `t1`-alone +0.7757 / +0.7491 / +0.7681
  and spread 0.0266; `t2`-alone −0.7001 / −0.5273 / −0.6309 and spread 0.1728; within-site `t1`-alone
  +0.0733 / +0.0963 / +0.0837 (spread 0.0230) and `t2` −0.4817 / −0.4813 / −0.4900 (spread 0.0087),
  residual identity to 9.5e-18; ρ(`t1`,`t2`) = −0.8118; var 0.0448 / 0.0318 / 0.014559; ρ(`t2`,
  ceiling shift) = −0.8013; ρ(ceiling shift, transfer shift) +0.6812 on 106 and +0.6828 on 107;
  mean-`r_T` substitution −0.6293; `r_T` > 0 on 106 of 106 with minimum +0.002187; the pooled-order
  scope limit (max deviation 0.022019 against p3's primary = 18.3 % of sd 0.120353, and +0.3920
  against +0.3909). **v0.8's one new arithmetic claim in this section is correct**: var(`t1`)/var(sum)
  = 3.077 and var(`t2`)/var(sum) = 2.184, so "3.1 and 2.2 times" replaces v0.7's "two to three
  times", which the figures contradicted. v0_7 MINOR on the variance ratio is cleared.
- **§2.2–§2.6, §4.7 and the abstract all reproduce.** Construct +0.7449, stability +0.9753 (mean
  pairwise +0.8683), primary +0.7240 / +0.7464 CI [+0.6224, +0.8431], gap +0.2319 against +0.3126
  (74.1 % → "three quarters"), mean shift +0.0479, mean |shift| +0.0917, within |shift| +0.0136,
  null +0.0772 and the +0.1058 mispairing note, p2 +0.3687 CI [+0.1809, +0.5370], partial +0.5024
  CI [+0.3119, +0.6614], p3 +0.3909 / +0.4067 CI [+0.2154, +0.5827] (point estimate +0.0067 above
  +0.40; pooling-order gap +0.0222 → "+0.022"), `rel_norm` +0.9587, construct +0.6460, null −0.2159
  CI [−0.3888, −0.0327], interval width 0.367 → 0.37, ρ ≈ 0.65–0.68 → 42.7–46.6 % → "43–47 %",
  fall +0.7373 → +0.3909 = −0.3464 against +0.0814 → −0.2159 = −0.2973, difference −0.0491 CI
  [−0.2665, +0.1580], ceiling shift +0.2027 / 100 of 107 / +0.0158 / 70 of 107 / 13×, and the new
  labelled pair (106: mean +0.2032, sd +0.1497, mean²/(mean²+var) = 0.6483; 107: mean +0.2027, sd
  +0.1491). §4.7's 360.3 s, 5 m 16 s, 5 s and 63 s all match the provenance files. **No number in
  the prose failed to trace to `results/` or `figure_values.json`.** The only traceability defects
  found are about *where a number is said to be printed*, not about the number (MINOR 4, MINOR 5).
- **p4 containment is complete.** Zero occurrences in the draft of `D_rna`, `0.044288`, `0.02757`,
  `0.060210`, `transcript_depth_site_effect`, `p4_transcript`, `rna_ceiling`, `8335`, `ee949eed`,
  `e4fbe37b`, `c62969e`. §5.9 matches `review/p4_run_status_20261222.md`. `results/` carries no
  p4 file and no p4 verdict document exists.
- **No frozen file was touched.** `results/`, the pre-registrations, the amendments and the verdict
  documents are byte-identical to their committed state. Both recorded discrepancies
  (`PROVENANCE_p1_v5.md`'s HEAD, and its superseded "that re-run has not been done") are handled in
  the draft, not in `results/`, exactly as the standing rule requires.
- **The version-count sweep is clean.** No surviving "v0.5", "four hostile passes", "five/six
  hostile passes" or "all six" anywhere; the status block, the body and the three changelog
  paragraphs now agree at seven.

### Where the failure mode went this round

Rounds 1–3: interpretation of frozen numbers. Round 4: a withdrawal not propagated. Round 5: a
number imported from a referee document. Round 6: a referee's suggested wording pasted in unchecked.
Round 7: a rebuttal that accused the referee of an error he had not made.

**Round 8: the rebuttal paragraph is fixed, and the two blocking defects are in the changelog's
accounting of its own work.** One is a *fact* pasted in from the previous referee's prose without
being re-derived — the same mechanism as round 6, one section further on (MAJOR 1). The other is a
*certification* that eleven findings were cleared when three were (MAJOR 2). Both are in the
paragraph whose function is to let the next reader skip the check.

---

# MAJOR

## MAJOR 1 (BLOCKING) — §2.9's new clause states that p1's outputs were frozen behind `258ecbe` at 05:01:45 UTC. That commit contains no output file; it adds only the p1 verdict document. The outputs were first committed 42 minutes later, in `b383d65`. The claim also contradicts the paper's own PROVENANCE note on the same commit, and the "an hour and a half earlier" later in the sentence inherits the error.

**Section.** §2.9, lines 721–724 (new in v0.8); interacts with the PROVENANCE note, lines 1005–1010
(unchanged).

**Passage.**

> The second CPU run re-executed the §2.2 estimator from a fresh clone of the repository in a
> separate session about an hour and a half later — **the outputs of the first run were frozen behind
> `258ecbe` at 05:01:45 UTC** and the second run's notebook cloned `b544c8b` at 06:40:21, kernel
> sessions 383549030 and 383584886 respectively (`results/PROVENANCE_p1_v5.md`,
> `results/PROVENANCE_p3.md`) …

and, four lines later:

> `results/PROVENANCE_p1_v5.md` closes with "That re-run has **not** been done", which was true
> **when p1 was frozen an hour and a half earlier** …

**Evidence.** From `git log --diff-filter=A` on the three files:

| file | commit that first contains it | time (UTC) |
|---|---|---|
| `review/p1_verdict_20261216.md` | `258ecbe` | 2026-12-16 05:01:45 |
| `results/p1_model_free_S.tsv` | **`b383d65`** | **2026-12-16 05:44:08** |
| `results/p1_summary.json` | **`b383d65`** | **2026-12-16 05:44:08** |
| `results/PROVENANCE_p1_v5.md` | **`b383d65`** | **2026-12-16 05:44:08** |

`git show --stat 258ecbe` is one file, 78 insertions: the verdict document. `git ls-tree -r 258ecbe`
contains **zero** files under `projects/panel_transferability/results/`. `b383d65`'s subject line is
literally "p1: freeze v5's outputs and re-verify them in-container".

**Why this is blocking and not a slip.** The manuscript's own PROVENANCE note, nine hundred lines
later and unchanged since v0.7, says the opposite in terms: "`258ecbe` is the **p1 verdict** commit
(05:01:45), written *from* that run's output". A verdict written *from* the outputs cannot be the
commit the outputs were frozen behind. §2.9 and PROVENANCE now contradict each other about the same
commit, in a paper whose §2.9 exists to be a provenance claim, and the contradiction was introduced
by the edit that was supposed to make §2.9's timing exact.

Two consequences inside the same sentence:
1. The gap it is offered as evidence for is the gap between the **two runs**, and on the only
   anchors that are documented the second clause is sound (the p1 run cloned `107fef0`/`258ecbe`,
   the emission run cloned `b544c8b` at 06:40:21, ≈ 1 h 38 m). The clause that misstates the freeze
   is doing no work for the timing and is pure added error.
2. "which was true when p1 was frozen **an hour and a half earlier**" is wrong on the correct anchor:
   `b383d65` 05:44:08 → `b544c8b` 06:40:21 is **56 minutes**, not an hour and a half. The
   parenthetical's wrong anchor has propagated into a second quantity in the next sentence.

**Provenance of the defect.** `review/v0_7_referee_pass_20261222.md` line 359–360, under EDITORIAL:
"p1 v5's outputs were frozen behind `258ecbe` at 05:01:45 and the emission run cloned `b544c8b` at
06:40:21." v0.8 adopted that clause as written. It is the seventh referee's own error, and the
standing rule — "a suggested sentence is a finding to be re-derived, not a patch to be applied" —
was written in this very changelog two paragraphs above the place it was broken. The referee's
*finding* ("two hours" is ~1 h 40 m) was correct; the referee's *sentence* was not, and one
`git log --diff-filter=A` would have caught it.

**Fix.** Delete the freeze clause and anchor the interval on the two things the frozen files
actually record, or state the freeze correctly:

> "… in a separate session about an hour and a half later — the p1 run cloned `107fef0` and the
> emission run's notebook cloned `b544c8b` at 06:40:21 (`git log`), kernel sessions 383549030 and
> 383584886 respectively (`results/PROVENANCE_p1_v5.md`, `results/PROVENANCE_p3.md`) …"

and in the next sentence, "which was true when `results/PROVENANCE_p1_v5.md` was committed with the
frozen outputs at `b383d65`, 56 minutes before the emission run's clone". Either way the two
timestamps are `git log`'s and not either provenance file's (MINOR 3).

---

## MAJOR 2 (BLOCKING) — the changelog certifies that "everything the sixth pass raised below MAJOR" is cleared in v0.8. Eight of that pass's eleven MINOR findings survive in v0.8 untouched, four of them now on their fourth or fifth consecutive pass, and the list the sentence then gives is the *seventh* pass's findings, not the sixth's.

**Section.** Front matter, lines 181–191 (new in v0.8).

**Passage.**

> Everything the sixth pass raised below MAJOR had survived v0.7 untouched; v0.8 clears those too —
> the mis-stated blocking count and mechanism, three mis-cited cross-references in the changelog
> (§2.7 for a disclosure that is the abstract's, §4.3 for `ceiling_S_D`, §2.2 and §3.2 for a
> statement only §4.2 makes), §2.6's necessity claim cited to a §5.11 that asserts only
> insufficiency, the unlabelled 107/106 ceiling-shift means six lines apart, the status block still
> headed v0.5, a variance ratio printed outside its own range, an ellipsis printed where nothing was
> elided, and "two hours later" where the commit clock says an hour and a half.

**Evidence — what the sixth pass raised below MAJOR, checked one by one against `draft_v0.8.md`.**
`review/v0_6_referee_pass_20261222.md` has **eleven** MINOR findings:

| v0_6 | subject | state in v0.8 |
|---|---|---|
| MINOR 1 | §2.6 mixes 107-/106-marker ceiling-shift means unlabelled | **cleared** (lines 553–554) |
| MINOR 2 | §2.7's parenthesis calls the old `+0.6828 → §2.4` attribution wrong and repeats it as true | **unfixed**, verbatim at lines 635–637 |
| MINOR 3 | abstract's "the first of each pair on 107 markers, the second on 106" is false on its natural reading | **unfixed**, verbatim at lines 278–280 |
| MINOR 4 | abstract gives +0.369 (107) beside +0.407 (106) with no set label | **unfixed**, lines 233–236 |
| MINOR 5 | §2.4 calls p3's lower limit "p3's disattenuated +0.215" | **unfixed**, line 461 |
| MINOR 6 | §5.8's "the pre-registered primary" names neither statistic nor number | **unfixed**, line 962 |
| MINOR 7 | §5.8 rests the exclusion on the statistic it has just said the limitation bears on, without the reconciliation | **unfixed**, lines 955–962 |
| MINOR 8 | the changelog cannot count its own findings | **cleared** |
| MINOR 9 | status block still headed v0.5 | **cleared** (line 1053) |
| MINOR 10 | the partial's `inconclusive` component absent everywhere the statistic is elevated | **unfixed**: +0.5024/+0.502 appears at lines 263, 675, 709, 769 and 943 with no verdict component; only the §2.4 table (line 454) carries it — **fourth consecutive pass** |
| MINOR 11 | §2.4's scope note names two of three sources of the gap and cites §2.8 for a juxtaposition §2.8 does not make | **unfixed**: line 466 still says "§2.8 and §3.1 juxtapose it with p3's +0.4067"; §2.8 (line 709) quotes +0.5024 and **no** p3 value; the disattenuation difference (+0.4067 is corrected, +0.5024 is raw; p3 raw is +0.3909) is still unnamed |

**Three cleared, eight standing.** Of the eight, MINOR 2 is on its **fifth** consecutive appearance
(v0_4 MINOR 4 → v0_5 → v0_6 MINOR 2 → unfixed in v0.7 → unfixed in v0.8) and MINOR 10 on its
**fourth**.

**And the list is the wrong pass's.** Every item the sentence enumerates maps to a *seventh*-pass
finding — the blocking count is v0_7 MINOR 1, the three cross-references v0_7 MINOR 2/3/7, the
§5.11 clause v0_7 MINOR 6, the 107/106 means v0_7 MINOR 8, the status block v0_7 MINOR 5, the
variance ratio and the ellipsis v0_7 EDITORIAL, and "two hours later" v0_7 EDITORIAL. Several of
those *restate* a sixth-pass finding, which is presumably how the attribution slipped; but the
sentence as printed tells a reader that the sixth pass's sub-MAJOR findings are closed, and eight of
them are open.

**Why blocking.** This is a false certification in the one paragraph a later reader uses to decide
what still needs checking — the identical function, and the identical failure, as v0_7 MAJOR 1
(round 7) and v0_6 MAJOR 3 (round 6). It is also self-refuting in the same document: the changelog
asserts the sixth pass's sub-MAJOR findings are cleared while §2.7, §5.8, §2.4 and the abstract
still carry them.

**Fix.** Replace the sentence with one that names the pass it means and does not over-claim:

> "The seventh pass's MINOR and EDITORIAL findings are cleared too — the mis-stated blocking count
> and mechanism, three mis-cited cross-references in the changelog (…), §2.6's necessity claim cited
> to a §5.11 that asserts only insufficiency, the unlabelled 107/106 ceiling-shift means, the status
> block still headed v0.5, a variance ratio printed outside its own range, an ellipsis printed where
> nothing was elided, and 'two hours later' where the commit clock says an hour and a half. **Eight
> of the sixth pass's eleven MINOR findings are still open and are listed in
> `review/v0_8_referee_pass_20261222.md`.**"

Or clear the eight. Six of the eight are one-clause edits (MINOR 2 delete a parenthesis, MINOR 5 one
word, MINOR 6 add "(lower bound +0.181)", MINOR 10 add four words at five sites, MINOR 11 correct a
section pointer and name the third difference, MINOR 3/4 add set labels).

---

## MAJOR 3 (not blocking) — the changelog and the status block both state that all three of the seventh pass's findings were "in prose v0.7 wrote by hand" and were "introduced by v0.7". The third was not: the PROVENANCE table's p3 cell is byte-identical in v0.1 through v0.7 and was never touched by v0.7.

**Sections.** Front matter, lines 143–145 (new in v0.8); status block, lines 1083–1085 (new in v0.8).

**Passages.**

> **v0.8 acts on a seventh pass, which found that v0.7's three defects were all in prose v0.7 wrote
> by hand**, and that the worst of them was in the changelog paragraph above …

> … and the seventh caught three **introduced by v0.7**, the first of them in v0.7's own changelog …

**Evidence.** v0_7 MAJOR 3 is against the PROVENANCE table's p3 row. That row is character-for-
character identical in `draft_v0.1.md` (line 453), `v0.2` (579), `v0.3` (652), `v0.4` (714), `v0.5`
(783), `v0.6` (845) and `v0.7` (898):

```
| p3 | Kaggle `fork-of-x9-pool` v6 + in-container analysis | 5 m 16 s + 63 s | None (CPU) | `003deae` (pre-reg + amendment pushed before run) | … |
```

It dates from v0.1 and survived seven passes unread. The seventh pass does not claim otherwise:
its own overview says "**The blocking findings** are, for a seventh consecutive version, in what the
current version wrote by hand" — two findings, not three. v0.8 generalised "the blocking findings"
to "v0.7's three defects" and then printed the generalisation twice.

**Why it matters.** The whole point of the "the fixing version introduces the next error" narrative
is that it is an empirical claim about where defects come from, and it is now overstated by one in
the two places that state it. It also hides the more interesting fact: a false provenance cell
survived **seven** adversarial passes, which is the strongest available argument for an eighth and
for a line-by-line provenance audit.

**Fix.** "which found that v0.7's two blocking defects were both in prose v0.7 wrote by hand, and
that its third finding — a false repository HEAD in the PROVENANCE table — had been in the paper
since v0.1 and survived seven passes"; and in the status block, "the seventh caught two introduced
by v0.7, the first of them in v0.7's own changelog, plus one that had stood since v0.1".

---

## MAJOR 4 (not blocking) — §2.9's two substantive additions are recorded nowhere in the v0.8 changelog: the identification of the second CPU run as p3's emission run, and the disclosure that a frozen provenance file's closing claim is superseded.

**Sections.** §2.9, lines 721–731 (new in v0.8); changelog, lines 143–191, where the entry should be.

**Evidence.** Diffing `draft_v0.7.md` against `draft_v0.8.md`, §2.9 gains three substantive claims:

1. "**That second run was p3's emission run** (§2.5, Kaggle v6): its only diff against v5 was the
   `--per-draw-out` flag … so reproducing p1's two outputs byte-identically was p3's own tier-1
   identity gate rather than a separate experiment." — a re-characterisation of the paper's
   reproducibility claim as a gate on an already-reported experiment rather than an independent
   re-run.
2. "`results/PROVENANCE_p1_v5.md` closes with 'That re-run has **not** been done', which … is
   superseded by the gate recorded in `results/PROVENANCE_p3.md`" — a **second** recorded
   discrepancy against a frozen provenance file, of the same class as the HEAD discrepancy the
   PROVENANCE section documents at length.
3. The commit/time/kernel-session parenthetical (whose content is MAJOR 1).

The changelog records only (3), and only as the "two hours later" wording. Nothing in it mentions
(1) or (2). The front matter's standing guarantee is that "every number below is traced to a recorded
run and a pre-registered read; see … `PROVENANCE` at the end of this file", and the changelog is the
mechanism by which a reader of v0.8 learns what moved since v0.7. A new disclosure about a frozen
file, and a re-characterisation of the reproduction claim, are exactly what that mechanism exists for.

For the record, both additions are **substantively correct** — see "What survives" above, and note
that `review/v0_7_referee_pass_20261222.md` NOTE 4 is where the clause came from. This finding is
about the audit trail, not the content, which is why it is not blocking.

**Fix.** One bullet in the v0.8 changelog: "§2.9 now names the second CPU run as p3's emission run
(Kaggle v6), so the byte-identical reproduction is identified as p3's tier-1 identity gate rather
than a separate experiment, and records that `results/PROVENANCE_p1_v5.md`'s 'that re-run has not
been done' is superseded by the gate in `results/PROVENANCE_p3.md` — a second discrepancy recorded
in the draft rather than corrected in `results/` (v0_7 NOTE 4)."

---

# MINOR

## MINOR 1 — §2.9's "its only diff against v5" is the notebook's diff, while the sentence is about a fresh clone of a repository that moved by seven commits
Line 726–727: "its only diff against v5 was the `--per-draw-out` flag, which adds a file and touches
nothing else". `results/PROVENANCE_p3.md` gives the **notebook** diff as "+1 −1 against v5", and
separately says the clone was at `b544c8b`, "which already carried the `--per-draw-out` flag (+25
lines, nothing removed)". Between the p1 run's clone (`107fef0`/`258ecbe`) and `b544c8b` the
repository took seven commits, one of them a +25-line change to the very script being re-executed —
which §2.5 states correctly ("+25 lines, nothing deleted"). The byte-identity of the two outputs is
what actually carries the claim, and it carries it; but "its only diff" as printed is about a
notebook and the sentence is about a clone. **Fix:** "the notebook's only diff against v5 was the
`--per-draw-out` flag (+1 −1), and the script it clones gained only that flag (+25 lines, nothing
deleted; §2.5), so reproducing p1's two outputs byte-identically was …".

## MINOR 2 — "`results/PROVENANCE_p1_v5.md` closes with …" — it does not; a "Verdict as frozen" section follows
Line 728–730. The sentence quoted is the last line of the file's "In-container re-verification"
section; the file then has a `## Verdict as frozen` heading and five further lines. In a paper that
has twice been caught truncating a quotation, "closes with" is a claim about position and it is
wrong. **Fix:** "closes its re-verification section with".

## MINOR 3 — §2.9 attributes two timestamps to two files that carry no timestamps
Line 721–724 gives "05:01:45 UTC" and "06:40:21" and cites "(`results/PROVENANCE_p1_v5.md`,
`results/PROVENANCE_p3.md`)". Neither file contains any clock time; both times are `git log`
committer timestamps. The citation is correct for the two kernel session ids and for nothing else in
the parenthesis. In a manuscript whose line 3 guarantees that every number traces to a recorded run,
a reader who opens the cited files will not find two of the four numbers. **Fix:** split the
citation — "kernel sessions 383549030 and 383584886 (`results/PROVENANCE_p1_v5.md`,
`results/PROVENANCE_p3.md`); commit times from `git log`".

## MINOR 4 — the rebuttal says the two correlations are "already printed at §1 Q2"; §1 Q2 prints them to three decimals and the four-decimal values appear nowhere outside the changelog
Line 137–138: "a ground from quantities already frozen and already printed at §1 Q2 (`ceiling_shift`
correlates +0.6534 with `d_mf_site` and +0.6828 with `d_site_totalvi`)". §1 Q2 (line 324) prints
"+0.653 and +0.683". Both four-decimal values are correct against `results/p1_summary.json`
(+0.6533631 and +0.6827916) and `results/p2_summary.json`, so this is a citation defect and not a
number defect — but it is the paragraph that was rewritten *because* the previous version printed a
figure on a referee document's authority, and it now says a figure is printed in a section that
prints a rounder one. **Fix:** "already frozen in `results/p1_summary.json` and printed to three
decimals at §1 Q2".

## MINOR 5 — §1 Q2 attributes the two ceiling–shift correlations to "the companion study's own frozen secondaries"; they are this paper's, computed in p1
Line 324–325: "The companion study's own frozen secondaries put Spearman(ceiling shift, site shift)
at +0.653 and +0.683". Both live in `results/p1_summary.json` under `secondary`
(`spearman_ceiling_shift_vs_d_mf_site`, `spearman_ceiling_shift_vs_d_site_totalvi`) and are
re-verified in `results/p2_summary.json`'s identity check. The companion study's frozen extracts
(`projects/cross_cohort_liability/results/x9_per_marker_S.tsv` and the rest) carry no ceiling column
at all — the ADT ceiling is defined in **this** paper's §4.3 and computed in p1. Only
`d_site_totalvi`, one of the two correlands, comes from the companion study. Unchanged since v0.6 and
not previously raised; the abstract states the same fact correctly and neutrally ("In the frozen
extract"). **Fix:** "p1's own frozen secondaries put Spearman(ceiling shift, site shift) at +0.653
and +0.683 (`results/p1_summary.json`)".

## MINOR 6 — the new PROVENANCE cell asserts a commit-clock timing that the amendment document's own header contradicts, and does not record the discrepancy the way the paper records the other two
`review/p3_amendment_01_20261216.md` line 3 stamps itself "Written 2026-12-16 **~07:3x UTC**" while
asserting "Kaggle version #6 **is running** as this is written". Its commit `003deae` is 06:44:30
UTC, and the emission run (launched at or after 06:40:21, 5 m 16 s long) was over by ~06:46. The
commit clock and the "is running" sentence agree; the "~07:3x" header does not agree with either,
and ~07:3x is when `draft_v0.1.md` was committed (`4fb13ce`, 07:37:26). The paper's new cell —
"Amendment `003deae` landed 4 min after the emission run launched" — is right on the commit clock
and on the document's own substantive sentence, but it is now the third case of a frozen review/
provenance document disagreeing with the repository, and it is the only one the paper does not
record. **Fix:** add to the existing "Discrepancy in a frozen provenance file" note: "a third,
immaterial: `review/p3_amendment_01_20261216.md` stamps itself '~07:3x UTC' while its commit
`003deae` is 06:44:30 and its own text says version 6 is still running; the commit clock and §5.3
agree, and the frozen file is not edited."

## MINOR 7 — v0_6 MINOR 2 unfixed, fifth consecutive pass: §2.7 calls the old `+0.6828 → §2.4` attribution wrong and repeats it as true in the same parenthesis
Lines 634–637: "+0.6828 on all 107 markers (§1 Q2, `p2_summary.json`) and **+0.6812** on p3's
106-marker primary set (earlier versions attributed the 107-marker value to §2.4, **which reports
+0.6828 on all 107**)". §2.4 reports no such value: lines 460–462 mention the identity check without
printing either correlation, and `grep` finds +0.6828 in the draft only at lines 137 and 635. Both
values recomputed and correct (+0.6827916 on 107, +0.6811951 on 106). **Fix:** delete the
parenthesis, as v0_6 and v0_5 both asked.

## MINOR 8 — v0_6 MINOR 11 unfixed: §2.4's scope note still cites §2.8 for a juxtaposition §2.8 does not make, and still names two of the gap's three sources
Line 466: "because §2.8 and §3.1 juxtapose it with p3's +0.4067". §2.8 (line 709) quotes +0.5024 and
no p3 value; the juxtaposition with +0.4067 is in §2.5 and §3.1. And line 468's "How much of the gap
to +0.4067 is the marker set and how much is the construction" omits the third difference: +0.4067
is disattenuated and +0.5024 is not (p3 raw is +0.3909061), so like-for-like the gap is +0.5024
against +0.3909, not against +0.4067. **Fix:** "because §2.5 and §3.1 juxtapose it with p3's
+0.4067: … How much of the gap is the marker set, how much the construction, and how much
disattenuation — p3's raw value is +0.3909 — is not quantified here."

## MINOR 9 — v0_6 MINOR 10 unfixed, fourth consecutive pass: the partial's `inconclusive` component appears only in the §2.4 table
+0.5024 / +0.502 is elevated at line 263 (abstract), 675 (§2.7), 709 (§2.8), 769 (§3.1 item 3) and
943 (§5.7), in each case as "the one ratio-free depth removal" or equivalent, and in none of them is
it said that its own pre-registered component is `inconclusive` and its interval crosses +0.40. Only
the §2.4 table (line 454) carries it. **Fix:** "+0.5024, CI [+0.3119, +0.6614], pre-registered
component `inconclusive`" at first mention in each of the five.

## MINOR 10 — v0_6 MINOR 5 unfixed: §2.4 calls a confidence limit a point estimate
Line 461: "with **p3's disattenuated +0.215** beside it". p3's disattenuated ρ is +0.4066816;
+0.2154467 is its interval's lower limit. The sentence is comparing lower limits and the arithmetic
is right. **Fix:** "with the lower limit of p3's disattenuated interval, +0.215, beside it".

## MINOR 11 — v0_6 MINOR 6 and 7 unfixed: §5.8's "the pre-registered primary" still names neither statistic nor number, in a paragraph that has just named three primaries and said the limitation bears on this one
Lines 955–962. "It bears on the **ratio-formed** quantities of §2.4 and §2.5 — the normalised primary
and the within-site null" and then "**which the pre-registered primary carries on its own**". A
reader can take the second for §2.2's +0.7240, which bears on no depth question; and §5.8 omits the
reconciliation its own §2.7 bullet supplies ("It turns on where the normalised intervals sit relative
to +0.15, not on how far the correlation fell"). **Fix:** "which p2's pre-registered primary (lower
bound +0.181) carries on its own", and scope the first clause to "the *interpretation of the fall* in
the ratio-formed quantities … not where their intervals sit".

## MINOR 12 — v0_6 MINOR 3 and 4 unfixed: the abstract's marker-set labels
Lines 278–280: "(+0.0917 → +0.0909 and +0.0905 respectively — the first of each pair on 107 markers,
the second on 106)". If "pair" is the arrow pair then −0.0059, two lines up, is labelled a
106-marker value; it is 107 (`p2_summary.json`, `n_kept` 107). And lines 233–236 give "+0.369, CI
[+0.181, +0.537]" (107 markers) beside "+0.407, CI [+0.215, +0.583]" (106) with no set label, in the
same abstract that labels the fall and the dispersion. **Fix:** as v0_6 MINOR 3 and 4 proposed.

---

# EDITORIAL

- **The re-wrap replaced over-long lines with orphaned fragments.** Lines over 100 columns fell from
  91 (v0.7) to 67 (v0.8), which is progress, but the wrap was done by cutting at the column limit
  rather than re-flowing, so the changelog now has fifteen lines holding one or two words: "part"
  (86), "of" (89), "not" (95), "and" (98), "a" (101), "are" (104), "the" (114), "with" (158), "is"
  (674), "this" (677), "an" (512), "106-marker" (61), and `c_B\`,` (610), which also breaks an
  inline code span across a newline. Re-flow the touched paragraphs before the v0.9 diff.
- **§3.1 item 2's "narrower still" does not narrow anything.** "Two pre-registered looks … both put
  the depth-normalised association entirely above +0.15" is followed eight words later by "What the
  two looks establish is narrower still: both intervals lie entirely above +0.15 and both cross
  +0.40." The second clause restates the first and adds a disclosure; it is not narrower. The verb
  change the seventh pass asked for is right and the content is correct — only "narrower still" is
  wrong. **Fix:** "What the two looks establish is this and no more:".
- **§5.9's "no RNA-side depth statistic of any kind exists in this project or in any of its
  pre-registrations" is contradicted two sentences later** by "It is a new question and has its own
  pre-registration, `review/p4_prereg_transcript_ceiling_20261222.md`", which pre-registers exactly
  such a statistic. The intended claim is that no transcript-side ceiling *value* exists. Unchanged
  since v0.1 and not previously raised. **Fix:** "no transcript-side ceiling and no RNA-side depth
  statistic has been computed anywhere in this project".
- **The handoff describes the rewritten rebuttal as printing "a 2×3 table of sign counts".** It
  prints them as prose (lines 121–132 and 152–162); the table is in `review/HANDOFF_next_run.md`
  itself. Not a defect in the draft, but a reader of the handoff will look for a table that is not
  there. Recorded here so the next run does not hunt for it. On the substance a table would be
  better than the prose: the three columns × two marker sets are currently carried by four clauses
  and a subordinate "6 of 107", which is how round 7's error became possible.

---

# NOTE

## NOTE 1 — the re-derived sign-count table, and the script
Run in-container on CPU, from the frozen extracts only. The 106-marker primary set is taken from
`results/p3_normalised.tsv`'s own `in_primary` flag (106 ones, 1 zero), **not** from a list in the
prose.

| column | 107 markers | 106-marker primary (`in_primary == 1`) |
|---|---|---|
| `r_mf_T`   | 0 negative, min **+0.002187** (`AB_LAG3`) | 0 negative, min **+0.002187** (`AB_LAG3`) |
| `r_mf_S_B` | **5** negative, min **−0.137960** (`AB_CD69`) | **5** negative, min **−0.137960** (`AB_CD69`) |
| `r_mf_S_D` | **6** negative, min **−0.196076** (`AB_CD69`) | **5** negative, min **−0.196076** (`AB_CD69`) |

Negative sets, by name: `r_mf_S_B` = {`AB_CD69`, `AB_CTLA4`, `AB_IL4R`, `AB_ITGAE`, `AB_LAG3`} on
both sets. `r_mf_S_D` = {`AB_CD47`, `AB_CD69`, `AB_CTLA4`, **`AB_GGT1`**, `AB_IL4R`, `AB_LAG3`} on
107, the same set less `AB_GGT1` on the 106. The marker `in_primary == 0` names is `AB_GGT1` and
nothing else. 106 − 5 = **101**.

Two facts worth keeping, because both are what made round 7's error possible: the two columns'
negative counts coincide at 5 on the primary set **and** the minimum of `r_mf_T` falls on `AB_LAG3`,
which is also one of `r_mf_S_B`'s five negatives. Three of the six numbers in the table can be read
off the wrong column and still look right.

```python
import pandas as pd
B = '/home/claude/bioflow/projects/panel_transferability/results/'
p1 = pd.read_csv(B + 'p1_model_free_S.tsv', sep='\t', comment='#')
p3 = pd.read_csv(B + 'p3_normalised.tsv',   sep='\t', comment='#')

excluded = sorted(p3.loc[p3.in_primary == 0, 'marker'])          # -> ['AB_GGT1']
primary  = set(p3.loc[p3.in_primary == 1, 'marker'])             # -> 106 markers
sub      = p1[p1.marker.isin(primary)]

for col in ['r_mf_T', 'r_mf_S_B', 'r_mf_S_D']:
    for label, df in [('107 markers', p1), ('106-marker primary', sub)]:
        neg = df[df[col] < 0]
        print(f"{col:10s} | {label:20s} n={len(df):3d} neg={len(neg):2d} "
              f"min={df[col].min():+.6f} ({df.loc[df[col].idxmin(), 'marker']}) "
              f"negs={sorted(neg.marker)}")
print('excluded from p3 primary:', excluded)
```

## NOTE 2 — the p3 exclusion is pre-registered, blind, and correct
`review/p3_amendment_01_20261216.md` was written with "Kaggle version #6 … running as this is
written, no p3 output file exists", declares the `nan` paths in advance ("p1 recorded three such
marker-draws: `AB_GGT1` in S_B of draws 0, 2 and 4"), and sets the rule that excludes it ("fewer
than 4 of 6 usable draws … named individually") together with the 0.10 ceiling floor and the
25-marker cap. `results/p3_summary.json` records `usable_draws_min` 3, `n_dropped` 1,
`dropped_markers` `["AB_GGT1"]`, and `results/p3_normalised.tsv` gives `usable_draws` 6 for the other
106. p2's own guard (ceiling floor only) dropped **nothing** — `n_kept` 107 — which is why the
abstract's unqualified "106 after the ratio guard" is p3's guard and not p2's; §2.8 and §5.2 say
"p3's ratio guard" and are exact. Nothing was dropped silently and nothing was dropped on a
post-hoc ground.

## NOTE 3 — §2.7's eighth re-derivation, in full
Every quantity listed under "What survives" was recomputed from `results/p1_model_free_S.tsv` +
`results/p3_normalised.tsv` with `scipy.stats.spearmanr`, float64, on the 106-marker primary set, and
reproduced to the digits printed. The two load-bearing facts of the section — the invariance of the
sum under the choice of `d`, and the 0.1728-against-0.0266 attribution spread — are exact. The
within-site construction (`t1 = d_mf_within/d`, `t2` as residual) reproduces +0.0733 / +0.0963 /
+0.0837 and −0.4817 / −0.4813 / −0.4900 with spreads 0.0230 and 0.0087, confirming both that the
residual is **not** the same each time and that its stability is mechanical. §2.7 is the most
re-checked section in the paper and has now been right for five consecutive versions.

## NOTE 4 — the sixth-pass rebuttal paragraph, as rewritten, is correct and should not be touched again
Lines 118–141 now (a) state the sixth pass's position accurately, (b) derive every figure in the
paragraph from `results/` and say so, (c) record the §5.7 decline as editorial rather than as a
rebuttal, and (d) point `ceiling_S_D`'s disclosure at §2.7, §3.2, the FIGURES note and the figure
script — all four of which do disclose it (draft lines 644, 796, 1045; `make_figures.py` lines 121,
139, 218), and §4.3, which does not, is no longer cited. A ninth pass has nothing to find here
except MINOR 4. The genuine remaining weakness is presentational: see EDITORIAL 4.

## NOTE 5 — the "no number from a referee document" rule held this round; the "no sentence from a referee document" rule did not
Every figure in v0.8's new prose traces to `results/`, `figure_values.json` or `git log`. The one
false fact in the new prose (MAJOR 1) is a *sentence* taken from `review/v0_7_referee_pass_20261222.md`
line 359 without re-derivation — the rule earned in round 6, broken in round 8, in the version whose
own changelog restates it at line 188. The rule needs an operational form, because "re-derive the
referee's sentence" has now failed twice: **any clause naming a commit, a timestamp or a file's
contents must be checked with the command that settles it, and the command named beside the claim.**
`git log --diff-filter=A -- <path>` settles MAJOR 1 in one line.

## NOTE 6 — what a ninth pass should look at, if there is one
Not §2.7, not the sign counts, not p4 containment, not §2.2–§2.6's arithmetic: all have now been
re-derived to convergence. The open surface is (i) the eight sixth-pass MINORs of MAJOR 2, (ii) the
PROVENANCE table itself, every cell of which should be checked against `git log --diff-filter=A` now
that two of its three run-HEAD claims have turned out to be wrong on inspection (p1's, recorded;
p3's, corrected in v0.8) and one cell survived seven passes, and (iii) the submission block —
author list, journal target, formatting, a real citation for the companion study — which eight
passes have left entirely untouched and which is now the only part of this paper that no referee
has read, because it does not exist.
