#!/usr/bin/env python3
"""p2 — is the cross-site re-ranking a capture-depth effect?

Pre-registration: review/p2_prereg_depth_20261216.md
Inputs: results/p1_model_free_S.tsv (frozen, read-only).  No network, no Kaggle, CPU only.
Outputs: results/p2_depth.tsv, results/p2_summary.json

Nothing in results/ is rewritten.  The TSV's own %+.6f field width is carried as-is.
"""
import json, sys, pathlib
import numpy as np
from scipy.stats import spearmanr, rankdata

HERE = pathlib.Path(__file__).resolve().parents[1]
TSV = HERE / "results" / "p1_model_free_S.tsv"

# --- pre-registered constants, all fixed before any p2 number existed --------------
CEILING_FLOOR = 0.10          # ratio guard
MAX_GUARD_DROP = 25           # > this many dropped => no verdict
N_BOOT = 10_000
BOOT_SEED = 20261216          # p1's seed, reused deliberately
HI, LO = 0.40, 0.15           # verdict thresholds on the CI
# frozen p1 secondaries that p2 must reproduce from the TSV (identity check)
FROZEN_CEIL_VS_DMF = 0.6533631144810831
FROZEN_CEIL_VS_DTOTALVI = 0.6827915907443328
IDENTITY_TOL = 1e-4           # TSV is rounded to 6 dp; anything beyond this is a fault


def load():
    rows, header = [], None
    for line in TSV.read_text().splitlines():
        if line.startswith("#"):
            continue
        parts = line.split("\t")
        if header is None:
            header = parts
            continue
        rows.append(parts)
    idx = {c: i for i, c in enumerate(header)}
    markers = [r[idx["marker"]] for r in rows]
    col = lambda c: np.array([float(r[idx[c]]) for r in rows])
    return markers, {c: col(c) for c in header if c != "marker"}


def partial_spearman(x, y, z):
    """Spearman partial correlation of x,y controlling z: residualise ranks on rank(z)."""
    rx, ry, rz = rankdata(x), rankdata(y), rankdata(z)
    Z = np.column_stack([np.ones_like(rz), rz])
    res = lambda v: v - Z @ np.linalg.lstsq(Z, v, rcond=None)[0]
    ex, ey = res(rx), res(ry)
    denom = np.sqrt((ex @ ex) * (ey @ ey))
    return float(ex @ ey / denom) if denom > 0 else float("nan")


def boot_ci(fn, n, rng):
    """Percentile bootstrap over markers.  Returns (lo, hi, n_skipped)."""
    vals, skipped = [], 0
    for _ in range(N_BOOT):
        s = rng.integers(0, n, n)
        v = fn(s)
        if v is None or not np.isfinite(v):
            skipped += 1
            continue
        vals.append(v)
    if not vals:
        return float("nan"), float("nan"), skipped
    a = np.asarray(vals)
    return float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5)), skipped


def label(lo, hi):
    if not (np.isfinite(lo) and np.isfinite(hi)):
        return "undefined_ci"
    if lo > HI:
        return "survives_depth"
    if hi < LO:
        return "is_depth"
    return "inconclusive"


