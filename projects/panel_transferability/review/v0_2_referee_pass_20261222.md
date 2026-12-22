# Hostile referee pass on draft v0.2 — 22 December 2026

Written against `manuscript/draft_v0.2.md` at repository head `78fda90`, by a referee with no
prior involvement. The previous pass (`review/v0_1_referee_pass_20261222.md`) found that the
depth attribution did not survive its own control; v0.2 has acted on all four of its findings.
This pass does **not** repeat them. It takes the four fixes as given and attacks the thing v0.2
added in response — **§2.7** — plus the headline, the disattenuation, and a fresh set of quoted
statistics chosen to be ones the previous pass did not verify.

Nothing in `results/` was modified, re-hashed or recomputed. No existing document in `review/`,
no verdict, no pre-registration and no manuscript file was edited. All recomputation was done
in-container on CPU from the frozen per-marker tables.

**Summary.** The arithmetic of §2.7 is exact — every one of its numbers reproduces to seven
decimals. Its **inference is not**, and it is now load-bearing: §2.7's own stated mechanism is
contradicted by the frozen tables, its quantitative benchmark ("~13×") does not follow from the
depth account, and its conclusion of contrast-independence is an artefact of choosing an additive
scale. §2.2 (the headline) survived everything I threw at it, including the disattenuation.

---

## Verification: statistics recomputed independently from the frozen tables

The previous pass verified 13 statistics from the per-marker tables and listed them. The rows
below are deliberately **different ones**, except where a §2.7 value had to be re-derived to
attack it. All reproduce.

| # | claim (section) | draft | recomputed |
|---|---|---|---|
| 1 | p2 secondary, partial ρ (§2.4) | +0.5024 | +0.5023535 |
| 2 | Spearman(ceiling shift, `d_mf_site`) (§2.4 identity check) | +0.653 | +0.6533631 |
| 3 | Spearman(ceiling shift, `d_site_totalvi`) (§1, §2.4) | +0.683 | +0.6827916 |
| 4 | p1 `rho_corrected` = `rho_raw`/√(rel·rel) (§2.2) | +0.7464 | +0.7463651 |
| 5 | p1 Spearman–Brown from mean pairwise +0.8683, n=6 (§2.2) | +0.9753 | +0.9753459 |
| 6 | p3 `rho_corrected` arithmetic, rel on the 106-marker set (§2.5) | +0.4067 | +0.4066816 |
| 7 | p3 Spearman–Brown from mean pairwise +0.7945, n=6 (§2.5) | +0.9587 | +0.9586820 |
| 8 | model-free gap = yardstick − test (§2.2) | +0.2319 | +0.2319011 |
| 9 | 13× ratio of **mean** ceiling shifts (§2.6) | 13× | 12.87× |
| 10 | width of the p3 corrected interval (§2.8, §5.2) | 0.37 | 0.3673 |
| 11 | p3 point estimate above the +0.40 bound (§2.5) | +0.0067 | +0.00668 |
| 12 | marker-draws, 107 × 6 × 3 (§2.5, §5.6) | 1,926 | 1,926 |
| 13 | `AB_GGT1` usable draws (§2.5, §5.6) | 3 | 3 |
| 14 | markers with all six draws (§2.5) | 106 | 106 |
| 15 | mean `d_norm_site`, p3 pooling order (abstract) | −0.007 | −0.0073420 |
| 16 | mean abs `d_norm_site`, p3 pooling order (abstract) | +0.090 | +0.0904663 |
| 17 | mismatched pairing warned against in §2.3 | +0.1058 | +0.1057870 |
| 18 | p2 ratio guard: smallest ceiling in either set vs floor 0.10 (§2.4) | none below | 0.1757 |
| 19 | `p1_model_free_S.tsv` bytes / SHA-256 (§2.9) | 9,913 / `aae69b86…77d3c5` | 9,913 / `aae69b86…77d3c5` |
| 20 | `p1_summary.json` bytes / SHA-256 (§2.9) | 2,631 / `b8a5de81…95df1a` | 2,631 / `b8a5de81…95df1a` |
| 21 | §2.7 across-site unnormalised ρ, 106 markers | +0.7373 | +0.7373202 |
| 22 | §2.7 across-site normalised ρ | +0.3909 | +0.3909061 |
| 23 | §2.7 within-site unnormalised ρ | +0.0814 | +0.0814371 |
| 24 | §2.7 within-site normalised ρ | −0.2159 | −0.2159004 |
| 25 | §2.7 difference of the two changes | −0.0491 | −0.0490766 |
| 26 | §2.7 bootstrap CI on that difference | [−0.2665, +0.1580] | [−0.2665, +0.1580] |
| 27 | §2.7 ratio of the two drops | 1.17× | 1.165× |
| 28 | internal identities (`d_mf_site` = `r_mf_T` − `r_mf_S_B`, `n_mf` = `r`/ceiling, `d_norm_site` = `n_mf_T` − `n_mf_S_B`) | — | agree to the TSV's `%+.6f` width (≤1e-6) |
| 29 | ρ² share of rank variance (abstract, §1, §3.1.2) | 40–47% | **42.7–46.6%** |

