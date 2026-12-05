#!/bin/bash
# BioFlow stage 2 on Kaggle (CPU, internet on). Inputs: bioflow dataset, Testing (parent repo), target-b-b3-supp (b3_run.py), scrna-dev-adt.
set -u
OUT=/kaggle/working/results_s2; mkdir -p $OUT; exec > >(tee -a $OUT/run_s2.log) 2>&1
S=$(dirname "$(find /kaggle/input -name s2_rna_atlas.py | head -1)")
R=$(dirname "$(dirname "$(find /kaggle/input -path "*pipeline/fetch_babdor_gex.py" | head -1)")")
B3=$(dirname "$(find /kaggle/input -name b3_run.py | head -1)")
DEVADT=$(find /kaggle/input -name dev_adt.h5 | head -1)
echo "S=$S R=$R B3=$B3 DEVADT=$DEVADT"; date
rm -rf /kaggle/working/repo; cp -r "$R" /kaggle/working/repo; cd /kaggle/working/repo
unset PYTHONPATH; export MPLBACKEND=Agg OPENBLAS_NUM_THREADS=4
pip install -q uv; uv venv -q --python "$(which python)" /kaggle/working/venv; V=/kaggle/working/venv/bin
REQ=$(find pipeline -name "requirements-target-b*.txt" | head -1)
uv pip install -q --python $V/python -r "$REQ" scipy h5py || { echo SETUP_FAIL; exit 1; }
$V/python pipeline/fetch_babdor_gex.py --wells AB > $OUT/fetch.log 2>&1 || { echo FETCH_FAIL; tail -20 $OUT/fetch.log; exit 1; }
# s0 and s1 run locally: Kaggle decompresses uploaded .gz files, so the frozen byte hashes cannot be checked here
$V/python "$S/s2_rna_atlas.py" --repo /kaggle/working/repo --b3 "$B3" --devadt "$DEVADT" --out $OUT/s2 || echo S2_FAIL
rm -rf /kaggle/working/venv /kaggle/working/repo/pipeline/offline_analysis 2>/dev/null
date; echo RUN_S2_DONE
