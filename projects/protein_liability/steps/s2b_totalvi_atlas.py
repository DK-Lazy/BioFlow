#!/usr/bin/env python3
"""Stage 2b (GPU): does a deep multimodal model rescue the markers a linear model cannot read between people?

fit   : totalVI (scvi-tools) trained on development RNA + the full 140-channel ADT panel, one seed per call; confirmation
        cells are query batches without protein. Writes the predicted panel-ratio readout for confirmation well-A cells.
score : locked ridge recipe vs totalVI (each seed and the seed-ensemble), per channel, scale-free contrast correlation
        against the independent capture, with paired donor-weight intervals for the difference."""
import argparse, json, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import atlas_common as AC  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["fit", "score"])
ap.add_argument("--repo", required=True); ap.add_argument("--b3", required=True); ap.add_argument("--devadt", required=True)
ap.add_argument("--out", required=True); ap.add_argument("--seed", type=int, default=613); ap.add_argument("--epochs", type=int, default=400)
a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
A = AC.load_all(a.repo, a.b3, a.devadt); B, D, feats, iso = A["B"], A["D"], A["feats"], A["iso"]
is_dev = D["is_dev"]

if a.mode == "fit":
    import scvi, torch, anndata as ad, scipy.sparse as sp
    t0 = time.time(); scvi.settings.seed = a.seed
    x, cells = D["x"], D["cells"]
    first = np.asarray(x[is_dev].mean(axis=0)).ravel(); second = np.asarray(x[is_dev].power(2).mean(axis=0)).ravel()
    hv = np.argsort(-(second - first * first).clip(0), kind="stable")[:4000]
    obs = cells[["pool", "donor", "rna_label"]].copy()
    obs["batch"] = np.where(is_dev, "dev_p" + obs.pool.astype(str), "query_p" + obs.pool.astype(str)); obs.index = obs.index.astype(str)
    ad_ = ad.AnnData(X=sp.csr_matrix(D["counts"][:, hv].astype(np.float32)), obs=obs)
    pr = np.zeros((len(cells), len(feats)), np.float32); pr[is_dev] = A["Cdev"]
    ad_.obsm["protein_expression"] = pd.DataFrame(pr, index=obs.index, columns=feats)
    scvi.model.TOTALVI.setup_anndata(ad_, batch_key="batch", protein_expression_obsm_key="protein_expression")
    m = scvi.model.TOTALVI(ad_, n_latent=20); m.train(max_epochs=a.epochs, accelerator="auto", devices=1, early_stopping=False)
    dev_b = sorted(obs.batch[obs.batch.str.startswith("dev_")].unique())
    _, prot = m.get_normalized_expression(indices=np.flatnonzero(~is_dev), transform_batch=dev_b, n_samples=1,
                                          include_protein_background=False, sample_protein_mixing=False, return_mean=True)
    prot = np.asarray(prot, dtype=float); ps = np.clip(prot[:, ~iso].sum(1), 1e-9, None)
    np.save(out / f"totalvi_conf_seed{a.seed}.npy", np.log1p(1000 * prot / ps[:, None]).astype(np.float32))
    json.dump(dict(seed=a.seed, epochs=a.epochs, wall_seconds=round(time.time() - t0), gpu=torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
                   cuda_visible=os.environ.get("CUDA_VISIBLE_DEVICES"), scvi=scvi.__version__, n_proteins=len(feats)),
              open(out / f"fit_receipt_seed{a.seed}.json", "w"), indent=1)
    B.log("FIT_DONE seed", a.seed, round(time.time() - t0), "s")
else:
    from sklearn.linear_model import Ridge
    from scipy.stats import spearmanr
    F = B.projection(D["x"], is_dev)
    Pr = Ridge(alpha=.01).fit(F[is_dev], A["Ydev"], sample_weight=B.cell_weights(D["cells"].loc[is_dev], A["W"])).predict(F[~is_dev])
    T, dr = AC.score(A, Pr, "ridge")
    seeds = sorted(int(p.stem.split("seed")[1]) for p in out.glob("totalvi_conf_seed*.npy")); assert seeds, "no totalVI fits found"
    preds = {s: np.load(out / f"totalvi_conf_seed{s}.npy").astype(float) for s in seeds}
    Te, de = AC.score(A, np.mean(list(preds.values()), axis=0), "totalvi")
    T = T.merge(Te.drop(columns=["isotype_control", "repeat_r", "repeat_r_lo", "repeat_r_hi"]), on="feature")
    for s in seeds:
        Ts, _ = AC.score(A, preds[s], f"tv{s}"); T[f"tv{s}_r"] = Ts[f"tv{s}_r"].to_numpy()
    T["delta_r"] = T.totalvi_r - T.ridge_r
    T["delta_r_lo"] = [float(np.quantile((de[f] - dr[f])[1:], .025)) for f in T.feature]
    T["delta_r_hi"] = [float(np.quantile((de[f] - dr[f])[1:], .975)) for f in T.feature]
    T["seed_sd_r"] = T[[f"tv{s}_r" for s in seeds]].std(axis=1) if len(seeds) > 1 else np.nan
    T.to_csv(out / "totalvi_atlas.tsv", sep="\t", index=False)
    rel = T[(~T.isotype_control) & (T.repeat_r_lo > 0.5)]
    # panel-level paired difference over reliable markers (mean r), same donor-weight draws
    md = np.mean([de[f] - dr[f] for f in rel.feature], axis=0)
    six = {e: dict(ridge_r=float(T.ridge_r[k]), totalvi_r=float(T.totalvi_r[k])) for e, k in A["ends"].items()}
    summ = dict(seeds=seeds, n_reliable=int(len(rel)), ridge_median_r=float(rel.ridge_r.median()), totalvi_median_r=float(rel.totalvi_r.median()),
                mean_delta_r=float(md[0]), mean_delta_r_lo=float(np.quantile(md[1:], .025)), mean_delta_r_hi=float(np.quantile(md[1:], .975)),
                n_ridge_r_lo_gt_0=int((rel.ridge_r_lo > 0).sum()), n_totalvi_r_lo_gt_0=int((rel.totalvi_r_lo > 0).sum()),
                n_delta_lo_gt_0=int((rel.delta_r_lo > 0).sum()), n_delta_hi_lt_0=int((rel.delta_r_hi < 0).sum()),
                spearman_ridge_vs_totalvi_r=float(spearmanr(rel.ridge_r, rel.totalvi_r)[0]),
                spearman_cell_r_vs_donor_r_totalvi=float(spearmanr(rel.totalvi_cell_r, rel.totalvi_r)[0]),
                median_seed_sd_r=float(rel.seed_sd_r.median()), six_endpoints=six,
                ridge_gain_check=dict(cd62l=float(T.ridge_gain[A["ends"]["cd62l"]]), cd27=float(T.ridge_gain[A["ends"]["cd27"]])))
    json.dump(summ, open(out / "totalvi_atlas_summary.json", "w"), indent=1); print(json.dumps(summ, indent=1))
    pd.set_option("display.width", 220)
    print(rel.sort_values("delta_r", ascending=False)[["feature", "ridge_r", "totalvi_r", "delta_r", "delta_r_lo", "delta_r_hi", "seed_sd_r", "repeat_r", "totalvi_cell_r"]].round(3).to_string(index=False))
    B.log("S2B_DONE")
