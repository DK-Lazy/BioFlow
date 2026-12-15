"""x7 -- the disease-state transfer, with the two defects x6b exposed actually fixed.

WHAT x6b RETURNED (2026-12-15, Kaggle x6-disease-state-transfer v3, 35m52s, T4 x2)
----------------------------------------------------------------------------------
  seed 0: yardstick +0.883 | state +0.890 | gap -0.006
  seed 1: yardstick +0.929 | state +0.867 | gap +0.062
  seed 2: yardstick +0.770 | state +0.539 | gap +0.232
  pre-registered replicate verdict: partial_or_ambiguous          <- stands, not re-read

That verdict is reported as it came out. x7 does not reinterpret it. What x7 acts on is
two things x6b's own logs proved about the DESIGN, neither of which is a result:

DEFECT 1 -- the healthy side never varied.
  `pick_control_side` is exhaustive and unseeded: it returns the 18-of-23 healthy subset
  whose cell count is closest to the mean of the four COVID sides. That target is 103,845
  / 106,603 / 108,213 across the three seeds, and 18 healthy donors can supply at most
  90,125 cells. The target is unreachable in every seed, so "closest" is always "largest",
  and all three seeds used the IDENTICAL 18 healthy donors (90,125 cells, three times).
  The C(23,5)=33,649 enumeration never had a choice to make. So x6b replicated the COVID
  side three times and the healthy side zero times: the across-seed spread in the state
  arm is entirely the reference fit S_C moving, and the state arm's own sampling variance
  was never measured.

DEFECT 2 -- the cell-count confound the matching was built to kill is still there.
  Query sizes in x6b: within-state arms ~104k/107k/108k cells, state arm 90,125 every
  time -- 13.2%, 15.4%, 16.7% fewer. A cell-poorer query gives noisier per-marker
  readability, which depresses r_state for a reason that has nothing to do with being
  healthy. The deficit also GROWS with the seed, in the same direction as the hypothesis.
  x6's docstring named this as the one quantity that could manufacture the effect, and
  then failed to control it, because it tried to raise the healthy side to the COVID side
  instead of lowering both to a common floor.

ALSO MEASURED, and the reason seeding changes here: x6b seed 0 did NOT reproduce v2,
although the seed, the donor subsets and the cell counts were identical.
  v2       : yardstick 0.8827073414447775 | state 0.875232665216795 | gap +0.0075
  x6b seed0: yardstick 0.8834714629988834 | state 0.889564842571367 | gap -0.0061
`np.random.default_rng(seed)` fixes only the donor draw; totalVI/torch training was never
seeded, so every x6 number carries an unmeasured run-to-run component. On this one pair it
moves the gap by 0.014 -- small against x6b's across-seed gap spread of 0.238, so it does
not overturn x6b's verdict, but it was undeclared and it is fixed here rather than argued
about.

WHAT x7 CHANGES (all four fixed here, before any x7 number exists)
------------------------------------------------------------------
1. H is DRAWN, not forced: 18 of the 23 healthy donors by the run's own rng, so the state
   arm varies across seeds like the COVID arms do. The draws still overlap by at least 13
   donors (18 of 23, pigeonhole) -- that is the healthy supply, it is a limitation, and it
   is logged per seed as the realised overlap rather than left to be inferred.
2. EVERY query set is cut to a common cell count N_s = min(cells(S_B), cells(S_D),
   cells(H)) for that seed, by uniform sampling without replacement from the run's rng.
   The cut is applied to the cell MASK, so RNA, ADT and obs stay aligned by construction.
   All three query sets then hold exactly the same number of cells and the arms differ in
   donor state, not in query size. Reference sets (S_A, S_C) are both 18-donor COVID sets
   and are left alone; that asymmetry is logged.
3. scvi.settings.seed is set per run, so a repeat is reproducible as far as scvi allows.
4. The seed list contains 0 TWICE. The two seed-0 runs share every draw, so whatever
   separates them is pure run-to-run training noise. It is measured and reported, not
   assumed to be zero. Only the FIRST seed-0 run enters the replicate statistics; the
   duplicate is a noise probe and is excluded from mean/CI by construction.

PRE-REGISTERED READ -- fixed now, before x7 has produced a single number
------------------------------------------------------------------------
Per independent seed s:   g_s = yardstick_s - state_s      (x5's comparable gap = +0.206)

PRIMARY. Percentile bootstrap over the independent seeds, 10,000 resamples, bootstrap rng
seeded 20261215, giving a 95% CI for mean(g):
  * CI entirely below 0.05  -> donor disease state does NOT account for x5's gap. With the
    clone crosswalk showing 99 of 100 matched markers share the antibody clone, that gap is
    then protocol + chemistry + depth + site + pooling, i.e. the ASSAY.
  * CI entirely above 0.10  -> state is a substantial component of x5's gap, and x5's
    cohort claim downgrades to cohort-or-case-mix.
  * CI spanning either bound -> UNDERPOWERED, reported as such, together with the seed
    count a 0.05-wide CI would need at the observed spread. No third reading is invented.

SECONDARY, and this one is the methodological point. x6b's three seeds had
Spearman(yardstick_s, g_s) = -1.0: the worse the draw, the bigger the gap. x6's
pre-registration asserted the opposite -- that the yardstick "carries the noise floor and
divides out of it". If |Spearman(yardstick_s, g_s)| > 0.8 again here, that assumption is
declared FALSE in the methods: the gap is not a noise-free contrast, it co-moves with the
noise floor, and no number of seeds rescues this geometry. That is a finding about the
design and it is reported whatever the primary says.

TERTIARY. The run-to-run noise from the duplicated seed 0, reported as |g_0a - g_0b| and
compared with the across-seed SD of g. If it is not small against that SD, the replicate
statistics are measuring the trainer and the primary read is void.

NOT RE-OPENED: markers, cognate genes, the ceiling, the 14-epoch budget, the marker
partition against cohort 2's gene presence. All come from x2/x3/x4/x5 unchanged, so x7's
vectors stay on x5's axis.
"""
import argparse, json, os, time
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
BOOT_SEED = 20261215


