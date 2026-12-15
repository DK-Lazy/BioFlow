"""Derive cognate_genes.txt from the crosswalk's evidence column.

The gene symbols are parsed out of `cd_antigen_evidence`, which holds strings the EBI
Proteins API returned ("P22897 (MRC1) cdAntigenName=CD206"). Nothing here supplies a
CD-number/gene mapping of its own: if a symbol is in the output, a retrieved record put it
there. Ambiguous markers contribute every gene their accessions resolved to, because which
one is the cognate transcript is a measurement-step decision.
"""

from __future__ import annotations

import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HEADER = """\
# cognate gene symbols of the matched markers, parsed from the cd_antigen_evidence column of
# our_panel_to_file.tsv. Every symbol came out of a retrieved UniProt record, not out of a
# remembered CD-number mapping. Ambiguous markers contribute every gene their accessions
# resolved to (CD3 -> CD3D, CD3E, CD3G).
"""


def main() -> int:
    src = os.path.join(HERE, "our_panel_to_file.tsv")
    rows = list(csv.DictReader(open(src), delimiter="\t"))
    matched = [r for r in rows if r["file_name"].strip()]
    genes: set[str] = set()
    for r in matched:
        genes.update(re.findall(r"\(([A-Za-z0-9\-]+)\)", r["cd_antigen_evidence"]))
    out = os.path.join(HERE, "cognate_genes.txt")
    with open(out, "w") as fh:
        fh.write(HEADER + "\n".join(sorted(genes)) + "\n")
    print(f"{len(rows)} rows, {len(matched)} matched, {len(genes)} gene symbols -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
