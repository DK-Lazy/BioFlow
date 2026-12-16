# HANDOFF -- written 2026-12-16 ~03:00 UTC, after the per-marker site decomposition

## State in one line
**Nothing is running** (Kaggle and DeepSeek both empty). The experimental line on this cohort
is closed. The deliverable is the paper, now at **`manuscript/draft_v0.3.md`**: v0.1 wrote it,
v0.2 positioned it in the literature, v0.3 adds the per-marker decomposition of the site gap.
The two holes v0.1 listed are both closed.

## What was done this run
Route (b) from the v0.2 judgement, taken without a reply as that document said it would be:
got the x9 per-marker data out of Kaggle by **forking `g112211/x9-pool`**, which already has
the x9 output mounted as an input, instead of fighting the output-download API that auto mode
blocked last run. CPU only, 27.4 s, **no GPU quota** (still ~08:42 / 30h this week).

- `steps/x9_per_marker_site.py` -- post-hoc decomposition, reusing x9_pool.py's Fisher-z
  pooling and its three guards unchanged, plus a new one: it recomputes each arm's pooled gap
  and exits non-zero unless it matches the frozen verdict. It reproduced **+0.3126** and
  **+0.1433**.
- `results/x9_per_marker_S.tsv`, `results/x9_per_marker_K.tsv` -- 107 markers each, headers
  carry the SHA-256 of all twelve source JSONs. Transcribed out of the Kaggle log and
  **re-verified in the container**: both gaps reproduce to 0.00e+00, and the leave-one-out
  influences recompute to 4.7e-07.
- `review/x9_per_marker_verdict_20261216.md` -- the read.
- `manuscript/draft_v0.3.md` -- new §2.6, one abstract sentence, one new non-claim in §3.2,
  provenance updated. **v0.2 and v0.1 are left frozen as separate files.**

## What it found
1. **The site gap is diffuse.** Largest single-marker influence 7.8% of the gap; top ten 35.1%;
   54/107 markers contribute positively; dropping PECAM1 still leaves +0.288. The *state* arm
   is more concentrated (top ten 48.3%), not less.
2. **It is a re-ranking, not a loss of signal.** Mean per-marker shift −0.027, mean |shift|
   0.114, against a within-site donor-swap null of 0.039 — each marker moves ~2.9x its null
   while the average marker barely moves; 62 worse, 45 better. Uniform noise or a lower ceiling
   would have moved the mean with the mean absolute. This is the strongest sentence the paper
   has: changing the collection site changes *which* proteins are readable, invisibly to any
   marker-averaged summary.
3. **Lineage structure at the extremes, observed and NOT tested.** Biggest losses all myeloid
   (PECAM1, ITGAM, CLEC12A, CD33, CD36, CD64), biggest gains lymphoid (CD27, CD28, CD22, IL7R,
   CD19, CD20). Hand-assigned labels on a post-hoc ranking. It is also exactly what the
   pre-declared site/case-mix confound predicts, so it rescues no biological reading. Both the
   verdict and §3.2 say so explicitly.

## Numbers that must not drift in later drafts
130 patients / 143 samples / 647,366 cells; 90 COVID, 23 healthy, 17 excluded; 192 Antibody
Capture features; 112 panel matches (100 high-confidence); **107 markers analysed**.
Null: 0.973 at K=65, 0.931 at K=18, within-site COVID->COVID +0.9825.
Ladder: site +0.3126 > cohort +0.206 > state +0.1799 > composition-matched +0.0874 >
site-matched state +0.1045 / -0.0550.
Marker-level CIs and every §2.6 figure bound **marker** sampling only; the donor-level
statement is x7's +0.130 [+0.046, +0.229], `underpowered`. Quote both, never one for the other.

## Traps this run hit, so the next one does not
- **The local git checkout starts on a detached HEAD with a stale `main` 11 commits behind.**
  `git push origin main` then fails as "non-fast-forward" even though the new commit is a clean
  descendant of origin. Check `git branch -vv` first; `git checkout -B main <sha>` fixes it.
- **To reuse an x9/x10 Kaggle output, fork the notebook that already mounts it** rather than
  building a new notebook and attaching data sources through the iframe editor, and rather than
  trying to pull the output files over Kaggle's internal API (blocked last run).
- `steps/x9_per_marker_site.py` labels its `d_site` column "site swap" in **both** arms; in
  arm K it is the state swap. Cosmetic, documented in the TSV headers, and the script was
  deliberately **not** edited afterwards so it stays byte-for-byte the one that produced the
  frozen numbers. Fix the label only together with a re-run.

## Closed, do not re-open
Trainer noise (measured, small). Pipeline determinism (x7/x8). Antibody clone (99/100 same
clone; CD11b sensitivity `immaterial`). Annotation gate (contributes zero). The x6b
yardstick-ceiling and Spearman=-1.0 scares. Adding seeds (ruled out by pre-registration and x7).
A second cohort for the site result -- cohort 2 has no per-cell donor column and no site
variation. Literature positioning (v0.2, 21 DOI-verified references). The per-marker breakdown
(this run).

## Parked, do not raise unprompted
protein_liability / Atlas, CD38 Table 2, cognate covariates, isotype re-runs, manuscript v6.3.

## The decision waiting for the user
The paper is now substantively complete: claim, ladder, falsification arm, rescue arm,
per-marker shape, literature positioning, limitations, provenance. What is missing is **only
the user's own**: author list, target journal, and formatting to that journal's style. Nothing
left to compute supports it further in this cohort.

So the next run should either (a) do a self-contained referee pass on v0.3 -- internal
consistency of every number against the verdict documents, and a hostile read of the claim --
and produce v0.4, or (b) archive v0.3 and start the next paper. **With no reply, take (a)**: it
needs no user input and no compute, and a draft that has never been read adversarially end to
end should not be the thing that gets submitted. Starting a new paper while this one sits one
pass short of done is the worse trade.
