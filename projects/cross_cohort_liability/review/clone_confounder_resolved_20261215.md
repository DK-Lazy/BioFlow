# The antibody-clone confounder, open since x0, is resolved for all 107 analysed markers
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
public record, the same reagents. Section 5 extends this from these 100 high-confidence
pairs to all 107 markers x5 actually analysed: 106 identical reagent, 1 not.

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

## 5. All 107 analysed markers are now covered

The first pass used only the 100 `confidence = high` rows, which covered 95 of the 107 clean
markers in `results/x2_imputability.tsv`. The remaining 12 were `needs_review` /
`ambiguous_token` in the old **name-based** crosswalk -- not missing clone data. Since the
barcode is strictly stronger evidence than the name token that produced `high` in the first
place, they were re-matched **on the 15-nt barcode sequence** (file
`clone_crosswalk_ambiguous12.tsv`). All 12 found a unique exact barcode match:

| marker | DNA_ID | barcode | clone (both sides) |
|---|---|---|---|
| AB_CD163 | C0358 | GCTTCTCCTTCCTTA | GHI/61 |
| AB_CCR6 | C0143 | GATCCCTTTGTCACT | G034E3 |
| AB_CD36 | C0407 | TTCTTTGCCTTGCCA | 5-271 |
| AB_PD1 | C0088 | ACAGCGCCGTATTTA | EH12.2H7 |
| AB_FCGR2A | C0142 | GCTTCCGAATTACCG | FUN-2 |
| AB_CD99 | C0845 | ACCCGTCCCTAAGAA | 3B2/TA8 |
| AB_CD3 | C0034 | CTCATTGTAACTCCT | UCHT1 |
| AB_CD16 | C0083 | AAGTTCACTCTTTGC | 3G8 |
| AB_FAS | C0156 | CCAGCTCATTAGAGC | DX2 |
| AB_CD8 | C0046 | GCGCAACTTGATGAT | SK1 |
| AB_SELP | C0218 | CCTTCCGTATCCCTT | AK4 |
| AB_CCR4 | C0071 | AGCTTACCTGCACGA | L291H4 |

Across all 112 pairs with a barcode on both sides: **111 barcode-identical, 1 different, 0
unresolved**. Cross-tab is clean: (IDENTICAL, SAME clone) = 111, (DIFFERENT, DIFFERENT) = 1.
No pair has the same clone with a different barcode, and none the reverse -- the two records
do not disagree anywhere.

**So for the 107 markers x5 actually analysed: 106 share the reagent exactly, 1 does not.**

## 5b. One crosswalk ERROR, not just a clone difference -- and what to do about it

`AB_ITGAM` / `anti-human-CD11b-TotalSeqC` was called `high` on UniProt P11215 / target CD11b.
The target identity is right; the reagents are not the same antibody:

```
Panel A: DNA_ID C0161, barcode GACAAGTGATCTGCA, clone ICRF44  (anti-human CD11b)
Panel B:              barcode TGAAGGCTCATTTGT, clone M1/70     (anti-mouse/human CD11b)
```

Under the crosswalk's own rule that is an error in the crosswalk, and x0 had already flagged
this pair as resting on a shared CD number rather than an exact name match.

NOT acted on yet, deliberately: AB_ITGAM is one of the 107 markers in every frozen x2-x6
result, and dropping it now would silently change the marker set behind results that are
already recorded. The right move is a declared **sensitivity re-run of x5 with AB_ITGAM
excluded**, reported beside the 107-marker number, not a quiet edit. One marker in 107 will
not move a Spearman far, but the statement has to be measured rather than assumed.
(Note separately: x6b's within-cohort arms show AB_ITGAM losing a lot across the state
change, y1 +0.624 -> state +0.395. That is within one cohort, where the reagent is constant,
so it is not a clone effect.)

## 6. Honest limit

Agreement between BioLegend's record of a reagent and a study's record of the same reagent is
two records of one reagent identity, corroborated by identical barcodes. It is not an
independent functional validation that the two lots bind identically. Lot numbers differ
(GSE314416 names Lot B343280; Stephenson names none).

## 7. Files, on the Mac only

`clone_crosswalk.tsv` `018210032ced43933d8a566cbc43cd96d5789425671a61a360478f074d27868f`
`clone_crosswalk_ambiguous12.tsv` `7caa7952f9eecf9c93bd5eceb6b137b8ad1d53f4294dfec1696ee67d6e74efe5`
`fetch_log.txt` `9b14571c6a76a3c00672e03714cd72f5aa853ae3978fd5d26f0ff22b2f01c22b`
`summary.md` `cde156306b58543cf03b602da045b1f486f0a3568fc7b9a04d18b3edd64327ba`
`receipt.json` `f8c483b88b7787d207f8fd40e465c83736f0690da59d79368cbfb2bbb91c5180`
BioFlow clone used: `d6d3cb1914d426c81fd636ab869a664d4405ca34`.

Not transferred into the repo this round: the TSVs are evidence and must arrive byte-exact
against those sha256 values, not by retyping. Transfer them the way `cohort2/PROVENANCE.md`
describes, in small pieces, before anything in a manuscript cites them.
