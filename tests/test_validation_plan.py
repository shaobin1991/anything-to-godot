import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from run_validation_plan import load_plan, run


class ValidationPlanTests(unittest.TestCase):
    def test_nested_boolean_gate_and_bom_json(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); path, script = self.fixture(root)
            script.write_text("import sys,json\nfrom pathlib import Path\n"
                              "(Path(sys.argv[1])/'result.json').write_text(json.dumps({'passed':{'flag':1}}),encoding='utf-8-sig')\n")
            plan = json.loads(path.read_text()); plan["stages"][0]["checks"][0]["equals"] = {"flag": True}
            path.write_text(json.dumps(plan))
            self.assertEqual(run(path, root / "out")["status"], "failed")
            plan["stages"][0]["checks"][0]["equals"] = {"flag": 1}
            path.write_text(json.dumps(plan))
            self.assertEqual(run(path, root / "out")["status"], "completed")

    def test_plan_changes_during_execution_invalidate_completion(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); path, script = self.fixture(root)
            script.write_text(script.read_text() + "\nPath(sys.argv[2]).write_text('{}')\n")
            plan = json.loads(path.read_text()); plan["stages"][0]["command"].append(str(path))
            path.write_text(json.dumps(plan))
            report = run(path, root / "out")
            self.assertEqual(report["status"], "failed")
            self.assertEqual(report["error"], "Plan or runner changed during the workflow")

    def test_timeout_is_failed_and_scratch_is_removed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); path, script = self.fixture(root)
            script.write_text("import time\ntime.sleep(10)\n", encoding="utf-8")
            plan = json.loads(path.read_text()); plan["stages"][0]["timeout_seconds"] = 1
            path.write_text(json.dumps(plan))
            report = run(path, root / "out")
            self.assertEqual(report["status"], "failed")
            self.assertEqual(report["stages"][0]["status"], "failed")
            self.assertFalse((root / "out/work").exists())

    def fixture(self, root, second=False):
        script = root / "writer.py"
        script.write_text("import json,sys\nfrom pathlib import Path\n"
                          "output=Path(sys.argv[1]); output.mkdir(exist_ok=True)\n"
                          "if len(sys.argv)>2 and not Path(sys.argv[2]).exists():\n"
                          " Path(sys.argv[2]).touch(); raise SystemExit(1)\n"
                          "(output/'result.json').write_text(json.dumps({'passed': True}))\n", encoding="utf-8")
        stage = {"id": "first", "command": ["{python}", str(script), "{artifacts}"],
                 "outputs": ["result.json"], "checks": [{"file": "result.json", "field": "passed", "equals": True}]}
        plan = {"schema_version": 1, "sources": [str(script)], "stages": [stage]}
        if second:
            plan["stages"].append({**stage, "id": "second", "command": stage["command"] + [str(root / "transient-attempt")]})
        path = root / "plan.json"; path.write_text(json.dumps(plan), encoding="utf-8")
        return path, script

    def test_failure_resume_and_source_invalidation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); path, script = self.fixture(root, True); output = root / "out"
            first = run(path, output)
            self.assertEqual(first["status"], "failed")
            self.assertEqual(first["stages"][0]["status"], "passed")
            second = run(path, output, True)
            self.assertEqual(second["status"], "completed")
            self.assertEqual((second["commands_executed"], second["stages_reused"]), (1, 1))
            third = run(path, output, True)
            self.assertEqual((third["commands_executed"], third["stages_reused"]), (0, 2))
            script.write_text(script.read_text() + "\n# Changed source\n", encoding="utf-8")
            self.assertEqual(run(path, output, True)["commands_executed"], 2)
            self.assertFalse((output / "work").exists())

    def test_output_tampering_and_zero_exit_failed_json_check(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); path, script = self.fixture(root); output = root / "out"
            self.assertEqual(run(path, output)["status"], "completed")
            (output / "results/first/result.json").write_text('{"passed":false}')
            self.assertEqual(run(path, output, True)["commands_executed"], 1)
            script.write_text(script.read_text().replace("'passed': True", "'passed': False"), encoding="utf-8")
            report = run(path, output, True)
            self.assertEqual(report["status"], "failed")
            self.assertEqual(report["stages"][0]["exit_code"], 0)
            self.assertIn("acceptance check failed", report["error"])

    def test_invalid_plan_and_source_output_overlap(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); path, _ = self.fixture(root)
            plan = json.loads(path.read_text())
            plan["stages"][0]["outputs"] = ["../outside.json"]
            path.write_text(json.dumps(plan))
            with self.assertRaises(ValueError):
                load_plan(path)
            path, _ = self.fixture(root)
            with self.assertRaises(ValueError):
                run(path, root)


if __name__ == "__main__":
    unittest.main()
