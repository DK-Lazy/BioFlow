#!/usr/bin/env python3
"""ESM-2 embeddings for the s4 protein units, plus simple composition features.

Windowing, not truncation. 15 of the 128 units are longer than ESM-2's 1022-residue
window, and they are not a random 15: nine are integrins, the rest are the large
complement and scavenger receptors (CR1, CR2, MRC1, CD163, SIGLEC1) and PTPRC.
Truncating would mangle one functional class and nothing else, so any apparent
sequence-to-imputability relationship would be partly a length artefact. Every
sequence is therefore embedded in overlapping windows and mean-pooled over the
whole protein, which treats the short and the long alike.

Designed for Kaggle (2x T4, internet on) but runs anywhere the model can be loaded.
"""
import argparse, csv, json, os, sys, time

WINDOW = 1022          # ESM-2 positions available for residues
STRIDE = 511           # half-window overlap, so every residue is covered twice


def windows(n, window=WINDOW, stride=STRIDE):
    """Start offsets covering [0, n) with the given overlap; always covers the tail."""
    if n <= window:
        return [0]
    starts = list(range(0, n - window + 1, stride))
    if starts[-1] != n - window:
        starts.append(n - window)
    return starts


def composition(seq):
    """Cheap sequence features that need no model, as a sanity baseline for s7."""
    n = len(seq)
    groups = {"hydrophobic": "AVILMFYW", "charged_pos": "KRH", "charged_neg": "DE",
              "polar": "STNQ", "special": "CGP"}
    out = {"length": n, "log_length": round(__import__("math").log10(n), 6)}
    for name, members in groups.items():
        out[f"frac_{name}"] = round(sum(seq.count(c) for c in members) / n, 6)
    out["frac_cys"] = round(seq.count("C") / n, 6)
    return out


def embed(seqs, model_name, batch_tokens=8192):
    import torch
    from transformers import AutoTokenizer, EsmModel
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"device={dev} model={model_name}", flush=True)
    tok = AutoTokenizer.from_pretrained(model_name)
    model = EsmModel.from_pretrained(model_name).to(dev).eval()
    dim = model.config.hidden_size
    out = {}
    t0 = time.time()
    for k, (acc, seq) in enumerate(seqs, 1):
        import numpy as np
        acc_sum = np.zeros(dim, dtype=np.float64)
        acc_n = 0
        for s in windows(len(seq)):
            chunk = seq[s:s + WINDOW]
            enc = tok(chunk, return_tensors="pt").to(dev)
            with torch.no_grad():
                h = model(**enc).last_hidden_state[0]
            # drop the cls and eos positions; keep real residues only
            h = h[1:1 + len(chunk)]
            acc_sum += h.float().cpu().numpy().sum(axis=0)
            acc_n += len(chunk)
        out[acc] = (acc_sum / acc_n).astype("float32")
        if k % 10 == 0 or k == len(seqs):
            print(f"  {k}/{len(seqs)}  {time.time()-t0:.0f}s", flush=True)
    return out, dim


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sequences", required=True)
    ap.add_argument("--out-prefix", required=True)
    ap.add_argument("--model", default="facebook/esm2_t33_650M_UR50D")
    ap.add_argument("--skip-embeddings", action="store_true",
                    help="composition features only; for testing the plumbing without the model")
    a = ap.parse_args()

    with open(a.sequences) as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if r["sequence"]]
    bad = [r["uniprot"] for r in rows if r["status"] != "OK"]
    if bad:
        sys.exit(f"refusing to embed: {len(bad)} rows are not status OK: {bad[:5]}")
    print(f"{len(rows)} sequences, {sum(len(r['sequence']) for r in rows)} residues")
    long_ = [(r["uniprot"], len(r["sequence"])) for r in rows if len(r["sequence"]) > WINDOW]
    print(f"{len(long_)} longer than {WINDOW} aa, embedded in windows: {long_}")

    comp_path = a.out_prefix + "_composition.tsv"
    comps = [dict(uniprot=r["uniprot"], gene=r["gene"], **composition(r["sequence"])) for r in rows]
    with open(comp_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(comps[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(comps)
    print(f"wrote {comp_path}")

    meta = {"n_units": len(rows), "window": WINDOW, "stride": STRIDE,
            "n_windowed": len(long_), "model": None if a.skip_embeddings else a.model}
    if not a.skip_embeddings:
        import numpy as np
        embs, dim = embed([(r["uniprot"], r["sequence"]) for r in rows], a.model)
        accs = [r["uniprot"] for r in rows]
        mat = np.stack([embs[x] for x in accs])
        np.savez_compressed(a.out_prefix + "_esm2.npz", accessions=np.array(accs), embeddings=mat)
        meta["dim"] = int(dim)
        meta["embedding_shape"] = list(mat.shape)
        print(f"wrote {a.out_prefix}_esm2.npz  shape={mat.shape}")
    with open(a.out_prefix + "_meta.json", "w") as f:
        json.dump(meta, f, indent=1)
    print("meta:", json.dumps(meta))


if __name__ == "__main__":
    main()
