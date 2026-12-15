# The panel overlap, recomputed against the file: 112 markers — 15 December 2026

The 115-marker figure this project has been carrying was computed against the **paper's**
Supplementary Table names. The deposited matrix stores different names in a different order,
so that figure never described the file. It is now retired and replaced.

## The number

Against `var/_index` as actually stored, joining on protein identity resolved through UniProt:

| | |
|---|---:|
| Our panel channels | 140 |
| **Matched to a file feature** | **112** |
| of which high-confidence | 100 |
| of which needs review | 12 |
| Unique file features used (of 192) | 112 |
| No match | 28 |

The pre-registered external-cohort threshold is **40 non-overlapping markers**. 100
high-confidence matches clears it with room to spare, so **Stephenson stays as the second
cohort** and the COMBAT fallback is not needed.

Evidence quality, recounted here from `crosswalk/our_panel_to_file.tsv` rather than taken from
the builder's own summary:

- 105 of the 112 matches have a **UniProt accession present on both sides and overlapping**.
  That is the strong form of the join: `CD11c` ↔ `AB_ITGAX` holds because both resolve to
  P20702 and P20702's record carries `cdAntigenName=CD11c`, not because anyone remembered
  that CD11c is ITGAX.
- 7 rest on **token identity alone**, with no accession on either side: `HLA-A,B,C`,
  `HLA-DR`, `CD45RA`, `CD45RO`, `IgM`, `IgD`, `CD158b`. These are the cases where the token
  is not a single gene product — an isoform-specific epitope (CD45RA/RO are PTPRC epitopes),
  a multi-gene locus (HLA-ABC, HLA-DR), an immunoglobulin class, or a KIR family member.
  They matched because both panels spell them the same way. That is weaker evidence than an
  accession agreement and is recorded as such; the measurement step has to decide, per
  marker, what the cognate transcript even is before any of the 7 can carry a number.
- 0 matches fall outside those two categories, so there is no third, unexamined rule.

The 28 non-matches break down as 13 with no file feature for a resolved accession, 7 isotype
controls (never matched by construction), 6 tokens unresolvable by design (TCR chains, Ig
light chains, the CD158 KIR family), and 2 with no reviewed human UniProt entry (`CD57`,
which is a carbohydrate epitope rather than a protein, and `integrin-beta7`).

## What makes this better than a name match

The CD-number/gene-symbol bridge is the part most likely to be wrong when it comes from
memory, and it is exactly the part that is now retrieved: every CD-number match was accepted
only when the retrieved record's explicit `cdAntigenName` field agreed with the token, and
the retrieved string is stored per row in `cd_antigen_evidence`. A reader can check any row
without trusting this project or its builder.

`AB_MMR` ↔ `anti-human-CD206` is the case worth looking at. Neither name contains the other;
they meet at P22897, whose record is MRC1 with `cdAntigenName=CD206`. A name-based join
misses it, and a hand-written mapping gets it right only if whoever wrote the mapping knew
that the macrophage mannose receptor is CD206.

## The limitation that does not go away

**The join is on target identity, never on antibody clone.** Two antibodies against the same
protein can differ in clone, epitope and affinity, and that difference is indistinguishable
from a cohort effect in a between-cohort comparison. No crosswalk, and no cohort swap,
fixes this. It is stated as a limitation of the comparison, not engineered away, and it is
the first thing a reviewer should be told.

A second, smaller one: `AB_CD3` and `AB_CD8` are single features against multi-gene targets.
Their RNA side is a choice between CD3D/CD3E/CD3G and between CD8A/CD8B, and whichever is
chosen, the protein measurement does not distinguish them. Those markers can be analysed but
not interpreted as a clean single-gene readout.

## Provenance, including one blemish

`build_crosswalk.py` ran on the DeepSeek Harness against the EBI Proteins API, 286 unique
tokens, reviewed human entries only, every raw response cached under `uniprot_cache/`.
Three launches were needed: a `nohup` launch and a foreground launch were both killed when the
bridge connection dropped (around token 90 of 286 each time), and the third ran under a held
job id and finished.

The blemish: on finishing, the harness re-ran the completed script once with stdout
redirected into `crosswalk_run.log`, so **the log now shows 327 cache hits and 0 HTTP
requests**. The outputs are the same files, built from the same cached responses, and the
cache directory is the real record of what was fetched — but the log no longer shows the
network attempts that actually happened across the three launches. That is recorded here
rather than repaired, because rebuilding a log to look like the run it describes is worse
than a log with a gap in it.

Files in `projects/cross_cohort_liability/crosswalk/`: `our_panel_to_file.tsv` (sha256
`b02cbf48…fa968`), `adt_positions.tsv` (`ae17cf43…55c8ea`), `cognate_genes.txt`. Both TSVs
were transferred from the Mac by printing and re-writing them, and both were verified
byte-identical against the sha256 computed on the Mac before this was written.

## Next

`cognate_genes.txt` holds the 117 gene symbols the matched markers resolved to, parsed out of
the evidence column. It feeds `x1_extract_adt_block.py --genes-file`, which is the Kaggle CPU
run that pulls the 192 antibody columns, the obs table and a gene subset out of the 7.19 GB
once, so the matrix never has to be fetched again. Then the measurement, which is the GPU
step.
