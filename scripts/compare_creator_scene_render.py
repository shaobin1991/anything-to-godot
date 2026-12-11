"""Compare pinned tutorial scene images in controlled, automatic-animation or live diagnostic modes."""

from validation_inputs import validation_path

import argparse
import functools
import http.server
import json
import math
from pathlib import Path
import subprocess
import threading

from compare_creator_particle_render import digest


REGIONS = {"full": (0, 0, 720, 1280), "hud": (0, 0, 720, 160),
           "player": (220, 720, 520, 1040), "scene": (0, 160, 720, 720)}
TEXT_REGIONS = {"menu": (230,990,490,1050), "opening": (88,20,245,85),
                "digits": (88,20,245,85), "settlement": (310,465,410,560)}
for _name in ["settlement-start", "settlement-middle", "settlement-end"]:
    TEXT_REGIONS[_name] = TEXT_REGIONS["settlement"]


def unit_random_value(text):
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError("Particle random input must be a number in [0,1)") from None
    if not math.isfinite(value) or not 0 <= value < 1:
        raise argparse.ArgumentTypeError("Particle random input must be in [0,1)")
    return value


def animation_metrics(source, target):
    native = {entry["path"]: entry for entry in target}
    results = []
    for entry in source:
        if not entry["active"] or entry["time"] is None:
            continue
        actual = native.get(entry["path"], {})
        valid = actual.get("clip") == entry["clip"] and all(
            type(value) in (int, float) and math.isfinite(value)
            for value in [entry["time"], entry["duration"], actual.get("time"), actual.get("duration")])
        error = None
        if valid and entry["duration"] > 0 and abs(entry["duration"] - actual["duration"]) <= 0.00002:
            expected = entry["time"] % entry["duration"] if entry["loop"] else min(entry["time"], entry["duration"])
            error = abs(expected - actual["time"])
            if entry["loop"]:
                error = min(error, abs(error - entry["duration"]))
        results.append({"path": entry["path"], "clip": entry["clip"], "time_error": error,
                        "passed": error is not None and error <= 0.00002})
    return {"checks": results, "passed": bool(results) and all(test["passed"] for test in results)}


def text_ink_counts(source, target, name):
    from PIL import ImageChops

    def count(image):
        red, green, blue = image.convert("RGB").crop(TEXT_REGIONS[name]).split()
        return sum(ImageChops.darker(ImageChops.darker(red,green),blue).histogram()[221:])
    before, after = count(source), count(target)
    return {"source":before,"target":after,"passed":before >= 50 and max(50,before*0.7) <= after <= before*1.4}


def render_settings_match(cases, native):
    return bool(cases) and native.get("configured_msaa_3d_samples") == 4 and all(
        test["state"]["graphics"]["samples"] == 4 and
        test["state"]["graphics"]["context_attributes"]["antialias"] is True for test in cases)


def snapshots_match(expected, actual):
    if isinstance(expected, dict):
        if not isinstance(actual, dict) or expected.keys() != actual.keys():
            return False
        return all(snapshots_match(value, actual[key]) and (key not in ["score", "bullets"] or value == actual[key])
                   for key, value in expected.items())
    if isinstance(expected, list):
        return isinstance(actual, list) and len(expected) == len(actual) and all(snapshots_match(a, b) for a, b in zip(expected, actual))
    if isinstance(expected, bool):
        return type(actual) is bool and expected == actual
    if isinstance(expected, (int, float)):
        return type(actual) in [int, float] and math.isfinite(expected) and math.isfinite(actual) and abs(expected - actual) <= 0.00002
    return type(expected) is type(actual) and expected == actual


