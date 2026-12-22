# Hostile referee pass on draft v0.3 — 22 December 2026

Written against `manuscript/draft_v0.3.md` at repository head `dde16c2`, in a fresh context, by a
referee with no prior involvement in v0.1 or v0.2. The two prior passes
(`review/v0_1_referee_pass_20261222.md`, `review/v0_2_referee_pass_20261222.md`) each found a
load-bearing error in §2.7's predecessor; this pass takes their findings as read, checks whether
v0.3 actually acted on them, and attacks what v0.3 put in their place.

Nothing in `results/`, `review/` or `manuscript/` was modified, re-hashed or recomputed. No frozen
output was regenerated. All recomputation was done in a scratch directory outside the repository,
in-container on CPU, from the frozen `.tsv`/`.json` extracts only.

---

## VERDICT

**v0.3 cannot go out as it stands, and the blocking item is §2.7 for the third consecutive
version.** The arithmetic of §2.7 is again exact — I ran `steps/operator_decomposition.py` and
every one of its 21 printed values matches the draft to every quoted digit, and I re-derived all of
them independently. The *inference* is wrong again, and in the same shape as twice before: a
correlation is computed, its sign is read as a mechanism, and the mechanism is loaded onto the
abstract. Specifically, the two correlations v0.3 offers as evidence that the operator
**over-corrects** (ρ(`t2`, transfer shift) = −0.7001, ρ(`t2`, ceiling shift) = −0.8013) are
precisely what an *exactly correct* depth correction produces, so they cannot distinguish
over-correction from correct correction; the "lower bound" that v0.3 derives from "over-corrects"
is therefore circular, and its stated justification is refuted by the paper's own within-site row.
A fourth problem is new: §2.7's split is not unique, and a second, equally exact arrangement of the
same algebra moves `t2`'s correlation from −0.70 to −0.53. §2.2 — the headline — survives this pass
intact, as do both `inconclusive` verdicts and the twice-repeated exclusion of the strong depth
hypothesis. I found **no pre-registration drift**: no negative branch is upgraded, the depth
question is not re-opened, and p2/p3 are nowhere presented as retracting p1.

Were the prior passes acted on? Yes, substantively. v0.1's Findings 1–4 and v0.2's Findings 1–6 are
all addressed, several of them well (the §2.3 recomputation note, the §2.6 common-mode
qualification, the 43–47% correction, the 107/106 disclosure, the determinism-not-replication
marking, the Figure 3 provenance correction in both the draft and `make_figures.py`). The problem is
not that v0.3 ignored them; it is that the replacement mechanism is the third wrong one.

---

## MAJOR 1 — "over-corrects" does not follow from the sign of ρ(`t2`, ·); both of §2.7's diagnostic correlations are exactly what a *correct* depth correction produces

