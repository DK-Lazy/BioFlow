# BioFlow 0.3.0 delivery record (2026-12-05)

Goal for this round, from the 2026-12-04 review: reach the engineering maturity of ChemFlow 2.0 dev4. Order of work:
Target B reproduced through BioFlow, then a real Kaggle retrieval, then Atlas as a migration test.

Source: this repository at the commit tagged in `git log` (code commit `cef1120`; the docs commit follows it).
GitHub location not yet decided, so nothing has been pushed.

## 1. Start and rerun from a clean environment

```bash
git clone <bioflow repo> bioflow && cd bioflow
python3.11+ -m venv .venv && . .venv/bin/activate
pip install -e ".[target-b]"          # numpy, pandas, scipy; bioflow CLI on PATH
bioflow --projects-dir projects validate target_b_confirmation
bioflow --projects-dir projects run target_b_confirmation --out runs/tb --param rna_repo=/path/to/RNA_Research
bioflow status runs/tb
BIOFLOW_RNA_REPO=/path/to/RNA_Research python -m pytest -q tests     # 32 tests; the Target B one needs the repo
```

What was actually run (this sandbox has no package network, so the venv reused the system numpy 2.5.3 and pandas
3.0.5 via `--system-site-packages`, with `pip install --no-build-isolation --no-deps`):
fresh `git clone` into `/tmp/clean`, new venv, install, run from an unrelated folder. All six steps passed, and the two
output tables are byte-identical to the development run.

## 2. Target B reproduced through BioFlow

Project `projects/target_b_confirmation`. Input: an RNA_Research checkout, given as `--param rna_repo` (or
`BIOFLOW_RNA_REPO`). The copy used here is the project-file snapshot `RNA_Research-main.zip`. Its commit could not be
confirmed against `fce9c9e` because this session cannot reach the GitHub repository; its frozen-input hashes match
`pipeline/data/export_receipt.json`.