def cut_mask_to(mask, n_target, rng, tag):
    """Turn bits off in `mask` until it selects exactly n_target cells, uniformly.

    Applied to the MASK rather than to a matrix on purpose: every downstream view
    (genes1[mask], adt1[mask], obs1.loc[mask]) is then cut identically, so RNA, protein and
    metadata cannot drift apart. Uniform sampling without replacement preserves the query's
    cell-type composition in expectation; it is cell COUNT, not composition, that x7
    equalises, and composition is a donor property that must stay free to differ.
    """
    idx = np.flatnonzero(mask)
    if len(idx) == n_target:
        log(f"   {tag}: already {n_target:,} cells, nothing cut")
        return mask
    if len(idx) < n_target:
        raise SystemExit(f"{tag} has {len(idx)} cells, fewer than the common floor "
                         f"{n_target}; the floor is a min over these sets and cannot be "
                         f"below one of them")
    keep = rng.choice(idx, size=n_target, replace=False)
    out = np.zeros_like(mask)
    out[keep] = True
    log(f"   {tag}: {len(idx):,} -> {n_target:,} cells "
        f"({(len(idx)-n_target)/len(idx):.1%} dropped)")
    return out


def build_parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("--c1-dir", default="/kaggle/input/x1")
    ap.add_argument("--c2-dir", required=True,
                    help="x5a output dir; read ONLY for gene_subset_features.tsv so the "
                         "marker partition reproduces x5's. No cohort-2 matrix is loaded.")
    ap.add_argument("--crosswalk", required=True)
    ap.add_argument("--outdir", default="/kaggle/working")
    ap.add_argument("--batch-key", default="patient_id")
    ap.add_argument("--donor-key", default="patient_id")
    ap.add_argument("--status-key", default="Status_on_day_collection_summary")
    ap.add_argument("--max-epochs", type=int, default=14)
    ap.add_argument("--donors-per-side", type=int, default=18)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--seeds", default="0,0,1,2,3,4,5",
                    help="comma separated. The FIRST value is deliberately repeated: the "
                         "two runs share every draw, so their difference is pure "
                         "run-to-run training noise. The duplicate is a noise probe and "
                         "is excluded from the replicate statistics.")
    ap.add_argument("--dry-run", action="store_true")
    return ap


