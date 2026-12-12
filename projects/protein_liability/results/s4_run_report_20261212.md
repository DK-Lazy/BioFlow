# s4 sequence features — run report, 12 December 2026

Kaggle `g112211/bioflow-s4-esm2-protein-liability` **Version 2**, accelerator **None (CPU)**, internet on,
Save & Run All. **Successful in 1058.9 s** (17 m 39 s wall).

## What the run pinned about itself

The notebook printed its own provenance before doing any work, so the log is the evidence rather than this report:

| | value |
|---|---|
| BioFlow commit cloned at run time | `5795c94a7d8cb056301fa3f60e30950fb4dbc284` |
| sha256 of the input sequence table | `54b8469842ff62aab2d9007a0ccacbb64389c26b1a551e182c6b4df976ec57e5` |
| model | `facebook/esm2_t33_650M_UR50D`, 2.61 GB checkpoint |
| device | `cpu` |

Both were checked here against the local copies and **match exactly**: the commit is the one that was HEAD at
launch, and the input hash equals `sha256sum` of `review/s4_sequences_20261212.tsv`.

## What it produced

- `s4_composition.tsv` — 128 rows, 10,301 bytes
- `s4_esm2.npz` — 609,717 bytes, `embeddings` of shape **(128, 1280)**, `accessions` in input order
- `s4_meta.json` — `{"n_units": 128, "window": 1022, "stride": 511, "n_windowed": 15, "dim": 1280}`

The run reported `128 sequences, 63441 residues` and listed the 15 units it embedded in windows. Both match what
was computed locally before launch, and the 15 accessions are exactly the predicted set (nine integrins plus CR1,
CR2, MRC1, CD163, SIGLEC1 and PTPRC).

## Independent check of the model-free half

`s4_composition.tsv` needs no model, so it was regenerated here on a different machine and environment. The local
file is **10,301 bytes — the same size Kaggle reported** — and its values match the rows the Kaggle output viewer
rendered, digit for digit on the rows that were visible. The copy committed in this directory is the locally
regenerated one, which is therefore both reproducible and verified against the remote run.

## One check not yet done, stated plainly

The embeddings themselves have **not** been inspected for NaN or infinity, and the accession ordering inside the
`.npz` has not been read back. Those need the array, and the array is on Kaggle: the Kaggle CLI route needs an API
token, which this project deliberately does not use, and at the point this was attempted **no browser was
reachable from the session at all** — the built-in browser's tools were no longer present and the Chrome
extension reported itself not connected. So the check is not refused or deferred for convenience; it simply could
not be run.

What *is* established: the shape is right, the unit count is right, the input is the verified one, and the code
path is the unit-tested one. What is not yet established is that no element is NaN, and that the rows are in
input order.

The checker now exists and is itself tested: `steps/s4c_verify_embeddings.py` reads the `.npz` back, and was run
against five synthetic arrays before being committed — one clean, and four with a planted defect each. It passed
the clean one and caught every planted defect by name:

| planted defect | what it reported |
|---|---|
| one NaN at row 7 | `1 NaN and 0 inf, in rows [7]` |
| accessions reversed | `same accessions as the input but in a different order` |
| row 11 all zeros | `1 row(s) are all zero` |
| row 5 copied from row 6 | `two distinct units are near-identical: P01730 and P01732` |

A checker that has never failed on purpose is not evidence of anything, which is why this one was made to fail
first. Running it on the real array needs only the file: either a one-minute Kaggle notebook that attaches this
run's output as an input, or the `.npz` downloaded by hand.

## A wart worth fixing before the next run

The notebook cloned the repository into `/kaggle/working`, so the clone was swept up as run output: the version
has **99 output files** instead of three, and the `BioFlow` folder sits beside the results. Harmless, but it makes
the output listing misleading. Clone into `/tmp` next time.

## Note on the model load report

`transformers` reported `pooler.dense.weight` and `pooler.dense.bias` as MISSING, newly initialized. This does not
touch the embeddings: `s4b` reads `last_hidden_state` and mean-pools over residue positions itself, and never
calls the pooler. The `lm_head.*` keys reported UNEXPECTED are the language-model head, also unused by `EsmModel`.
Recorded here so that nobody later has to wonder whether randomly initialized weights reached the output. They
did not.

## Cost

Zero GPU hours. Version 1 of this notebook asked for a T4 and sat queued about 58 minutes without starting; it was
cancelled and the 0.5 h reservation released in full, with the quota meter reading 00:00 / 30 hrs before and
after. CPU time does not draw on that quota.