def main():
    markers, c = load()
    n_all = len(markers)
    ceiling_shift = c["ceiling_T"] - c["ceiling_S_B"]
    d_mf = c["d_mf_site"]
    d_tv = c["d_site_totalvi"]

    # ---- identity check against the frozen p1 secondaries -------------------------
    id_dmf = float(spearmanr(ceiling_shift, d_mf).statistic)
    id_dtv = float(spearmanr(ceiling_shift, d_tv).statistic)
    dev_dmf = abs(id_dmf - FROZEN_CEIL_VS_DMF)
    dev_dtv = abs(id_dtv - FROZEN_CEIL_VS_DTOTALVI)
    identity_ok = bool(dev_dmf <= IDENTITY_TOL and dev_dtv <= IDENTITY_TOL)

    # ---- ratio guard --------------------------------------------------------------
    keep = (c["ceiling_S_B"] >= CEILING_FLOOR) & (c["ceiling_T"] >= CEILING_FLOOR)
    dropped = [markers[i] for i in range(n_all) if not keep[i]]
    n_kept = int(keep.sum())

    n_mf_S_B = c["r_mf_S_B"] / c["ceiling_S_B"]
    n_mf_T = c["r_mf_T"] / c["ceiling_T"]
    d_norm = n_mf_T - n_mf_S_B

    rng = np.random.default_rng(BOOT_SEED)

    # ---- primary: normalised shift vs frozen totalVI shift, guarded subset --------
    if len(dropped) > MAX_GUARD_DROP:
        primary = {"verdict_component": "ratio_guard_removed_too_many", "rho": None,
                   "ci95": [None, None], "boot_skipped": None, "n_markers": n_kept}
        prim_label = "ratio_guard_removed_too_many"
    else:
        pn, pt = d_norm[keep], d_tv[keep]
        rho_p = float(spearmanr(pn, pt).statistic)
        f = lambda s: (spearmanr(pn[s], pt[s]).statistic
                       if len(np.unique(pn[s])) > 1 and len(np.unique(pt[s])) > 1 else None)
        lo, hi, sk = boot_ci(f, n_kept, rng)
        prim_label = label(lo, hi)
        primary = {"verdict_component": prim_label, "rho": rho_p, "ci95": [lo, hi],
                   "boot_skipped": sk, "n_markers": n_kept}

    # ---- secondary 1: partial Spearman, all 107 markers, no ratio -----------------
    rho_part = partial_spearman(d_mf, d_tv, ceiling_shift)
    g = lambda s: partial_spearman(d_mf[s], d_tv[s], ceiling_shift[s])
    plo, phi, psk = boot_ci(g, n_all, rng)
    part_label = label(plo, phi)

    # ---- verdict, including the pre-declared disagreement rule --------------------
    if prim_label == "ratio_guard_removed_too_many":
        verdict = "ratio_guard_removed_too_many"
    elif prim_label == "undefined_ci" or part_label == "undefined_ci":
        verdict = "depth_decomposition_inconclusive"
    elif prim_label != part_label:
        verdict = "depth_decomposition_inconclusive"
    elif prim_label == "survives_depth":
        verdict = "reranking_survives_depth_normalisation"
    elif prim_label == "is_depth":
        verdict = "reranking_is_capture_depth"
    else:
        verdict = "depth_decomposition_inconclusive"
    if not identity_ok:
        verdict = "VOID_identity_check_failed"

    summary = {
        "prereg": "review/p2_prereg_depth_20261216.md",
        "inputs": {"tsv": str(TSV.relative_to(HERE)), "n_markers_total": n_all},
        "identity_check": {
            "ceiling_shift_vs_d_mf_site": {"recomputed": id_dmf, "frozen": FROZEN_CEIL_VS_DMF,
                                          "abs_dev": dev_dmf},
            "ceiling_shift_vs_d_site_totalvi": {"recomputed": id_dtv,
                                               "frozen": FROZEN_CEIL_VS_DTOTALVI,
                                               "abs_dev": dev_dtv},
            "tolerance": IDENTITY_TOL, "passed": identity_ok},
        "ratio_guard": {"ceiling_floor": CEILING_FLOOR, "max_drop": MAX_GUARD_DROP,
                        "n_dropped": len(dropped), "dropped_markers": dropped,
                        "n_kept": n_kept},
        "primary": primary,
        "secondary_partial": {"rho_partial": rho_part, "ci95": [plo, phi],
                              "boot_skipped": psk, "n_markers": n_all,
                              "verdict_component": part_label},
        "secondary_descriptive": {
            "mean_d_norm_site": float(np.mean(d_norm[keep])),
            "mean_abs_d_norm_site": float(np.mean(np.abs(d_norm[keep]))),
            "n_ceiling_shift_positive": int((ceiling_shift > 0).sum()),
            "n_ceiling_shift_negative": int((ceiling_shift < 0).sum()),
            "n_ceiling_shift_zero": int((ceiling_shift == 0).sum()),
            "mean_ceiling_shift": float(np.mean(ceiling_shift)),
            "p1_primary_rho_raw_for_reference": 0.7239659867944122},
        "boot": {"n_boot": N_BOOT, "seed": BOOT_SEED,
                 "note": "guard set fixed on all 107 markers; primary resamples the kept set"},
        "thresholds": {"high": HI, "low": LO},
        "verdict": verdict,
    }

    out = HERE / "results"
    with open(out / "p2_summary.json", "w") as fh:
        json.dump(summary, fh, indent=2, sort_keys=True)

    lines = [
        "# p2 depth decomposition, per marker.  Inputs frozen from p1; see PROVENANCE_p1_v5.md.",
        "# PRIMARY rho %+.7f CI [%+.7f, %+.7f] on %d markers  VERDICT %s" % (
            (primary["rho"] if primary["rho"] is not None else float("nan")),
            primary["ci95"][0] if primary["ci95"][0] is not None else float("nan"),
            primary["ci95"][1] if primary["ci95"][1] is not None else float("nan"),
            n_kept, verdict),
        "# PARTIAL rho %+.7f CI [%+.7f, %+.7f] on %d markers" % (rho_part, plo, phi, n_all),
        "# columns: marker ceiling_S_B ceiling_T ceiling_shift n_mf_S_B n_mf_T d_norm_site "
        "d_mf_site d_site_totalvi guard_kept",
        "\t".join(["marker", "ceiling_S_B", "ceiling_T", "ceiling_shift", "n_mf_S_B",
                   "n_mf_T", "d_norm_site", "d_mf_site", "d_site_totalvi", "guard_kept"]),
    ]
    for i, m in enumerate(markers):
        lines.append("\t".join([m] + ["%+.6f" % v for v in (
            c["ceiling_S_B"][i], c["ceiling_T"][i], ceiling_shift[i], n_mf_S_B[i],
            n_mf_T[i], d_norm[i], d_mf[i], d_tv[i])] + ["1" if keep[i] else "0"]))
    (out / "p2_depth.tsv").write_text("\n".join(lines) + "\n")

    print(json.dumps({k: summary[k] for k in
                      ("identity_check", "ratio_guard", "primary", "secondary_partial",
                       "secondary_descriptive", "verdict")}, indent=2, sort_keys=True))
    return 0 if identity_ok else 1


if __name__ == "__main__":
    sys.exit(main())
