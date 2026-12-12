"""Protocol loading, validation and compilation.

A protocol is one JSON file. It registers the hypothesis, the frozen decision rule, the steps (each bound to a
registered tool), their dependencies, resources and acceptance criteria. `compile` turns it into a plan: a
topologically ordered task list with content hashes, grouped into execution stages. Scoring steps can only be
compiled behind a freeze gate, so confirmation data cannot be read before predictions are locked."""
import hashlib, json
from pathlib import Path
from . import registry

KINDS = {"prepare", "compute", "freeze", "score", "review", "report", "claims"}
REQUIRED = ["schema_version", "name", "hypothesis", "steps", "budget"]


class ProtocolError(ValueError):
    pass


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(path):
    path = Path(path)
    raw = path.read_bytes()
    try:
        proto = json.loads(raw)
    except json.JSONDecodeError as e:
        raise ProtocolError(f"{path}: not valid JSON ({e})")
    proto["_sha256"] = sha256_bytes(raw)
    proto["_dir"] = str(path.parent)
    return proto


def topo_order(steps):
    by = {s["id"]: s for s in steps}
    order, state = [], {}

    def visit(i, trail):
        if state.get(i) == 2:
            return
        if state.get(i) == 1:
            raise ProtocolError("dependency cycle: " + " -> ".join(trail + [i]))
        state[i] = 1
        for d in by[i].get("requires", []):
            visit(d, trail + [i])
        state[i] = 2
        order.append(i)

    for s in steps:
        visit(s["id"], [])
    return order


def ancestors(by, i, seen=None):
    seen = set() if seen is None else seen
    for d in by[i].get("requires", []):
        if d not in seen:
            seen.add(d)
            ancestors(by, d, seen)
    return seen


def validate(proto):
    """Return a list of problems (empty = valid)."""
    errs = []
    for k in REQUIRED:
        if k not in proto:
            errs.append(f"missing top-level field '{k}'")
    if errs:
        return errs
    hyp = proto["hypothesis"]
    for k in ("statement", "primary_metric", "decision_rule"):
        if not hyp.get(k):
            errs.append(f"hypothesis.{k} is required (the claim must be fixed before any scoring)")
    steps = proto["steps"]
    ids = [s.get("id") for s in steps]
    if len(set(ids)) != len(ids) or None in ids:
        errs.append("step ids must be present and unique")
        return errs
    by = {s["id"]: s for s in steps}
    for s in steps:
        if s.get("kind") not in KINDS:
            errs.append(f"{s['id']}: kind must be one of {sorted(KINDS)}")
        for d in s.get("requires", []):
            if d not in by:
                errs.append(f"{s['id']}: requires unknown step '{d}'")
        for t in s.get("tools", []):
            if t not in registry.TOOLS:
                errs.append(f"{s['id']}: tool '{t}' is not in the registry")
        res = s.get("resources", {})
        if any(registry.TOOLS.get(t, {}).get("gpu") for t in s.get("tools", [])) and s.get("kind") == "compute" \
                and "gpu_hours" not in res:
            errs.append(f"{s['id']}: uses a GPU tool, so resources.gpu_hours must be declared")
        if s.get("kind") in ("compute", "score") and not s.get("accept"):
            errs.append(f"{s['id']}: compute/score steps need at least one acceptance criterion in 'accept'")
        if s.get("kind") != "review" and not s.get("outputs"):
            errs.append(f"{s['id']}: declare 'outputs'")
    if errs:
        return errs
    try:
        topo_order(steps)
    except ProtocolError as e:
        return [str(e)]
    import re as _re
    for s in steps:
        for ref in _re.findall(r"\{dep:([^}]+)\}", s.get("run") or ""):
            if ref not in ancestors(by, s["id"]):
                errs.append(f"{s['id']}: run references {{dep:{ref}}}, which is not upstream of this step")
    declared = set((proto.get("params") or {}).keys())
    for s in steps:
        text = json.dumps([s.get("run") or "", s.get("inputs") or {}])
        for ref in _re.findall(r"\{param:([^}]+)\}", text):
            if ref not in declared:
                errs.append(f"{s['id']}: uses {{param:{ref}}}, which is not declared under 'params'")
    declared_slices = set(proto.get("slices") or {})
    for s in steps:
        named = list(s.get("reads_outcomes_of") or []) + list(s.get("scores_on") or [])
        for sl in named:
            if sl not in declared_slices:
                errs.append(f"{s['id']}: names slice '{sl}', which is not declared under top-level 'slices'")
        if s.get("scores_on") and s.get("kind") != "score":
            errs.append(f"{s['id']}: only a score step may declare 'scores_on'")
        if s.get("kind") == "score" and declared_slices and not s.get("scores_on"):
            errs.append(f"{s['id']}: this protocol declares slices, so a score step must say which it "
                        f"'scores_on'; the exposure ledger cannot protect a slice it is not told about")
    # a slice cannot be read for exploration and then scored on in the same protocol: the ledger would
    # refuse it at run time, so refuse it at compile time where the author can still fix it
    read_here = {sl for s in steps for sl in (s.get("reads_outcomes_of") or [])}
    for s in steps:
        for sl in (s.get("scores_on") or []):
            if sl in read_here:
                errs.append(f"{s['id']}: scores on '{sl}', which another step in this protocol reads the "
                            f"outcomes of; that slice is development data")
    # lock-then-score: every score step must sit behind a freeze step, and nothing that touches
    # confirmation outcomes may run upstream of that freeze
    for s in steps:
        if s["kind"] == "score":
            anc = ancestors(by, s["id"])
            if not any(by[a]["kind"] == "freeze" for a in anc):
                errs.append(f"{s['id']}: score step has no freeze step upstream (lock-then-score violated)")
        if s["kind"] == "freeze":
            scored_below = {sl for d in steps if d["kind"] == "score" and s["id"] in ancestors(by, d["id"])
                            for sl in (d.get("scores_on") or [])}
            for a in ancestors(by, s["id"]) | {s["id"]}:
                if by[a].get("reads_confirmation_outcome"):
                    errs.append(f"{a}: reads confirmation outcomes before freeze '{s['id']}'")
                # the same rule, stated in slices: a step upstream of the freeze may not read the outcomes
                # of a slice that a score step below that freeze is scored on
                clash = set(by[a].get("reads_outcomes_of") or []) & scored_below
                if clash:
                    errs.append(f"{a}: reads outcomes of {sorted(clash)} before freeze '{s['id']}', and a "
                                f"score step below that freeze is scored on them")
    b = proto["budget"]
    need = sum(float(s.get("resources", {}).get("gpu_hours", 0)) for s in steps)
    cap = float(b.get("gpu_hours_per_week", 0)) * float(b.get("weeks", 1))
    if need > cap:
        errs.append(f"GPU budget exceeded: steps declare {need:g} h, budget allows {cap:g} h")
    for s in steps:
        g = float(s.get("resources", {}).get("gpu_hours", 0))
        if not (g == g) or g < 0:                      # nan or negative would make the budget meaningless
            errs.append(f"{s['id']}: resources.gpu_hours must be a non-negative number, got {g}")
        if g > float(b.get("max_hours_per_run", 12)):
            errs.append(f"{s['id']}: gpu_hours exceeds max_hours_per_run; split the step")
    return errs


