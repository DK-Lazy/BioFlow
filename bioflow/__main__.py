import argparse, json, os, shutil, sys
from pathlib import Path
from . import __version__, protocol, budget, runner, toolchain, registry, batch, claims, exposure

ROOT = Path(__file__).resolve().parent.parent


def _default_projects():
    if os.environ.get("BIOFLOW_PROJECTS"):
        return os.environ["BIOFLOW_PROJECTS"]
    if Path("projects").is_dir():
        return "projects"
    return str(ROOT / "projects")


def _ledger_elsewhere_note(led, name, default_state="runs/state"):
    """Say where the exposure ledger was written when that is not where it will be read from.

    `bioflow run` derives the ledger path from --out (<out>/../state/), while `bioflow exposure` and
    `bioflow ledger` read --state, default runs/state. Those agree only while --out sits directly under
    runs/. Anywhere else the gate the runner enforced and the ledger a reader reports are two different
    files, and nothing said so. This does not move the ledger -- where it should durably live is an open
    question -- it only refuses to let the divergence pass in silence. Returns None when they agree.
    """
    written = Path(led).parent
    read_from = Path(default_state)
    try:
        same = written.resolve() == read_from.resolve()
    except OSError:
        same = str(written) == str(read_from)
    if same:
        return None
    return (f"exposure: the ledger for this run is {led}, not {read_from / ('exposure_' + name + '.json')}. "
            f"`bioflow exposure {name}` and `bioflow ledger` read --state (default {default_state}), so they "
            f"will not see this one unless you pass --state {written}.")


def _params(pairs):
    out = {}
    for kv in pairs or []:
        if "=" not in kv:
            sys.exit(f"--param expects name=value, got '{kv}'")
        k, v = kv.split("=", 1); out[k] = v
    return out


def _proj(name, projects_dir):
    p = Path(projects_dir) / name
    if not (p / "protocol.json").exists():
        sys.exit(f"no project '{name}' under {projects_dir} (expected {p}/protocol.json)")
    return p


