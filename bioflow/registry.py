"""Registry of recognised software. Each entry says how to install it, how to prove it works (smoke), and
whether it needs a GPU. Versions resolved on the execution machine are written to a toolchain receipt and
compared with toolchain.lock.json (same idea as ChemFlow's toolchain lock)."""

TOOLS = {
    # --- single-cell core -------------------------------------------------------------------------
    "scanpy": dict(kind="pip", pkg="scanpy", gpu=False, role="single-cell preprocessing / QC",
                   ref="Wolf et al., Genome Biol 2018",
                   smoke="import scanpy as sc, numpy as np, anndata as ad; a=ad.AnnData(np.random.poisson(1,(200,50)).astype('float32')); sc.pp.normalize_total(a); sc.pp.log1p(a); sc.pp.pca(a,n_comps=5); print('scanpy',sc.__version__)"),
    "celltypist": dict(kind="pip", pkg="celltypist", gpu=False, role="RNA-only cell labelling",
                       ref="Dominguez Conde et al., Science 2022",
                       smoke="import celltypist; print('celltypist',celltypist.__version__)"),
    "scvi-tools": dict(kind="pip", pkg="scvi-tools", gpu=True, role="scVI / totalVI latent-variable models",
                       ref="Gayoso et al., Nat Methods 2021",
                       smoke="import scvi, torch, numpy as np, anndata as ad; a=ad.AnnData(np.random.poisson(1,(256,64)).astype('float32')); scvi.model.SCVI.setup_anndata(a); m=scvi.model.SCVI(a,n_latent=4); m.train(max_epochs=2,accelerator='auto'); print('scvi',scvi.__version__,'cuda',torch.cuda.is_available(),m.get_latent_representation().shape)"),
    "seurat": dict(kind="R", pkg="Seurat", gpu=False, role="reference transfer (FindTransferAnchors)",
                   ref="Hao et al., Cell 2021",
                   smoke_r="suppressMessages(library(Seurat)); cat('Seurat', as.character(packageVersion('Seurat')), '\\n')"),
    # --- single-cell foundation models ------------------------------------------------------------
    "geneformer": dict(kind="hf", pkg="transformers", hf="ctheodoris/Geneformer", gpu=True,
                       role="frozen single-cell foundation-model embeddings", ref="Theodoris et al., Nature 2023",
                       smoke="from transformers import AutoModel; import torch; m=AutoModel.from_pretrained('ctheodoris/Geneformer'); n=sum(p.numel() for p in m.parameters()); m=m.to('cuda' if torch.cuda.is_available() else 'cpu'); x=torch.randint(5,2000,(2,128),device=m.device); print('geneformer params',n,'out',m(input_ids=x).last_hidden_state.shape)"),
    "scgpt": dict(kind="pip", pkg="scgpt", gpu=True, role="frozen single-cell foundation-model embeddings",
                  ref="Cui et al., Nat Methods 2024",
                  smoke="import scgpt; print('scgpt',scgpt.__version__)"),
    # --- protein / sequence models ----------------------------------------------------------------
    "esm2": dict(kind="hf", pkg="transformers", hf="facebook/esm2_t33_650M_UR50D", gpu=True,
                 role="protein language-model embeddings", ref="Lin et al., Science 2023",
                 smoke="from transformers import AutoTokenizer, EsmModel; import torch; n='facebook/esm2_t33_650M_UR50D'; t=AutoTokenizer.from_pretrained(n); d='cuda' if torch.cuda.is_available() else 'cpu'; m=EsmModel.from_pretrained(n).to(d).eval(); x=t(['MKTAYIAKQRQISFVKSHFSRQLEERLGLIEVQ'],return_tensors='pt').to(d); print('esm2',m(**x).last_hidden_state.shape, d)"),
    "pangolin": dict(kind="git", pkg="git+https://github.com/tkzeng/Pangolin.git", gpu=True,
                     role="splice-site strength / tissue-specific splicing", ref="Zeng & Li, Genome Biol 2022",
                     smoke="import pangolin; from pangolin.model import Pangolin, L, W, AR; import torch; m=Pangolin(L,W,AR); print('pangolin ok, params',sum(p.numel() for p in m.parameters()))"),
    "spliceai": dict(kind="pip", pkg="spliceai tensorflow", gpu=True, role="splice-site prediction",
                     ref="Jaganathan et al., Cell 2019",
                     smoke="import spliceai; print('spliceai ok')"),
    "ribonn": dict(kind="git", pkg="git+https://github.com/Sanofi-Public/RiboNN.git", gpu=True,
                   role="predicted translation efficiency from mRNA sequence", ref="Zheng et al., Nat Biotechnol 2025",
                   smoke=None),
    "saluki": dict(kind="git", pkg="basenji (calico/basenji)", gpu=True, role="predicted mRNA half-life",
                   ref="Agarwal & Kelley, Genome Biol 2022", smoke=None),
    "borzoi": dict(kind="pip", pkg="borzoi-pytorch", gpu=True, role="sequence-to-RNA-seq coverage, variant effect",
                   ref="Linder et al., Nat Genet 2025",
                   smoke="import borzoi_pytorch; print('borzoi-pytorch ok')"),
    # --- statistics -------------------------------------------------------------------------------
    "scikit-learn": dict(kind="pip", pkg="scikit-learn", gpu=False, role="ridge / elastic net / CV",
                         ref="Pedregosa et al., JMLR 2011",
                         smoke="import sklearn; from sklearn.linear_model import Ridge; import numpy as np; Ridge().fit(np.eye(4),np.arange(4)); print('sklearn',sklearn.__version__)"),
    "torch": dict(kind="pip", pkg="torch", gpu=True, role="GPU runtime", ref="Paszke et al., NeurIPS 2019",
                  smoke="import torch; print('torch',torch.__version__,'cuda',torch.cuda.is_available(),'n_gpu',torch.cuda.device_count()); [print(torch.cuda.get_device_name(i)) for i in range(torch.cuda.device_count())]"),
}


def get(name):
    if name not in TOOLS:
        raise KeyError(f"unknown tool '{name}'. Registered: {sorted(TOOLS)}")
    return TOOLS[name]
