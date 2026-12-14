#!/usr/bin/env python3
"""Stage 1: capture-repeat atlas for the full surface panel (confirmation donors, CD4 helper T cells).

For every ADT channel: donor summaries at the fixed composition W, within-pool pair contrasts in well A and
well B, and their agreement (Pearson r, sign agreement) with donor-weight intervals. No RNA and no prediction is
used: this is the denominator ("is there a reproducible between-person signal to predict?") for every marker."""
import argparse, json, re
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp

ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--draws", type=int, default=4000); ap.add_argument("--seed", type=int, default=613)
a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
pipe = Path(a.repo) / "pipeline"; lock = pipe / "confirmation_preflight"; data = pipe / "data"
cfg = json.loads((lock / "prediction_config.json").read_text()); W = cfg["A_development_composition"]
L = pd.read_csv(lock / "confirm_cell_keys.tsv.gz", sep="\t", dtype={"donor": str})
z = np.load(data / "confirmation_adt_full_panel.npz")
X = sp.csr_matrix((z["data"], z["indices"], z["indptr"]), shape=tuple(z["shape"]))
feats = [f for f in (data / "confirmation_adt_features.txt").read_text().split("\n") if f]
assert X.shape == (len(L), len(feats)), (X.shape, len(L), len(feats))
C = pd.read_csv(data / "confirmation_adt.tsv.gz", sep="\t")
assert (C.label_row.to_numpy() == np.arange(len(L))).all()
psum = C.surface_panel_sum.clip(lower=1).to_numpy()
# cross-check: the six frozen endpoint columns must equal the full-panel columns
name_of = {"cd27": "CD27", "cd28": "CD28", "cd38": "CD38", "cd45ra": "CD45RA", "cd45ro": "CD45RO", "cd62l": "CD62L"}
def short(f):
    return re.sub(r"-TotalSeqC$", "", re.sub(r"^anti-(human|mouse|rat|human/mouse|mouse/human|mouse/rat)[-/]?", "", f, flags=re.I))
S = [short(f) for f in feats]
for k, nm in name_of.items():
    j = [i for i, s in enumerate(S) if s == nm or s.startswith(nm + "-(")]
    assert len(j) == 1, (nm, [S[i] for i in j]); assert (X[:, j[0]].toarray().ravel() == C[k].to_numpy()).all(), nm
Y = np.log1p(1000.0 * X.toarray() / psum[:, None])
# Isotype controls are named by the literal token "Isotype-Ctrl". Matching IgG/IgM/Ctrl as well was wrong:
# it caught anti-human-IgM, an antibody *against* IgM and a real B-cell marker. Same predicate as s2/atlas_common.
iso = np.array([bool(re.search(r"isotype", f, re.I)) for f in feats])

G = ["pool", "donor", "well_role", "rna_label"]
df = pd.concat([L[G].reset_index(drop=True), pd.DataFrame(Y, columns=feats)], axis=1)
m = df.groupby(G)[feats].mean()
obs = m.mul(m.index.get_level_values("rna_label").map(W), axis=0).groupby(level=G[:3]).sum()
oA, oB = obs.xs("A", level="well_role"), obs.xs("B", level="well_role"); oB = oB.loc[oA.index]
pools = oA.index.get_level_values("pool").to_numpy(); I, J = [], []
for p in np.unique(pools):
    loc = np.flatnonzero(pools == p); i, j = np.triu_indices(len(loc), 1); I.append(loc[i]); J.append(loc[j])
I, J = np.concatenate(I), np.concatenate(J)
rng = np.random.default_rng(a.seed); w = np.vstack([np.ones(len(oA)), rng.exponential(size=(a.draws, len(oA)))])
pw = w[:, I] * w[:, J]; pw /= pw.sum(1, keepdims=True)
rows = []
raw_mean = np.asarray(X.mean(0)).ravel(); det = np.asarray((X > 0).mean(0)).ravel()
for k, f in enumerate(feats):
    dA = oA[f].to_numpy()[I] - oA[f].to_numpy()[J]; dB = oB[f].to_numpy()[I] - oB[f].to_numpy()[J]
    ca, cb = dA[None] - pw @ dA[:, None].ravel()[None].T if False else dA[None] - (pw @ dA)[:, None], dB[None] - (pw @ dB)[:, None]
    r = (pw * ca * cb).sum(1) / np.sqrt((pw * ca ** 2).sum(1) * (pw * cb ** 2).sum(1))
    sgn = pw @ (np.sign(dA) == np.sign(dB)).astype(float)
    mse_rep, mse0 = (pw * (dA - dB) ** 2).sum(1), (pw * dB ** 2).sum(1)
    cB = 1 - mse_rep / (2 * mse0)
    rows.append(dict(feature=f, marker=S[k], isotype_control=bool(iso[k]), mean_count=raw_mean[k], detection=det[k],
                     sd_donor_B=float(oB[f].std()), repeat_r=r[0], repeat_r_lo=np.quantile(r[1:], .025),
                     repeat_r_hi=np.quantile(r[1:], .975), repeat_sign=sgn[0], cB_exch=cB[0],
                     cB_lo=np.quantile(cB[1:], .025), cB_hi=np.quantile(cB[1:], .975)))
T = pd.DataFrame(rows).sort_values("repeat_r", ascending=False)
T.to_csv(out / "ceiling_atlas.tsv", sep="\t", index=False)
ni = T[~T.isotype_control]
summ = dict(n_channels=len(T), n_isotype=int(T.isotype_control.sum()), n_donors=len(oA), n_pairs=len(I),
            n_reliable_r_ge_0_7=int((ni.repeat_r >= .7).sum()), n_reliable_lo_gt_0_5=int((ni.repeat_r_lo > .5).sum()),
            median_repeat_r=float(ni.repeat_r.median()),
            check_cd27_r=float(T.set_index("marker").loc["CD27", "repeat_r"]),
            isotype_max_r=float(T[T.isotype_control].repeat_r.max()) if T.isotype_control.any() else None)
(out / "ceiling_atlas_summary.json").write_text(json.dumps(summ, indent=1)); print(json.dumps(summ, indent=1))
pd.set_option("display.width", 200); print(T[["marker", "mean_count", "repeat_r", "repeat_r_lo", "repeat_r_hi", "repeat_sign"]].round(3).head(15).to_string(index=False))
print(T[["marker", "mean_count", "repeat_r", "repeat_r_lo", "repeat_r_hi"]].round(3).tail(8).to_string(index=False))
