"""Evidence bundle: copies the reproduced tables and writes an index that ties each table to its inputs, the step
receipts that produced it, and the software versions those receipts recorded."""
import argparse, json, shutil
from pathlib import Path

from tb_common import sha256, write_json

ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args(); run = Path(a.run); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
rec = {d.name: json.loads((d / "receipt.json").read_text()) for d in sorted(run.iterdir()) if (d / "receipt.json").is_file()}
intake = json.loads((run / "b0_intake" / "intake.json").read_text())
cmp_ = json.loads((run / "b4_compare" / "comparison.json").read_text())
lineage = ["b0_intake", "b1_freeze", "b2_observed", "b3_score", "b4_compare"]
tables = {}
for name in ("confirmation_scores.tsv", "confirmation_pair_losses.tsv"):
    shutil.copy2(run / "b3_score" / name, out / name)
    tables[name] = dict(sha256=sha256(out / name), produced_by="b3_score", verified_by="b4_compare",
                        comparison=cmp_["tables"][name], lineage=lineage)
write_json(out / "evidence_index.json", dict(
    reproduced=cmp_["reproduced"], tables=tables,
    inputs=intake["inputs"],
    receipts={k: dict(status=v["status"], step_sha256=v["step_sha256"], outputs_sha256=v["outputs_sha256"],
                      tool_versions=v.get("tool_versions"), python=v.get("python"), params=v.get("params"),
                      finished=v["finished"]) for k, v in rec.items() if k in lineage},
    protocol_sha256=next(iter(rec.values()))["protocol_sha256"] if rec else None))
print("exported", list(tables))
