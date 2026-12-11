"""Compare isolated original/target particle rotations, not full game rendering.

Requires optional Playwright and Pillow in the verification environment.
"""

from validation_inputs import validation_path

import argparse
import functools
import hashlib
import http.server
import json
from pathlib import Path
import subprocess
import threading


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def texture_metrics(source_project, native_hashes):
    from PIL import Image

    if not native_hashes:
        raise ValueError("Runtime texture pixel inventory must not be empty.")
    root = source_project.resolve(strict=True)
    results = []
    for resource, native_hash in native_hashes.items():
        if not resource.startswith("res://assets/"):
            raise ValueError("Unexpected runtime texture path.")
        source = (root / resource.removeprefix("res://")).resolve(strict=True)
        if not source.is_relative_to(root):
            raise ValueError("Runtime texture path escapes the source project.")
        with Image.open(source) as image:
            source_hash = hashlib.sha256(image.convert("RGBA").tobytes()).hexdigest()
        results.append({"resource": resource, "source_rgba8_sha256": source_hash,
                        "native_rgba8_sha256": native_hash, "passed": source_hash == native_hash})
    return results


def metrics(source, target):
    from PIL import ImageChops

    if source.size != (720, 1280) or target.size != source.size:
        raise ValueError("Both captures must be 720x1280.")
    before, after = source.convert("RGB"), target.convert("RGB")

    def foreground(image):
        red, green, blue = image.split()
        return ImageChops.lighter(ImageChops.lighter(red, green), blue).point(lambda value: 255 if value > 8 else 0)

    a, b = foreground(before), foreground(after)
    union_mask = ImageChops.lighter(a, b)
    intersection = ImageChops.darker(a, b).histogram()[255]
    union = union_mask.histogram()[255]
    if union < 100:
        raise ValueError("Controlled particle captures must not be empty.")
    histogram = ImageChops.difference(before, after).histogram(mask=union_mask)
    difference = sum((index % 256) * count for index, count in enumerate(histogram))
    return {"foreground_iou": intersection / union, "foreground_rgb_mae": difference / (3 * union)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["web", "source", "browser", "target", "godot", "output"]:
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--suite", choices=["rotations", "lifetime", "birth", "clock", "prewarm", "prewarm-clock", "prewarm-motion", "prewarm-gravity"], default="rotations")
    args = parser.parse_args()
    from PIL import Image
    from playwright.sync_api import sync_playwright

    repo = Path(__file__).resolve().parents[1]
    manifest = json.loads((validation_path('samples/creator-airplane/source.json')).read_text(encoding="utf-8"))
    output = args.output.resolve()
    if output.exists() or any(output.is_relative_to(p.resolve()) for p in [args.web, args.source, args.target]):
        raise ValueError("Output must be new and outside all input projects.")
    for name, expected in manifest["sha256"].items():
        if digest(args.source / name) != expected:
            raise ValueError(f"Pinned source mismatch: {name}")
    target_report = json.loads((args.target / "migration-report.json").read_text(encoding="utf-8"))
    if target_report["source_commit"] != manifest["commit"]:
        raise ValueError("Target must use the pinned tutorial source.")
    output.mkdir(parents=True)
    original = output / "original"
    original.mkdir()

    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *_args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(args.web.resolve())))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    errors, cases = [], []
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=str(args.browser), headless=True)
            try:
                page = browser.new_page(viewport={"width": 720, "height": 1280})
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(f"http://127.0.0.1:{server.server_port}/", wait_until="networkidle")
                page.evaluate("async () => { window.portCC = await System.import('cc'); }")
                page.wait_for_function("() => portCC.director.getScene()?.name === 'airplane'")
                initial = page.evaluate((repo / "tests/engine/creator_particle_render_probe.js").read_text(encoding="utf-8"))
                if initial["engine"] != "3.3.2":
                    raise ValueError("The original runtime must be Creator 3.3.2.")
                requested = []
                if args.suite == "rotations":
                    for mode in [0, 2]:
                        for name, angles in [("zero", [0, 0, 0]), ("x60", [60, 0, 0]), ("y60", [0, 60, 0]), ("z90", [0, 0, 90]), ("xyz", [20, 30, 40]), ("z270", [0, 0, 270]), ("large", [220, 230, 240]), ("negative", [-40, 100, -70])]:
                            requested.append({"name": f"mode{mode}-{name}", "render_mode": mode, "angles": angles})
                elif args.suite in ["lifetime", "clock"]:
                    for profile in ["flame", "sheet", "curve"]:
                        for steps in [6, 18, 39, 54]:
                            requested.append({"name": f"{profile}-step{steps}", "profile": profile, "suite": args.suite, "steps": steps, "render_mode": 2, "angles": [0, 0, 0]})
                elif args.suite in ["prewarm", "prewarm-clock", "prewarm-motion", "prewarm-gravity"]:
                    for profile in ["flame", "sheet", "curve"]:
                        for duration in [0.5, 2.5]:
                            for speed in [0.5, 1, 2]:
                                for steps in ([6, 18, 54] if args.suite == "prewarm-clock" else [0, 18] if args.suite in ["prewarm-motion", "prewarm-gravity"] else [0]):
                                    gravity = args.suite == "prewarm-gravity"
                                    requested.append({"name": f"{profile}-{args.suite}-{duration}-speed{speed}-step{steps}", "profile": profile, "suite": args.suite, "steps": steps, "start_speed": 2 if args.suite in ["prewarm-motion", "prewarm-gravity"] else 0, "gravity": 0.2 if gravity else 0, "front_camera": gravity, "duration": duration, "speed": speed, "lifetime": 4, "rate": 1.5, "render_mode": 0 if gravity else 2, "angles": [0, 0, 0]})
                else:
                    for profile in ["flame", "curve"]:
                        requested.append({"name": f"{profile}-birth", "profile": profile, "suite": "birth", "steps": 1, "render_mode": 2, "angles": [0, 0, 0]})
                for test in requested:
                    test["source_state"] = page.evaluate("test => portParticleRenderCase(test)", test)
                    page.evaluate("() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
                    page.screenshot(path=str(original / (test["name"] + ".png")))
                    cases.append(test)
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
    reference_path = output / "source-render.json"
    reference_path.write_text(json.dumps({"initial": initial, "cases": cases, "browser_errors": errors}, indent=2), encoding="utf-8")
    if errors:
        raise ValueError("Original runtime reported browser errors.")
    godot = args.godot.resolve()
    command = [godot.as_posix(), "--resolution", "180x320", "--fixed-fps", "60", "--path", args.target.resolve().as_posix(), "--script", (repo / "tests/engine/capture_creator_particle_render.gd").as_posix(), "--", "--reference", reference_path.as_posix(), "--output", (output / "target").as_posix()]
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    (output / "godot-stdout.log").write_text(result.stdout, encoding="utf-8")
    (output / "godot-stderr.log").write_text(result.stderr, encoding="utf-8")
    if result.returncode or "ERROR:" in result.stderr:
        raise ValueError("Target capture failed; inspect retained logs.")
    comparisons = []
    render_settings = json.loads((output / "target/render-settings.json").read_text(encoding="utf8"))
    texture_pixels = texture_metrics(args.source / "airplane", render_settings["particle_texture_rgba8_sha256"])
    for test in cases:
        before, after = original / (test["name"] + ".png"), output / "target" / (test["name"] + ".png")
        with Image.open(before) as source, Image.open(after) as target:
            comparison = metrics(source, target)
        comparison.update({"name": test["name"], "source_png_sha256": digest(before), "target_png_sha256": digest(after)})
        comparison["passed"] = comparison["foreground_iou"] >= 0.97 and comparison["foreground_rgb_mae"] <= 2
        comparisons.append(comparison)
    report = {"schema_version": 1, "suite": args.suite, "source_commit": manifest["commit"], "source_runtime": initial,
              "comparator_sha256": digest(Path(__file__)),
              "source_probe_sha256": digest(repo / "tests/engine/creator_particle_render_probe.js"),
              "target_capture_sha256": digest(repo / "tests/engine/capture_creator_particle_render.gd"),
              "web_script_sha256": {p.relative_to(args.web).as_posix(): digest(p) for p in sorted(args.web.rglob("*.js"))},
              "target_runtime_sha256": {name: digest(args.target / name) for name in ["project.godot", "creator_particles.gd", "creator_particle.gdshader", "scene-data.json", "Main.tscn"]},
              "target_render_settings": render_settings, "texture_pixels": texture_pixels,
              "thresholds": {"foreground_channel_cutoff": 8, "minimum_iou": 0.97, "maximum_foreground_rgb_mae": 2},
              "comparisons": comparisons, "scope": "Controlled rotation, birth, fixed-60-Hz clock, requested-age and prewarm alpha/sheet/size/angular rendering, including constant-speed/constant-gravity prewarm and resumed playback where selected; not variable-rate, arbitrary forces/random birth or full particle/game image equivalence"}
    report["passed"] = all(item["passed"] for item in comparisons + texture_pixels)
    (output / "comparison.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"cases": len(comparisons), "passed": sum(item["passed"] for item in comparisons),
                      "textures": len(texture_pixels), "passed_textures": sum(item["passed"] for item in texture_pixels)}))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