def image_metrics(source, target):
    from PIL import ImageChops

    if source.size != (720, 1280) or target.size != source.size:
        raise ValueError("Both captures must be 720x1280")
    before, after = source.convert("RGB"), target.convert("RGB")
    if any(max(channel[1] - channel[0] for channel in image.getextrema()) < 32 for image in [before, after]):
        raise ValueError("Empty/flat scene capture")
    result = {}
    for name, box in REGIONS.items():
        diff = ImageChops.difference(before.crop(box), after.crop(box))
        count = diff.width * diff.height
        hist = diff.histogram()
        mae = sum((index % 256) * value for index, value in enumerate(hist)) / (3 * count)
        red, green, blue = diff.split()
        maximum = ImageChops.lighter(ImageChops.lighter(red, green), blue)
        bad = sum(maximum.histogram()[17:]) / count
        result[name] = {"rgb_mae": mae, "fraction_channel_error_over_16": bad, "passed": mae <= 2 and bad <= 0.01}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["web", "source", "browser", "target", "godot", "output"]:
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--mode", choices=["controlled", "animation", "live"], default="controlled",
                        help="Automatic modes restart visuals before recorded frames; live particle births remain uncontrolled")
    parser.add_argument("--particle-random", type=unit_random_value, help="Live diagnostic only: fixed uniform particle input, not a portable RNG seed")
    args = parser.parse_args()
    if args.particle_random is not None and args.mode != "live":
        parser.error("--particle-random requires --mode live")
    from PIL import Image, ImageChops
    from playwright.sync_api import sync_playwright

    repo = Path(__file__).resolve().parents[1]
    manifest = json.loads((validation_path('samples/creator-airplane/source.json')).read_text(encoding="utf8"))
    output = args.output.resolve()
    if output.exists() or any(output.is_relative_to(p.resolve()) for p in [args.web, args.source, args.target]):
        raise ValueError("Output must be new and outside inputs")
    for name, expected in manifest["sha256"].items():
        if digest(args.source / name) != expected:
            raise ValueError("Pinned source mismatch: " + name)
    if json.loads((args.target / "migration-report.json").read_text(encoding="utf8"))["source_commit"] != manifest["commit"]:
        raise ValueError("Target source commit mismatch")
    if args.particle_random is not None and json.loads((args.target / "scene-data.json").read_text(encoding="utf8")).get("source_creator_version") != "3.3.2":
        raise ValueError("Fixed particle inputs require the source-versioned birth sampler")
    output.mkdir(parents=True)
    original = output / "original"
    original.mkdir()
    host = (args.web / "index.html").read_text(encoding="utf8")
    if 'width: 1280px; height: 960px;' not in host or 'width="1280" height="960"' not in host:
        raise ValueError("Unexpected pinned desktop HTML host")
    host = host.replace('width: 1280px; height: 960px;', 'width: 720px; height: 1280px;').replace('width="1280" height="960"', 'width="720" height="1280"')
    host = host.replace('</head>', '<style>body{margin:0;padding:0;overflow:hidden}#GameDiv{position:absolute;left:0;top:0;border:0!important;border-radius:0!important;margin:0!important}.header,.footer{display:none}</style></head>')
    (output / "normalized-host.html").write_text(host,encoding="utf8")

    class Handler(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path.split("?")[0] in ["/", "/index.html"]:
                data = host.encode("utf8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            else:
                super().do_GET()

        def log_message(self, *_args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(args.web.resolve())))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    errors, cases = [], []
    requested = [("menu", 0), ("opening", 48), ("digits", 48), ("settlement", 303)] if args.mode == "controlled" else [
        ("menu", 120), ("opening", 48), ("settlement-start", 303), ("settlement-middle", 327), ("settlement-end", 351)]
    try:
        with sync_playwright() as playwright:
            for name, ticks in requested:
                browser = playwright.chromium.launch(executable_path=str(args.browser), headless=True)
                try:
                    page = browser.new_page(viewport={"width":720,"height":1280})
                    init = (repo / "tests/engine/creator_particle_birth_random.js").read_text(encoding="utf8") if args.particle_random is not None else ""
                    if name.startswith("settlement"):
                        init += "\n" + (repo / "tests/engine/creator_gameplay_random.js").read_text(encoding="utf8")
                    if init: page.add_init_script(init)
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    page.goto(f"http://127.0.0.1:{server.server_port}/", wait_until="load", timeout=60000)
                    page.evaluate("async () => { window.portCC = await System.import('cc'); }")
                    page.wait_for_function("() => portCC.director.getScene()?.getChildByName('Canvas')?.getComponent('UIMain')?.gameStart?.active")
                    probe = (repo / "tests/engine/creator_scene_render_probe.js").read_text(encoding="utf8")
                    if args.particle_random is not None:
                        page.evaluate("value=>Object.assign(window.portBirthRandom,{active:true,scope:'particle',tape:[value],draws:[],index:0})", args.particle_random)
                    if args.mode != "controlled":
                        page.evaluate(probe, {"mode": args.mode, "reset": True})
                    trace = {"ticks":0,"events":[]}
                    if name != "menu":
                        options = {"scenario":"combat", "frame_count":ticks} if name.startswith("settlement") else {"scenario":"opening"}
                        trace = page.evaluate((repo / "tests/engine/creator_frame_loop_probe.js").read_text(encoding="utf8"), options)
                    else:
                        page.evaluate("() => {portCC.director.pause();const s=portCC.director.getScene();s.getChildByName('movingSceneBg').getComponent('MovingSceneBg')._init();}")
                        if ticks:
                            page.evaluate("ticks => {for(let i=0;i<ticks;i++){portCC.director.resume();portCC.director.tick(1/60);portCC.director.pause();}}", ticks)
                            trace["ticks"] = ticks
                    if name == "digits":
                        page.evaluate("() => {portCC.director.getScene().getChildByName('gameManager').getComponent('GameManager').gameScore.string='0123456789';}")
                    state = page.evaluate(probe, {"mode": args.mode,"particle_random":args.particle_random})
                    if state["engine"] != "3.3.2":
                        raise ValueError("Expected Creator 3.3.2")
                    page.evaluate("() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
                    page.screenshot(path=str(original / (name + ".png")))
                    if name.startswith("settlement") and (state["life"] != 0 or not state["pages"][2]):
                        raise ValueError("Expected actual contact-driven game over")
                    case = {"name":name,"mode":args.mode,"ticks":trace["ticks"],"events":trace["events"],"random_calls":trace.get("random_calls", []),"state":state}
                    if args.particle_random is not None: case["particle_random"] = args.particle_random
                    if name == "digits": case["label_text"] = "0123456789"
                    cases.append(case)
                finally:
                    browser.close()
    finally:
        server.shutdown()
        server.server_close()
        (output / "browser-errors.json").write_text(json.dumps(errors),encoding="utf8")
    reference = output / "source.json"
    reference.write_text(json.dumps({"cases":cases,"errors":errors},indent=2),encoding="utf8")
    if errors:
        raise ValueError("Source browser errors")
    result = subprocess.run([args.godot.resolve().as_posix(),"--resolution","180x320","--fixed-fps","60","--path",args.target.resolve().as_posix(),"--script",(repo / "tests/engine/capture_creator_scene_render.gd").as_posix(),"--","--reference",reference.as_posix(),"--output",(output / "target").as_posix()],capture_output=True,text=True,encoding="utf8",errors="replace",timeout=120)
    (output / "godot-stdout.log").write_text(result.stdout,encoding="utf8")
    (output / "godot-stderr.log").write_text(result.stderr,encoding="utf8")
    if result.returncode or result.stderr:
        raise ValueError("Native capture failed; inspect retained logs")
    native = json.loads((output / "target/capture.json").read_text(encoding="utf8"))
    comparisons = []
    for test in cases:
        name = test["name"]
        before, after = Image.open(original / (name + ".png")), Image.open(output / "target" / (name + ".png"))
        measurements = image_metrics(before, after)
        ink = text_ink_counts(before, after, name)
        ImageChops.difference(before.convert("RGB"), after.convert("RGB")).point(lambda v:min(v*4,255)).save(output / (name + "-difference.png"))
        snapshot = {key:test["state"][key] for key in ["player","pages","score","bullets","background","life","hud_score","settlement_score"]}
        state_equal = snapshots_match(snapshot,native["snapshots"][name])
        clocks = animation_metrics(test["state"]["animations"], native["visual_details"][name]["animations"]) if args.mode != "controlled" else {"passed":True,"checks":[]}
        random_control = args.particle_random is None or (test["state"]["controls"].get("particle_random") == args.particle_random and
            test["state"]["controls"].get("particle_random_draws",0) > 0 and native["visual_details"][name].get("particle_random") == args.particle_random and native["visual_details"][name].get("particle_random_draws",0) > 0)
        comparisons.append({"name":name,"regions":measurements,"text_ink":ink,"state_matches":state_equal,"animation_clocks":clocks,"random_control_applied":random_control,"passed":state_equal and clocks["passed"] and random_control and ink["passed"] and all(m["passed"] for m in measurements.values())})
    graphics_match = render_settings_match(cases, native["graphics"])
    passed = graphics_match and all(case["passed"] for case in comparisons)
    report = {"schema_version":1,"passed":passed,"cases":comparisons,"source_commit":manifest["commit"],"controls":cases[0]["state"]["controls"],"native_capture":native,"scope":"Particles disabled; background clips at zero and settlement clip at 0.8 seconds; not full-game visual parity","script_sha256":{name:digest(repo / name) for name in ["scripts/compare_creator_scene_render.py","tests/engine/creator_scene_render_probe.js","tests/engine/capture_creator_scene_render.gd","tests/engine/creator_frame_loop_probe.js"]},"target_sha256":{name:digest(args.target / name) for name in ["project.godot","Main.tscn","game.gd","actor.gd","scene-data.json"]},"image_sha256":{p.relative_to(output).as_posix():digest(p) for p in output.rglob("*.png")}}
    report["web_sha256"] = {p.relative_to(args.web).as_posix():digest(p) for p in sorted(args.web.rglob("*.js"))}
    report["mode"] = args.mode
    report["particle_random"] = args.particle_random
    if args.particle_random is not None:
        report["script_sha256"]["tests/engine/creator_particle_birth_random.js"] = digest(repo / "tests/engine/creator_particle_birth_random.js")
    if args.mode != "controlled":
        report["scope"] = "Five automatic-animation snapshots after explicit visual restart; " + (
            "particles enabled with uncontrolled births; diagnostic, not full-game acceptance" if args.mode == "live" else "particles disabled; not full-game acceptance")
        if args.particle_random is not None:
            report["scope"] = "Five live snapshots with fixed uniform particle input; gameplay random decisions separately controlled; diagnostic, not arbitrary-seed/full-game acceptance"
    report["normalized_host_sha256"] = digest(output / "normalized-host.html")
    report["source_reference_sha256"] = digest(reference)
    report["source_graphics"] = {test["name"]:test["state"]["graphics"] for test in cases}
    report["render_settings_match"] = graphics_match
    report["label_font_files_sha256"] = {p.relative_to(args.target).as_posix():digest(p) for p in (args.target / "label-fonts").glob("*") if p.suffix in [".fnt", ".png", ".res", ".json"]}
    for name in ["creator_baked_label.gd", "creator_clamped_label.gd", "creator_unlit.gdshader", "creator_animation_player.gd", "creator_particles.gd", "creator_particle.gdshader"]:
        if (args.target / name).exists():
            report["target_sha256"][name] = digest(args.target / name)
    (output / "comparison.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    print(json.dumps({"passed":passed,"cases":comparisons}))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
