"""Claim gate: every number the manuscript asserts must still match the artifacts it came from.

This step is what stops a draft from drifting. It reads the claims file, re-derives each number from the frozen
tables, and checks that the words carrying it are still in the document exactly once. A number that is edited
without its artifact, or an artifact that moves without its number, fails here rather than in review."""
import argparse, json, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from bioflow import claims

ap = argparse.ArgumentParser()
ap.add_argument("--claims", required=True); ap.add_argument("--repo", required=True)
ap.add_argument("--document", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

# the claims file resolves its paths against one root; stage the document beside the artifacts so the same
# claims file works whether the manuscript lives in the repository or beside the draft
spec = claims.load(a.claims)
root = out / "root"
(root / Path(spec["document"]).parent).mkdir(parents=True, exist_ok=True)
doc = Path(a.document)
if not doc.is_file():
    raise SystemExit(f"document not found: {doc}")
shutil.copy2(doc, root / spec["document"])
for name, rel in (spec.get("artifacts") or {}).items():
    src = Path(a.repo) / rel
    if not src.is_file():
        raise SystemExit(f"artifact '{name}' not found in the repository: {src}")
    (root / rel).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, root / rel)
shutil.copy2(Path(a.claims).parent / spec["recipes"], root / spec["recipes"])

rep = claims.check(spec, root=root)
(out / "claims_report.json").write_text(json.dumps(rep, indent=1))
(out / "claims_report.txt").write_text(claims.format_report(rep))
print(claims.format_report(rep))
if not rep["ok"]:
    raise SystemExit(f"{len(rep['failures'])} claim(s) no longer match their artifacts: "
                     f"{', '.join(rep['failures'])}")
