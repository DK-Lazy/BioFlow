"""Execute plan tasks and write receipts.

A task's `run` is a command template. Substituted fields: {out} (this task's output folder), {project}, {run}
(the run's root folder), {python} (the interpreter running BioFlow), {dep:<step>} (an upstream step's output
folder) and {param:<name>} (a protocol parameter, see resolve_params). Every task writes receipt.json with the
digests of its declared inputs and outputs, the parameters, the versions of the packages it declares, wall time
and the acceptance checks. A task whose dependency has no passing receipt is refused.

With resume=True a task whose receipt already passed for the same step definition, parameters and input
digests, and whose outputs still hash to the recorded values, is reused instead of re-run. That is how a run
that failed part-way is completed without redoing verified work."""
import json, os, re, subprocess, sys, time
from importlib import metadata
from pathlib import Path
from . import exposure
from .protocol import sha256_file


class ParamError(ValueError):
    pass


def resolve_params(proto, given=None):
    """Values come from --param name=value first, then from the environment variable the protocol names."""
    given = dict(given or {})
    out = {}
    for name, spec in (proto.get("params") or {}).items():
        if name in given:
            out[name] = given.pop(name)
        elif spec.get("env") and os.environ.get(spec["env"]):
            out[name] = os.environ[spec["env"]]
        elif "default" in spec:
            out[name] = spec["default"]
        else:
            raise ParamError(f"parameter '{name}' is not set: pass --param {name}=... "
                             f"or set {spec.get('env', '(no env var declared)')}. {spec.get('help', '')}")
    if given:
        raise ParamError(f"unknown parameter(s): {', '.join(given)}")
    return out


def _fill(template, params, project_dir=None, out_root=None, outdir=None, task_ids=()):
    s = str(template)
    for k, v in params.items():
        s = s.replace("{param:%s}" % k, str(v))
    if project_dir is not None:
        s = s.replace("{project}", str(project_dir))
    if out_root is not None:
        s = s.replace("{run}", str(out_root))
        for d in task_ids:
            s = s.replace("{dep:%s}" % d, str(Path(out_root) / d))
    if outdir is not None:
        s = s.replace("{out}", str(outdir))
    return s.replace("{python}", sys.executable)


