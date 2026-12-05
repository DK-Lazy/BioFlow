"""GPU-hour ledger. Kaggle gives a weekly GPU quota; every submitted run reserves its declared upper bound and is
settled to the measured wall time afterwards. Entries are never deleted (same rule as ChemFlow's budget ledger)."""
import json, time
from pathlib import Path


def _load(p):
    p = Path(p)
    return json.loads(p.read_text()) if p.exists() else {"schema": "bioflow-gpu-ledger/1", "entries": []}


def quote(plan, policy):
    cap = float(policy["gpu_hours_per_week"]) * float(policy.get("weeks", 1))
    rows = [(t["id"], t["gpu_hours"]) for t in plan["tasks"] if t["gpu_hours"] > 0]
    need = sum(h for _, h in rows)
    return dict(rows=rows, need=need, cap=cap, headroom=cap - need, fits=need <= cap)


def reserve(ledger_path, run_id, task_ids, gpu_hours, policy):
    led = _load(ledger_path)
    if any(e["run_id"] == run_id for e in led["entries"]):
        raise ValueError(f"run '{run_id}' already in ledger")
    used = sum(e.get("settled_hours", e["reserved_hours"]) for e in led["entries"])
    cap = float(policy["gpu_hours_per_week"]) * float(policy.get("weeks", 1))
    if used + gpu_hours > cap:
        raise ValueError(f"reservation refused: {used:g} h committed + {gpu_hours:g} h requested > {cap:g} h cap")
    led["entries"].append(dict(run_id=run_id, tasks=task_ids, reserved_hours=gpu_hours,
                               reserved_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())))
    Path(ledger_path).write_text(json.dumps(led, indent=1))
    return led


def settle(ledger_path, run_id, measured_hours, evidence, basis="measured"):
    led = _load(ledger_path)
    for e in led["entries"]:
        if e["run_id"] == run_id:
            if "settled_hours" in e:
                raise ValueError("already settled")
            if not (0 < measured_hours <= e["reserved_hours"] * 1.0 + 1e-9):
                raise ValueError("settled hours must be positive and not exceed the reservation")
            if basis not in ("measured", "estimate"):
                raise ValueError("basis must be 'measured' or 'estimate'")
            e.update(settled_hours=measured_hours, settle_basis=basis, evidence=evidence, original_reserved_hours=e["reserved_hours"],
                     settled_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
            Path(ledger_path).write_text(json.dumps(led, indent=1))
            return led
    raise ValueError(f"run '{run_id}' not found")


def report(ledger_path):
    """Totals by state: settled on measured platform time, settled on an estimate, and still open."""
    led = _load(ledger_path); rows = []
    for e in led["entries"]:
        state = ("open" if "settled_hours" not in e else e.get("settle_basis", "measured"))
        rows.append(dict(run_id=e["run_id"], state=state, reserved=e["reserved_hours"], settled=e.get("settled_hours"),
                         evidence=e.get("evidence", "")))
    tot = lambda st: round(sum((r["settled"] if r["settled"] is not None else r["reserved"]) for r in rows if r["state"] == st), 4)
    return dict(rows=rows, measured=tot("measured"), estimate=tot("estimate"), open=tot("open"))
