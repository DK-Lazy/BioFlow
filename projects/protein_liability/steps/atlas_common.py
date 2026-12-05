"""Shared loaders and scoring for the full-panel atlas (stages 2 and 2b). Same conventions as s2_rna_atlas.py."""
import argparse, json, re, sys
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp


def load_all(repo, b3, devadt, draws=4000):
    sys.path.insert(0, b3)
    import b3_run as B
    import h5py
    D = B.load(argparse.Namespace(draws=draws)); D["counts"] = B.counts_from_lognorm(D["x"], D["qc"])
    W, devA, conf = D["W"], D["devA"], D["conf"]
    pipe = Path(repo) / "pipeline"; lock = pipe / "confirmation_preflight"; data = pipe / "data"
    with h5py.File(devadt, "r") as f:
        X = sp.csc_matrix((f["data"][:], f["indices"][:], f["indptr"][:]), shape=tuple(int(v) for v in f.attrs["shape"]))
        feats = [b.decode() for b in f["features"][:]]; bc = [b.decode() for b in f["barcodes"][:]]; well = [b.decode() for b in f["well"][:]]
    mm = [re.search(r"DB(\d+)\D*SCG(\d+)", w) for w in well]
    t = pd.DataFrame({"barcode": bc, "pool": [int(m.group(1)) for m in mm], "well": [int(m.group(2)) for m in mm], "col": np.arange(len(bc))})
    left = devA[["pool", "well", "barcode"]].copy(); left["pool"] = left.pool.astype(int); left["well"] = left.well.astype(int)
    mrg = left.merge(t, on=["pool", "well", "barcode"], how="left"); assert mrg.col.notna().all()
    Cdev = X[:, mrg.col.to_numpy().astype(int)].T.toarray().astype(np.float64)
    assert feats == [f for f in (data / "confirmation_adt_features.txt").read_text().split("\n") if f]
    iso = np.array([bool(re.search(r"isotype", f, re.I)) for f in feats])
    ps = np.clip(Cdev[:, ~iso].sum(1), 1, None); Ydev = np.log1p(1000 * Cdev / ps[:, None])
    names = json.loads((lock / "support_manifest.json").read_text())["markers"]
    err = max(float(np.abs(Ydev[:, feats.index(names[e])] - devA[e].to_numpy()).max()) for e in B.ENDS)
    assert err < 1e-6, f"development readout not reproduced ({err})"
    L = pd.read_csv(B.P(lock / "confirm_cell_keys.tsv.gz"), sep="\t", dtype={"donor": str})
    z = np.load(data / "confirmation_adt_full_panel.npz")
    Xc = sp.csr_matrix((z["data"], z["indices"], z["indptr"]), shape=tuple(z["shape"]))
    Cc = pd.read_csv(B.P(data / "confirmation_adt.tsv.gz"), sep="\t")
    Yc = np.log1p(1000.0 * Xc.toarray() / Cc.surface_panel_sum.clip(lower=1).to_numpy()[:, None])
    G = ["pool", "donor", "well_role", "rna_label"]
    m = pd.concat([L[G], pd.DataFrame(Yc, columns=feats)], axis=1).groupby(G)[feats].mean()
    obs = m.mul(m.index.get_level_values("rna_label").map(W), axis=0).groupby(level=G[:3]).sum()
    idx = D["locked"].index
    oA, oB = obs.xs("A", level="well_role").loc[idx], obs.xs("B", level="well_role").loc[idx]
    cr = conf.reset_index(drop=True); rowA = L.set_index("barcode").index.get_indexer(cr.barcode); assert (rowA >= 0).all()
    pools = idx.get_level_values("pool").to_numpy(); up = np.unique(pools); I, J, PP = [], [], []
    for p in up:
        loc = np.flatnonzero(pools == p); i, j = np.triu_indices(len(loc), 1); I.append(loc[i]); J.append(loc[j]); PP.append(np.full(len(i), p))
    I, J, PP = np.concatenate(I), np.concatenate(J), np.concatenate(PP)
    rng = np.random.default_rng(613); w = np.vstack([np.ones(len(idx)), rng.exponential(size=(draws, len(idx)))])
    return dict(B=B, D=D, W=W, feats=feats, iso=iso, Cdev=Cdev, Ydev=Ydev, oA=oA, oB=oB, idx=idx, cr=cr, YcA=Yc[rowA],
                I=I, J=J, PP=PP, up=up, pw=w[:, I] * w[:, J], ends={e: feats.index(names[e]) for e in B.ENDS})


def donor_pred(A, Pconf):
    cr, W, feats = A["cr"], A["W"], A["feats"]
    mp = pd.concat([cr[["pool", "donor", "rna_label"]], pd.DataFrame(Pconf, columns=feats)], axis=1).groupby(["pool", "donor", "rna_label"])[feats].mean()
    return mp.mul(mp.index.get_level_values("rna_label").map(W), axis=0).groupby(level=["pool", "donor"]).sum().loc[A["idx"]]


def score(A, Pconf, tag):
    """Per channel: gain (as predicted), contrast correlation r (scale-free) with donor-weight intervals, cell-level r."""
    pred, I, J, PP, up, pw = donor_pred(A, Pconf), A["I"], A["J"], A["PP"], A["up"], A["pw"]
    q = pw / pw.sum(1, keepdims=True)
    def pe(loss): return np.mean([(pw[:, PP == p] * loss[PP == p]).sum(1) / pw[:, PP == p].sum(1) for p in up], axis=0)
    def wc(x, y):
        cx, cy = x[None] - (q @ x)[:, None], y[None] - (q @ y)[:, None]
        return (q * cx * cy).sum(1) / np.sqrt((q * cx ** 2).sum(1) * (q * cy ** 2).sum(1))
    def ci(v): return float(v[0]), float(np.quantile(v[1:], .025)), float(np.quantile(v[1:], .975))
    rows, draws = [], {}
    for k, f in enumerate(A["feats"]):
        dA = A["oA"][f].to_numpy()[I] - A["oA"][f].to_numpy()[J]; dB = A["oB"][f].to_numpy()[I] - A["oB"][f].to_numpy()[J]
        dP = pred[f].to_numpy()[I] - pred[f].to_numpy()[J]
        rv, rr = wc(dP, dB), wc(dA, dB); g = ci(1 - pe((dP - dB) ** 2) / pe(dB ** 2)); r = ci(rv); rp = ci(rr); draws[f] = rv
        sd = np.std(A["YcA"][:, k]); cellr = float(np.corrcoef(Pconf[:, k], A["YcA"][:, k])[0, 1]) if sd > 0 and np.std(Pconf[:, k]) > 0 else np.nan
        rows.append({"feature": f, "isotype_control": bool(A["iso"][k]), f"{tag}_gain": g[0], f"{tag}_r": r[0], f"{tag}_r_lo": r[1],
                     f"{tag}_r_hi": r[2], "repeat_r": rp[0], "repeat_r_lo": rp[1], "repeat_r_hi": rp[2], f"{tag}_cell_r": cellr})
    return pd.DataFrame(rows), draws
