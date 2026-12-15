# Handoff — written 2026-12-15 ~13:15 UTC

Every run starts with no context. This is everything.

## Where the project stands

The question: is a surface protein's RNA-readability a property of the **gene** or of the
**cohort**? Cohort 1 is Stephenson E-MTAB-10026 (130 donors). Cohort 2 is GEO **GSE314416**
(the dataset the old notes called "Babdor"), of which **18 donors** have usable per-cell ADT.

| step | question | verdict |
|---|---|---|
| x0 | does the Stephenson file carry per-cell ADT? | yes, 192 features |
| x1 | ADT block extracted | done |
| x2 | first imputability pass | **rejected — depth leakage** (ρ(r,counts)=+0.791) |
| x3 | RNA-only, leak removed | **arm B accepted** (+0.191); arm A void |
| x4 | does r reproduce across disjoint donors? | **YES, ρ=+0.9725**; seed 1 replicate **+0.977** |
| **x4b** | **does it still reproduce at 18 donors a side?** | **YES, median +0.931 (0.903–0.947)** |
| x5a | cohort 2 built into x1's gene space | done: 169,222 cells, 52 reference genes absent |
| **x5** | **does readability travel to cohort 2?** | **v1 died in its dry run (ADT naming); v2 running since ~14:30 UTC** |

Verdicts: `review/x4_verdict_20261215.md`, `review/x4_seed_replicate_20261215.md`,
`review/x4b_verdict_20261215.md`. Cohort-2 inventory: `review/cohort2_inventory_verdict_20261215.md`.

**x5 v1 failed in its dry run after 105 s** with "no annotation-clean marker survives" --
the guard working, not a modelling result. Stephenson's block names antibodies with the
crosswalk's `file_name` (AB_CD86), GSE314416 deposits its `our_name`
(anti-human-CD86-TotalSeqC), and x5 was matching by string identity, so all 107 lookups
missed. `resolve_c2_adt()` (BioFlow `8817828`) maps through the crosswalk and nothing else,
logs which rule matched each marker, and writes the resolved cohort-2 name into the JSON.
**x5 v2 was relaunched at ~14:30 UTC and was past 366 s and into the real run at 14:48**,
i.e. past the dry-run gate that killed v1. The notebook clones BioFlow at HEAD, so a code
fix needs no editor work: push, then Save Version again.

**The gate is cleared, x5 is written and running. The first job of the next run is to read
its Logs** (Kaggle `g112211/x5-cross-cohort` v1) and write the verdict. Item 2 below has
the decision rule, which was fixed before the run and must not be renegotiated after
seeing the number.

## The three numbers that now govern x5

1. **The yardstick scales with donor count**: 0.93 (K=18) → 0.96 (K=35) → 0.975 (K=65).
   x5 has 18 donors a side, so it is benchmarked against **0.93, floor 0.90** — NOT against
   x4's 0.973. Benchmarking against 0.973 would read pure sample-size loss as a cohort effect.
2. **x5's decision rule, fixed here before the run**: cross-cohort ρ **materially below 0.90**
   → cohort effect. **0.90–0.93** → indistinguishable from same-cohort reproducibility at the
   same donor count; that is a null, not a weak positive. Above 0.93 → readability travels.
3. **The discriminating band is narrow and that is a real design cost.** A moderate cohort
   effect (one that only pushes ρ to ~0.92) is not detectable by this design. That sentence
   belongs in the limitations section, not in a drawer.

## Next, in order

