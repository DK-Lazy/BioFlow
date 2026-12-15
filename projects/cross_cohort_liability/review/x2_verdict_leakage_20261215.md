# x2 ran, and its numbers are not usable — 15 Dec 2026

Kaggle `notebook7f192fac9f`, GPU T4 x2, successful in 1497.5 s. Every gate the previous
handoff set was passed. The run is still rejected, on a defect none of those gates tested.

## What passed

| Gate | Result |
|---|---|
| `IGHM` / `IGHD` survived the dispersion cut | both `True`, so `AB_IgM` and `AB_IgD` are in |
| markers included (must be 105-107) | **107**, 5 excluded exactly as frozen |
| donor count settled from the file | **647,366 cells, 143 `sample_id`, 130 `patient_id`** |

**The donor count is 130, not 120.** The paper's "120 individuals (92 COVID + 28 control)"
does not describe the deposited matrix. Project docs that carry 120 are wrong and 130 is the
figure to use; the 143 `sample_id` are samples, not people. Not averaged, not quoted both ways.

## Why it is rejected

totalVI's encoder takes `concat(RNA, protein)`. `get_normalized_expression(adata[mask])` was
handed the held-out cells with their own protein counts still in `.obsm`. Holding out whole
cells stops the model *fitting* on them. It does not stop the protein being an *input* at
inference. So the "denoised" protein was reconstructed in part from the protein it was then
scored against, and `r_raw` is mostly protein autoencoding, not RNA imputability.

Three signatures, computed from the run's own output, agree and nothing else explains them:

1. **It reads depth.** Spearman(`r_raw`, mean ADT counts) = **+0.791** (p = 4e-24, n = 107).
2. **It anti-correlates with the construct.** Against the `protein_liability` atlas's
   independent RNA-predictability estimate, on the 14 shared markers:
   Spearman(atlas `rna_r`, `r_raw`) = **−0.675**; ceiling-normalised, **−0.798**.
   A valid measure of the same quantity is positive. A cohort effect would be near zero.
   Strongly negative means a different quantity is being measured.
3. **The individual cases are unarguable.** CD5 — atlas `rna_r` 0.118, `rna_gain` −0.078,
   i.e. RNA tells you essentially nothing about CD5 protein — scored `r_raw` 0.875 here, on
   mean 54.3 counts. CD52 (atlas 0.133 / −0.037) scored 0.841 on 22.3 counts. CD28
   (0.090 / −0.058) scored 0.729. The markers the atlas found *least* RNA-predictable are
   the ones that score *highest*, and they are the high-count ones.

This is a defect in the measurement, not a finding about cohorts. No claim about whether
RNA-readability is a property of the gene or of the cohort can rest on these numbers.

## A second, smaller defect

The ceiling was the split-half correlation of two *half*-depth copies, which estimates the
reliability of a half-depth measurement, not of the full-depth one it divides into. It needs
Spearman-Brown, `r_full = 2 r_half / (1 + r_half)`. Uncorrected, **87 of 107 markers came out
above 1.0** — predicted better than the protein predicts itself, which is impossible.
Correcting it alone brings the maximum to 1.076 and leaves 15 above 1, so the ceiling bug is
real but is *not* what produced the result above. Both are fixed; only the first was fatal.

`review/x2_first_run_20261215.md`, written by an overlapping firing, found this same ceiling
bug independently and read the corrected result as a finding: that for the most imputable
markers "totalVI recovers essentially everything the counting noise permits". That reading is
**retracted here**. The clustering at ≈1.0 is not markers sitting at their ceiling; it is what
leakage looks like once the ceiling is right. An encoder handed the answer will track it to
near the reliability limit whatever the RNA says, and the atlas control above shows it does so
hardest for the markers whose RNA predicts least. Its two other points stand: the donor count
is 130, and the all-zero-protein-in-some-batches warning still needs counting before any cohort
comparison.

## What was done about it

`steps/x2_totalvi_imputability.py` keeps the Spearman-Brown repair an overlapping firing
committed in `8aa1c72`; nothing else in it is touched, because it is the record of a run that
happened. `steps/x3_rna_only_imputability.py` is new and runs two arms on the same held-out
cells, because the fix needs testing rather than assuming:

- **A `totalvi_zeroed`** — totalVI as before, but the held-out cells' protein is zeroed
  before inference. Cheap; zero protein is out-of-distribution for an encoder trained only
  on cells that had it.
- **B `rna_latent`** — scVI on RNA **alone**, latent `z` for held-out cells, ridge from `z`
  to `log1p(protein)` fitted on train cells only. Protein never enters the model. No leakage
  by construction, and closer to the atlas's `rna_gain` construct.

If A and B agree, withholding the protein was the whole fix. If A stays inflated, zeroing is
out-of-distribution and B is the measurement.

The script prints its own pass/fail controls rather than leaving them to the reader:
Spearman against mean counts (must collapse from +0.791) and against atlas `rna_r` on the
shared markers (must turn positive). A run where those two do not move is rejected the same
way this one was.

## Also corrected

The atlas reliable-marker set has **38** markers, not the 42 carried in earlier docs, and
**14** of them are among these 107. That 14 is the entire cross-cohort comparison set — small,
and it is the real constraint on the paper, more than any panel-overlap figure.

## Files

- `results/x2_imputability.tsv` — all 107 markers, with the Spearman-Brown ceiling and the
  corrected imputability beside the uncorrected one. Kept as evidence, not as a result.
- `steps/x3_rna_only_imputability.py` — the corrected measurement, not yet run.
