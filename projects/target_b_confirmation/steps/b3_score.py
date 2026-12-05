"""Score with the repository's original scorer (imported, not reimplemented)."""
import argparse
from pathlib import Path

import pandas as pd

from tb_common import Bundle, read_tsv, write_json

ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--observed", required=True)
ap.add_argument("--freeze", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
B = Bundle(a.repo); digest, score = B.scorer()
import json
fz = json.loads(Path(a.freeze, "freeze_manifest.json").read_text())
assert fz["freeze_matches"], "freeze gate did not pass"
assert digest(B.lock / "confirmation_predictions.tsv") == fz["digests"]["confirmation_predictions.tsv"], \
    "predictions changed after the freeze"
observed = read_tsv(Path(a.observed) / "observed.tsv").set_index(["pool", "donor", "well_role"])
config = B.json("prediction_config")
pred = pd.read_csv(B.paths["predictions"], sep="\t").set_index(["pool", "donor"]).sort_index()
summary, pairs = score(pred, observed.xs("A", level="well_role"), observed.xs("B", level="well_role"), config, fz["scoring"])
summary.to_csv(out / "confirmation_scores.tsv", sep="\t", index=False)
pairs.to_csv(out / "confirmation_pair_losses.tsv", sep="\t", index=False)
write_json(out / "score_meta.json", dict(score_rows=len(summary), pair_rows=len(pairs), seed=fz["scoring"]["seed"],
                                         draws=fz["scoring"]["draws"]))
print("scored", len(summary), "rows,", len(pairs), "pair rows")
