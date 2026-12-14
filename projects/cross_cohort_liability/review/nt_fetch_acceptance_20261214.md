# Acceptance: the nucleotide fetch (harness task `nt_fetch_20261214`)

Checked 2026-12-14 against the task's own output files, not against its report.

## Accepted

128 of 128 rows have `status=OK`; `FETCH_FAILED` appears nowhere. Ensembl REST
release 116. All three validation columns are present and populated:
`cds_mod3_ok` 128/128, `cds_translation_length_ok` 128/128,
`protein_matches_uniprot` 115/128. `n_protein_coding_transcripts` is present.

One caveat that the run cannot settle: because nothing failed, the
`FETCH_FAILED` path was never exercised. The summary states that failed rows
keep empty sequence fields and are not padded, but no row demonstrates it.
Treat that path as unproven rather than proven.

## The 7 rows with `n_protein_coding_transcripts = 0` are correct

They looked like a bug and are not. Every one is an immunoglobulin or T-cell
receptor segment, and Ensembl does not give those the `protein_coding`
biotype:

| gene | biotype | matches UniProt |
|---|---|---|
| TRAV1-2 | TR_V_gene | true |
| TRDV2 | TR_V_gene | true |
| IGHM | IG_C_gene | true |
| IGKC | IG_C_gene | false |
| TRAC | TR_C_gene | false |
| IGHD | IG_C_gene | false |
| IGLC2 | IG_C_gene | false |

Biotypes across the file: protein_coding 121, IG_C_gene 4, TR_V_gene 2,
TR_C_gene 1. The column counts what its name says; a zero here is a fact
about Ensembl's biotype scheme, not a missed fetch.

## The 13 non-matching rows split into two different problems

Four (IGKC, TRAC, IGHD, IGLC2) are the constant-region segments above, with
`shared_prefix_aa = 0`: UniProt's entry is a chain or allotype, Ensembl's is
the genomic segment. Different objects, not a bad fetch.

Nine (CR1, CR2, ITGA6, CD163, PVR, LILRB1, KLRG1, CD244, ADGRG1) have large
shared prefixes and length deltas from -57 to +450. These are isoform
disagreements: Ensembl's canonical transcript is not UniProt's canonical
sequence.

## Why this matters to the cross-cohort question, beyond bookkeeping

`n_protein_coding_transcripts` runs from 0 to 155. That spread is a candidate
explanation for the thing this project is trying to explain. If a marker's
RNA is read poorly because its reads are split across many isoforms while the
antibody binds one shared epitope, then "readability" is partly a property of
the gene's isoform structure -- a gene property, not a cohort property, and
one measurable from data already in hand.

It is recorded here as a hypothesis, untested. It must not be tested on the
same 42 markers that produced the original reliability result, or the test is
circular.

Carried forward unchanged: the panel overlap is a name match, not a clone
match, and nothing here addresses that.
