#!/usr/bin/env python3
"""p0: freeze x9 arm-S's donor draws out of the recorded run, so p1 can reuse them.

x9 recorded, per draw, which donors went into S_A/S_B/S_C/S_D/T and how many cells the
common floor left -- but never which cells. p1 needs the donor sets (it must score the same
people totalVI scored) and the floor count (it must not compare query sets of unequal size).
This reads only what x9 already wrote, computes nothing, and decides nothing.

Run it where x9's output is mounted; it touches no other input.
"""
import argparse, glob, hashlib, json, os, sys

ARM_DEFAULT = "S"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--x9-dir", default="/kaggle/input/x9")
    ap.add_argument("--arm", default=ARM_DEFAULT)
    ap.add_argument("--out", default="/kaggle/working/x9_draws.json")
    a = ap.parse_args()

    pat = os.path.join(a.x9_dir, f"x9_{a.arm}_seed*.json")
    files = sorted(glob.glob(pat))
    if not files:
        raise SystemExit(f"no files match {pat}; mount x9's output and check --x9-dir")
    print(f"{len(files)} file(s) for arm {a.arm}")

    out = {"arm": a.arm, "source_dir": a.x9_dir, "draws": []}
    for f in files:
        d = json.load(open(f))
        subsets = d["subsets"]
        rec = {
            "file": os.path.basename(f),
            "sha256": sha256(f),
            "bytes": os.path.getsize(f),
            "seed": d["seed"],
            "arm": d["arm"],
            "K": d["K"],
            "t_label": d["t_label"],
            "sites": d["sites"],
            "donor_sites": d["donor_sites"],
            "n_common_query_cells": d["n_common_query_cells"],
            "cells_before_cut": d["cells_before_cut"],
            "cells_after_cut": d["cells_after_cut"],
            "subsets": {k: sorted(v) for k, v in subsets.items()},
        }
        # guards: these must already hold in a file x9 wrote. If one fails, the file is not
        # the run p1 thinks it is, and p1 must not be given it.
        ks = list(rec["subsets"])
        for i, k1 in enumerate(ks):
            assert len(rec["subsets"][k1]) == rec["K"], f"{f}: {k1} is not K donors"
            for k2 in ks[i + 1:]:
                assert not (set(rec["subsets"][k1]) & set(rec["subsets"][k2])), \
                    f"{f}: {k1}/{k2} share a donor"
        if rec["arm"] == "S":
            assert rec["donor_sites"]["T"] == [rec["sites"]["B"]], \
                f"{f}: T is not entirely at site B"
            for k in ("S_A", "S_B", "S_C", "S_D"):
                assert rec["donor_sites"][k] == [rec["sites"]["A"]], \
                    f"{f}: {k} is not entirely at site A"
        out["draws"].append(rec)
        print(f"  seed {rec['seed']}: K={rec['K']} floor={rec['n_common_query_cells']:,} "
              f"T={rec['t_label']} sha={rec['sha256'][:12]}")

    seeds = [r["seed"] for r in out["draws"]]
    assert len(set(seeds)) == len(seeds), "duplicate seeds"
    out["seeds"] = sorted(seeds)
    out["K"] = sorted({r["K"] for r in out["draws"]})
    out["sites"] = out["draws"][0]["sites"]
    assert len(out["K"]) == 1, f"draws disagree on K: {out['K']}"
    with open(a.out, "w") as fh:
        json.dump(out, fh, indent=2, sort_keys=True)
    print(f"wrote {a.out}")
    print(json.dumps({"seeds": out["seeds"], "K": out["K"][0], "sites": out["sites"],
                      "floors": [r["n_common_query_cells"] for r in out["draws"]]}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
