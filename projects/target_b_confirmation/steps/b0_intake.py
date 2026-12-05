"""Intake: check every frozen input against the repository's own hash records, before anything is computed."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from tb_common import Bundle, sha256, gz_sha256, write_json

ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
B = Bundle(a.repo); P = B.paths; export = B.json("export_receipt"); checks = {}

checks["freeze_hash"] = sha256(P["freeze"]) == export["freeze_sha256"]
freeze = B.json("freeze")
bundle = {f: sha256(B.lock / f) == h for f, h in freeze["bundle_input_sha256"].items()}
checks["bundle_inputs"] = all(bundle.values())
checks["labels_hash"] = gz_sha256(P["labels"]) == export["labels_sha256"]
labels = pd.read_csv(P["labels"], sep="\t")
checks["labels_rows"] = len(labels) == export["rows"] and labels.barcode.is_unique
checks["labels_donors"] = labels.donor.nunique() == export["donors"]
checks["well_map_hash"] = sha256(P["well_map"]) == export["well_map_frozen_sha256"]
wells = pd.read_csv(P["well_map"], sep="\t").set_index("pool")
obs = labels[["pool", "well", "well_role"]].drop_duplicates().pivot(index="pool", columns="well_role", values="well")
obs.columns = ["well_a", "well_b"]
checks["well_assignment"] = obs.equals(wells)
checks["counts_hash"] = sha256(P["counts"]) == export["files"][P["counts"].name]["sha256"]
counts = pd.read_csv(P["counts"], sep="\t")
ends = export["frozen_score_features"]
checks["counts_columns"] = counts.columns.tolist() == ["label_row", "surface_panel_sum", *ends]
checks["label_order"] = bool(np.array_equal(counts.label_row.to_numpy(), np.arange(len(labels))))
checks["counts_nonneg"] = bool(counts[ends].ge(0).all().all())
checks["counts_within_panel"] = bool(counts[ends].sum(axis=1).le(counts.surface_panel_sum).all())

write_json(out / "intake.json", dict(
    all_checks_passed=all(checks.values()), checks=checks, bundle_inputs=bundle,
    rows=len(labels), donors=int(labels.donor.nunique()), pools=int(labels.pool.nunique()), endpoints=ends,
    inputs={k: dict(path=str(p.relative_to(B.repo)), sha256=sha256(p)) for k, p in P.items()}))
bad = [k for k, v in checks.items() if not v] + [f"changed:{f}" for f, ok in bundle.items() if not ok]
print("intake", "OK" if not bad else "FAILED")
if bad:
    raise SystemExit("intake failed: " + ", ".join(bad))
