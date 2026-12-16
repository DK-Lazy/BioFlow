# Provenance — p3 ceiling-normalised decomposition

## Emission run
- Kaggle `g112211/fork-of-x9-pool` **v6**, named "p3 per-draw emission", kernel session
  **`383584886`**, diff **+1 −1** against v5 (the `--per-draw-out` flag on one line).
- **CPU, Accelerator None**, internet on, **5 m 16 s**, successful. **No GPU quota consumed.**
- The notebook clones BioFlow at its then-HEAD **`b544c8b`**, which already carried the
  `--per-draw-out` flag (+25 lines, nothing removed) pushed before the run was launched.

## Identity gate — **tier 1**
v6's `p1_model_free_S.tsv` and `p1_summary.json` are **byte-identical** to the copies frozen
from v5: 9,913 B / `aae69b86ea05f35f585b1c8b7f58c1af3aaeb4a0efec820985eecd558377d3c5` and
2,631 B / `b8a5de81d2fc127a3a7ab812b699099ee35b6283e78201804b337068b495df1a`. Compared with
`cmp`; identical. Nothing in `results/` was rewritten or re-hashed.

## Retrieval
Signed `storage.googleapis.com/kaggle-script-versions/383584886/output/<name>` URLs were read
from the Output tab's download control in the built-in browser, then fetched with `curl` by the
DeepSeek Harness agent on the user's Mac — the container's egress proxy cannot reach that host —
and staged into the container unmodified.

- `p3_per_draw.tsv` **65,424 B** (Kaggle states 65.42 kB), **1,931 lines** = 4 comment lines +
  header + **1,926** data rows = 6 draws × 3 sets × 107 markers, exactly.
  SHA-256 `8c7d544b6174d59ec9f2dd3a62aec1512a6a529b21fa98adf76d52b595c6a1b9`.
  Its first and last lines match what the browser rendered before the fetch.
- The two p1 files above, at the byte counts and digests already stated.

Still blocked and **not** worked around: replaying
`datasets.DatasetService/GetKernelOutputDataViewExternal` from page script (auto mode,
"Undermining Oversight").

## Analysis run
`python3 -I steps/p3_normalised_decomposition.py`, in-container, **62.9 s**, exit 0, at
repository HEAD `003deae`. Inputs: the retrieved `p3_per_draw.tsv` plus paper 1's frozen
`x9_per_marker_S.tsv` and `x9_draw_consistency_S.tsv`. Two seeded generators,
`default_rng(20261216)` each, one for the primary bootstrap and one for the null bootstrap;
re-running reproduces both intervals exactly. Outputs `p3_normalised.tsv` (7,223 B, 107 marker
rows) and `p3_summary.json` (2,112 B).

## Cross-check that the retrieval is faithful
The per-draw table, pooled in **p2's order** by a different script, reproduces p2's frozen
`rho_raw` as **+0.36870824271635416** against **+0.36870824271635416** — every printed digit. A
transcription fault anywhere in 1,926 rows would not survive that.

## What this provenance does not cover
The within-draw cell sampling is p1's own seeded draw (x9's cell indices were never recorded),
as declared in p1's pre-registration. The ceiling is an estimate whose sampling error is not
propagated into the ratio.
