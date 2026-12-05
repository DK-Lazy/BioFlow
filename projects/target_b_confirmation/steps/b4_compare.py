"""Compare the recomputed tables with the frozen baseline at the original tolerance (rtol = atol = 1e-12), and
report whether the files are also byte-identical to the export receipt's recorded hashes."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from tb_common import Bundle, read_tsv, sha256, write_json

ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--scored", required=True)
ap.add_argument("--rtol", type=float, default=1e-12); ap.add_argument("--atol", type=float, default=1e-12)
ap.add_argument("--out", required=True)
a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
B = Bundle(a.repo); export = B.json("export_receipt")
res = {}
for name, base, rec in [("confirmation_scores.tsv", "baseline_scores", "recomputed_scores.tsv"),
                        ("confirmation_pair_losses.tsv", "baseline_pairs", "recomputed_pairs.tsv")]:
    got, exp = read_tsv(Path(a.scored) / name), read_tsv(B.paths[base])
    r = dict(rows=len(got), expected_rows=len(exp), columns_match=got.columns.tolist() == exp.columns.tolist())
    try:
        pd.testing.assert_frame_equal(got, exp, rtol=a.rtol, atol=a.atol); r["within_tolerance"] = True
    except AssertionError as e:
        r["within_tolerance"] = False; r["error"] = str(e)[:500]
    num = exp.select_dtypes("number").columns
    r["max_abs_diff"] = float(np.nanmax(np.abs(got[num].to_numpy(float) - exp[num].to_numpy(float)))) if r["columns_match"] else None
    r["sha256"] = sha256(Path(a.scored) / name); r["baseline_sha256"] = sha256(B.paths[base])
    r["byte_identical_to_baseline"] = r["sha256"] == r["baseline_sha256"]
    r["byte_identical_to_export_receipt"] = r["sha256"] == export["files"][rec]["sha256"]
    res[name] = r
ok = all(r["within_tolerance"] for r in res.values())
write_json(out / "comparison.json", dict(
    reproduced=ok, tolerance=dict(rtol=a.rtol, atol=a.atol), tables=res,
    score_rows=res["confirmation_scores.tsv"]["rows"], pair_rows=res["confirmation_pair_losses.tsv"]["rows"],
    max_abs_diff=max(r["max_abs_diff"] or 0 for r in res.values())))
print("reproduced" if ok else "NOT reproduced", {k: (v["rows"], v["max_abs_diff"], v["byte_identical_to_baseline"]) for k, v in res.items()})
