# HANDOFF — written 2026-12-16 ~05:0x UTC, when paper 2 was opened

## State in one line
**Nothing is running.** Paper 1 (`projects/cross_cohort_liability`) is **archived** at
`manuscript/draft_v0.4.md`; see its `ARCHIVED.md`. Paper 2 is `projects/panel_transferability`,
pre-registered, and its first experiment **has run and returned a verdict**:
`review/p1_verdict_20261216.md` — `reranking_is_in_the_cells`, rho_raw +0.7240,
disattenuated +0.7464, CI [+0.6224, +0.8431], against a pre-registered bound of +0.40.
Kaggle `g112211/fork-of-x9-pool` **v5**, CPU, 360.3 s, no GPU quota (~21h still unused this week).

## The first thing to do next
**Freeze v5's outputs.** `p1_model_free_S.tsv` and `p1_summary.json` exist only on Kaggle v5's
output. Pull them into `results/` with version, runtime and HEAD in the header and re-verify
them in-container, exactly as paper 1's extracts were, before any number reaches a draft. The
established way to reach another run's output is to fork or re-version a notebook that already
mounts it (`fork-of-x9-pool` mounts both x1's extracts and x9's output); Kaggle's internal
output-download API was blocked by auto mode two sessions ago and should not be retried.

Then the paper needs its second experiment. The obvious one, not yet designed: the same
model-free decomposition on the **state** arm (x9 arm K), where paper 1 found the re-ranking is
about half as consistent. If state behaves like site, the claim generalises beyond collection
site; if it does not, the paper has a contrast to explain.

## What p1 asks
Paper 1 established that a collection-site swap re-ranks which markers look RNA-readable, and
that the re-ranking is reproducible rather than noise. It never established **where the
re-ranking lives**. p1 measures the same per-marker readability with an estimator that has no
reference set and cannot transfer at all — a cognate-transcript Spearman computed inside each
query set — on **x9 arm S's own donor sets**, and correlates its site shift with totalVI's,
disattenuated by each vector's across-draw reliability.

Read `review/p1_prereg_model_free_20261216.md` before any number. The thresholds, the two gates
that void the primary, and the rule that the low verdict stays **two-sided** were all fixed
before the run.

## How the run was read (kept for the next one)
Kaggle `g112211/fork-of-x9-pool` v3, Logs tab. The script refuses to emit anything until the
frozen inputs reproduce x9's verdict (yardstick +0.9824938, test +0.6699289, reliability
+0.9647); a non-zero exit there means the mounted inputs are not the run p1 is written against,
and nothing downstream should be trusted.

Then, in order:
1. `construct gate` — Spearman(model-free r on S_B, totalVI r_y1). Below +0.30 and there is no
   verdict: the two estimators are not measuring the same construct.
2. `stability gate` — the model-free shift's Spearman-Brown reliability. Below +0.30 and there is
   no verdict. **This number is itself a result** either way: it says whether a model-free
   per-marker audit is possible at this sample size at all.
3. `PRIMARY rho_corrected` and its CI, against +0.40 / +0.15.

Outputs to freeze into `results/`: `p1_model_free_S.tsv` and `p1_summary.json`, with the Kaggle
version, runtime and the BioFlow HEAD the run cloned, exactly as the paper-1 extracts were
frozen. Write the verdict document before touching the draft.

## What is already decided and must not be re-opened
- The donor sets are x9's, read out of x9's own recorded JSONs by `steps/p0_dump_x9_draws.py`.
  They are not re-derived, because replicating x9's RNG consumption order would be a new source
  of divergence. p0 asserts disjointness, K, and that T sits entirely at site B.
- The **cell-level** subsample is this run's own draw, at x9's recorded floor, because x9 never
  recorded cell indices. Declared in the pre-registration; `--no-cell-floor` is the sensitivity.
- The estimator is deliberately the weakest one that measures the same construct. A positive
  result is therefore strong and a negative one is ambiguous. Do not quietly upgrade the negative
  branch into "the model made it up" — the pre-registration forbids it.

## Traps carried forward from paper 1 (all still live)
- **The local git checkout starts on a detached HEAD with a stale `main`.** `git push origin main`
  then fails as "non-fast-forward" although the new commit is a clean descendant. Check
  `git branch -vv`; `git checkout -B main <sha>` fixes it. Hit again this run.
- `fork-of-x9-pool` mounts **both** x1's extracts (as `notebook4a7660383a`) and x9's output, so
  nothing new has to be added as an input for p1.
- **Editing a cell in the Kaggle iframe editor:** `tab.click(x,y)` at the first character, then
  `tab.click(x2,y2,{modifiers:["Shift"]})` past the last, then `keyboard.insertText(...)`.
  Verify with a screenshot before saving. Setting the version *name* in the Save dialog did not
  take this run; the version saved as "Version 3" regardless, which is cosmetic.
- Pulling output files over Kaggle's internal API is blocked by auto mode. Fork or re-version a
  notebook that already mounts what you need.

## Parked, do not raise unprompted
x11 (the reverse site arm, Cambridge → Newcastle at K=9) — paper 1's one follow-up, described in
its `ARCHIVED.md`. protein_liability / Atlas, CD38 Table 2, cognate covariates, isotype re-runs,
manuscript v6.3.
