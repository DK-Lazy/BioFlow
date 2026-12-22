# Hostile referee pass on draft v0.1 — 22 December 2026

Written against `manuscript/draft_v0.1.md` at repository head `4fb13ce`, six days after the draft
was committed. The previous session verified 32 quoted statistics against the frozen summaries.
This pass deliberately does **not** repeat that. It does two things that pass did not: an
independent recomputation of the descriptive claims from the frozen per-marker tables, and an
adversarial read aimed at the weakest joint in the argument.

Nothing in `results/` was modified. No frozen output was re-hashed.

## Verification: independent recomputation from the frozen tables

Recomputed in-container from `results/p1_model_free_S.tsv`, `p2_depth.tsv`, `p3_normalised.tsv`
with no reference to the summary JSONs except where noted. All reproduce:

| claim | draft | recomputed |
|---|---|---|
| p1 primary, raw | +0.7240 | +0.7239660 |
| p2 primary | +0.3687 | +0.3687082 |
| p3 primary, raw (106 markers) | +0.3909 | +0.3909061 |
| p3 normalised within-site null | −0.2159 | −0.2159004 |
| p1 unnormalised null | +0.0772 | +0.0772401 |
| mean `d_mf_site` | +0.0479 | +0.0479 |
| mean abs `d_mf_site` | +0.0917 | +0.0917 |
| mean abs `d_mf_within` | +0.0136 | +0.0136 |
| mean ceiling shift | +0.2027 | +0.2027 |
| markers deeper at other site | 100 of 107 | 100 of 107 |
| normalisation: mean → | −0.0059 | −0.0059 |
| normalisation: dispersion → | +0.0909 | +0.0909 |
| p3 markers in primary | 106 | 106 |

One apparent discrepancy resolved in the draft's favour: pairing `d_mf_within` against
`d_site_totalvi` gives +0.1058, not the +0.0772 of §2.3. The draft's figure is correct — the null
pairs the within-site model-free shift against the **within-site** transfer shift
(`d_within_site_totalvi`), which lives in p3's table, not p1's. The draft is right; a referee
recomputing from p1 alone will hit this and should be spared it (see Finding 4).

`secondary.gap_model_free` +0.2319 and `gap_totalvi_frozen` +0.3126 are yardstick − test, not a
mean absolute shift; the ratio is 0.742, so "three quarters" in §2.2 and §3.1.1 is accurate.

---

## Finding 1 (MAJOR) — the drop attributed to depth normalisation is reproduced, nearly in full, in a contrast that has almost no depth to remove

This is the blocking finding.

The paper's §2.6 establishes that the per-marker ceiling shift is **13× larger across sites than
within** (+0.2027 against +0.0158). If ceiling normalisation works by removing a site-specific
depth component, then normalising should move the **across-site** correlation substantially and
the **within-site** null hardly at all. That prediction is the paper's own, and it is testable on
the frozen tables. It fails:

| contrast | unnormalised ρ | normalised ρ | change |
|---|---|---|---|
| across-site (the primary) | +0.7373 | +0.3909 | **−0.3464** |
| within-site (the null) | +0.0814 | −0.2159 | **−0.2973** |

