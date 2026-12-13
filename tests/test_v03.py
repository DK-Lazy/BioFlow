"""Tests for the v0.3 capabilities: parameters, receipts with inputs/versions, resume, platform status, zip
fetch with partial failure, rerun planning and ledger settlement basis."""
import json, os, shutil, sys, tempfile, unittest, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
from bioflow import protocol, runner, batch, budget, exposure, claims, cite
from bioflow.__main__ import _ledger_elsewhere_note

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
            # through b5_export: the claims gate past it needs a manuscript, which this test does not supply
            plan = protocol.compile_plan(p, through="b5_export")
            s = runner.run_plan(plan, TB, d, params=runner.resolve_params(p, {"rna_repo": RNA}))
            self.assertTrue(all(x["status"] == "passed" for x in s), s)
            c = json.loads((Path(d) / "b4_compare/comparison.json").read_text())
            self.assertEqual((c["score_rows"], c["pair_rows"]), (21, 600)); self.assertLessEqual(c["max_abs_diff"], 1e-12)


class LedgerPathDivergence(unittest.TestCase):
    """The run gate and the reported ledger must not be two different files in silence."""

    def test_silent_when_out_is_under_runs(self):
        led = Path("runs/r1") .parent / "state" / "exposure_p.json"
        self.assertIsNone(_ledger_elsewhere_note(led, "p"))

    def test_names_both_paths_when_out_is_elsewhere(self):
        led = Path("somewhere_else/r1").parent / "state" / "exposure_p.json"
        note = _ledger_elsewhere_note(led, "p")
        self.assertIsNotNone(note)
        self.assertIn("somewhere_else/state", note.replace("\\", "/"))
        self.assertIn("--state", note)
        self.assertIn("runs/state", note)

    def test_respects_a_non_default_state_dir(self):
        led = Path("alt/state/exposure_p.json")
        self.assertIsNone(_ledger_elsewhere_note(led, "p", default_state="alt/state"))


if __name__ == "__main__":
    unittest.main()


class TestExposureGate(unittest.TestCase):
    """The ledger must refuse a score on a slice whose outcomes have been read, and survive the session."""

    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.led = Path(self.d) / "exposure.json"
        exposure.declare(self.led, ["cd4", "cd8", "nk"])

    def tearDown(self):
        shutil.rmtree(self.d)

    def test_declare_is_idempotent_and_never_resets_state(self):
        exposure.record(self.led, ["cd4"], "exposed", reason="read")
        self.assertEqual(exposure.declare(self.led, ["cd4", "cd8"]), [])
        self.assertEqual(exposure.state(self.led, "cd4"), "exposed")

    def test_sealed_slice_passes_and_exposed_slice_is_refused(self):
        exposure.check_scorable(self.led, ["cd8", "nk"])
        exposure.record(self.led, ["cd4"], "exposed", reason="atlas read")
        with self.assertRaises(exposure.ExposureError) as cm:
            exposure.check_scorable(self.led, ["cd4", "cd8"], step="s7_score")
        self.assertIn("cd4", str(cm.exception))
        self.assertIn("development data", str(cm.exception))

    def test_a_scored_slice_cannot_be_scored_twice(self):
        exposure.record(self.led, ["cd8"], "scored", reason="confirmatory score")
        with self.assertRaises(exposure.ExposureError):
            exposure.check_scorable(self.led, ["cd8"])

    def test_undeclared_slice_is_an_error_not_a_pass(self):
        with self.assertRaises(exposure.ExposureError):
            exposure.check_scorable(self.led, ["monocytes"])

    def test_runner_refuses_a_score_step_on_an_exposed_slice(self):
        p, src = mini(self.d)
        p["slices"] = {"cd4": "read already", "cd8": "sealed"}
        p["steps"][1].update(kind="score", scores_on=["cd4"], requires=["a"],
                             accept=[dict(file="b.txt")])
        p["steps"].insert(1, dict(id="f", kind="freeze", requires=["a"], tools=[],
                                  run="cp {dep:a}/a.txt {out}/f.txt", outputs=["f.txt"]))
        p["steps"][2]["requires"] = ["f"]
        exposure.record(self.led, ["cd4"], "exposed", reason="read")
        s = runner.run_plan(protocol.compile_plan(p), self.d, Path(self.d) / "run",
                            params={"src": str(src)}, exposure_ledger=self.led)
        by = {x["id"]: x for x in s}
        self.assertEqual(by["a"]["status"], "passed")
        self.assertEqual(by["b"]["status"], "refused")
        self.assertIn("cd4", by["b"]["reason"])

    def test_runner_marks_slices_after_a_passing_run(self):
        p, src = mini(self.d)
        p["slices"] = {"cd4": "x", "cd8": "y"}
        p["steps"][0]["reads_outcomes_of"] = ["cd4"]
        p["steps"][1].update(kind="score", scores_on=["cd8"], requires=["f"], accept=[dict(file="b.txt")])
        p["steps"].insert(1, dict(id="f", kind="freeze", requires=["a"], tools=[],
                                  run="cp {dep:a}/a.txt {out}/f.txt", outputs=["f.txt"]))
        p["steps"][2]["run"] = "cp {dep:f}/f.txt {out}/b.txt"
        s = runner.run_plan(protocol.compile_plan(p), self.d, Path(self.d) / "run",
                            params={"src": str(src)}, exposure_ledger=self.led)
        self.assertTrue(all(x["status"] == "passed" for x in s), s)
        self.assertEqual(exposure.state(self.led, "cd4"), "exposed")
        self.assertEqual(exposure.state(self.led, "cd8"), "scored")


