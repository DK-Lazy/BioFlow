#!/usr/bin/env python3
"""Read back the s4 embeddings and check them. Runs wherever the .npz is reachable.

Separate from s4b on purpose: s4b writes the array, this reads it back and tries to find fault
with it. A step that checks its own output is not much of a check.
"""
import argparse, csv, sys
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--npz", required=True)
    ap.add_argument("--sequences", required=True, help="the table s4b was given, for the expected order")
    ap.add_argument("--expect-units", type=int, default=128)
    ap.add_argument("--expect-dim", type=int, default=1280)
    a = ap.parse_args()

    d = np.load(a.npz, allow_pickle=True)
    acc, emb = np.asarray(d["accessions"]), np.asarray(d["embeddings"])
    with open(a.sequences) as f:
        want = [r["uniprot"] for r in csv.DictReader(f, delimiter="\t") if r["sequence"]]

    problems = []
    print(f"shape {emb.shape}  dtype {emb.dtype}")
    if emb.shape != (a.expect_units, a.expect_dim):
        problems.append(f"shape is {emb.shape}, expected {(a.expect_units, a.expect_dim)}")

    n_nan, n_inf = int(np.isnan(emb).sum()), int(np.isinf(emb).sum())
    print(f"NaN {n_nan}   inf {n_inf}")
    if n_nan or n_inf:
        bad = sorted(set(np.where(np.isnan(emb) | np.isinf(emb))[0].tolist()))
        problems.append(f"{n_nan} NaN and {n_inf} inf, in rows {bad[:10]}")

    print(f"accessions {len(acc)}; first {list(acc[:3])}; last {list(acc[-3:])}")
    if list(acc) != want:
        if sorted(acc) == sorted(want):
            problems.append("same accessions as the input but in a different order")
        else:
            missing, extra = set(want) - set(acc), set(acc) - set(want)
            problems.append(f"accession set differs: {len(missing)} missing, {len(extra)} unexpected")

    norms = np.linalg.norm(emb, axis=1)
    print(f"row norms  min {norms.min():.4f}  max {norms.max():.4f}  median {np.median(norms):.4f}")
    if float(norms.min()) == 0.0:
        problems.append(f"{int((norms == 0).sum())} row(s) are all zero")

    # a protein's embedding should look more like itself than like a random other one
    u = emb / norms[:, None]
    sim = u @ u.T
    off = sim[~np.eye(len(sim), dtype=bool)]
    print(f"cosine between different proteins: mean {off.mean():.4f}  max {off.max():.4f}")
    if off.max() > 0.9999:
        i, j = np.unravel_index(np.argmax(sim - np.eye(len(sim)) * 2), sim.shape)
        problems.append(f"two distinct units are near-identical: {acc[i]} and {acc[j]}")

    if problems:
        print("\nFAILED:", file=sys.stderr)
        for p in problems:
            print("  - " + p, file=sys.stderr)
        sys.exit(1)
    print("\nall checks passed")


if __name__ == "__main__":
    main()
