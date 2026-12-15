# The two owed decisions: what each ambiguous marker's cognate transcript is

Written 2026-12-15 ~05:45 UTC, **before** the x1 extraction landed and before any
imputability number existed. That ordering is the point: these are choices about the
estimand, and made after seeing results they would be choices about the result.

## The principle that decides most of it

The headline is a decomposition: how much of a marker's RNA imputability is the gene and
how much is the cohort. A marker whose cognate transcript is a composite still gives a
*valid cohort term*, provided the composite is defined identically in both cohorts — the
arbitrariness is a constant per-marker offset, absorbed by the marker main effect, and it
cancels out of the cohort contrast. What it invalidates is the *per-marker reported value*,
which can no longer be read as "the imputability of gene X".

So ambiguity alone is not grounds for exclusion. The grounds for exclusion is **ambiguity
that interacts with cohort** — where the mapping from protein to transcript is itself
donor- or population-dependent. That contaminates the term being estimated rather than
offsetting it.

## The 7 token-only markers

None matched on a UniProt accession; all 7 rest on token identity. They split three ways,
for three different reasons.

### Included, with a named single-gene cognate (2)

| Marker | Cognate | Why it is unambiguous |
|---|---|---|
| `AB_IgM` | **IGHM** | IgM's heavy-chain constant region is one gene. The accession join failed because the token is an isotype name, not a gene symbol — not because the target is composite. |
| `AB_IgD` | **IGHD** | Same. |

Caveat carried, not fixed: both are `IG_C_gene` biotype, where the Ensembl canonical
translation and the UniProt entry are not the same object — this is the already-recorded
`protein_matches_uniprot=false` class from `nt_fetch`, and it is expected, not a defect.
Separately, 3' chemistry quantifies the constant region, so the count is sensitive to
isotype-switching state in a way a conventional surface gene is not. Stated as a limitation.

### Excluded — the ambiguity is donor-genotype dependent, so it is cohort-dependent (3)

| Marker | Genes | Why excluded |
|---|---|---|
| `AB_HLA-ABC` | HLA-A/B/C | The most polymorphic loci in the genome. Reference-based alignment under-maps non-reference alleles, so the RNA readout is an allele-frequency artifact; allele frequency differs with donor ancestry, and ancestry composition differs between Stephenson (UK) and Babdor. The bias therefore lands **in the cohort term itself**. |
| `AB_HLA-DR` | HLA-DRA + DRB1/3/4/5 | Same mapping bias, plus `DRB3/4/5` are haplotype-dependent in copy number — the gene set is not even constant across donors. `HLA-DRA` alone would be defensible (near-monomorphic), but it would be a choice dressed as a measurement. |
| `AB_CD158b` | KIR2DL2 / KIR2DL3 | KIR is a copy-number and haplotype-variable locus; the two are alternatives at the same position. Gene *presence* varies by donor, which is the same failure mode in its strongest form. |

These may be run as a named sensitivity analysis. They do not enter the primary estimate.

### Excluded — the assay cannot resolve them, which is itself a result (2)

`AB_CD45RA` and `AB_CD45RO` are two proteins from **one gene**, PTPRC, differing only by
alternative splicing of exons 4-6. 3' 10x chemistry reads the 3' end and cannot distinguish
the isoforms: both markers map to the identical gene-level count. Including them would enter
the same number twice under two labels.

They are worth keeping in the manuscript as an illustration rather than a datapoint: two
antibodies with provably identical RNA readouts and different protein signals demonstrate
that "RNA imputability" has a floor set by assay chemistry, not by biology. That is a
cleaner statement of the paper's own limit than a caveat paragraph would be.

**Tally: 2 of 7 in, 5 of 7 out, for three distinct reasons.**

## `AB_CD3` and `AB_CD8`

Both are `needs_review / ambiguous_token`: multi-gene targets with overlapping accessions on
both sides, so the match is sound and only the gene assignment is open. The clone is
unknown, so no reagent-specific argument is available and none is used below.

| Marker | Primary cognate | Pre-registered sensitivity variants | Reason |
|---|---|---|---|
| `AB_CD3` | **CD3D + CD3E + CD3G** (sum) | each of the three alone | The subunits are obligately co-expressed as one complex; their transcripts should be near-collinear within T cells, which makes the choice empirically near-irrelevant — and that is checkable from the extracted data rather than assumed. |
| `AB_CD8` | **CD8A** | CD8A + CD8B (sum) | CD8α is present in both the αβ and the αα configuration; CD8β only in αβ. CD8A is therefore the superset, and choosing CD8B — or the sum — would silently assume no CD8αα cells. This is an argument from the biology, not from the clone. |

Both are flagged `composite` in the output table and are never reported as a single gene's
imputability. All six genes are already in `cognate_genes.txt`, so the sensitivity runs cost
nothing extra.

## An extraction dependency nobody had noticed

`cognate_genes.txt` is derived from the **accession evidence column**. The 7 token-only
markers have no accessions, so they contributed **no genes at all**. Confirmed against the
file: `IGHM`, `IGHD`, `HLA-A/B/C`, `HLA-DRA`, `KIR2DL2/3` are all absent from the 121-line
requested list; `PTPRC`, `CD3D/E/G`, `CD8A/B` are present.

So the two markers this document decides to **include** are the two whose genes were never
requested. They will be in `gene_subset_csr.npz` only if they happen to clear the top-2000
dispersion cut.

**Resolution, decided now so it is not decided by convenience later:** when x1 lands, check
`gene_subset_features.tsv` for `IGHM` and `IGHD`. If both are there, they are in. If either
is missing, it is **excluded and named as excluded** — a second 7.19 GB download for two
markers is not a justifiable cost, and silently dropping them would be worse. `IGHM` is
high-dispersion across B cells and will probably survive the cut; `IGHD` is the one at risk.

This does not affect the 5 exclusions above, whose genes are also absent — that absence is
consistent with excluding them and costs nothing.
