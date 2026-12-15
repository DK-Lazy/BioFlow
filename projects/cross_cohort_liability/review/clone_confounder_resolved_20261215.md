# The antibody-clone confounder, open since x0, is resolved for 95 of the 107 markers
2026-12-15. Produced on the DeepSeek Harness, `~/DeepSeek-Harness-Tasks/clone_crosswalk/`
(jobs `job-1083b43f`, `job-617766c9`). That folder is not backed up.

## 1. Why this was the thing to settle

Every verdict so far has carried the same caveat: the 115-marker panel overlap was matched
by **target name**, never by antibody clone, and two antibodies against the same protein can
differ in epitope and affinity. x5's +0.206 cross-cohort gap could have been reagent
identity alone. Noted at x0 (`x0_why_this_cohort_20261214.md` item 2: "Clone identifiers are
available in both panels and have not yet been compared"), carried unresolved through x5.

## 2. Result

Of the **100 pairs** the crosswalk marks `confidence = high`:

| verdict | count |
|---|---:|
| SAME clone | **99** |
| DIFFERENT clone | **1** |
| unknown either side | **0** |

The single DIFFERENT pair is `anti-human-CD11b-TotalSeqC` / `AB_ITGAM`:
clone **ICRF44** (barcode `GACAAGTGATCTGCA`) against clone **M1/70**
(barcode `TGAAGGCTCATTTGT`). That is the one pair x0 already flagged as resting on a shared
CD number rather than an exact name match (`anti-human-CD11b` vs `anti-mouse/human CD11b`).
The reagent difference is real and the flag was right.

**So antibody clone does not explain x5's gap.** The two panels are, to the limit of the
public record, the same reagents.

## 3. Why this is not a name match dressed up

The load-bearing join is the **15-nt ADT barcode plus BioLegend DNA_ID**, not the marker
name:

- GSE314416 deposits `GSE314416_TotalSeqC_feature_ref.csv.gz` with `id`, `name`, `sequence`
  per feature.
- Its paper's key-resources table names the panel outright: *137 TotalSeq-C antibody panel
  (Human Universal Cocktail, V1.0, Lot B343280), BioLegend CAT#399905*, plus three
  individually ordered antibodies, CD204 (7C9C20), CD206 (15-2), CD209 (9E9A8).
  GEO's own prose says only "a cocktail of 140 TotalSeq-C oligo-tagged antibodies"; the
  cocktail identity comes from the paper, not from GEO.
- All **137/137** cocktail rows match the BioLegend barcode list by DNA_ID **and** by exact
  barcode sequence, 0 conflicts. The 3 non-cocktail rows are exactly the 3 the paper names.
- Of the 100 high-confidence pairs: 97 are cocktail rows with exact DNA_ID + barcode
  agreement; 3 are the individually ordered CD204/CD206/CD209.

Sources, both sides independent (0 of the 99 SAME rows has both sides from one document):
- Panel A: BioLegend `TotalSeq_C_Human_Universal_Cocktail_v1_137_Antibodies_399905_Barcodes.xlsx`,
  Internet Archive snapshot **2023-06-14 13:08:39 GMT**, 28,918 bytes
  (`web.archive.org/web/20230614130839id_/...`). BioLegend itself returned **HTTP 403**
  (Cloudflare) on all 14 direct requests from this machine; the archive was the only route.
- Panel B: Stephenson Supplementary Table 1,
  `static-content.springer.com/esm/art%3A10.1038%2Fs41591-021-01329-2/MediaObjects/41591_2021_1329_MOESM3_ESM.xlsx`.

## 4. Catalogue 99813 vs 99814 -- open since x0, now answered

**Same panel composition.** Both numbers refer to one 192-antibody Custom Human TotalSeq-C
panel (188 markers + 4 isotype controls); 99814 is described as "(pouch)". Evidence: the
methods cite `BioLegend, 99813; Supplementary Table 1`, the key resources table lists
`192 TotalSeq-C antibody panel ... BioLegend Cat# 99814`, and only one 192-row Supplementary
Table 1 exists. Caveat: BioLegend's own 99813/99814 datasheet was 403 and no archived
capture was found, so the pack-size distinction is not independently confirmed from the
vendor.

## 5. What this does NOT cover -- 12 of the 107 analysed markers

The clone crosswalk was built from `confidence == high` rows. 95 of the 107 clean markers in
`results/x2_imputability.tsv` are covered; **12 are not**:
`AB_CD163, AB_CCR6, AB_CD36, AB_PD1, AB_FCGR2A, AB_CD99, AB_CD3, AB_CD16, AB_FAS, AB_CD8,
AB_SELP, AB_CCR4`.
None is missing because clone data were unavailable -- all 12 are `needs_review` /
`ambiguous_token` in the old name-based crosswalk. Since the barcode is strictly stronger
evidence than the name token that produced `high` in the first place, these should be
resolvable by barcode; that follow-up is running. Until it returns, the honest statement is
**94 same / 1 different out of 95 resolved, of 107 analysed**.

## 6. Honest limit

Agreement between BioLegend's record of a reagent and a study's record of the same reagent is
two records of one reagent identity, corroborated by identical barcodes. It is not an
independent functional validation that the two lots bind identically. Lot numbers differ
(GSE314416 names Lot B343280; Stephenson names none).

## 7. Files, on the Mac only

`clone_crosswalk.tsv` `018210032ced43933d8a566cbc43cd96d5789425671a61a360478f074d27868f`
`fetch_log.txt` `9b14571c6a76a3c00672e03714cd72f5aa853ae3978fd5d26f0ff22b2f01c22b`
`summary.md` `6c6c18fbd8c62a827132abf2cf330fa53ab24c3b089913f4f56c026b88eaba99`
`receipt.json` `491ce1320a7ab3e3b7184b1a87cf67ff7d52c3173474702873ec1391efefbfe5`
BioFlow clone used: `d6d3cb1914d426c81fd636ab869a664d4405ca34`.

Not transferred into the repo this round: the TSVs are evidence and must arrive byte-exact
against those sha256 values, not by retyping. Transfer them the way `cohort2/PROVENANCE.md`
describes, in small pieces, before anything in a manuscript cites them.
