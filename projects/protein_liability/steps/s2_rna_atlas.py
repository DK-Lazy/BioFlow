#!/usr/bin/env python3
"""Stage 2: RNA imputability atlas for the full surface panel (confirmation donors, CD4 helper T cells).

The locked ridge recipe (alpha 0.01, 1,000 HVG, 32 PCs, seed 613) is fitted on development well-A cells for every
ADT channel and scored once per channel on the 41 confirmation donors against well B, next to the capture repeat.
Also records cell-level accuracy in well A, so "accuracy on cells" and "accuracy on people" can be compared across
the whole panel. Requires the parent repo with GEX fetched, b3_run.py (loaders) and dev_adt.h5."""
import argparse, json, re, sys, hashlib
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp

ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True); ap.add_argument("--b3", required=True); ap.add_argument("--devadt", required=True)
ap.add_argument("--out", required=True); ap.add_argument("--draws", type=int, default=4000)
a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, a.b3)
import b3_run as B  # noqa: E402
from sklearn.linear_model import Ridge  # noqa: E402
import h5py  # noqa: E402

D = B.load(argparse.Namespace(draws=a.draws))
W, cells, is_dev, devA, conf = D["W"], D["cells"], D["is_dev"], D["devA"], D["conf"]
pipe = Path(a.repo) / "pipeline"; lock = pipe / "confirmation_preflight"; data = pipe / "data"

# ---- development ADT, full panel -----------------------------------------------------------------
with h5py.File(a.devadt, "r") as f:
    X = sp.csc_matrix((f["data"][:], f["indices"][:], f["indptr"][:]), shape=tuple(int(v) for v in f.attrs["shape"]))
    dfeats = [b.decode() for b in f["features"][:]]; bc = [b.decode() for b in f["barcodes"][:]]
    well = [b.decode() for b in f["well"][:]]
pw_ = [re.search(r"DB(\d+)\D*SCG(\d+)", w) for w in well]
t = pd.DataFrame({"barcode": bc, "pool": [int(m.group(1)) for m in pw_], "well": [int(m.group(2)) for m in pw_], "col": np.arange(len(bc))})
left = devA[["pool", "well", "barcode"]].copy(); left["pool"] = left.pool.astype(int); left["well"] = left.well.astype(int)
mrg = left.merge(t, on=["pool", "well", "barcode"], how="left"); assert mrg.col.notna().all()
Cdev = X[:, mrg.col.to_numpy().astype(int)].T.toarray().astype(np.float64)  # cells x 140
cfeats = [f for f in (data / "confirmation_adt_features.txt").read_text().split("\n") if f]
assert dfeats == cfeats, "development and confirmation ADT feature order differ"
iso = np.array([bool(re.search(r"isotype", f, re.I)) for f in dfeats])
names = json.loads((lock / "support_manifest.json").read_text())["markers"]
ecol = {e: dfeats.index(names[e]) for e in B.ENDS}
# panel denominator: pick the definition that reproduces the frozen development readout
best = None
for lab, mask in [("non_isotype", ~iso), ("all_channels", np.ones(len(dfeats), bool))]:
    ps = np.clip(Cdev[:, mask].sum(1), 1, None)
    err = max(float(np.abs(np.log1p(1000 * Cdev[:, ecol[e]] / ps) - devA[e].to_numpy()).max()) for e in B.ENDS)
    B.log("panel definition", lab, "max abs dev vs frozen dev readout", err)
    if best is None or err < best[1]:
        best = (lab, err, ps)
assert best[1] < 1e-6, f"cannot reproduce the frozen development readout from dev_adt.h5 ({best[0]}: {best[1]})"
Ydev = np.log1p(1000 * Cdev / best[2][:, None])

# ---- locked ridge recipe for every channel --------------------------------------------------------
feats = B.projection(D["x"], is_dev)
fit = Ridge(alpha=.01).fit(feats[is_dev], Ydev, sample_weight=B.cell_weights(cells.loc[is_dev], W))
Pconf = fit.predict(feats[~is_dev])  # confirmation well-A cells x 140

# ---- confirmation ADT, full panel -----------------------------------------------------------------
L = pd.read_csv(B.P(lock / "confirm_cell_keys.tsv.gz"), sep="\t", dtype={"donor": str})
z = np.load(data / "confirmation_adt_full_panel.npz")
Xc = sp.csr_matrix((z["data"], z["indices"], z["indptr"]), shape=tuple(z["shape"]))
Cc = pd.read_csv(B.P(data / "confirmation_adt.tsv.gz"), sep="\t"); psum = Cc.surface_panel_sum.clip(lower=1).to_numpy()
Yc = np.log1p(1000.0 * Xc.toarray() / psum[:, None])
G = ["pool", "donor", "well_role", "rna_label"]
m = pd.concat([L[G], pd.DataFrame(Yc, columns=dfeats)], axis=1).groupby(G)[dfeats].mean()
obs = m.mul(m.index.get_level_values("rna_label").map(W), axis=0).groupby(level=G[:3]).sum()
oA, oB = obs.xs("A", level="well_role"), obs.xs("B", level="well_role")
cr = conf.reset_index(drop=True)
mp = pd.concat([cr[["pool", "donor", "rna_label"]], pd.DataFrame(Pconf, columns=dfeats)], axis=1).groupby(["pool", "donor", "rna_label"])[dfeats].mean()
pred = mp.mul(mp.index.get_level_values("rna_label").map(W), axis=0).groupby(level=["pool", "donor"]).sum()
idx = D["locked"].index; oA, oB, pred = oA.loc[idx], oB.loc[idx], pred.loc[idx]
# measured well-A values of the predicted cells (cell-level accuracy)
key = L.set_index("barcode"); rowA = key.index.get_indexer(cr.barcode); assert (rowA >= 0).all()
YcA = Yc[rowA]

