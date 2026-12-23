# Submission preparation — `panel_transferability` (paper 2)

Opened 2026-12-23, against `manuscript/draft_v0.9.md`. This is the third item of the standing
handoff and the only one that is not a referee loop. Items marked **USER** cannot be decided by an
acting session.

---

## 0. STATUS AFTER THE USER'S 2026-12-23 ANSWER — read this before acting on anything below

The user was asked the three questions below and answered: **submission is not imminent**
("我们还没有那么快发表论文"), a **provisional citation of the companion study is acceptable in the
working draft for now**, and the remaining two questions were delegated to the acting session's
judgment. What follows from that:

- **§1 (companion study) is DEFERRED, not resolved.** `references.bib` entry 22,
  `@unpublished{CompanionMS2026}`, was added as an explicitly flagged placeholder with an
  **unfilled author field**, and `draft_v0.9.md` now carries the key at its first mention in the
  abstract and in §1.1, plus a statement in §PROVENANCE and §REFERENCES that it is not a citable
  reference. The draft is now internally consistent; **it is still not submittable**, and route
  (i)/(ii)/(iii) below is still the user's to pick when submission approaches. **No future run may
  treat the placeholder as a resolved citation.**
- **§2 (journal target) — no pick, no formatting.** With submission not imminent, committing to a
  target buys nothing and formatting is the one task that is cheap only once. The working
  assumption recorded for planning purposes is **Genome Biology Short Report** (reasoning below);
  it is an assumption, **not a decision**, and no formatting work has been or should be done
  against it.
- **§3 (author list and statements) — still outstanding and still USER-only.** Nothing was
  invented. The placeholder author field exists precisely so that this cannot be forgotten.
- **p4 — the acting session took reading (A)** under the delegation: do not re-run, §5.9 stays
  qualitative, and the transcript question re-opens only under a new pre-registration **p5** if it
  ever matters. Reasoning in the handoff; the decisive point is that Kaggle's container image is
  unpinned, so a re-execution that diverged in the last digits would produce a second observation
  of a deliberately single-look question — unrecoverably — in exchange for artifacts the paper
  does not cite. **If the user wants §5.9 quantitative, the route is p5, not a p4 re-run.** This
  reading is reversible: nothing was run, nothing was written to `results/p4_*`.

Because submission is not imminent, the critical path at the end of this file is **not** the next
run's priority; the ninth referee pass is (see the handoff).

---

## 1. The blocking dependency: the companion study is not citable

The abstract's second sentence is the paper's premise:

> "A companion study of one CITE-seq cohort (Stephenson et al., E-MTAB-10026) showed that swapping
> only the **collection site** … opens a gap of +0.313 against a within-site donor-swap null of …"

That companion study is **this project's own paper 1**, `projects/cross_cohort_liability/`,
archived at `draft_v0.4.md`, **not submitted and not preprinted**. As things stand paper 2 cannot
be submitted at all: its opening premise resolves to a manuscript no referee can read, and
"the companion study" is not a citation. `manuscript/references.bib` has 22 entries, every one
resolved by DOI against OpenAlex on 2026-12-16 — and no entry for paper 1, correctly, because
there is nothing to cite.

Three routes, in increasing order of delay:

- **(i) Preprint paper 1 first (bioRxiv/arXiv), cite it by DOI.** Paper 2 then stands on a
  citable public premise within days and needs no structural change. Paper 1 is frozen at v0.4 and
  has had its own referee passes; preprinting it is not a new research commitment. **This is the
  recommendation.** It also converts the companion-study problem from a writing problem into a
  one-time administrative act.
- **(ii) Co-submit as a pair** to the same journal, citing paper 1 as "companion manuscript,
  submitted". Common in this field and defensible, but it couples paper 2's fate to paper 1's and
  doubles the review surface in one round.
- **(iii) Make paper 2 self-contained** — import paper 1's site-swap result into §2.1 with its own
  provenance, so paper 2 cites nothing unpublished. This is the most work (a new results
  subsection, new figure, new provenance rows), and it duplicates paper 1's headline, which weakens
  paper 1 at the moment it is submitted. Not recommended.

**USER decision required.** Everything else in this file assumes (i) or (ii).

## 2. Journal target — assessment, not a pick

What the paper is: a single-cohort, single-site-pair, 107-marker result that a transfer gap in
RNA→protein imputation lives in the query cells rather than in antibody capture depth, with the
strong depth hypothesis excluded and the remainder explicitly **not** resolved; three pre-registered
looks reported in order, two returning `inconclusive`; byte-identical reproduction; eight
adversarial passes with every withdrawal on record.

