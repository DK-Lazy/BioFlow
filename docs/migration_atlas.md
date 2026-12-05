# Migration record: Atlas on the same engine (2026-12-05)

Question for this round: does the Atlas study run on the same BioFlow engine, with only adapter code and
configuration of its own? And did the incremental work cut the engineering cost of the next study? This is judged
separately from whether the Atlas hypothesis is supported (section 4).

## 1. What carried over without changes

| Engine feature | Used by Target B | Used by Atlas |
|---|---|---|
| Protocol validation, plan hash, `params` | yes | yes (`rna_repo`, plus `b3_supp` and `dev_adt` for the remote stages) |
| Receipts v2 (inputs, versions, upstream digests), `--resume` | yes | yes (s0, s1) |
| Lock-then-score gate | b1 → b3 | s6_freeze → s7_score (declared; not reached) |
| Batch cycle: plan, submit + ledger, record, status, fetch, rerun | — (local only) | s2b and s3a (run 2), s2 (earlier) |
| Zip fetch with `remote_dir` | — | yes: `results_gpu/s2b`, `results_gpu/s3a` |

**Atlas s0 now reuses the Target B project as a sub-run** instead of shelling into the repository's script. It runs
the six Target B steps (intake, freeze, observed, original scorer, 1e-12 comparison, export), then reads the
manuscript headline numbers from Target B's exported table. Result: Target B reproduced, and max deviation from
manuscript v6.2 is 0.00033. s1 re-ran through the new engine and gave a byte-identical `ceiling_atlas.tsv`
(sha256 `85c0000d…`).

## 2. What Atlas needed on top

| Item | Size | Kind |
|---|---|---|
| Engine: `remote_dir` field (map a platform output folder to a step) | ~15 lines in `batch.py` | General: needed by any remote step whose folder name differs from its id |
| Engine: sub-run support (`{python} -m bioflow` from a step) | 3 lines in `runner.py` | General |
| Atlas adapter: `atlas_common.py` (dev ADT h5 join, full-panel readout, composition weighting, pair contrasts) | 71 lines | Study-specific. **Overlaps with Target B's `tb_common.py` and with `s1`/`s2`**: readout and composition weighting now exist in four places |
| Atlas steps s1, s2, s2b, s3a | 322 lines | Study science |
| Kaggle runners | 57 lines of shell | Platform glue; each one rediscovers its inputs with `find /kaggle/input` |

## 3. Manual steps and GPU use

| Event | Manual? | Cost |
|---|---|---|
| Upload the RNA_Research snapshot, B3 code and dev ADT as Kaggle datasets | yes (browser) | — |
| Start each Kaggle run, check it, read logs | yes (browser) | — |
| Download output zip | yes (browser click), then automatic staging | — |
| s0/s1 cannot run on Kaggle: uploaded `.gz` files are decompressed, so frozen hashes fail | design workaround: run them locally | — |
| Run 1 hang (bare `wait` with `tee`) | fixed in the runner | **1.47 GPU-h lost** (measured) |
| Run 2: four totalVI seeds in parallel on 2×T4, then ESM-2 650M | — | **1.2533 GPU-h** (measured) |
| scGPT incompatible with current scanpy | not used | — |

**Verdict on engineering cost.** Most of the engine carried over: validation, receipts, resume, freeze gate, batch
cycle and ledger all ran unmodified. The parent verification is now reused, not duplicated. Atlas needed two small,
general engine additions. Three costs remain:

- Kaggle launch, polling and download are manual.
- The Kaggle runners are bespoke shell.
- The bundle loader and readout code is duplicated across the two projects.

That duplication is the second real reuse of the same adapter. By the review's own rule it is now time to extract one
shared "frozen CITE-seq bundle" adapter. ESM-2 has only one user so far, so it stays project-local.

## 4. Science status, kept separate

- Run 2 (exploratory; CD4 development data, already viewed). Of 42 markers with a reproducible between-donor signal:
  - Median donor-contrast r: totalVI 0.288 vs locked ridge 0.268. Mean difference +0.042 (interval 0.0007 to 0.093).
  - totalVI is clearly better for 3 markers and clearly worse for 1.
  - The interval lower bound is above 0 for 16 markers under each method. Across the seeds, the median SD of r is 0.036.
- **Not done:** marker-map review (s3), sequence features (s4), measurement baseline (s5), freeze (s6), scoring (s7).
- **Blocked on data:** confirmation needs outcomes not yet viewed. Options are other Babdor lineages (CD8 T, NK, B,
  monocytes; these need re-extraction) or an external cohort.
- **The hypothesis is still a draft:** at most 5 pre-chosen gene or protein features predicting ceiling-normalised
  imputability beyond a measurement-only baseline. Thresholds become binding only when s6_freeze passes.
