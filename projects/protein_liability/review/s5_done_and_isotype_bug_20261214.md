# s5 is implemented and run, and one committed table has a mislabelled channel — 14 December 2026

Two things: s5 now exists and has produced `results/baseline.tsv`, and while checking its panel definition a real
defect turned up in `results/ceiling_atlas.tsv`.

## s5 is done

`steps/s5_measurement_baseline.py` fits the measurement-only baseline the primary metric partials out. It runs
on `results/rna_atlas.tsv`, which is in the repository, so the baseline is reproducible from the repo alone —
question 3 of `s5_blocker_corrected_20261213.md` is answered by the fact that the committed-table route works.

Committed outputs, on the 42 reliable markers, outcome ceiling-normalised as the hypothesis specifies:

| | |
|---|---|
| channels fitted | 42 |
| R² | **0.199** |
| residual SD | 0.291 |
| coefficients | log10 mean count +0.081, detection −2.435, repeat_r +1.171 |

`results/baseline_raw_gain_sensitivity.*` repeats it on raw `rna_gain` (R² 0.215) so the choice of outcome can be
seen rather than assumed.

**The measurement covariates leave about 80% of the variance unexplained.** That is the room the gene-intrinsic
model has to beat, and it is worth knowing before the freeze rather than after.

Two coherence checks passed on the way:

- Filtering `rna_atlas.tsv` on its own `repeat_r_lo > 0.5` yields **exactly 42** channels, reproducing the
  pre-registered reliable set from the committed table instead of from a run log.
- Ceiling normalisation drops **zero** of those 42: every reliable marker has `repeat_gain > 0`. Panel-wide it
  would drop 57 of 133. So the pre-registered outcome is well defined precisely where the hypothesis applies,
  and ill defined outside it.

### What s5 refuses to do

The pre-registered baseline names four covariates; cognate-gene detection needs the GEX matrix and is not
reachable. The step **refuses to fit** unless the missing covariate is named in `--omit`, and then stamps the
omission into the output and summary under `omission_is_a_hypothesis_change`. Running it without that flag
prints the refusal and stops. The committed run was made with `--omit cognate_detection`, so the outputs say on
their face that they are a three-covariate baseline.

Question 1 of the earlier note — does cognate-gene detection stay in the baseline? — is still the user's call and
is still open. What has changed is that the cost of each answer is now visible: the three-covariate baseline
exists and explains 20%, and the fourth covariate would need the GEX path cleared.

## The defect: one channel is flagged as an isotype control and is not one

`results/ceiling_atlas.tsv` flags **8** channels as isotype controls; `results/rna_atlas.tsv` flags **7**. Both
tables cover the same 140 features. The disagreement is one channel:

**`anti-human-IgM-TotalSeqC`.** The seven genuine controls all carry the literal token `Isotype-Ctrl`
(`Mouse-IgG1,-kappa-isotype-Ctrl`, `Rat-IgG2b,-kappa-Isotype-Ctrl`, and so on). `anti-human-IgM` is an antibody
*against* human IgM — a real B-cell marker. `rna_atlas.tsv` has it right; `ceiling_atlas.tsv` has it wrong,
almost certainly from a substring match on `IgM` or `Ig`.

### Why this one matters more than a miscount

The isotype controls are the negative control: the highest repeat reliability a channel that measures nothing can
reach. `ceiling_atlas_summary.json` reports `isotype_max_r = 0.4869025045689568`.

**That number is IgM's.** The maximum over the seven genuine controls is **0.4718157752321300**. So the published
negative-control ceiling is currently set by a real B-cell marker, which is circular: a channel that does measure
something is being counted as evidence of what "measures nothing" looks like.

### What it does not change

IgM's `repeat_r_lo` is 0.2224, far below the 0.5 cut, so it is not in the 42-marker reliable set either way and
**the reliable set is unchanged**. The practical shift in the negative-control bar is 0.0151. The panel count
moves from 132 to 133 non-isotype channels wherever `ceiling_atlas.tsv`'s flag was used.

### What was deliberately not done

`ceiling_atlas.tsv` was **not** edited. It is the output of a recorded run, and quietly correcting a results file
would destroy the only evidence that the run produced it. The corrected values are stated here instead:

- `isotype_max_r` should read **0.4718157752321300** (`Mouse-IgG1,-kappa-isotype-Ctrl-TotalSeqC`)
- `n_isotype` should read **7**, `n_non_isotype` **133**

Fixing it properly means correcting the isotype predicate in s1 and re-running, which is a user decision because
it re-reads cd4. s5 sidesteps the question entirely by taking its panel from `rna_atlas.tsv`, whose flag is
correct.
