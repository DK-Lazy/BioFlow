import pandas as pd, numpy as np
from scipy.stats import spearmanr
R="/home/claude/bioflow/projects/panel_transferability/results/"
p1=pd.read_csv(R+"p1_model_free_S.tsv",sep="\t",comment="#")
p3=pd.read_csv(R+"p3_normalised.tsv",sep="\t",comment="#")
m=p3.merge(p1[["marker","d_mf_site","d_mf_within"]],on="marker",how="left")
pr=m[m["in_primary"].astype(str).str.lower().isin(["true","1","yes"])].reset_index(drop=True)
print("n primary:",len(pr))
def sp(a,b): return spearmanr(a,b).correlation
A_raw=sp(pr.d_mf_site,pr.d_site_totalvi); A_nrm=sp(pr.d_norm_site,pr.d_site_totalvi)
W_raw=sp(pr.d_mf_within,pr.d_within_site_totalvi); W_nrm=sp(pr.d_norm_within,pr.d_within_site_totalvi)
print(f"across raw {A_raw:+.4f} -> norm {A_nrm:+.4f}  change {A_nrm-A_raw:+.4f}")
print(f"within raw {W_raw:+.4f} -> norm {W_nrm:+.4f}  change {W_nrm-W_raw:+.4f}")
d=(A_nrm-A_raw)-(W_nrm-W_raw); print(f"difference of changes {d:+.4f}  ratio {(A_nrm-A_raw)/(W_nrm-W_raw):.2f}x")
rng=np.random.default_rng(20261216); n=len(pr); bs=[]
for _ in range(10000):
    i=rng.integers(0,n,n); s=pr.iloc[i]
    try:
        v=(sp(s.d_norm_site,s.d_site_totalvi)-sp(s.d_mf_site,s.d_site_totalvi))-(sp(s.d_norm_within,s.d_within_site_totalvi)-sp(s.d_mf_within,s.d_within_site_totalvi))
        if np.isfinite(v): bs.append(v)
    except Exception: pass
bs=np.array(bs); print(f"bootstrap n={len(bs)} 95% CI [{np.percentile(bs,2.5):+.4f}, {np.percentile(bs,97.5):+.4f}]")
# all 107 for reference
print("all107 across raw", round(sp(m.d_mf_site,m.d_site_totalvi),4))
