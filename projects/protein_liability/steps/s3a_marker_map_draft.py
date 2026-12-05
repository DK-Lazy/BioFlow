#!/usr/bin/env python3
"""Stage 3a (GPU): DRAFT antibody-channel -> UniProt map by automated UniProt search, then ESM-2 650M embeddings.
The map is a draft for human review (step s3_marker_map): the top reviewed human hit can be wrong for complexes,
glycan epitopes, isoform-specific clones and multi-chain targets. Every row keeps the query and the hit so a
reviewer can confirm or correct it."""
import json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path
import numpy as np, pandas as pd
feat_file, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
feats = [f for f in feat_file.read_text().split("\n") if f]
SPECIAL = {"CD45RA": "PTPRC", "CD45RO": "PTPRC", "CD45": "PTPRC", "HLA-A,B,C": "HLA-A", "HLA-DR": "HLA-DRA", "TCR-alpha/beta": "TRAC",
           "TCR-gamma/delta": "TRDC", "TCR-Valpha7.2": "TRAV1-2", "TCR-Valpha24-Jalpha18-(iNKT-cell)": "TRAV10", "TCR-Vdelta2": "TRDV2",
           "TCR-Vgamma9": "TRGV9", "integrin-beta7": "ITGB7", "IgD": "IGHD", "IgM": "IGHM", "Ig-light-chain-kappa": "IGKC",
           "Ig-light-chain-lambda": "IGLC2", "CD3": "CD3E", "CD8": "CD8A", "CD16": "FCGR3A", "CD32": "FCGR2A", "CD11a": "ITGAL",
           "CD18": "ITGB2", "CD49d": "ITGA4", "CD49a": "ITGA1", "CD49f": "ITGA6", "CD29": "ITGB1", "CD62L": "SELL", "CD62P": "SELP"}
def q(query):
    url = "https://rest.uniprot.org/uniprotkb/search?format=json&size=1&fields=accession,gene_primary,protein_name,sequence&query=" + urllib.parse.quote(query)
    for _ in range(3):
        try:
            r = json.loads(urllib.request.urlopen(url, timeout=60).read())["results"]
            return r[0] if r else None
        except Exception:
            time.sleep(2)
    return None
rows = []
for f in feats:
    s = re.sub(r"-TotalSeqC$", "", f); iso = bool(re.search(r"isotype", s, re.I))
    core = re.sub(r"^anti-((human|mouse|rat)(/(human|mouse|rat))*)-", "", s)
    tok = re.sub(r"-\(.*\)$", "", core); alias = (re.search(r"\(([^)]+)\)", core) or [None, None])[1]
    hit, how = None, ""
    if not iso:
        if tok in SPECIAL:
            hit, how = q(f"gene_exact:{SPECIAL[tok]} AND organism_id:9606 AND reviewed:true"), "curated_alias"
        if hit is None:
            hit, how = q(f"(gene_exact:{tok}) AND organism_id:9606 AND reviewed:true"), "gene_exact"
        if hit is None:
            hit, how = q(f'(protein_name:"{tok}") AND organism_id:9606 AND reviewed:true'), "protein_name"
        if hit is None and alias:
            a0 = alias.split(",")[0].strip("-")
            hit, how = q(f'(gene_exact:{a0} OR protein_name:"{a0}") AND organism_id:9606 AND reviewed:true'), "alias"
    rows.append(dict(feature=f, token=tok, alias=alias, isotype_control=iso, match=how if hit else "NONE",
                     uniprot=hit["primaryAccession"] if hit else None,
                     gene=(hit.get("genes") or [{}])[0].get("geneName", {}).get("value") if hit else None,
                     protein=hit["proteinDescription"].get("recommendedName", {}).get("fullName", {}).get("value") if hit else None,
                     length=hit["sequence"]["length"] if hit else None, seq=hit["sequence"]["value"] if hit else None,
                     review_status="DRAFT_UNREVIEWED"))
M = pd.DataFrame(rows); M.drop(columns="seq").to_csv(out / "marker_map_draft.tsv", sep="\t", index=False)
print(M.match.value_counts().to_string()); print(M[["token", "match", "uniprot", "gene"]].to_string())
import torch
from transformers import AutoTokenizer, EsmModel
name = "facebook/esm2_t33_650M_UR50D"; tok_ = AutoTokenizer.from_pretrained(name)
devs = [f"cuda:{i}" for i in range(torch.cuda.device_count())] or ["cpu"]
models = [EsmModel.from_pretrained(name).to(d).eval() for d in devs]
U = M.dropna(subset=["seq"]).drop_duplicates("uniprot"); E = {}; t0 = time.time()
for n, r in enumerate(U.itertuples()):
    d = devs[n % len(devs)]
    with torch.no_grad(), torch.autocast("cuda", enabled=d != "cpu"):
        h = models[n % len(devs)](**tok_([r.seq[:1022]], return_tensors="pt").to(d)).last_hidden_state[0, 1:-1].float().mean(0).cpu().numpy()
    E[r.uniprot] = h
np.savez_compressed(out / "esm2_650M_mean_embeddings.npz", **E)
json.dump(dict(model=name, n_channels=len(M), n_mapped=int(M.uniprot.notna().sum()), n_unique_proteins=len(E), n_unmapped_non_isotype=int((M.uniprot.isna() & ~M.isotype_control).sum()),
               seconds=round(time.time() - t0, 1), gpus=[torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())], truncated_over_1022=int((U.length > 1022).sum())),
          open(out / "features_receipt.json", "w"), indent=1)
print(open(out / "features_receipt.json").read())
