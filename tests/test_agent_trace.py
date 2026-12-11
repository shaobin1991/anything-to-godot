import hashlib
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from collect_agent_trace import collect, load_plan, run, reported_workspace


def plan():
    return {"schema_version": 1, "scene": "res://main.tscn",
            "observations": {"position": {"path": ".", "property": "position"}},
            "samples": [{"steps": 0}, {"steps": 2, "inputs": [{"action": "right", "pressed": True}]},
                        {"steps": 3}, {"steps": 2, "inputs": [{"action": "right", "pressed": False}], "capture": True}]}


class Session:
    def __init__(self, fail=False, capture_steps=False):
        self.tick, self.position, self.held = 0, 0, False
        self.fail, self.capture_steps = fail, capture_steps
        self.calls = []

    def call(self, operation, params):
        self.calls.append((operation, params))
        if operation == "find":
            return {"handle": "root"}, None
        if operation == "get":
            return {"properties": {name: self.position for name in params["properties"]}}, None
        if operation == "set":
            self.position = params["value"]
        if operation == "input":
            self.held = params["pressed"]
        if operation == "step":
            if self.fail:
                raise RuntimeError("step failed")
            self.tick += params["steps"]
            self.position += params["steps"] * int(self.held)
            return {"advanced": params["steps"]}, None
        if operation == "status":
            return {"logical_tick": self.tick}, None
        if operation == "capture":
            self.tick += int(self.capture_steps)
            png = b"\x89PNG\r\n\x1a\nfixture"
            return {"sha256": hashlib.sha256(png).hexdigest()}, png
        return {}, None


