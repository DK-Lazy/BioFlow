# The two gates

BioFlow's job is not to run steps. Plenty of tools run steps. Its job is to make the two places where a study
loses its credibility into places where a command fails.

Both gates came out of real losses in this project, not from a design exercise.

## Gate 1 — a number in the write-up no longer matches its artifact

**What went wrong.** The manuscript carried three leave-one-marker-out gains. One matched the frozen tables.
The other two had been carried over from an earlier draft and never recomputed: the text said 0.407 and 0.625,
the artifacts said 0.4149 and 0.6130. Nothing could notice, because the numbers lived in prose and the
artifacts lived in files, and the only thing joining them was someone's memory. In a paper whose selling point
is that every step can be recomputed, that is the most expensive kind of error.

**The gate.** A claims file binds each asserted number to three things: the exact words in the document, the
value they assert, and a recipe that re-derives it from the artifacts.

```json
{"id": "drop_cd27",
 "quote": "Removing CD27 gave 0.407 and removing CD28 gave 0.625",
 "value": 0.407, "tol": 0.002,
 "recipe": "panel_gain", "args": {"markers": ["cd28", "cd62l"], "scale": "development"}}
```

```
bioflow claims target_b_confirmation --root <repo>
```

Both halves are checked, which is what makes the binding hold in both directions:

| what drifted | how it fails |
|---|---|
| the artifact changed | the recomputation stops matching `value`, and the gate prints the delta |
| the prose was edited | the quote is no longer found, and the gate says so |
| the quote became ambiguous | it now appears more than once, so it binds nothing, and the gate refuses it |
| the recipe broke | that one claim fails with its exception; the rest still run |

A recipe recomputes from artifacts. A recipe that returns a literal passes the gate while checking nothing, so
keep them derivations.

Run against the current draft, the gate passes 13 of 15 claims and names the two that drifted. It is step
`b6_claims` in the Target B protocol, so it also runs as part of the pipeline and fails it.

## Gate 2 — scoring on data somebody has already looked at

**What is at stake.** A confirmatory result is only confirmatory if the hypothesis was fixed before anyone saw
the outcomes it is scored on. The Target B confirmation was worth something precisely because that discipline
held. The Atlas study is now in the position where it is easy to lose: CD4 imputability for all 140 channels
was computed and read on 3 December, so CD4 is development data from that day on — and a run three weeks later
has no way of remembering.

**The gate.** The study declares its scorable slices. Steps declare what they touch. The ledger keeps state
across sessions.

| state | meaning |
|---|---|
| `sealed` | nobody has read its outcomes; it can still carry a confirmatory score |
| `exposed` | its outcomes have been read, so it is development data from now on |
| `scored` | it has carried a confirmatory score; that score is spent |

```json
"slices": {"cd4": "read on 2026-12-03", "cd8": "not yet extracted", ...}
"steps": [{"id": "s2_rna_atlas",  "reads_outcomes_of": ["cd4"]},
          {"id": "s7_score", "kind": "score", "scores_on": ["cd8", "nk", "b", "mono"]}]
```

The runner consults the ledger **before** a score step runs and refuses it if any of its slices has been read;
it marks slices exposed when a reading step passes, and scored when a score step passes. Two checks happen
earlier still, at compile time, where the author can fix them: a score step must name the slices it scores on,
and it may not score on a slice that another step in the same protocol reads.

```
bioflow exposure protein_liability --state runs/state
```
```
cd4    exposed  run1-20261203 s2_rna_atlas  imputability for all 140 channels computed and read
cd8    sealed
...
A confirmatory score can still be taken on: b, cd8, mono, nk
```

**What the gate does not do.** It cannot tell that a slice was read outside BioFlow. Somebody who opens the
archive in a notebook and looks has exposed that slice, and only they can record it. The ledger makes the cost
legible and the refusal automatic; it does not make it impossible to cheat.

## Why these two and not more

Every gate costs something: a check that fires on work that was fine teaches people to bypass it. These two
earn their place because each one has already failed once in this project, in a way nobody noticed at the time.
The ordinary protections — receipts, content-addressed resume, the freeze step, the GPU ledger — are in
`docs/verification.md` and `docs/delivery_v0.3.md`.
