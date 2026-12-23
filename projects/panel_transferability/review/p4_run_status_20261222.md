# p4 run status — the run happened, the outputs were lost, no p4 number enters the paper

Written 2026-12-23 (UTC), by the session that attempted to freeze p4 and could not.

## One line

p4 was executed **once**, cleanly, under `p4_prereg_transcript_ceiling_20261222.md`; all three
gates passed; the verdict was `transcript_depth_site_effect_inconclusive`. **Its two output files
no longer exist anywhere and cannot be recovered.** `results/` therefore carries no p4 file, and
`manuscript/draft_v0.6.md` quotes no p4 number.

## What was believed, and what is actually true

`HANDOFF_next_run.md` (written by the run that launched p4) recorded:

> Persisted as notebook **Version 7 (Quick Save)**, so the saved version is the run that happened

**That is wrong, and it is the whole of the problem.** Checked directly on Kaggle this run:

| what the handoff assumed | what Kaggle shows |
|---|---|
| Version 7 holds the p4 run and its outputs | Version 7 ran **10.5 s** and produced **0 B** of output |
| Version 7's log is p4's log | Version 7's log is six `nbconvert` lines rendering the notebook to HTML |
| the outputs are retrievable from Version 7 | the **Output Data** tab is empty; there is nothing to retrieve |
| the session can be returned to | the interactive session is listed **Cancelled**; **0 Active Events** |

**The lesson, stated plainly so no future run repeats it.** On Kaggle a **Quick Save** snapshots
the notebook and its rendered cell outputs. It does **not** persist `/kaggle/working`. Only a
**Save & Run All (Commit)** batch run attaches output files to a version. p4 ran in an *interactive*
session; when that session was cancelled, `/kaggle/working` went with it. **A run whose outputs
live only in an interactive session is not persisted, however successful it was.** Any future
single-run experiment must either commit the notebook (Save & Run All) or retrieve its outputs
*before* the session ends — not after.

## What survives, and what it is worth

The notebook's Quick-Saved render *did* capture the p4 cells' printed output. It is preserved here:

| file | bytes | SHA-256 |
|---|---|---|
| `p4_run_record_20261222/p4_results_render.html` | 293882 | `75612a585872bb8d96da469264e9ba1a54f9d64fac9b32bf46f1fb796df08667` |
| `p4_run_record_20261222/p4_run_log_extracted.txt` | 10879 | `9331c1a2f8fabd76f7d5cbb658f7a1d2dbb809475e102bc2a9bc8b4d837fbe6c` |

Retrieved from Kaggle notebook `g112211/fork-of-x9-pool`, Version 7, iframe
`kaggleusercontent.com/kf/386682977/.../__results__.html` (signed URL, now expired), via the
DeepSeek Harness; the container and the Mac VM cannot reach that host. The two SHA-256s above were
computed on the Mac at download and re-verified in-container after transfer; both match.

**This record corroborates the handoff, and that is all it does.** Cell `[3]` of the run computed
the two output files' hashes in-session and printed them:

    p4_summary.json              6069  e4fbe37be306480d4967ff7cbdd54d62fd528ebf91af736cc1a9f4de37d6de5f
    p4_transcript_ceiling_S.tsv  8335  ee949eed15b7bcc7eb3cd8ca28a288f30f35dd5a8cf934ff43e187ad1577f8ad

These **match the handoff's table exactly**, so the handoff's numbers were transcribed correctly.
What they establish is that the lost files had those hashes — not that we have the files.

## Why nothing here may be frozen or cited

1. **The per-marker table is gone outright.** `p4_transcript_ceiling_S.tsv` (106 markers) was never
   printed. No part of it survives. There is nothing to reconstruct.
2. **The summary is only partly recoverable.** Cell `[3]` printed `json.dumps(d, indent=1)[:3000]`
   — truncated mid-`secondary`. The `primary` and `gates` blocks survive in full; the `secondary`
   block does not.