class TestProtocolSliceRules(unittest.TestCase):
    def base(self, tmp):
        p, src = mini(tmp)
        p["slices"] = {"cd4": "x", "cd8": "y"}
        p["steps"].insert(1, dict(id="f", kind="freeze", requires=["a"], tools=[], run="true", outputs=["f.txt"]))
        p["steps"][2].update(kind="score", requires=["f"], accept=[dict(file="b.txt")])
        return p, src

    def test_score_step_must_name_its_slices(self):
        with tempfile.TemporaryDirectory() as d:
            p, _ = self.base(d)
            self.assertTrue(any("scores_on" in e for e in protocol.validate(p)))

    def test_undeclared_slice_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p, _ = self.base(d)
            p["steps"][2]["scores_on"] = ["liver"]
            self.assertTrue(any("not declared" in e for e in protocol.validate(p)))

    def test_cannot_score_a_slice_this_protocol_also_reads(self):
        with tempfile.TemporaryDirectory() as d:
            p, _ = self.base(d)
            p["steps"][0]["reads_outcomes_of"] = ["cd8"]
            p["steps"][2]["scores_on"] = ["cd8"]
            self.assertTrue(any("development data" in e for e in protocol.validate(p)))

    def test_only_a_score_step_may_declare_scores_on(self):
        with tempfile.TemporaryDirectory() as d:
            p, _ = self.base(d)
            p["steps"][2]["scores_on"] = ["cd8"]
            p["steps"][0]["scores_on"] = ["cd4"]
            self.assertTrue(any("only a score step" in e for e in protocol.validate(p)))


class TestClaims(unittest.TestCase):
    """A claim must fail when the number drifts from its artifact AND when the prose drifts from the claim."""

    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        (self.d / "doc.md").write_text("The gain was 0.400 on the panel, and 12 donors took part.\n")
        (self.d / "data.csv").write_text("v\n0.4\n")
        (self.d / "recipes.py").write_text(
            "import csv\n"
            "def gain(artifacts):\n"
            "    with open(artifacts['data']) as f:\n"
            "        return float(next(csv.DictReader(f))['v'])\n"
            "def donors(artifacts):\n"
            "    return 12\n"
            "def broken(artifacts):\n"
            "    raise RuntimeError('artifact column renamed')\n")
        self.spec = dict(schema=claims.SCHEMA, document="doc.md", recipes="recipes.py",
                         artifacts={"data": "data.csv"},
                         claims=[dict(id="gain", quote="The gain was 0.400", value=0.400, tol=0.002,
                                      recipe="gain"),
                                 dict(id="donors", quote="12 donors took part", value=12, recipe="donors")])
        self.spec["_dir"] = self.d

    def tearDown(self):
        shutil.rmtree(self.d)

    def test_matching_claims_pass(self):
        rep = claims.check(self.spec, root=self.d)
        self.assertTrue(rep["ok"]); self.assertEqual(rep["passed"], 2)

    def test_artifact_drift_is_caught(self):
        (self.d / "data.csv").write_text("v\n0.55\n")
        rep = claims.check(self.spec, root=self.d)
        self.assertFalse(rep["ok"]); self.assertEqual(rep["failures"], ["gain"])
        self.assertAlmostEqual(rep["results"][0]["delta"], 0.15, places=6)

    def test_prose_drift_is_caught(self):
        (self.d / "doc.md").write_text("The gain was 0.55 on the panel, and 12 donors took part.\n")
        rep = claims.check(self.spec, root=self.d)
        self.assertFalse(rep["ok"]); self.assertEqual(rep["results"][0]["occurrences"], 0)

    def test_a_quote_appearing_twice_is_not_a_binding(self):
        (self.d / "doc.md").write_text("The gain was 0.400. Again: The gain was 0.400. 12 donors took part.\n")
        rep = claims.check(self.spec, root=self.d)
        self.assertFalse(rep["ok"]); self.assertEqual(rep["results"][0]["occurrences"], 2)

    def test_a_broken_recipe_fails_the_claim_rather_than_the_run(self):
        self.spec["claims"][0]["recipe"] = "broken"
        rep = claims.check(self.spec, root=self.d)
        self.assertFalse(rep["ok"]); self.assertIn("artifact column renamed", rep["results"][0]["error"])

    def test_missing_artifact_is_reported_before_any_claim_runs(self):
        (self.d / "data.csv").unlink()
        with self.assertRaises(claims.ClaimsError):
            claims.check(self.spec, root=self.d)


