import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from contextlib import redirect_stderr
import io

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from compare_gameplay_trace import compare, main


class GameplayTraceTests(unittest.TestCase):
    def run_comparison(self, expected, actual, **kwargs):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name, frames in [("source", expected), ("target", actual)]:
                (root / name).write_text(json.dumps({"frames": frames}))
            return compare(root / "source", root / "target", **kwargs)

    def test_json_number_representation_does_not_change_enum_or_array_values(self):
        self.assertTrue(self.run_comparison([{"cells": [0, 1], "pending": True}],
            [{"cells": [0.0, 1.0], "pending": True}])["passed"])
        self.assertFalse(self.run_comparison([{"pending": True}], [{"pending": 1}])["passed"])

    def test_numeric_tolerance_does_not_hide_discrete_game_events(self):
        result = self.run_comparison([{"position": [1.0], "score": 0}],
            [{"position": [1.00001], "score": 1}], approximate=["position"], tolerance=0.00002)
        self.assertFalse(result["passed"])
        self.assertEqual(result["differences"], 1)
        self.assertEqual(result["first_differences"][0]["path"], "frames[0].score")

    def test_missing_reordered_or_extra_observations_fail(self):
        self.assertFalse(self.run_comparison([{"event": "hit"}, {"event": "score"}],
            [{"event": "score"}, {"event": "hit"}])["passed"])
        self.assertFalse(self.run_comparison([{"value": 1}], [{"value": 1}, {"value": 2}])["passed"])
        self.assertFalse(self.run_comparison([{"value": 1}], [{"other": 1}])["passed"])

    def test_invalid_trace_and_tolerance_configuration_fail(self):
        for kwargs in [{"tolerance": -1}, {"tolerance": float("nan")}, {"approximate": ["missing"]}]:
            with self.assertRaises(ValueError):
                self.run_comparison([{"value": 1}], [{"value": 1}], **kwargs)
        with self.assertRaises(ValueError):
            self.run_comparison([], [])
        with self.assertRaises(ValueError):
            self.run_comparison([{"value": float("inf")}], [{"value": 0}])

    def test_cli_preserves_existing_output_and_rejects_self_comparison(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source, target, output = [root / name for name in ("source", "target", "output")]
            source.write_text('{"frames":[{"score":0}]}')
            target.write_text(source.read_text())
            output.write_text("user result")
            for right in (source, target):
                with patch.object(sys, "argv", ["compare", "--source", str(source), "--target", str(right), "--output", str(output)]), redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as error:
                        main()
                    self.assertNotEqual(error.exception.code, 0)
            self.assertEqual(output.read_text(), "user result")


if __name__ == "__main__":
    unittest.main()
