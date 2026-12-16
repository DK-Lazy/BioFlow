#!/usr/bin/env python3
"""p3 — the two quantities p2 lacked: the reliability of the ceiling-normalised
estimator, and its within-site null.

Pre-registration: review/p3_prereg_per_draw_20261216.md
Amendment 01:     review/p3_amendment_01_20261216.md  (ratios pool by arithmetic mean,
                  not Fisher z; written blind, while Kaggle version #6 was still running)

Inputs, all frozen or retrieved verbatim:
  --per-draw        p3_per_draw.tsv from Kaggle fork-of-x9-pool v6
  --totalvi-pooled  cross_cohort_liability/results/x9_per_marker_S.tsv
  --totalvi-per-draw cross_cohort_liability/results/x9_draw_consistency_S.tsv
Outputs: p3_normalised.tsv, p3_summary.json.  CPU, no network.
"""
import argparse, json, os
import numpy as np
from scipy.stats import spearmanr

# ---- pre-registered constants ----------------------------------------------------
CEILING_FLOOR = 0.10
MIN_USABLE_DRAWS = 4
MAX_GUARD_DROP = 25
N_BOOT = 10_000
BOOT_SEED = 20261216
HI, LO = 0.40, 0.15
CONSTRUCT_GATE = 0.30
STABILITY_GATE = 0.30
NULL_GATE = 0.30            # null-contrast CI lower bound above this -> no verdict
REL_TV_FROZEN = 0.9646618221826307
P2_RHO_RAW_FROZEN = 0.36870824271635416
# p1's reliability procedure, copied unchanged
MIN_PAIR_MARKERS, MIN_USABLE_PAIRS = 50, 10


def read_tsv_nocomment(path):
    rows, header = [], None
    with open(path) as fh:
        for line in fh:
            if line.startswith("#"):
                continue
            p = line.rstrip("\n").split("\t")
            if header is None:
                header = p
                continue
            if p and p[0]:
                rows.append(p)
    return header, rows


def mean_pairwise_rho(mat):
    n = mat.shape[0]
    vals, used, dropped = [], 0, []
    for i in range(n):
        for j in range(i + 1, n):
            ok = np.isfinite(mat[i]) & np.isfinite(mat[j])
            dropped.append(int((~ok).sum()))
            if int(ok.sum()) < MIN_PAIR_MARKERS:
                vals.append(float("nan"))
                continue
            vals.append(float(spearmanr(mat[i][ok], mat[j][ok]).statistic))
            used += 1
    if used < MIN_USABLE_PAIRS:
        return float("nan"), vals, used, dropped
    return float(np.nanmean(vals)), vals, used, dropped


def reliability(mat):
    rbar, vals, used, dropped = mean_pairwise_rho(mat)
    if not np.isfinite(rbar):
        return float("nan"), rbar, used, dropped
    n = mat.shape[0]
    sb = float(n * rbar / (1.0 + (n - 1) * rbar)) if rbar > -1.0 / (n - 1) else float("nan")
    return sb, rbar, used, dropped


def fisher_pool(v):
    v = np.asarray(v, dtype=float)
    v = v[np.isfinite(v)]
    if v.size == 0:
        return float("nan")
    return float(np.tanh(np.nanmean(np.arctanh(np.clip(v, -0.999999, 0.999999)))))


