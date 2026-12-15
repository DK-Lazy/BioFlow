"""x5c: does dropping AB_ITGAM move the x5 result?

AB_ITGAM is the single marker out of the 107 that x5 scored whose antibody differs between
the two cohorts (ICRF44 vs M1/70, different ADT barcode) -- see
review/clone_confounder_resolved_20261215.md. By the crosswalk's own rule it is a matching
error, not merely a clone difference, so x5 must be reported with and without it.

No model is refitted. This reads the frozen per-marker extract of the x5 v2 output JSON and
recomputes the two Spearman correlations over 106 instead of 107 markers.

The reading rule was fixed in review/x5c_itgam_sensitivity_prereg.md BEFORE this ran.

Transcription guard: the 107-marker values recomputed here must match the values the x5 run
itself wrote into its JSON controls block to 1e-6, or the extract is wrong and nothing is
reported.
"""
import sys
import numpy as np
from scipy.stats import spearmanr

TSV = "results/x5_per_marker_107.tsv"
# values as written by the x5 run itself, into x5_cross_cohort.json["controls"]
JSON_YARD_107 = 0.9528105958188837
JSON_HEAD_107 = 0.7472325084739121
DROP = "AB_ITGAM"

rows = []
for line in open(TSV):
    if not line.strip() or line.startswith("#"):
        continue
    f = line.split("\t")
    rows.append((f[0], float(f[1]), float(f[2]), float(f[3])))
assert len(rows) == 107, len(rows)

def stats(rs):
    y1 = np.array([r[1] for r in rs]); y2 = np.array([r[2] for r in rs])
    cr = np.array([r[3] for r in rs])
    yard = float(spearmanr(y1, y2).statistic)
    head = float(spearmanr(y1, cr).statistic)
    return yard, head, yard - head

y107, h107, g107 = stats(rows)
print(f"n=107  yardstick={y107:.10f}  headline={h107:.10f}  gap={g107:.10f}")
if abs(y107 - JSON_YARD_107) > 1e-6 or abs(h107 - JSON_HEAD_107) > 1e-6:
    print(f"TRANSCRIPTION GUARD FAILED: json said {JSON_YARD_107} / {JSON_HEAD_107}")
    sys.exit(2)
print("transcription guard OK (matches the x5 run's own controls block)")

kept = [r for r in rows if r[0] != DROP]
assert len(kept) == 106, len(kept)
y106, h106, g106 = stats(kept)
print(f"n=106  yardstick={y106:.10f}  headline={h106:.10f}  gap={g106:.10f}  (dropped {DROP})")

d_head = abs(h106 - h107); d_gap = abs(g106 - g107)
print(f"d_headline={d_head:.6f}  d_gap={d_gap:.6f}")

if g106 <= 0.15:
    verdict = "sign_flip"
elif d_head <= 0.02 and d_gap <= 0.02:
    verdict = "immaterial"
else:
    verdict = "material"
print("PREREGISTERED VERDICT:", verdict)
