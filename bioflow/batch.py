"""Scheduling flow, mirroring ChemFlow 2's `research inventory -> assemble -> compile -> batch plan -> submit ->
status -> fetch`.

inventory : expand every step into cells (Cartesian product of its `axes`), with stable cell ids.
assemble  : check declared inputs exist, record their sha256 in an intake; list what is missing.
plan      : pack remote cells into runs for the execution profile (accelerator, parallel GPU slots, max hours).
submit    : reserve the run's GPU-hours in the ledger and write a submission record (the launch itself is manual
            or browser-driven on Kaggle; the record holds the runner script and its digest).
record    : attach the platform's run id / URL to a submission.
fetch     : register fetched outputs: digests, acceptance checks, receipt per step; settles the ledger."""
import itertools, json, time
from pathlib import Path
from . import budget, protocol, runner


def inventory(proto):
    cells = []
    for s in proto["steps"]:
        axes = s.get("axes") or {}
        keys = sorted(axes)
        for combo in itertools.product(*[axes[k] for k in keys]) if keys else [()]:
            cid = s["id"] + "".join(f"/{k}={v}" for k, v in zip(keys, combo))
            cells.append(dict(cell=cid, step=s["id"], kind=s["kind"], axes=dict(zip(keys, combo)),
                              where="remote" if s.get("remote") else ("review" if s["kind"] == "review" else "local")))
    return cells


def assemble(proto, project_dir, env=None):
    env = env or {}
    intake, missing = {"protocol_sha256": proto["_sha256"], "inputs": {}}, []
    for s in proto["steps"]:
        for name, spec in (s.get("inputs") or {}).items():
            p = Path(str(spec).replace("{project}", str(project_dir)))
            for k, v in env.items():
                p = Path(str(p).replace("$" + k, v))
            if p.is_file():
                intake["inputs"][f"{s['id']}:{name}"] = dict(path=str(p), sha256=protocol.sha256_file(p))
            else:
                missing.append(f"{s['id']}:{name} -> {p}")
    return intake, missing


def plan(proto, compiled, profile):
    """Group remote steps by their declared runner. One run per runner script; a run's hours are the sum of its
    steps' gpu_hours divided by the parallel GPU slots it declares, and must fit max_hours_per_run."""
    by = {s["id"]: s for s in proto["steps"]}
    runs = {}
    for t in compiled["tasks"]:
        s = by[t["id"]]
        if not s.get("remote"):
            continue
        key = s["remote"]
        r = runs.setdefault(key, dict(runner=key, task_ids=[], accelerator="none", gpu_hours=0.0, slots=1))
        r["task_ids"].append(t["id"]); r["gpu_hours"] += t["gpu_hours"]
        if t["gpu"] and t["gpu_hours"] > 0:
            r["accelerator"] = profile.get("accelerator", "GPU T4 x2"); r["slots"] = max(r["slots"], int(s.get("gpu_slots", 1)))
    out = []
    for i, r in enumerate(runs.values()):
        wall = r["gpu_hours"] / r["slots"] if r["slots"] else r["gpu_hours"]
        r.update(id=f"run{i + 1}", max_hours=round(wall * float(profile.get("safety_factor", 1.5)), 2),
                 charged_gpu_hours=round(wall * float(profile.get("safety_factor", 1.5)), 2) if r["accelerator"] != "none" else 0.0)
        if r["max_hours"] > float(profile.get("max_hours_per_run", 12)):
            raise protocol.ProtocolError(f"{r['id']} needs {r['max_hours']} h, above the per-run limit; split its steps")
        out.append(r)
    return out


def submit(run, project_dir, sub_dir, ledger, policy, step_sha=None):
    sub_dir = Path(sub_dir); sub_dir.mkdir(parents=True, exist_ok=True)
    script = Path(project_dir) / run["runner"]
    if not script.is_file():
        raise FileNotFoundError(f"runner script not found: {script}")
    run_id = f"{run['id']}-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}"
    if run["charged_gpu_hours"] > 0:
        budget.reserve(ledger, run_id, run["task_ids"], run["charged_gpu_hours"], policy)
    rec = dict(schema="bioflow-submission/1", run_id=run_id, **run, runner_sha256=protocol.sha256_file(script), status="submitted",
               step_sha256=step_sha or {})
    (sub_dir / f"{run_id}.json").write_text(json.dumps(rec, indent=1))
    return rec


def record(sub_dir, run_id, **fields):
    p = Path(sub_dir) / f"{run_id}.json"; rec = json.loads(p.read_text()); rec.update(fields); p.write_text(json.dumps(rec, indent=1)); return rec


PLATFORM_STATES = {"queued", "running", "complete", "error", "cancelled"}