def sp(a, b):
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 3:
        return float("nan")
    return float(spearmanr(a[ok], b[ok]).statistic)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-draw", required=True)
    ap.add_argument("--totalvi-pooled", required=True)
    ap.add_argument("--totalvi-per-draw", required=True)
    ap.add_argument("--outdir", default=".")
    a = ap.parse_args()

    # ---- totalVI side, frozen ----------------------------------------------------
    ph, prows = read_tsv_nocomment(a.totalvi_pooled)
    markers = [r[ph.index("marker")] for r in prows]
    gcol = lambda c: np.array([float(r[ph.index(c)]) for r in prows])
    r_y1, d_site_tv, d_within_tv = gcol("r_y1_covid"), gcol("d_site"), gcol("d_within_site")
    M = len(markers)

    dh, drows = read_tsv_nocomment(a.totalvi_per_draw)
    dmark = [r[dh.index("marker")] for r in drows]
    assert dmark == markers, "per-draw totalVI marker order differs from pooled"
    D_tv = np.array([[float(r[dh.index(f"d_site_seed{s}")]) for r in drows] for s in range(6)])

    # ---- model-free per-draw side, retrieved from Kaggle v6 ----------------------
    kh, krows = read_tsv_nocomment(a.per_draw)
    ix = {c: kh.index(c) for c in ("draw", "set", "marker", "r", "ceiling")}
    sets = ("S_B", "S_D", "T")
    pos = {m: j for j, m in enumerate(markers)}
    R = {t: np.full((6, M), np.nan) for t in sets}
    C = {t: np.full((6, M), np.nan) for t in sets}
    seen = 0
    for row in krows:
        t = row[ix["set"]]
        m = row[ix["marker"]]
        if t not in sets or m not in pos:
            continue
        i, j = int(row[ix["draw"]]), pos[m]
        R[t][i, j] = float(row[ix["r"]])
        C[t][i, j] = float(row[ix["ceiling"]])
        seen += 1
    expected = 6 * len(sets) * M
    assert seen == expected, f"per-draw table has {seen} usable rows, expected {expected}"

    # ---- ratios, with the pre-registered floor applied per marker-draw -----------
    N = {}
    for t in sets:
        ok = np.isfinite(R[t]) & np.isfinite(C[t]) & (C[t] >= CEILING_FLOOR)
        N[t] = np.where(ok, R[t] / np.where(C[t] == 0, np.nan, C[t]), np.nan)

    Dn = N["T"] - N["S_B"]          # (6, M) normalised site shift, per draw
    Wn = N["S_D"] - N["S_B"]        # (6, M) normalised within-site shift, per draw

    usable = np.isfinite(Dn).sum(axis=0)
    keep = usable >= MIN_USABLE_DRAWS
    dropped = [markers[j] for j in range(M) if not keep[j]]
    n_keep = int(keep.sum())

    # amendment 01: arithmetic mean across draws, NOT Fisher z
    pool = lambda mat: np.array([float(np.nanmean(mat[:, j])) if np.isfinite(mat[:, j]).any()
                                 else np.nan for j in range(mat.shape[1])])
    d_norm_site, d_norm_within = pool(Dn), pool(Wn)
    n_S_B_pooled = pool(N["S_B"])

    guard_blown = len(dropped) > MAX_GUARD_DROP
    K = np.where(keep)[0]

    # ---- gates and primary --------------------------------------------------------
    rel_norm, rbar_norm, used_norm, drop_norm = reliability(Dn[:, K])
    rel_tv_sub = reliability(D_tv[:, K])[0]
    construct = sp(n_S_B_pooled[K], r_y1[K])
    rho_raw = sp(d_norm_site[K], d_site_tv[K])
    denom = np.sqrt(max(rel_tv_sub, 0.0) * max(rel_norm, 0.0)) if np.isfinite(rel_norm) else 0.0
    rho_corr = float(rho_raw / denom) if denom > 0 else float("nan")

    brng = np.random.default_rng(BOOT_SEED)
    boot = np.empty(N_BOOT)
    for b in range(N_BOOT):
        s = K[brng.integers(0, n_keep, n_keep)]
        rr = sp(d_norm_site[s], d_site_tv[s])
        rt, rm = reliability(D_tv[:, s])[0], reliability(Dn[:, s])[0]
        if not (np.isfinite(rr) and np.isfinite(rt) and np.isfinite(rm)):
            boot[b] = np.nan
            continue
        dn = np.sqrt(max(rt, 0.0) * max(rm, 0.0))
        boot[b] = rr / dn if dn > 0 else np.nan
    ci = ([float(np.nanpercentile(boot, 2.5)), float(np.nanpercentile(boot, 97.5))]
          if np.isfinite(boot).any() else [float("nan")] * 2)
    n_skipped = int(np.isnan(boot).sum())

    # ---- null gate -----------------------------------------------------------------
    null_rho = sp(d_norm_within[K], d_within_tv[K])
    nrng = np.random.default_rng(BOOT_SEED)
    nb = np.empty(N_BOOT)
    for b in range(N_BOOT):
        s = K[nrng.integers(0, n_keep, n_keep)]
        nb[b] = sp(d_norm_within[s], d_within_tv[s])
    null_ci = ([float(np.nanpercentile(nb, 2.5)), float(np.nanpercentile(nb, 97.5))]
               if np.isfinite(nb).any() else [float("nan")] * 2)

    # ---- p2's pooling order, for the side-by-side the amendment requires ----------
    r_pool = {t: np.array([fisher_pool(R[t][:, j]) for j in range(M)]) for t in sets}
    c_pool = {t: np.array([float(np.nanmean(C[t][:, j])) for j in range(M)]) for t in sets}
    d_p2order = r_pool["T"] / c_pool["T"] - r_pool["S_B"] / c_pool["S_B"]
    rho_p2order = sp(d_p2order, d_site_tv)

    # ---- verdict --------------------------------------------------------------------
    if guard_blown:
        verdict = "ratio_guard_removed_too_many"
    elif not (np.isfinite(rel_norm) and np.isfinite(rho_corr)):
        verdict = "primary_not_computable_reliability_undefined"
    elif np.isfinite(null_ci[0]) and null_ci[0] > NULL_GATE:
        verdict = "null_contrast_too_high"
    elif construct < CONSTRUCT_GATE:
        verdict = "construct_gate_failed"
    elif rel_norm < STABILITY_GATE:
        verdict = "normalised_estimator_too_unstable_to_decide"
    elif ci[0] > HI:
        verdict = "reranking_survives_depth_normalisation"
    elif ci[1] < LO:
        verdict = "reranking_is_capture_depth"
    else:
        verdict = "depth_decomposition_inconclusive"

    summary = {
        "prereg": "review/p3_prereg_per_draw_20261216.md",
        "amendment": "review/p3_amendment_01_20261216.md",
        "n_markers_total": M, "n_markers_primary": n_keep,
        "ratio_guard": {"ceiling_floor": CEILING_FLOOR, "min_usable_draws": MIN_USABLE_DRAWS,
                        "max_drop": MAX_GUARD_DROP, "n_dropped": len(dropped),
                        "dropped_markers": dropped,
                        "usable_draws_min": int(usable.min()),
                        "usable_draws_median": float(np.median(usable))},
        "gates": {"construct_spearman": construct, "construct_gate": CONSTRUCT_GATE,
                  "reliability_normalised": rel_norm, "stability_gate": STABILITY_GATE,
                  "mean_pairwise_rho_normalised": rbar_norm,
                  "usable_draw_pairs_normalised": used_norm,
                  "markers_dropped_per_pair": drop_norm,
                  "null_gate": NULL_GATE},
        "primary": {"rho_raw": rho_raw, "rho_corrected": rho_corr, "ci95_corrected": ci,
                    "reliability_totalvi_on_primary_set": rel_tv_sub,
                    "reliability_totalvi_frozen_all_markers": REL_TV_FROZEN,
                    "n_boot": N_BOOT, "boot_seed": BOOT_SEED,
                    "boot_resamples_skipped": n_skipped,
                    "thresholds": {"high": HI, "low": LO}},
        "null_contrast": {"rho": null_rho, "ci95": null_ci,
                          "gate": NULL_GATE,
                          "p1_unnormalised_null_frozen": 0.07724485197593997},
        "pooling_order_comparison": {
            "p3_order_per_draw_ratio_then_mean_rho_raw": rho_raw,
            "p2_order_pooled_r_over_pooled_ceiling_rho_raw": rho_p2order,
            "p2_frozen_value": P2_RHO_RAW_FROZEN},
        "secondary": {
            "mean_d_norm_site": float(np.nanmean(d_norm_site[K])),
            "mean_abs_d_norm_site": float(np.nanmean(np.abs(d_norm_site[K]))),
            "p1_reliability_model_free_frozen": 0.9753458531516007,
            "mean_ceiling_shift_S_D_minus_S_B": float(np.nanmean(
                c_pool["S_D"] - c_pool["S_B"])),
            "n_ceiling_shift_S_D_positive": int(np.nansum(
                (c_pool["S_D"] - c_pool["S_B"]) > 0)),
            "mean_ceiling_shift_T_minus_S_B": float(np.nanmean(
                c_pool["T"] - c_pool["S_B"]))},
        "verdict": verdict,
    }
    os.makedirs(a.outdir, exist_ok=True)
    with open(os.path.join(a.outdir, "p3_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2, sort_keys=True)

    with open(os.path.join(a.outdir, "p3_normalised.tsv"), "w") as fh:
        fh.write("# p3 ceiling-normalised per-marker decomposition.\n")
        fh.write(f"# PRIMARY rho_raw {rho_raw:+.7f} rho_corrected {rho_corr:+.7f} "
                 f"CI [{ci[0]:+.7f}, {ci[1]:+.7f}] on {n_keep} markers VERDICT {verdict}\n")
        fh.write(f"# rel_normalised {rel_norm:+.7f} rel_totalvi_subset {rel_tv_sub:+.7f} "
                 f"construct {construct:+.7f} null {null_rho:+.7f} "
                 f"CI [{null_ci[0]:+.7f}, {null_ci[1]:+.7f}]\n")
        fh.write("# columns: marker usable_draws n_S_B_pooled d_norm_site d_norm_within "
                 "d_site_totalvi d_within_site_totalvi in_primary\n")
        fh.write("marker\tusable_draws\tn_S_B_pooled\td_norm_site\td_norm_within\t"
                 "d_site_totalvi\td_within_site_totalvi\tin_primary\n")
        for j, m in enumerate(markers):
            fh.write(f"{m}\t{int(usable[j])}\t{n_S_B_pooled[j]:+.6f}\t{d_norm_site[j]:+.6f}\t"
                     f"{d_norm_within[j]:+.6f}\t{d_site_tv[j]:+.6f}\t{d_within_tv[j]:+.6f}\t"
                     f"{1 if keep[j] else 0}\n")

    print(json.dumps({k: summary[k] for k in
                      ("ratio_guard", "gates", "primary", "null_contrast",
                       "pooling_order_comparison", "secondary", "verdict")},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
