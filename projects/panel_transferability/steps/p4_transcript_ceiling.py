#!/usr/bin/env python3
"""p4: the same split-half ceiling, computed on the TRANSCRIPT channel.

Pre-registration: review/p4_prereg_transcript_ceiling_20261222.md. Read it before reading any
number this script prints; the bound, the three gates and the six verdict strings were fixed
before it was ever run.

r_MF has two count channels. Paper 2's ceiling is a split-half of the ANTIBODY counts only
(p1_model_free_readability.py:204 calls the ceiling on `prot` and on nothing else), so the
transcript channel has never had a depth statistic of any kind -- limitation 5.9 of
manuscript/draft_v0.2.md. This script computes the identical ceiling on the summed cognate
TRANSCRIPT counts, per marker per query set per draw, and asks ONE descriptive question:

    is the transcript channel's capture depth a property of the collection SITE,
    or only of which donors happened to be drawn?

                              *** WHAT THIS SCRIPT DOES NOT DO ***

It does not ask whether the site re-ranking of readability survives depth normalisation. That
question has had two pre-registered looks (p2, p3), both `depth_decomposition_inconclusive`, and
p3's pre-registration forbids a third on these 107 markers. Accordingly this script:

  * forms NO ratio.  No readability is divided by anything.  `r_MF` is never loaded.
  * reads NONE of the columns d_site, d_within_site, d_mf_site, d_mf_within, d_norm_site,
    d_norm_within, r_test, r_y1_covid, r_y2_covid, r_mf_S_B, r_mf_S_D, r_mf_T.  Grep this file
    for any of them: the only occurrence is in this paragraph.
  * does not read the ADT ceiling AT ALL.  No antibody ceiling value is opened, held or
    compared at any point in this run: the post-verdict transcript-vs-ADT ceiling-shift
    descriptive that an earlier draft of this script carried was deleted before the single
    run (p4 amendment 01, 2026-12-22), so there is no code path to it.

The ceiling routine itself is IMPORTED from x2_totalvi_imputability, not reimplemented, so the
transcript channel is measured by exactly the operation that measured the antibody channel.
"""
import argparse, json, os, sys, time
import numpy as np

T0 = time.time()
def log(m): print(f"[{time.time()-T0:7.1f}s] {m}", flush=True)

# ---- fixed by review/p4_prereg_transcript_ceiling_20261222.md, before any p4 number existed ----
BOOT_SEED = 20261216          # p1/p2/p3's seed, reused so the resampling cannot be shopped
CELL_SEED = 20261216          # p1's cell-subsample seed and construction.  S_B's cells are
                              # p1's; after the panel's binomials on TRANSCRIPT counts the
                              # generator state leaves p1's, so S_D and T are an independent
                              # subsample at p1's floor from p1's donor sets -- see the
                              # corrected limitation in the prereg (amendment 02, F-3)
N_BOOT = 10_000
BOUND = 0.05                  # |CI| decision bound on the primary, anchored on ADT's within-site
                              # +0.0158: ~3x the measured donor-swap noise floor
HEADROOM_GATE = 0.95          # median pooled c_RNA above this -> saturated, no primary
MIN_DRAWS_PER_MARKER = 4      # of 6, in EVERY set
MAX_EXCLUDED = 25             # of 107
N_PANEL = 107                 # the panel length the prereg states ("25 of 107"), ASSERTED
K_EXPECTED = 10               # the prereg's K = 10 donor split, ASSERTED
MIN_PAIR_MARKERS = 50         # p1's reliability constants, for the secondary only
MIN_USABLE_PAIRS = 10
SETS = ("S_B", "S_D", "T")

VERDICTS = ("transcript_depth_is_a_site_property",
            "transcript_depth_shift_is_not_site_specific",
            "transcript_depth_site_effect_inconclusive",
            "transcript_ceiling_saturated_no_headroom",
            "transcript_ceiling_guard_removed_too_many",
            "draw_identity_failed")