def _versions(packages):
    v = {}
    for p in packages or []:
        try:
            v[p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            v[p] = None
    return v


def _check(accept, outdir):
    """Acceptance criteria: {"file": name} exists and is non-empty;
    {"json": file, "path": [...], "op": ">=|<=|==|abs<=|close", "value": x[, "tol": t]}."""
    results = []
    for a in accept:
        ok, seen = False, None
        try:
            if "json" in a:
                v = json.loads((outdir / a["json"]).read_text())
                for k in a["path"]:
                    v = v[k]
                seen = v
                op, ref = a["op"], a["value"]
                ok = {">=": lambda: v >= ref, "<=": lambda: v <= ref, "==": lambda: v == ref,
                      "abs<=": lambda: abs(v) <= ref, "close": lambda: abs(v - ref) <= a.get("tol", 1e-9)}[op]()
            elif "file" in a:
                p = outdir / a["file"]
                ok, seen = p.exists() and p.stat().st_size > 0, p.stat().st_size if p.exists() else None
        except Exception as e:  # a failing check is a result, not a crash
            seen = f"error: {e!r}"
        results.append(dict(criterion=a, observed=seen, passed=bool(ok)))
    return results


def _inputs(t, params, project_dir):
    res = {}
    for name, spec in (t.get("inputs") or {}).items():
        p = Path(_fill(spec, params, project_dir))
        res[name] = dict(path=str(p), sha256=sha256_file(p) if p.is_file() else None)
    return res


def _upstream(t, out_root):
    """Output digests of every direct dependency, as their receipts record them now."""
    up = {}
    for d in t["requires"]:
        r = Path(out_root) / d / "receipt.json"
        up[d] = json.loads(r.read_text()).get("outputs_sha256") if r.exists() else None
    return up


def _reusable(rec, t, params, inputs, outdir, upstream, env=None, protocol_sha=None):
    if rec and env is not None and rec.get("env") != dict(env or {}):
        return False
    if rec and protocol_sha is not None and rec.get("protocol_sha256") != protocol_sha:
        return False
    if rec and rec.get("upstream_outputs", {}) != upstream:
        return False
    if not rec or rec.get("status") not in ("passed", "reused"):
        return False
    if rec.get("step_sha256") != t["step_sha256"] or rec.get("params") != params:
        return False
    if {k: v["sha256"] for k, v in (rec.get("inputs") or {}).items()} != {k: v["sha256"] for k, v in inputs.items()}:
        return False
    for o, h in (rec.get("outputs_sha256") or {}).items():
        q = outdir / o
        if h is None or not q.is_file() or sha256_file(q) != h:
            return False
    return True


def run_plan(plan, project_dir, out_root, only=None, dry=False, env=None, params=None, resume=False,
             exposure_ledger=None):
    """Execute the plan's tasks in order.

    `exposure_ledger` is the path to the study's exposure ledger. When a task declares `scores_on`, the ledger
    is consulted BEFORE the task runs and the task is refused if any of its slices has already been read; when
    a task declares `reads_outcomes_of`, its slices are marked exposed once it passes. Without a ledger path
    those declarations are recorded in the receipt but enforce nothing, so a study that declares slices should
    always pass one."""
    out_root = Path(out_root).resolve(); out_root.mkdir(parents=True, exist_ok=True)
    project_dir = Path(project_dir).resolve(); params = dict(params or {})
    (out_root / "plan.json").write_text(json.dumps(plan, indent=1))
    ids = [x["id"] for x in plan["tasks"]]
    summary = []
    for t in plan["tasks"]:
        if only and t["id"] not in only:
            continue
        outdir = out_root / t["id"]
        for d in t["requires"]:
            r = out_root / d / "receipt.json"
            if not r.exists() or json.loads(r.read_text())["status"] not in ("passed", "reused"):
                summary.append(dict(id=t["id"], status="blocked", reason=f"dependency '{d}' has no passing receipt"))
                break
        else:
            if t["kind"] == "review" or not t.get("run"):
                summary.append(dict(id=t["id"], status="awaiting_input",
                                    reason="no run command (manual review or remote execution)"))
                continue
            if t.get("scores_on") and exposure_ledger:
                prior = json.loads((outdir / "receipt.json").read_text()) if (outdir / "receipt.json").exists() else None
                already = bool(prior and prior.get("status") in ("passed", "reused")
                               and prior.get("slices", {}).get("scores_on") == t["scores_on"])
                if not already:
                    try:
                        exposure.check_scorable(exposure_ledger, t["scores_on"], step=t["id"])
                    except exposure.ExposureError as e:
                        summary.append(dict(id=t["id"], status="refused", reason=str(e)))
                        continue
            cmd = _fill(t["run"], params, project_dir, out_root, outdir, ids)
            if "{param:" in cmd:
                raise ParamError(f"{t['id']}: unresolved parameter in command: {cmd}")
            if dry:
                summary.append(dict(id=t["id"], status="dry", cmd=cmd)); continue
            inputs = _inputs(t, params, project_dir)
            missing = [k for k, v in inputs.items() if v["sha256"] is None]
            prior = json.loads((outdir / "receipt.json").read_text()) if (outdir / "receipt.json").exists() else None
            upstream = _upstream(t, out_root)
            if resume and _reusable(prior, t, params, inputs, outdir, upstream, env=env,
                                    protocol_sha=plan["protocol_sha256"]):
                summary.append(dict(id=t["id"], status="reused", reason=f"verified receipt from {prior['finished']}"))
                continue
            outdir.mkdir(parents=True, exist_ok=True)
            for o in t["outputs"]:  # never let a stale output pass for a fresh one
                if (outdir / o).is_file():
                    (outdir / o).unlink()
            if t.get("scores_on") and exposure_ledger:
                # The step is about to read these outcomes. Mark them exposed BEFORE running, because a step
                # that reads and then fails has still been looked at: leaving the slice sealed would let a
                # deliberately failing score be used to peek at confirmation data for free.
                exposure.record(exposure_ledger, t["scores_on"], "exposed", run_id=out_root.name,
                                step=t["id"], reason="score step started and read these outcomes")
            t0 = time.time()
            if missing:
                p = subprocess.CompletedProcess(cmd, 2, "", "missing declared inputs: " + ", ".join(
                    f"{k} -> {inputs[k]['path']}" for k in missing))
            else:
                pkg_root = str(Path(__file__).resolve().parent.parent)  # lets steps call `{python} -m bioflow`
                penv = {**os.environ, **(env or {})}
                penv["PYTHONPATH"] = os.pathsep.join(x for x in [pkg_root, penv.get("PYTHONPATH", "")] if x)
                p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=str(outdir), env=penv)
            (outdir / "stdout.log").write_text(p.stdout[-200000:]); (outdir / "stderr.log").write_text(p.stderr[-200000:])
            checks = _check(t["accept"], outdir) if p.returncode == 0 else []
            status = "passed" if p.returncode == 0 and all(c["passed"] for c in checks) else "failed"
            outs = {o: (sha256_file(outdir / o) if (outdir / o).is_file() else None) for o in t["outputs"]}
            if status == "passed" and not all(outs.values()):
                status = "failed"
            reason = None
            if status == "failed":
                tail = (p.stderr or "").strip().splitlines()[-1:] or [""]
                reason = ("missing inputs" if missing else f"exit {p.returncode}: {tail[0][:300]}") if p.returncode \
                    else "acceptance: " + "; ".join(f"{c['criterion']} observed {c['observed']}" for c in checks if not c["passed"]) \
                    or "declared output missing"
            rec = dict(schema="bioflow-receipt/2", task=t["id"], kind=t["kind"], status=status, reason=reason,
                       returncode=p.returncode, wall_seconds=round(time.time() - t0, 2), command=cmd,
                       step_sha256=t["step_sha256"], protocol_sha256=plan["protocol_sha256"],
                       plan_sha256=plan.get("plan_sha256"), params=params, inputs=inputs, upstream_outputs=upstream,
                       env=dict(env or {}),
                       outputs_sha256=outs, checks=checks, python=sys.version.split()[0],
                       tool_versions=_versions(t.get("packages")), executed="local",
                       finished=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
            if t["kind"] == "freeze" and status == "passed":
                rec["freeze_digest"] = outs
            rec["slices"] = dict(reads_outcomes_of=t.get("reads_outcomes_of", []),
                                 scores_on=t.get("scores_on", []), ledger=str(exposure_ledger or ""))
            if status == "passed" and exposure_ledger:
                if t.get("reads_outcomes_of"):
                    exposure.record(exposure_ledger, t["reads_outcomes_of"], "exposed", run_id=out_root.name,
                                    step=t["id"], reason="step read these outcomes")
                if t.get("scores_on"):
                    exposure.record(exposure_ledger, t["scores_on"], "scored", run_id=out_root.name,
                                    step=t["id"], reason="confirmatory score taken on these slices")
            (outdir / "receipt.json").write_text(json.dumps(rec, indent=1))
            summary.append(dict(id=t["id"], status=status, wall_seconds=rec["wall_seconds"], reason=reason,
                                failed_checks=[c for c in checks if not c["passed"]]))
    (out_root / "run_summary.json").write_text(json.dumps(summary, indent=1))
    return summary
