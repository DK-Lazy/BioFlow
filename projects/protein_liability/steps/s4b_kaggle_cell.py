# Kaggle cell for s4b — paste this into a notebook cell, accelerator None, internet on.
#
# Clone into /tmp, NOT /kaggle/working. The 2026-12-12 run cloned into /kaggle/working and the
# whole repository was swept up as run output: 99 output files instead of three, with the results
# buried beside a copy of the source tree. Only /kaggle/working is captured as output, so putting
# the clone in /tmp keeps the output listing to exactly what the step produced.
#
# The three provenance lines are not decoration. They put the commit and the input's hash in the
# run log, so the log pins what ran without anyone having to take a report's word for it.

!pip -q install -U transformers
!git clone -q --depth 1 https://github.com/DK-Lazy/BioFlow /tmp/BioFlow
!git -C /tmp/BioFlow rev-parse HEAD
!sha256sum /tmp/BioFlow/projects/protein_liability/review/s4_sequences_20261212.tsv
!python /tmp/BioFlow/projects/protein_liability/steps/s4b_sequence_features.py \
    --sequences /tmp/BioFlow/projects/protein_liability/review/s4_sequences_20261212.tsv \
    --out-prefix /kaggle/working/s4
!ls -la /kaggle/working/
