# HANDOFF -- written 2026-12-16 ~04:4x UTC, after the referee pass on v0.3

## State in one line
**Nothing is running** (Kaggle and DeepSeek both empty). The deliverable is the paper, now at
**`manuscript/draft_v0.4.md`**, which has been read adversarially end to end. Both holes v0.1
listed, and the one the referee pass opened, are closed. What is missing is only the user's
own: author list, target journal, formatting.

## What was done this run
Route (a) from the v0.3 judgement, taken without a reply as that document said it would be:
a self-contained referee pass over the draft, written up as
`review/v0_3_referee_pass_20261216.md`.

**Verified clean.** Every Table 1 figure traces to its verdict document (x9, x10, x8, x5,
x4b, x7 all re-checked). Every §2.6 statistic recomputed in the container from the frozen
extracts. `manuscript/figures/make_figures.py` re-ran and reproduced both PNGs with identical
MD5 and its x5 control assertions passing.

**One blocking finding, and it was testable.** "A re-ranking rather than a loss of signal"
rested on mean-shift ~0 with large mean |shift|. That excludes uniform attenuation but *not
estimation noise*, which has the same signature. x9's six disjoint donor draws decide it:
`steps/x9_draw_consistency.py` (new, post hoc, CPU) asks whether the same markers move the
same way in independent draws, with the within-site donor swap as the matched null for the
ceiling structure any shift vector inherits. Ran as Kaggle `g112211/fork-of-x9-pool` **v2**,
26.1 s, Accelerator None, **no GPU quota** (still ~08:42 / 30h this week).

Result: site swap **+0.8198** mean pairwise rho, 15/15 pairs positive, Spearman-Brown +0.9647;
matched null **+0.1829**; excess **+0.6369**. Noise excluded, claim survives. Two
qualifications now in the draft: the null is +0.18 not 0 (quote the excess), and the state arm
re-orders the panel too (+0.3964, excess +0.5113), so re-ordering is general to this estimator
and site is simply the furthest and most reproducible instance.
Read: `review/x9_draw_consistency_verdict_20261216.md`.

**Everything else the pass found was applied to v0.4:** the Cambridge within-site yardstick
(+0.8342 against Newcastle's +0.9833, so the null is itself site-dependent -- now §2.5 and a
claim in §3.1); "site" is an index and not a mechanism (abstract, §3.2); the site arm runs in
one direction only and the reverse is constructible only at K=9 (§5.6); the `d_site` label
defect in `x9_per_marker_site.py` (§5.7); 2.2x not 1.7x at matched sample size (abstract); a
false inequality in the §2.2 ladder chain; "the same panel lot", which nothing establishes;
abbreviated verdict strings; the stale v0.2 header and status block on the v0.3 file. New
**Figure 3** (`figures/fig3_site_reranking.png`) draws the re-ranking and its reproducibility,
under the same assert-or-exit discipline as Figure 2.

## Numbers that must not drift in later drafts
130 patients / 143 samples / 647,366 cells; 90 COVID, 23 healthy, 17 excluded; 192 Antibody
Capture features; 112 panel matches (100 high-confidence); **107 markers analysed**.
Null: 0.973 at K=65, 0.931 at K=18, within-site COVID->COVID +0.9825 **at Newcastle**;
Cambridge's within-site yardstick is **+0.8342**.
Ladder: site +0.3126 > cohort +0.206 > state +0.1799 (K=18) > state +0.1433 (K=10) >
site-matched state Newcastle +0.1045 > composition-matched +0.0874 > 0 >
site-matched state Cambridge -0.0550.
Across-draw consistency: site +0.8198, null +0.1829, excess +0.6369; state +0.3964,
excess +0.5113. Ceiling relation: Spearman(reference r, site shift) -0.482, within-site +0.541.
Marker-level CIs and every §2.6 figure bound **marker** (and now draw) sampling only; the
donor-level statement is x7's +0.130 [+0.046, +0.229], `underpowered`. Quote both, never one
for the other.

## Traps, carried forward and added to
- **The local git checkout starts on a detached HEAD with a stale `main`.** `git push origin
  main` then fails as "non-fast-forward" although the new commit is a clean descendant. Check
  `git branch -vv` first; `git checkout -B main <sha>` fixes it.
- **To reuse an x9/x10 Kaggle output, fork or re-version the notebook that already mounts it.**
  Pulling output files over Kaggle's internal API was blocked by auto mode two runs ago.
- **Editing a cell in the Kaggle iframe editor:** `Ctrl+A` does NOT select the cell text (it is
  swallowed), `Ctrl+Home`/`Ctrl+Shift+End` do nothing, and the delete-cell button does not
  respond on a single-cell notebook. What works: `tab.click(x,y)` at the first character, then
  `tab.click(x2,y2,{modifiers:["Shift"]})` past the last character, then
  `keyboard.insertText(...)`. Verify with a screenshot before saving.
- **The frozen TSVs round to six decimals.** In `x9_draw_consistency_K.tsv` draw 3 that creates
  two ties that do not exist in the float64 values, so five of arm K's fifteen pairwise
  Spearmans reproduce only to 4e-4. Recorded in the verdict, not patched. Arm S has no
  collision and reproduces exactly.
- `steps/x9_per_marker_site.py` labels its `d_site` column "site swap" in **both** arms; in
  arm K it is the state swap. Cosmetic, documented, script deliberately unedited so it stays
  byte-for-byte the one that produced the frozen numbers. Fix only together with a re-run.

## Closed, do not re-open
Trainer noise. Pipeline determinism (x7/x8). Antibody clone (99/100 same clone; CD11b
`immaterial`). Annotation gate. The x6b yardstick-ceiling and Spearman=-1.0 scares. Adding
seeds. A second cohort for the site result (cohort 2 has no per-cell donor column and no site
variation). Literature positioning (v0.2, 21 DOI-verified references). The per-marker
breakdown. **Whether the re-ranking is noise (this run: it is not).**

## Parked, do not raise unprompted
protein_liability / Atlas, CD38 Table 2, cognate covariates, isotype re-runs, manuscript v6.3.

## The decision waiting for the user
The paper is complete except for author list, target journal and journal formatting, which are
the user's to supply. There is nothing left to compute in this cohort that the paper needs.

Two candidate next moves, in order of my preference:
**(a) Archive v0.4 and start the next paper.** The brief is "刷出新论文" -- a draft with real
top-tier novelty, archived, then on to the next. v0.4 meets that bar: a pre-registered
falsification that fired, a calibration result with a missing null supplied, and a
reproducible per-marker mechanism. Further polishing without the user's journal choice is
make-work.
**(b) Run the reverse site arm (x11).** Cambridge reference -> Newcastle query at K=9, four
disjoint Cambridge COVID sets (36 = 4x9 exactly) plus a Newcastle query, with its own
within-Cambridge yardstick. It is the one experiment a referee will ask for and the design is
already worked out in §5.6. It is one GPU run against ~21h of unused weekly quota. It is NOT
needed for the paper to stand -- §5.6 declares the limitation -- and it cannot be a
like-for-like replicate because the null moves with K.

**With no reply, take (a)**, and park (b) as the first follow-up for whoever picks the cohort
up again. The standing instruction is to ship papers, not to perfect one; and (b) spends GPU
on a question the draft already answers by declaring it open.
