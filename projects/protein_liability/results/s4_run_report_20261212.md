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

## The read-back check: done, and it passed

Run on Kaggle as `g112211/bioflow-s4c-verify-embeddings` Version 1 (CPU, internet on), with this run's output
attached as an input so the array never had to move. It cloned BioFlow into `/tmp`, found the `.npz` under
`/kaggle/input`, and ran `steps/s4c_verify_embeddings.py` against it.

| check | result |
|---|---|
| shape and dtype | `(128, 1280)`, `float32` |
| NaN / inf | **0 / 0** |
| accession count and order | 128, identical to the input table's order |
| all-zero rows | none; row norms 4.8734 to 9.3756, median 6.6516 |
| near-duplicate rows | none; the largest cosine between two different proteins is 0.9979 |

Exit code 0, `all checks passed`. The first and last three accessions it printed
(`A0A0B4J238, A0JD36, O14836` … `Q9Y286, Q9Y653, Q9Y6W8`) were also compared here against the local input table
and match; the checker itself compares the full list, so the endpoints are a spot-check of a check that was
already exhaustive.

The checker had been made to fail before it was trusted: it ran against five synthetic arrays, one clean and four
with a planted defect, and caught each defect by name (a NaN at row 7, a reversed accession order, an all-zero
row, and a row copied from its neighbour). A checker that has never failed is not evidence of anything.

### One number from this check that matters for s7

**The mean cosine between two different proteins is 0.8956.** That is not a defect — mean-pooled ESM-2 embeddings
are well known to sit in a narrow cone — but it has a consequence the scoring step has to respect: raw cosine
similarity between these vectors is close to uninformative, because almost all of it is the component every
protein shares. s7 should centre the embeddings (subtract the column mean across the 128 units) before computing
any similarity, distance or regression, or whatever signal exists will be swamped by that shared direction.

Recorded here rather than left for s7 to rediscover.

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

## Re-confirmed against the live Kaggle log — 14 December 2026

The read-back check above was written by the session that ran it, so on 14 December the notebook itself was
reopened and the report was checked against what Kaggle still shows, rather than against the report's own word.

`g112211/bioflow-s4c-verify-embeddings` is there, **Version 1 of 1, 25.0 s, successful**, with
`bioflow-s4-esm2-protein-liability` attached as its only input and **0 output files** — so the `/tmp` clone did
keep the repository out of the output, which is the fix the wart section below asks for.

Its cell output, read off the page:

```
54b8469842ff62aab2d9007a0ccacbb64389c26b1a551e182c6b4df976ec57e5  /tmp/BioFlow/.../s4_sequences_20261212.tsv
shape (128, 1280)  dtype float32
NaN 0   inf 0
accessions 128; first [A0A0B4J238, A0JD36, O14836]; last [Q9Y286, Q9Y653, Q9Y6W8]
row norms  min 4.8734  max 9.3756  median 6.6516
cosine between different proteins: mean 0.8956  max 0.9979
all checks passed
EXIT=0
```

Every figure in the table above matches it digit for digit, and that sha256 equals `sha256sum` of the local
`review/s4_sequences_20261212.tsv` as of commit `4448b3c`. Nothing was re-run and nothing was changed; this
paragraph only records that the evidence was looked at a second time, from a different session, and holds.