Row 29 is the only discrepancy, it is in the paper's favour (it understates its own number), and
it is listed under MINOR below. The §2.7 bootstrap CI (row 26) reproduces identically under both
`rng.integers` and `rng.choice` resampling, so the difference in idiom between
`manuscript/figures/make_figures.py` and `steps/p4_operator_diagnostic_recheck.py` is immaterial.

---

## Finding 1 (MAJOR) — §2.7's stated mechanism is refuted by the frozen tables, and it is the only thing holding up "contrast-independent operator"

**The claim it breaks.** §2.7, "What follows": *"`d_norm` divides each set's `r` by that set's
ceiling, and the ceiling varies **across markers** far more than it **shifts across sites**.
Dividing by it therefore re-weights the per-marker ranking in both contrasts, while the
across-site shift in the ceiling — the only quantity that carries depth information … —
contributes comparatively little. A large, roughly contrast-independent downward shift is the
signature of the operator, not of removing a site-specific component."* This paragraph is what
licenses the abstract's *"the signature of the ratio operator itself"*, §5.8, §3.1.3's refusal to
offer a figure, and §2.5/§3.2/§5.5's "candidate account" of the negative null. It is false.

**The recomputation that breaks it.** The operator decomposes exactly:

    d_norm_site = r_T/c_T − r_B/c_B = (r_T − r_B)/c_B  +  r_T·(1/c_T − 1/c_B)
                                    =      t1          +        t2

`t1` is *precisely* the effect §2.7 names — the raw shift re-weighted by one common per-marker
ceiling, with no ceiling **shift** entering anywhere. `t2` is the between-set ceiling-difference
term, i.e. the term §2.7 says "contributes comparatively little". Computed on p3's 106 markers
from `results/p1_model_free_S.tsv` and `results/p2_depth.tsv`:

| vector | ρ with `d_site_totalvi` | sd |
|---|---|---|
| raw `d_mf_site` | **+0.7373** | 0.1027 |
| `t1` alone — the named re-weighting, no ceiling shift | **+0.7757** | 0.2117 |
| `t2` alone — the ceiling-difference term | **−0.7001** | 0.1783 |
| `t1 + t2` = `d_norm_site` | **+0.3920** (p3's own pooling order: +0.3909) | 0.1207 |

The re-weighting the paper blames **raises** the across-site correlation, by +0.038. The entire
fall from +0.737 to +0.391 is produced by `t2`, the ceiling-difference term — which correlates
with the ceiling shift at ρ = **−0.8013** and with the transfer shift at ρ = **−0.7001**. The same
holds in the within-site contrast: dividing the raw within-site shift by a single common ceiling
(`d_mf_within`/`ceiling_S_B`) moves its correlation with `d_within_site_totalvi` from +0.0814 to
**+0.0733** — a change of **−0.008**, not −0.297. The residual (p3's `d_norm_within` minus that
re-weighted term) correlates with the transfer within-site shift at **−0.4817**.

**What follows, and it is not what §2.7 says.** In *both* contrasts the fall is produced by the
between-set difference in the estimated ceilings, and in neither contrast by the cross-marker
re-weighting. So the operator is **not** contrast-independent in the sense §2.7 asserts: it has
no appreciable effect except through the ceiling difference, and the ceiling difference is a
different object in the two contrasts — across sites it is the depth shift §2.6 is about, within
site it is donor-level ceiling variation plus split-half estimation error. What §2.7 has actually
discovered is that **the ceiling-difference term is not specific to sites** — a real and reportable
problem — not that the fall is "the signature of the ratio operator itself". The sentence as
written attributes the effect to a mechanism that provably does not produce it, and a referee who
runs the two-line decomposition above will find that in ten minutes.

There is a second, worse consequence. Because `t2` is *negatively* correlated with the transfer
shift at −0.70, normalisation does not merely remove a depth component; it **over-corrects**,
inserting a term that pushes the correlation past what depth removal alone would do. That is a
sharper and better-supported version of §2.7's own bullet "the exclusion gets stronger" — it
replaces an assertion with a mechanism — but it is a different argument from the one in the draft.

**Cheapest honest fix.** Replace §2.7's "What follows" paragraph with the `t1`/`t2` decomposition
and the four numbers in the table above (all recomputable from the frozen tables; no new run, no
new estimator, no new pre-registration). State the correct conclusion: the operator acts only
through the between-set ceiling difference; that difference is not site-specific; and because the
inserted term is negatively associated with the transfer shift, the normalised primary is a lower
bound. Then say plainly that this is a limitation on the operator, not a measurement of depth.
Retitle §2.7 accordingly — "Ceiling normalisation acts through the ceiling *difference*, and the
within-site ceiling difference is not negligible" is accurate; the current title asserts the thing
that fails.

---

## Finding 2 (MAJOR) — the "~13×" benchmark §2.7 tests against is not a prediction of the depth account, and the test is underpowered in the direction that matters

**The claim it breaks.** §2.7: *"The interval contains zero and the ratio of the two drops is
**1.17×**, against the ~13× the depth account predicts"*; *"The prediction fails"*; and the
abstract's *"although the ceiling shift that carries the depth information is 13× larger across
sites than within"*.

**Why it breaks.** Three separate problems, each sufficient.

1. **13× is a ratio of means, and a per-marker Spearman cannot see a mean.** §2.6's 13× is
   mean(ceiling_T − ceiling_S_B) = +0.2027 against mean(ceiling_S_D − ceiling_S_B) = +0.0158. A
   rank correlation across markers responds to **per-marker variation**, not to a panel-level
   offset. Recomputed from `p2_depth.tsv`: the across-site ceiling shift has sd **0.1491** against
   mean 0.2027, i.e. mean²/(mean² + var) = **0.649** — roughly two thirds of its mean square is
   common mode, which re-orders no marker at all. The within-site shift's dispersion is not in
   any frozen table, but it is tightly bounded by its own reported descriptives: mean +0.0158 with
   **70 of 107** markers positive implies (normal approximation, which reproduces the across-site
   sd to within 10%: 0.134 predicted against 0.149 actual) sd ≈ **0.040**. The ratio of the
   rank-relevant quantities is therefore ≈ **3.75×**, not 13×. §2.7's benchmark is inflated by a
   factor of about 3.4 before any inference is made.
2. **Even 3.75× is not a prediction about a correlation.** Nothing in the paper maps a ceiling-shift
   magnitude onto a fall in a Spearman. The step from "the ceiling shift is k× larger" to "the
   correlation should fall k× further" is asserted, never derived, and is false for any plausible
   model — a fall of 13 × 0.297 = 3.86 is not available to a quantity bounded in [−1, +1]. Direct
   evidence that the mapping is not even monotone in the way assumed: removing **only** the
   common-mode part of the across-site ceiling shift (dividing `r_T` by `c_T` − 0.2027, leaving
   every marker's shift in place) gives ρ = **+0.5030**, i.e. about half the fall comes from the
   panel offset that carries no rank information at all.
3. **The point estimate goes the way the depth account predicts, and the interval cannot exclude a
   substantial depth effect.** The across-site contrast falls **further** than the within-site one
   (−0.3464 against −0.2973); the difference is −0.0491 with CI [−0.2665, +0.1580]. That is the
   predicted sign. What the interval rules out is only the inflated 13× benchmark (which would put
   the difference at −0.320, just outside the lower bound). It is entirely compatible with the
   across-site contrast falling up to 0.27 further than the within-site one — which, on a fall of
   0.346, would make depth most of the story. §2.7 reports "The prediction fails" where the data
   say "this comparison has no power to decide".

**Consequence.** v0.2's **withdrawal** of the depth attribution is still the right call — a fall
that is partly operator and partly depth, in unknown proportion, is not a depth measurement. But
§2.7 does not establish what it says it establishes, and the paper has traded a positive claim it
could not support ("depth is a large part") for a second positive claim it also cannot support
("the fall is the operator, not depth"). The defensible statement is the negative one: *the fall
of the correlation under normalisation does not measure the depth component in either direction,
because the operator's own effect on a contrast with little depth to remove is of the same order
as the effect on the contrast of interest, and this panel cannot separate them.*

**Cheapest honest fix.** Delete "against the ~13× the depth account predicts" and "The prediction
fails". Report the diagnostic as what it is: an underpowered calibration attempt whose point
estimate is in the predicted direction and whose interval admits anything from no depth effect to
most of the fall. Replace §2.6's "13× larger" framing wherever it is used as a *prediction* with
the mean-and-dispersion pair, stating explicitly that the mean is common mode and invisible to a
rank statistic. Keep "13×" where it is used descriptively in §2.6 — it is correct there.

---

## Finding 3 (MODERATE) — the paper carries two mutually incompatible models of the operator, and the "candidate account" of the negative null is impossible under either

**The claim it breaks.** §2.5, §3.2 bullet 5 and §5.5 all now rest on §2.7's offer of a candidate
account for the −0.2159 within-site null: *"the same contrast-independent downward shift the
operator applies to the primary, landing a near-zero contrast below zero — which is consistent
with the magnitudes"*.

**Why it breaks.** "Consistent with the magnitudes" holds on an **additive** scale and nowhere
else, and the paper never says it has chosen one. On the multiplicative scale the two contrasts
are nothing alike: the across-site correlation is multiplied by 0.391/0.737 = **+0.530**, the
within-site one by −0.216/0.081 = **−2.651**. The additive reading is also incompatible with the
paper's other use of §2.7. §2.7's third bullet — "the residual association normalisation leaves
**understates** what would survive genuine depth removal" — is an *attenuation* argument, i.e. a
multiplicative one. A single operator cannot be both a contrast-independent additive shift and an
attenuation; the draft invokes whichever is convenient two bullets apart.

More decisively, the additive account is not available at all, because **no noise-injection
reading of the operator can reach −0.2159**. Simulating the paper's own stated mechanism —
independent noise added to `d_mf_within`, which is what a re-weighting by a noisy per-marker
denominator does — gives, over 200 replicates per level, on the 106 markers:

| injected noise sd (× sd of `d_mf_within`) | mean ρ | 2.5–97.5% |
|---|---|---|
| 0.5 | +0.0927 | [+0.002, +0.190] |
| 1 | +0.0840 | [−0.078, +0.215] |
| 2 | +0.0642 | [−0.106, +0.255] |
| 4 | +0.0382 | [−0.189, +0.248] |
| 8 | +0.0135 | [−0.179, +0.177] |

Noise attenuates the null **toward** zero and essentially never reaches −0.216 even at eight times
the signal's own dispersion. The negative null therefore requires a *systematic* negative
pathway, not a shift and not noise — and Finding 1 identifies one: the within-site
ceiling-difference term, which correlates with the transfer within-site shift at **−0.4817**.

**Cheapest honest fix.** Withdraw the candidate account as stated and replace it with the one the
tables support: the within-site normalised null is driven by the within-site ceiling-difference
term, which is a systematic, not a noise, pathway, and which is estimable only from the per-draw
ceilings. Restore §5.5 to v0.1's honest "unexplained" if the authors do not want to assert the
replacement; the replacement is testable on the existing per-draw table and is a better
limitation. Either way, remove whichever of the additive/attenuation framings is not kept, so the
paper holds one model of the operator rather than two.

---

## Finding 4 (MODERATE) — §2.6's conclusion overstates what a 13× ratio of means can support, and §2.7 is the evidence against it

§2.6 concludes: *"Whatever the ceiling is tracking is a property of where the blood was collected
and processed, **not** of which donors happened to be drawn."* The evidence is a ratio of means,
with 70 of 107 within-site markers nonetheless shifted in the same direction and an implied
per-marker dispersion of ≈0.040 (Finding 2). §2.7 then shows that whatever the within-site ceiling
difference is, it is large enough to move a rank correlation by 0.30 and to flip its sign. Those
two sections contradict each other, and the paper does not notice: §2.7 is read as being about the
*operator* when it is, on the decomposition above, about the **within-site ceiling difference**
being far from negligible.

**Fix.** One sentence in §2.6: the ceiling difference is predominantly, not exclusively, a site
property; its within-site component is small in mean and not small per marker, and §2.7 quantifies
the consequence. Drop "not of which donors happened to be drawn" or weaken it to "only in small
part of which donors happened to be drawn".

---

## Finding 5 (MODERATE) — every interval in the paper is conditional on one site pair, and the reproducibility statistics are not evidence against that

The six draws are disjoint in donors but drawn from the **same two donor pools**. The site contrast
therefore has exactly one realisation, and the across-draw reliabilities (+0.9753, +0.9587,
+0.9647) measure reproducibility under **donor resampling within the same two sites** — they
cannot, by construction, speak to the site effect, which is held fixed in all six. The bootstrap
is over markers and adds no site-pair component either. §5.1 states the one-site-pair limitation,
which is why this is MODERATE and not MAJOR, but three places invite a stronger reading than the
design carries: §2.8's "that width is set by the 107 markers, not by the estimator"; §2.5's "the
instrument is not the bottleneck"; and §1.2.5's byte-identical reproduction, which is a determinism
claim (same inputs, same seeds, same code) presented adjacent to the reliability claims in a way
that reads as replication. Byte-identity is worth stating and is better than the field's norm; it
is zero evidence about sampling variability, and the draft should say so in the same breath.

**Fix.** Add to §5.1, in one sentence: the quoted intervals are conditional on this site pair, and
no quantity in this paper has a degree of freedom over sites; and mark §2.9 explicitly as
determinism rather than replication.

---

## Finding 6 (MINOR) — six things that will cost goodwill

1. **Figure 3's provenance is misattributed.** The FIGURES note and `make_figures.py`'s own
   docstring/comment say the within-site ceiling bar (+0.0158) is "from the p2 verdict". It cannot
   be: `review/p2_verdict_20261216.md` states twice that no `ceiling_S_D` exists and that
   `d_norm_within` cannot be formed. The value is `p3_summary.json`'s
   `mean_ceiling_shift_S_D_minus_S_B` and appears in `review/p3_verdict_20261216.md`. In a paper
   whose selling point is traceability, a mis-cited figure value is expensive. Change both to p3.
2. **"40–47% of the rank variance"** (abstract, §1, §3.1.2). ρ² of +0.6533631 is **42.7%**, not
   40%. The paper understates itself; fix to 43–47%.
3. **"107 shared markers give an interval 0.37 wide"** (abstract, §2.8, §5.2). That interval is
   p3's, computed on **106** markers after the ratio guard. §5.6 says so three pages later. Say
   "107-marker panel, 106 after the ratio guard".
4. **The abstract mixes pooling orders.** "+0.048 → −0.007" and "+0.092 → +0.090" pair p2-order
   raw means (+0.0479, +0.0917) with p3-order normalised means (−0.0073, +0.0905). §2.4 does it
   correctly within one order (+0.0479 → −0.0059, +0.0917 → +0.0909). Use one order in the
   abstract or quote both.
5. **"The fall from +0.724 to +0.391"** (abstract, §2.7 bullet 2, §3.1.3) compares a 107-marker
   value with a 106-marker one. §2.7's table does this correctly with +0.7373; the prose should
   use the same number it just defended.
6. **"Recomputed independently … by a second script"** (status line). `steps/p4_operator_diagnostic_recheck.py`
   reads the same frozen files with the same method, the same seed and the same formulas, by the
   same hand. It is a transcription check — a good one, and it passes — not an independent
   recomputation. Also, the "seven quantities" it reproduces exclude the bootstrap CI; I verified
   the CI separately and it is identical, so just say "re-derived by a second script; the CI
   reproduces under both resampling idioms".

(For the record and not as a finding: §5.9 and the status line say a transcript-side ceiling
"would need its own pre-registration", while `review/p4_prereg_transcript_ceiling_20261222.md`
already exists in this repository with today's date. The draft is simply out of date by a few
hours; one word — "has" — fixes it.)

---

## What I tried to break and could not

- **§2.7's arithmetic.** All seven quantities, the difference of changes and the bootstrap CI
  reproduce exactly (rows 21–27). The CI is invariant to the `integers`/`choice` idiom difference
  between the two scripts that compute it. The finding against §2.7 is entirely one of inference;
  not one digit of it is wrong.
- **The disattenuation, which I expected to be the soft spot.** It is not. `rel_transfer` = +0.9647
  is **not** a reliability "carried over from a different study" in any sense that matters: p1's
  script recomputes it in-run from the companion study's frozen per-draw shift table by the
  identical procedure it uses for `rel_MF` (mean pairwise Spearman over the 15 draw pairs, then
  Spearman–Brown over six draws) and aborts the run if it misses the frozen value by more than
  1e-3; the log records +0.8198/+0.9647. Both reliabilities are therefore the across-draw
  reliability of the *same kind of object* — a per-marker shift vector over the same six draws —
  so √(product) is the right denominator and the two quantities are commensurable. p3 goes further
  and recomputes the transfer-side reliability on its own 106-marker subset (+0.9637) rather than
  reusing the 107-marker value. Two real but small caveats, neither worth a finding: the classical
  attenuation formula is a Pearson result applied here to rank reliabilities, and the two
  estimators read the same donors, so their draw-level errors are not independent — which would
  make the correction slightly too generous. Both corrections are tiny (+0.022 and +0.016) and no
  verdict turns on either; p1 clears +0.40 undisattenuated.
- **§2.2, the headline.** I could not touch it. It uses raw shifts, no ratio, no ceiling, and none
  of Findings 1–3 reaches it. The construct gate, stability gate, both secondaries and the
  within-site null all reproduce. The one structural criticism available — that bootstrapping over
  markers while pooling over draws measures only marker-sampling uncertainty conditional on six
  draws from one site pair — is real, is Finding 5, and is a limitation on *generalisation*, not on
  the internal claim. The six draws being "drawn from the same two sites" does not bias the primary:
  it is precisely the site contrast that is being measured, and holding it fixed is the design, not
  a confound.
- **The ratio guard and `AB_GGT1`.** The guard's floor of 0.10 is never approached — the smallest
  ceiling anywhere in either set is 0.1757 — so the p2 primary genuinely runs on the whole panel
  rather than a subpanel, and p3's single dropped marker is the one p1 had already logged by name
  with the stated 3-of-6 usable draws.
- **The pooling-order disclosure.** p2's +0.36870824271635416 is reproduced to the last digit by
  p3's independent script from a different file; the +0.022 order effect is reported rather than
  absorbed. This is better than the field's norm and I could not find a thumb on it.
- **Every per-marker identity in the frozen tables** (row 28): the shifts, the ratios and the
  normalised shifts are internally consistent to the TSV's printed width.
- **The byte-identical reproduction (§2.9).** Both files on disk today match the quoted sizes and
  SHA-256 prefixes. It is a determinism claim, not a replication claim (Finding 5), but it is true.
- **A hunt for a silently dropped marker, a shopped seed or an unreported look.** There is none.
  Seed 20261216 is used everywhere, the one void read (p1 v4) is kept in the history with its
  defect named, both amendments declare what was in view, and p2's verdict is untouched by p3 as
  pre-registered. The paper's process discipline is the best thing about it and I found no crack
  in it.

---

## Verdict on the draft

**v0.2 cannot go out as it stands, and the blocking item is §2.7.** The error is of the same kind
as the one the last pass found and in the same place: arithmetic that is exact, an inference that
the numbers do not carry, loaded onto the abstract. §2.7 names a mechanism — cross-marker
re-weighting by the ceiling — which, when isolated on the frozen tables, *raises* the across-site
correlation by +0.038 and moves the within-site null by −0.008; the entire fall in both contrasts
is produced by the between-set ceiling **difference**, the term §2.7 dismisses. On top of that the
"~13×" benchmark the diagnostic is declared to fail is a ratio of means where only dispersion can
matter (≈3.75×), two thirds of the across-site ceiling shift is rank-invisible common mode, and the
difference of the two falls (−0.049, CI [−0.267, +0.158]) has its point estimate in the direction
the depth account predicts and an interval wide enough to contain most of the fall. The fixes are
cheap, require no new run and no new pre-registration, and leave the paper *stronger*: the correct
decomposition supplies a mechanism for the over-correction (the inserted term correlates with the
transfer shift at −0.70) and therefore turns §2.7's asserted "the exclusion gets stronger" into a
demonstrated one, and it supplies a real candidate for the negative within-site null in place of
one that no noise model can produce. §2.2 — the headline, the title's first clause, and the claim
the paper actually lives on — survives this pass intact, as does the twice-repeated exclusion of
the strong depth hypothesis, which is decided by where an interval sits and not by any of the
above. Fix §2.7 and Findings 2–4, add the two sentences of Finding 5, clear the six MINOR items,
and v0.3 is submittable.
