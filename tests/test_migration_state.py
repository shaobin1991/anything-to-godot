"""Check portable ledger behavior without invoking engines or a model."""

import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "skills/anything-to-godot/scripts/migration_state.py"
ledger = types.ModuleType("migration_state")
exec(compile(SCRIPT.read_text(encoding="utf-8"), str(SCRIPT), "exec"), ledger.__dict__)


class MigrationStateTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.source = self.root / "source"
        self.target = self.root / "target"
        self.session = self.root / "session"
        for path in [self.source, self.target, self.session]: path.mkdir()
        original = self.source / "game.cpp"
        original.write_text("original gameplay", encoding="utf-8")
        port = self.target / "game.gd"
        port.write_text("adapted gameplay", encoding="utf-8")
        self.source_file, self.port_file = original, port
        source_run = self.evidence("source.log", "source-run", "source observed")
        target_run = self.evidence("target.log", "target-run", "target observed")
        compared = self.evidence("comparison.json", "comparison", '{"passed":true,"checks":1}')
        self.state = {"schema_version":1, "request":"Port a source unit", "scope":"unit",
                      "source_root":str(self.source), "target_root":str(self.target),
                      "source_engine":"test engine 1", "godot_version":"test target version",
                      "tasks":[
                          self.task("source", "source", [source_run], [original]),
                          self.task("port", "port", [target_run], [original, port]),
                          self.task("compare", "compare", [source_run,target_run,compared], [original, port], ["source","port"]),
                      ]}
        self.filename = self.session / "migration-state.json"

    def evidence(self, name, kind, text):
        path = self.session / name
        path.write_text(text, encoding="utf-8")
        return {**ledger.fingerprint(path), "kind":kind, "command":"not executed by the checker",
                "exit_code":0, "coverage":"unit"}

    def task(self, key, kind, evidence, inputs, dependencies=None):
        return {"id":key, "kind":kind, "goal":"Check " + key, "status":"done",
                "depends_on":dependencies or [], "inputs":[ledger.fingerprint(path) for path in inputs],
                "evidence":evidence, "next_action":"Review evidence for " + key}

    def inspect(self):
        self.filename.write_text(json.dumps(self.state), encoding="utf-8")
        return ledger.inspect_state(self.filename)

    def test_completed_unit_and_read_only_portable_cli(self):
        self.assertEqual(self.inspect()["status"], "complete")
        copied = self.root / "portable-checker.py"
        shutil.copyfile(SCRIPT, copied)
        before = {str(path):path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        run = subprocess.run([sys.executable, "-B", str(copied), str(self.filename), "--require-complete"],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout)["completed"], 3)
        self.assertEqual(before, {str(path):path.read_bytes() for path in self.root.rglob("*") if path.is_file()})

    def test_source_change_invalidates_dependents(self):
        self.source_file.write_text("changed original", encoding="utf-8")
        result = self.inspect()
        self.assertEqual([item["status"] for item in result["tasks"]], ["stale"] * 3)
        self.assertEqual([item["id"] for item in result["next"]], ["source", "port"])

    def test_report_replaced_between_hash_and_parse_cannot_complete(self):
        self.state['tasks'][2]['evidence'][2] = self.evidence('comparison.json', 'comparison', '{"passed":false,"checks":1}')
        original = Path.read_bytes
        def replacement(path):
            if path == self.session / 'comparison.json':
                return b'{"passed":true,"checks":1}'
            return original(path)
        with patch.object(Path, 'read_bytes', replacement):
            result = self.inspect()
        self.assertEqual(result['tasks'][2]['status'], 'unverified')

    def test_target_change_preserves_independent_source_result(self):
        self.port_file.write_text("changed target", encoding="utf-8")
        result = self.inspect()
        self.assertEqual([item["status"] for item in result["tasks"]], ["done", "stale", "stale"])
        self.assertEqual(result["next"][0]["id"], "port")

    def test_missing_failing_or_vacuous_evidence_never_completes(self):
        original = copy.deepcopy(self.state)
        for report in [{"passed":False,"checks":1}, {"passed":True,"checks":0}]:
            self.state = copy.deepcopy(original)
            self.state["tasks"][2]["evidence"][2] = self.evidence("comparison.json", "comparison", json.dumps(report))
            self.assertEqual(self.inspect()["tasks"][2]["status"], "unverified")
        self.state = copy.deepcopy(original)
        self.state["tasks"][1]["evidence"] = []
        self.assertNotEqual(self.inspect()["status"], "complete")
        self.inspect()
        run = subprocess.run([sys.executable, str(SCRIPT), str(self.filename), "--require-complete"], capture_output=True)
        self.assertEqual(run.returncode, 1)

    def test_game_cannot_use_only_unit_runs_or_omit_export(self):
        self.state["scope"] = "game"
        result = self.inspect()
        self.assertEqual(result["missing_task_kinds"], ["export", "inspect"])
        self.assertNotEqual(result["status"], "complete")
        self.assertEqual(result["tasks"][0]["status"], "unverified")

    def test_blocked_source_allows_independent_port_task(self):
        self.state["tasks"][0]["status"] = "blocked"
        self.state["tasks"][0]["next_action"] = "Obtain missing original assets"
        self.state["tasks"][1]["status"] = "todo"
        result = self.inspect()
        self.assertEqual([item["id"] for item in result["next"]], ["port"])
        self.assertEqual(result["blocked"][0]["next_action"], "Obtain missing original assets")

    def test_game_can_finish_unit_tasks_without_claiming_game_acceptance(self):
        self.state["scope"] = "game"
        for task in self.state["tasks"]: task["coverage"] = "unit"
        result = self.inspect()
        self.assertEqual(result["completed"], 3)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["missing_task_kinds"], ["compare", "export", "inspect", "port", "source"])

    def test_same_artifact_cannot_be_both_sides_of_comparison(self):
        evidence = self.state["tasks"][2]["evidence"]
        evidence[1] = {**evidence[0], "kind":"target-run"}
        self.assertEqual(self.inspect()["tasks"][2]["status"], "unverified")

    def test_invalid_graph_and_overlapping_projects(self):
        original = copy.deepcopy(self.state)
        for mutation in ["cycle", "unknown", "duplicate", "overlap", "empty", "schema"]:
            self.state = copy.deepcopy(original)
            if mutation == "cycle": self.state["tasks"][0]["depends_on"] = ["compare"]
            if mutation == "unknown": self.state["tasks"][0]["depends_on"] = ["missing"]
            if mutation == "duplicate": self.state["tasks"][1]["id"] = "source"
            if mutation == "overlap": self.state["target_root"] = str(self.source / "port")
            if mutation == "empty": self.state["tasks"] = []
            if mutation == "schema": self.state["schema_version"] = True
            with self.subTest(mutation=mutation), self.assertRaises(ValueError): self.inspect()


if __name__ == "__main__": unittest.main()
