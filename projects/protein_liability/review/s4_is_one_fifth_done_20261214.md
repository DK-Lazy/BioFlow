# s6_freeze is not next: s4 has produced neither of its declared outputs — 14 December 2026

With s5 run and the isotype predicate fixed, the standing picture was that `s6_freeze` is next on the critical
path — `review/s5_blocker_corrected_20261213.md` says "s4 is finished and verified", and
`review/rna_atlas_committed_20261213.md` says the Table 2 framing "should be decided before the freeze, because
`s6_freeze` is next". Checking that against `protocol.json` rather than against the review notes: it is not next,
and the gap is not small.

## What s4 declares, and what exists

`protocol.json` defines `s4_sequence_features` with `outputs: ["features.tsv", "features_receipt.json"]` and
`tools: ["esm2", "pangolin", "saluki", "ribonn"]`. Neither output exists in `results/`. The whole of `results/`
is: the three atlas tables and their summaries, `baseline*`, `verify.json`, and `s4_composition_20261212.tsv` /
`s4_meta_20261212.json` / `s4_run_report_20261212.md`.

What "s4 is finished and verified" is true of is the **ESM-2 sub-run**: the embeddings were computed on Kaggle,
their provenance was checked against the log, and `s4c_verify_embeddings.py` passed on them (no NaN/inf, accession
order intact, no zero or duplicate rows). That is all sound, and nothing here disputes it. It is one of s4's four
declared tools, and it covers **one of the five features the hypothesis names**.

## The other four features have no implementation and no input

The hypothesis freezes "at most five gene-intrinsic features (protein language-model embedding axes,
splice-isoform ambiguity of the ectodomain, predicted mRNA half-life, predicted translation efficiency,
sheddase-substrate flag)". Status of the four that are not the embedding:

| feature | tool | status |
|---|---|---|
| splice-isoform ambiguity | Pangolin | `toolchain.lock.json`: "model builds; weights not yet exercised on sequence". `docs/verification.md` says it has never been timed on real sequence on a T4. |
| predicted mRNA half-life | Saluki | `not_verified` in the lock file. Registry entry has `smoke=None` — never even smoke-tested. Packaged as `basenji (calico/basenji)`, which is not a resolvable pip spec. |
| predicted translation efficiency | RiboNN | `not_verified` in the lock file, `smoke=None`. |
| sheddase-substrate flag | — | **No tool, no data source, and no step.** It appears in the hypothesis statement and nowhere else in the repository. |

A repository-wide search for `pangolin|saluki|ribonn|sheddase` finds them only in `protocol.json`, the registry,
the lock file, `docs/verification.md`, and one toolchain smoke script. No step script references any of them.

## A second gap underneath that one: the inputs are the wrong molecule

All three unimplemented model features are **nucleotide** models — Pangolin takes genomic sequence plus
annotation, Saluki and RiboNN take mRNA (UTR/CDS) sequence. What s4a fetched is
`review/s4_sequences_20261212.tsv`: 128 rows of **amino-acid** sequence from UniProt, columns
`uniprot, fetched_accession, entry, gene, declared_length, fetched_length, sequence, status`. There are no
transcript identifiers and no nucleotide sequence anywhere in the project.

So those three features are not blocked on GPU time. They are blocked a step earlier, on an input-acquisition
path that has not been designed: which transcript per gene (the PTPRC isoform group makes that a real question,
not a lookup), from which source, fetched through which route — UniProt was reachable only via the Mac, and
Ensembl has not been tried from anywhere.

## Why this matters for the freeze specifically

`s6_freeze` freezes "feature table hash, <=5 feature list, model family, antibody-family split, thresholds". A
feature-table hash needs a feature table. Freezing now would mean freezing a one-feature model — the ESM-2
embedding, plus the seven composition numbers that were built as the baseline for it to beat — and calling it the
five-feature hypothesis. That is not a scheduling detail; it changes what the study tests.

The honest options are all the user's: (a) narrow the hypothesis to the embedding arm and freeze that, saying so;
(b) clear the nucleotide-input path and run the three models before freezing; (c) drop the model-based features
and replace them with annotation-derived ones (a curated sheddase-substrate list and an isoform-count flag are
cheap and need no GPU) — which is still a hypothesis change and still needs stating.

## One fragility worth naming while it is cheap

`s4_esm2.npz` exists only as the output of Kaggle notebook `g112211/bioflow-s4-esm2-protein-liability` Version 2.
It is not in the repository and not anywhere else. At (128, 1280) float32 it is about 655 KB, so storing it is not
the problem; the point is that the one computed feature in the project currently lives in a single notebook
output. Re-running it costs 1058.9 s of CPU and no quota, so this is a low-severity fragility, not an emergency.

## What was deliberately not done

No feature code was written, `protocol.json` was not touched, nothing was run on Kaggle, and neither
`s5_blocker_corrected_20261213.md` nor `rna_atlas_committed_20261213.md` was rewritten — their "freeze is next"
sentences are left standing with this note as the correction, the same convention those notes used for
`s5_blocked_20261212.md`. Writing any of the four missing features would have meant choosing its input source and
its definition, and both of those are the content of the hypothesis the freeze is supposed to bind.