1. ~~x5a~~ **DONE, 2026-12-15 13:50 UTC.** Kaggle `g112211/x5a-build-cohort2-gse314416` v1,
   321.8 s, Accelerator None, first try: 26/26 pairs, 0 dropped, **169,222 cells**, 140 ADT
   features, in x1's 2,061-gene space. Verdict and the two things it changes about x5:
   `review/x5a_acceptance_20261215.md`. Attach that notebook as x5's input.

   **The one finding that must be acted on before x5 models anything:** 52 of the 2,061
   reference genes are absent from cohort 2, identically in all 26 libraries — a CellRanger
   annotation-version difference, not sampling. The coverage tripwire (100) passed, but it is a
   whole-matrix gate. **x5 must check each of the 107 markers' cognate genes against
   `gene_subset_features.tsv`'s `present_in_cohort2` column.** A marker whose cognate gene is
   among the 52 will lose correlation in cohort 2 for an annotation reason that looks exactly
   like a cohort effect; such markers must be reported separately and kept out of the headline
   Spearman, not averaged in.

   Also: `cell_meta.tsv` has no `patient_id` — cohort 2's libraries are multiplexed pools and
   the deposit carries no per-cell donor assignment. Use `sample_id` (26 levels) as the scVI
   batch. 18 donors is the sample size, not a cell label; per-donor stratification is impossible
   in cohort 2 without genotype demultiplexing.

<!-- superseded, kept for the record -->
   **The original plan for x5a: `steps/x5a_build_cohort2.py`.**
   Written and syntax-checked this round, **never run, not even `--dry-run`**. It needs
   internet, so it runs on Kaggle (CPU — set the accelerator to None, it is a download job and
   should not burn GPU quota) with x1's notebook attached as an input, because x1's
   `gene_subset_features.tsv` is what fixes the gene space. Cell, same pattern as x4b:
   `git clone` BioFlow, `IN=$(dirname "$(find /kaggle/input -name gene_subset_features.tsv | head -1)")`,
   then `--dry-run` (metadata + pairing only, no downloads) and then the real run with
   `--x1-dir "$IN"`. Read its `HEADLINE`: cells assembled, libraries dropped, and
   **reference genes absent from cohort 2** — that last number is a pre-registered tripwire
   (`--max-missing-genes`, default 100) and the script exits non-zero above it, because a
   cross-cohort correlation computed on a matrix with poor gene coverage is partly a
   gene-coverage comparison, not a cohort comparison.
   What it deliberately does not do: invent a per-cell donor column (the libraries are
   multiplexed pools and the deposit carries no per-cell donor assignment), drop genes to make
   the query fit, or touch the empty DB1–DB7 deposits. Pairing of each ADT GSM to its GEX GSM
   is by `!Sample_title` stem and then checked by barcode overlap; a pair that fails is dropped
   and reported, never patched.

   The underlying deposit facts: GSE314416, pools DB8–DB14, GSE314416, pools DB8–DB14 only: 26 ADT `.h5` +
   their matching GEX `.h5`, all open, all HTTP 200 (`cohort2/PROVENANCE.md` has the file list
   and three sha256-verified samples). Needs to run on Kaggle (internet) or DeepSeek Harness;
   the cloud container and the Mac cannot reach GEO. Output in x1's shape:
   `adt_counts.npy`, gene matrix, `cell_meta.tsv` with a donor column and a sample column,
   feature-name files. The 140 deposited ADT names are set-equal and order-identical to the
   frozen crosswalk's `our_name`; **all 107 markers are reachable**; 7 isotype controls.
   Donor ids come from free-text `!Sample_description` "Pool of ..." lines — 18 is an
   evidenced lower bound, not a census (see the inventory verdict).
