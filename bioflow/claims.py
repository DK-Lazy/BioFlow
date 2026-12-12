"""Claim binding: every number a write-up asserts is tied to the artifact that produces it.

The failure this prevents is specific and was real. A manuscript carried three leave-one-marker-out gains. One
matched the frozen artifacts; the other two had been carried over from an earlier draft and never recomputed.
Nothing in the pipeline could notice, because the numbers lived in prose and the artifacts lived in files, and
the only thing joining them was someone's memory.

A claim binds three things:

  quote    the exact words in the document, which must appear there exactly once
  value    the number those words assert
  recipe   a named function in the project's recipe module that recomputes it from artifacts

Both halves are checked. If the artifact moves, the recomputation stops matching `value`. If the prose is
edited, the quote stops being found. Either way the gate fails, and it fails with the drifted number named.

A claims file is JSON:

    {"schema": "bioflow-claims/1",
     "document": "manuscript/draft.md",
     "recipes": "claims_recipes.py",
     "artifacts": {"pairs": "results/confirmation_pair_losses.tsv"},
     "claims": [{"id": "panel_gain", "quote": "a gain of 0.390", "value": 0.390, "tol": 0.002,
                 "recipe": "panel_gain", "args": {"markers": ["cd27", "cd28", "cd62l"]}}]}

The recipe module is plain Python. Each recipe takes (artifacts, **args) and returns a number; `artifacts` maps
the names above to resolved absolute paths. Recipes recompute from the artifacts — a recipe that returns a
literal passes the gate while checking nothing, so keep them derivations.
"""
import importlib.util, json, math, re
from pathlib import Path

SCHEMA = "bioflow-claims/1"


class ClaimsError(ValueError):
    pass


def load(path):
    path = Path(path).resolve()
    spec = json.loads(path.read_text())
    if spec.get("schema") != SCHEMA:
        raise ClaimsError(f"{path}: schema must be '{SCHEMA}'")
    for k in ("document", "recipes", "claims"):
        if k not in spec:
            raise ClaimsError(f"{path}: missing '{k}'")
    if not spec["claims"]:
        raise ClaimsError(f"{path}: no claims. An empty claims file would pass the gate while checking "
                          f"nothing, which is worse than having no gate at all.")
    for c in spec["claims"]:
        if "value" not in c:
            raise ClaimsError(f"{path}: claim '{c.get('id', '(unnamed)')}' asserts no 'value', so there is "
                              f"nothing for the recipe to be compared against.")
        if not c.get("quote"):
            raise ClaimsError(f"{path}: claim '{c.get('id', '(unnamed)')}' has no 'quote', so it is not "
                              f"bound to any words in the document.")
    spec["_dir"] = path.parent
    return spec


def _recipes(spec, root):
    p = (root / spec["recipes"]).resolve()
    if not p.is_file():
        raise ClaimsError(f"recipe module not found: {p}")
    mod_spec = importlib.util.spec_from_file_location("bioflow_claim_recipes", p)
    mod = importlib.util.module_from_spec(mod_spec)
    mod_spec.loader.exec_module(mod)
    return mod


def _occurrences(text, quote):
    return len(re.findall(re.escape(quote), text))


def check(spec, root=None, strict_quotes=True):
    """Check every claim. Returns a report; `ok` is True only when nothing drifted."""
    root = Path(root or spec["_dir"]).resolve()
    doc_path = (root / spec["document"]).resolve()
    if not doc_path.is_file():
        raise ClaimsError(f"document not found: {doc_path}")
    text = doc_path.read_text()
    artifacts = {k: (root / v).resolve() for k, v in (spec.get("artifacts") or {}).items()}
    for name, p in artifacts.items():
        if not p.exists():
            raise ClaimsError(f"artifact '{name}' not found: {p}")
    mod = _recipes(spec, root)

    results, seen = [], set()
    for c in spec["claims"]:
        cid = c.get("id") or "(unnamed)"
        if cid in seen:
            raise ClaimsError(f"duplicate claim id '{cid}'")
        seen.add(cid)
        r = dict(id=cid, quote=c.get("quote"), claimed=c.get("value"), tol=float(c.get("tol", 0.0005)))

        n = _occurrences(text, c["quote"]) if c.get("quote") else None
        r["occurrences"] = n
        r["quote_ok"] = (n == 1) if strict_quotes else (n is None or n >= 1)

        fn = getattr(mod, c["recipe"], None)
        if fn is None:
            raise ClaimsError(f"claim '{cid}': recipe '{c['recipe']}' is not in {spec['recipes']}")
        try:
            got = fn(artifacts, **(c.get("args") or {}))
        except Exception as e:                       # a broken recipe is a failed claim, not a crashed run
            r.update(recomputed=None, value_ok=False, error=f"{type(e).__name__}: {e}")
            results.append(r)
            continue
        r["recomputed"] = got
        num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
        if num(c.get("value")) and num(got):
            r["delta"] = float(got) - float(c["value"])
            r["value_ok"] = math.isfinite(r["delta"]) and abs(r["delta"]) <= r["tol"]
        else:
            r["value_ok"] = got == c.get("value")
        results.append(r)

    failed = [r for r in results if not (r["quote_ok"] and r["value_ok"])]
    return dict(schema="bioflow-claims-report/1", document=str(doc_path), claims=len(results),
                passed=len(results) - len(failed), ok=not failed, results=results,
                failures=[r["id"] for r in failed])


def format_report(rep):
    out = [f"{'claim':24s} {'in text':>8s} {'asserted':>10s} {'recomputed':>12s}  verdict"]
    for r in rep["results"]:
        got = r.get("recomputed")
        shown = f"{got:.4f}" if isinstance(got, float) else ("-" if got is None else str(got))
        claimed = r["claimed"]
        claimed = f"{claimed:.4f}" if isinstance(claimed, float) else str(claimed)
        if not r["quote_ok"]:
            verdict = f"QUOTE NOT FOUND" if not r["occurrences"] else f"QUOTE APPEARS {r['occurrences']}x"
        elif not r["value_ok"]:
            verdict = f"DRIFTED by {r['delta']:+.4f}" if "delta" in r else f"FAILED: {r.get('error', '')}"
        else:
            verdict = "ok"
        out.append(f"{r['id']:24s} {str(r['occurrences']):>8s} {claimed:>10s} {shown:>12s}  {verdict}")
    out.append("")
    out.append(f"{rep['passed']}/{rep['claims']} claims bound to their artifacts")
    for r in rep["results"]:
        if not (r["quote_ok"] and r["value_ok"]):
            out.append(f"  {r['id']}: \"{r['quote']}\"")
    return "\n".join(out)
