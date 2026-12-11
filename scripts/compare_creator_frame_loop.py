"""Compare pinned tutorial opening or controlled-combat director/native frames.

Optional Playwright is required for the original browser runtime.
"""

from validation_inputs import validation_path

import argparse
import functools
import http.server
import json
from pathlib import Path
import subprocess
import threading

from compare_creator_particle_render import digest


def gameplay_trace(trace):
    return [{key: value for key, value in frame.items() if key != "cached_game_delta"}
            for frame in trace["frames"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["web", "source", "browser", "target", "godot", "output"]:
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--scenario", choices=["opening", "combat", "progression"], default="opening")
    args = parser.parse_args()
    from playwright.sync_api import sync_playwright

    repo = Path(__file__).resolve().parents[1]
    manifest = json.loads((validation_path('samples/creator-airplane/source.json')).read_text(encoding="utf-8"))
    output = args.output.resolve()
    if output.exists() or any(output.is_relative_to(path.resolve()) for path in [args.web, args.source, args.target]):
        raise ValueError("Output must be new and outside input projects.")
    for name, expected in manifest["sha256"].items():
        if digest(args.source / name) != expected:
            raise ValueError("Pinned source mismatch: " + name)
    target_report = json.loads((args.target / "migration-report.json").read_text(encoding="utf-8"))
    if target_report["source_commit"] != manifest["commit"]:
        raise ValueError("Target source commit does not match the tutorial.")
    output.mkdir(parents=True)

    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *_args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(args.web.resolve())))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    errors, runs = [], []
    try:
        with sync_playwright() as playwright:
            for index in range(2):
                browser = playwright.chromium.launch(executable_path=str(args.browser), headless=True)
                try:
                    page = browser.new_page(viewport={"width": 720, "height": 1280})
                    if args.scenario in ["combat", "progression"]:
                        page.add_init_script((repo / "tests/engine/creator_gameplay_random.js").read_text(encoding="utf-8"))
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    try:
                        page.goto(f"http://127.0.0.1:{server.server_port}/", wait_until="load", timeout=60000)
                        page.evaluate("async () => { window.portCC = await System.import('cc'); }")
                        page.wait_for_function("""() => {
                            const scene = portCC.director.getScene();
                            return scene?.name === 'airplane' && scene.getChildByName('Canvas')?.getComponent('UIMain')?.gameStart?.active;
                        }""")
                        trace = page.evaluate((repo / "tests/engine/creator_frame_loop_probe.js").read_text(encoding="utf-8"), {"scenario": args.scenario})
                        (output / f"original-{index + 1}.json").write_text(json.dumps(trace, indent=2), encoding="utf-8")
                        runs.append(trace)
                    finally:
                        page.close()
                finally:
                    browser.close()
    finally:
        server.shutdown()
        server.server_close()
        (output / "browser-errors.json").write_text(json.dumps(errors), encoding="utf-8")
    expected_frames = {"opening": 48, "combat": 480, "progression": 1500}[args.scenario]
    if errors or any(run["engine"] != "3.3.2" or run["ticks"] != expected_frames or len(run["frames"]) != expected_frames for run in runs):
        raise ValueError("Source engine/ticks/browser validation failed.")
    if gameplay_trace(runs[0]) != gameplay_trace(runs[1]):
        raise ValueError("Original gameplay did not repeat in fresh pages; inspect retained traces.")
    if runs[0]["random_calls"] != runs[1]["random_calls"]:
        raise ValueError("Original gameplay random call tape did not repeat.")
    if runs[0]["events"] != runs[1]["events"]:
        raise ValueError("Original input event tape did not repeat.")
    if runs[0]["physics"] != runs[1]["physics"]:
        raise ValueError("Original physics context did not repeat.")
    for run in runs:
        background = [0.0, -90.0]
        for frame in run["frames"]:
            background = [value + 10.0 / 60 for value in background]
            if background[0] > 90:
                background[0] = background[1] - 90
            elif background[1] > 90:
                background[1] = background[0] - 90
            if any(abs(actual - expected) > 1e-12 for actual, expected in zip(frame["background"], background)):
                raise ValueError("Original observed timer does not use the requested fixed step.")
        if args.scenario == "combat":
            if len(run["random_calls"]) != 14 or not any(frame["life"] == 0 for frame in run["frames"]) or not any(frame["score"] > 0 for frame in run["frames"]):
                raise ValueError("Controlled combat did not cover its expected enemy/contact/death path.")
        if args.scenario == "progression":
            frames = run["frames"]
            if (len(run["random_calls"]) != 27 or
                    [frames[i]["combination"] for i in [599, 600, 1199, 1200]] != [1, 2, 2, 3] or
                    [frames[i]["bullet_type"] for i in [795, 796, 1395, 1396]] != [1, 2, 2, 1] or
                    len([a for a in frames[780]["enemies"] if a["name"] == "plane02"]) != 5 or
                    len([a for a in frames[1263]["enemies"] if a["name"] == "plane03"]) != 7):
                raise ValueError("Progression did not cover its mode, both formation and actual H/M pickup boundaries.")
    reference = output / "original-1.json"
    command = [args.godot.resolve().as_posix(), "--headless", "--fixed-fps", "60", "--path", args.target.resolve().as_posix(),
               "--script", (repo / "tests/engine/compare_creator_frame_loop.gd").as_posix(), "--", "--reference", reference.as_posix(),
               "--output", (output / "target.json").as_posix()]
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=45)
    (output / "godot-stdout.log").write_text(result.stdout, encoding="utf-8")
    (output / "godot-stderr.log").write_text(result.stderr, encoding="utf-8")
    if not (output / "target.json").is_file():
        raise ValueError("Native comparison produced no report; inspect retained Godot logs.")
    target = json.loads((output / "target.json").read_text(encoding="utf-8"))
    passed = result.returncode == 0 and not result.stderr and not target["failures"] and target["native_process_frames"] == expected_frames
    report = {"schema_version": 1, "passed": passed, "checks": target["checks"], "source_repeated": True,
              "source_commit": manifest["commit"], "numeric_tolerance": target["numeric_tolerance"],
              "maximum_numeric_error": target["maximum_numeric_error"], "source_frames": expected_frames, "scenario": args.scenario,
              "controlled_random_calls": len(runs[0]["random_calls"]), "native_random_calls": target["random_calls"],
              "source_physics": runs[0]["physics"], "target_physics": target["physics"],
              "native_process_frames": target["native_process_frames"], "source_sha256": [digest(output / f"original-{i}.json") for i in [1, 2]],
              "script_sha256": {name: digest(repo / name) for name in ["scripts/compare_creator_frame_loop.py", "tests/engine/creator_frame_loop_probe.js", "tests/engine/creator_gameplay_random.js", "tests/engine/compare_creator_frame_loop.gd"]},
              "web_sha256": {p.relative_to(args.web).as_posix(): digest(p) for p in sorted(args.web.rglob("*.js"))},
              "target_sha256": {name: digest(args.target / name) for name in ["game.gd", "actor.gd", "Main.tscn"]},
              "scope": target["scope"]}
    (output / "comparison.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"passed": passed, "checks": target["checks"], "maximum_numeric_error": target["maximum_numeric_error"]}))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
