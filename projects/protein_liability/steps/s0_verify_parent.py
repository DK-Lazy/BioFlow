#!/usr/bin/env python3
"""Stage 0: the parent analysis, reused rather than re-implemented.

Runs the Target B BioFlow project (frozen CD4 confirmation, original scorer, 1e-12 comparison) as a sub-run, then
reads the manuscript's headline numbers from its exported score table and checks them against manuscript v6.2."""
import argparse, json, subprocess, sys
from pathlib import Path
import pandas as pd

ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--projects", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
sub = out / "target_b"
p = subprocess.run([sys.executable, "-m", "bioflow", "--projects-dir", a.projects, "run", "target_b_confirmation",
                    "--out", str(sub), "--param", f"rna_repo={a.repo}", "--resume"], capture_output=True, text=True)
print(p.stdout[-3000:], p.stderr[-2000:])
if p.returncode:
    raise SystemExit("Target B sub-run failed; see target_b/*/receipt.json")
ev = json.loads((sub / "b5_export" / "evidence_index.json").read_text())
s = pd.read_csv(sub / "b5_export" / "confirmation_scores.tsv", sep="\t")
r = s[s.scope == "primary_panel"].set_index("method")
z, b = r.loc["zero", "mse"], r.loc["B_star", "mse"]
rep = r.loc["A_cross_well", "mse"] if "A_cross_well" in r.index else r.drop(["zero", "B_star"]).mse.iloc[0]
res = dict(source="target_b_confirmation sub-run", target_b_reproduced=ev["reproduced"],
           target_b_tables_sha256={k: v["sha256"] for k, v in ev["tables"].items()},
           mse_zero=float(z), mse_rna=float(b), mse_repeat=float(rep),
           rna_gain_conf=float((z - b) / z), repeat_gain_conf=float((z - rep) / z), rna_gain_dev=float(r.loc["B_star", "gain"]),
           manuscript=dict(rna_gain_conf=0.296, repeat_gain_conf=0.809, rna_gain_dev=0.390))
res["max_abs_dev_vs_manuscript"] = max(abs(res["rna_gain_conf"] - 0.296), abs(res["repeat_gain_conf"] - 0.809),
                                       abs(res["rna_gain_dev"] - 0.390))
(out / "verify.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