class TestCiteCore(unittest.TestCase):
    """The shared measurement conventions, checked on values that can be worked out by hand."""

    def test_readout_matches_the_stated_formula(self):
        import numpy as np
        got = cite.readout(np.array([[0.0, 10.0]]), np.array([20.0]))
        self.assertAlmostEqual(got[0, 0], 0.0)
        self.assertAlmostEqual(got[0, 1], float(np.log1p(500.0)))

    def test_readout_marks_an_undefined_ratio_rather_than_inventing_a_value(self):
        import numpy as np
        # a genuinely empty cell is a true zero
        self.assertEqual(float(cite.readout(np.array([[0.0]]), np.array([0.0]))[0, 0]), 0.0)
        # counts with no panel total is undefined; clipping the denominator would read as high expression
        self.assertTrue(np.isnan(cite.readout(np.array([[5.0]]), np.array([0.0]))[0, 0]))
        self.assertTrue(np.isnan(cite.readout(np.array([[5.0]]), np.array([-3.0]))[0, 0]))

    def test_compose_refuses_a_group_missing_a_stratum(self):
        import pandas as pd
        labels = pd.DataFrame(dict(pool=[1] * 3, donor=["a", "a", "b"], well_role=["A"] * 3,
                                   rna_label=["x", "y", "x"]))
        vals = pd.DataFrame({"m": [10.0, 100.0, 10.0]})
        with self.assertRaises(ValueError) as cm:
            cite.compose(vals, labels, {"x": 0.7, "y": 0.3})
        self.assertIn("missing", str(cm.exception))
        # the absence must never be read as a protein value of zero
        out = cite.compose(vals, labels, {"x": 0.7, "y": 0.3}, allow_missing_strata=True)
        self.assertAlmostEqual(out.loc[(1, "b", "A"), "m"], 10.0)   # not 7.0
        self.assertAlmostEqual(out.loc[(1, "a", "A"), "m"], 37.0)

    def test_compose_refuses_weights_that_do_not_sum_to_one(self):
        import pandas as pd
        labels = pd.DataFrame(dict(pool=[1], donor=["a"], well_role=["A"], rna_label=["x"]))
        with self.assertRaises(ValueError):
            cite.compose(pd.DataFrame({"m": [1.0]}), labels, {"x": 2.0})

    def test_a_predictor_that_abstains_is_not_scored_as_wrong(self):
        import numpy as np
        pw = np.ones((3, 4))
        pools = np.array([1] * 4)
        measured = np.array([1.0, -1.0, 1.0, -1.0])
        self.assertAlmostEqual(cite.direction_agreement(np.zeros(4), measured, pools, pw)[0], 0.5)
        self.assertAlmostEqual(
            cite.direction_agreement(np.array([np.nan] * 4), measured, pools, pw)[0], 0.5)

    def test_pooled_mean_refuses_an_empty_pair_set(self):
        import numpy as np
        with self.assertRaises(ValueError):
            cite.pooled_mean(np.array([]), np.array([]), np.ones((1, 0)))

    def test_compose_holds_composition_fixed(self):
        import numpy as np, pandas as pd
        labels = pd.DataFrame(dict(pool=[1] * 4, donor=["a"] * 2 + ["b"] * 2, well_role=["A"] * 4,
                                   rna_label=["x", "y", "x", "y"]))
        vals = pd.DataFrame({"m": [0.0, 10.0, 0.0, 10.0]})
        out = cite.compose(vals, labels, {"x": 0.5, "y": 0.5})
        # both donors have the same per-label values, so a fixed composition must give them the same summary
        self.assertAlmostEqual(out.loc[(1, "a", "A"), "m"], 5.0)
        self.assertAlmostEqual(out.loc[(1, "b", "A"), "m"], 5.0)

    def test_compose_rejects_an_unweighted_label(self):
        import pandas as pd
        labels = pd.DataFrame(dict(pool=[1], donor=["a"], well_role=["A"], rna_label=["z"]))
        with self.assertRaises(ValueError):
            cite.compose(pd.DataFrame({"m": [1.0]}), labels, {"x": 1.0})

    def test_pairs_stay_inside_their_pool(self):
        import numpy as np
        i, j, p = cite.within_pool_pairs(np.array([1, 1, 2, 2, 2]))
        self.assertEqual(len(i), 1 + 3)
        self.assertTrue(all(pi == pj for pi, pj in zip(np.array([1, 1, 2, 2, 2])[i],
                                                       np.array([1, 1, 2, 2, 2])[j])))

    def test_donor_weights_are_reproducible_and_start_at_the_point_estimate(self):
        import numpy as np
        a, b = cite.donor_weights(5, draws=10, seed=7), cite.donor_weights(5, draws=10, seed=7)
        self.assertTrue(np.array_equal(a, b))
        self.assertTrue(np.array_equal(a[0], np.ones(5)))

    def test_gain_is_zero_for_a_model_that_matches_the_baseline(self):
        import numpy as np
        loss = np.array([1.0, 2.0, 3.0, 4.0])
        pools = np.array([1, 1, 2, 2])
        pw = cite.pair_weights(cite.donor_weights(4, draws=20, seed=1), np.array([0, 1, 2, 3]),
                               np.array([1, 2, 3, 0]))
        self.assertAlmostEqual(cite.gain(loss, loss, pools, pw)[0], 0.0)

    def test_pools_are_weighted_equally_not_by_pair_count(self):
        import numpy as np
        # pool 1 has three pairs at loss 0, pool 2 has one pair at loss 4: equal pool weight gives 2, not 1
        loss = np.array([0.0, 0.0, 0.0, 4.0])
        pools = np.array([1, 1, 1, 2])
        pw = np.ones((1, 4))
        self.assertAlmostEqual(cite.pooled_mean(loss, pools, pw)[0], 2.0)

    def test_direction_agreement_counts_signs(self):
        import numpy as np
        pred = np.array([1.0, -1.0, 1.0, -1.0])
        meas = np.array([1.0, -1.0, -1.0, 1.0])
        pw = np.ones((3, 4))
        self.assertAlmostEqual(cite.direction_agreement(pred, meas, np.array([1] * 4), pw)[0], 0.5)

    def test_interval_without_draws_reports_no_bounds(self):
        import numpy as np
        point, lo, hi = cite.interval(np.array([0.3]))
        self.assertAlmostEqual(point, 0.3)
        self.assertTrue(np.isnan(lo) and np.isnan(hi))


