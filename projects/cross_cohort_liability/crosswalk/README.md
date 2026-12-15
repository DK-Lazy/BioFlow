# Panel crosswalk, E-MTAB-10026

`our_panel_to_file.tsv` joins our 140 CITE-seq channel names to the 192 `Antibody Capture`
features stored in `covid_portal_210320_with_raw.h5ad`, through UniProt accessions retrieved
from the EBI Proteins API. 112 of 140 match; the verdict and the caveats are in
`../review/x0_panel_crosswalk_verdict_20261215.md`.

`adt_positions.tsv` is the var-axis position of each of the 192 antibody features
(24737-24928), read out of the file itself.

`cognate_genes.txt` is derived from the evidence column of the TSV by
`make_cognate_genes.py` -- regenerate it, do not hand-edit it.

Both TSVs were produced on the DeepSeek Harness and transferred here by value; each was
verified byte-identical against the sha256 computed on the Mac. The builder script, the
per-token resolutions and the response cache stay on the Mac under
`~/DeepSeek-Harness-Tasks/panel_crosswalk/`, which is not backed up -- if any of it matters
later, it has to be brought across the same way.