def read_marker_order_only(path):
    """The panel order, and NOTHING else, out of the frozen p1 table.

    p4 needs the marker list and its order asserted against the frozen run. It must not be
    handed p1's numeric columns, so this reader returns the `marker` column alone and the rest
    of every row is discarded here rather than carried into main(). In particular it never
    returns ceiling_S_B / ceiling_T; no antibody ceiling value is read anywhere in this run.
    """
    header, names = None, []
    with open(path) as fh:
        for ln in fh:
            if ln.startswith("#"):
                continue
            f = ln.rstrip("\n").split("\t")
            if header is None:
                header = f
                if "marker" not in header:
                    raise SystemExit(f"{path} has no `marker` column; it has {header}")
                continue
            names.append(f[header.index("marker")])
    if not names:
        raise SystemExit(f"{path} holds no data rows")
    return names


def mean_pairwise_rho(mat):
    """p1's pairwise-complete across-draw agreement (p1_model_free_readability.py:62).

    Reproduced here rather than imported because p1's module takes a full argparse run to load.
    The constants and the nan policy are p1 amendment 01's, unchanged. SECONDARY ONLY in p4:
    the primary is a mean of differences, so nothing is disattenuated by this and nothing
    divides by it.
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
        return float("nan"), used, dropped
    return float(np.nanmean(vals)), used, dropped


def reliability(mat):
    rbar, used, dropped = mean_pairwise_rho(mat)
    if not np.isfinite(rbar) or rbar <= -1.0 / (mat.shape[0] - 1):
        return float("nan"), rbar, used, dropped
    n = mat.shape[0]
    return float(n * rbar / (1.0 + (n - 1) * rbar)), rbar, used, dropped


def describe(v):
    v = np.asarray(v, float)
    f = v[np.isfinite(v)]
    if f.size == 0:
        return {"n": 0, "mean": None, "median": None, "q25": None, "q75": None,
                "min": None, "max": None, "n_above_headroom_gate": 0}
    return {"n": int(f.size), "mean": float(f.mean()), "median": float(np.median(f)),
            "q25": float(np.percentile(f, 25)), "q75": float(np.percentile(f, 75)),
            "min": float(f.min()), "max": float(f.max()),
            "n_above_headroom_gate": int((f > HEADROOM_GATE).sum())}


def main():
    ap = argparse.ArgumentParser(
        description="p4: split-half ceiling on the summed cognate TRANSCRIPT counts. "
                    "CPU only. Run where the cohort counts are mounted.")
    ap.add_argument("--x1-dir", default="/kaggle/input/x1",
                    help="the cohort: adt_counts.npy, gene_subset_csr.npz, cell_meta.tsv, "
                         "the two feature tables")
    ap.add_argument("--crosswalk", required=True, help="our_panel_to_file.tsv")
    ap.add_argument("--x2-steps", required=True,
                    help="directory holding x2_totalvi_imputability.py -- the marker decisions "
                         "AND the ceiling routine this run reuses")
    ap.add_argument("--draws", required=True, help="p0's x9_draws.json, frozen")
    ap.add_argument("--panel-order", required=True,
                    help="results/p1_model_free_S.tsv, frozen. Only its `marker` column is read "
                         "for the panel-order assertion; see read_marker_order_only().")
    ap.add_argument("--donor-key", default="patient_id")
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--per-draw-out", default=None,
                    help="also write the per-draw transcript ceiling for every set and marker")
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    sys.path.insert(0, os.path.abspath(a.x2_steps))
    import x2_totalvi_imputability as x2
    from scipy.stats import spearmanr
    log("ceiling routine imported from x2_totalvi_imputability -- the SAME routine "
        "p1_model_free_readability.py:204 applies to the ADT channel")

    # ------------------------------------------------- panel order, asserted not assumed
    markers = read_marker_order_only(a.panel_order)
    M = len(markers)
    # The prereg states the marker list AND its order are asserted, not assumed, and states the
    # guard threshold as "25 of 107".  A table of any other length is not this panel, and the
    # 25-of-107 guard would silently mean something else on it.  (p4 amendment 02, F-5.)
    if M != N_PANEL:
        raise SystemExit(f"{a.panel_order} holds {M} markers, not the pre-registered "
                         f"{N_PANEL}; this is not paper 2's panel and the 25-of-{N_PANEL} "
                         "guard would not mean what the pre-registration says  "
                         "VERDICT draw_identity_failed")
    log(f"panel order read from {a.panel_order}: {M} markers "
        f"(marker column only; no numeric column of that file is in memory)")

    draws = json.load(open(a.draws))
    if draws.get("arm") != "S":
        raise SystemExit("p4 is arm S only; this manifest is arm "
                         f"{draws.get('arm')!r}  VERDICT draw_identity_failed")
    recs = sorted(draws["draws"], key=lambda r: r["seed"])
    seeds = [r["seed"] for r in recs]
    if len(set(seeds)) != len(seeds) or len(seeds) != 6:
        raise SystemExit(f"expected six distinct draws, got {seeds}  "
                         "VERDICT draw_identity_failed")
    K = sorted({r["K"] for r in recs})
    if len(K) != 1:
        raise SystemExit(f"draws disagree on K: {K}  VERDICT draw_identity_failed")
    # cross-draw agreement on K was checked; the prereg fixes the VALUE at 10.
    # (p4 amendment 02, F-5.)
    if K[0] != K_EXPECTED:
        raise SystemExit(f"draw manifest has K={K[0]}, not the pre-registered "
                         f"K={K_EXPECTED}  VERDICT draw_identity_failed")
    sites = draws["sites"]
    for rec in recs:
        for t in SETS:
            if len(rec["subsets"][t]) != rec["K"]:
                raise SystemExit(f"draw {rec['seed']} set {t} is not K donors  "
                                 "VERDICT draw_identity_failed")
        for i, t1 in enumerate(SETS):
            for t2 in SETS[i + 1:]:
                if set(rec["subsets"][t1]) & set(rec["subsets"][t2]):
                    raise SystemExit(f"draw {rec['seed']}: {t1}/{t2} share a donor  "
                                     "VERDICT draw_identity_failed")
        if rec["donor_sites"]["T"] != [rec["sites"]["B"]]:
            raise SystemExit(f"draw {rec['seed']}: T is not entirely at site B  "
                             "VERDICT draw_identity_failed")
        for t in ("S_B", "S_D"):
            if rec["donor_sites"][t] != [rec["sites"]["A"]]:
                raise SystemExit(f"draw {rec['seed']}: {t} is not entirely at site A  "
                                 "VERDICT draw_identity_failed")
    log(f"draw manifest asserted: K={K[0]}, seeds {seeds}, "
        f"site_A={sites['A']} site_B={sites['B']}, three query sets disjoint in all six draws")

    # ------------------------------------------------- the cohort, and the cognate sets
    adt_names, gene_names = x2.read_feature_names(a.x1_dir)
    meta_path = os.path.join(a.x1_dir, "cell_meta.tsv")
    mh, n_meta, _ = x2.scan_meta(meta_path, [a.donor_key])
    donor = np.empty(n_meta, dtype=object)
    with open(meta_path) as fh:
        fh.readline()
        i_d = mh.index(a.donor_key)
        for i, ln in enumerate(fh):
            donor[i] = ln.rstrip("\n").split("\t")[i_d]
    # adt is loaded because x2.load_matrices returns both and validates their row agreement.
    # p4 reads no antibody count: `adt` is never indexed below. The transcript matrix is `genes`.
    adt, genes = x2.load_matrices(a.x1_dir, n_meta, adt_names, gene_names)
    del adt

    table = {t["marker"]: t for t in x2.build_marker_table(a.crosswalk, adt_names, gene_names)}
    gi = {g: i for i, g in enumerate(gene_names)}
    cog, cog_n = [], []
    for m in markers:
        t = table.get(m)
        if t is None or t["status"] != "included":
            raise SystemExit(f"{m} is in the frozen panel but not included by x2's rules; "
                             "the marker partition has drifted and the comparison is void  "
                             "VERDICT draw_identity_failed")
        cog.append(np.array([gi[g] for g in t["genes"]], dtype=np.int64))
        cog_n.append(len(t["genes"]))
    log(f"cognate sets of size {min(cog_n)}-{max(cog_n)}, frozen from x2's decision table")

    # ------------------------------------------------- the estimator: transcript ceiling only
    undefined = []
    nonpositive_half = []     # marker-draws KEPT with a non-positive split-half -- secondary 5's
                              # numerator, appended only in the kept branch (amendment 02, F-4)
    marker_draws = []         # every marker-draw attempted, kept or not: secondary 5's stated
                              # denominator of 107 x 3 x 6 = 1,926

    def c_rna(mask, rng, tag):
        """Split-half ceiling of each marker's SUMMED COGNATE TRANSCRIPT counts.

        Halving the sum is the correct split-half of r_MF's x-channel and is identical in
        distribution to halving each cognate gene and summing, because a sum of independent
        Binom(c_g, 1/2) is Binom(sum c_g, 1/2). x2.ceiling is therefore applied to the summed
        vector unchanged -- same code path, other channel.
        """
        g = genes[mask]
        out = np.empty(M)
        for j, cols in enumerate(cog):
            x = np.asarray(g[:, cols].sum(axis=1)).ravel()
            # the binomial is drawn for EVERY marker, in panel order, even for one that will be
            # guarded out, so the generator stream matches p1's call pattern exactly
            r_full, r_half = x2.ceiling(x, rng)
            marker_draws.append(True)
            # A CONSTANT summed cognate count is undefined BY DECLARATION, whatever the
            # arithmetic returns.  The routine does not return nan for it unless the constant
            # is zero: for a constant non-zero count the two binomial halves are perfectly
            # anti-correlated by construction (b = c - a with c fixed), so the split-half
            # Spearman is exactly -1 and Spearman-Brown is not applied.  That -1 is an artefact
            # of a degenerate input, not a ceiling, and must not enter a mean.  This is the
            # AB_GGT1 case p1 logged in S_B of draws 0, 2 and 4.
            if x.min() == x.max():
                out[j] = np.nan
                undefined.append((tag, markers[j],
                                  f"constant cognate sum ({x.min():.0f} in every cell); "
                                  f"routine returned r_half {r_half:+.4f}, declared undefined"))
            elif not np.isfinite(r_full):
                out[j] = np.nan
                undefined.append((tag, markers[j],
                                  "constant split half -- undefined split-half Spearman"))
            else:
                out[j] = float(r_full)
                # Secondary 5 counts the marker-draws "kept as the routine returned it".  The
                # count therefore belongs HERE, in the kept branch, and not before the
                # degeneracy test: a constant non-zero cognate sum returns r_half == -1 and is
                # discarded two branches up, so counting it would report discarded marker-draws
                # as retained ones.  (p4 amendment 02, F-4.)
                if np.isfinite(r_half) and r_half <= 0.0:
                    nonpositive_half.append(True)
        return out

    per_draw = {t: [] for t in SETS}
    cellcounts = []
    for rec in recs:
        s = rec["seed"]
        rng = np.random.default_rng(CELL_SEED + s)      # p1's construction; S_B's subsample is
                                                # p1's, S_D's and T's are not (amendment 02)
        floor = int(rec["n_common_query_cells"])
        got = {}
        for t in SETS:                                   # p1's set order: the subsample is drawn
            dset = set(rec["subsets"][t])                # before the per-marker binomials
            mask = np.fromiter((d in dset for d in donor), bool, len(donor))
            idx = np.flatnonzero(mask)
            if len(idx) < floor:
                raise SystemExit(f"draw {s} set {t}: {len(idx)} cells < x9's floor {floor}  "
                                 "VERDICT draw_identity_failed")
            if len(idx) > floor:
                keep = rng.choice(idx, size=floor, replace=False)
                mask = np.zeros_like(mask); mask[keep] = True
            got[t] = int(mask.sum())
            if got[t] != floor:
                raise SystemExit(f"draw {s} set {t}: realised {got[t]} != floor {floor}  "
                                 "VERDICT draw_identity_failed")
            per_draw[t].append(c_rna(mask, rng, f"draw{s}/{t}"))
        cellcounts.append({"seed": s, "floor": floor, **got})
        log(f"draw {s}: " + ", ".join(f"{t}={got[t]:,}" for t in SETS) + f" (x9 floor {floor:,})")

    C = {t: np.array(per_draw[t]) for t in SETS}                       # (6, M)
    usable = {t: np.isfinite(C[t]).sum(axis=0) for t in SETS}          # per marker, per set

    # ------------------------------------------------- guard 2, before anything is pooled
    excluded = [markers[j] for j in range(M)
                if min(usable[t][j] for t in SETS) < MIN_DRAWS_PER_MARKER]
    keep_mask = np.array([m not in set(excluded) for m in markers])
    n_surv = int(keep_mask.sum())
    log(f"definedness guard: {len(excluded)} marker(s) with fewer than "
        f"{MIN_DRAWS_PER_MARKER}/6 usable draws in some set -> "
        f"{', '.join(excluded) if excluded else 'none'}; {n_surv} survive")

    # pooled by ARITHMETIC MEAN across draws, never Fisher z: arctanh is undefined at 1 and a
    # Spearman-Brown-corrected split-half attains 1.0.  This is also what p1 does for its own
    # pooled ceilings (p1_model_free_readability.py:284).
    pooled = {t: np.array([float(np.nanmean(C[t][:, j])) if usable[t][j] else np.nan
                           for j in range(M)]) for t in SETS}
    shift_site = pooled["T"] - pooled["S_B"]
    shift_within = pooled["S_D"] - pooled["S_B"]

    dist = {t: describe(pooled[t][keep_mask]) for t in SETS}
    med_all = float(np.nanmedian(np.concatenate([pooled[t][keep_mask] for t in SETS])))

    # ------------------------------------------------- the primary
    ss = shift_site[keep_mask]
    sw = shift_within[keep_mask]
    ok = np.isfinite(ss) & np.isfinite(sw)
    mean_site = float(np.mean(ss[ok])) if ok.any() else float("nan")
    mean_within = float(np.mean(sw[ok])) if ok.any() else float("nan")
    # identical marker set and identical denominator n_surv for both means: a PAIRED contrast
    D_rna = mean_site - mean_within
    n_primary = int(ok.sum())

    brng = np.random.default_rng(BOOT_SEED)
    boot = np.empty(N_BOOT)
    pair = np.column_stack([ss[ok], sw[ok]])
    for b in range(N_BOOT):
        i = brng.integers(0, n_primary, n_primary)
        r = pair[i]
        v = float(r[:, 0].mean() - r[:, 1].mean())
        boot[b] = v if np.isfinite(v) else np.nan
    n_skipped = int(np.isnan(boot).sum())
    ci = ([float(np.nanpercentile(boot, 2.5)), float(np.nanpercentile(boot, 97.5))]
          if np.isfinite(boot).any() else [float("nan"), float("nan")])

    # ------------------------------------------------- gates, then the verdict
    if len(excluded) > MAX_EXCLUDED:
        verdict = "transcript_ceiling_guard_removed_too_many"
    elif not np.isfinite(med_all):
        verdict = "transcript_ceiling_guard_removed_too_many"
    elif med_all > HEADROOM_GATE:
        verdict = "transcript_ceiling_saturated_no_headroom"
    elif not (np.isfinite(ci[0]) and np.isfinite(ci[1])):
        verdict = "transcript_depth_site_effect_inconclusive"
    elif ci[0] > BOUND or ci[1] < -BOUND:
        verdict = "transcript_depth_is_a_site_property"
    elif ci[0] > -BOUND and ci[1] < BOUND:
        verdict = "transcript_depth_shift_is_not_site_specific"
    else:
        verdict = "transcript_depth_site_effect_inconclusive"
    assert verdict in VERDICTS

    # The pre-registration says a headroom-gate or guard-gate failure means there is NO primary.
    # A number it says does not exist must not land on disk, in any file, under any key.  From
    # here on `voided` suppresses the primary from the TSV header, from the summary and from the
    # printed verdict block; the verdict, the gate quantities and the per-marker distribution --
    # which the prereg requires to be reported under saturation -- are written as before.
    # (`draw_identity_failed` never reaches this point: it exits before anything is opened for
    # writing.)  (p4 amendment 02, F-1.)
    VOIDING = ("transcript_ceiling_saturated_no_headroom",
               "transcript_ceiling_guard_removed_too_many")
    voided = verdict in VOIDING

    # ------------------------------------------------- secondaries 1-5 (no ADT, no threshold)
    rel_shift, rbar_shift, used_pairs, dropped_pairs = reliability(
        (C["T"] - C["S_B"])[:, keep_mask])
    cs = np.array(cog_n)[keep_mask]
    rho_cog = float(spearmanr(cs, pooled["S_B"][keep_mask], nan_policy="omit").statistic) \
        if np.unique(cs).size > 1 else float("nan")

    secondary = {
        "ceiling_distribution_per_set": dist,
        "median_pooled_c_rna_all_sets": med_all,
        "headroom_gate": HEADROOM_GATE,
        "n_markers_shift_site_positive": int(np.sum(ss[ok] > 0)),
        "n_markers_shift_within_positive": int(np.sum(sw[ok] > 0)),
        "n_markers_in_primary": n_primary,
        "mean_shift_site": mean_site,
        "mean_abs_shift_site": float(np.mean(np.abs(ss[ok]))) if ok.any() else None,
        "mean_shift_within": mean_within,
        "mean_abs_shift_within": float(np.mean(np.abs(sw[ok]))) if ok.any() else None,
        "reliability_shift_site_spearman_brown": rel_shift,
        "mean_pairwise_rho_shift_site": rbar_shift,
        "usable_draw_pairs": used_pairs,
        "markers_dropped_per_pair": dropped_pairs,
        "spearman_c_rna_S_B_vs_cognate_set_size": rho_cog,
        "cognate_set_sizes": [int(x) for x in cog_n],
        "n_marker_draws_with_nonpositive_split_half": int(sum(nonpositive_half)),
        "n_marker_draws_total": int(len(marker_draws)),
    }

    # ------------------------------------------------- outputs, p1's shape
    tsv = os.path.join(a.outdir, "p4_transcript_ceiling_S.tsv")
    with open(tsv, "w") as fh:
        fh.write("# p4 transcript-side split-half ceiling on x9 arm-S donor sets.\n")
        if voided:
            fh.write(f"# VERDICT {verdict} -- NO PRIMARY. A voiding gate fired; the "
                     "pre-registration says there is no primary, so no D_rna and no CI is "
                     "written here or in p4_summary.json.\n")
        else:
            fh.write(f"# PRIMARY D_rna {D_rna:+.7f} "
                     f"(mean site {mean_site:+.7f} - mean within {mean_within:+.7f}) "
                     f"CI [{ci[0]:+.7f}, {ci[1]:+.7f}] VERDICT {verdict}\n")
        fh.write(f"# bound +/-{BOUND} n_primary {n_primary} n_excluded {len(excluded)} "
                 f"median_c_rna {med_all:+.7f} (headroom gate {HEADROOM_GATE})\n")
        fh.write(f"# excluded by the definedness guard: "
                 f"{','.join(excluded) if excluded else 'none'}\n")
        fh.write("# NO ratio, NO readability, NO ADT ceiling is used anywhere above this line.\n")
        fh.write("# columns: marker cognate_n c_rna_S_B c_rna_S_D c_rna_T "
                 "c_rna_shift_within c_rna_shift_site usable_S_B usable_S_D usable_T "
                 "in_primary\n")
        fh.write("marker\tcognate_n\tc_rna_S_B\tc_rna_S_D\tc_rna_T\tc_rna_shift_within\t"
                 "c_rna_shift_site\tusable_S_B\tusable_S_D\tusable_T\tin_primary\n")
        for j, m in enumerate(markers):
            inp = bool(keep_mask[j] and np.isfinite(shift_site[j])
                       and np.isfinite(shift_within[j]))
            fh.write(f"{m}\t{cog_n[j]}\t{pooled['S_B'][j]:+.6f}\t{pooled['S_D'][j]:+.6f}\t"
                     f"{pooled['T'][j]:+.6f}\t{shift_within[j]:+.6f}\t{shift_site[j]:+.6f}\t"
                     f"{int(usable['S_B'][j])}\t{int(usable['S_D'][j])}\t"
                     f"{int(usable['T'][j])}\t{inp}\n")

    summary = {
        "prereg": "review/p4_prereg_transcript_ceiling_20261222.md",
        "channel": "transcript (summed cognate counts) -- NOT ADT",
        "n_markers": M, "seeds": seeds, "K": K[0], "sites": sites, "cells": cellcounts,
        "gates": {
            "definedness_guard_min_draws": MIN_DRAWS_PER_MARKER,
            "definedness_guard_max_excluded": MAX_EXCLUDED,
            "markers_excluded": excluded,
            "n_markers_excluded": len(excluded),
            "n_markers_surviving": n_surv,
            "headroom_gate": HEADROOM_GATE,
            "median_pooled_c_rna_all_sets": med_all,
            "undefined_marker_draws": [list(u) for u in undefined],
        },
        # house convention of results/p3_summary.json: the verdict is a top-level key, so it
        # survives a voided run in which "primary" is null (amendment 02, F-1).
        "verdict": verdict,
        "primary": None if voided else {
            "statistic": "D_rna = mean(c_rna_shift_site) - mean(c_rna_shift_within), "
                         "same markers, same denominator, paired",
            "D_rna": D_rna, "mean_shift_site": mean_site, "mean_shift_within": mean_within,
            "ci95": ci, "n_markers_in_primary": n_primary,
            "n_boot": N_BOOT, "boot_seed": BOOT_SEED,
            "boot_resamples_skipped": n_skipped,
            "ci_unreliable": bool(n_skipped > 0),   # NON-ZERO, per the prereg (amendment 02, F-2)
            "bound": BOUND, "bounds_of_statistic": [-4.0, 4.0],
            "pooling_order": "ceiling per draw -> arithmetic mean across draws -> "
                             "difference across sets -> mean across markers; never Fisher z, "
                             "because arctanh is undefined at 1 and the ceiling attains 1",
            "verdict": verdict,
        },
        "secondary": secondary,
    }

    if a.per_draw_out:
        with open(a.per_draw_out, "w") as fh:
            fh.write("# p4 per-draw transcript ceiling, x9 arm-S donor sets.\n")
            fh.write(f"# draws {len(seeds)}  sets {','.join(SETS)}  markers {M}\n")
            fh.write("# columns: draw set marker c_rna\n")
            fh.write("draw\tset\tmarker\tc_rna\n")
            for t in SETS:
                for i in range(C[t].shape[0]):
                    for j, m in enumerate(markers):
                        fh.write(f"{i}\t{t}\t{m}\t{C[t][i, j]:+.6f}\n")
        log(f"per-draw table written: {a.per_draw_out}")

    log("=" * 78)
    log(f"headroom gate   median pooled c_RNA {med_all:+.4f}  "
        f"(void if > {HEADROOM_GATE})")
    log(f"definedness     {len(excluded)}/{M} excluded  (void if > {MAX_EXCLUDED})  "
        f"[{', '.join(excluded) if excluded else 'none'}]")
    if voided:
        log("PRIMARY  none -- a voiding gate fired and the pre-registration says there is no "
            "primary; D_rna and its CI are not printed, written or reported")
    else:
        log(f"PRIMARY  D_rna {D_rna:+.4f}  = mean site {mean_site:+.4f} "
            f"- mean within {mean_within:+.4f}   CI [{ci[0]:+.4f}, {ci[1]:+.4f}]  "
            f"(bound +/-{BOUND}, n={n_primary})")
    log(f"direction  site shift positive in {secondary['n_markers_shift_site_positive']}"
        f"/{n_primary}; within-site positive in "
        f"{secondary['n_markers_shift_within_positive']}/{n_primary}")
    log(f"VERDICT  {verdict}")
    log(f"bootstrap resamples skipped {n_skipped}/{N_BOOT}; "
        f"undefined marker-draws {len(undefined)}" + (" (no primary: see above)"
                                                      if voided else ""))
    for u in undefined:
        log(f"   undefined: {u[0]} {u[1]} ({u[2]})")
    log("=" * 78)

    with open(os.path.join(a.outdir, "p4_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2, sort_keys=True)
    log(f"wrote {tsv} and p4_summary.json")
    print(verdict)
    return 0


if __name__ == "__main__":
    sys.exit(main())
