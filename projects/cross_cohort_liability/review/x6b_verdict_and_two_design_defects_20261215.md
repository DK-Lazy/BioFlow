# x6b: verdict `partial_or_ambiguous`, and two design defects its own logs expose
2026-12-15, Kaggle `g112211/x6-disease-state-transfer` v3 "x6b 3 seeds replicate",
2152.7 s, GPU T4 x2, successful.

## 1. The pre-registered verdict, as it came out

| seed | yardstick | state | gap | per-seed verdict |
|---|---|---|---|---|
| 0 | +0.883 | +0.890 | **-0.006** | uninterpretable_yardstick_too_low |
| 1 | +0.929 | +0.867 | **+0.062** | state_breaks_transfer__x5_downgrades |
| 2 | +0.770 | +0.539 | **+0.232** | uninterpretable_yardstick_too_low |

mean(gap) +0.096, min -0.006, max +0.232. x5's comparable gap is +0.206.
Rule fixed before seeds 1-2 existed: `mean<0.05 AND max<0.106` -> assay;
`mean>=0.10` -> state substantial; otherwise partial/ambiguous.
mean 0.096 misses the second branch by 0.004 and max 0.232 blows the first.

**Verdict: `partial_or_ambiguous`. It is reported as it came out and is not re-read.**
The temptation to say "0.096 is basically 0.10" is exactly what the pre-registration
exists to block.

Secondary, also pre-registered: yardstick median +0.883, range 0.770-0.929. The 0.90 floor
was imported from x5's single all-130-donor draw (+0.953) and **is not a property of this
COVID-only geometry**. That is a measured fact about the design, for the methods section.
It is still not a licence to re-read v2's headline.

## 2. Defect 1 -- the healthy side never varied. Three seeds replicated it zero times.

`pick_control_side` is exhaustive and unseeded: it keeps the 18-of-23 healthy subset whose
cell count is closest to the mean of the four COVID sides. From the log:

| seed | target (mean of COVID sides) | H achieved |
|---|---|---|
| 0 | 103,845 | 90,125 |
| 1 | 106,603 | 90,125 |
| 2 | 108,213 | 90,125 |

18 healthy donors can supply at most 90,125 cells, so the target is unreachable in every
seed, "closest" is always "largest", and **all three seeds used the identical 18 donors**.
The C(23,5) = 33,649 enumeration never had a choice to make.

Consequence: x6b replicated the COVID side three times and the healthy side not at all.
The across-seed movement of the state arm is the reference fit S_C moving, not the healthy
donors. The state arm's own sampling variance remains unmeasured.

## 3. Defect 2 -- the cell-count confound the matching was built to kill is still present

Query sizes: within-state arms 104k / 107k / 108k cells, state arm 90,125 every time.
That is **13.2%, 15.4%, 16.7% fewer cells**, and the deficit *grows with the seed*, in the
same direction as the hypothesis. x6's own docstring named query cell count as the one
quantity that could manufacture this effect, then failed to control it, because it tried to
raise the healthy side to the COVID level instead of lowering both to a common floor.

## 4. The reproducibility check at seed 0 FAILED, and that outranked everything

Pre-committed last round: "if seed 0 does not reproduce +0.883/+0.875, that is a
reproducibility problem and takes priority over any conclusion." It did not reproduce.
Both runs used seed 0, identical donor subsets and identical cell counts:

| | yardstick | state | gap |
|---|---|---|---|
| v2 | 0.8827073414447775 | 0.875232665216795 | **+0.0075** |
| x6b seed 0 | 0.8834714629988834 | 0.889564842571367 | **-0.0061** |

`np.random.default_rng(seed)` fixes only the donor draw; totalVI/torch was never seeded. So
every x6 number carries an unmeasured run-to-run component. On this pair it moves the gap by
**0.0136** -- small against x6b's across-seed gap spread of 0.238, so it does **not** overturn
`partial_or_ambiguous`, but it was undeclared.

The v2 log prints only 3 decimals (+0.883 / +0.875); the 16-digit values above come from the
two runs' own output JSONs. Checking that mattered: on the 3-decimal prints the yardstick
looks bit-identical and the discrepancy looks confined to the state arm, which would have
pointed at the wrong cause. It drifts on both arms.

## 5. How badly underpowered this is

At x6b's observed gap SD of 0.123, a 0.05-wide 95% CI on mean(gap) needs about **93
independent draws** -- roughly 19 hours of T4. That is not a seed-count problem to brute
force. Either the variance comes down or the geometry cannot answer the question.

Note also Spearman(yardstick, gap) = **-1.000** across the three seeds: the worse the draw,
the bigger the gap. x6's pre-registration asserted the opposite, that the yardstick "carries
the noise floor and divides out of it". On three points that is suggestive, not established,
which is why x7 pre-registers it as a test rather than asserting it.

## 6. What x7 does about it

`steps/x7_state_transfer_cellmatched.py`, written before any x7 number exists:
H is **drawn** per seed instead of forced; every query set is cut to a common cell count
`min(S_B, S_D, H)` by seeded uniform sampling of the cell mask (so RNA, ADT and obs stay
aligned); `scvi.settings.seed` is set per run; and the seed list is `0,0,1,2,3,4,5` -- the
repeated 0 shares every draw, so the difference between those two runs is pure run-to-run
training noise, measured rather than assumed. Primary read is a 10,000-resample percentile
bootstrap CI on mean(gap) with bands fixed in the docstring; secondary is the
Spearman(yardstick, gap) test above; tertiary voids the primary if the repeat's noise
exceeds half the across-seed SD.

Expect `underpowered` unless equalising query cells collapses the spread. That is the point
of the run: whether the cell-count deficit was a main variance driver is itself the finding.
