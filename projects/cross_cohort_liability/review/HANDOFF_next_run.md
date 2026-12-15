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

Verdicts: `review/x4_verdict_20261215.md`, `review/x4_seed_replicate_20261215.md`,
`review/x4b_verdict_20261215.md`. Cohort-2 inventory: `review/cohort2_inventory_verdict_20261215.md`.

**The gate is cleared. x5 — the cross-cohort step — is released.**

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
2. **x5 — the cross-cohort estimator.** Same path x4 proved: fit the reference on Stephenson,
   **scArches surgery onto cohort 2 with RNA only**, score cohort-2 cells, correlate that
   r-vector against Stephenson's, compare to the K=18 yardstick above. The donor-blocked path
   and the cross-cohort path must be the SAME path — that was x4's first failure and the whole
   reason the surgery exists.
3. **Disease status.** Cohort 2 is all healthy. Stephenson's 130 donors are
   `Moderate 30, Healthy 23, Mild 23, Critical 15, Severe 13, Asymptomatic 9,
   LPS_90mins 6, LPS_10hours 6, Non_covid 5`. So Stephenson has only **23** healthy controls
   (not the paper's 28), plus 12 LPS-stimulated donors and 5 non-COVID that are not controls
   and must be explicitly kept or dropped, never silently pooled. The status-controlled
   comparison is 23 vs 18 donors — both inside the K≈18 regime x4b just measured, which is why
   x4b governs that comparison too.
4. **Optional, and it must be labelled post-hoc if done**: a 4th K=18 replicate. The pass was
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
- A finished Kaggle run shows all of the bash cell's output at once; **there is no streaming
  mid-run**, so polling a running job tells you only elapsed seconds. Poll the status line.
- Do not use or store a Kaggle API token. The user goes through the browser deliberately.
- The private RNA_Research repo is not accessible. Stop trying.
- Kaggle GPU: ~30 h/week. Kaggle reports **03:45 / 30 hrs** used as of 2026-12-15 13:40 (x3, x4, x4 seed1, x4b).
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
