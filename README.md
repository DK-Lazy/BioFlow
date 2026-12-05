# BioFlow

Protocol-driven workflow for computational molecular biology, modelled on ChemFlow 2. A study is one JSON protocol:
hypothesis and decision rule, steps bound to registered software, dependencies, GPU budget and acceptance criteria.
BioFlow validates it, compiles a hashed plan, runs steps with receipts, and refuses to score before predictions are frozen.

| ChemFlow | BioFlow |
|---|---|
| `study.json` / research protocol | `projects/<name>/protocol.json` |
| `compile-study`, `validate`, `batch plan` | `bioflow validate`, `bioflow plan [--through STEP]` |
| ORCA / CREST workers, receipts with digests | step commands (local or Kaggle), `receipt.json` with output digests and acceptance checks |
| review cells, `scientific_stop`, `awaiting_input` | `review` steps; downstream steps are `blocked` until a passing receipt exists |
| training-only threshold fit, held-out evidence | `freeze` then `score`: validation fails if a score step has no freeze upstream |
| budget ledger (USD, never deleted) | GPU-hour ledger against the weekly Kaggle quota (`bioflow budget`, reserve / settle) |
| `toolchain.lock.json`, `check_toolchain.py` | `toolchain.lock.json`, `bioflow toolchain smoke` / `toolchain kaggle` |
| `docs/verification.md` | `docs/verification.md` |

```bash
python -m bioflow tools                      # registered software
python -m bioflow init my_study              # copy the starter template
python -m bioflow validate protein_liability
python -m bioflow budget protein_liability
BIOFLOW_RNA_REPO=/path/to/RNA_Research python -m bioflow run protein_liability --out runs/first
python -m unittest discover -s tests
```

Projects: `templates/starter` (synthetic, runs end to end) and `projects/protein_liability` (first real study).