def main(argv=None):
    ap = argparse.ArgumentParser(prog="bioflow", description="Protocol-driven computational biology workflow")
    ap.add_argument("--version", action="version", version=__version__)
    ap.add_argument("--projects-dir", default=None, help="default: $BIOFLOW_PROJECTS, ./projects, or the checkout's projects/")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("projects")
    sub.add_parser("tools")
    s = sub.add_parser("init"); s.add_argument("name"); s.add_argument("--from", dest="src", default=None)
    for c in ("validate", "plan"):
        s = sub.add_parser(c); s.add_argument("name"); s.add_argument("--through")
    s = sub.add_parser("run"); s.add_argument("name"); s.add_argument("--out", required=True)
    s.add_argument("--through"); s.add_argument("--only", nargs="*"); s.add_argument("--dry", action="store_true")
    s.add_argument("--param", action="append", metavar="NAME=VALUE"); s.add_argument("--resume", action="store_true",
                   help="reuse steps whose passing receipt still matches (same step, params, inputs and outputs)")
    s = sub.add_parser("inventory"); s.add_argument("name")
    s = sub.add_parser("batch"); s.add_argument("action", choices=["plan", "submit", "record", "status", "fetch", "rerun", "show"]); s.add_argument("name")
    s.add_argument("--platform-state", choices=sorted(batch.PLATFORM_STATES)); s.add_argument("--wall-seconds", type=float)
    s.add_argument("--source", default=""); s.add_argument("--note", default="")
    s.add_argument("--steps", nargs="*"); s.add_argument("--state", default="runs/state"); s.add_argument("--run-id")
    s.add_argument("--platform-run"); s.add_argument("--fetched"); s.add_argument("--out"); s.add_argument("--gpu-hours", type=float)
    s.add_argument("--evidence", default="")
    s = sub.add_parser("status"); s.add_argument("out")
    s = sub.add_parser("budget"); s.add_argument("name")
    s = sub.add_parser("ledger"); s.add_argument("--state", default="runs/state")
    s = sub.add_parser("claims", help="check that every number a document asserts still matches its artifacts")
    s.add_argument("name"); s.add_argument("--file", default="claims/claims.json")
    s.add_argument("--root", help="folder the claims file's paths resolve against (default: the project dir)")
    s.add_argument("--json", help="write the report here as well")
    s = sub.add_parser("exposure", help="which data slices have been read, and which can still carry a score")
    s.add_argument("name"); s.add_argument("--state", default="runs/state")
    s.add_argument("--declare", nargs="*", help="register slices as sealed")
    s.add_argument("--note", default="")
    s = sub.add_parser("toolchain"); s.add_argument("action", choices=["smoke", "kaggle"]); s.add_argument("names", nargs="*")
    s.add_argument("--json")
    a = ap.parse_args(argv)
    a.projects_dir = a.projects_dir or _default_projects()

    if a.cmd == "projects":
        for p in sorted(Path(a.projects_dir).glob("*/protocol.json")):
            print(p.parent.name, "-", json.loads(p.read_text()).get("name", ""))
    elif a.cmd == "tools":
        for n, t in sorted(registry.TOOLS.items()):
            print(f"{n:14s} {'GPU' if t['gpu'] else 'CPU'}  {t['role']}  [{t['ref']}]")
    elif a.cmd == "init":
        dst = Path(a.projects_dir) / a.name
        if dst.exists():
            sys.exit(f"refusing to overwrite {dst}")
        src = Path(a.projects_dir) / a.src if a.src else ROOT / "templates" / "starter"
        shutil.copytree(src, dst); print("created", dst)
    elif a.cmd == "inventory":
        proto = protocol.load(_proj(a.name, a.projects_dir) / "protocol.json")
        for c in batch.inventory(proto):
            print(f"{c['cell']:40s} {c['kind']:8s} {c['where']}")
    elif a.cmd == "batch":
        pdir = _proj(a.name, a.projects_dir); proto = protocol.load(pdir / "protocol.json")
        compiled = protocol.compile_plan(proto)
        if a.steps:
            compiled = dict(compiled, tasks=[t for t in compiled["tasks"] if t["id"] in a.steps])
        state = Path(a.state); ledger = state / "gpu_ledger.json"; state.mkdir(parents=True, exist_ok=True)
        prof = dict(proto.get("execution_profile", {}))
        subs = state / "submissions"
        if a.action in ("plan", "submit"):
            runs = batch.plan(proto, compiled, prof)
            if a.action == "plan":
                print(json.dumps(runs, indent=1))
            else:
                shas = {t["id"]: t["step_sha256"] for t in compiled["tasks"]}
                for r in runs:
                    rec = batch.submit(r, pdir, subs, ledger, proto["budget"], step_sha={i: shas[i] for i in r["task_ids"]})
                    print("submitted", rec["run_id"], rec["accelerator"], f"reserved {rec['charged_gpu_hours']} GPU-h", rec["runner"])
        elif a.action == "record":
            print(json.dumps(batch.record(subs, a.run_id, platform_run=a.platform_run), indent=1))
        elif a.action == "status":
            if a.platform_state:
                rec = batch.status(subs, a.run_id, a.platform_state, a.wall_seconds, a.source, a.note)
            else:
                rec = json.loads((subs / f"{a.run_id}.json").read_text())
            print(f"{rec['run_id']}  local={rec['status']}  platform={rec.get('platform_state', 'unknown')}  "
                  f"wall={rec.get('platform_wall_seconds')}s  run={rec.get('platform_run')}")
        elif a.action == "show":
            for f in sorted(subs.glob("*.json")):
                r = json.loads(f.read_text())
                print(f"{r['run_id']:28s} {r['status']:18s} {r.get('platform_state', '-'):9s} {','.join(r['task_ids'])}")
        elif a.action == "rerun":
            runs = batch.rerun(proto, compiled, subs, a.run_id, prof)
            print(json.dumps(runs, indent=1) if runs else f"{a.run_id}: nothing to rerun, every step passed")
        else:
            for r in batch.fetch(compiled, subs, a.run_id, a.fetched, a.out, ledger, a.gpu_hours, a.evidence):
                print(f"{r['id']:28s} {r['status']:8s} {r['reason'] or ''}")
            rec = json.loads((subs / f"{a.run_id}.json").read_text())
            if rec.get("settlement"):
                print(f"ledger settled: {rec['settlement']['hours']} GPU-h ({rec['settlement']['basis']})")
    elif a.cmd in ("validate", "plan", "run", "budget"):
        pdir = _proj(a.name, a.projects_dir)
        proto = protocol.load(pdir / "protocol.json")
        errs = protocol.validate(proto)
        if a.cmd == "validate":
            print("\n".join("ERROR " + e for e in errs) if errs else f"OK  {proto['name']}  sha256 {proto['_sha256'][:16]}")
            return 1 if errs else 0
        try:
            plan = protocol.compile_plan(proto, getattr(a, "through", None))
        except protocol.ProtocolError as e:
            sys.exit(str(e))
        if a.cmd == "plan":
            print(json.dumps(plan, indent=1))
        elif a.cmd == "budget":
            q = budget.quote(plan, proto["budget"])
            for i, h in q["rows"]:
                print(f"{i:28s} {h:6.1f} GPU-h")
            print(f"{'TOTAL':28s} {q['need']:6.1f} of {q['cap']:.1f} GPU-h  ({'fits' if q['fits'] else 'OVER'})")
        else:
            try:
                params = runner.resolve_params(proto, _params(a.param))
            except runner.ParamError as e:
                sys.exit(str(e))
            led = Path(a.out).parent / "state" / f"exposure_{a.name}.json"
            if (proto.get("slices") or {}):
                note = _ledger_elsewhere_note(led, a.name)
                if note:
                    print(note, file=sys.stderr)
                sealed_by_assumption = exposure.declare(led, list(proto["slices"]),
                                                        note="declared by the protocol")
                if sealed_by_assumption:
                    # The protocol names its slices but cannot say which have already been read, so this
                    # registers them all as sealed. That is an assumption, not a finding: a slice whose
                    # outcomes someone has already looked at is development data, and sealing it here would
                    # let it carry a confirmatory score it is not entitled to. Say so where it is seen.
                    print(f"exposure: registered as SEALED by assumption, because the protocol does not "
                          f"record which slices have been read: {', '.join(sealed_by_assumption)}. "
                          f"If any of these has already had its outcomes read, record it as exposed before "
                          f"any score step runs.", file=sys.stderr)
            summ = runner.run_plan(plan, pdir, a.out, only=a.only, dry=a.dry, params=params, resume=a.resume,
                                   exposure_ledger=led if (proto.get("slices") or {}) else None)
            for r in summ:
                print(f"{r['id']:28s} {r['status']:15s} {r.get('reason', r.get('cmd', ''))}")
            return 0 if all(r["status"] in ("passed", "reused", "awaiting_input", "dry") for r in summ) else 1
    elif a.cmd == "status":
        for r in sorted(Path(a.out).glob("*/receipt.json")):
            j = json.loads(r.read_text())
            w = j.get("wall_seconds"); w = f"{w:8.1f}s" if isinstance(w, (int, float)) else "       -"
            print(f"{j['task']:28s} {j['status']:8s} {j.get('executed', 'local'):6s} {w}  {j['finished']}  {j.get('reason') or ''}")
    elif a.cmd == "claims":
        pdir = Path(a.projects_dir) / a.name
        try:
            spec = claims.load(pdir / a.file)
            rep = claims.check(spec, root=a.root or pdir)
        except claims.ClaimsError as e:
            sys.exit(f"claims: {e}")
        print(claims.format_report(rep))
        if a.json:
            Path(a.json).write_text(json.dumps(rep, indent=1))
        return 0 if rep["ok"] else 1
    elif a.cmd == "exposure":
        led = Path(a.state) / f"exposure_{a.name}.json"
        if a.declare:
            added = exposure.declare(led, a.declare, note=a.note)
            print("declared:", ", ".join(added) if added else "(all already present)")
        try:
            rep = exposure.report(led)
        except exposure.ExposureError as e:
            sys.exit(f"exposure: {e}")
        for r in rep["rows"]:
            print(f"{r['slice']:18s} {r['state']:8s} {r['since']:22s} {r['by']:24s} {r['reason']}")
        print(f"\nsealed {len(rep['sealed'])} · exposed {len(rep['exposed'])} · scored {len(rep['scored'])}")
        if rep["sealed"]:
            tail = ", ".join(rep["sealed"])
        elif rep["rows"]:
            tail = "(nothing — every slice has been read)"
        else:
            # An empty ledger is not a state of the data; it means nothing has been declared yet. Reporting
            # it as "every slice has been read" reads as a finding about the data and is not one.
            tail = ("(no slices are declared yet, so this ledger is not protecting anything — "
                    "declare them before a score step runs)")
        print("A confirmatory score can still be taken on: " + tail)
    elif a.cmd == "ledger":
        rep = budget.report(Path(a.state) / "gpu_ledger.json")
        for r in rep["rows"]:
            print(f"{r['run_id']:28s} {r['state']:8s} reserved {r['reserved']:5.2f}  settled {r['settled'] if r['settled'] is not None else '-'}")
        print(f"measured {rep['measured']} GPU-h · estimated {rep['estimate']} GPU-h · open reservations {rep['open']} GPU-h")
    elif a.cmd == "toolchain":
        if a.action == "kaggle":
            print(toolchain.emit_kaggle(a.names or sorted(registry.TOOLS)), end="")
        else:
            rows = toolchain.smoke(a.names or None)
            for r in rows:
                print(f"{'PASS' if r['ok'] else ('SKIP' if r['ok'] is None else 'FAIL')}  {r['tool']:13s} {r['seconds']:6.1f}s  {r['output'] or r['error']}")
            if a.json:
                Path(a.json).write_text(json.dumps(rows, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