3. **Nothing reconstructed could match the recorded hash.** A hand-rebuilt JSON would not be the
   original bytes, so writing it to `results/` would create a file whose SHA-256 contradicts the
   only hash on record. The handoff's own rule governs: *if a SHA-256 does not match, stop and say
   so rather than freezing it.* It does not match, because the file does not exist.
4. **`results/` is for frozen run outputs.** Putting a transcription there would break the one
   property that makes `results/` worth having.

Accordingly: **no `results/p4_*`, and no `review/p4_verdict_20261222.md`.** A verdict document in
this series is written *from* a frozen output; there is none to write it from.

## What the run returned, for the record only — NOT citable, NOT to be moved into the manuscript

Reproduced here from `p4_run_log_extracted.txt`, which is in this repository. Any future use must
quote that file and must carry this section's caveat with it.

    headroom gate   median pooled c_RNA +0.3640   (void if > 0.95)   -> passed
    definedness     1/107 excluded (AB_GGT1)      (void if > 25)     -> passed, 106 survive
    draw identity   K=10, seeds 0-5, A=Ncl B=Cambridge, sets disjoint in all six draws -> passed
    PRIMARY  D_rna +0.04428810985966451  CI [+0.02756998429027157, +0.06021001665833981]
             mean_shift_site +0.04158178924608342   mean_shift_within -0.002706320613581097
             n_boot 10000, boot_seed 20261216, skipped 0, ci_unreliable false, n=106
    VERDICT  transcript_depth_site_effect_inconclusive
    HEAD cloned 7247e96, exit 0, ~98 s script time

Read exactly as the pre-registration directs and no further: the interval **excludes zero** but
**straddles the ±0.05 bound**, so `transcript_depth_is_a_site_property` was **not** earned. Per the
pre-registration's "what a verdict may not be read as", this says **nothing** about whether any
part of paper 2's re-ranking is that effect, and the statistic that would speak to that is not
computed, by design.

**No p4 verdict retracts, amends or reopens p1, p2 or p3** — the pre-registration says so and
nothing here changes it.

## The decision this leaves, which is the user's and was not taken here

p4's single-run rule says: *"p4 gets one run. If a gate voids it, the fix is a new pre-registration
with its own number, not a quiet re-launch, not a parameter change, not a second seed."*

**No gate voided this run.** The rule addresses void runs; it does not address a successful run
whose artifacts were lost. Two readings are available and the choice is not obviously either way,
so this session did **not** take it:

- **(A) Do not re-run.** Treat an unrecoverable run as spent. The transcript question is re-opened,
  if at all, under a **new pre-registration with its own number (p5)** — the remedy the p4
  pre-registration itself names. Cost: the question stays unquantified and §5.9 stays qualitative.
  This is the reading the single-run rule's *letter* supports, and it is the status quo as of v0.6.
- **(B) Re-execute p4 to recover the artifacts.** The script is fully seeded and deterministic
  (`default_rng(20261216 + seed)`, fixed draw order, `boot_seed` 20261216, `n_boot` 10000, fixed
  inputs, repository commit `7247e96`), so a re-execution at the same commit should be
  bit-identical, and the verdict is **already on record** in commit `c62969e` — it cannot be
  outcome-shopped. Under this reading a re-execution is a *reproduction to recover a lost artifact*,
  not a second look. Safeguards if it is taken: record it openly as a recovery re-execution, and
  **check the recovered files against the two hashes above**; if `D_rna` differs at all, that is a
  non-determinism finding and must be reported, not quietly adopted. Risk: Kaggle's "Latest
  Container Image" is not pinned, so a numpy change since the run could move the last digits — in
  which case there would be **two observations** of a one-look question, which is exactly what the
  rule exists to prevent.

**Nothing should be re-run until the user chooses.** If (B) is chosen, use **Save & Run All**, or
retrieve the outputs before the session ends.

## Effect on the manuscript

`draft_v0.6.md` states that p4 was pre-registered and run once, that its outputs were lost, and that
the paper reports no p4 number — in the front matter, in §5.9 and in the closing status note. The
earlier drafts' "it has not been run" is corrected; no p4 result is added. **p1, p2 and p3 are
untouched by any of this.**
