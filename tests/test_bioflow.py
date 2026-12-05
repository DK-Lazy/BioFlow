import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
from bioflow import protocol, budget, runner, registry, toolchain, batch


def starter():
    return protocol.load(ROOT / "templates/starter/protocol.json")


class TestProtocol(unittest.TestCase):
    def test_starter_valid_and_compiles(self):
        p = starter(); self.assertEqual(protocol.validate(p), [])
        plan = protocol.compile_plan(p); self.assertEqual([t["id"] for t in plan["tasks"]], ["simulate", "fit", "lock", "score"])
        self.assertEqual(len(plan["plan_sha256"]), 64)

    def test_project_protocols_valid(self):
        for f in (ROOT / "projects").glob("*/protocol.json"):
            self.assertEqual(protocol.validate(protocol.load(f)), [], f)

    def test_score_without_freeze_rejected(self):
        p = starter()
        for s in p["steps"]:
            if s["id"] == "score":
                s["requires"] = ["fit"]
        self.assertTrue(any("lock-then-score" in e for e in protocol.validate(p)))

    def test_confirmation_read_before_freeze_rejected(self):
        p = starter(); p["steps"][1]["reads_confirmation_outcome"] = True
        self.assertTrue(any("before freeze" in e for e in protocol.validate(p)))

    def test_cycle_unknown_tool_and_dependency(self):
        p = starter(); p["steps"][0]["requires"] = ["score"]
        self.assertTrue(any("cycle" in e for e in protocol.validate(p)))
        p = starter(); p["steps"][1]["tools"] = ["not-a-tool"]
        self.assertTrue(any("not in the registry" in e for e in protocol.validate(p)))
        p = starter(); p["steps"][1]["requires"] = ["nope"]
        self.assertTrue(any("unknown step" in e for e in protocol.validate(p)))

    def test_gpu_step_needs_hours_and_budget_cap(self):
        p = starter(); p["steps"][1]["tools"] = ["esm2"]
        self.assertTrue(any("gpu_hours" in e for e in protocol.validate(p)))
        p["steps"][1]["resources"] = {"gpu_hours": 40}
        errs = protocol.validate(p)
        self.assertTrue(any("budget exceeded" in e for e in errs) and any("max_hours_per_run" in e for e in errs))

    def test_missing_hypothesis_rule(self):
        p = starter(); p["hypothesis"].pop("decision_rule")
        self.assertTrue(any("decision_rule" in e for e in protocol.validate(p)))

    def test_through_compiles_prerequisites_only(self):
        plan = protocol.compile_plan(starter(), through="fit"); self.assertEqual([t["id"] for t in plan["tasks"]], ["simulate", "fit"])

    def test_plan_hash_changes_with_protocol(self):
        a = protocol.compile_plan(starter()); p = starter(); p["steps"][3]["accept"][0]["value"] = 0.2
        self.assertNotEqual(a["tasks"][3]["step_sha256"], protocol.compile_plan(p)["tasks"][3]["step_sha256"])


class TestRunner(unittest.TestCase):
    def test_end_to_end_and_tamper_detection(self):
        plan = protocol.compile_plan(starter())
        with tempfile.TemporaryDirectory() as d:
            s = runner.run_plan(plan, ROOT / "templates/starter", d)
            self.assertEqual([r["status"] for r in s], ["passed"] * 4)
            rec = json.loads((Path(d) / "score/receipt.json").read_text())
            self.assertTrue(rec["checks"][0]["passed"]); self.assertEqual(rec["protocol_sha256"], plan["protocol_sha256"])
            # change predictions after the freeze: scoring must fail
            p = Path(d) / "fit/pred.json"; j = json.loads(p.read_text()); j["pred"][0] += 1; p.write_text(json.dumps(j))
            s2 = runner.run_plan(plan, ROOT / "templates/starter", d, only=["score"])
            self.assertEqual(s2[0]["status"], "failed")

    def test_blocked_when_dependency_failed(self):
        p = starter(); p["steps"][1]["run"] = "python3 -c 'import sys; sys.exit(3)'"
        plan = protocol.compile_plan(p)
        with tempfile.TemporaryDirectory() as d:
            s = {r["id"]: r["status"] for r in runner.run_plan(plan, ROOT / "templates/starter", d)}
            self.assertEqual(s["fit"], "failed"); self.assertEqual(s["lock"], "blocked"); self.assertEqual(s["score"], "blocked")

    def test_failed_acceptance_marks_failed(self):
        p = starter(); p["steps"][3]["accept"][0]["value"] = 0.999
        with tempfile.TemporaryDirectory() as d:
            s = runner.run_plan(protocol.compile_plan(p), ROOT / "templates/starter", d)
            self.assertEqual(s[-1]["status"], "failed"); self.assertEqual(len(s[-1]["failed_checks"]), 1)