def status(sub_dir, run_id, state, wall_seconds=None, source="", note=""):
    """Record what the platform reports for a run (read from the Kaggle run page or the Kaggle CLI). Each report
    is appended to the submission's history; the latest one is its current platform state."""
    if state not in PLATFORM_STATES:
        raise ValueError(f"state must be one of {sorted(PLATFORM_STATES)}")
    p = Path(sub_dir) / f"{run_id}.json"; rec = json.loads(p.read_text())
    entry = dict(state=state, wall_seconds=wall_seconds, source=source, note=note,
                 recorded=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    rec.setdefault("platform_history", []).append(entry)
    rec["platform_state"] = state
    if state in ("cancelled", "error") and rec.get("status") == "submitted":
        rec["status"] = "ended_on_platform"  # nothing to fetch; plan a rerun from the protocol
        rec.setdefault("rerun_tasks", list(rec["task_ids"]))
    if wall_seconds is not None:
        rec["platform_wall_seconds"] = wall_seconds
    p.write_text(json.dumps(rec, indent=1))
    return rec


def _stage(fetched, staging):
    """fetched may be a folder or a .zip downloaded from the platform. Returns (folder, archive digest)."""
    fetched = Path(fetched)
    if fetched.is_file() and fetched.suffix == ".zip":
        import zipfile
        staging = Path(staging); staging.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(fetched) as z:
            bad = z.testzip()
            if bad:
                raise ValueError(f"corrupt archive member: {bad}")
            for n in z.namelist():
                if n.startswith("/") or ".." in Path(n).parts:
                    raise ValueError(f"unsafe path in archive: {n}")
            z.extractall(staging)
        return staging, dict(path=str(fetched), sha256=protocol.sha256_file(fetched), bytes=fetched.stat().st_size)
    return fetched, None


def _find_dir(root, name, outputs):
    cands = [d for d in [root / name, *root.rglob(name)] if d.is_dir()]
    cands.sort(key=lambda d: -sum((d / o).is_file() for o in outputs))
    return cands[0] if cands else None


def fetch(compiled, sub_dir, run_id, fetched, out_root, ledger=None, measured_gpu_hours=None, evidence=""):
    """Register a platform run's outputs. For each step of the run, its declared outputs are looked up in a folder
    named after the step's `remote_dir` (or its id) anywhere in the fetched tree, copied to out_root/<step>,
    hashed and checked. Steps that pass keep their receipts; failed steps are listed for `rerun`. The GPU ledger
    is settled with the platform's reported wall time when a status record has it (basis "measured"), otherwise
    with --gpu-hours (basis "estimate")."""
    sub_dir = Path(sub_dir); rec = json.loads((sub_dir / f"{run_id}.json").read_text())
    out_root = Path(out_root); out_root.mkdir(parents=True, exist_ok=True)
    root, archive = _stage(fetched, out_root / "_fetched" / run_id)
    manifest = {str(f.relative_to(root)): dict(bytes=f.stat().st_size, sha256=protocol.sha256_file(f))
                for f in sorted(root.rglob("*")) if f.is_file()}
    (out_root / f"fetch_manifest_{run_id}.json").write_text(json.dumps(dict(run_id=run_id, archive=archive, files=manifest), indent=1))
    tasks = {t["id"]: t for t in compiled["tasks"]}; results = []
    for tid in rec["task_ids"]:
        t = tasks[tid]; src = _find_dir(root, t.get("remote_dir") or tid, t["outputs"])
        dst = out_root / tid; dst.mkdir(parents=True, exist_ok=True)
        outs, extra = {}, {}
        for o in t["outputs"]:
            if (dst / o).is_file():
                (dst / o).unlink()
            if src is not None and (src / o).is_file():
                (dst / o).write_bytes((src / o).read_bytes()); outs[o] = protocol.sha256_file(dst / o)
            else:
                outs[o] = None
        if src is not None:
            extra = {str(f.relative_to(root)): manifest[str(f.relative_to(root))]["sha256"]
                     for f in sorted(src.iterdir()) if f.is_file() and f.name not in t["outputs"]}
        checks = runner._check(t["accept"], dst)
        missing = [o for o, h in outs.items() if h is None]
        status = "passed" if not missing and all(c["passed"] for c in checks) else "failed"
        reason = None if status == "passed" else (
            f"missing outputs: {', '.join(missing)}" if missing else
            "acceptance: " + "; ".join(f"{c['criterion']} observed {c['observed']}" for c in checks if not c["passed"]))
        r = dict(schema="bioflow-receipt/2", task=tid, kind=t["kind"], status=status, reason=reason, executed="remote",
                 run_id=run_id, platform_run=rec.get("platform_run"), platform_state=rec.get("platform_state"),
                 source_dir=str(src.relative_to(root)) if src is not None else None, archive=archive,
                 outputs_sha256=outs, remote_evidence=extra, checks=checks,
                 wall_seconds=rec.get("platform_wall_seconds"), step_sha256=t["step_sha256"],
                 protocol_sha256=compiled["protocol_sha256"], submitted_step_sha256=rec.get("step_sha256", {}).get(tid),
                 finished=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        (dst / "receipt.json").write_text(json.dumps(r, indent=1)); results.append(dict(id=tid, status=status, reason=reason))
    settlement = None
    if ledger and rec.get("charged_gpu_hours", 0) > 0:
        led = budget._load(ledger)
        entry = next((e for e in led["entries"] if e["run_id"] == run_id), None)
        if entry is not None and "settled_hours" not in entry:
            if rec.get("platform_wall_seconds"):
                hours, basis = round(rec["platform_wall_seconds"] / 3600, 4), "measured"
            elif measured_gpu_hours:
                hours, basis = measured_gpu_hours, "estimate"
            else:
                hours, basis = None, None
            if hours:
                budget.settle(ledger, run_id, hours, evidence, basis=basis); settlement = dict(hours=hours, basis=basis)
    failed = [r["id"] for r in results if r["status"] != "passed"]
    record(sub_dir, run_id, status="fetched" if not failed else "partially_fetched", results=results,
           rerun_tasks=failed, archive=archive, settlement=settlement)
    return results


def rerun(proto, compiled, sub_dir, run_id, profile):
    """Plan a follow-up run with only the steps that did not pass in run_id; verified steps are left alone."""
    rec = json.loads((Path(sub_dir) / f"{run_id}.json").read_text())
    todo = rec.get("rerun_tasks")
    if todo is None:
        raise ValueError(f"{run_id} has not been fetched yet")
    if not todo:
        return []
    sub = dict(compiled, tasks=[t for t in compiled["tasks"] if t["id"] in todo])
    runs = plan(proto, sub, profile)
    for r in runs:
        r["rerun_of"] = run_id
    return runs
