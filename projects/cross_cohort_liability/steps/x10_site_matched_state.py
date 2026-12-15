"""x10 -- the site-matched state arm, the one experiment that can still rescue the state
claim x9 withdrew. Two independent instances in one GPU job.

WHERE THIS COMES FROM
---------------------
x9's arm S swapped the collection site with disease state held at COVID on BOTH sides and
returned POOLED_GAP +0.3126 [+0.2021, +0.4524] -- `geometry_manufactures_gap` -- against
arm K's like-for-like state gap of +0.1433 at the same K, x8's +0.1799 at K=18 and x5's
+0.206 all the way across to a different cohort. A within-study hospital swap opened a
bigger gap than the entire cross-cohort comparison. The pre-registered rule withdrew the
paper's central claim rather than rewording it.

The reason it had to be withdrawn is structural, not arithmetic: every state arm so far
(x6, x7, x8, x9 arms C and K) draws healthy and COVID query donors from wherever they
happen to live, so each "state" gap carries an uncontrolled site difference demonstrably
about twice its size.

x10 removes that. Both sides of the state comparison come from ONE site. State is swapped
with site held fixed, exactly as x9's arm C held composition fixed.

THE DESIGN, fixed in review/x10_site_matched_state_prereg.md before this file existed
---------------------------------------------------------------------------------------
Per site: K = min(healthy_at_site, floor(COVID_at_site / 4)), because the geometry needs
four disjoint COVID subsets (S_A..S_D) plus one query set, and here the query is healthy.
`x10_site_supply` (CPU, 18.5 s, BioFlow b250860) counted, before the design was fixed:

    Ncl        12 healthy   43 COVID   17 excluded  -> K = 10
    Cambridge  11 healthy   36 COVID    0 excluded  -> K =  9
    Sanger      0 healthy   11 COVID    0 excluded  -> infeasible

  M_Ncl  K = 10, everything inside Ncl.       Directly comparable to x9 arms S and K (K=10).
  M_Cam  K =  9, everything inside Cambridge. Read on its own, against its own yardstick.

Six draws per instance (seeds 0-5), totalVI per draw, max_epochs 14, the same 107 clean
markers in the same order, yardstick = agreement between two within-site COVID->COVID
transfer profiles, test = the same reference against the within-site HEALTHY query,
gap = yardstick - test. No donor's cells span more than one site in this cohort, so the
site label is exact; the script re-checks that and logs any ambiguity rather than assuming.

COMPOSITION IS DELIBERATELY NOT MATCHED. x9's arm C matched it and thereby cut the query
sets to 2,374-5,944 cells against a pre-registered floor of 20,000, which is exactly why
it returned `inconclusive_after_pooling`. At K = 9-10 inside one site the supply is smaller
still, so a composition-matched x10 would be uninterpretable before it ran. Composition is
LOGGED per draw, coarse and fine, as x9 logged it, so the residual imbalance is measurable.
A surviving gap therefore licenses "state and/or cell-type composition, site held fixed",
never "state" alone, and the manuscript must say so.

PRE-REGISTERED READ -- applied by steps/x10_pool.py, not by this file
--------------------------------------------------------------------
Pool each marker's r across the six draws through Fisher z, correlate once, bootstrap over
MARKERS (10,000 resamples, rng 20261215), jackknife by leaving one draw out. Never the mean
of per-draw gaps: that estimator is noise-attenuated and returned `underpowered` twice.

  per instance, on its POOLED_GAP:
    CI entirely below 0.05 -> `state_collapses_when_site_held_fixed`
    CI entirely above 0.10 -> `state_survives_site_matching`
    CI spanning either     -> `inconclusive_after_pooling`
  JOINT RULE, the one that matters: a state claim requires BOTH instances to return
    `state_survives_site_matching`. Both collapse -> the state claim is dead and section 5
    of the x9 verdict is the paper. One of each -> `site_dependent_state_effect`, which is
    the x9 conclusion restated, not a state claim. Inconclusive with none collapsing ->
    x10 did not decide, and DO NOT ADD SEEDS TO CHASE IT (x7 established that the variance
    lives in donor sampling, not in cell count).
  secondary, both instances: leave-one-draw-out jackknife, range > 0.10 -> `draw_fragile`.
  No trainer-noise probe: x9 measured it (|delta| 0.0067 against an across-draw SD of
  0.0778) and closed the question.

STATED LIMITATIONS, written before the numbers exist
----------------------------------------------------
1. K drops from 18 to 9-10, so donor-sampling noise rises. The marker-level CI bounds
   MARKER sampling only and must not be quoted as a donor-level CI. That is why the
   "inconclusive -> stop" rule is written now rather than argued later.
2. Within a site, healthy and COVID donors still differ in cell-type composition (point
   above). x9's arm C suggests composition carries roughly half of the unmatched state gap
   (0.49 of x8's +0.1799, descriptive, underpowered).
3. Severity mix inside each site is not matched; it is logged per draw.
4. Ncl is the only site with excluded donors (17 LPS/Non_covid), removed by the x6 status
   rule before any draw, as always.

Usage (GPU):
  python x10_site_matched_state.py --c1-dir /kaggle/input/x1 --c2-dir ... \
      --crosswalk ... --outdir /kaggle/working
  Add --dry-run to settle draws, sites and the marker partition without training.
"""
import argparse, json, os, sys, time
import numpy as np

