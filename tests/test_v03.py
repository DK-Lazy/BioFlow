"""Tests for the v0.3 capabilities: parameters, receipts with inputs/versions, resume, platform status, zip
fetch with partial failure, rerun planning and ledger settlement basis."""
import json, os, shutil, sys, tempfile, unittest, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
from bioflow import protocol, runner, batch, budget

TB = ROOT / "projects" / "target_b_confirmation"
RNA = os.environ.get("BIOFLOW_RNA_REPO")


def mini(tmp):
    """A two-step protocol whose steps copy a parameterised input file."""
    src = Path(tmp) / "in.txt"; src.write_text("hello\n")
    p = dict(schema_version=1, name="mini", hypothesis=dict(statement="s", primary_metric="m", decision_rule="d"),
             budget=dict(gpu_hours_per_week=1, weeks=1), params=dict(src=dict(env="MINI_SRC")),
             steps=[dict(id="a", kind="prepare", tools=[], packages=["pip"], inputs=dict(src="{param:src}"),
                         run="cp {param:src} {out}/a.txt", outputs=["a.txt"]),
                    dict(id="b", kind="compute", requires=["a"], tools=[], run="cp {dep:a}/a.txt {out}/b.txt",
                         outputs=["b.txt"], accept=[dict(file="b.txt")])])
    p["_sha256"] = "x" * 64; p["_dir"] = tmp
    return p, src


class TestParamsAndResume(unittest.TestCase):
    def test_undeclared_param_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p, _ = mini(d); p["steps"][1]["run"] += " {param:nope}"
            self.assertTrue(any("not declared" in e for e in protocol.validate(p)))

    def test_missing_param_value_is_a_clear_error(self):
        with tempfile.TemporaryDirectory() as d:
            p, _ = mini(d); os.environ.pop("MINI_SRC", None)
            with self.assertRaises(runner.ParamError):
                runner.resolve_params(p, {})

    def test_receipt_records_inputs_params_versions_upstream(self):
        with tempfile.TemporaryDirectory() as d:
            p, src = mini(d); prm = runner.resolve_params(p, {"src": str(src)})
            s = runner.run_plan(protocol.compile_plan(p), d, Path(d) / "run", params=prm)
            self.assertEqual([x["status"] for x in s], ["passed", "passed"])
            ra = json.loads((Path(d) / "run/a/receipt.json").read_text())
            rb = json.loads((Path(d) / "run/b/receipt.json").read_text())
            self.assertEqual(ra["params"], prm); self.assertIsNotNone(ra["inputs"]["src"]["sha256"])
            self.assertIn("pip", ra["tool_versions"]); self.assertEqual(rb["upstream_outputs"]["a"], ra["outputs_sha256"])

    def test_resume_reuses_then_reruns_on_input_change(self):
        with tempfile.TemporaryDirectory() as d:
            p, src = mini(d); prm = {"src": str(src)}; plan = protocol.compile_plan(p); out = Path(d) / "run"
            runner.run_plan(plan, d, out, params=prm)
            self.assertEqual([x["status"] for x in runner.run_plan(plan, d, out, params=prm, resume=True)], ["reused", "reused"])
            src.write_text("changed\n")
            self.assertEqual([x["status"] for x in runner.run_plan(plan, d, out, params=prm, resume=True)], ["passed", "passed"])

    def test_missing_input_fails_with_reason_and_blocks_downstream(self):
        with tempfile.TemporaryDirectory() as d:
            p, src = mini(d); src.unlink()
            s = runner.run_plan(protocol.compile_plan(p), d, Path(d) / "run", params={"src": str(src)})
            self.assertEqual(s[0]["status"], "failed"); self.assertIn("missing inputs", s[0]["reason"])
            self.assertEqual(s[1]["status"], "blocked")

    def test_stale_output_cannot_pass(self):
        with tempfile.TemporaryDirectory() as d:
            p, src = mini(d); p["steps"][1]["run"] = "true"; out = Path(d) / "run"
            (out / "b").mkdir(parents=True); (out / "b/b.txt").write_text("old")
            s = runner.run_plan(protocol.compile_plan(p), d, out, params={"src": str(src)})
            self.assertEqual(s[1]["status"], "failed")


