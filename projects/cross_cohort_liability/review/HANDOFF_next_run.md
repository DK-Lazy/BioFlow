# Handoff — written 2026-12-15 ~11:15 UTC

Every run starts with no context. This is everything.

## Where the project stands

The question: is a surface protein's RNA-readability a property of the **gene** or of the
**cohort**? Cohort 1 is Stephenson E-MTAB-10026. Cohort 2 is GEO **GSE314416** (the dataset the
old notes called "Babdor").

Settled, in order:

| step | what it established | verdict |
|---|---|---|
| x0 | the Stephenson file does carry per-cell ADT | yes, 192 features |
| x1 | ADT block extracted | done |
| x2 | first imputability pass | **rejected — depth leakage**, ρ(r, counts)=+0.791 |
| x3 | RNA-only, leak removed | **arm B accepted**, ρ(r, counts)=+0.191; arm A void |
| **x4** | **does r reproduce across disjoint donors?** | **YES, ρ = 0.9725** |

**x4 is the result that matters and it is in.** Full numbers and caveats:
`review/x4_verdict_20261215.md`. 130 donors split 65/65, 647,366 cells, 107 markers. Two models
trained on disjoint halves of the patient population rank the markers identically (ρ=0.97,
Pearson 0.974, median |Δr| = 0.021). Depth controls stayed clean (0.147 / 0.180), so the
scArches surgery did not reintroduce the x2 leak. Donor-blocking costs only 0.010–0.013 of
median r versus x3's cell-level holdout, which also retroactively validates x3's vector.

**What this buys: the yardstick is 0.97.** A cross-cohort Spearman now means something — it has
to land clearly below 0.97 to be a cohort effect.

Two caveats that belong in the manuscript, not in a drawer: the median r is only ~0.30, so most
markers are *poorly* imputable and what reproduces is the ordering, not high imputability; and
0.97 is a ceiling a second cohort cannot architecturally reach, because a second cohort changes
panel lot and protocol as well as people. This design cannot separate those.

## Current work in flight

**DeepSeek job `job-9e16cf49`** (session `session-5368b9b2-f428-4b1c-8d56-1e73e8d107ec`),
folder `~/DeepSeek-Harness-Tasks/cohort2_build/`. Started ~10:50 UTC. Builds the cohort-2
inventory. Products: `samples.tsv`, `adt_inventory.tsv`, `donors.tsv`, `feature_check.md`,
`summary.md`.

Accept it only if: every one of the 26 DB8–DB14 ADT files has a row with shape/nnz/sha256 and
failures are marked FAILED with an HTTP status rather than recorded as empty successes; the
donor count is read off the GEO characteristics and not inferred from pool labels; and
`feature_check.md` answers set-equality against the 140 `our_name` values rather than asserting
a match.

**The question it exists to answer** is (3b): are the DB8–DB14 donors the **same people** as the
empty DB1–DB7 pools, or **different people**? Same people → the empty deposits cost only
replicates and cohort 2 is near full strength. Different people → cohort 2 is roughly halved.

## The cohort-2 decision, now taken

`review/cohort2_adt_rescue_20261215.md` deliberately left three options open pending x4. x4
passed, so **option 1 is taken: build cohort 2 from pools DB8–DB14** — 26 ADT files with real
counts, no 11 GB download.

Reopen that decision only if the inventory comes back with too few donors to support n=107
markers. The fallbacks, in order: the 11 GB Zenodo `.rds` (unrefuted, untested, never streamed);
then the two CXG cohorts whose raw metadata is already on disk at
`~/DeepSeek-Harness-Tasks/cohort2_locate/raw/` and needs no network.

**Do not let the empty files through.** 28 of the 54 deposited ADT matrices (pools DB1–DB7) have
140 correct feature names, full barcode lists, and **zero counts**. Feeding them in silently
pushes every correlation toward zero — which looks exactly like the cohort effect this project is
hunting. This is the single most dangerous trap in the project.

## Next, in order

1. **Accept or reject the inventory** against the criteria above.
2. **Write and run x5, the cross-cohort step.** Same estimator as x4, no new machinery: fit the
   reference on Stephenson, scArches-surgery onto GSE314416 using **RNA only**, score the cohort-2
   cells, correlate the 107-marker (or however many survive the crosswalk) r-vector against x4's.
   Compare that number to 0.97. The scArches path is already proven by x4 — x4's whole first
   failure was discovering that the donor-blocked path and the cross-cohort path must be the
   same path, and they now are.
3. **Fix the disease-status confound when framing it.** Cohort 2 is all healthy; Stephenson is
   92 COVID + 28 control. The clean comparison is Stephenson *controls* vs GSE314416 healthy,
   with Stephenson COVID vs Stephenson control as the within-cohort disease contrast. x4 read out
   the Stephenson split; use it.
4. **Cheap and worth doing: rerun x4 with a different `--seed`.** One split of 130 people gives
   one number; the split-to-split variability of the yardstick itself is unmeasured, and that
   number is going into the paper as *the* ceiling. The script already takes `--seed` (default 0).
   I did not do this: the notebook source sits in a Kaggle iframe that locators cannot reach, so
   it needs screenshot-and-blind-click editing, and I judged that a poor use of the round against
   the inventory that was actually blocking. It is a ~28 min T4 run.

## Environment facts — tested, do not re-litigate

- DeepSeek Harness has public internet: Ensembl, NCBI, EBI, CELLxGENE, HuggingFace, Kaggle,
  GitHub all reachable. **UniProt returns 403.**
- The cloud container and the Mac's Linux VM (`device_bash`) reach **none** of those — the egress
  proxy refuses in milliseconds. External data comes only via DeepSeek Harness or Kaggle.
- **`deepseek_run`/`deepseek_check` with `wait_seconds` > ~55 times out at the bridge** and the
  job_id is lost while the process keeps running. Never exceed 50. Poll instead.
- Kaggle is signed in; drive it with the built-in browser `browser_repl`. **The notebook editor
  lives in an iframe that locators cannot enter** — use `tab.screenshot()` + `tab.click(x,y)` +
  `keyboard.insertText`. Each such snapshot costs a lot of context; budget for it. Never hand-type
  a long script: put it in BioFlow and `git clone` it to /tmp inside the notebook.
- Do not use or store a Kaggle API token. The user goes through the browser deliberately.
- The private RNA_Research repo is not accessible. Stop trying.
- Kaggle GPU: ~30 h/week, barely touched (x3 2400 s + x4 2174 s). Do not invent work to spend it,
  but do not economise on a run that answers something.

## Paused — do not touch unless asked

`protein_liability` (the Atlas paper), the CD38 Table 2 wording, cognate covariates, the exposure
ledger, isotype reruns, manuscript v6.3. The user has not raised these.

## Repo

BioFlow (public): https://github.com/DK-Lazy/BioFlow
