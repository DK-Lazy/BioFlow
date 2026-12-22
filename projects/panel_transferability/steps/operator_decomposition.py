#!/usr/bin/env python3
"""Operator decomposition behind draft section 2.7.  Reads only frozen outputs.

Nothing here is a new experiment: every quantity is an algebraic re-reading of
results/p1_model_free_S.tsv and results/p3_normalised.tsv.  No new estimator, no
new run, no pre-registered look is consumed.  It computes:

  (a) the v0.2 diagnostic -- how far normalisation moves each contrast, and the
      bootstrap CI on the difference of the two moves; and
  (b) the exact split of the normalisation operator into

          d_norm_site = (r_T - r_B)/c_B  +  r_T (1/c_T - 1/c_B)
                      =      t1          +          t2

      where t1 is the same-denominator term (cross-marker re-weighting only) and
      t2 is the between-set ceiling-DIFFERENCE term.

      HISTORY, corrected 2026-12-22 (draft v0.5).  This docstring previously
      concluded "the fall of the correlation comes from t2, not from t1".  That
      reading is WITHDRAWN and so is its successor.  The split above is one
      member of a one-parameter family in the shared denominator d: all choices
      are exact and have the same sum, but they move t2's across-site
      contribution between -0.700 and -0.527, so no term can be charged with the
      fall.  The correlations that appeared to interpret t2 are forced by
      algebra (r_T > 0 on 106/106, min +0.002187, makes sign(t2) a sign
      identity), and the within-site row is a back-solved residual, hence an
      identity.  Note also that this identity reproduces the POOLED-order
      normalised shift (to 4.8e-07), not p3's per-draw-ratio primary, from which
      it differs by up to 0.0220 (18.3% of its sd).  The script is kept as the
      audit trail for section 2.7's withdrawal; it asserts no mechanism.

Run:  python3 -I steps/operator_decomposition.py [--results DIR]
"""
import argparse, json
import numpy as np, pandas as pd
from scipy.stats import spearmanr

SEED = 20261216          # the series' seed, reused so resampling cannot be shopped
NBOOT = 10000


def sp(a, b):
    return spearmanr(a, b).correlation


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="projects/panel_transferability/results")
    a = ap.parse_args()
    p1 = pd.read_csv(f"{a.results}/p1_model_free_S.tsv", sep="\t", comment="#")
    p3 = pd.read_csv(f"{a.results}/p3_normalised.tsv", sep="\t", comment="#")
    m = p3.merge(p1, on="marker", suffixes=("", "_p1"))
    pr = m[m.in_primary.astype(str).str.lower().isin(["true", "1", "yes"])].reset_index(drop=True)
    n = len(pr)
    assert n == 106, f"expected p3's 106-marker primary, got {n}"
    out = {"n_markers": n}

    # ---- (a) the v0.2 diagnostic -------------------------------------------
    A_raw = sp(pr.d_mf_site, pr.d_site_totalvi)
    A_nrm = sp(pr.d_norm_site, pr.d_site_totalvi)
    W_raw = sp(pr.d_mf_within, pr.d_within_site_totalvi)
    W_nrm = sp(pr.d_norm_within, pr.d_within_site_totalvi)
    out.update(across_raw=A_raw, across_norm=A_nrm, within_raw=W_raw, within_norm=W_nrm,
               delta_across=A_nrm - A_raw, delta_within=W_nrm - W_raw,
               delta_diff=(A_nrm - A_raw) - (W_nrm - W_raw))
    rng = np.random.default_rng(SEED)
    bs = []
    for _ in range(NBOOT):
        s = pr.iloc[rng.integers(0, n, n)]
        v = ((sp(s.d_norm_site, s.d_site_totalvi) - sp(s.d_mf_site, s.d_site_totalvi))
             - (sp(s.d_norm_within, s.d_within_site_totalvi) - sp(s.d_mf_within, s.d_within_site_totalvi)))
        if np.isfinite(v):
            bs.append(v)
    bs = np.asarray(bs)
    out.update(boot_n=int(bs.size), delta_diff_ci=[float(np.percentile(bs, 2.5)),
                                                   float(np.percentile(bs, 97.5))])

    # ---- (b) the exact operator split --------------------------------------
    rB, rT, cB, cT = pr.r_mf_S_B, pr.r_mf_T, pr.ceiling_S_B, pr.ceiling_T
    t1 = (rT - rB) / cB
    t2 = rT * (1.0 / cT - 1.0 / cB)
    out["identity_max_abs_err"] = float(np.max(np.abs((t1 + t2) - (rT / cT - rB / cB))))
    out.update(across_t1_only=sp(t1, pr.d_site_totalvi),
               across_t1_plus_t2=sp(t1 + t2, pr.d_site_totalvi),
               rho_t2_vs_transfer_site=sp(t2, pr.d_site_totalvi),
               rho_t2_vs_ceiling_shift=sp(t2, cT - cB))
    # within site: t1 needs only c_B; t2 is not directly computable (no ceiling_S_D
    # in any frozen table) and is taken as the residual of the pooled normalised shift.
    t1w = pr.d_mf_within / cB
    t2w = pr.d_norm_within - t1w
    out.update(within_t1_only=sp(t1w, pr.d_within_site_totalvi),
               rho_t2within_vs_transfer_within=sp(t2w, pr.d_within_site_totalvi))
    # the across-site ceiling shift: mean is common mode and rank-invisible
    sh = cT - cB
    out.update(ceiling_shift_mean=float(sh.mean()), ceiling_shift_sd=float(sh.std(ddof=1)),
               ceiling_shift_common_mode_fraction=float(sh.mean() ** 2 / (sh.mean() ** 2 + sh.var(ddof=1))))

    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
