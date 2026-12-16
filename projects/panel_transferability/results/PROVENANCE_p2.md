# Provenance — p2 depth decomposition

- **Pre-registration** `review/p2_prereg_depth_20261216.md`, committed and pushed at **`75f6567`**
  before `steps/p2_depth_decomposition.py` was executed for the first time. The pre-registration
  declares itself **not blind** and names every p1 number that was in view when it was written.
- **Run** in-container (cloud workspace), CPU, `python3 -I steps/p2_depth_decomposition.py`,
  wall clock **5.029 s**, exit 0. No network, no Kaggle, **no GPU quota consumed**.
- **Repository HEAD at run time** `75f6567`.
- **Inputs** `results/p1_model_free_S.tsv` only — frozen, read-only, not rewritten and not
  re-hashed. Its `%+.6f` field width is inherited as-is; p2 adds no precision it does not have.
- **Outputs** `results/p2_depth.tsv` (10,173 B, 107 marker rows + 4 comment lines + header) and
  `results/p2_summary.json` (1,651 B, `json.dump(indent=2, sort_keys=True)`).
- **Identity gate** the two frozen p1 ceiling secondaries reproduce at absolute deviation
  **0.0** (tolerance 1e-4); the script exits non-zero and stamps `VOID_identity_check_failed`
  if they do not.
- **Determinism** single seeded rng (`numpy.random.default_rng(20261216)`) drawn in a fixed
  order: primary bootstrap first, then the partial bootstrap. Re-running the script on the same
  input reproduces both intervals exactly.

## What this provenance does **not** cover

The across-draw reliability of `d_norm_site`, and any within-site null for the normalised
estimator, are **not** computable from the frozen pooled inputs and are absent from this run by
construction, not by oversight. See `review/p2_verdict_20261216.md` and the p3 pre-registration.
