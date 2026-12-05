"""Observed donor contrasts: readout log1p(1000*count/panel_sum), stratum means, fixed development composition."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from tb_common import Bundle, write_json

ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
B = Bundle(a.repo); P = B.paths
ends = B.json("export_receipt")["frozen_score_features"]; config = B.json("prediction_config")
labels = pd.read_csv(P["labels"], sep="\t"); counts = pd.read_csv(P["counts"], sep="\t")
labels[ends] = np.log1p(1000.0 * counts[ends].to_numpy() / counts.surface_panel_sum.clip(lower=1).to_numpy()[:, None])
grouping = ["pool", "donor", "well_role", "rna_label"]
strata = labels.groupby(grouping)
support = pd.read_csv(P["support"], sep="\t").query("eligible").set_index(["pool", "donor"]).sort_index()
cols = pd.MultiIndex.from_product([["A", "B"], list(config["A_development_composition"])])
n = strata.size().unstack(["well_role", "rna_label"]).loc[:, cols]
support_match = n.index.equals(support.index) and np.array_equal(
    n.to_numpy(), support[["A_tcm_naive", "A_tem_effector", "B_tcm_naive", "B_tem_effector"]].to_numpy())
means = strata[ends].mean()
w = means.index.get_level_values("rna_label").map(config["A_development_composition"])
observed = means.mul(w, axis=0).groupby(level=grouping[:3]).sum()
observed.to_csv(out / "observed.tsv", sep="\t")
write_json(out / "observed_summary.json", dict(
    support_match=bool(support_match), min_stratum_cells=int(n.min().min()),
    n_donors=int(observed.index.get_level_values("donor").nunique()), n_rows=len(observed),
    composition=config["A_development_composition"]))
print("observed rows", len(observed), "support_match", support_match)