Honest read on fit:

| target | case for | case against |
|---|---|---|
| **Genome Biology** (Short Report / Method) | published the closest benchmark (`Li2025`, 10.1186/s13059-025-03514-9) and `Weber2019`'s benchmarking guidelines; a limiting result about what a benchmark metric measures is in scope; tolerant of an honest negative | expects more than one cohort for a general claim |
| **Bioinformatics** (Original Paper) | right length, right register for a methodological caution; no novelty bar on the biology | lower visibility; reviewers may ask why not a tool |
| **Nature Methods** (Brief Communication) | `LiuC2025` and `Luecken2021` are the venue's own; the "what does transfer actually measure" framing is a Nat-Methods-shaped question | **a reach as it stands.** One site pair, K = 10, an interval 0.37 wide, and the headline remainder unquantified. Expect desk rejection or a demand for a second cohort |
| **eLife** (Tools and Resources) | assessment model suits a paper whose honest verdict is "excluded, not resolved"; public reviews reward the pre-registration discipline | the assessment vocabulary ("useful"/"incomplete") will land on the panel-width limit |

**Recommended: Genome Biology Short Report, with Bioinformatics as the fallback.** The reasoning is
§5.2: the panel is the binding constraint and the paper says so; a venue that publishes benchmarks
will read that as calibration, and a venue that publishes headline methods will read it as
insufficiency. **USER confirms the target** before any formatting work begins — formatting is
cheap only once.

The thing reviewers will hit first, at any of the four, is **one cohort / one site pair** (§5.1).
It is unanswerable without new data and the paper does not pretend otherwise. Worth deciding in
advance how the cover letter addresses it rather than discovering it in a first round.

## 3. Author list, affiliations, funding, competing interests — **USER**

Cannot be inferred and will not be guessed. Needed: author order, affiliations, ORCIDs,
corresponding author, funding statement, competing-interests statement. Also whether the AI
contribution is to be disclosed and in what form — most of the four targets now require a statement,
and this project's provenance record makes a precise one easy to write.

## 4. Data and code availability — already satisfied, needs wording

- Data: `Stephenson2021`, ArrayExpress **E-MTAB-10026**, public. One sentence.
- Code: `projects/panel_transferability/steps/` in the public BioFlow repository, with
  `results/` carrying the frozen extracts, hashes and byte counts (§2.9). A **release tag and
  archival DOI (Zenodo)** at submission is the only missing piece; the repository is public and the
  commit ids are already in the PROVENANCE table.

## 5. Formatting work, once §2 is fixed

Held deliberately until the target is confirmed. In order: reference style conversion from the
current BibTeX set; figure export at the target's DPI and format (five PNGs exist, produced by
`manuscript/figures/make_figures.py`); section numbering to house style (the §x.y scheme is this
project's own and most targets will renumber); abstract to the target's word limit — the current abstract runs to
**~1,041 words** (counted on `draft_v0.9.md`), against roughly 350 for Genome Biology, 250 for
Bioinformatics, 200 for eLife and a 3-sentence Brief Communication abstract for Nature Methods, so
this is a **3× to 15× cut, not a trim**, and the structured-abstract requirement differs between
them. The abstract currently carries the full statistical record; most of it belongs in §2; methods expansion (§4 is condensed by design and says so, and will
need the full scripts folded in or an explicit pointer the target accepts); limitations §5 has
eleven numbered items and no target will take it at that length in the main text — it is a
supplement.

## 6. What is NOT blocking submission

- **p4 / §5.9.** The transcript-side ceiling question is qualitative in the paper and reports no
  number. Whichever way the user decides p4 (A or B in the handoff), the manuscript as it stands is
  internally consistent and submittable. p4 is not on this critical path.
- **The referee loop.** Eight passes; round 8's four MAJOR findings were one real provenance error
  in §2.9 and three defects in the self-audit apparatus, which v0.9 removed from the manuscript.
  The loop is now finding apparatus defects, not science defects. Round nine should be aimed at
  §§1–5 as a journal referee would read them — argument, sufficiency, what a reader is asked to
  accept — not at the changelog, which no longer exists in the manuscript.

---

## Critical path

1. **USER:** companion-study route (i / ii / iii) — blocks everything.
2. **USER:** journal target — blocks all formatting.
3. **USER:** author list and statements.
4. Then: Zenodo release + DOI, formatting to house style, abstract cut, §5 to supplement, cover
   letter with the one-cohort limitation addressed head-on.
