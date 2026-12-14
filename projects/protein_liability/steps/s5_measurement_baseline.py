#!/usr/bin/env python3
"""s5 — the measurement-only baseline the primary metric partials out.

The pre-registered baseline names four covariates: mean ADT count, detection rate, repeat-capture
reliability, and cognate-gene detection. Three of them are in `rna_atlas.tsv`. The fourth needs the
GEX matrix, which is not reachable from the repository.

This step will NOT quietly drop a declared covariate. Running without one requires naming it in
`--omit`, and the omission is stamped into the output and the summary, because leaving a covariate
out changes what the primary metric controls for -- that is a change to the hypothesis, not a
convenience.
"""
import argparse, csv, json, math, sys
import numpy as np

DECLARED = ["mean_count", "detection", "repeat_r", "cognate_detection"]
IN_ATLAS = {"mean_count", "detection", "repeat_r"}


def read_atlas(path):
    with open(path) as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    if not rows:
        sys.exit(f"{path} is empty")
    return rows


def truthy(v):
    return str(v).strip().lower() in ("true", "1", "yes")


def spearman(x, y):
    """Spearman's rho with average ranks for ties."""
    def rank(a):
        order = np.argsort(a, kind="mergesort")
        r = np.empty(len(a), float)
        r[order] = np.arange(len(a), dtype=float)
        # average ties
        i = 0
        while i < len(a):
            j = i
            while j + 1 < len(a) and a[order[j + 1]] == a[order[i]]:
                j += 1
            if j > i:
                r[order[i:j + 1]] = (i + j) / 2.0
            i = j + 1
        return r
    rx, ry = rank(np.asarray(x, float)), rank(np.asarray(y, float))
    rx -= rx.mean(); ry -= ry.mean()
    d = math.sqrt(float((rx ** 2).sum()) * float((ry ** 2).sum()))
    return float((rx * ry).sum() / d) if d > 0 else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--atlas", required=True, help="results/rna_atlas.tsv")
    ap.add_argument("--cognate", help="table with feature and cognate_detection; supplies the fourth covariate")
    ap.add_argument("--omit", nargs="*", default=[], help="declared covariates deliberately left out")
    ap.add_argument("--outcome", default="rna_gain",
                    help="rna_gain (raw) or ceiling_normalised (rna_gain / repeat_gain)")
    ap.add_argument("--reliable-only", action="store_true",
                    help="fit on channels with repeat_r_lo > 0.5, which is the panel the hypothesis names")
    ap.add_argument("--out-prefix", required=True)
    a = ap.parse_args()

    rows = read_atlas(a.atlas)
    cognate = {}
    if a.cognate:
        with open(a.cognate) as f:
            cognate = {r["feature"]: float(r["cognate_detection"]) for r in csv.DictReader(f, delimiter="\t")}

    have = set(IN_ATLAS) | ({"cognate_detection"} if cognate else set())
    missing = [c for c in DECLARED if c not in have]
    unexplained = [c for c in missing if c not in a.omit]
    if unexplained:
        sys.exit(
            "refusing to fit: the pre-registered baseline declares " + ", ".join(DECLARED) + ", and "
            + ", ".join(unexplained) + " is not available.\n"
            "Pass --omit " + " ".join(unexplained) + " to run without it. The omission will be recorded in "
            "the output, because it changes what the primary metric partials out."
        )
    used = [c for c in DECLARED if c in have]

    # panel: the isotype flag in this table is the one that matches the literal Isotype-Ctrl naming
    panel = [r for r in rows if not truthy(r["isotype_control"])]
    excluded_isotype = len(rows) - len(panel)
    if a.reliable_only:
        before = len(panel)
        panel = [r for r in panel if float(r["repeat_r_lo"]) > 0.5]
        print(f"reliable filter: {before} non-isotype channels -> {len(panel)} with repeat_r_lo > 0.5")

    dropped_outcome = []
    keep = []
    for r in panel:
        if a.outcome == "ceiling_normalised":
            den = float(r["repeat_gain"])
            if not (den > 0):
                dropped_outcome.append((r["feature"], den))
                continue
            y = float(r["rna_gain"]) / den
        else:
            y = float(r["rna_gain"])
        keep.append((r, y))
    if dropped_outcome:
        print(f"ceiling normalisation dropped {len(dropped_outcome)} channels whose repeat_gain was not > 0")
    if len(keep) < len(used) + 2:
        sys.exit(f"only {len(keep)} usable channels for {len(used)} covariates; refusing to fit")

    X = np.column_stack([
        [(cognate[r["feature"]] if c == "cognate_detection" else float(r[c])) for r, _ in keep]
        for c in used
    ])
    y = np.array([v for _, v in keep], float)
    if not np.isfinite(X).all() or not np.isfinite(y).all():
        sys.exit("refusing to fit: the covariate matrix or outcome holds non-finite values")

    # log the count covariate: it spans orders of magnitude and a linear term would be driven by its tail
    if "mean_count" in used:
        j = used.index("mean_count")
        if (X[:, j] <= 0).any():
            sys.exit("mean_count has non-positive values; cannot take logs")
        X[:, j] = np.log10(X[:, j])

    A = np.column_stack([np.ones(len(X)), X])
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    fit = A @ coef
    resid = y - fit
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - float((resid ** 2).sum()) / ss_tot if ss_tot > 0 else float("nan")

    out_tsv = a.out_prefix + ".tsv"
    with open(out_tsv, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["feature", "outcome", "baseline_fit", "baseline_resid"]
                   + [("log10_mean_count" if c == "mean_count" else c) for c in used])
        for i, (r, _) in enumerate(keep):
            w.writerow([r["feature"], f"{y[i]:.8f}", f"{fit[i]:.8f}", f"{resid[i]:.8f}"]
                       + [f"{v:.8f}" for v in X[i]])

    summary = {
        "n_channels_in_atlas": len(rows),
        "n_isotype_excluded": excluded_isotype,
        "reliable_only": bool(a.reliable_only),
        "n_fitted": len(keep),
        "outcome": a.outcome,
        "covariates_declared": DECLARED,
        "covariates_used": used,
        "covariates_omitted": sorted(set(DECLARED) - set(used)),
        "omission_is_a_hypothesis_change": bool(set(DECLARED) - set(used)),
        "intercept": float(coef[0]),
        "coefficients": {("log10_mean_count" if c == "mean_count" else c): float(v)
                         for c, v in zip(used, coef[1:])},
        "r2": r2,
        "resid_sd": float(resid.std(ddof=len(used) + 1)),
        "marginal_spearman_vs_outcome": {
            ("log10_mean_count" if c == "mean_count" else c): spearman(X[:, j], y)
            for j, c in enumerate(used)
        },
        "dropped_by_ceiling_normalisation": [{"feature": f, "repeat_gain": d} for f, d in dropped_outcome],
    }
    with open(a.out_prefix + "_summary.json", "w") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps({k: summary[k] for k in
                      ("n_fitted", "outcome", "covariates_used", "covariates_omitted", "r2", "resid_sd")}, indent=1))
    print(f"wrote {out_tsv} and {a.out_prefix}_summary.json")


if __name__ == "__main__":
    main()
