# Why Stephenson E-MTAB-10026, and what is still unknown about it — 14 December 2026

This project asks whether a surface protein's RNA-readability between people is a property of
the gene or a property of the cohort. Answering that needs at least one independent cohort with
paired per-cell RNA and antibody-derived-tag (ADT) measurements, many donors, and a panel that
overlaps ours. This note records why E-MTAB-10026 was chosen and, more importantly, what about
it is still unverified, so that nothing downstream quietly assumes more than was checked.

## What was checked, and how

| fact | value | how it was established |
|---|---|---|
| donors | 120 unique individuals | counted from `Characteristics[individual]` in the study SDRF |
| disease split | 92 COVID-19 individuals (114 samples), 28 healthy (29 samples) | same SDRF |
| tissue | PBMC only, adult, blood | SDRF; no other tissue appears |
| ADT present | protocol prose only | `P-MTAB-105377`: ADT and GEX libraries counted simultaneously |
| antibody panel | 192 antibodies incl. 4 isotype controls | Supplementary Table 1 of the paper (Nat Med 27:904-916), parsed from the deposited XLSX |
| overlap with our 140-channel panel | **115 high-confidence non-isotype matches** | `emtab10026_recon/panel_overlap.tsv`, matcher auditable row by row |
| deposited matrix | `covid_portal_210320_with_raw.h5ad`, 7,187,322,881 bytes | BioStudies file list; URL confirmed by HTTP HEAD, 200, length identical |

The pre-registered threshold for an external confirmation cohort in the parent project is at
least 40 non-overlapping markers. 115 clears it with room to spare.

## What is NOT established, and must not be assumed

1. **No deposited file name mentions ADT.** The evidence that per-cell protein counts exist in
   the deposited matrix is the protocol text, not a file label. Whether `covid_portal_210320_with_raw.h5ad`
   actually carries the ADT layer, and under which key, is unknown until the file is opened.
   Step `x0_stephenson_inventory.py` exists solely to answer this, and it must be run before any
   analysis is written. If the answer is no, this cohort is unusable for this project and the
   choice must be revisited rather than worked around.
2. **The overlap count is a name match, not a reagent match.** 114 of the 115 are exact
   normalised-name matches and 1 rests on a shared CD number (`anti-human-CD11b` against
   `anti-mouse/human CD11b`). Two antibodies with the same target may still be different clones
   with different affinity, which is a real confounder for a between-cohort comparison and should
   be addressed in the analysis, not assumed away. Clone identifiers are available in both
   panels and have not yet been compared.
3. **Seven likely matches were deliberately NOT counted**, because the two sources spell Greek
   letters differently: FcεRIα, integrin β7, TCR α/β, TCR Vα7.2, TCR Vδ2, Ig light chain κ, Ig
   light chain λ. The true overlap is therefore probably ~122, not 115. The smaller number is
   used everywhere because it is the one that was actually demonstrated.
4. **Cell count is unstated** in the study metadata, IDF and SDRF. Any figure for it must come
   from the file itself.
5. **Panel version.** The study names BioLegend catalogue numbers 99813 and 99814 but no cocktail
   name, version or antibody count. Whether 99813 and 99814 differ as panels is unknown. The
   192-row table came from the paper's supplement, not from the catalogue, and no TotalSeq
   catalogue was consulted — a panel list not taken from this study would be worthless here.

## Why the inventory step downloads 7 GB just to look

Writing the analysis against an assumed layout and finding out at runtime that the ADT counts
are elsewhere would waste the same download and produce a half-written analysis besides. The
inventory reads structure only, never a full matrix, so it runs on CPU and draws no GPU quota.