def compile_plan(proto, through=None):
    errs = validate(proto)
    if errs:
        raise ProtocolError("protocol invalid:\n  - " + "\n  - ".join(errs))
    by = {s["id"]: s for s in proto["steps"]}
    order = topo_order(proto["steps"])
    if through:
        if through not in by:
            raise ProtocolError(f"--through: unknown step '{through}'")
        keep = ancestors(by, through) | {through}
        order = [i for i in order if i in keep]
    # stage = longest dependency depth; a freeze always closes a stage
    depth = {}
    for i in order:
        depth[i] = 1 + max([depth[d] for d in by[i].get("requires", [])], default=-1)
    tasks = []
    for i in order:
        s = by[i]
        body = json.dumps({k: v for k, v in s.items()}, sort_keys=True).encode()
        tasks.append(dict(id=i, kind=s["kind"], stage=depth[i], requires=s.get("requires", []),
                          tools=s.get("tools", []), gpu=any(registry.TOOLS[t]["gpu"] for t in s.get("tools", [])),
                          gpu_hours=float(s.get("resources", {}).get("gpu_hours", 0)),
                          run=s.get("run"), outputs=s.get("outputs", []), accept=s.get("accept", []),
                          inputs=s.get("inputs", {}), packages=s.get("packages", []), remote=s.get("remote"),
                          remote_dir=s.get("remote_dir"),
                          reads_confirmation_outcome=bool(s.get("reads_confirmation_outcome")),
                          reads_outcomes_of=list(s.get("reads_outcomes_of") or []),
                          scores_on=list(s.get("scores_on") or []),
                          step_sha256=sha256_bytes(body)))
    plan = dict(schema="bioflow-plan/1", name=proto["name"], protocol_sha256=proto["_sha256"],
                params=sorted((proto.get("params") or {}).keys()),
                hypothesis=proto["hypothesis"], tasks=tasks,
                gpu_hours_total=sum(t["gpu_hours"] for t in tasks),
                tools=sorted({t for x in tasks for t in x["tools"]}))
    plan["plan_sha256"] = sha256_bytes(json.dumps(plan, sort_keys=True).encode())
    return plan