class TestGateHardening(unittest.TestCase):
    """The bypasses a fault review found: a failing score as a free peek, an un-spent slice, lost updates."""

    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.led = self.d / "exposure.json"
        exposure.declare(self.led, ["cd4", "cd8"])

    def tearDown(self):
        shutil.rmtree(self.d)

    def _scoring_protocol(self, tmp, run="cp {dep:f}/f.txt {out}/b.txt"):
        p, src = mini(tmp)
        p["slices"] = {"cd4": "x", "cd8": "y"}
        p["steps"].insert(1, dict(id="f", kind="freeze", requires=["a"], tools=[],
                                  run="cp {dep:a}/a.txt {out}/f.txt", outputs=["f.txt"]))
        p["steps"][2].update(kind="score", requires=["f"], scores_on=["cd8"], run=run,
                             accept=[dict(file="b.txt")])
        return p, src

    def test_a_failing_score_still_spends_the_slice_it_read(self):
        p, src = self._scoring_protocol(self.d, run="exit 3")
        s = runner.run_plan(protocol.compile_plan(p), self.d, self.d / "run",
                            params={"src": str(src)}, exposure_ledger=self.led)
        self.assertEqual([x["status"] for x in s][-1], "failed")
        # the step read the outcomes before it failed, so the slice is no longer sealed
        self.assertEqual(exposure.state(self.led, "cd8"), "exposed")
        with self.assertRaises(exposure.ExposureError):
            exposure.check_scorable(self.led, ["cd8"])

    def test_a_completed_run_can_still_be_resumed(self):
        p, src = self._scoring_protocol(self.d)
        plan = protocol.compile_plan(p)
        first = runner.run_plan(plan, self.d, self.d / "run", params={"src": str(src)},
                                exposure_ledger=self.led)
        self.assertTrue(all(x["status"] == "passed" for x in first), first)
        again = runner.run_plan(plan, self.d, self.d / "run", params={"src": str(src)},
                                exposure_ledger=self.led, resume=True)
        self.assertEqual([x["status"] for x in again], ["reused", "reused", "reused"])

    def test_a_scored_slice_cannot_be_quietly_unspent(self):
        exposure.record(self.led, ["cd4"], "exposed", reason="read")
        exposure.record(self.led, ["cd4"], "scored", reason="scored")
        with self.assertRaises(exposure.ExposureError):
            exposure.record(self.led, ["cd4"], "sealed", reason="oops")
        exposure.record(self.led, ["cd4"], "sealed", reason="re-extracted", allow_rollback=True)
        self.assertTrue(json.loads(self.led.read_text())["slices"]["cd4"]["history"][-1]["rollback"])

    def test_an_empty_slice_list_is_not_a_pass(self):
        with self.assertRaises(exposure.ExposureError):
            exposure.check_scorable(self.led, [], step="s7")

    def test_concurrent_records_do_not_lose_each_other(self):
        import threading
        errs = []

        def worker(name):
            try:
                exposure.record(self.led, [name], "exposed", run_id=name, reason="read")
            except Exception as e:                       # noqa: BLE001 - reported, not swallowed
                errs.append(e)

        ts = [threading.Thread(target=worker, args=(n,)) for n in ("cd4", "cd8")]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        self.assertEqual(errs, [])
        self.assertEqual(exposure.state(self.led, "cd4"), "exposed")
        self.assertEqual(exposure.state(self.led, "cd8"), "exposed")
        self.assertTrue(json.loads(self.led.read_text())["slices"]["cd4"]["history"])

    def test_resume_reruns_when_the_environment_changed(self):
        with tempfile.TemporaryDirectory() as d:
            p, src = mini(d)
            p["steps"][0]["run"] = "printf %s \"$SEED\" > {out}/a.txt"
            plan = protocol.compile_plan(p)
            runner.run_plan(plan, d, Path(d) / "run", params={"src": str(src)}, env={"SEED": "one"})
            s = runner.run_plan(plan, d, Path(d) / "run", params={"src": str(src)},
                                env={"SEED": "two"}, resume=True, only=["a"])
            self.assertEqual(s[0]["status"], "passed")
            self.assertEqual((Path(d) / "run/a/a.txt").read_text(), "two")