T0 = time.time()
def log(m): print(f"[{time.time()-T0:7.1f}s] {m}", flush=True)

from x2_totalvi_imputability import (read_tsv, col, scan_meta, read_feature_names,
                                     build_marker_table, load_matrices)
from x4b_donor_count_power import equal_size_donor_split
from x5_cross_cohort import (annotation_partition, fit_reference, score_query,
                             ridge_predict, per_marker_r)
from x6_disease_state_transfer import (CASE_STATES, CONTROL_STATES, EXCLUDED_STATES,
                                       donor_status)
from x9_composition_and_site import load_context

X5_GAP = 0.206
X8_POOLED_GAP = 0.1799
X9_ARM_S_GAP = 0.3126      # site swapped, state held at COVID, K=10
X9_ARM_K_GAP = 0.1433      # state swapped, site uncontrolled, K=10
MIN_K_SITE = 8             # an instance below this is declared infeasible by supply


def site_instances(ctx, kmax):
    """Pre-registered sizing: per site, K = min(kmax, healthy_at_site,
    floor(COVID_at_site / 4)). Sites are taken in alphabetical order; any site with
    K < MIN_K_SITE is reported infeasible by supply and not run."""
    healthy_by_site, covid_by_site = {}, {}
    for d in ctx["controls"]:
        healthy_by_site.setdefault(ctx["donor_site"][d], []).append(d)
    for d in ctx["cases"]:
        covid_by_site.setdefault(ctx["donor_site"][d], []).append(d)
    rows = []
    for s in sorted(set(healthy_by_site) | set(covid_by_site)):
        h = sorted(healthy_by_site.get(s, []))
        c = sorted(covid_by_site.get(s, []))
        k = min(kmax, len(h), len(c) // 4)
        rows.append({"site": s, "n_healthy": len(h), "n_covid": len(c), "K": int(k),
                     "feasible": bool(k >= MIN_K_SITE),
                     "healthy": h, "covid": c})
    return rows


def run_once(a, ctx, inst, seed, suffix):
    """One draw of one instance. `inst` is a row from site_instances()."""
    rng = np.random.default_rng(seed)
    site, K = inst["site"], inst["K"]
    cnt = ctx["cnt"]
    covid, healthy = inst["covid"], inst["healthy"]
    if len(covid) < 4 * K or len(healthy) < K:
        raise SystemExit(f"site {site} cannot supply 4*{K} COVID and {K} healthy donors")

    sub = list(rng.choice(np.array(covid), size=4 * K, replace=False))
    hL, hR, _, _ = equal_size_donor_split(sub, [cnt[d] for d in sub], rng, 2 * K)
    hL, hR = sorted(hL), sorted(hR)
    sA, sB, _, _ = equal_size_donor_split(hL, [cnt[d] for d in hL], rng, K)
    sC, sD, _, _ = equal_size_donor_split(hR, [cnt[d] for d in hR], rng, K)
    T = set(rng.choice(np.array(healthy), size=K, replace=False).tolist())
    t_label = f"H(Healthy@{site})"

    subsets = {"S_A": set(sA), "S_B": set(sB), "S_C": set(sC), "S_D": set(sD), "T": T}
    for k, v in subsets.items():
        assert len(v) == K, f"{k} has {len(v)} donors, not K={K}"
    ks = list(subsets)
    for i, k1 in enumerate(ks):
        for k2 in ks[i + 1:]:
            assert not (subsets[k1] & subsets[k2]), f"{k1}/{k2} share a donor"
    # the whole point of the instance: every donor on both sides sits at ONE site
    for k, v in subsets.items():
        bad = sorted({d for d in v if ctx["donor_site"][d] != site})
        assert not bad, f"{k} holds donors from another site: {bad}"

    donor1 = ctx["donor"]
    masks = {k: np.fromiter((d in v for d in donor1), bool, len(donor1))
             for k, v in subsets.items()}
    raw_cells = {k: int(m.sum()) for k, m in masks.items()}
    log(f"draw seed {seed} instance M_{site}: K={K}, cells " +
        ", ".join(f"{k}={v:,}" for k, v in raw_cells.items()))

    qtags = ["S_B", "S_D", "T"]
    n_common = min(raw_cells[t] for t in qtags)
    for t in qtags:
        idx = np.flatnonzero(masks[t])
        if len(idx) > n_common:
            keep = rng.choice(idx, size=n_common, replace=False)
            m = np.zeros_like(masks[t]); m[keep] = True; masks[t] = m
        log(f"   {t}: {len(idx):,} -> {int(masks[t].sum()):,} cells (count floor)")
    cut_cells = {k: int(m.sum()) for k, m in masks.items()}
    assert cut_cells["S_B"] == cut_cells["S_D"] == cut_cells["T"] == n_common

    comp_coarse, comp_fine, sev = {}, {}, {}
    for t in qtags:
        sel = np.flatnonzero(masks[t])
        u, c = np.unique(ctx["ctype"][sel], return_counts=True)
        comp_coarse[t] = {str(x): int(y) for x, y in zip(u, c)}
        if ctx["ctype_fine"] is not None:
            u, c = np.unique(ctx["ctype_fine"][sel], return_counts=True)
            comp_fine[t] = {str(x): int(y) for x, y in zip(u, c)}
        u, c = np.unique(ctx["status"][sel], return_counts=True)
        sev[t] = {str(x): int(y) for x, y in zip(u, c)}

    meta = {"instance": f"M_{site}", "site": site, "K": K, "seed": seed,
            "t_label": t_label, "max_epochs": a.max_epochs,
            "subsets": {k: sorted(v) for k, v in subsets.items()},
            "cells_before_cut": raw_cells, "cells_after_cut": cut_cells,
            "n_common_query_cells": int(n_common),
            "composition_unmatched_coarse": comp_coarse,
            "composition_unmatched_fine": comp_fine,
            "status_composition": sev,
            "donor_sites": {k: sorted({ctx["donor_site"][d] for d in v})
                            for k, v in subsets.items()},
            "n_healthy_at_site": inst["n_healthy"], "n_covid_at_site": inst["n_covid"],
            "x5_gap": X5_GAP, "x8_pooled_gap": X8_POOLED_GAP,
            "x9_arm_S_gap": X9_ARM_S_GAP, "x9_arm_K_gap": X9_ARM_K_GAP}

    if a.dry_run:
        json.dump(meta, open(os.path.join(a.outdir, f"x10_plan{suffix}.json"), "w"),
                  indent=2)
        log("dry run: draws, site containment and marker partition settled; no training")
        return None

    import scvi
    scvi.settings.seed = seed
    log(f"scvi.settings.seed = {scvi.settings.seed}")
    adt1, genes1 = load_matrices(a.c1_dir, ctx["n_cells"], ctx["adt_names"],
                                 ctx["gene_names"])
    import pandas as pd
    from scipy.stats import spearmanr
    obs1 = pd.DataFrame({a.batch_key: pd.Categorical(ctx["batch"])})
    scored, clean = ctx["scored"], ctx["clean"]
    k1 = [ctx["adt_names"].index(t["marker"]) for t in scored]

    def ref_and_score(fit_mask, fit_tag, queries):
        mod, tr, z = fit_reference(genes1, ctx["gene_names"], obs1, a.batch_key,
                                   fit_mask, a.max_epochs, fit_tag)
        levels = set(tr.obs[a.batch_key].astype(str))
        y_fit = np.log1p(adt1[fit_mask][:, k1])
        got = {}
        for tag, qmask in queries:
            zq = score_query(mod, levels, genes1[qmask], ctx["gene_names"],
                             obs1.loc[qmask].reset_index(drop=True), a.batch_key,
                             a.max_epochs, tag)
            got[tag] = per_marker_r(adt1[qmask], k1, ridge_predict(z, y_fit, zq), rng)
            log(f"{tag} scored: {int(qmask.sum()):,} cells")
        del mod, tr, z
        return got

    gA = ref_and_score(masks["S_A"], f"S_A ref (COVID@{site})",
                       [("S_A->S_B", masks["S_B"])])
    gC = ref_and_score(masks["S_C"], f"S_C ref (COVID@{site})",
                       [("S_C->S_D", masks["S_D"]), (f"S_C->{t_label}", masks["T"])])
    r1 = [d["r"] for d in gA["S_A->S_B"]]
    r2 = [d["r"] for d in gC["S_C->S_D"]]
    rs = [d["r"] for d in gC[f"S_C->{t_label}"]]
    nclean = len(clean)
    yard = float(spearmanr(np.array(r1)[:nclean], np.array(r2)[:nclean]).statistic)
    test = float(spearmanr(np.array(r1)[:nclean], np.array(rs)[:nclean]).statistic)
    out = dict(meta)
    out["results"] = {"matched": [
        {"marker": t["marker"], "genes": t["genes"], "composite": t["composite"],
         "r_y1_covid": x, "r_y2_covid": y, "r_test": z}
        for t, x, y, z in zip(scored, r1, r2, rs)]}
    out["controls"] = {
        "spearman_clean_yardstick": yard, "spearman_clean_test": test,
        "spearman_allmarkers_yardstick": float(spearmanr(r1, r2).statistic),
        "spearman_allmarkers_test": float(spearmanr(r1, rs).statistic),
        "median_r_y1_clean": float(np.median(r1[:nclean])),
        "median_r_test_clean": float(np.median(rs[:nclean])),
        "gap": float(yard - test)}
    log("=" * 78)
    log(f"M_{site} seed {seed}: yardstick {yard:+.3f} | {t_label} {test:+.3f} | "
        f"gap {yard - test:+.3f}   (x9 site {X9_ARM_S_GAP:+.3f}, "
        f"x9 state-unmatched {X9_ARM_K_GAP:+.3f})")
    log("=" * 78)
    with open(os.path.join(a.outdir, f"x10{suffix}.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    log(f"wrote x10{suffix}.json")
    return {"instance": f"M_{site}", "site": site, "K": K, "seed": seed,
            "yardstick": yard, "test": test, "gap": yard - test,
            "n_common_query_cells": int(n_common)}


def build_parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("--c1-dir", default="/kaggle/input/x1")
    ap.add_argument("--c2-dir", required=True)
    ap.add_argument("--crosswalk", required=True)
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--batch-key", default="patient_id")
    ap.add_argument("--donor-key", default="patient_id")
    ap.add_argument("--status-key", default="Status_on_day_collection_summary")
    ap.add_argument("--site-key", default="Site")
    ap.add_argument("--celltype-key", default="initial_clustering")
    ap.add_argument("--celltype-key-fine", default="full_clustering")
    ap.add_argument("--max-epochs", type=int, default=14)
    ap.add_argument("--donors-per-side", type=int, default=18,
                    help="upper bound on K; site supply decides the actual K per instance")
    ap.add_argument("--seeds", default="0,1,2,3,4,5")
    ap.add_argument("--sites", default="",
                    help="restrict to these sites (comma separated); default is every "
                         "site whose supply clears the pre-registered floor")
    ap.add_argument("--dry-run", action="store_true")
    return ap


def main():
    a = build_parser().parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    ctx = load_context(a)
    seeds = [int(x) for x in a.seeds.split(",") if x.strip()]

    rows = site_instances(ctx, a.donors_per_side)
    log("site supply (pre-registered sizing K = min(healthy, floor(COVID/4))):")
    for r in rows:
        log(f"   {r['site']}: healthy={r['n_healthy']} COVID={r['n_covid']} -> K={r['K']}"
            f"  {'FEASIBLE' if r['feasible'] else 'infeasible by supply'}")
    want = [s.strip() for s in a.sites.split(",") if s.strip()]
    inst = [r for r in rows if r["feasible"] and (not want or r["site"] in want)]
    if not inst:
        log("no site clears the pre-registered floor: "
            "site_matched_state_arm_infeasible_by_supply. Section 5 of the x9 verdict "
            "stands as the result.")
    log(f"instances to run: " + ", ".join(f"M_{r['site']}(K={r['K']})" for r in inst))

    summary = {"prereg": "review/x10_site_matched_state_prereg.md",
               "min_k_site": MIN_K_SITE, "seeds": seeds,
               "site_supply": [{k: v for k, v in r.items()
                                if k not in ("healthy", "covid")} for r in rows],
               "instances": [f"M_{r['site']}" for r in inst],
               "donor_site_ambiguous": ctx["donor_site_ambiguous"],
               "per_run": [], "failures": {}}
    with open(os.path.join(a.outdir, "x10_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)

    jobs = [(r, s, f"_M{r['site']}_seed{s}") for r in inst for s in seeds]
    log(f"plan: {len(jobs)} runs -> " + ", ".join(f"M_{j[0]['site']}/{j[1]}" for j in jobs))
    for i, (r, s, suffix) in enumerate(jobs):
        log("#" * 78)
        log(f"RUN {i+1} of {len(jobs)}: instance M_{r['site']} (K={r['K']}), draw seed {s}")
        log("#" * 78)
        try:
            res = run_once(a, ctx, r, s, suffix)
        except SystemExit as e:                  # one instance failing must not lose the other
            log(f"RUN FAILED: {e}")
            summary["failures"][suffix] = str(e)
            continue
        except Exception as e:                   # noqa: BLE001 -- same reason
            log(f"RUN FAILED ({type(e).__name__}): {e}")
            summary["failures"][suffix] = f"{type(e).__name__}: {e}"
            continue
        if res is not None:
            summary["per_run"].append(res)
        with open(os.path.join(a.outdir, "x10_summary.json"), "w") as fh:
            json.dump(summary, fh, indent=2)

    log("")
    log("#" * 78)
    log("x10 RUNS COMPLETE -- the pre-registered read is x10_pool.py, not these numbers")
    log("#" * 78)
    for p in summary["per_run"]:
        log(f"  {p['instance']} seed {p['seed']}: yardstick {p['yardstick']:+.3f} | "
            f"test {p['test']:+.3f} | gap {p['gap']:+.3f} | "
            f"query cells {p['n_common_query_cells']:,}")
    if summary["failures"]:
        log(f"  {len(summary['failures'])} run(s) failed: {sorted(summary['failures'])}")
    with open(os.path.join(a.outdir, "x10_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    log("wrote x10_summary.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
