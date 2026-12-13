# The exposure ledger is not currently protecting anything — 13 December 2026

Found while checking whether anything on this project could be advanced without the user. The scheduled todo
(verifying the s4 embeddings) was already done and pushed earlier today, so this is a different matter, and it is
worth more than the todo was.

The exposure ledger is the mechanism the whole confirmatory design rests on: a slice that has been read is
development data, a slice that has been scored is spent, and the runner is supposed to refuse a score step on
anything that is not still sealed. `bioflow exposure protein_liability` reports **no slices at all**, while
`protocol.json` declares five. Three separate problems sit behind that.

## 1. The ledger has no durable home (the most serious)

`exposure.py` states its own promise in its docstring:

> The ledger is a file in the run state, so the refusal survives the session that created it.

It does not survive here. The runner writes it to `<out>/../state/exposure_<name>.json`, which lands under
`runs/` — and `runs/` is listed in `.gitignore`. These working sessions are ephemeral containers that are
reclaimed; nothing outside the repository persists. So the ledger's refusal survives only until the container is
reclaimed, and the one record that is supposed to outlive every session is the one record that is thrown away.

This is also why no ledger was created here today. Declaring the five slices into a gitignored directory inside a
container that is about to disappear would look like the gate had been set up, and would be worth nothing. That
false assurance is precisely what the ledger exists to prevent, so it was not done.

**Needs a decision:** the ledger should live somewhere version-controlled and committed — the natural place is
`projects/<name>/exposure.json`, beside `protocol.json` — and `runs/` should stay ignored. That moves where the
scientific record lives, so it is the user's call rather than something to change unilaterally.

## 2. The first run will record something false about cd4

`bioflow run` auto-declares every slice named in the protocol as **sealed**, because the protocol's `slices` map
carries free-text descriptions and no state. But cd4's own description says:

> CD4 helper T cells. Imputability for all 140 channels was computed and read on 2026-12-03, so this slice is
> development data from here on.

So cd4 is exposed, and the first `bioflow run` would enter it into the ledger as sealed. `declare()` never resets
a slice that already exists, so the wrong value would then be sticky. Verified today with a dry run, which now
prints:

```
exposure: registered as SEALED by assumption, because the protocol does not record which slices have been
read: cd4, cd8, nk, b, mono.
```

The immediate blast radius is limited — s7 scores on cd8/nk/b/mono, not cd4 — so no score available today would
be wrongly permitted. The defect is that the ledger would assert something untrue about data that has been read,
and any later step scored on cd4 would be let through.

**Needs a decision:** either the protocol's slices gain an explicit initial state, or `run` refuses to invent one
and requires the states to be declared by hand first. The second is more in keeping with how the rest of this
project treats pre-registration, but it would make `run` stop for any new protocol until a human has declared,
which is a workflow cost the user should choose knowingly.

## 3. The empty-ledger report claimed the opposite of the truth (fixed)

With nothing declared, the report read:

> A confirmatory score can still be taken on: (nothing — every slice has been read)

Vacuously true and badly misleading: it states a finding about the data when the real situation is that no slices
are declared. Combined with problem 1, it is exactly the sentence that would persuade a reader the gate was
working. It now reads:

> A confirmatory score can still be taken on: (no slices are declared yet, so this ledger is not protecting
> anything — declare them before a score step runs)

## What was changed today, and what was not

Changed, in `bioflow/__main__.py` only — both non-breaking, nothing refuses that did not refuse before:

- the auto-declare now names on stderr the slices it sealed by assumption, instead of doing it silently;
- the empty-ledger message says the ledger is empty rather than that the data has been read.

Not changed: `protocol.json` was not touched, no ledger was created, and the runner's refusal semantics are as
they were. 71 tests pass, 1 skipped, as before (74 and 1 after the change in section 4). The protocol hash is unchanged at `b9d01327dfaa0b10`.

## 4. The gate and the reported ledger could silently be two different files (now says so)

`bioflow run` derives the ledger path from `--out` (`<out>/../state/`), while `bioflow exposure` and
`bioflow ledger` read `--state`, default `runs/state`. These agree only as long as `--out` is a directory
directly under `runs/`. Run with `--out somewhere_else/r1` and the runner's gate and the reported ledger are two
different files, with no warning — so `bioflow exposure` could report an empty ledger while the run had in fact
enforced a populated one elsewhere, or the reverse.

Where the ledger should durably live is problem 1 above and still the user's call, so this was **not** fixed by
moving the file. What was removed is only the silence. `run` now names both paths whenever they diverge:

```
exposure: the ledger for this run is /tmp/zz/state/exposure_protein_liability.json, not
runs/state/exposure_protein_liability.json. `bioflow exposure protein_liability` and `bioflow ledger` read
--state (default runs/state), so they will not see this one unless you pass --state /tmp/zz/state.
```

In the ordinary case (`--out runs/<id>`) it stays silent; verified both ways against the real protocol. The check
is a function, `_ledger_elsewhere_note`, with three tests: silent when the paths agree, naming both paths when
they do not, and silent again when a non-default `--state` is what they agree on. Unlike the two changes above,
this one can fail on purpose.
