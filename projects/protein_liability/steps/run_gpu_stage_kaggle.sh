#!/bin/bash
# BioFlow GPU stage on Kaggle (GPU T4 x2, internet on): s2b totalVI atlas (4 seeds, 2 per GPU, in parallel) + s3a draft map / ESM-2.
set -u
OUT=/kaggle/working/results_gpu; mkdir -p $OUT/s2b $OUT/s3a; exec > >(tee -a $OUT/run_gpu.log) 2>&1
S=$(dirname "$(find /kaggle/input -name s2b_totalvi_atlas.py | head -1)")
R=$(dirname "$(dirname "$(find /kaggle/input -path "*pipeline/fetch_babdor_gex.py" | head -1)")")
B3=$(dirname "$(find /kaggle/input -name b3_run.py | head -1)"); DEVADT=$(find /kaggle/input -name dev_adt.h5 | head -1)
echo "S=$S R=$R B3=$B3 DEVADT=$DEVADT"; date; nvidia-smi -L
rm -rf /kaggle/working/repo; cp -r "$R" /kaggle/working/repo; cd /kaggle/working/repo
unset PYTHONPATH; export MPLBACKEND=Agg OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
pip install -q uv; uv venv -q --python "$(which python)" /kaggle/working/venv; V=/kaggle/working/venv/bin
REQ=$(find pipeline -name "requirements-target-b*.txt" | head -1)
uv pip install -q --python $V/python -r "$REQ" scipy h5py scvi-tools transformers || { echo SETUP_FAIL; exit 1; }
$V/python -c "import torch,scvi;print('torch',torch.__version__,'cuda',torch.cuda.is_available(),torch.cuda.device_count(),'scvi',scvi.__version__)"
$V/python pipeline/fetch_babdor_gex.py --wells AB > $OUT/fetch.log 2>&1 || { echo FETCH_FAIL; tail -20 $OUT/fetch.log; exit 1; }
ARGS="--repo /kaggle/working/repo --b3 $B3 --devadt $DEVADT --out $OUT/s2b --epochs ${BIOFLOW_EPOCHS:-400}"
echo "== preflight: 2-epoch fit + score (fails fast before the long fits)"
PRE="--repo /kaggle/working/repo --b3 $B3 --devadt $DEVADT --out $OUT/pre"
CUDA_VISIBLE_DEVICES=0 $V/python "$S/s2b_totalvi_atlas.py" fit $PRE --seed 1 --epochs 2 > $OUT/pre_fit.log 2>&1 && $V/python "$S/s2b_totalvi_atlas.py" score $PRE > $OUT/pre_score.log 2>&1 \
  && { echo PREFLIGHT_OK; grep -A3 ridge_gain_check $OUT/pre_score.log; } || { echo PREFLIGHT_FAIL; tail -25 $OUT/pre_fit.log $OUT/pre_score.log; exit 1; }
rm -rf $OUT/pre
date; echo "== s2b fits: seeds 613,615 on GPU0; 614,616 on GPU1 (all four concurrent)"
PIDS=""
for pair in "0 613" "1 614" "0 615" "1 616"; do set -- $pair
  CUDA_VISIBLE_DEVICES=$1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 $V/python "$S/s2b_totalvi_atlas.py" fit $ARGS --seed $2 > $OUT/s2b/fit_$2.log 2>&1 &
  PIDS="$PIDS $!"; sleep 45
done
# never use a bare `wait` here: with `exec > >(tee ...)` it also waits for tee and hangs forever
alive() { for p in $PIDS; do kill -0 $p 2>/dev/null && return 0; done; return 1; }
while alive; do sleep 240; date; nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader
  for f in $OUT/s2b/fit_*.log; do echo "$(basename $f): $(tr '\r' '\n' < $f | grep -o 'Epoch [0-9]*/[0-9]*' | tail -1)"; done; done
for p in $PIDS; do wait $p || echo "FIT_FAIL pid $p"; done
ls -la $OUT/s2b | head -20
date; echo "== s2b score"
$V/python "$S/s2b_totalvi_atlas.py" score $ARGS || echo S2B_SCORE_FAIL
date; echo "== s3a draft marker map + ESM-2"
$V/python "$S/s3a_marker_map_draft.py" /kaggle/working/repo/pipeline/data/confirmation_adt_features.txt $OUT/s3a || echo S3A_FAIL
rm -rf /kaggle/working/venv /kaggle/working/repo; date; echo RUN_GPU_DONE
