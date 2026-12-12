# BioFlow

A protocol-driven workflow for computational biology: one JSON protocol per study, validated and compiled to a
hashed plan, run with per-step receipts, behind a freeze step, against a GPU-hour ledger.

**The two gates are the point.** Everything else here is ordinary pipeline machinery; these two are what the
tool is for, and each exists because this project already lost something without one. See `docs/gates.md`.

| gate | refuses | command |
|---|---|---|
| **claims** | a number in the write-up that no longer matches the artifact it came from, in either direction | `bioflow claims <project>` |
| **exposure** | a confirmatory score on data whose outcomes somebody has already read | `bioflow exposure <project>` |

Modelled on ChemFlow 2. A study is one JSON protocol: hypothesis and decision rule, steps bound to registered
software, dependencies, GPU budget and acceptance criteria.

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
pip install -e ".[target-b]"                 # installs the `bioflow` command
bioflow tools                                # registered software
bioflow init my_study                        # copy the starter template
bioflow validate target_b_confirmation
bioflow run target_b_confirmation --out runs/tb --param rna_repo=/path/to/RNA_Research   # add --resume to reuse verified steps
bioflow status runs/tb
# remote (Kaggle) cycle
bioflow batch submit protein_liability --state runs/state          # reserves GPU-hours
bioflow batch record protein_liability --state runs/state --run-id RUN --platform-run kaggle:user/notebook vN
bioflow batch status protein_liability --state runs/state --run-id RUN --platform-state complete --wall-seconds 4511.8 --source "run page"
bioflow batch fetch  protein_liability --state runs/state --run-id RUN --fetched results.zip --out runs/atlas
bioflow batch rerun  protein_liability --state runs/state --run-id RUN   # plans only the steps that did not pass
bioflow ledger --state runs/state
# the gates
bioflow claims target_b_confirmation --root /path/to/RNA_Research   # every asserted number vs its artifact
bioflow exposure protein_liability --state runs/state               # which slices can still carry a score
BIOFLOW_RNA_REPO=/path/to/RNA_Research python -m pytest -q tests
```

Projects:
- `templates/starter`: synthetic; runs end to end.
- `projects/target_b_confirmation`: the frozen CD4 confirmation of the manuscript, reproduced with the original scorer.
- `projects/protein_liability`: the Atlas study. Its s0 reuses Target B as a sub-run.

Modules:
- `bioflow/cite.py`: the measurement conventions a between-donor CITE-seq benchmark rests on (readout, fixed
  composition, within-pool pairs, donor-weight resampling). Shared, so two studies compare on the same
  definitions rather than on two copies of them.
- `bioflow/claims.py`, `bioflow/exposure.py`: the two gates.

Records:
- `docs/delivery_v0.3.md`: what was run, and how far each capability is verified.
- `docs/migration_atlas.md`: what carried over to Atlas, and what did not.
- `docs/gates.md`: what the two gates refuse, and why each exists.
- `docs/verification.md`: the earlier record.
