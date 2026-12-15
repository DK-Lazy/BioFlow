"""x9 -- the two experiments x8's reading made falsifiable, in one GPU job.

WHERE THIS COMES FROM
---------------------
x8 (37.6 s of CPU, pooling x7's six draws per marker before correlating) returned
POOLED_GAP +0.1799, marker-level CI [+0.1131, +0.2672], `state_substantial`, against the
+0.206 that x5 measured going all the way across to a physically different cohort. Within
one lab, one protocol, one antibody panel, one chemistry, swapping the QUERY donors from
COVID to healthy reproduces roughly seven eighths of what x5 called "the cohort effect".

That reading makes two predictions, and it is only worth writing up if both hold.

ARM C -- COMPOSITION. COVID and healthy query sets differ in WHICH CELL TYPES they
  contain, not only in donor disease state. x8 cannot separate the two: composition is
  confounded INSIDE case mix, not downstream of it. x7's `cut_mask_to` equalised cell
  COUNT by uniform sampling, which preserves each set's own composition in expectation --
  it does not make the compositions equal. This arm holds composition fixed: all three
  query sets are resampled to the SAME per-cell-type allocation vector, so they are equal
  in count AND in composition, and differ only in donor disease state. If the gap survives,
  "state" is the honest word. If it collapses, the honest word is "composition".

ARM S -- SITE, as a FALSIFICATION TEST, not a fishing trip. The x8 reading predicts that
  swapping the query donors between collection sites, with disease state held at COVID on
  both sides, comes back SMALL. If a Site arm also returns ~+0.18, then this geometry
  manufactures a gap whenever the query set changes at all, and x8's number is not evidence
  about disease state. This has to be run BEFORE any of it is written up.

ARM K -- a K-MATCHED STATE ARM, run only if the Site arm cannot be built at K=18 (see
  below). Site supply, not design, decides K for arm S. A gap measured at K=8 is noisier
  than one measured at K=18, so comparing arm S against x8's +0.1799 would be comparing two
  different noise floors. If K_site < 18, this arm re-runs the x7/x8 state geometry at
  exactly K_site, and THAT is the number arm S is read against. x8's +0.1799 is then a
  descriptive reference only.

ALSO FOLDED IN -- the trainer-noise probe owed since x7. x7's repeat shared
`scvi.settings.seed`, came back bit-identical, and therefore measured DETERMINISM, not
run-to-run noise: the question "how much would the answer move under a different training
initialisation?" has never been answered. Here draw 0 of arm C is run a second time with
every donor draw, cell draw and composition allocation identical and `scvi.settings.seed`
changed. That difference is trainer noise and nothing else.

PRE-REGISTERED READ -- fixed here, before x9 has produced a single number
------------------------------------------------------------------------
Everything is read with the x8 POOLING estimator, never with the mean of per-draw gaps.
That estimator is noise-attenuated and already returned `underpowered` twice (x6b, x7).
Per arm: pool each marker's r across the six independent draws through Fisher z, correlate
once, then bootstrap over MARKERS (10,000 resamples, rng 20261215) and jackknife by
leaving one draw out. Reading rules are in review/x9_composition_and_site_prereg.md and are
applied by steps/x9_pool.py, which is pushed before this script runs.

  ARM C primary, on POOLED_GAP_C:
    CI entirely below 0.05 -> `composition_explains_state_gap`
    CI entirely above 0.10 -> `state_survives_composition_matching`
    CI spanning either     -> `inconclusive_after_pooling`
  ARM S primary, on POOLED_GAP_S:
    CI entirely below 0.05 -> `site_small_as_predicted`   (the x8 reading survives)
    CI entirely above 0.10 -> `geometry_manufactures_gap` (x8 is void as state evidence;
                              the paper's central claim is withdrawn, not reworded)
    CI spanning either     -> `inconclusive_after_pooling`
  Secondary, both arms: leave-one-draw-out jackknife; range > 0.10 -> `draw_fragile`.
  Tertiary: trainer noise |gap(C,draw0) - gap(C,draw0,other trainer seed)| against the
    across-draw SD of the arm-C gap. Above half of it -> the replicate statistics are
    measuring the trainer and both primaries are reported as trainer-limited.

STATED LIMITATIONS, written before the numbers exist
----------------------------------------------------
1. Arm S confounds collection site with the LOCAL CASE MIX of that site: the two sites'
   COVID donors are not severity-matched, and x9 does not match them. The falsification
   logic survives this asymmetrically. Small -> strong, because the arm varied site AND
   some case mix and still returned nothing. Large -> ambiguous between site and the case
   mix inside it, and in that case x8 is not rescued by the ambiguity; it is void either
   way, because a gap this geometry produces from a COVID-to-COVID query swap cannot be
   attributed to disease state. The per-site severity composition is logged per draw.
2. Arm C matches composition on `initial_clustering` (Stephenson's coarse annotation),
   pre-registered as primary because the fine annotation has subtypes that are absent from
   healthy donors entirely and would drive the common allocation to zero. The fine
   `full_clustering` composition of every matched query set is logged, unmatched, so the
   residual fine-grained imbalance is measurable rather than assumed away.
3. Cell types present in one query set but not another cannot be matched; they are dropped
   and the dropped fraction is logged per set per draw. Matching is therefore on the SHARED
   part of the composition, which is itself a statement about the data.
4. Reference sets are not composition-matched. Arm C holds the QUERY composition fixed,
   which is the comparison the gap is made of; the references stay as x7 left them, and
   that asymmetry is logged, not hidden.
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

X5_GAP = 0.206
X8_POOLED_GAP = 0.1799
MIN_TYPE_CELLS = 50      # a cell type must have this many cells in EVERY query set to be matched
MIN_N_COMMON = 20000     # arm C is declared supply-limited below this, rather than hunting thresholds
MIN_K_SITE = 8           # arm S is declared infeasible below this


# ---------------------------------------------------------------- composition matching
def match_composition(masks, tags, target_tag, labels, rng, min_type_cells=MIN_TYPE_CELLS):
    """Resample every mask in `tags` to ONE shared per-cell-type allocation vector.

    The target proportions come from `target_tag` (the COVID query of the yardstick arm),
    restricted to the cell types that have >= min_type_cells in EVERY set in `tags`, and
    renormalised over those. The allocation is then the largest vector proportional to the
    target that every set can supply, so all sets end up with IDENTICAL per-type counts --
    equal in total cells and equal in composition, by construction rather than in
    expectation. Returns (new_masks, report).
    """
    idx = {t: np.flatnonzero(masks[t]) for t in tags}
    types_all = sorted(set(labels[np.concatenate([idx[t] for t in tags])].tolist()))
    supply = {t: {ct: int((labels[idx[t]] == ct).sum()) for ct in types_all} for t in tags}
    shared = [ct for ct in types_all if all(supply[t][ct] >= min_type_cells for t in tags)]
    if not shared:
        raise SystemExit("no cell type reaches the minimum in all query sets; composition "
                         "matching is impossible on this draw")
    tgt = np.array([supply[target_tag][ct] for ct in shared], dtype=float)
    p = tgt / tgt.sum()
    minsup = np.array([min(supply[t][ct] for t in tags) for ct in shared], dtype=float)
    n = int(np.floor(np.min(minsup / p)))
    while n > 0:                                  # largest remainder, then feasibility
        alloc = np.floor(n * p).astype(int)
        rem = n - int(alloc.sum())
        if rem:
            order = np.argsort(-(n * p - np.floor(n * p)))
            alloc[order[:rem]] += 1
        if np.all(alloc <= minsup.astype(int)):
            break
        n -= 1
    if n <= 0:
        raise SystemExit("composition allocation collapsed to zero cells")
    new, report = {}, {"cell_type_key": None, "types_all": types_all, "types_shared": shared,
                       "target_tag": target_tag, "n_common": int(alloc.sum()),
                       "alloc": {ct: int(a) for ct, a in zip(shared, alloc)},
                       "supply": supply, "dropped_fraction": {}}
    for t in tags:
        keep = []
        lab = labels[idx[t]]
        for ct, a in zip(shared, alloc):
            pool = idx[t][lab == ct]
            keep.append(rng.choice(pool, size=int(a), replace=False))
        keep = np.concatenate(keep)
        m = np.zeros_like(masks[t])
        m[keep] = True
        new[t] = m
        report["dropped_fraction"][t] = float(1.0 - len(keep) / len(idx[t]))
        log(f"   {t}: {len(idx[t]):,} -> {len(keep):,} cells "
            f"({report['dropped_fraction'][t]:.1%} dropped) over {len(shared)} matched types")
    counts = {t: {ct: int((labels[np.flatnonzero(new[t])] == ct).sum()) for ct in shared}
              for t in tags}
    for t in tags[1:]:
        assert counts[t] == counts[tags[0]], "per-type counts differ after matching"
    report["per_type_counts"] = counts[tags[0]]
    log(f"   composition matched: every query set holds {alloc.sum():,} cells with "
        f"identical per-type counts")
    return new, report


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
    ap.add_argument("--donors-per-side", type=int, default=18)
    ap.add_argument("--seeds", default="0,1,2,3,4,5")
    ap.add_argument("--trainer-probe-seed", type=int, default=777,
                    help="arm C draw 0 is repeated with scvi.settings.seed set to this, "
                         "every donor/cell/composition draw identical. The difference is "
                         "run-to-run trainer noise and nothing else.")
    ap.add_argument("--arms", default="C,S,K")
    ap.add_argument("--dry-run", action="store_true")
    return ap


# ------------------------------------------------------------------------ shared setup
def load_context(a):
    c1_adt_names, c1_gene_names = read_feature_names(a.c1_dir)
    table = build_marker_table(a.crosswalk, c1_adt_names, c1_gene_names)
    inc = [t for t in table if t["status"] == "included"]
    gh, grows = read_tsv(os.path.join(a.c2_dir, "gene_subset_features.tsv"))
    if "present_in_cohort2" not in gh:
        raise SystemExit("cohort 2's gene_subset_features.tsv has no present_in_cohort2")
    present = {n: (p == "1") for n, p in zip(col(gh, grows, "name"),
                                             col(gh, grows, "present_in_cohort2"))}
    cwh, cwrows = read_tsv(a.crosswalk)
    file_to_our = {}
    for r in cwrows:
        rec = dict(zip(cwh, r))
        if rec.get("file_name") and rec.get("our_name"):
            file_to_our[rec["file_name"]] = rec["our_name"]
    c2_adt_names, _ = read_feature_names(a.c2_dir)
    clean, partial, absent, no_adt = annotation_partition(inc, present, set(c2_adt_names),
                                                          file_to_our)
    scored = clean + partial + absent
    log(f"markers: {len(inc)} included -> clean {len(clean)}, partial {len(partial)}, "
        f"absent {len(absent)}, no_adt {len(no_adt)}")
    if len(clean) != 107:
        log(f"WARNING: {len(clean)} clean markers, x5/x7/x8 had 107. Pooling against x8 "
            f"requires the same list; x9_pool will refuse a mismatch.")

    _, n1_meta, _ = scan_meta(os.path.join(a.c1_dir, "cell_meta.tsv"),
                              [a.batch_key, a.donor_key])
    mh1, mr1 = read_tsv(os.path.join(a.c1_dir, "cell_meta.tsv"))
    for need in (a.status_key, a.site_key, a.celltype_key):
        if need not in mh1:
            raise SystemExit(f"cell_meta.tsv has no {need} column; x9 will not guess one")
    ctx = {"adt_names": c1_adt_names, "gene_names": c1_gene_names, "scored": scored,
           "clean": clean, "n_cells": int(n1_meta),
           "batch": np.array(col(mh1, mr1, a.batch_key)),
           "donor": np.array(col(mh1, mr1, a.donor_key)),
           "status": np.array(col(mh1, mr1, a.status_key)),
           "site": np.array(col(mh1, mr1, a.site_key)),
           "ctype": np.array(col(mh1, mr1, a.celltype_key)),
           "ctype_fine": (np.array(col(mh1, mr1, a.celltype_key_fine))
                          if a.celltype_key_fine in mh1 else None)}
    dstat = donor_status(ctx["donor"], ctx["status"])
    unknown = sorted(set(dstat.values()) - set(CASE_STATES) - set(CONTROL_STATES)
                     - set(EXCLUDED_STATES))
    if unknown:
        raise SystemExit(f"unclassified status values {unknown}")
    ctx["dstat"] = dstat
    ctx["cases"] = sorted([d for d, s in dstat.items() if s in CASE_STATES])
    ctx["controls"] = sorted([d for d, s in dstat.items() if s in CONTROL_STATES])
    cnt = {}
    for d in ctx["donor"]:
        cnt[d] = cnt.get(d, 0) + 1
    ctx["cnt"] = cnt
    dsite = {}
    for d, s in zip(ctx["donor"], ctx["site"]):
        dsite.setdefault(d, {})
        dsite[d][s] = dsite[d].get(s, 0) + 1
    multi = {d: sorted(v) for d, v in dsite.items() if len(v) > 1}
    if multi:
        log(f"WARNING: {len(multi)} donors carry more than one Site label; arm S uses the "
            f"donor's modal site (most cells, ties alphabetical) and logs the ambiguity")
    ctx["donor_site"] = {d: sorted(v.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
                         for d, v in dsite.items()}
    ctx["donor_site_ambiguous"] = multi
    by_site_case = {}
    for d in ctx["cases"]:
        by_site_case.setdefault(ctx["donor_site"][d], []).append(d)
    ctx["covid_by_site"] = {k: sorted(v) for k, v in by_site_case.items()}
    log(f"cases (COVID) {len(ctx['cases'])} | controls (Healthy) {len(ctx['controls'])}")
    log("COVID donors by site: " + ", ".join(
        f"{k}={len(v)}" for k, v in sorted(ctx["covid_by_site"].items())))
    return ctx


def pick_site_pair(ctx, kmax):
    """Pre-registered: the ordered pair of distinct sites maximising
    K = min(kmax, floor(nA/4), nB); ties broken alphabetically on (A, B)."""
    best = None
    for A, da in sorted(ctx["covid_by_site"].items()):
        for B, db in sorted(ctx["covid_by_site"].items()):
            if A == B:
                continue
            k = min(kmax, len(da) // 4, len(db))
            if best is None or k > best[0]:
                best = (k, A, B)
    return best  # (K, site_A, site_B)


# --------------------------------------------------------------------------- one draw
def run_once(a, ctx, arm, seed, suffix, trainer_seed=None):
    rng = np.random.default_rng(seed)
    K = a.donors_per_side if arm == "C" else ctx["K_site"]
    cnt = ctx["cnt"]
    cases, controls = ctx["cases"], ctx["controls"]

    if arm == "C":
        if len(cases) < 4 * K or len(controls) < K:
            raise SystemExit("insufficient donors for arm C")
        sub = list(rng.choice(np.array(cases), size=4 * K, replace=False))
    else:
        A, B = ctx["site_A"], ctx["site_B"]
        da, db = ctx["covid_by_site"][A], ctx["covid_by_site"][B]
        if arm == "S":
            sub = list(rng.choice(np.array(da), size=4 * K, replace=False))
        else:  # arm K: x7's state geometry at K_site, COVID from anywhere
            sub = list(rng.choice(np.array(cases), size=4 * K, replace=False))
    hL, hR, _, _ = equal_size_donor_split(sub, [cnt[d] for d in sub], rng, 2 * K)
    hL, hR = sorted(hL), sorted(hR)
    sA, sB, _, _ = equal_size_donor_split(hL, [cnt[d] for d in hL], rng, K)
    sC, sD, _, _ = equal_size_donor_split(hR, [cnt[d] for d in hR], rng, K)

    if arm in ("C", "K"):
        T = set(rng.choice(np.array(controls), size=K, replace=False).tolist())
        t_label = "H(Healthy)"
    else:
        B = ctx["site_B"]
        avail = [d for d in ctx["covid_by_site"][B] if d not in set(sub)]
        if len(avail) < K:
            raise SystemExit(f"site {B} cannot supply {K} COVID donors disjoint from site "
                             f"{ctx['site_A']}'s draw")
        T = set(rng.choice(np.array(sorted(avail)), size=K, replace=False).tolist())
        t_label = f"T(COVID@{B})"

    subsets = {"S_A": set(sA), "S_B": set(sB), "S_C": set(sC), "S_D": set(sD), "T": T}
    for k, v in subsets.items():
        assert len(v) == K, f"{k} has {len(v)} donors, not K={K}"
    ks = list(subsets)
    for i, k1 in enumerate(ks):
        for k2 in ks[i + 1:]:
            assert not (subsets[k1] & subsets[k2]), f"{k1}/{k2} share a donor"
    donor1 = ctx["donor"]
    masks = {k: np.fromiter((d in v for d in donor1), bool, len(donor1))
             for k, v in subsets.items()}
    raw_cells = {k: int(m.sum()) for k, m in masks.items()}
    log(f"draw seed {seed} arm {arm}: K={K}, cells " +
        ", ".join(f"{k}={v:,}" for k, v in raw_cells.items()))

    qtags = ["S_B", "S_D", "T"]
    if arm == "C":
        qmasks, comp = match_composition(masks, qtags, "S_D", ctx["ctype"], rng)
        comp["cell_type_key"] = a.celltype_key
        masks.update(qmasks)
        n_common = comp["n_common"]
    else:
        comp = None
        n_common = min(raw_cells[t] for t in qtags)
        for t in qtags:
            idx = np.flatnonzero(masks[t])
            if len(idx) > n_common:
                keep = rng.choice(idx, size=n_common, replace=False)
                m = np.zeros_like(masks[t]); m[keep] = True; masks[t] = m
            log(f"   {t}: {len(idx):,} -> {int(masks[t].sum()):,} cells (count floor)")
    cut_cells = {k: int(m.sum()) for k, m in masks.items()}
    assert cut_cells["S_B"] == cut_cells["S_D"] == cut_cells["T"] == n_common

    fine = {}
    if ctx["ctype_fine"] is not None:
        for t in qtags:
            lab = ctx["ctype_fine"][np.flatnonzero(masks[t])]
            u, c = np.unique(lab, return_counts=True)
            fine[t] = {str(x): int(y) for x, y in zip(u, c)}
    sev = {t: {} for t in qtags}
    for t in qtags:
        lab = ctx["status"][np.flatnonzero(masks[t])]
        u, c = np.unique(lab, return_counts=True)
        sev[t] = {str(x): int(y) for x, y in zip(u, c)}

    meta = {"arm": arm, "K": K, "seed": seed, "trainer_seed": trainer_seed,
            "t_label": t_label, "max_epochs": a.max_epochs,
            "subsets": {k: sorted(v) for k, v in subsets.items()},
            "cells_before_cut": raw_cells, "cells_after_cut": cut_cells,
            "n_common_query_cells": int(n_common), "composition": comp,
            "fine_composition_unmatched": fine, "status_composition": sev,
            "sites": {"A": ctx.get("site_A"), "B": ctx.get("site_B")},
            "donor_sites": {k: sorted({ctx["donor_site"][d] for d in v})
                            for k, v in subsets.items()},
            "x5_gap": X5_GAP, "x8_pooled_gap": X8_POOLED_GAP}

    if arm == "C" and n_common < MIN_N_COMMON:
        meta["supply_verdict"] = "composition_underpowered_by_supply"
        log(f"   WARNING: composition matching left only {n_common:,} cells per query "
            f"(< {MIN_N_COMMON:,}); pre-registered as supply-limited, reported as such")

    if a.dry_run:
        json.dump(meta, open(os.path.join(a.outdir, f"x9_plan{suffix}.json"), "w"), indent=2)
        log("dry run: draws, matching and marker partition settled; no training")
        return None

    import scvi
    scvi.settings.seed = trainer_seed if trainer_seed is not None else seed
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

    gA = ref_and_score(masks["S_A"], "S_A ref (COVID)", [("S_A->S_B", masks["S_B"])])
    gC = ref_and_score(masks["S_C"], "S_C ref (COVID)",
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
    log(f"arm {arm} seed {seed}: yardstick {yard:+.3f} | {t_label} {test:+.3f} | "
        f"gap {yard - test:+.3f}   (x8 pooled {X8_POOLED_GAP:+.3f}, x5 {X5_GAP:+.3f})")
    log("=" * 78)
    with open(os.path.join(a.outdir, f"x9{suffix}.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    log(f"wrote x9{suffix}.json")
    return {"arm": arm, "seed": seed, "trainer_seed": trainer_seed, "yardstick": yard,
            "test": test, "gap": yard - test, "n_common_query_cells": int(n_common)}


def main():
    a = build_parser().parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    ctx = load_context(a)
    seeds = [int(x) for x in a.seeds.split(",") if x.strip()]
    arms = [x.strip() for x in a.arms.split(",") if x.strip()]

    ksite, siteA, siteB = pick_site_pair(ctx, a.donors_per_side)
    ctx["K_site"], ctx["site_A"], ctx["site_B"] = ksite, siteA, siteB
    log(f"arm S sizing (pre-registered rule): site_A={siteA} "
        f"({len(ctx['covid_by_site'][siteA])} COVID), site_B={siteB} "
        f"({len(ctx['covid_by_site'][siteB])} COVID) -> K_site={ksite}")
    if ksite < MIN_K_SITE:
        log(f"   K_site {ksite} < {MIN_K_SITE}: arm S is INFEASIBLE BY SUPPLY, skipped and "
            f"reported as such. The falsification test does not exist on this cohort.")
        arms = [x for x in arms if x not in ("S", "K")]
    elif ksite >= a.donors_per_side:
        log(f"   K_site == K: arm S is read directly against x8's +{X8_POOLED_GAP:.4f}; "
            f"arm K is not needed and is skipped.")
        arms = [x for x in arms if x != "K"]

    summary = {"arms_run": arms, "K_site": ksite, "site_A": siteA, "site_B": siteB,
               "covid_by_site": {k: len(v) for k, v in ctx["covid_by_site"].items()},
               "donor_site_ambiguous": ctx["donor_site_ambiguous"],
               "min_type_cells": MIN_TYPE_CELLS, "min_n_common": MIN_N_COMMON,
               "per_run": [], "failures": {}}

    jobs = []
    for arm in arms:
        for s in seeds:
            jobs.append((arm, s, f"_{arm}_seed{s}", None))
        if arm == "C":
            jobs.append(("C", seeds[0], f"_C_seed{seeds[0]}_trainer{a.trainer_probe_seed}",
                         a.trainer_probe_seed))
    log(f"plan: {len(jobs)} runs -> " + ", ".join(f"{j[0]}/{j[1]}" +
        ("" if j[3] is None else f"/trainer{j[3]}") for j in jobs))

    for i, (arm, s, suffix, tseed) in enumerate(jobs):
        log("#" * 78)
        log(f"RUN {i+1} of {len(jobs)}: arm {arm}, draw seed {s}" +
            ("" if tseed is None else f", TRAINER-NOISE PROBE (scvi seed {tseed})"))
        log("#" * 78)
        try:
            r = run_once(a, ctx, arm, s, suffix, trainer_seed=tseed)
        except SystemExit as e:                     # one arm failing must not lose the rest
            log(f"RUN FAILED: {e}")
            summary["failures"][suffix] = str(e)
            continue
        except Exception as e:                      # noqa: BLE001 -- same reason
            log(f"RUN FAILED ({type(e).__name__}): {e}")
            summary["failures"][suffix] = f"{type(e).__name__}: {e}"
            continue
        if r is not None:
            summary["per_run"].append(r)
        with open(os.path.join(a.outdir, "x9_summary.json"), "w") as fh:
            json.dump(summary, fh, indent=2)

    log("")
    log("#" * 78)
    log("x9 RUNS COMPLETE -- the pre-registered read is x9_pool.py, not these numbers")
    log("#" * 78)
    for p in summary["per_run"]:
        log(f"  arm {p['arm']} seed {p['seed']}"
            + (f" trainer{p['trainer_seed']}" if p["trainer_seed"] is not None else "")
            + f": yardstick {p['yardstick']:+.3f} | test {p['test']:+.3f} | "
              f"gap {p['gap']:+.3f} | query cells {p['n_common_query_cells']:,}")
    if summary["failures"]:
        log(f"  {len(summary['failures'])} run(s) failed: "
            f"{sorted(summary['failures'])}")
    with open(os.path.join(a.outdir, "x9_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    log("wrote x9_summary.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