(both on the 106 markers of p3's primary, so the two rows are directly comparable)

The two changes differ by **−0.0491**, bootstrap over markers, 10,000 resamples, seed 20261216,
95% CI **[−0.2665, +0.1580]**. The interval contains zero comfortably, and the ratio of the two
drops is **1.17×**, not the ~13× the depth account predicts.

**What follows.** Normalisation applies a large, roughly contrast-independent downward shift to
the correlation. That is the signature of the operator itself, not of removing a site-specific
component. The mechanism is available in the paper's own method: `d_norm` divides each set's `r`
by that set's ceiling, and the ceiling **varies across markers** far more than it **shifts across
sites**. Dividing by it therefore re-weights the per-marker ranking in *both* contrasts, which is
what the table above shows, while the across-site shift in the ceiling — the quantity §2.6 is
about, and the only quantity that carries depth information — contributes comparatively little.

**Consequences, in order of severity.**

1. §2.4's "**depth is a large part of the site re-ranking**", repeated in the abstract and in
   §3.1.3, is **not established by these data**. The fall from +0.724 to +0.391 was read as the
   depth component being removed. An equal-sized fall occurs where there is 13× less depth to
   remove, so the fall does not license that reading.
2. §2.5 and §5.5 report the negative null as **unexplained**. It now has a candidate explanation
   that the paper can test: it is the same operator-induced shift, applied to a contrast whose
   true value is near zero, which lands it below zero. This is a better position than
   "unexplained", and it is reachable without new data.
3. What **survives untouched**: p1. The §2.2 primary is computed on raw, unnormalised shifts and
   involves no ratio. The headline — the re-ranking is in the query cells — does not depend on
   the normalisation operator and is not weakened by this finding.
4. What becomes **stronger**, not weaker: the exclusion of the strong depth hypothesis. If
   normalisation is partly an artefact, then the residual association it leaves (+0.407) is if
   anything an *under*-statement of what survives genuine depth removal. "Not entirely capture
   depth" is safe; "depth is a large part" is the claim at risk.

**Required before v0.2.** Either (a) add this comparison as a pre-registered-after-the-fact
diagnostic, state it as a limitation on what the normalised primary can mean, and rewrite §2.4's
descriptive paragraph and the abstract's "depth is a large part" sentence; or (b) calibrate the
operator — recompute the normalised primary after subtracting the operator's own effect as
estimated from the within-site contrast — which is a new analysis and a new pre-registration, and
which p3's single-run rule may forbid on this panel. (a) is honest and cheap; (b) is a different
paper. **Do not leave v0.1's wording standing while this is unresolved.**

I note in the paper's favour that every number needed to find this was already in the frozen
tables and in the draft. Nothing was hidden. The pre-registrations treated the normalised null as
a *gate* — "is it above +0.30? no, so there is no shared donor-swap artefact" — which it passes.
Reading it instead as a *calibration of the operator* is the move nobody made.

---

## Finding 2 (MAJOR) — the depth decomposition is one-sided: transcript-side depth is never measured

`r_MF` is a Spearman between `log1p(cognate transcript counts)` and `log1p(ADT counts)`. It has
two count channels. The ceiling of §4.3 is a split-half of **the ADT counts only**. A grep of the
whole project finds no transcript-side ceiling, no RNA-side depth statistic, and no mention of
one in any pre-registration, verdict or draft.

So if a cognate transcript is captured at a different depth at the two sites — different library
chemistry, different sequencing saturation, different ambient load — `r_MF` moves for that marker
for a reason that is technical, site-specific, and **not removed by dividing by the ADT ceiling**.
The same applies to totalVI, which also reads those transcripts.

The **title** is exact: "not reducible to antibody capture depth". The **abstract** and §3.1.2 are
not: §3.1.2 calls it "the strong technical explanation — the one every referee reaches for first".
It is one of two, and only one was tested.

**Fix.** Cheapest is scope: say plainly that depth here means ADT depth, and add a limitation that
transcript-side capture depth is an untested technical pathway shared by both estimators. Better,
and within reach of the existing machinery: compute the same split-half ceiling on the cognate
transcript counts per marker per set — identical code path, same frozen draws, CPU — and report
whether its site shift behaves like the ADT ceiling's. That is a real experiment and needs its own
pre-registration.

---

## Finding 3 (MODERATE) — p1's null cannot fire for the alternative that actually threatens p1

§2.3's within-site null rules out a *generic donor-swap* artefact shared by the two estimators.
The live alternative to "the re-ranking is in the query cells" is narrower and site-specific: both
estimators read the **same transcripts**, so any site-level change in how well those transcripts
are measured degrades both for the same markers, producing agreement between them without the
ordering being a property of the donors' biology.

A within-site contrast cannot test this, because within a site there is no site-level technical
change to create the effect. The null is therefore well chosen for the artefact it was designed
against and structurally blind to this one.

§3.2 already refuses a biological reading, and §3.2's fourth bullet comes close to this point. But
§3.1.1's "the query donors genuinely differ in which proteins their RNA predicts" will be read as
biology, and this pathway is a complete alternative account of p1 that is nowhere stated as such.

**Fix.** State it in §3.2 and §5 as the principal surviving alternative, in one paragraph, naming
it: shared transcript-channel technical variation. It costs the paper nothing — p1's claim as
written in the title ("in the query cells", not "in the donors' biology") survives it intact —
and a referee who finds it unprompted will treat its absence as the authors not having seen it.

---

## Finding 4 (MINOR) — three things that will cost goodwill

1. **The null pairing is not recoverable from p1's table alone.** §2.3 quotes +0.0772; p1's TSV
   does not carry `d_within_site_totalvi`, so a referee recomputing from the named file gets
   +0.1058 and concludes the paper is wrong. Name the file and column in §2.3.
2. **"Is not reducible to"** in the title asserts more than two `inconclusive` verdicts support,
   and after Finding 1, more than the data support. "Is not explained by antibody capture depth
   alone" is accurate and barely longer.
3. **§2.4's descriptive paragraph** is flagged "not to be quoted as a verdict" and is then quoted
   in the abstract ("The average gain was depth; the re-ranking is what is left"). Either the
   descriptive half can carry a headline sentence or it cannot.

---

## What I tried to break and could not

- **The 32-statistic verification.** Re-derived 13 of them from the per-marker tables rather than
  the summaries. All exact.
- **p1's disattenuation.** The correction is +0.0224 on a raw +0.7240; the verdict does not depend
  on it. Even undisattenuated the CI clears +0.40.
- **The `AB_GGT1` handling.** Dropped by name in p3 (3 usable draws against 4 required), retained
  in p1 through a `nanmean`. Both are logged. Removing it from p1 by hand does not move the
  primary materially.
- **The pooling-order disclosure in §2.5.** Both orders are reported and the difference (+0.022)
  is stated rather than absorbed. This is better practice than the field's norm.
- **The byte-identical reproduction in §2.8.** The two SHA-256 values in the draft match the
  frozen files on disk today.

## Verdict on the draft

The headline result (p1) is sound and well defended. The depth half of the paper has a load-
bearing error of interpretation, not of arithmetic: every number is right and the reading of the
normalised primary is not supported. **v0.1 must not go out with §2.4's and the abstract's "depth
is a large part" wording.** Finding 1 is cheap to fix honestly and makes the paper harder to
attack, because the surviving claim — the strong depth hypothesis is excluded — is the one the
data actually carry.
