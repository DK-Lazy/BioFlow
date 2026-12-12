"""The exposure ledger: which data has been looked at, and what that costs.

A confirmatory result is only confirmatory if the hypothesis was fixed before anyone saw the outcomes it is
scored on. That discipline is easy to state and easy to lose: a slice gets explored in one session, a few weeks
pass, and a later run scores on it without anyone remembering. The ledger makes the loss explicit and the
refusal automatic.

A *slice* is a named, scorable part of the data: a cell lineage, a cohort, a visit. Each has a state:

  sealed    nobody has read its outcomes; it can still carry a confirmatory score
  exposed   its outcomes have been read, so it is development data from now on
  scored    it has carried a confirmatory score; that score is spent and cannot be repeated

Steps declare what they touch. A compute step says `reads_outcomes_of`; a score step says `scores_on`. The
runner refuses a score step whose slices are not all sealed, and marks them scored when it passes. The ledger
is a file in the run state, so the refusal survives the session that created it.

This is the rule that made the Target B confirmation worth something. A new study inherits it by declaring its
slices, not by remembering to be careful.
"""
import json, time
from pathlib import Path

STATES = ("sealed", "exposed", "scored")


class ExposureError(RuntimeError):
    pass


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _load(path):
    p = Path(path)
    if not p.exists():
        return dict(schema="bioflow-exposure/1", slices={})
    return json.loads(p.read_text())


def _save(path, led):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(led, indent=1))
    return led


def declare(path, names, note=""):
    """Register slices as sealed. Re-declaring a slice that already exists never resets its state."""
    led = _load(path)
    added = []
    for n in names:
        if n not in led["slices"]:
            led["slices"][n] = dict(state="sealed", note=note, declared=_now(), history=[])
            added.append(n)
    _save(path, led)
    return added


def state(path, name):
    led = _load(path)
    if name not in led["slices"]:
        raise ExposureError(
            f"slice '{name}' is not declared. Declare every scorable slice up front "
            f"(`bioflow exposure <project> --declare {name}`), so that a slice cannot be scored on "
            f"without the ledger having seen it.")
    return led["slices"][name]["state"]


def record(path, names, new_state, run_id="", step="", reason=""):
    """Move slices to a new state and keep what caused the move."""
    if new_state not in STATES:
        raise ExposureError(f"state must be one of {STATES}")
    led = _load(path)
    for n in names:
        if n not in led["slices"]:
            raise ExposureError(f"slice '{n}' is not declared")
        s = led["slices"][n]
        s["history"].append(dict(from_state=s["state"], to=new_state, run_id=run_id, step=step,
                                 reason=reason, at=_now()))
        s["state"] = new_state
        if new_state == "exposed":
            s.setdefault("first_exposed", _now())
    return _save(path, led)


def check_scorable(path, names, step=""):
    """Raise unless every named slice is still sealed. This is the gate, not a warning."""
    bad = []
    for n in names:
        st = state(path, n)
        if st != "sealed":
            bad.append((n, st))
    if bad:
        detail = "; ".join(f"'{n}' is {st}" for n, st in bad)
        raise ExposureError(
            f"{step or 'score step'} cannot run: {detail}. A slice that has been read is development data, and "
            f"a slice that has been scored is spent. Score on a sealed slice, or state plainly in the write-up "
            f"that this result is exploratory.")


def report(path):
    led = _load(path)
    rows = []
    for n, s in sorted(led["slices"].items()):
        last = s["history"][-1] if s["history"] else None
        rows.append(dict(slice=n, state=s["state"], note=s.get("note", ""),
                         since=(last or {}).get("at", s.get("declared", "")),
                         by=f"{(last or {}).get('run_id', '')} {(last or {}).get('step', '')}".strip(),
                         reason=(last or {}).get("reason", "")))
    return dict(sealed=[r["slice"] for r in rows if r["state"] == "sealed"],
                exposed=[r["slice"] for r in rows if r["state"] == "exposed"],
                scored=[r["slice"] for r in rows if r["state"] == "scored"], rows=rows)
