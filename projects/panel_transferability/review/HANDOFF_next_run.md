# HANDOFF — written 2026-12-16 ~08:1x UTC

## State in one line
**Nothing is running.** Paper 1 archived. Paper 2 (`panel_transferability`) has three experiments
run, judged and frozen, and now has a **first full draft**: `manuscript/draft_v0.1.md`. The next
run's natural job is the hostile referee pass + figures, exactly as paper 1's v0.3 → v0.4.

## What this run did
Took option (1) from the previous handoff — start drafting — because no veto came back and the
standing instruction is to produce papers rather than polish experiments. Wrote
`manuscript/draft_v0.1.md` (476 lines: abstract, intro + related work, 8 results subsections,
discussion, condensed methods, 8 limitations, provenance table, references note) and copied paper
1's DOI-verified `references.bib` across unchanged. **No new experiment, no Kaggle, no GPU quota,
no network data.**

**Verification done before committing:** a script read the three frozen `*_summary.json` files and
compared **32 quoted statistics** against them to the printed precision — all 32 match. The two
frozen p1 file sizes and SHA-256s quoted in §2.8 were re-checked with `stat` and `sha256sum` and
match the draft. One phrase was corrected during that pass ("a thousandth above +0.40" → "+0.0067
above"). No frozen output was edited and nothing was re-hashed.

## What the draft commits to, and what it deliberately refuses to
- Headline is the pair: **the re-ranking is in the query cells** (p1, decisive) and **it is not
  capture depth** (excluded twice at +0.15), with the residual **bounded but not resolved** and the
  bound named as **panel width**, not method.
- The two `inconclusive` verdicts are reported *as the result*, in order, neither upgraded.
- §2.5 and §5.5 state the normalised within-site null as **−0.2159, CI [−0.3888, −0.0327]**, say
  it excludes zero on the negative side, and say in both places that **nothing explains the sign**
  and that it must not be called "approximately zero". Do not soften this in a later version.
- §5.3 lists, per pre-registration document, which numbers were in view when it was written.
- §3.2 keeps the one-directional reading of the reference-free estimator and states that p2/p3 do
  **not** retract p1.

## Next run — in priority order
1. **Hostile referee pass on v0.1**, the same shape as `cross_cohort_liability/review/
   v0_3_referee_pass_20261216.md`: re-check every figure in the draft against its verdict
   document, then a genuinely adversarial read of the claim. Expect the attack to come at §2.2
   (one cohort, one direction, K = 10) and at §4.3 (dividing by a noisy ceiling, §5.7).
2. **Three figures**, named in the draft's status block: §2.2 scatter (model-free vs transfer site
   shift), §2.4 before/after normalisation shift distributions, §2.6 across- vs within-site ceiling
   shift. All three are plottable from `results/p1_model_free_S.tsv` + `results/p3_normalised.tsv`
   in-container; no Kaggle needed.
3. **Widen the panel** (a different cohort pair) if the goal shifts from publishing this to
   settling the +0.40 question. This is new data and a new pre-registration, not a re-cut.

## What is decided and must not be re-opened
- **No fourth look at these 107 markers on the depth question** (p3 pre-registration, §"one run").
  A different question is fine; the same one is not.
- p2's and p3's verdict documents are never edited. Both looks get reported, in order.
- p1's estimator is deliberately the weakest one measuring the construct: a positive result is
  strong, a negative one ambiguous, and no run may upgrade the negative branch.
- p2/p3 do not retract p1.

## Retrieval route, traps, parked items
Unchanged from the previous handoff; see git history of this file at `f9dad42` for the Kaggle
signed-URL route (Output tab → `get_app` → signed `storage.googleapis.com` URL → DeepSeek Harness
`curl` into the connected folder → `device_stage_files`), the iframe/editor traps, the detached-HEAD
trap, and the still-blocked `GetKernelOutputDataViewExternal` replay (auto mode refuses it; not
worked around, four sessions running).

Parked, do not raise unprompted: x11 (reverse site arm), protein_liability / Atlas, CD38 Table 2,
cognate covariates, isotype re-runs, manuscript v6.3.
