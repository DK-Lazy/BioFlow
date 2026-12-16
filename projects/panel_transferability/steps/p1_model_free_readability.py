#!/usr/bin/env python3
"""p1: the same per-marker site shift, measured by an estimator that cannot transfer.

Pre-registration: review/p1_prereg_model_free_20261216.md. Read it before reading any number
this script prints; the thresholds and the two gates were fixed before it was ever run.

totalVI's per-marker site shift is a difference between two FITTED models' scores. This
script measures a readability that has no reference set and no fit at all --

    r_MF(Q)_m = Spearman( log1p(sum of cognate transcripts of marker m), log1p(ADT_m) )
                over the cells of query set Q

-- on exactly the donor sets x9 used, and asks whether it re-ranks the same markers the same
way. Marker membership and cognate assignment are NOT decided here: they are imported from
x2_totalvi_imputability, the same source of truth x9 used.

Everything frozen is checked before anything new is computed: the pooled totalVI profile
correlations are recomputed from the frozen per-marker table and must reproduce the verdict,
or the run exits non-zero without writing.
"""
import argparse, json, os, sys, time
import numpy as np

T0 = time.time()
def log(m): print(f"[{time.time()-T0:7.1f}s] {m}", flush=True)

BOOT_SEED = 20261216
CELL_SEED = 20261216
N_BOOT = 10_000
CONSTRUCT_GATE = 0.30
STABILITY_GATE = 0.30
HI, LO = 0.40, 0.15
REL_TOTALVI_FROZEN = 0.9647          # x9_draw_consistency verdict, arm S
FROZEN_YARDSTICK, FROZEN_TEST = 0.9824938, 0.6699289
TOL = 1e-4


def read_tsv_nocomment(path):
    rows, header = [], None
    with open(path) as fh:
        for ln in fh:
            if ln.startswith("#"):
                continue
            f = ln.rstrip("\n").split("\t")
            if header is None:
                header = f
            else:
                rows.append(f)
    return header, rows


def fisher_pool(rs):
    """Pool correlations across draws through Fisher z. x9_pool.py's estimator."""
    z = np.arctanh(np.clip(np.asarray(rs, float), -0.999999, 0.999999))
    return float(np.tanh(np.nanmean(z)))


MIN_PAIR_MARKERS = 50
MIN_USABLE_PAIRS = 10


def mean_pairwise_rho(mat):
    """mat is (n_draws, n_markers). Mean Spearman over all distinct draw pairs.

    Amendment 01 (review/p1_amendment_01_20261216.md): PAIRWISE-COMPLETE. A marker whose
    model-free r is undefined in a draw (constant cognate sum or constant ADT across that
    query set) makes that draw's entry nan. Each pair is therefore correlated over the
    markers defined in BOTH its draws; a pair with fewer than MIN_PAIR_MARKERS of them
    contributes nothing. Before this, one nan entry made every pair touching that draw nan
    and the whole reliability undefined, which is what voided run v4.
    """
    from scipy.stats import spearmanr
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


def spearman_brown(rbar, n):
    return float(n * rbar / (1.0 + (n - 1) * rbar)) if rbar > -1.0 / (n - 1) else float("nan")


