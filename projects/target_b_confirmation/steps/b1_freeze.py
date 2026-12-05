"""Freeze gate: confirm the predictions, model and configuration are byte-identical to the freeze manifest, and
record their digests. Scoring can only run behind a passing receipt for this step."""
import argparse
from pathlib import Path

from tb_common import Bundle, sha256, write_json

ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
B = Bundle(a.repo); freeze = B.json("freeze")
locked = ["confirmation_predictions.tsv", "frozen_model.npz", "prediction_config.json", "score_on_original_adt.py",
          "support_donors.tsv"]
digests = {f: sha256(B.lock / f) for f in locked}
match = {f: digests[f] == freeze["bundle_input_sha256"][f] for f in locked}
write_json(out / "freeze_manifest.json", dict(
    freeze_matches=all(match.values()), match=match, digests=digests,
    freeze_sha256=sha256(B.paths["freeze"]), scoring=freeze["scoring"],
    confirmation_outcomes_opened=freeze.get("confirmation_outcomes_opened")))
print("freeze", "OK" if all(match.values()) else "MISMATCH")
if not all(match.values()):
    raise SystemExit("freeze mismatch: " + ", ".join(f for f, ok in match.items() if not ok))
