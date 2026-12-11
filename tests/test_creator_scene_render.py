"""Controlled scene image gates must detect foreground changes above a busy background."""

import sys
import argparse
import unittest
from test_cli import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
from compare_creator_scene_render import image_metrics, snapshots_match, text_ink_counts, render_settings_match, animation_metrics, unit_random_value

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None


@unittest.skipIf(Image is None, "Optional Pillow verification dependency is not installed")
class CreatorSceneRenderTests(unittest.TestCase):
    def test_fixed_particle_input_rejects_nonfinite_and_out_of_range_values(self):
        self.assertEqual(unit_random_value("0.5"),0.5)
        self.assertEqual(unit_random_value("0"),0)
        for value in ["nan","inf","-0.1","1","word"]:
            with self.assertRaises(argparse.ArgumentTypeError): unit_random_value(value)

    def test_animation_clock_guard_wraps_loops_and_rejects_frame_offset_or_missing_clip(self):
        source = [{"path":"stone","clip":"spin","active":True,"time":5.0,"duration":3.0,"loop":True}]
        native = [{"path":"stone","clip":"spin","time":2.0,"duration":3.0}]
        self.assertTrue(animation_metrics(source,native)["passed"])
        for patch in [{"time":2.0+1/60},{"clip":"wrong"},{"duration":4.0},{"time":float("nan")}]:
            self.assertFalse(animation_metrics(source,[{**native[0],**patch}])["passed"])
        self.assertFalse(animation_metrics(source,[])["passed"])
        self.assertFalse(animation_metrics([],[])["passed"])
        source[0].update(time=6.0)
        native[0].update(time=0.0)
        self.assertTrue(animation_metrics(source,native)["passed"])
        source[0].update(time=0.9,duration=0.8,loop=False)
        native[0].update(time=0.8,duration=0.8)
        self.assertTrue(animation_metrics(source,native)["passed"])

    def test_render_baseline_rejects_missing_or_mismatched_antialiasing(self):
        source = [{"state":{"graphics":{"samples":4,"context_attributes":{"antialias":True}}}}]
        self.assertTrue(render_settings_match(source,{"configured_msaa_3d_samples":4}))
        self.assertFalse(render_settings_match(source,{"configured_msaa_3d_samples":0}))
        self.assertFalse(render_settings_match(source,{"msaa_3d_mode":2}))
        self.assertFalse(render_settings_match([],{"configured_msaa_3d_samples":4}))
        source[0]["state"]["graphics"]["context_attributes"]["antialias"] = 1
        self.assertFalse(render_settings_match(source,{"configured_msaa_3d_samples":4}))

    def test_small_missing_hud_text_is_rejected_even_if_region_average_passes(self):
        missing = Image.new("RGB",(720,1280),(5,30,70))
        ImageDraw.Draw(missing).rectangle((0,0,40,1280),fill=(10,90,150))
        source = missing.copy()
        ImageDraw.Draw(source).rectangle((92,42,104,63),fill="white")
        self.assertTrue(image_metrics(source,missing)["hud"]["passed"])
        self.assertTrue(text_ink_counts(source,source,"opening")["passed"])
        self.assertFalse(text_ink_counts(source,missing,"opening")["passed"])

    def test_state_guard_rejects_type_count_and_position_errors(self):
        source = {"pages":[True,False],"player":[5,0,17.5]}
        self.assertTrue(snapshots_match(source,{"pages":[True,False],"player":[5.000001,0,17.5]}))
        for wrong in [{"pages":[1,False],"player":[5,0,17.5]},
                      {"pages":[True],"player":[5,0,17.5]},
                      {"pages":[True,False],"player":[6,0,17.5]},
                      {"pages":[True,False],"player":[float("nan"),0,17.5]}]:
            self.assertFalse(snapshots_match(source,wrong))
        self.assertFalse(snapshots_match({"score":1,"bullets":4},{"score":1.000001,"bullets":4}))

    def test_regions_reject_missing_shifted_and_recolored_objects(self):
        background = Image.new("RGB", (720,1280), (5,30,70))
        ImageDraw.Draw(background).rectangle((0,0,40,1280),fill=(10,90,150))
        source = background.copy()
        ImageDraw.Draw(source).rectangle((300,800,400,950),fill=(230,40,40))
        self.assertTrue(all(r["passed"] for r in image_metrics(source,source).values()))
        self.assertFalse(image_metrics(source,background)["player"]["passed"])
        for box,color in [((350,800,450,950),(230,40,40)),((300,800,400,950),(40,230,40))]:
            wrong = background.copy()
            ImageDraw.Draw(wrong).rectangle(box,fill=color)
            self.assertFalse(image_metrics(source,wrong)["player"]["passed"])

    def test_empty_and_wrong_resolution_are_rejected(self):
        empty = Image.new("RGB",(720,1280))
        with self.assertRaisesRegex(ValueError,"Empty"):
            image_metrics(empty,empty)
        with self.assertRaisesRegex(ValueError,"720x1280"):
            image_metrics(empty,Image.new("RGB",(360,640)))
