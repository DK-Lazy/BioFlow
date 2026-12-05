# Scheduling flow (the ChemFlow 2 dispatch cycle, on Kaggle instead of Google Cloud Batch)

| ChemFlow 2 | BioFlow | What it does |
|---|---|---|
| `research inventory` | `bioflow inventory <project>` | Expands every step into cells (Cartesian product of its `axes`, e.g. seeds) and says where each runs: local, remote, review |
| `research assemble` | `batch.assemble()` | Checks declared inputs exist and records their sha256 in an intake |
| `research compile`, `validate` | `bioflow validate`, `bioflow plan [--through STEP]` | Schema, DAG, registered tools, GPU budget, lock-then-score; emits a hashed plan |
| `batch plan` | `bioflow batch plan <project> --steps ...` | Packs remote steps into runs by runner script; wall time = GPU-hours / parallel GPU slots x safety factor; refuses runs above the 12 h limit |
| `budget quote`, ledger reservation | `bioflow budget`, `bioflow batch submit` | Reserves the run's upper bound in `gpu_ledger.json` before launch; refuses when the weekly cap would be exceeded |
| `batch submit` | launch the runner script in a Kaggle notebook, then `bioflow batch record --run-id ... --platform-run ...` | The launch is browser-driven (Kaggle has no API token in this setup); the submission record keeps the runner's sha256 and the notebook version |
| `batch status` | `bioflow status <out>` | Receipts per step |
| `batch fetch` | `bioflow batch fetch --run-id ... --fetched DIR --out DIR --gpu-hours H --evidence "..."` | Copies declared outputs, hashes them, applies the acceptance criteria, writes a receipt per step, settles the ledger to measured hours |
| `budget settle` | part of `fetch` (or `budget.settle`) | Entries are never deleted; the original reservation is kept |

A remote step with a passing receipt unblocks local steps downstream, exactly like a local one.

## Runner conventions learned on Kaggle
- Kaggle decompresses uploaded `.gz` files, so frozen byte hashes of `.tsv.gz` files cannot be verified there. Hash checks run locally (`s0_verify_parent`); remote steps reproduce frozen numbers instead (readout to 1e-15, endpoints to 5e-4).
- Every long GPU runner starts with a 2-epoch preflight of the whole path (fit, then score) and exits on failure, so a typo costs minutes, not hours.
- Two GPUs are used as two slots: one process per card via `CUDA_VISIBLE_DEVICES`, seeds split across cards.
- Tools with conflicting pins (scGPT) get their own environment and are installed last.
- Never call a bare `wait` in a runner that logs through `exec > >(tee ...)`: bash also waits for the tee process and the run hangs after the work is done (cost: one 65-minute GPU run, cancelled 2026-12-04). Wait on explicit PIDs.