class AgentTraceTests(unittest.TestCase):
    def test_batched_properties_pointer_order_and_initial_conditions(self):
        case = plan()
        case["initial"] = [{"path": ".", "property": "position", "value": 3}]
        case["observations"]["alias"] = {"path": ".", "property": "position"}
        case["samples"] = [{"steps": 1, "inputs": [{"x": 10, "y": 20, "pressed": True},
                                                   {"x": 10, "y": 20, "pressed": False}]}]
        session = Session(); metrics = {}
        with tempfile.TemporaryDirectory() as folder:
            frames, _ = collect(session, case, Path(folder), metrics)
        self.assertEqual(frames, [{"tick": 1, "position": 3, "alias": 3}])
        self.assertEqual([params["pressed"] for op, params in session.calls if op == "pointer"], [True, False])
        self.assertEqual(metrics["api_calls"], 7)
        self.assertGreater(metrics["response_json_bytes"], 0)
        case["initial"] = []; case["samples"] = [{"steps": 0}]
        case["observations"] = {"field" + str(i): {"path": ".", "property": "property" + str(i)} for i in range(32)}
        session = Session()
        with tempfile.TemporaryDirectory() as folder:
            collect(session, case, Path(folder))
        self.assertEqual([len(params["properties"]) for op, params in session.calls if op == "get"], [16, 16])

    def test_pointer_motion_validation_and_delivery(self):
        case = plan()
        case["samples"] = [{"steps": 1, "inputs": [{"x": 10, "y": 20, "pressed": True},
                                                   {"x": 100, "y": 80}, {"x": 10, "y": 20},
                                                   {"x": 10, "y": 20, "pressed": False}]}]
        session = Session()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "plan.json"
            path.write_text(json.dumps(case))
            collect(session, load_plan(path), Path(folder))
            self.assertEqual([params for op, params in session.calls if op == "pointer"], case["samples"][0]["inputs"])
            case["samples"][0]["inputs"] = [{"x": 10, "y": 20, "button": 1}]
            path.write_text(json.dumps(case))
            with self.assertRaises(ValueError):
                load_plan(path)

    def test_input_hold_release_and_capture_do_not_add_steps(self):
        with tempfile.TemporaryDirectory() as folder:
            frames, images = collect(Session(), plan(), Path(folder))
            self.assertEqual(frames, [{"tick": 0, "position": 0}, {"tick": 2, "position": 2},
                                      {"tick": 5, "position": 5}, {"tick": 7, "position": 5}])
            self.assertEqual(images[0]["tick"], 7)
            with self.assertRaisesRegex(RuntimeError, "Capture changed"):
                collect(Session(capture_steps=True), plan(), Path(folder))

    def test_reject_invalid_plans_before_engine_execution(self):
        bad = []
        for key, value in [("schema_version", True), ("physics_hz", 0), ("width", 32),
                           ("scene", "res://../main.tscn"), ("scene", "res://a//main.tscn"), ("extra", 1)]:
            candidate = plan(); candidate[key] = value; bad.append(candidate)
        for event in [{"action": "right", "pressed": 1}, {"action": "right", "pressed": True, "strength": float("inf")},
                      {"x": -1, "y": 10, "pressed": True}, {"x": 1, "y": 1, "pressed": True, "button": 4}]:
            candidate = plan(); candidate["samples"][1]["inputs"] = [event]; bad.append(candidate)
        candidate = plan(); candidate["samples"][1]["steps"] = 0; bad.append(candidate)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "plan.json"
            for candidate in bad:
                path.write_text(json.dumps(candidate), encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_plan(path)

    def test_failed_run_closes_session_invalidates_old_trace_and_cleans_scratch(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            engine, project = root / "engine", root / "project"
            (engine / "agent/tools").mkdir(parents=True)
            (engine / "agent/tools/scene_sessions.py").touch()
            project.mkdir(); (project / "project.godot").touch()
            editor = root / "editor.exe"; editor.write_bytes(b"editor")
            path = root / "plan.json"; path.write_text(json.dumps(plan()), encoding="utf-8")
            args = SimpleNamespace(engine_root=engine, editor=editor, project=project, plan=path, workspace=root / "out")
            api = SimpleNamespace(OUTPUT=root / "external")
            session = Session(fail=True)
            closed = []

            class Manager:
                def open(self, *args, **kwargs):
                    api.OUTPUT.mkdir(parents=True)
                    log = api.OUTPUT / "runtime.log"; log.write_text("diagnostic", encoding="utf-8")
                    session.rpc = SimpleNamespace(log_path=log)
                    return {"session_id": "test"}

                def get(self, identity):
                    return session

                def close_all(self):
                    closed.append(True)

            api.SceneSessions = Manager
            modules = {"scene_sessions": api, "project_files": SimpleNamespace(collect=lambda *args: {})}
            with patch.dict(sys.modules, modules), patch("collect_agent_trace.sys.platform", "win32"):
                result = run(args)
                self.assertEqual(result["status"], "failed")
                self.assertIn("step failed", result["error"])
                (args.workspace / "trace.json").write_text("stale")
                run(args)
                with patch("collect_agent_trace.importlib.import_module", side_effect=ImportError("API unavailable")):
                    missing = run(args)
                    self.assertEqual(missing["status"], "failed")
                    self.assertEqual(missing["error"], "API unavailable")
            self.assertEqual(len(closed), 2)
            self.assertEqual(api.OUTPUT, root / "external")
            self.assertFalse((args.workspace / "work").exists())
            self.assertFalse((args.workspace / "trace.json").exists())
            self.assertEqual(json.loads((args.workspace / "report.json").read_text())["status"], "failed")


class CleanupReportTests(unittest.TestCase):
    def test_partial_evidence_publication_fails_and_retains_published_trace(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            engine, project = root / 'engine', root / 'project'
            (engine / 'agent/tools').mkdir(parents=True)
            (engine / 'agent/tools/scene_sessions.py').touch()
            project.mkdir(); (project / 'project.godot').touch()
            editor = root / 'editor.exe'; editor.write_bytes(b'editor')
            path = root / 'plan.json'; path.write_text(json.dumps(plan()))
            args = SimpleNamespace(engine_root=engine, editor=editor, project=project, plan=path, workspace=root / 'out')
            api = SimpleNamespace(OUTPUT=root / 'external')
            session = Session()
            session.info = lambda: {'editor_sha256': hashlib.sha256(b'editor').hexdigest()}
            class Manager:
                def open(self, *args, **kwargs):
                    api.OUTPUT.mkdir(parents=True)
                    log = api.OUTPUT / 'runtime.log'; log.write_text('capture log')
                    session.rpc = SimpleNamespace(log_path=log)
                    return {'session_id': 'test'}
                def get(self, identity): return session
                def close_all(self): pass
            api.SceneSessions = Manager
            modules = {'scene_sessions': api, 'project_files': SimpleNamespace(collect=lambda *args: {})}
            original = Path.replace
            def publish(path, target):
                if path.name == 'captures.zip':
                    raise PermissionError('synthetic publication denied')
                return original(path, target)
            with patch.dict(sys.modules, modules), patch('collect_agent_trace.sys.platform', 'win32'), patch.object(Path, 'replace', publish):
                report = run(args)
            self.assertEqual(report['status'], 'failed')
            self.assertEqual(report['collection_status'], 'collected')
            self.assertIn('publication denied', report['error'])
            self.assertTrue((args.workspace / 'trace.json').is_file())
            self.assertFalse((args.workspace / 'captures.zip').exists())
            self.assertFalse((args.workspace / 'work').exists())
            self.assertEqual(json.loads((args.workspace / 'report.json').read_text())['status'], 'failed')

    def test_final_report_is_published_while_workspace_is_locked(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'capture'
            original = Path.write_text
            writes = []
            def checked(path, *args, **kwargs):
                if path == root / 'report.json':
                    self.assertTrue((root / '.lock').is_dir())
                    self.assertFalse((root / 'work').exists())
                    with self.assertRaises(FileExistsError):
                        with reported_workspace(root, (), {}):
                            self.fail('Second collector acquired a live lock')
                    writes.append(True)
                return original(path, *args, **kwargs)
            with patch.object(Path, 'write_text', checked):
                with reported_workspace(root, (), {'status': 'collected'}):
                    pass
            self.assertEqual(writes, [True])
            self.assertFalse((root / '.lock').exists())

    def test_completed_capture_is_durable_before_shutdown_failure_or_interruption(self):
        for failure in (PermissionError("cleanup denied"), SystemExit("host interrupted")):
            with self.subTest(failure=type(failure).__name__), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                engine, project = root / "engine", root / "project"
                (engine / "agent/tools").mkdir(parents=True)
                (engine / "agent/tools/scene_sessions.py").touch()
                project.mkdir(); (project / "project.godot").touch()
                editor = root / "editor.exe"; editor.write_bytes(b"editor")
                path = root / "plan.json"; path.write_text(json.dumps(plan()), encoding="utf-8")
                args = SimpleNamespace(engine_root=engine, editor=editor, project=project, plan=path, workspace=root / "out")
                api = SimpleNamespace(OUTPUT=root / "external")
                session = Session()
                session.info = lambda: {"editor_sha256": hashlib.sha256(b"editor").hexdigest()}
                owner = self

                class Manager:
                    def open(self, *unused, **kwargs):
                        checkpoint = json.loads((args.workspace / "report.json").read_text())
                        owner.assertEqual(checkpoint["phase"], "opening_session")
                        api.OUTPUT.mkdir(parents=True)
                        log = api.OUTPUT / "runtime.log"; log.write_text("capture log", encoding="utf-8")
                        session.rpc = SimpleNamespace(log_path=log)
                        return {"session_id": "test"}

                    def get(self, identity): return session

                    def close_all(self):
                        checkpoint = json.loads((args.workspace / "report.json").read_text())
                        owner.assertEqual(checkpoint["status"], "cleanup_pending")
                        owner.assertEqual(checkpoint["phase"], "closing_session")
                        owner.assertTrue((args.workspace / "trace.json").is_file())
                        owner.assertTrue((args.workspace / "captures.zip").is_file())
                        owner.assertEqual((args.workspace / "runtime.log").read_text(), "capture log")
                        raise failure

                api.SceneSessions = Manager
                modules = {"scene_sessions": api, "project_files": SimpleNamespace(collect=lambda *args: {})}
                with patch.dict(sys.modules, modules), patch("collect_agent_trace.sys.platform", "win32"):
                    if isinstance(failure, SystemExit):
                        with self.assertRaises(SystemExit): run(args)
                    else:
                        result = run(args)
                        self.assertEqual(result["status"], "failed")
                        self.assertEqual(result["session_cleanup"], "failed")
                        self.assertEqual(result["collection_status"], "collected")
                self.assertTrue((args.workspace / "captures.zip").exists())
                self.assertEqual(api.OUTPUT, root / "external")

    def test_failed_scratch_cleanup_preserves_collection_scope_but_fails_overall(self):
        from contextlib import contextmanager
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            @contextmanager
            def denied(*args, after_cleanup):
                work=root/"work";work.mkdir()
                yield work
                error = PermissionError("synthetic denied cleanup")
                after_cleanup(work, error)
                raise error
            report={"status":"collected", "session_cleanup":"completed"}
            with patch("collect_agent_trace.validation_workspace",denied):
                with self.assertRaises(PermissionError):
                    with reported_workspace(root, (), report): pass
            actual=json.loads((root/"report.json").read_text())
            self.assertEqual(actual["status"],"failed")
            self.assertEqual(actual["collection_status"],"collected")
            self.assertEqual(actual["scratch_cleanup"],"failed")
            self.assertEqual(actual["session_cleanup"],"completed")
            self.assertTrue((root/"work").exists())

    def test_silently_retained_scratch_cannot_report_overall_success(self):
        from contextlib import contextmanager
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            @contextmanager
            def retained(*args, after_cleanup):
                work=root/"work";work.mkdir()
                yield work
                after_cleanup(work, None)
            report={"status":"collected"}
            with patch("collect_agent_trace.validation_workspace",retained):
                with self.assertRaises(RuntimeError):
                    with reported_workspace(root, (), report): pass
            self.assertEqual(report["scratch_cleanup"],"retained")
            self.assertEqual(report["status"],"failed")


if __name__ == "__main__":
    unittest.main()
