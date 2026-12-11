import unittest
from test_cli import ROOT
import sys

sys.path.insert(0, str(ROOT / "src"))
from anything_to_godot.creator_animation import evaluate_curve, bake_clip


class CreatorAnimationTests(unittest.TestCase):
    def test_clip_retains_native_curve_data_without_aliasing_and_marks_constant_fallback(self):
        curve = {"__type__": "cc.RealCurve", "_times": [0, 1],
                 "_values": [{"value": 0, "interpolationMode": 2, "rightTangent": 3}, {"value": 1, "interpolationMode": 0}]}
        empty = {"_times": [], "_values": []}
        document = [{"__type__": "cc.AnimationClip", "_name": "fixture", "wrapMode": 1, "_duration": 1, "_tracks": [{"__id__": 1}]},
                    {"__type__": "cc.animation.VectorTrack", "_binding": {"path": {"__id__": 2}}, "_channels": [{"__id__": 3}, {"__id__": 5}, {"__id__": 7}], "_nComponents": 3},
                    {"_paths": ["position"]}, {"_curve": {"__id__": 4}}, curve,
                    {"_curve": {"__id__": 6}}, empty, {"_curve": {"__id__": 8}}, empty]
        track = bake_clip(document)["tracks"][0]
        self.assertTrue(track["native_bezier"])
        self.assertEqual(track["source_curve"]["_values"][0]["rightTangent"], 3)
        track["source_curve"]["_values"][0]["value"] = 99
        self.assertEqual(curve["_values"][0]["value"], 0)
        curve["_values"][0]["interpolationMode"] = 1
        self.assertFalse(bake_clip(document)["tracks"][0]["native_bezier"])

    def test_linear_constant_and_unweighted_hermite(self):
        curve = {"_times": [0, 2], "_values": [{"value": 0, "interpolationMode": 0}, {"value": 4}]}
        self.assertEqual(evaluate_curve(curve, 0.5), 1)
        self.assertEqual(evaluate_curve(curve, -2), 0)
        self.assertEqual(evaluate_curve(curve, 3), 4)
        curve["_values"][0]["interpolationMode"] = 1
        self.assertEqual(evaluate_curve(curve, 1.99), 0)
        self.assertEqual(evaluate_curve(curve, 2), 4)
        curve["_values"][0].update(interpolationMode=2, rightTangent=2)
        curve["_values"][1]["leftTangent"] = 2
        self.assertAlmostEqual(evaluate_curve(curve, 0.5), 1)
        curve["_values"][0]["rightTangent"] = 0
        curve["_values"][1]["leftTangent"] = 0
        self.assertAlmostEqual(evaluate_curve(curve, 0.5), 0.625)

    def test_rejects_unknown_tangents_and_nonfinite_or_unsorted_keys(self):
        curve = {"_times": [0, 1], "_values": [{"value": 0, "tangentWeightMode": 1}, {"value": 1}]}
        with self.assertRaisesRegex(ValueError, "Weighted"):
            evaluate_curve(curve, 0.5)
        curve["_values"][0]["tangentWeightMode"] = 0
        curve["_times"] = [1, 0]
        with self.assertRaisesRegex(ValueError, "increasing"):
            evaluate_curve(curve, 0.5)
        curve["_times"] = [0, 1]
        curve["_values"][1]["value"] = float("nan")
        with self.assertRaisesRegex(ValueError, "Non-finite"):
            evaluate_curve(curve, 0.5)