| Step | Kind | What it does | Original code reused |
|---|---|---|---|
| b0_intake | prepare | Freeze manifest hash, all 19 bundle-input hashes, label hash and order, well map, count columns and constraints | Same checks as `reproduce_confirmation.py` |
| b1_freeze | freeze | Predictions, model, config, scorer, support byte-identical to the freeze manifest; digests recorded | — |
| b2_observed | compute (reads confirmation outcome) | Readout `log1p(1000*count/max(panel_sum,1))`, stratum means, fixed composition; support-count match | Same logic |
| b3_score | score | Original `score()` imported from `confirmation_preflight/score_on_original_adt.py`; refuses if predictions changed after b1 | Original scorer, imported |
| b4_compare | report | Against `results/cd4/confirmation/*` with `rtol = atol = 1e-12` (the original check's tolerance) | Same tolerance |
| b5_export | report | Evidence index: each table → producing step, verifying step, lineage, input paths and hashes, receipts, package versions | — |

Result: **reproduced.** 21 score rows and 600 donor-pair loss rows. Max |difference| 5.6e-16 (scores) and 1.8e-14
(pair losses), inside 1e-12. The files are *not* byte-identical to the official ones. The repository pins numpy 2.3.5 /
pandas 2.2.3 (`requirements-audit.txt`), and this run used numpy 2.5.3 / pandas 3.0.5. The repository's own
`reproduce_confirmation.py` passes in the same environment with the same tolerance. A byte-exact run in the pinned
environment has not been done here: package installs are blocked in this sandbox.

Fault tests run on a copy of the repository:

| Fault | What BioFlow did |
|---|---|
| One prediction value changed after the freeze | b0 failed with `intake failed: bundle_inputs, changed:confirmation_predictions.tsv`; b1–b5 `blocked` |
| File restored, `--resume` | b0 re-executed (its previous receipt had failed), then b1–b5; all passed |
| A verified intermediate output (b3 table) corrupted, `--resume` | b0–b2 reused; b3 re-executed; b4–b5 reused, because b3's new outputs hash the same as those their receipts recorded; final tables identical |
| b2's recorded output digest changed | b2 re-executed; downstream reuse decided by the new digests (content-addressed) |

## 3. Kaggle free tier: status, retrieval, validation, ledger, failure

Run 2 (`run1-20261204T034002Z`, Kaggle `g112211/notebook0ec6836a8e` v2, GPU T4 ×2):

| Item | Value | Basis |
|---|---|---|
| Platform status | complete, "Successfully ran in 4511.8s", output 35.95 MB | Read from the Kaggle run page with the built-in browser, 2026-12-05 02:37 UTC; written with `bioflow batch status` |
| Retrieval | Output tab → Download output → `results.zip` (36,842,111 bytes, sha256 `d42b8870…358a8c`) | Downloaded by the browser, staged here from ~/Downloads |
| Validation | `bioflow batch fetch` with the zip: archive tested, path traversal refused, 22-file manifest hashed. `s2b_totalvi_atlas` passed (n_reliable 42; ridge gain check CD62L 0.5401). `s3a_marker_map_draft` passed (128 of 140 channels mapped) | `fetch_manifest_run1-20261204T034002Z.json`, step receipts |
| Ledger | Reserved 1.65 GPU-h; settled **1.2533 h, basis "measured"** (Kaggle-reported session wall time) | `gpu_ledger.json` |
| Quota meter | Kaggle settings showed `00:00 / 30 hrs` when read: the weekly quota had already reset, so the meter could not be used to cross-check this run | Recorded as an open limitation |

Ledger now: 2.7233 GPU-h settled on measured platform time (run 1: 1.47 h, cancelled; run 2: 1.2533 h), 0 h on
estimates, 0 h open.

Failure handling:
- **Real platform failure (run 1).** Kaggle v1 was cancelled after 5,300 s because a bare `wait` hung on `tee`. It is
  recorded with `batch status --platform-state cancelled`; the submission closes as `ended_on_platform` with every step
  marked for rerun. Fix: wait on explicit PIDs. Relaunched as run 2.
- **Partial-output failure (tested, not observed on Kaggle).** Unit test: a zip missing one step's outputs. The other
  step keeps its verified receipt, the missing step fails with `missing outputs: …`, and `batch rerun` plans a run with
  only that step. Failed acceptance and unsafe archives are tested too.

Still manual on Kaggle: uploading datasets, starting the notebook, reading the status, clicking Download output.
BioFlow records each of these, but does not drive them: there is no Kaggle API token by choice. Using the Kaggle CLI
would make status and download scriptable.

## 4. Capability and how far each is verified

| Capability (ChemFlow dev4 reference) | BioFlow 0.3 | Verified by |
|---|---|---|
| Installable CLI | `pip install .` → `bioflow` | Clean clone + venv in this sandbox (system numpy/pandas) |
| Protocol compile, validation, plan hash | Unchanged, plus `params` (declared, resolved from `--param`/env, unresolved = error) | Unit tests; Target B and Atlas protocols |
| Dependency-ordered execution | Unchanged; `blocked` downstream of failures | Target B fault test |
| Per-task artifacts and checks | Receipt v2: inputs + hashes, params, package versions, upstream output digests, outputs, checks, reason on failure; stale outputs deleted before a run | Target B run; unit tests |
| Resume / partial rerun | `run --resume`, content-addressed | Target B fault tests; unit tests |
| Task state, failure reason, resource use | Local: receipts. Remote: `batch status` history, `fetch` per-step reason, ledger settlement with basis | Run 1 (cancelled) and run 2 (complete) on Kaggle; unit tests for partial failure |
| Remote artifact retrieval and validation | `batch fetch` accepts a folder or the platform zip; `remote_dir` maps platform folders to steps | Run 2 zip |
| Lock-then-score | Unchanged; Target B scores only behind b1 | Target B; unit tests |
| Kaggle launch and polling | Not automated (manual in browser) | — |
| Seurat / R entry point | Not added in this round | — |
| Pinned per-tool environments | `toolchain.lock.json` exists; per-step environments not enforced | — |
