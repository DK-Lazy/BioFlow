# Cohort 2 (GSE314416) inventory — provenance

Produced on the DeepSeek Harness, job `job-9e16cf49`, 2026-12-15, in
`~/DeepSeek-Harness-Tasks/cohort2_build/`. The Harness is the only machine in this setup that
can reach GEO; the cloud container and the Mac's Linux VM cannot.

Transferred here by value as a base64 tar.gz and verified by sha256 after extraction:

| file | sha256 | verified |
|---|---|---|
| `donors.tsv` | `5de1c30ba70229500faa684596019209fa2004c80b7c626b83b0e1ab52a5dabb` | yes, byte-exact |
| `adt_inventory.tsv` | `40069bd16a9f031a029b1eb0672c1ebcd31a73689015dbc00a57d808ac80902d` | yes, byte-exact |
| `feature_check.md` | `d0c022f47fc888f99bce88afa0866030f022a701e0b9087ca92e2ab8a531768d` | yes, byte-exact |
| `summary.md` | `8958f4b9f601d27a6378f808367968fa4d1df1f30f3b6c3202f051a0dec45750` | **NO — not transferred** |

`summary.md` did not come across: the base64 blob was truncated at the end of the bridge's
response, so the archive unpacked three of four members. It was **not** reconstructed by hand,
because a hand-retyped file cannot be checked against that sha256 and an unverifiable copy
sitting next to three verified ones is worse than an absent one. Its substance is reproduced,
with attribution, in `../review/cohort2_inventory_verdict_20261215.md`. The original is on the
Mac at `~/DeepSeek-Harness-Tasks/cohort2_build/summary.md`; re-transfer it in smaller pieces if
it is wanted here.

Also still only on the Mac, under the same folder: `samples.tsv` (all 108 GSMs),
`raw/GSE314416_family.soft`, `raw/filelist.txt`, `raw/head_sizes.tsv`,
`raw/adt_download_log.tsv`, the 26 downloaded ADT `.h5` files (22 MiB), and
`raw/feature_analysis.json`. That folder is not backed up.

## What is NOT in these files

Donor identity comes from parsing the free-text `!Sample_description` "Pool of ..." lines, not
from a structured field — `characteristics_ch1` carries only `tissue`, `batch` and
`library type`. The same GEO record's extract protocol says 14–16 individuals per pool while the
pool lines name 3–6, so the 18-donor count is a well-evidenced lower bound, not a verified
census. See the verdict document.