**Sections.** §2.7 ("What follows, and what it costs", first bullet); abstract ("as a divisor it
**over-corrects** — it inserts a term anti-correlated with the quantity being predicted"); §3.1.3;
§5.8.

**The claim.** That `t2`'s negative association with the transfer site shift (−0.7001) and with the
ceiling shift (−0.8013) shows the divisor removes *more* than the depth component.

**What I recomputed.**

1. Both correlations reproduce exactly: −0.7001385495125576 and −0.8013048845000882 on p3's 106
   markers.
2. **ρ(`t2`, ceiling shift) = −0.80 is an algebraic near-tautology.**
   `t2 = r_T·(1/c_T − 1/c_B) = r_T·(c_B − c_T)/(c_B·c_T)`. All 106 markers have `r_T > 0` and both
   ceilings positive, so `sign(t2) = −sign(c_T − c_B)` for **106 of 106 markers** (verified: sign
   agreement 1.000). The only reason the rank correlation is −0.80 rather than −1.00 is the
   per-marker magnitude modulation by `r_T/(c_B·c_T)`. Nothing about the operator's behaviour is
   established by it.
3. **ρ(`t2`, transfer shift) = −0.70 is the paper's own frozen +0.683 with the sign flipped.**
   Spearman(ceiling shift, `d_site_totalvi`) = +0.6811950 on these 106 markers (+0.6827916 frozen on
   107, quoted in §1 and §2.4). Replacing `r_T` by its panel mean — removing *every* marker-level
   contribution of `r_T` from the term — still gives ρ = −0.6293 against the transfer shift, and the
   mean-`r_T` surrogate correlates with the real `t2` at ρ = +0.7756. So −0.70 is a restatement of
   the depth hypothesis's own premise, not independent evidence about the operator.
4. **Constructive counter-example.** Simulate the depth account itself: a true re-ranking `s`, a
   per-marker ceiling shift `g`, transfer = `s + 0.8g + noise`, model-free = `s + 0.8g + noise`,
   and then remove the depth component **exactly** (`corrected = mf − 0.8g`, zero over-correction by
   construction). Over 200 replicates: ρ(raw, target) = +0.9396 → ρ(corrected, target) = +0.7047,
   ρ(inserted term, target) = **−0.5878**, ρ(inserted term, `g`) = **−1.0000**, with
   ρ(inserted, target) < 0 in **200 of 200** replicates. Every qualitative feature §2.7 reads as
   over-correction — the inserted term anti-correlated with the target, strongly anti-correlated
   with the ceiling shift, and "producing the entire fall" — is reproduced by a correction that
   over-corrects by exactly nothing.

**What follows.** Over-correction is a statement about **magnitude**: it requires |`t2`'s effect| to
exceed the true depth component. §2.7 provides no bound on the true depth component — indeed the
whole point of §2.4–§2.5 is that it is unquantified — so the conclusion is not identifiable from
the decomposition. This is v0.1's and v0.2's error repeated: a sign is read as a mechanism.

**What the draft should say instead.** That the decomposition localises *where* the operator acts
(entirely through the between-set ceiling difference) and says **nothing about whether it removes
too much, too little or the right amount**, because the inserted term's negative association with
the target is a necessary feature of any correction for a confounder that is itself positively
associated with the target. Delete "over-corrects" from the abstract, §2.7, §3.1.3 and §5.8 — the
word is an unsupported positive claim of exactly the kind the draft's own front matter says has now
been withdrawn twice.

---

## MAJOR 2 — "the normalised primary is a lower bound" is circular, its stated justification is refuted by the paper's own within-site row, and the direction holds only under an assumption §3.2 explicitly declines to make

**Sections.** §2.7 ("What follows", second bullet); abstract ("so the normalised primary is a
**lower bound**"); §3.1.2/§3.1.3; §5.8.

**The claim.** "An inserted term anti-correlated with the target can only depress the association,
so +0.407 disattenuated **understates** what would survive a clean depth removal."

**What I recomputed and checked.**

1. **The argument is circular.** The chain is: lower bound ← over-corrects ← sign of ρ(`t2`,
   target). MAJOR 1 shows the last link does not hold. Formally, the normalised primary is below
   the cleanly-corrected one *iff* the operator removes more than the true depth component — which
   is the conclusion, not a premise.
2. **"Can only depress the association" is false, and the counter-example is in §2.7's own table.**
   In the within-site contrast the same inserted term carries the association from +0.0733 (`t1`
   alone) to −0.2159 — a depression of **0.2892 against a signal of 0.0814**, i.e. **3.6× the whole
   signal**, straight through zero and out the other side. A term that can drive the statistic to
   −0.22 does not bound a positive quantity from below in any useful sense; it bounds it nowhere.
   §2.7 asserts monotone depression and then prints its own refutation two rows above.
3. **The unstated assumption.** The inequality "normalised ≤ depth-corrected" requires that none of
   `t2`'s effect is depth that genuinely ought to be removed — i.e. that the true depth contribution
   to the re-ranking is ≈ 0. §3.2's first bullet says the opposite in terms: "The strong hypothesis
   is excluded; **a substantial depth contribution is not**." §2.7's bound therefore assumes the
   negation of what §3.2 refuses to assume, two pages apart.

**What the draft should say instead.** Drop the bound, or state it with its condition attached:
*if* the divisor removes more than the depth component, the normalised primary understates — and
that antecedent is not established here. Note also (MINOR 4) that "lower bound" now carries three
unrelated senses in this manuscript.

---

## MAJOR 3 — the `t1`/`t2` split is not unique, and "the entire fall is `t2`, `t1` raises it" is a property of an arbitrary choice of shared denominator, not of the operator

**Sections.** §2.7 ("The decomposition, which does identify the mechanism", the table, and
"**Cross-marker re-weighting does not lower the agreement; it raises it.**"); abstract ("splits
exactly into a same-denominator term, which *raises* the across-site agreement to +0.776").

**What I recomputed.** `d_norm_site = r_T/c_T − r_B/c_B` admits infinitely many exact two-term
splits. Three of them, all verified exact on the same 106 markers:

| split (shared denominator) | `t1` ρ with transfer | `t2` ρ with transfer | identity max abs err |
|---|---|---|---|
| `c_B` — the draft's | **+0.7757** | **−0.7001** | 2.2e-16 |
| `c_T`: `(r_T−r_B)/c_T + r_B(1/c_T − 1/c_B)` | **+0.7491** | **−0.5273** | 2.8e-16 |
| `(c_B+c_T)/2`, residual as `t2` | **+0.7681** | **−0.6309** | exact |

The quoted −0.7001 is not a property of the operator; it moves by 0.17 under an equally defensible
arrangement of the identical algebra. The reason is collinearity: **Spearman(`t1`, `t2`) = −0.8118**
(Pearson −0.8219), with var(`t1`) = 0.0448 and var(`t2`) = 0.0318 against var(`t1`+`t2`) = **0.0146**
— each term carries about three times the variance of their sum, and they cancel. Both terms share
`r_T` (ρ = +0.4346 and −0.6050) and `1/c_B` (ρ = +0.5562 and −0.6644). Attributing "the entire fall"
to one of two massively anti-correlated, shared-term components is a shared-denominator artefact.

**What the draft should say instead.** The qualitative conclusion that survives — and it does
survive all three splits — is that the fall requires the between-set ceiling *difference* and does
not occur under a common denominator. Say that, report that it is split-invariant in sign, and stop
quoting +0.7757 / −0.7001 as if they were measurements. Drop "and is therefore **exactly** the
cross-marker re-weighting v0.2 blamed": the identification of `t1` with that mechanism is also
split-dependent.

---

## MAJOR 4 — §2.7 decomposes a quantity that §2.5's primary never used, and the within-site row of its table is an identity rather than a result

**Sections.** §2.7's decomposition table and the bullet "**It explains the negative within-site
null.**"; abstract ("The same term … carries the within-site null to −0.216"); §2.5's fourth gate
bullet; §5.5.

**What I recomputed.**

1. `t1 + t2` reproduces **p2's pooled-order** `d_norm_site` to 4.83e-7 (the TSV's `%+.6f` print
   width) — but differs from **p3's per-draw-order** `d_norm_site` by up to **0.0220** per marker,
   which is 18% of that vector's own sd (0.1207). So §2.7's "an identity, exact to 2.2 × 10⁻¹⁶ on all
   106 markers" is an identity for the p2-order quantity, **not** for the +0.3909/+0.4067 primary
   §2.7 is explaining. The draft discloses the resulting +0.3920-vs-+0.3909 gap in one parenthesis
   but then presents the identity as exact for the primary in the body text and in the status line.
2. **The within-site cell is true by construction.** `t2w` is back-solved as
   `d_norm_within − d_mf_within/c_B`, so `t1w + t2w ≡ d_norm_within` to 9.54e-18 and the table's
   "within site | `t1 + t2` | −0.2159" cell carries exactly zero information. The bullet "It
   explains the negative within-site null" is therefore an accounting identity: `t2w` is *defined*
   as the part of the −0.2159 that `t1w` does not produce. It identifies no pathway, and −0.4817 is
   derivable from −0.2159 and +0.0733 without any ceiling information whatever. §2.5's "§2.7
   identifies the pathway the tables do support, and it is **systematic rather than noise**" and
   §5.5's "noise cannot produce it" do not follow: the v0.2 noise simulation covers additive noise on
   `d_mf_within`, not estimation error in the three split-half ceiling **denominators**, all of which
   lands in `t2w` and none in `t1w`.
3. *Tried and failed to break:* I expected the mixed pooling order inside `t2w` (p3-order minuend,
   pooled-order subtrahend) to be the defect. It is immaterial. Applying the identical mixed recipe
   to the across-site contrast, where the clean value is computable, gives −0.7014 against the clean
   −0.7001, and the order residual accounts for **0.024%** of the mixed term's variance. The defect
   is the circularity, not the mixing.

**What the draft should say instead.** State that `t2`'s split is computed on the p2 pooling order
and that `t2w` is an identity residual, not a measured ceiling-difference term; and downgrade
"accounted for" to what §5.5 already half-concedes — the sign is **re-expressed**, not accounted
for, and split-half estimation error in the ceilings is an untested competing explanation that
v0.2's noise simulation does not cover.

---

## MAJOR 5 — §2.7's and §2.8's claim that the over-correction cannot be addressed on these data is contradicted by the paper's own §2.4 secondary, and §5.8 misclassifies that secondary

**Sections.** §2.7's closing paragraph; §2.8; §5.2; §5.8.

**The claims.** §2.7: "Correcting the operator — estimating `t2`'s contribution and subtracting it —
is a new estimator … which p3's single-run rule forbids … and it needs the per-draw ceilings of the
second reference-site set … It belongs to a different cohort pair." §2.8: "a third estimator, a
different pooling, **a partial correlation** — cannot narrow it." §5.8: §2.7 "bears on every
normalised quantity in §2.4 and §2.5 — the primary, **the partial correlation** and the within-site
null."

**What I checked.** `review/p2_prereg_depth_20261216.md` (lines 83–93) defines the §2.4 secondary as
"the same p1 primary with depth removed; it uses all 107 markers, **no ratio and no guard**". I
recomputed it: partial Spearman(`d_mf_site`, `d_site_totalvi` | `ceiling_shift`) = **+0.5023535**,
matching the frozen +0.5024, CI [+0.3119, +0.6614]. It divides by nothing. It is a pre-registered,
frozen, non-divisor removal of the depth signal on the same data.

**What follows.** §5.8 is factually wrong: the partial correlation is not a normalised quantity and
§2.7's critique of the divisor cannot bear on it. And §2.7's closing paragraph is wrong as to
direction of travel: a depth removal that does not pass through the divisor already exists in this
paper, at a point estimate (+0.502) above the +0.40 bound, with a lower bound (+0.312) above the
normalised primary's. That is the single most useful consequence of §2.7's own argument and the
draft walks past it.

**What the draft should say instead.** Remove "the partial correlation" from §5.8's list and from
§2.8's list of moves that cannot help. State plainly that the §2.4 secondary is the one depth
removal in this paper that does not pass through the divisor, that it is pre-registered rather than
post-hoc, that it lands at +0.5024 [+0.3119, +0.6614], and that it too fails to clear +0.40 — which
is a far stronger statement of the paper's actual result than anything §2.7 currently offers.

---

## MAJOR 6 — the abstract's and §2.8's "the limit is panel width" cannot stand beside §2.7's claim that the primary is biased low

**Sections.** Abstract ("the limit on resolving the remainder is **panel width** … so no further
analysis of these markers will narrow it"); §2.8; §5.2.

A power limitation and a bias claim are different objects. If §2.7 is right that the normalised
primary understates, then the failure to clear +0.40 is not a width problem that a wider panel would
fix — a wider panel would narrow the interval around a *displaced* point estimate. The two
statements are jointly asserted in the abstract, one sentence apart, and §5.2 and §5.8 repeat the
pair. Recomputed for the record: the interval width is 0.3672940, `rel_norm` +0.9587 (so there is
indeed little attenuation left), and the point estimate sits +0.00668 above +0.40.

**What the draft should say instead.** The interval's **width** is set by the panel; its **location**
is set by the operator; they are separate limitations and only the first is a power statement. If
MAJOR 1 is accepted and "over-corrects" goes, §2.8 can stand as written.

---

## MINOR 1 — the abstract attaches +0.016 to the wrong quantity

§2.7's "The same term, whose mean is small within site (+0.016) but whose per-marker spread is not"
(abstract) attributes +0.0158 to `t2w`. +0.0158 is `mean_ceiling_shift_S_D_minus_S_B` from
`p3_summary.json` — the mean *ceiling shift*, not the mean of the term. Recomputed: mean(`t2w`) =
**−0.0116**, sd 0.0295. §2.7's body bullet gets this right ("the within-site ceiling difference is
small in the mean (+0.0158)"); the abstract does not. **This is the one statistic in the draft that
does not reproduce as stated.**

## MINOR 2 — §2.6 switches marker set mid-paragraph without saying so

The table gives mean ceiling shift **+0.2027** with 100 of 107; two sentences later the same
paragraph gives "mean +0.2032, sd +0.1497, mean²/(mean²+var) = 0.648". Recomputed: on **107**
markers 0.202684 / 0.149074 / 0.648946; on **106** markers 0.203222 / 0.149678 / 0.648312. The prose
is the 106-marker value. Both are right; the switch is undeclared, in the one paragraph a referee
will check with a calculator. Quote one set or label both.

## MINOR 3 — the abstract still mixes marker sets where v0.2's MINOR 4 asked it to stop mixing orders

"+0.0479 → −0.0059 pooling r then dividing, −0.0073 taking the ratio per draw" and "+0.0917 →
+0.0909 and +0.0905": all four reproduce (−0.0059130, −0.0073420, +0.0908794, +0.0904663), but
−0.0059/+0.0909 are 107-marker and −0.0073/+0.0905 are 106-marker. The pooling-order labelling is now
correct; the marker set is not. On the same 106 markers the p2 order gives **−0.0069 / +0.0908**.

## MINOR 4 — "lower bound" now carries three unrelated senses

(i) p2's pre-registration: lower bound because undisattenuated — removed by p3. (ii) §2.5: "p2's
primary was a raw Spearman and therefore a lower bound" — the same sense, correctly past tense.
(iii) §2.7/abstract: lower bound because of operator bias — a different claim entirely (MAJOR 2).
A reader meeting all three will not know which is being invoked in §3.1.2 or §5.8. Distinguish them
by name or retire the phrase.

## MINOR 5 — "proportional to that gain" is not what the algebra says

§2.7: "A marker that gained ceiling at the other site is pushed down by `t2` by an amount
**proportional** to that gain." `t2 = r_T·(c_B − c_T)/(c_B·c_T)`; the multiplier `r_T/(c_B·c_T)`
varies across markers by more than a factor of ten, so the relationship is sign-preserving but not
proportional. The sign claim does hold and I verified it: of the 99 markers with a ceiling gain,
**0** have `t2 > 0`. Say "in the same direction as", not "proportional to".

## MINOR 6 / provenance NOTE — the working tree is dirty with an uncommitted §2.7 figure

At committed HEAD `dde16c2` the draft and the figure script agree: `make_figures.py` has only
`fig1`–`fig4`, `figure_values.json` has only `fig1_*`–`fig4_*`, and the FIGURES section's
"**Figure 4 needs a companion panel for §2.7's `t1`/`t2` split, which is not yet drawn**" is
accurate. v0.2's Finding 6.1 is also fully cleared in the committed script: `fig3`'s docstring now
cites the p3 verdict, not p2.

The **working tree is not clean**, however, and the change post-dates this pass's clone and was not
made by me (`git status` at the time of writing: `M manuscript/figures/make_figures.py`,
`M manuscript/figures/figure_values.json`, `?? manuscript/figures/fig5_operator_decomposition.png`).
The uncommitted change adds a 121-line `fig5()` that draws the `t1`/`t2` split, calls it from
`main()`, and appends twelve `fig5_*` quantities to `figure_values.json`. I verified all twelve
against my own recomputation and they are correct, and the split it plots is the one MAJOR 3 and
MAJOR 4 are about. Two consequences for a manuscript whose selling point is traceability: the draft
and the on-disk figure set now disagree about whether the §2.7 panel exists, and
`figure_values.json` on disk is no longer the file HEAD records. Commit the change and update the
FIGURES table and the status line, or revert it — but do not leave `figure_values.json` differing
from HEAD while the draft cites it as the record of every plotted quantity.

## MINOR 7 — "`t2` is … the only term carrying site depth information" is loose

`t1 = (r_T − r_B)/c_B` divides by the reference site's ceiling, which is a depth quantity:
ρ(`t1`, 1/`c_B`) = +0.5562. Accurate wording is "the only term carrying the between-set depth
*difference*", which is what the rest of the paragraph actually argues.

---

## NOTE 1 — the arithmetic of §2.7 is, for the third time, exact

I ran `python3 -I steps/operator_decomposition.py` and independently re-derived every quantity it
prints from the frozen tables with a separate script. All 21 agree to machine precision, including
the bootstrap CI [−0.2664763, +0.1579798] under the same seed. The script does not re-hash or
regenerate anything and reads only frozen extracts, as it claims. The pattern across three versions
is now unmistakable and worth stating to the authors: the failure mode of this project is not
computation, it is the step from a correlation's sign to a mechanism. §2.7 has now produced three
mechanisms (re-weighting; contrast-independent additive shift; over-correcting divisor) from the
same exact numbers. The defensible content of §2.7 is a **negative** result — the fall under
normalisation requires the between-set ceiling difference and therefore measures neither the depth
component nor its absence — and every version has tried to extract a positive one from it.

## NOTE 2 — no pre-registration drift found

I looked specifically for the three forbidden moves. (a) p1's negative branch is nowhere upgraded:
§1.1, §3.2 bullet 2 and §5.4 all state the asymmetry as pre-registered, and no sentence reads a
negative as "the model made it up". (b) The depth question is not re-opened: §2.7 is declared
post-hoc in its first line, consumes no look, and §2.8 restates the one-run rule; §2.7's closing
paragraph correctly refuses the operator-correction estimator under that rule (though see MAJOR 5
for the separate point that a non-divisor removal already exists and needs no new look). (c) p2/p3
are not presented as retracting p1: §3.2 bullet 3 and §2.7 bullet 4 are explicit, and both match
`p2_verdict`'s "Relation to p1 — p2 does not retract anything". Both `inconclusive` verdicts are
reported as the result, with both bounds (+0.15, +0.40) and both branch names stated as
pre-registered. The p2-verdict slogan v0.1 quoted ("The average gain was depth; the re-ranking is
what is left") appears nowhere in v0.3. Seed 20261216 is used throughout; the void read (p1 v4) is
still in the history with its defect named; `AB_GGT1`'s two different treatments are both logged.

## NOTE 3 — what I tried to break and could not

- **The mixed pooling order inside `t2w`** — immaterial, 0.024% of variance (MAJOR 4.3).
- **The ratio guard** — the smallest ceiling anywhere in either set is 0.175747 against a floor of
  0.10, so the p2 primary genuinely runs on the whole panel.
- **The byte-identity claim (§2.9)** — `p1_model_free_S.tsv` is 9,913 bytes with SHA-256
  `aae69b86…77d3c5` and `p1_summary.json` 2,631 bytes with `b8a5de81…95df1a` on disk today, matching
  the draft.
- **Every §2.2 and §2.3 statistic** — all reproduce (table below).
- **The Spearman–Brown and disattenuation arithmetic** — all three reliabilities and both corrected
  values reproduce from the quoted mean pairwise ρ.
- **A hunt for a shopped seed, a silent drop or an unreported look** — none.

## NOTE 4 — a 4.7e-6 discrepancy that is print width, not error

`p1_summary.json` gives `null_contrast_spearman` = 0.07724485; recomputing from the TSVs gives
0.07724014. The difference is the TSV's `%+.6f` rounding of the per-marker inputs, matching what
v0.1's pass reported. Not a finding; recorded so the next referee does not chase it.

---

## Statistics recomputed

All recomputation from `results/p1_model_free_S.tsv`, `p2_depth.tsv`, `p3_normalised.tsv` and, where
noted, the summary JSONs. "✅" = reproduces as stated; "⚠" = value reproduces but not on the marker
set or for the quantity the draft attaches it to; "❌" = does not reproduce as stated.

| § | statistic | draft | recomputed | |
|---|---|---|---|---|
| 2.2 | p1 primary, raw (107) | +0.7240 | +0.7239660 | ✅ |
| 2.2 | p1 primary, disattenuated | +0.7464 | +0.7463651 | ✅ |
| 2.2 | p1 CI95 | [+0.6224, +0.8431] | from `p1_summary.json`, not recomputable | — |
| 2.2 | construct gate | +0.7449 | +0.7448814 (JSON; needs `r_y1_covid`) | — |
| 2.2 | `rel_MF` Spearman–Brown from +0.8683, n=6 | +0.9753 | +0.9753459 | ✅ |
| 2.2 | model-free gap (yardstick − test) | +0.2319 | +0.2319011 | ✅ |
| 2.2 | gap ratio "three quarters" | 0.742 | 0.7419294 | ✅ |
| 2.2 | mean `d_mf_site` | +0.0479 | +0.0479098 | ✅ |
| 2.2 | mean abs `d_mf_site` | +0.0917 | +0.0917296 | ✅ |
| 2.2 | mean abs `d_mf_within` | +0.0136 | +0.0135805 | ✅ |
| 2.3 | unnormalised null (107) | +0.0772 | +0.0772401 (JSON +0.0772449; NOTE 4) | ✅ |
| 2.3 | mismatched pairing warned against | +0.1058 | +0.1057870 | ✅ |
| 2.4 | p2 primary (107) | +0.3687 | +0.3687082 | ✅ |
| 2.4 | p2 secondary, partial ρ (107) | +0.5024 | +0.5023535 | ✅ |
| 2.4 | mean ceiling shift (107) | +0.2027 | +0.2026843 | ✅ |
| 2.4 | markers deeper at T | 100 of 107 | 100 of 107 | ✅ |
| 2.4 | normalisation, mean (p2 order) | +0.0479 → −0.0059 | −0.0059130 | ✅ |
| 2.4 | normalisation, dispersion (p2 order) | +0.0917 → +0.0909 | +0.0908794 | ✅ |
| 2.5 | p3 primary, raw (106) | +0.3909061 | +0.3909061 | ✅ |
| 2.5 | p3 primary, disattenuated | +0.4066816 | +0.4066816 | ✅ |
| 2.5 | p3 point estimate above +0.40 | +0.0067 | +0.0066816 | ✅ |
| 2.5 | p3 CI width | 0.37 | 0.3672940 | ✅ |
| 2.5 | `rel_norm` Spearman–Brown from +0.7945, n=6 | +0.9587 | +0.9586820 | ✅ |
| 2.5 | normalised within-site null | −0.2159 | −0.2159004 | ✅ |
| 2.5 | construct gate, normalised | +0.6460 | +0.6459984 (JSON) | — |
| 2.5 | `AB_GGT1` usable draws / markers with six | 3 / 106 | 3 / 106 | ✅ |
| 2.5 | marker-draws | 1,926 | 1,926 | ✅ |
| 2.5 | mean / mean abs `d_norm_site`, p3 order | −0.0073 / +0.0905 | −0.0073420 / +0.0904663 | ⚠ (106 vs 107; MINOR 3) |
| 2.6 | within-site mean ceiling shift | +0.0158 | `p3_summary.json`; no `ceiling_S_D` in any table | — |
| 2.6 | 13× ratio of means | 13× | 12.867× | ✅ |
| 2.6 | ceiling shift mean / sd / common-mode | +0.2032 / +0.1497 / 0.648 | 106: 0.203222 / 0.149678 / 0.648312; 107: 0.202684 / 0.149074 / 0.648946 | ⚠ (MINOR 2) |
| 2.7 | across-site unnormalised ρ (106) | +0.7373 | +0.7373202 | ✅ |
| 2.7 | across-site normalised ρ (106) | +0.3909 | +0.3909061 | ✅ |
| 2.7 | within-site unnormalised ρ (106) | +0.0814 | +0.0814371 | ✅ |
| 2.7 | within-site normalised ρ (106) | −0.2159 | −0.2159004 | ✅ |
| 2.7 | the two changes | −0.3464 / −0.2973 | −0.3464141 / −0.2973375 | ✅ |
| 2.7 | difference of changes | −0.0491 | −0.0490766 | ✅ |
| 2.7 | bootstrap CI on that difference | [−0.2665, +0.1580] | [−0.2664763, +0.1579798] | ✅ |
| 2.7 | `t1`/`t2` identity max abs error | 2.2e-16 | 2.220446e-16 (p2-order quantity only) | ⚠ (MAJOR 4.1) |
| 2.7 | `t1` alone, across site | +0.7757 | +0.7757211 | ✅ (split-dependent; MAJOR 3) |
| 2.7 | `t1 + t2`, across site | +0.3920 | +0.3920447 | ✅ |
| 2.7 | `t1` alone, within site | +0.0733 | +0.0733103 | ✅ |
| 2.7 | `t1 + t2`, within site | −0.2159 | −0.2159004 (identity by construction) | ⚠ (MAJOR 4.2) |
| 2.7 | ρ(`t2`, transfer site shift) | −0.7001 | −0.7001385 | ✅ (non-identifying; MAJOR 1) |
| 2.7 | ρ(`t2`, ceiling shift) | −0.8013 | −0.8013049 | ✅ (sign forced 106/106; MAJOR 1) |
| 2.7 | ρ(`t2w`, transfer within-site shift) | −0.4817 | −0.4817241 | ✅ (identity residual; MAJOR 4) |
| abs | ρ² share of rank variance | 43–47% | 42.69% / 46.62% | ✅ |
| abs | ceiling-shift / site-shift correlations | +0.653 / +0.683 | +0.6533631 / +0.6827916 | ✅ |
| abs | "the same term, mean small within site" | +0.016 | mean(`t2w`) = **−0.0116** | ❌ (MINOR 1) |
| 2.9 | `p1_model_free_S.tsv` bytes / SHA-256 | 9,913 / `aae69b86…77d3c5` | identical | ✅ |
| 2.9 | `p1_summary.json` bytes / SHA-256 | 2,631 / `b8a5de81…95df1a` | identical | ✅ |
| 4.1 | transfer reliability from mean pairwise +0.8198 | +0.9647 | +0.9646597 | ✅ |
| 2.4 | ratio guard: smallest ceiling vs floor 0.10 | none below | 0.175747 | ✅ |
| new | alternative split (`c_T` denominator) | not reported | `t1` +0.7491, `t2` −0.5273, err 2.8e-16 | MAJOR 3 |
| new | Spearman / Pearson(`t1`, `t2`) | not reported | −0.8118 / −0.8219 | MAJOR 3 |
| new | var `t1` / var `t2` / var(`t1`+`t2`) | not reported | 0.0448 / 0.0318 / 0.0146 | MAJOR 3 |
| new | sign(`t2`) = −sign(ceiling shift) | not reported | 106 of 106 markers | MAJOR 1 |
| new | mean-`r_T` surrogate vs transfer shift | not reported | −0.6293 (vs `t2`'s −0.7001) | MAJOR 1 |
| new | max abs(`t1`+`t2` − p3's `d_norm_site`) | implied negligible | 0.0220 (18% of its sd) | MAJOR 4 |
| new | max abs(`t1`+`t2` − p2's `d_norm_site`) | — | 4.83e-7 (TSV print width) | MAJOR 4 |
| new | mixed-order `t2` across site (contamination test) | — | −0.7014 vs clean −0.7001 | NOTE 3 |
| new | partial ρ(`d_norm_site`, transfer \| ceiling shift) | not reported | +0.2727 | — |

**Totals: 46 statistics reproduce as stated; 4 reproduce only on a different marker set or for a
different quantity than the draft attaches them to (MINOR 1 excepted, these are labelling faults);
1 fails to reproduce as stated (the abstract's +0.016 for the within-site term's mean); 5 are not
recomputable from the frozen per-marker tables and were taken from the summary JSONs or are
companion-study values (p1/p3 CIs, both construct gates, the within-site mean ceiling shift, and
every companion number: +0.3126/+0.313, 2.9×, ρ = 0.82, 2.2×, ~122 shared targets).** No frozen
output was regenerated at any point; the one non-reproducing statistic is reported as the finding.