def run_once(a, suffix=""):
    """One independent draw of the whole geometry. Returns None on --dry-run."""
    rng = np.random.default_rng(a.seed)
    os.makedirs(a.outdir, exist_ok=True)
    K = a.donors_per_side

    # --- markers: x5's partition, so the vectors are x5's vectors ------------------------
    c1_adt_names, c1_gene_names = read_feature_names(a.c1_dir)
    table = build_marker_table(a.crosswalk, c1_adt_names, c1_gene_names)
    inc = [t for t in table if t["status"] == "included"]
    gh, grows = read_tsv(os.path.join(a.c2_dir, "gene_subset_features.tsv"))
    if "present_in_cohort2" not in gh:
        raise SystemExit("cohort 2's gene_subset_features.tsv has no present_in_cohort2 "
                         "column; x7 needs it to reproduce x5's marker partition")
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
    log(f"markers: {len(inc)} included; x5 partition reproduced -> clean {len(clean)}, "
        f"partial {len(partial)}, absent {len(absent)}, no_adt {len(no_adt)}")
    if len(clean) != 107:
        log(f"WARNING: {len(clean)} clean markers, x5 had 107. The headline is still "
            f"computed on the clean set, but it is no longer x5's exact marker list.")

    # --- donors, by disease state --------------------------------------------------------
    mh1, n1_meta, _ = scan_meta(os.path.join(a.c1_dir, "cell_meta.tsv"),
                                [a.batch_key, a.donor_key])
    if a.status_key not in mh1:
        raise SystemExit(f"cell_meta.tsv has no {a.status_key} column")
    mh1, mr1 = read_tsv(os.path.join(a.c1_dir, "cell_meta.tsv"))
    batch1 = np.array(col(mh1, mr1, a.batch_key))
    donor1 = np.array(col(mh1, mr1, a.donor_key))
    status1 = np.array(col(mh1, mr1, a.status_key))
    dstat = donor_status(donor1, status1)
    cnt = {}
    for d in donor1:
        cnt[d] = cnt.get(d, 0) + 1
    by_state = {}
    for d, s in dstat.items():
        by_state.setdefault(s, []).append(d)
    unknown = sorted(set(dstat.values()) - set(CASE_STATES) - set(CONTROL_STATES)
                     - set(EXCLUDED_STATES))
    if unknown:
        raise SystemExit(f"unclassified status values {unknown}; x7 will not decide at "
                         f"runtime whether they are cases, controls or neither")
    cases = [d for d, s in dstat.items() if s in CASE_STATES]
    controls = [d for d, s in dstat.items() if s in CONTROL_STATES]
    log(f"cases (COVID) {len(cases)} | controls (Healthy) {len(controls)}")
    if len(cases) < 4 * K:
        raise SystemExit(f"need {4*K} case donors, have {len(cases)}")
    if len(controls) < K:
        raise SystemExit(f"need {K} control donors, have {len(controls)}")

    # x5's nesting exactly, for the four COVID sides.
    sub = list(rng.choice(np.array(sorted(cases)), size=4 * K, replace=False))
    hL, hR, _, _ = equal_size_donor_split(sub, [cnt[d] for d in sub], rng, 2 * K)
    hL, hR = sorted(hL), sorted(hR)
    sA, sB, _, _ = equal_size_donor_split(hL, [cnt[d] for d in hL], rng, K)
    sC, sD, _, _ = equal_size_donor_split(hR, [cnt[d] for d in hR], rng, K)

    # FIX 1: H is drawn, not forced. x6b forced it and got the same 18 donors every seed.
    sH = set(rng.choice(np.array(sorted(controls)), size=K, replace=False).tolist())
    log(f"H drawn: {K} of {len(controls)} healthy donors, {sum(cnt[d] for d in sH):,} cells "
        f"(x6b forced this set and drew the identical 18 in all three seeds)")

    subsets = {"S_A": sA, "S_B": sB, "S_C": sC, "S_D": sD, "H": sH}
    for k, v in subsets.items():
        assert len(v) == K, f"{k} has {len(v)} donors, not K={K}"
    ks = list(subsets)
    for i, k1n in enumerate(ks):
        for k2n in ks[i + 1:]:
            assert not (set(subsets[k1n]) & set(subsets[k2n])), f"{k1n}/{k2n} share a donor"
    masks = {k: np.fromiter((d in set(v) for d in donor1), bool, len(donor1))
             for k, v in subsets.items()}
    raw_cells = {k: int(m.sum()) for k, m in masks.items()}

    # FIX 2: every QUERY set down to one common cell count. S_A and S_C are references and
    # are not cut; both are 18-donor COVID sets, and that asymmetry is logged, not hidden.
    n_common = min(raw_cells["S_B"], raw_cells["S_D"], raw_cells["H"])
    log(f"common query cell floor = min(S_B {raw_cells['S_B']:,}, S_D "
        f"{raw_cells['S_D']:,}, H {raw_cells['H']:,}) = {n_common:,}")
    for k in ("S_B", "S_D", "H"):
        masks[k] = cut_mask_to(masks[k], n_common, rng, k)
    cut_cells = {k: int(m.sum()) for k, m in masks.items()}
    assert cut_cells["S_B"] == cut_cells["S_D"] == cut_cells["H"] == n_common
    log(f"references left uncut: S_A {cut_cells['S_A']:,} cells, S_C "
        f"{cut_cells['S_C']:,} cells (both 18-donor COVID sets)")

    if a.dry_run:
        json.dump({"K": K, "seed": a.seed, "n_cells_c1": int(n1_meta),
                   "by_state": {s: len(v) for s, v in by_state.items()},
                   "subsets": {k: sorted(v) for k, v in subsets.items()},
                   "cells_before_cut": raw_cells, "cells_after_cut": cut_cells,
                   "n_common_query_cells": int(n_common),
                   "markers": {"clean": [t["marker"] for t in clean],
                               "partial": [t["marker"] for t in partial],
                               "absent": [t["marker"] for t in absent]}},
                  open(os.path.join(a.outdir, f"x7_plan{suffix}.json"), "w"), indent=2)
        log("dry run: draws, cuts and marker partition settled, stopping before training")
        return None

    # FIX 3: seed the trainer too. np.random.default_rng alone left totalVI unseeded, which
    # is why x6b seed 0 did not reproduce v2.
    import scvi
    scvi.settings.seed = a.seed
    log(f"scvi.settings.seed = {a.seed}")

    adt1, genes1 = load_matrices(a.c1_dir, n1_meta, c1_adt_names, c1_gene_names)
    import pandas as pd
    obs1 = pd.DataFrame({a.batch_key: pd.Categorical(batch1)})
    k1 = [c1_adt_names.index(t["marker"]) for t in scored]
    log(f"scoring {len(scored)} markers ({len(clean)} annotation-clean)")

    from scipy.stats import spearmanr
    out = {"K": K, "seed": a.seed, "max_epochs": a.max_epochs, "n_cells_c1": int(n1_meta),
           "status_key": a.status_key, "case_states": CASE_STATES,
           "control_states": CONTROL_STATES, "excluded_states": EXCLUDED_STATES,
           "donors_by_state": {s: len(v) for s, v in by_state.items()},
           "subsets": {k: sorted(v) for k, v in subsets.items()},
           "cells_before_cut": raw_cells, "cells_after_cut": cut_cells,
           "n_common_query_cells": int(n_common),
           "x5_reference": {"inrun_yardstick": 0.953, "cross_cohort": 0.747,
                            "gap": X5_GAP, "verdict": "cohort_effect"},
           "x6b_reference": {"gaps": [-0.006, 0.062, 0.232],
                             "verdict": "partial_or_ambiguous"},
           "controls": {}, "results": {}}

    def headline(name, va, vb, label_a, label_b):
        nclean = len(clean)
        s_clean = float(spearmanr(va[:nclean], vb[:nclean]).statistic)
        s_all = float(spearmanr(va, vb).statistic)
        out["controls"][f"spearman_clean_{name}"] = s_clean
        out["controls"][f"spearman_allmarkers_{name}"] = s_all
        log("=" * 78)
        log(f"{name}: Spearman({label_a}, {label_b})")
        log(f"   clean markers only (n={nclean})  = {s_clean:+.3f}   <- the number that counts")
        log(f"   all scored markers (n={len(va)}) = {s_all:+.3f}")
        log("=" * 78)
        return s_clean

    def ref_and_score(fit_mask, fit_tag, queries):
        mod, tr, z = fit_reference(genes1, c1_gene_names, obs1, a.batch_key,
                                   fit_mask, a.max_epochs, fit_tag)
        levels = set(tr.obs[a.batch_key].astype(str))
        y_fit = np.log1p(adt1[fit_mask][:, k1])
        got = {}
        for tag, qmask in queries:
            zq = score_query(mod, levels, genes1[qmask], c1_gene_names,
                             obs1.loc[qmask].reset_index(drop=True), a.batch_key,
                             a.max_epochs, tag)
            got[tag] = per_marker_r(adt1[qmask], k1, ridge_predict(z, y_fit, zq), rng)
            log(f"{tag} scored: {int(qmask.sum()):,} cells")
        del mod, tr, z
        return got

    gA = ref_and_score(masks["S_A"], "S_A ref (COVID)", [("S_A->S_B", masks["S_B"])])
    gC = ref_and_score(masks["S_C"], "S_C ref (COVID)",
                       [("S_C->S_D", masks["S_D"]), ("S_C->H(Healthy)", masks["H"])])

    y1, y2, st = gA["S_A->S_B"], gC["S_C->S_D"], gC["S_C->H(Healthy)"]
    r1 = [d["r"] for d in y1]
    r2 = [d["r"] for d in y2]
    rs = [d["r"] for d in st]
    out["results"]["matched"] = [
        {"marker": t["marker"], "genes": t["genes"], "composite": t["composite"],
         "r_y1_covid": a1, "r_y2_covid": a2, "r_state_healthy": a3}
        for t, a1, a2, a3 in zip(scored, r1, r2, rs)]

    yard = headline("inrun_yardstick", np.array(r1), np.array(r2),
                    "y1 (S_A->S_B, COVID)", "y2 (S_C->S_D, COVID)")
    s_head = headline("state", np.array(r1), np.array(rs),
                      "y1 (S_A->S_B, COVID)", "r_state (S_C->H, Healthy)")
    out["controls"]["median_r_y1_clean"] = float(np.median(r1[:len(clean)]))
    out["controls"]["median_r_state_clean"] = float(np.median(rs[:len(clean)]))
    out["controls"]["gap"] = float(yard - s_head)
    log(f"gap (yardstick - state) = {yard - s_head:+.3f}   "
        f"(x5's comparable gap = {X5_GAP:+.3f}; x6b's three were -0.006/+0.062/+0.232)")
    with open(os.path.join(a.outdir, f"x7_state{suffix}.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    log(f"wrote x7_state{suffix}.json")
    return {"seed": a.seed, "yardstick": yard, "state": s_head, "gap": yard - s_head,
            "n_common_query_cells": int(n_common),
            "cells_before_cut": raw_cells,
            "subsets": {k: sorted(v) for k, v in subsets.items()}}


def main():
    a = build_parser().parse_args()
    raw = [int(x) for x in a.seeds.split(",") if x.strip()] or [a.seed]
    os.makedirs(a.outdir, exist_ok=True)
    seen, plan = {}, []
    for sd in raw:
        n = seen.get(sd, 0)
        seen[sd] = n + 1
        plan.append((sd, n, f"_seed{sd}" + ("" if n == 0 else chr(ord('b') + n - 1))))
    probes = [p for p in plan if p[1] > 0]
    log(f"plan: {len(plan)} runs -- {len(plan)-len(probes)} independent draws"
        + (f" plus {len(probes)} repeat(s) of seed(s) "
           f"{sorted({p[0] for p in probes})} as a run-to-run noise probe"
           if probes else ""))

    per = []
    for i, (sd, occ, suffix) in enumerate(plan):
        a.seed = sd
        log("#" * 78)
        log(f"RUN {i+1} of {len(plan)}: seed {sd}"
            + ("  -- INDEPENDENT DRAW" if occ == 0 else
               "  -- REPEAT, noise probe, excluded from the replicate statistics"))
        log("#" * 78)
        r = run_once(a, suffix=suffix)
        if r is None:
            continue
        r["is_probe"] = occ > 0
        per.append(r)
    if not per:
        return 0

    indep = [p for p in per if not p["is_probe"]]
    gaps = [p["gap"] for p in indep]
    yards = [p["yardstick"] for p in indep]
    states = [p["state"] for p in indep]

    log("")
    log("#" * 78)
    log(f"x7 REPLICATES -- {len(indep)} independent draws, "
        f"{len(per)-len(indep)} repeat(s)")
    log("#" * 78)
    for p in per:
        log(f"  seed {p['seed']}{' (repeat)' if p['is_probe'] else '         '}: "
            f"yardstick {p['yardstick']:+.3f} | state {p['state']:+.3f} | "
            f"gap {p['gap']:+.3f} | query cells {p['n_common_query_cells']:,}")

    summary = {"x5_gap": X5_GAP, "per_run": per,
               "n_independent": len(indep), "n_probe": len(per) - len(indep)}

    # ---- TERTIARY first: if the trainer is the thing being measured, nothing else counts.
    noise = None
    by_seed = {}
    for p in per:
        by_seed.setdefault(p["seed"], []).append(p)
    pairs = [(v[0], v[1]) for v in by_seed.values() if len(v) > 1]
    sd_g = float(np.std(gaps, ddof=1)) if len(gaps) > 1 else float("nan")
    if pairs:
        noise = max(abs(x["gap"] - y["gap"]) for x, y in pairs)
        log("")
        log(f"TERTIARY run-to-run noise (same seed, same draws, repeated run):")
        for x, y in pairs:
            log(f"   seed {x['seed']}: gap {x['gap']:+.3f} vs {y['gap']:+.3f}  "
                f"-> |delta| = {abs(x['gap']-y['gap']):.4f}")
        log(f"   across-seed SD of gap = {sd_g:.4f}")
        if not np.isnan(sd_g) and noise > 0.5 * sd_g:
            log("   VOID: run-to-run noise is more than half the across-seed SD. The "
                "replicate statistics are measuring the trainer, not the donors, and the "
                "PRIMARY read below does not stand.")
        else:
            log("   run-to-run noise is small against the across-seed spread; the "
                "replicate statistics are about the donor draws.")
        summary["run_to_run_noise"] = {"max_abs_gap_delta": float(noise),
                                       "across_seed_sd_gap": sd_g}

    if len(indep) < 3:
        log("fewer than 3 independent draws; no CI is computed")
        with open(os.path.join(a.outdir, "x7_replicates.json"), "w") as fh:
            json.dump(summary, fh, indent=2)
        return 0

    # ---- PRIMARY: percentile bootstrap CI for mean(gap), parameters fixed in the docstring
    bs = np.random.default_rng(BOOT_SEED)
    g = np.array(gaps)
    boot = np.array([bs.choice(g, size=len(g), replace=True).mean() for _ in range(10000)])
    lo, hi = (float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5)))
    mg = float(g.mean())
    log("")
    log(f"  yardstick: mean {np.mean(yards):+.3f}  median {np.median(yards):+.3f}  "
        f"min {min(yards):+.3f}  max {max(yards):+.3f}")
    log(f"  state    : mean {np.mean(states):+.3f}  min {min(states):+.3f}  "
        f"max {max(states):+.3f}")
    log(f"  GAP      : mean {mg:+.3f}  SD {sd_g:.3f}  95% CI [{lo:+.3f}, {hi:+.3f}]"
        f"   (x5's comparable gap = {X5_GAP:+.3f})")
    log("")
    log("PRE-REGISTERED PRIMARY READ (fixed in the docstring before this run existed):")
    log("   CI entirely below 0.05  -> state does NOT explain x5's gap; it is the ASSAY")
    log("   CI entirely above 0.10  -> state is substantial; x5 downgrades to "
        "cohort-or-case-mix")
    log("   CI spanning either bound -> UNDERPOWERED, reported as such")
    if hi < 0.05:
        verdict = "state_does_not_explain_x5__gap_is_assay"
    elif lo > 0.10:
        verdict = "state_substantial__x5_downgrades_to_cohort_or_case_mix"
    else:
        verdict = "underpowered"
        need = int(np.ceil((2 * 1.96 * sd_g / 0.05) ** 2)) if sd_g > 0 else 0
        log(f"   at the observed SD {sd_g:.3f}, a 0.05-wide CI would need about {need} "
            f"independent draws ({need * 12} min of T4 at x6b's per-draw cost)")
        summary["seeds_needed_for_0.05_ci"] = need
    log(f"   -> {verdict}")

    # ---- SECONDARY: is the gap actually a noise-free contrast?
    from scipy.stats import spearmanr
    rho = float(spearmanr(yards, gaps).statistic)
    log("")
    log(f"PRE-REGISTERED SECONDARY: Spearman(yardstick, gap) over the independent draws "
        f"= {rho:+.3f}   (x6b's three seeds gave -1.000)")
    if abs(rho) > 0.8:
        did = "violated"
        log("   DiD ASSUMPTION VIOLATED: the gap co-moves with the noise floor instead of "
            "dividing out of it. x6's claim that the yardstick 'carries the noise floor' "
            "is false in this geometry, and more seeds do not fix it. Report in methods.")
    else:
        did = "holds"
        log("   the gap does not track the noise floor; the difference-in-differences "
            "reading is supported in this geometry.")

    summary.update({"gap": {"mean": mg, "sd": sd_g, "ci95": [lo, hi], "all": gaps},
                    "yardstick": {"mean": float(np.mean(yards)),
                                  "median": float(np.median(yards)),
                                  "min": float(min(yards)), "max": float(max(yards)),
                                  "all": yards},
                    "state": {"mean": float(np.mean(states)), "all": states},
                    "prereg_verdict_primary": verdict,
                    "prereg_secondary_spearman_yardstick_gap": rho,
                    "prereg_secondary_did_assumption": did})
    with open(os.path.join(a.outdir, "x7_replicates.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    log("wrote x7_replicates.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