pools = idx.get_level_values("pool").to_numpy(); upools = np.unique(pools); I, J, PP = [], [], []
for p in upools:
    loc = np.flatnonzero(pools == p); i, j = np.triu_indices(len(loc), 1); I.append(loc[i]); J.append(loc[j]); PP.append(np.full(len(i), p))
I, J, PP = np.concatenate(I), np.concatenate(J), np.concatenate(PP)
rng = np.random.default_rng(613); w = np.vstack([np.ones(len(idx)), rng.exponential(size=(a.draws, len(idx)))])
pwt = w[:, I] * w[:, J]
def pool_equal(loss):  # scorer convention: weighted mean within pool, pools equal
    return np.mean([(pwt[:, PP == p] * loss[PP == p]).sum(1) / pwt[:, PP == p].sum(1) for p in upools], axis=0)
def wcorr(x, y):
    q = pwt / pwt.sum(1, keepdims=True); cx, cy = x[None] - (q @ x)[:, None], y[None] - (q @ y)[:, None]
    return (q * cx * cy).sum(1) / np.sqrt((q * cx ** 2).sum(1) * (q * cy ** 2).sum(1))
def ci(v):
    return float(v[0]), float(np.quantile(v[1:], .025)), float(np.quantile(v[1:], .975))
rows = []
for k, f in enumerate(dfeats):
    dA = oA[f].to_numpy()[I] - oA[f].to_numpy()[J]; dB = oB[f].to_numpy()[I] - oB[f].to_numpy()[J]
    dP = pred[f].to_numpy()[I] - pred[f].to_numpy()[J]
    m0, mr, mn = pool_equal(dB ** 2), pool_equal((dA - dB) ** 2), pool_equal((dP - dB) ** 2)
    g, gr = ci(1 - mn / m0), ci(1 - mr / m0); rr, rn = ci(wcorr(dA, dB)), ci(wcorr(dP, dB))
    sd = float(np.std(YcA[:, k])); cellr = float(np.corrcoef(Pconf[:, k], YcA[:, k])[0, 1]) if sd > 0 else np.nan
    rows.append(dict(feature=f, isotype_control=bool(iso[k]), mean_count=float(Xc[:, k].mean()), detection=float((Xc[:, k] > 0).mean()),
                     rna_gain=g[0], rna_gain_lo=g[1], rna_gain_hi=g[2], repeat_gain=gr[0], repeat_gain_lo=gr[1], repeat_gain_hi=gr[2],
                     rna_r=rn[0], rna_r_lo=rn[1], rna_r_hi=rn[2], repeat_r=rr[0], repeat_r_lo=rr[1], repeat_r_hi=rr[2],
                     cell_r_wellA=cellr))
T = pd.DataFrame(rows); T.to_csv(out / "rna_atlas.tsv", sep="\t", index=False)
g6 = {e: float(T.loc[ecol[e], "rna_gain"]) for e in B.ENDS}
ref = {"cd27": 0.250, "cd28": -0.058, "cd38": 0.495, "cd45ra": 0.097, "cd45ro": 0.044, "cd62l": 0.540}
dev6 = max(abs(g6[e] - ref[e]) for e in B.ENDS)
rel = T[(~T.isotype_control) & (T.repeat_r_lo > 0.5)]
from scipy.stats import spearmanr
summ = dict(panel_definition=best[0], dev_readout_max_abs_dev=best[1], six_endpoint_gains=g6, manuscript_table2=ref,
            six_endpoint_max_abs_dev=dev6, n_channels=len(T), n_reliable=int(len(rel)),
            reliable_median_rna_gain=float(rel.rna_gain.median()), reliable_median_repeat_gain=float(rel.repeat_gain.median()),
            reliable_n_rna_gain_lo_gt_0=int((rel.rna_gain_lo > 0).sum()),
            spearman_cell_r_vs_donor_gain_reliable=float(spearmanr(rel.cell_r_wellA, rel.rna_gain)[0]),
            spearman_repeat_r_vs_donor_gain_reliable=float(spearmanr(rel.repeat_r, rel.rna_gain)[0]),
            dev_adt_sha256=hashlib.sha256(Path(a.devadt).read_bytes()).hexdigest())
(out / "rna_atlas_summary.json").write_text(json.dumps(summ, indent=1)); print(json.dumps(summ, indent=1))
pd.set_option("display.width", 220)
print(rel.sort_values("rna_gain", ascending=False)[["feature", "rna_gain", "rna_gain_lo", "rna_gain_hi", "repeat_gain", "rna_r", "repeat_r", "cell_r_wellA"]].round(3).to_string(index=False))
B.log("S2_DONE")