class TestRemoteFetch(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); d = Path(self.d)
        (d / "proj/steps").mkdir(parents=True); (d / "proj/steps/run.sh").write_text("echo run\n")
        self.p = dict(schema_version=1, name="remote", hypothesis=dict(statement="s", primary_metric="m", decision_rule="d"),
                      budget=dict(gpu_hours_per_week=30, weeks=1, max_hours_per_run=12),
                      steps=[dict(id="fit", kind="compute", tools=["scvi-tools"], resources=dict(gpu_hours=1.0), remote="steps/run.sh",
                                  remote_dir="s2b", outputs=["summary.json"], accept=[dict(json="summary.json", path=["n"], op="==", value=42)]),
                             dict(id="feat", kind="compute", tools=["esm2"], resources=dict(gpu_hours=0.1), remote="steps/run.sh",
                                  remote_dir="s3a", outputs=["features.json"], accept=[dict(json="features.json", path=["n"], op=">=", value=100)])])
        self.p["_sha256"] = "y" * 64; self.p["_dir"] = str(d / "proj")
        self.compiled = protocol.compile_plan(self.p)
        self.state = d / "state"; self.ledger = self.state / "gpu_ledger.json"; self.state.mkdir()
        run = batch.plan(self.p, self.compiled, dict(accelerator="GPU T4 x2", safety_factor=1.5))[0]
        self.rec = batch.submit(run, d / "proj", self.state / "subs", self.ledger, self.p["budget"])

    def tearDown(self):
        shutil.rmtree(self.d)

    def _zip(self, feat_n):
        z = Path(self.d) / "results.zip"
        with zipfile.ZipFile(z, "w") as f:
            f.writestr("results_gpu/s2b/summary.json", json.dumps({"n": 42}))
            f.writestr("results_gpu/s2b/fit.log", "log")
            if feat_n is not None:
                f.writestr("results_gpu/s3a/features.json", json.dumps({"n": feat_n}))
        return z

    def test_status_history_and_measured_settlement(self):
        rid = self.rec["run_id"]
        batch.status(self.state / "subs", rid, "running", source="test")
        batch.status(self.state / "subs", rid, "complete", wall_seconds=3600 * 1.2, source="test")
        res = batch.fetch(self.compiled, self.state / "subs", rid, self._zip(128), Path(self.d) / "out", self.ledger)
        self.assertEqual([r["status"] for r in res], ["passed", "passed"])
        e = json.loads(self.ledger.read_text())["entries"][0]
        self.assertEqual(e["settle_basis"], "measured"); self.assertAlmostEqual(e["settled_hours"], 1.2)
        rec = json.loads((self.state / "subs" / f"{rid}.json").read_text())
        self.assertEqual(rec["status"], "fetched"); self.assertEqual(len(rec["platform_history"]), 2)
        r = json.loads((Path(self.d) / "out/fit/receipt.json").read_text())
        self.assertEqual(r["source_dir"], "results_gpu/s2b"); self.assertIn("results_gpu/s2b/fit.log", r["remote_evidence"])
        self.assertEqual(len(r["archive"]["sha256"]), 64)
        self.assertEqual(batch.rerun(self.p, self.compiled, self.state / "subs", rid, {}), [])

    def test_partial_failure_keeps_verified_and_plans_rerun(self):
        rid = self.rec["run_id"]
        res = batch.fetch(self.compiled, self.state / "subs", rid, self._zip(None), Path(self.d) / "out", self.ledger, 0.5, "est")
        self.assertEqual({r["id"]: r["status"] for r in res}, {"fit": "passed", "feat": "failed"})
        self.assertIn("missing outputs", res[1]["reason"])
        self.assertTrue((Path(self.d) / "out/fit/summary.json").is_file())
        e = json.loads(self.ledger.read_text())["entries"][0]; self.assertEqual(e["settle_basis"], "estimate")
        runs = batch.rerun(self.p, self.compiled, self.state / "subs", rid, dict(accelerator="GPU T4 x2"))
        self.assertEqual(runs[0]["task_ids"], ["feat"]); self.assertEqual(runs[0]["rerun_of"], rid)

    def test_failed_acceptance_is_reported(self):
        res = batch.fetch(self.compiled, self.state / "subs", self.rec["run_id"], self._zip(5), Path(self.d) / "out")
        self.assertEqual(res[1]["status"], "failed"); self.assertIn("acceptance", res[1]["reason"])

    def test_unsafe_zip_rejected(self):
        z = Path(self.d) / "bad.zip"
        with zipfile.ZipFile(z, "w") as f:
            f.writestr("../escape.txt", "x")
        with self.assertRaises(ValueError):
            batch.fetch(self.compiled, self.state / "subs", self.rec["run_id"], z, Path(self.d) / "out")

    def test_ledger_report(self):
        rep = budget.report(self.ledger); self.assertEqual(rep["open"], self.rec["charged_gpu_hours"])


@unittest.skipUnless(RNA, "set BIOFLOW_RNA_REPO to an RNA_Research checkout to run the Target B reproduction")
class TestTargetB(unittest.TestCase):
    def test_reproduces_frozen_confirmation(self):
        with tempfile.TemporaryDirectory() as d:
            p = protocol.load(TB / "protocol.json")
            s = runner.run_plan(protocol.compile_plan(p), TB, d, params=runner.resolve_params(p, {"rna_repo": RNA}))
            self.assertTrue(all(x["status"] == "passed" for x in s), s)
            c = json.loads((Path(d) / "b4_compare/comparison.json").read_text())
            self.assertEqual((c["score_rows"], c["pair_rows"]), (21, 600)); self.assertLessEqual(c["max_abs_diff"], 1e-12)


if __name__ == "__main__":
    unittest.main()
