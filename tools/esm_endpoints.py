#!/usr/bin/env python3
"""GPU pressure test with real inputs: ESM-2 650M embeddings of the six benchmark endpoint proteins
(sequences fetched from UniProt), both GPUs if present. Writes embeddings and a timing receipt."""
import json, sys, time, urllib.request
from pathlib import Path
import torch
from transformers import AutoTokenizer, EsmModel
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
ACC = {"SELL_CD62L": "P14151", "CD27": "P26842", "CD28": "P10747", "CD38": "P28907", "PTPRC_CD45": "P08575"}
seqs = {}
for k, acc in ACC.items():
    fa = urllib.request.urlopen(f"https://rest.uniprot.org/uniprotkb/{acc}.fasta", timeout=60).read().decode()
    seqs[k] = "".join(fa.split("\n")[1:])
name = "facebook/esm2_t33_650M_UR50D"; tok = AutoTokenizer.from_pretrained(name)
rec = {"model": name, "cuda": torch.cuda.is_available(), "n_gpu": torch.cuda.device_count(), "proteins": {}}
devs = [f"cuda:{i}" for i in range(torch.cuda.device_count())] or ["cpu"]
models = [EsmModel.from_pretrained(name).to(d).eval().half() if d != "cpu" else EsmModel.from_pretrained(name).eval() for d in devs]
emb = {}
for n, (k, s) in enumerate(seqs.items()):
    d = devs[n % len(devs)]; m = models[n % len(devs)]; t0 = time.time()
    with torch.no_grad():
        x = tok([s[:1022]], return_tensors="pt").to(d); h = m(**x).last_hidden_state[0, 1:-1].float().mean(0).cpu()
    emb[k] = h.numpy().tolist(); rec["proteins"][k] = dict(uniprot=ACC[k], length=len(s), device=d, seconds=round(time.time() - t0, 2), norm=float(h.norm()))
rec["gpu_names"] = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]
(out / "esm2_endpoints.json").write_text(json.dumps(emb)); (out / "esm2_receipt.json").write_text(json.dumps(rec, indent=1)); print(json.dumps(rec, indent=1))
