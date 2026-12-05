#!/bin/bash
# BioFlow toolchain pressure test (Kaggle, GPU T4 x2, internet on)
set -u
OUT=/kaggle/working/toolchain; mkdir -p $OUT; exec > >(tee -a $OUT/toolchain.log) 2>&1
date; nvidia-smi -L
S=$(dirname "$(find /kaggle/input -path "*bioflow/registry.py" | head -1)")/..
export PYTHONPATH=$S; unset MPLBACKEND; export MPLBACKEND=Agg
echo '== install scanpy'; timeout 900 pip install -q scanpy 2>&1 | tail -2
echo '== install scikit-learn'; timeout 900 pip install -q scikit-learn 2>&1 | tail -2
echo '== install celltypist'; timeout 900 pip install -q celltypist 2>&1 | tail -2
echo '== install scvi-tools'; timeout 900 pip install -q scvi-tools 2>&1 | tail -2
echo '== install esm2'; timeout 900 pip install -q transformers 2>&1 | tail -2
echo '== install geneformer'; timeout 900 pip install -q transformers 2>&1 | tail -2
echo '== install pangolin'; timeout 900 pip install -q git+https://github.com/tkzeng/Pangolin.git 2>&1 | tail -2
echo '== install borzoi'; timeout 900 pip install -q borzoi-pytorch 2>&1 | tail -2
python -m bioflow toolchain smoke torch scanpy scikit-learn celltypist scvi-tools esm2 geneformer pangolin borzoi ribonn saluki --json $OUT/toolchain_receipt.json
date; echo TOOLCHAIN_DONE
echo "== ESM-2 on real endpoint proteins (both GPUs)"; python "$S/tools/esm_endpoints.py" $OUT/esm2 || echo ESM_FAIL
echo "== scGPT last (its pins can downgrade the environment)"; timeout 1200 pip install -q scgpt 2>&1 | tail -2
python -m bioflow toolchain smoke scgpt torch --json $OUT/toolchain_receipt_scgpt.json
date; echo RUN_TOOLCHAIN_DONE
