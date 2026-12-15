# Handoff — written 2026-12-15 ~11:15 UTC

Every run starts with no context. This is everything.

## Where the project stands

The question: is a surface protein's RNA-readability a property of the **gene** or of the
**cohort**? Cohort 1 is Stephenson E-MTAB-10026. Cohort 2 is GEO **GSE314416** (the dataset the
old notes called "Babdor").

Settled, in order:

| step | what it established | verdict |
|---|---|---|
| x0 | the Stephenson file does carry per-cell ADT | yes, 192 features |
| x1 | ADT block extracted | done |
| x2 | first imputability pass | **rejected — depth leakage**, ρ(r, counts)=+0.791 |
| x3 | RNA-only, leak removed | **arm B accepted**, ρ(r, counts)=+0.191; arm A void |
| **x4** | **does r reproduce across disjoint donors?** | **YES, ρ = 0.9725** |

**x4 is the result that matters and it is in.** Full numbers and caveats:
`review/x4_verdict_20261215.md`. 130 donors split 65/65, 647,366 cells, 107 markers. Two models
trained on disjoint halves of the patient population rank the markers identically (ρ=0.97,
Pearson 0.974, median |Δr| = 0.021). Depth controls stayed clean (0.147 / 0.180), so the
scArches surgery did not reintroduce the x2 leak. Donor-blocking costs only 0.010–0.013 of
median r versus x3's cell-level holdout, which also retroactively validates x3's vector.

**What this buys: the yardstick is 0.97.** A cross-cohort Spearman now means something — it has
to land clearly below 0.97 to be a cohort effect.

Two caveats that belong in the manuscript, not in a drawer: the median r is only ~0.30, so most
markers are *poorly* imputable and what reproduces is the ordering, not high imputability; and
0.97 is a ceiling a second cohort cannot architecturally reach, because a second cohort changes
panel lot and protocol as well as people. This design cannot separate those.

## Cohort 2: inventoried, and it is smaller than anyone thought

Full verdict: `review/cohort2_inventory_verdict_20261215.md`. Evidence files, three of them
sha256-verified byte-exact, in `cohort2/` with `cohort2/PROVENANCE.md`.

The panel side is perfect: 26/26 DB8-DB14 ADT files usable, 140/140 exact panel match in
identical order, **all 107 markers reachable**, 7 isotype controls (not 8 - that was wrong).

The donor side is the problem. **Those 26 files cover 18 distinct donors**, and all 18 also
appear in the empty DB1-DB7 pools, which hold 110 donors between them. They are the same people
re-run. **The empty deposits cost 92 donors, not replicates.** Cohort 2 as deposited is 18 people.

18 is a well-evidenced lower bound, not a census: donor ids were parsed out of free-text
`!Sample_description` "Pool of ..." lines because `characteristics_ch1` has no donor field, and
the same GEO record's extract protocol says 14-16 individuals per pool where those lines name
3-6. Settling it needs the metadata `.rds` or genotype demultiplexing.

## Next, in order

1. **Launch `steps/x4b_donor_count_power.py` on Kaggle GPU. This is the whole next run.**
   It re-measures x4's yardstick inside Stephenson at K=18 and K=35 donors a side, three
   replicates each, everything else pinned to x4 (same markers, same crosswalk, same
   max_epochs, same arm-B RNA-only path). ~12 fits on 90k-180k cells, one T4 session.
   It is written and committed; it has never been run, not even `--dry-run`.

   **Why it comes before x5.** x4's +0.973 was measured at 65 donors a side. It says nothing
   about 18. If the per-marker r-vector at 18 donors is mostly donor-set noise, a low
   cross-cohort correlation would be a sample-size artefact wearing the costume of a cohort
   effect - this project's recurring failure mode, and exactly what the empty ADT files would
   have caused too.

   **Pre-registered reading, fixed before the run:**
   - yardstick at K=18 **high and tight** (>= 0.9, spread < 0.1) -> 18 donors suffice; go to x5.
   - **materially below 0.973, or scattered across replicates** -> 18 donors cannot carry it.
     Then: the 11 GB Zenodo `.rds` holding per-cell counts for the other 92 donors, or a
     fallback cohort. **Not** running x5 anyway with a limitations paragraph.

2. **Then x5, the cross-cohort step** - only if (1) clears. Same estimator: fit the reference on
   Stephenson, scArches-surgery onto GSE314416 with **RNA only**, score cohort-2 cells, correlate
   that r-vector against x4's, compare to the yardstick. x4 already proved this path; its whole
   first failure was discovering that the donor-blocked path and the cross-cohort path must be
   the same path.

3. **Fix the disease-status confound when framing it.** Cohort 2 is all healthy; Stephenson is
   92 COVID + 28 control. The clean comparison is Stephenson *controls* vs GSE314416 healthy,
   with Stephenson COVID vs Stephenson control as the within-cohort disease contrast. x4 read out
   the Stephenson split; use it.

4. **Still undone: the x4 seed replicate at K=65.** x4b measures split-to-split spread at 18 and
   35, not at 65, where the headline 0.973 lives. `x4_donor_split_reproducibility.py --seed`
   already exists (default 0).

Why 1 was not launched this round: the Kaggle notebook editor sits in an iframe that Playwright
locators cannot enter, so launching needs screenshot-and-blind-click editing. I spent the round
on the inventory that was blocking the decision, and on writing x4b once the inventory changed
what the next question was.

## Environment facts — tested, do not re-litigate

- DeepSeek Harness has public internet: Ensembl, NCBI, EBI, CELLxGENE, HuggingFace, Kaggle,
  GitHub all reachable. **UniProt returns 403.**
- The cloud container and the Mac's Linux VM (`device_bash`) reach **none** of those — the egress
  proxy refuses in milliseconds. External data comes only via DeepSeek Harness or Kaggle.
- **`deepseek_run`/`deepseek_check` with `wait_seconds` > ~55 times out at the bridge** and the
  job_id is lost while the process keeps running. Never exceed 50. Poll instead.
- Kaggle is signed in; drive it with the built-in browser `browser_repl`. **The notebook editor
  lives in an iframe that locators cannot enter** — use `tab.screenshot()` + `tab.click(x,y)` +
  `keyboard.insertText`. Each such snapshot costs a lot of context; budget for it. Never hand-type
  a long script: put it in BioFlow and `git clone` it to /tmp inside the notebook.
- Do not use or store a Kaggle API token. The user goes through the browser deliberately.
- The private RNA_Research repo is not accessible. Stop trying.
- Kaggle GPU: ~30 h/week, barely touched (x3 2400 s + x4 2174 s). Do not invent work to spend it,
  but do not economise on a run that answers something.

## Paused — do not touch unless asked

`protein_liability` (the Atlas paper), the CD38 Table 2 wording, cognate covariates, the exposure
ledger, isotype reruns, manuscript v6.3. The user has not raised these.

## Repo

BioFlow (public): https://github.com/DK-Lazy/BioFlow
