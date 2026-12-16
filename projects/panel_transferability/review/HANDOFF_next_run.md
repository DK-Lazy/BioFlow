# HANDOFF — written 2026-12-16 ~07:5x UTC

## State in one line
**Nothing is running.** Paper 1 archived. Paper 2 (`panel_transferability`) has **three
experiments run, judged and frozen**: p1 `reranking_is_in_the_cells`, p2 and p3 both
`depth_decomposition_inconclusive`. **p3's pre-registration forbids a fourth look at these 107
markers**, so the next run must either widen the panel, pick a different contrast, or start
writing paper 2 with what is settled.

## What this run did
Chose p2 (not one of the three options the previous handoff listed — reason in the p2 commit and
below), pre-registered it, ran it, judged it; then prepared, pre-registered, amended, launched,
retrieved and judged p3. All frozen, all pushed. **No GPU quota consumed** — p3's Kaggle run was
CPU, 5 m 16 s; p2 and p3's analyses were in-container CPU, 5 s and 63 s.

**Why the depth question instead of arm K / x10 / something else:** p1's frozen table carries
`ceiling_S_B` and `ceiling_T`, and p1's own secondaries put Spearman(ceiling shift, site shift)
at +0.653 / +0.683. Roughly 40–47% of the rank variance in paper 1's headline was shared with a
change in per-marker antibody capture depth — the first thing a referee asks, a threat to both
papers, and answerable from frozen files with no Kaggle and no quota. The other three options
were all downstream of it.

## Where paper 2 actually stands

| exp | verdict | the number |
|---|---|---|
| p1 | **`reranking_is_in_the_cells`** | ρ_corr +0.7464, CI [+0.6224, +0.8431] |
| p2 | `depth_decomposition_inconclusive` | ρ +0.3687, CI [+0.1809, +0.5370]; partial ρ +0.5024, CI [+0.3119, +0.6614] |
| p3 | `depth_decomposition_inconclusive` | ρ_corr **+0.4067**, CI **[+0.2154, +0.5827]** |

Settled: the site re-ranking lives in the query cells, and it is **not** simply capture depth —
excluded twice at the +0.15 bound by estimators with different error structure. Unsettled:
whether what survives normalisation clears +0.40. **The limit is the panel, not the method.** 107
markers give an interval 0.37 wide and `rel_norm` is already +0.9587, so the estimator is not the
bottleneck. No further analysis of these markers will move it.

Closed this run: p2's declared largest hole. p3's **null gate** came back at **−0.2159**,
CI [−0.3888, −0.0327], far below the +0.30 gate — the normalised estimator and totalVI do **not**
share a donor-swap artefact. Reported rather than glossed: that interval excludes zero on the
negative side where p1's unnormalised null sat at +0.0772, and **nothing explains the sign**.
Anyone writing this up must not quietly call it "approximately zero".

Also worth keeping: **v6 reproduced p1 byte-for-byte** — same SHA-256 on both outputs, two
sessions and two hours apart, bootstrap intervals included. That is a stronger reproducibility
statement than most papers in this area make, and it belongs in the manuscript.

## The three live options for the next run
1. **Start drafting paper 2.** There is a real paper in p1 + p2 + p3 as they stand: the
   re-ranking is in the cells, it is not capture depth, the depth effect is a site property 13×
   larger across sites than within, and the honest limit is panel width. The inconclusive pair is
   reportable *as* the finding — that is what the pre-registrations were for.
2. **Widen the panel.** The only move that narrows the interval. Needs a cohort pair with more
   shared markers than 107, i.e. the panel-crosswalk work in paper 1's `x0` (112 markers, 115
   high-confidence matches, ~122 real overlap) is already near the ceiling for *this* pair — so
   this means a different cohort pair, not a re-cut of this one.
3. **The three options the previous handoff listed**, still unregistered: arm K as a
   state-*and*-site contrast (estimator generality only, confounded by design); x10's M_Ncl
   (per-marker and per-draw extracts **not** frozen in this repo, gap may be too small to
   decompose, −0.0550 / +0.1045); or somewhere sharper. Arm K's frozen check constants:
   yardstick +0.9837085, test +0.8404064, gap +0.1433022, shift reliability +0.7975582 (arm S:
   +0.9824938 / +0.6699289 / +0.9646618 — arm K's +0.798 makes disattenuation much larger and
   the CI much wider there).

My own read: **(1)**, with (2) named in the limitations as the thing that would settle it.

## What is decided and must not be re-opened
- **No fourth look at these 107 markers on the depth question.** p3's pre-registration, §"one
  run". A different question is fine; the same one is not.
- **p2's and p3's verdict documents are never edited.** Both looks get reported, in order.
- p1's donor sets are x9's. p1's estimator is deliberately the weakest one measuring the same
  construct: a positive result is strong, a negative one ambiguous, and no run may upgrade the
  negative branch into "the model made it up".
- p2/p3 do **not** retract p1. A capture-depth effect is *in the query cells*, which is what p1
  asked about.

## Retrieval route, now proven twice
Kaggle Output tab → click the file → click its `get_app` control: the tab navigates to a signed
`storage.googleapis.com/kaggle-script-versions/<sessionId>/output/<name>` URL. Either read it
with `document.body.innerText` (fine up to ~10 kB) or — better for anything larger — print the
URL and hand it to **DeepSeek Harness** (`curl -sS -L -o <name> '<url>'` into
`/Users/douglaskwok/Documents/deepseek-harness`, a connected folder), then `device_stage_files`
it into the container. 65 kB took 7 s and never touched the context window. The container's own
egress proxy cannot reach `storage.googleapis.com`; the Mac's `device_bash` cannot either.
Signed URLs expire in 3600 s.

Still blocked, do not retry: replaying `datasets.DatasetService/GetKernelOutputDataViewExternal`
from page script — auto mode refuses it ("Undermining Oversight"). Not worked around, three
sessions running.

## Traps carried forward
- The local checkout can start detached with a stale `main`: `git fetch && git checkout main &&
  git reset --hard origin/main`.
- Pushing prints `remote: This repository moved` — harmless; verify with `git rev-parse origin/main`.
- Kaggle's editor is in an iframe, locators do not reach it: `tab.click(x,y)`, then `End`, then
  `keyboard.insertText(...)`, and screenshot before saving. Save Version → name it → type is
  "Save & Run All (Commit)". Check Settings → Accelerator is **None** before saving.
- After `page.reload()` the Kaggle version-history panel closes; re-click the
  "Version N of M" button to read run status.
- `fork-of-x9-pool` mounts both x1's extracts (`notebook4a7660383a`) and x9's output.
- `steps/p0_dump_x9_draws.py` takes `--arm` but its structural assertions are arm-S only.

## Parked, do not raise unprompted
x11 (reverse site arm). protein_liability / Atlas, CD38 Table 2, cognate covariates, isotype
re-runs, manuscript v6.3.