2. ~~x5 — the cross-cohort estimator~~ **WRITTEN AND LAUNCHED, 2026-12-15 ~14:05 UTC.**
   `steps/x5_cross_cohort.py` (BioFlow `03185fb`), running as Kaggle
   `g112211/x5-cross-cohort` v1, GPU T4 x2, forked from x4b so the GPU setting and x1's
   input came with it; x5a's notebook added as a third input. **Read its Logs before doing
   anything else.** The cell distinguishes the two input dirs by grepping each
   `gene_subset_features.tsv` header for `present_in_cohort2` (only x5a's has it), and
   echoes `C1DIR=` / `C2DIR=` so the pairing is auditable in the log. It dry-runs first,
   then runs for real; the dry run settles the annotation partition and the donor split
   and costs seconds, so a failure in the first ~2 minutes is a wiring problem, not a
   modelling one.

   **What the script does, and the one design change made this round.** The obvious
   design -- fit S_A -> score S_B for the within number, fit S_B -> score cohort 2 for
   the cross number -- makes the two correlated r-vectors share S_B's cells, and shared
   data inflates a correlation. x4b's 0.931 has its own sharing structure (r_1to2 and
   r_2to1 share BOTH halves), so a cross-cohort number built with a different amount of
   sharing is not strictly comparable to it. x5 therefore uses **four disjoint 18-donor
   Stephenson subsets** (72 of the 130 donors):

       fit S_A -> surgery onto S_B      = y1
       fit S_C -> surgery onto S_D      = y2        in-run yardstick = rho(y1, y2)
       fit S_C -> surgery onto cohort 2 = r_cross   HEADLINE         = rho(y1, r_cross)

   Neither correlation shares a cell; they differ in exactly one respect, whether the
   second vector came from 18 more Stephenson donors or from cohort 2. r_cross reuses the
   S_C fit, so the arm costs two reference fits and three surgeries. A secondary `full`
   arm (all 130 donors -> cohort 2) is best-powered but shares cells with y1 and is
   **not** comparable to any yardstick; it is labelled descriptive in the output.

   **How to read it, fixed before the run (do not renegotiate after seeing the number):**
   headline materially below 0.90 = cohort effect; 0.90-0.93 = indistinguishable from
   same-cohort reproducibility at the same donor count, which is a NULL and not a weak
   positive; above 0.93 = readability travels. **And: if the in-run yardstick rho(y1, y2)
   is itself below 0.90, x5 is UNINTERPRETABLE, not a cohort effect** -- a low headline
   only means something when the same-geometry yardstick is high. The script prints the
   verdict string itself (`prereg_verdict_matched`).

   **The annotation gate is in and it matters.** Every marker's cognate genes are checked
   against `present_in_cohort2` BEFORE any fitting; markers are partitioned clean /
   partial / absent / no-ADT-in-cohort-2, and the headline Spearman uses **clean only**.
   The all-marker figure is printed beside it on purpose: the gap between them is the size
   of the annotation artifact and belongs in the paper. Without this, the 52 genes missing
   from cohort 2 would have manufactured the cohort effect the paper is testing for.

   Smoke-tested end to end on synthetic cohorts with scvi stubbed (partition, four-way
   split, both arms, the verdict ladder, the JSON). Never run against real data before
   this launch.

   **If the run failed**, the three things to check in order: `C1DIR`/`C2DIR` echoed the
   right two directories; the gene-space equality assertion (x5 exits if cohort 2's gene
   list is not cohort 1's, in order); memory, since both matrices are resident at once
   (647k x 2061 plus 169k x 2061).

   (The original description of this step, kept: same path x4 proved: fit the reference on Stephenson,
   **scArches surgery onto cohort 2 with RNA only**, score cohort-2 cells, correlate that
   r-vector against Stephenson's, compare to the K=18 yardstick above. The donor-blocked path
   and the cross-cohort path must be the SAME path — that was x4's first failure and the whole
   reason the surgery exists.)
4. **Disease status.** Cohort 2 is all healthy. Stephenson's 130 donors are
   `Moderate 30, Healthy 23, Mild 23, Critical 15, Severe 13, Asymptomatic 9,
   LPS_90mins 6, LPS_10hours 6, Non_covid 5`. So Stephenson has only **23** healthy controls
   (not the paper's 28), plus 12 LPS-stimulated donors and 5 non-COVID that are not controls
   and must be explicitly kept or dropped, never silently pooled. The status-controlled
   comparison is 23 vs 18 donors — both inside the K≈18 regime x4b just measured, which is why
   x4b governs that comparison too.
5. **Optional, and it must be labelled post-hoc if done**: a 4th K=18 replicate. The pass was
   by 0.003 on n=3. Adding a replicate after seeing the result is a post-hoc check, not part
   of the pre-registration, and has to be reported as such.

## Environment facts — tested, do not re-litigate

- DeepSeek Harness has public internet: Ensembl, NCBI, EBI, CELLxGENE, HuggingFace, Kaggle,
  GitHub all reachable. **UniProt returns 403.**
- The cloud container and the Mac's Linux VM (`device_bash`) reach **none** of those.
  External data comes only via DeepSeek Harness or Kaggle.
- **`deepseek_run`/`deepseek_check` with `wait_seconds` > ~55 times out at the bridge** and the
  job_id is lost while the process keeps running. Never exceed 50. Poll instead.
- Kaggle is signed in; drive it with the built-in browser `browser_repl`. The notebook editor
  is an iframe locators cannot enter — but **you rarely need to type in it**: fork the previous
  notebook ("Copy & Edit"), which carries the inputs and the GPU setting, and the cell already
  clones BioFlow from GitHub, so changing the run usually means changing the committed script
  and clicking Save Version. Read a run's result from the **Logs tab via `innerText`**, filtering
  for `-->`, `HEADLINE`, `markers:` — far cheaper than screenshots.
- Kaggle's Logs tab **does** update mid-run, but in bursts tied to the bash cell's output
  flushes, not line by line: x5 v1 showed nothing until 98 s and then printed everything at
  once. So a quiet log is not a stalled run. What a poll reliably tells you is elapsed
  seconds and whether the status has turned to Failed -- and because the x5 scripts dry-run
  first, a failure in the first couple of minutes is a wiring problem worth fixing in the
  same session. x5 v1 cost 105 s of the GPU week to catch one.
- Do not use or store a Kaggle API token. The user goes through the browser deliberately.
- The private RNA_Research repo is not accessible. Stop trying.
- **`git push origin main` can be rejected as "non-fast-forward" when it is nothing of the
  kind.** It happened this round with origin/main at exactly the commit HEAD sits on top of
  (`git ls-remote` confirmed it). `git push origin HEAD:refs/heads/main` went through at
  once and printed `remote: This repository moved. Please use the new location`. The remote
  URL was the lower-case `DK-Lazy/bioflow`; it is now set to `DK-Lazy/BioFlow.git`. If a
  push is rejected, check `git ls-remote origin main` before rebasing anything -- there may
  be nothing to rebase onto.
- Kaggle GPU: ~30 h/week. Kaggle reports **03:45 / 30 hrs** used as of 2026-12-15 13:40 (x3, x4, x4 seed1, x4b).
  x5 v1 is running on T4 x2 on top of that and will add roughly an hour.
  x5a cost none of it: it ran with Accelerator None, which is right for any download/reshape job. Do not invent work to spend it; do not economise on a run that answers something.

## Paused — do not touch unless asked

`protein_liability` (the Atlas paper), the CD38 Table 2 wording, cognate covariates, the exposure
ledger, isotype reruns, manuscript v6.3. The user has not raised these.

## Repo

BioFlow (public): https://github.com/DK-Lazy/BioFlow

## 一个必须知道的环境细节（本轮踩到的）

Kaggle 编辑器跑在用户的 Mac 上，所以在 cell 里全选是 **`Meta+A`，不是 `Control+A`**。
用 Control+A 只会把光标移到行首，`insertText` 的新内容会插进旧 cell 中间，产出一个
语法上仍然合法、语义上完全错误的脚本。标题栏用三击选中再 insertText。
用 more_vert → "Copy & edit notebook" fork 已有 notebook，可以继承输入和加速器设置。

## One more hazard, learned the hard way today

**Two sessions of this routine ran in parallel on 2026-12-15 and both drove Kaggle.** One of
them mangled a notebook cell; the other had a push rejected and had to rebase. Before touching
the Kaggle editor, check `git log origin/main` for a commit from the last ~30 minutes by another
session, and check Kaggle's "Event running" badge. Git merges fine; a shared notebook editor
does not. If another session looks active, do the work that is safe to do in parallel (write
scripts, commit, push) and leave the launch to the next run rather than racing for the editor.