def reliability(mat):
    rbar, vals, used, dropped = mean_pairwise_rho(mat)
    if not np.isfinite(rbar):
        return float("nan"), rbar, vals, used, dropped
    return spearman_brown(rbar, mat.shape[0]), rbar, vals, used, dropped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--x1-dir", default="/kaggle/input/x1")
    ap.add_argument("--crosswalk", required=True)
    ap.add_argument("--x2-steps", required=True,
                    help="directory holding x2_totalvi_imputability.py (marker decisions)")
    ap.add_argument("--draws", required=True, help="p0's x9_draws.json, frozen")
    ap.add_argument("--totalvi-pooled", required=True, help="x9_per_marker_S.tsv, frozen")
    ap.add_argument("--totalvi-per-draw", required=True,
                    help="x9_draw_consistency_S.tsv, frozen")
    ap.add_argument("--donor-key", default="patient_id")
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--per-draw-out", default=None,
                    help="p3: also write the per-draw r and ceiling for every set and marker "
                         "to this path. Adds an output file; changes nothing else. The run's "
                         "own p1 outputs must stay byte-identical to the frozen ones.")
    ap.add_argument("--no-cell-floor", action="store_true",
                    help="sensitivity: score every cell of each query set, uncut")
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    sys.path.insert(0, os.path.abspath(a.x2_steps))
    import x2_totalvi_imputability as x2
    from scipy.stats import spearmanr

    # ---------------------------------------------------------------- frozen inputs first
    ph, prows = read_tsv_nocomment(a.totalvi_pooled)
    markers = [r[ph.index("marker")] for r in prows]
    gcol = lambda n: np.array([float(r[ph.index(n)]) for r in prows])
    r_y1, r_y2, r_test = gcol("r_y1_covid"), gcol("r_y2_covid"), gcol("r_test")
    d_site_tv, d_within_tv = gcol("d_site"), gcol("d_within_site")
    yard = float(spearmanr(r_y1, r_y2).statistic)
    test = float(spearmanr(r_y1, r_test).statistic)
    log(f"frozen check: yardstick {yard:+.7f} (want {FROZEN_YARDSTICK:+.7f}), "
        f"test {test:+.7f} (want {FROZEN_TEST:+.7f}), gap {yard - test:+.7f}")
    if abs(yard - FROZEN_YARDSTICK) > TOL or abs(test - FROZEN_TEST) > TOL:
        raise SystemExit("the frozen per-marker table does not reproduce x9's verdict; "
                         "the input is not the run this script is written against")
    assert np.allclose(d_site_tv, r_test - r_y1, atol=1e-6)
    assert np.allclose(d_within_tv, r_y2 - r_y1, atol=1e-6)

    dh, drows = read_tsv_nocomment(a.totalvi_per_draw)
    assert [r[0] for r in drows] == markers, "per-draw and pooled marker orders differ"
    seeds_tv = sorted({int(c.split("seed")[1]) for c in dh if c.startswith("d_site_seed")})
    D_tv = np.array([[float(r[dh.index(f"d_site_seed{s}")]) for r in drows]
                     for s in seeds_tv])
    W_tv = np.array([[float(r[dh.index(f"d_within_seed{s}")]) for r in drows]
                     for s in seeds_tv])
    rel_tv, rbar_tv, _, used_tv, _ = reliability(D_tv)
    log(f"totalVI arm-S shift reliability recomputed: mean pairwise rho {rbar_tv:+.4f}, "
        f"Spearman-Brown {rel_tv:+.4f} (frozen verdict {REL_TOTALVI_FROZEN:+.4f})")
    if abs(rel_tv - REL_TOTALVI_FROZEN) > 1e-3:
        raise SystemExit("the per-draw table does not reproduce the frozen reliability")

    draws = json.load(open(a.draws))
    assert draws["arm"] == "S", "p1's primary is arm S only"
    assert sorted(r["seed"] for r in draws["draws"]) == seeds_tv, \
        "the frozen draws and the frozen per-draw shifts disagree on which seeds exist"
    log(f"draws: K={draws['K'][0]} site_A={draws['sites']['A']} site_B={draws['sites']['B']}")

    # ---------------------------------------------------------------- the cohort itself
    adt_names, gene_names = x2.read_feature_names(a.x1_dir)
    meta_path = os.path.join(a.x1_dir, "cell_meta.tsv")
    mh, n_meta, _ = x2.scan_meta(meta_path, [a.donor_key])
    donor = np.empty(n_meta, dtype=object)
    with open(meta_path) as fh:
        fh.readline()
        i_d = mh.index(a.donor_key)
        for i, ln in enumerate(fh):
            donor[i] = ln.rstrip("\n").split("\t")[i_d]
    adt, genes = x2.load_matrices(a.x1_dir, n_meta, adt_names, gene_names)

    table = {t["marker"]: t for t in
             x2.build_marker_table(a.crosswalk, adt_names, gene_names)}
    gi = {g: i for i, g in enumerate(gene_names)}
    ai = {m: i for i, m in enumerate(adt_names)}
    cog, kidx = [], []
    for m in markers:
        t = table.get(m)
        if t is None or t["status"] != "included":
            raise SystemExit(f"{m} is in the frozen table but not included by x2's rules; "
                             "the marker partition has drifted and the comparison is void")
        cog.append(np.array([gi[g] for g in t["genes"]], dtype=np.int64))
        kidx.append(ai[m])
    kidx = np.array(kidx)
    log(f"{len(markers)} markers, cognate sets of size "
        f"{min(len(c) for c in cog)}-{max(len(c) for c in cog)}")

    # ---------------------------------------------------------------- the estimator
    undefined = []

    def r_mf(mask, rng, tag=""):
        g = genes[mask]
        prot = adt[mask][:, kidx]
        out_r, out_c = np.empty(len(markers)), np.empty(len(markers))
        for j, cols in enumerate(cog):
            x = np.log1p(np.asarray(g[:, cols].sum(axis=1)).ravel())
            y = np.log1p(prot[:, j])
            if x.min() == x.max() or y.min() == y.max():
                out_r[j] = np.nan
                undefined.append((tag, markers[j],
                                  "constant cognate sum" if x.min() == x.max()
                                  else "constant ADT"))
            else:
                out_r[j] = float(spearmanr(x, y).statistic)
            out_c[j] = x2.ceiling(prot[:, j], rng)[0]
        return out_r, out_c

    sets = ("S_B", "S_D", "T")
    per_draw = {t: [] for t in sets}
    per_draw_ceil = {t: [] for t in sets}
    cellcounts = []
    for rec in sorted(draws["draws"], key=lambda r: r["seed"]):
        s = rec["seed"]
        rng = np.random.default_rng(CELL_SEED + s)
        floor = int(rec["n_common_query_cells"])
        got = {}
        for t in sets:
            dset = set(rec["subsets"][t])
            mask = np.fromiter((d in dset for d in donor), bool, len(donor))
            idx = np.flatnonzero(mask)
            if not a.no_cell_floor and len(idx) > floor:
                keep = rng.choice(idx, size=floor, replace=False)
                mask = np.zeros_like(mask); mask[keep] = True
            elif not a.no_cell_floor and len(idx) < floor:
                raise SystemExit(f"draw {s} set {t}: {len(idx)} cells < x9's floor {floor}")
            got[t] = int(mask.sum())
            r, c = r_mf(mask, rng, f"draw{s}/{t}")
            per_draw[t].append(r)
            per_draw_ceil[t].append(c)
        cellcounts.append({"seed": s, "floor": floor, **got})
        log(f"draw {s}: " + ", ".join(f"{t}={got[t]:,}" for t in sets) +
            f" (x9 floor {floor:,})")

    P = {t: np.array(per_draw[t]) for t in sets}          # (6, M)
    pooled = {t: np.array([fisher_pool(P[t][:, j]) for j in range(len(markers))])
              for t in sets}
    d_mf_site = pooled["T"] - pooled["S_B"]
    d_mf_within = pooled["S_D"] - pooled["S_B"]
    D_mf = P["T"] - P["S_B"]
    W_mf = P["S_D"] - P["S_B"]
    rel_mf, rbar_mf, _, used_mf, drop_mf = reliability(D_mf)
    log(f"model-free shift reliability: mean pairwise rho {rbar_mf:+.4f}, "
        f"Spearman-Brown {rel_mf:+.4f}")

    # ---------------------------------------------------------------- gates and primary
    construct = float(spearmanr(pooled["S_B"], r_y1).statistic)
    rho_raw = float(spearmanr(d_site_tv, d_mf_site).statistic)
    denom = np.sqrt(max(rel_tv, 0.0) * max(rel_mf, 0.0))
    rho_corr = float(rho_raw / denom) if denom > 0 else float("nan")

    boot = np.empty(N_BOOT)
    brng = np.random.default_rng(BOOT_SEED)
    M = len(markers)
    for b in range(N_BOOT):
        s = brng.integers(0, M, M)
        rr = float(spearmanr(d_site_tv[s], d_mf_site[s]).statistic)
        rt = reliability(D_tv[:, s])[0]
        rm = reliability(D_mf[:, s])[0]
        if not (np.isfinite(rt) and np.isfinite(rm)):
            boot[b] = np.nan
            continue
        dn = np.sqrt(max(rt, 0.0) * max(rm, 0.0))
        boot[b] = rr / dn if dn > 0 else np.nan
    ci = ([float(np.nanpercentile(boot, 2.5)), float(np.nanpercentile(boot, 97.5))]
          if np.isfinite(boot).any() else [float("nan"), float("nan")])

    n_skipped = int(np.isnan(boot).sum())
    if not (np.isfinite(rel_mf) and np.isfinite(rho_corr)):
        verdict = "primary_not_computable_reliability_undefined"
    elif construct < CONSTRUCT_GATE:
        verdict = "construct_gate_failed"
    elif rel_mf < STABILITY_GATE:
        verdict = "model_free_estimator_too_unstable_to_decide"
    elif ci[0] > HI:
        verdict = "reranking_is_in_the_cells"
    elif ci[1] < LO:
        verdict = "reranking_not_recoverable_model_free"
    else:
        verdict = "inconclusive"

    # ---------------------------------------------------------------- secondaries
    yard_mf = float(spearmanr(pooled["S_B"], pooled["S_D"]).statistic)
    test_mf = float(spearmanr(pooled["S_B"], pooled["T"]).statistic)
    null_rho = float(spearmanr(d_within_tv, d_mf_within).statistic)
    ceil_pooled = {t: np.array([float(np.nanmean(np.array(per_draw_ceil[t])[:, j]))
                                for j in range(M)]) for t in sets}
    ceil_shift = ceil_pooled["T"] - ceil_pooled["S_B"]

    summary = {
        "prereg": "review/p1_prereg_model_free_20261216.md",
        "cell_floor_applied": not a.no_cell_floor,
        "n_markers": M, "seeds": seeds_tv, "cells": cellcounts,
        "gates": {"construct_spearman_rMF_SB_vs_r_y1": construct,
                  "construct_gate": CONSTRUCT_GATE,
                  "reliability_model_free": rel_mf, "stability_gate": STABILITY_GATE,
                  "mean_pairwise_rho_model_free": rbar_mf,
                  "usable_draw_pairs_model_free": used_mf,
                  "usable_draw_pairs_totalvi": used_tv,
                  "markers_dropped_per_pair_model_free": drop_mf,
                  "undefined_marker_draws": [list(u) for u in undefined],
                  "pooled_d_mf_site_nan": int(np.isnan(d_mf_site).sum())},
        "primary": {"rho_raw": rho_raw, "rho_corrected": rho_corr,
                    "ci95_corrected": ci, "reliability_totalvi": rel_tv,
                    "n_boot": N_BOOT, "boot_seed": BOOT_SEED,
                    "boot_resamples_skipped": n_skipped,
                    "ci_unreliable": bool(n_skipped > 0.05 * N_BOOT),
                    "thresholds": {"high": HI, "low": LO}, "verdict": verdict},
        "secondary": {
            "gap_model_free": yard_mf - test_mf,
            "yardstick_model_free": yard_mf, "test_model_free": test_mf,
            "gap_totalvi_frozen": yard - test,
            "mean_d_mf_site": float(np.mean(d_mf_site)),
            "mean_abs_d_mf_site": float(np.mean(np.abs(d_mf_site))),
            "mean_abs_d_mf_within": float(np.mean(np.abs(d_mf_within))),
            "null_contrast_spearman": null_rho,
            "spearman_ceiling_shift_vs_d_mf_site":
                float(spearmanr(ceil_shift, d_mf_site).statistic),
            "spearman_ceiling_shift_vs_d_site_totalvi":
                float(spearmanr(ceil_shift, d_site_tv).statistic)},
    }
    with open(os.path.join(a.outdir, "p1_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2, sort_keys=True)

    tsv = os.path.join(a.outdir, "p1_model_free_S.tsv")
    with open(tsv, "w") as fh:
        fh.write("# p1 model-free per-marker readability on x9 arm-S donor sets.\n")
        fh.write(f"# PRIMARY rho_raw {rho_raw:+.7f} rho_corrected {rho_corr:+.7f} "
                 f"CI [{ci[0]:+.7f}, {ci[1]:+.7f}] VERDICT {verdict}\n")
        fh.write(f"# rel_totalvi {rel_tv:+.7f} rel_model_free {rel_mf:+.7f} "
                 f"construct {construct:+.7f}\n")
        fh.write("# columns: marker r_mf_S_B r_mf_S_D r_mf_T d_mf_within d_mf_site "
                 "d_site_totalvi ceiling_S_B ceiling_T\n")
        fh.write("marker\tr_mf_S_B\tr_mf_S_D\tr_mf_T\td_mf_within\td_mf_site\t"
                 "d_site_totalvi\tceiling_S_B\tceiling_T\n")
        for j, m in enumerate(markers):
            fh.write(f"{m}\t{pooled['S_B'][j]:+.6f}\t{pooled['S_D'][j]:+.6f}\t"
                     f"{pooled['T'][j]:+.6f}\t{d_mf_within[j]:+.6f}\t{d_mf_site[j]:+.6f}\t"
                     f"{d_site_tv[j]:+.6f}\t{ceil_pooled['S_B'][j]:+.6f}\t"
                     f"{ceil_pooled['T'][j]:+.6f}\n")

    # ------------------------------------------------- p3: per-draw emission only
    # Pre-registered in review/p3_prereg_per_draw_20261216.md.  This block writes an
    # ADDITIONAL file.  It does not touch pooled, d_mf_site, the primary, the verdict,
    # or either p1 output, so a re-run with this flag must reproduce the frozen
    # p1_model_free_S.tsv and p1_summary.json byte for byte.  That is p3's identity gate.
    if a.per_draw_out:
        with open(a.per_draw_out, "w") as fh:
            fh.write("# p3 per-draw model-free readability and ceiling, x9 arm-S donor sets.\n")
            fh.write("# Emitted by p1_model_free_readability.py --per-draw-out; the estimator, "
                     "seeds and pooling are p1's, unchanged.\n")
            fh.write(f"# draws {len(seeds_tv)}  sets {','.join(sets)}  markers {M}\n")
            fh.write("# columns: draw set marker r ceiling\n")
            fh.write("draw\tset\tmarker\tr\tceiling\n")
            for t in sets:
                R = np.array(per_draw[t])
                C = np.array(per_draw_ceil[t])
                for i in range(R.shape[0]):
                    for j, m in enumerate(markers):
                        fh.write(f"{i}\t{t}\t{m}\t{R[i, j]:+.6f}\t{C[i, j]:+.6f}\n")
        log(f"p3 per-draw table written: {a.per_draw_out}")

    log("=" * 78)
    log(f"construct gate  {construct:+.4f}  (needs > {CONSTRUCT_GATE})")
    log(f"stability gate  rel_MF {rel_mf:+.4f}  (needs > {STABILITY_GATE})")
    log(f"PRIMARY  rho_raw {rho_raw:+.4f}  rho_corrected {rho_corr:+.4f}  "
        f"CI [{ci[0]:+.4f}, {ci[1]:+.4f}]")
    log(f"VERDICT  {verdict}")
    log(f"usable draw pairs: model-free {used_mf}/15, totalVI {used_tv}/15; "
        f"bootstrap resamples skipped {n_skipped}/{N_BOOT}; "
        f"undefined marker-draws {len(undefined)}")
    for u in undefined:
        log(f"   undefined: {u[0]} {u[1]} ({u[2]})")
    log(f"secondary: model-free gap {yard_mf - test_mf:+.4f} "
        f"(totalVI {yard - test:+.4f}); mean d {np.mean(d_mf_site):+.4f} vs "
        f"mean |d| {np.mean(np.abs(d_mf_site)):+.4f}; null contrast {null_rho:+.4f}")
    log("=" * 78)
    log(f"wrote {tsv} and p1_summary.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