class TestBudget(unittest.TestCase):
    def test_reserve_settle_and_refuse(self):
        pol = {"gpu_hours_per_week": 30, "weeks": 1}
        with tempfile.TemporaryDirectory() as d:
            L = Path(d) / "ledger.json"
            budget.reserve(L, "r1", ["a"], 20, pol)
            with self.assertRaises(ValueError): budget.reserve(L, "r2", ["b"], 11, pol)
            budget.settle(L, "r1", 6.5, "Kaggle log: ran 6.5 h")
            budget.reserve(L, "r2", ["b"], 11, pol)
            with self.assertRaises(ValueError): budget.settle(L, "r1", 1, "again")
            with self.assertRaises(ValueError): budget.settle(L, "r2", 12, "over reservation")
            self.assertEqual(len(json.loads(L.read_text())["entries"]), 2)


class TestBatch(unittest.TestCase):
    def proto(self):
        p = starter()
        p["steps"][1].update(tools=["esm2"], resources={"gpu_hours": 4}, gpu_slots=2, remote="steps/toy.py", axes={"seed": [1, 2]})
        p["execution_profile"] = {"accelerator": "GPU T4 x2", "max_hours_per_run": 12, "safety_factor": 1.5}
        return p

    def test_inventory_expands_axes(self):
        cells = [c["cell"] for c in batch.inventory(self.proto())]
        self.assertIn("fit/seed=1", cells); self.assertIn("fit/seed=2", cells); self.assertEqual(len(cells), 5)

    def test_plan_submit_fetch_cycle(self):
        p = self.proto(); comp = protocol.compile_plan(p)
        runs = batch.plan(p, comp, p["execution_profile"])
        self.assertEqual(len(runs), 1); self.assertEqual(runs[0]["charged_gpu_hours"], 3.0)  # 4 h / 2 slots x 1.5
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); rec = batch.submit(runs[0], ROOT / "templates/starter", d / "sub", d / "ledger.json", p["budget"])
            self.assertEqual(json.loads((d / "ledger.json").read_text())["entries"][0]["reserved_hours"], 3.0)
            batch.record(d / "sub", rec["run_id"], platform_run="kaggle/x/1")
            (d / "got/fit").mkdir(parents=True); (d / "got/fit/pred.json").write_text("{}")
            res = batch.fetch(comp, d / "sub", rec["run_id"], d / "got", d / "out", d / "ledger.json", 1.2, "log: 1.2 h")
            self.assertEqual(res[0]["status"], "passed")
            r = json.loads((d / "out/fit/receipt.json").read_text()); self.assertEqual(r["executed"], "remote"); self.assertEqual(r["platform_run"], "kaggle/x/1")
            self.assertEqual(json.loads((d / "ledger.json").read_text())["entries"][0]["settled_hours"], 1.2)
            # downstream local step now unblocked by the remote receipt
            s = {x["id"]: x["status"] for x in runner.run_plan(comp, ROOT / "templates/starter", d / "out", only=["lock"])}
            self.assertEqual(s["lock"], "passed")

    def test_fetch_missing_output_fails_and_overlong_run_refused(self):
        p = self.proto(); comp = protocol.compile_plan(p)
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); rec = batch.submit(batch.plan(p, comp, p["execution_profile"])[0], ROOT / "templates/starter", d / "sub", d / "l.json", p["budget"])
            (d / "got").mkdir()
            self.assertEqual(batch.fetch(comp, d / "sub", rec["run_id"], d / "got", d / "out")[0]["status"], "failed")
        p["steps"][1]["resources"]["gpu_hours"] = 12; p["steps"][1]["gpu_slots"] = 1
        with self.assertRaises(protocol.ProtocolError): batch.plan(p, protocol.compile_plan(p), p["execution_profile"])


class TestToolchain(unittest.TestCase):
    def test_registry_complete(self):
        for n, t in registry.TOOLS.items():
            for k in ("kind", "gpu", "role", "ref"):
                self.assertIn(k, t, n)

    def test_smoke_reports_pass_skip(self):
        rows = {r["tool"]: r for r in toolchain.smoke(["scikit-learn", "ribonn"])}
        self.assertTrue(rows["scikit-learn"]["ok"]); self.assertIsNone(rows["ribonn"]["ok"])

    def test_kaggle_script_is_valid_bash(self):
        s = toolchain.emit_kaggle(["scanpy", "esm2"])
        self.assertEqual(subprocess.run(["bash", "-n"], input=s, text=True).returncode, 0)

    def test_cli(self):
        r = subprocess.run([sys.executable, "-m", "bioflow", "validate", "protein_liability"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn("OK", r.stdout)


if __name__ == "__main__":
    unittest.main()