class TestProtocolSliceFreezeRule(unittest.TestCase):
    def test_reading_a_scored_slice_before_the_freeze_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p, _ = mini(d)
            p["slices"] = {"cd8": "y"}
            p["steps"][0]["reads_outcomes_of"] = ["cd8"]
            p["steps"].insert(1, dict(id="f", kind="freeze", requires=["a"], tools=[], run="true",
                                      outputs=["f.txt"]))
            p["steps"][2].update(kind="score", requires=["f"], scores_on=["cd8"],
                                 accept=[dict(file="b.txt")])
            errs = protocol.validate(p)
            self.assertTrue(any("before freeze" in e for e in errs), errs)

    def test_nan_or_negative_gpu_hours_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p, _ = mini(d)
            p["steps"][0]["resources"] = {"gpu_hours": float("nan")}
            self.assertTrue(any("non-negative" in e for e in protocol.validate(p)))


class TestClaimsHardening(unittest.TestCase):
    def test_a_claims_file_that_checks_nothing_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "c.json"
            f.write_text(json.dumps(dict(schema=claims.SCHEMA, document="d.md", recipes="r.py", claims=[])))
            with self.assertRaises(claims.ClaimsError):
                claims.load(f)

    def test_a_claim_without_a_value_or_quote_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "c.json"
            for bad in (dict(id="x", quote="q", recipe="r"), dict(id="x", value=1, recipe="r")):
                f.write_text(json.dumps(dict(schema=claims.SCHEMA, document="d.md", recipes="r.py",
                                             claims=[bad])))
                with self.assertRaises(claims.ClaimsError):
                    claims.load(f)
