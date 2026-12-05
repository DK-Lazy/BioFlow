# Verification record (2026-12-04)

| Layer | What was actually run | Result |
|---|---|---|
| Engine | 20 unit tests (incl. the scheduling cycle: inventory, batch plan, submit with ledger reservation, record, fetch, settle): protocol validation (missing decision rule, cycles, unknown tools, GPU budget, score-without-freeze, confirmation read before freeze), compile and hashing, runner end to end, tamper detection after freeze, blocked dependants, GPU ledger | All pass (local, Python 3) |
| Starter template | `simulate -> fit -> lock -> score` on synthetic data | Passes; changing predictions after the lock makes scoring fail |
| Parent manuscript through the workflow (pressure test) | `s0_verify_parent`: the frozen confirmation of manuscript v6.2 re-run from raw counts | RNA gain 0.2957 (paper 0.296), repeat 0.8089 (0.809), development-scale 0.3903 (0.390); max deviation 0.0003. Local only: Kaggle decompresses uploaded .gz files, so frozen byte hashes cannot be checked there |
| Stage 1, capture-repeat atlas | 140 ADT channels, 41 confirmation donors, 100 pairs, CD4 helper T cells | CD27 repeat r 0.9005 (matches the B4 value 0.901). 42 non-isotype channels have a repeat-r lower bound above 0.5. Highest isotype-control r is 0.49 |
| Stage 2, RNA atlas (Kaggle CPU) | Locked ridge recipe fitted for all 140 channels, scored against well B | Development readout reproduced to 9e-16; six manuscript endpoints reproduced to 0.0005 |
| Toolchain on 2x Tesla T4 (Kaggle) | install + smoke for each registered tool; ESM-2 650M on five real endpoint proteins across both GPUs | Pass: torch, scanpy, scikit-learn, celltypist, scvi-tools (GPU), ESM-2 (GPU), Geneformer (GPU), Pangolin (model build), borzoi-pytorch (import). Fail: scGPT (scanpy incompatibility). Not tested: RiboNN, Saluki, SpliceAI |

Not done: no sequence features, no marker-to-gene map, no freeze and no scoring of the cross-marker hypothesis.
GPU ledger: toolchain test about 5 minutes; GPU stage run 1 (totalVI atlas, 4 seeds) ran 1.47 h and was cancelled after the fits completed because the runner hung on a bare `wait` (no outputs kept); run 2 with the fix was launched 2026-12-04 03:41 UTC (Kaggle g112211/notebook0ec6836a8e v2). Its results are not in this record yet.
Borzoi and Pangolin have not been timed on real sequence on a T4.
