# HANDOFF -- written 2026-12-15 ~21:55 UTC, after x9 was read and x10 was unblocked

## State in one line
x9's falsification arm fired. The pre-registered rule withdrew the paper's central
claim. Read `review/x9_verdict_20261215.md` first -- it is the whole story.

## Nothing is running
No Kaggle job, no DeepSeek task. GPU quota used this week ~07:45 / 30h.
Kaggle, all successful: `g112211/x9-composition-and-site` (GPU, 1h34m),
`g112211/x9-pool` (CPU, 64s), `g112211/x10-site-supply` (CPU, 18.5s).
BioFlow HEAD at the time of writing: `0b77c1b`.

## The open question is answered; x10 exists
`x10_site_supply` (Kaggle `g112211/x10-site-supply` v1, CPU, 18.5 s) counted it:

| site | healthy | COVID | excluded | site-matched K |
|---|---|---|---|---|
| Ncl | 12 | 43 | 17 | **10** |
| Cambridge | 11 | 36 | 0 | **9** |
| Sanger | 0 | 11 | 0 | infeasible |
| total | 23 | 90 | 17 | |

No donor's cells span two sites. Both Ncl and Cambridge clear the pre-registered floor, so
the **site-matched state arm exists** -- as two independent instances, not one.

Also worth carrying: earlier notes said "92 COVID + 28 healthy". Under the x6 status rule
the metadata gives **90 / 23 / 17 excluded**. Quote the new numbers.

## What to do next, in this order
1. **Read `review/x10_site_matched_state_prereg.md`.** It is pushed, it fixes every rule,
   threshold and limitation, and it was written before any x10 code existed. Do not
   redesign x10; implement what it says.
2. **Write the script.** The cheapest honest route is to reuse x9's geometry rather than
   re-derive it: `steps/x9_composition_and_site.py` already does everything except restrict
   both the COVID pool and the healthy query to one site. In `run_once`, arm K draws
   `sub = rng.choice(cases, 4K)` and `T = rng.choice(controls, K)`; the site-matched arm is
   those two lines drawing from that site's donors instead. Refactor x9's donor draw into a
   parameter rather than copying the function, so the geometry cannot silently diverge.
   Push the script, then run it.
3. **Run:** 12 GPU runs (2 sites x 6 draws), expect ~1 hour on T4 x2.
   **Do a CPU `--dry-run` first** -- x9's script supports it, it writes the plan JSONs
   without training, and it costs ~2 minutes. It catches the plumbing bugs that would
   otherwise cost an hour of GPU.
4. **Read it with a pooling script** that applies the prereg verbatim, the way
   `steps/x9_pool.py` did. Invent no reading after the numbers are seen.

The joint rule, because it is the one that will be tempting to soften: a state claim needs
**both** instances to return `state_survives_site_matching`. One surviving and one
collapsing is `site_dependent_state_effect`, which is not a state claim. Inconclusive at
these K means the cohort cannot answer the question -- **do not add seeds to chase it**,
for the reason x7 established.

## Rules that earned their keep -- keep them
- Read with x8's **pooling** estimator (Fisher-z per marker across draws, correlate once,
  bootstrap over markers, jackknife over draws). Never the mean of per-draw gaps; that
  estimator returned `underpowered` twice.
- The marker-level CI bounds **marker** sampling only. It is not a donor-level CI. Say so
  every time it is quoted.
- Pre-register the read, push it, then run. x9 is why this matters: arm S's verdict was
  decided before the number existed, so there was nothing to argue about afterwards.
- Size a falsification arm against a **like-for-like noise floor** (arm K at K_site), not
  against a number measured at a different K.

## Closed, do not re-open
- Trainer noise: measured, small (|delta| 0.0067 vs across-draw SD 0.0778). x7's debt paid.
- Pipeline determinism: confirmed in x7.
- The x6b "yardstick ceiling" and "Spearman(yardstick, gap) = -1.0" scares: both were
  three-point sampling artefacts, settled in x7/x8.

## Parked, do not raise unprompted
protein_liability / Atlas, CD38 Table 2, cognate covariates, isotype re-runs,
manuscript v6.3.
