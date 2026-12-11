"""Compare fixed-input Creator particle parameters with the native adapter, without rendering."""

from validation_inputs import validation_path

import argparse
import functools
import http.server
import json
from pathlib import Path
import subprocess
import threading

from compare_creator_particle_render import digest


def main(source_probe="tests/engine/creator_particle_birth_probe.js", native_probe="tests/engine/compare_creator_particle_births.gd", entry_script=None, graphical=False, description=None):
    parser = argparse.ArgumentParser(description=description or __doc__)
    for name in ["web", "source", "browser", "target", "godot", "output"]:
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    from playwright.sync_api import sync_playwright

    repo = Path(__file__).resolve().parents[1]
    manifest = json.loads((validation_path('samples/creator-airplane/source.json')).read_text(encoding="utf8"))
    output = args.output.resolve()
    if output.exists() or any(output.is_relative_to(p.resolve()) for p in [args.web,args.source,args.target]):
        raise ValueError("Output must be new and outside all input projects")
    for name, expected in manifest["sha256"].items():
        if digest(args.source / name) != expected:
            raise ValueError("Pinned source mismatch: " + name)
    if json.loads((args.target / "migration-report.json").read_text(encoding="utf8"))["source_commit"] != manifest["commit"]:
        raise ValueError("Target source commit mismatch")
    if json.loads((args.target / "scene-data.json").read_text(encoding="utf8")).get("source_creator_version") != "3.3.2":
        raise ValueError("Target requires the Creator 3.3.2 birth sampling policy; prepare a fresh target")
    output.mkdir(parents=True)

    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*_args): pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(args.web.resolve())))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    errors=[]
    try:
        with sync_playwright() as playwright:
            browser=playwright.chromium.launch(executable_path=str(args.browser),headless=True)
            try:
                page=browser.new_page(viewport={"width":720,"height":1280})
                page.on("pageerror",lambda error:errors.append(str(error)))
                page.add_init_script((repo / "tests/engine/creator_particle_birth_random.js").read_text(encoding="utf8"))
                page.goto(f"http://127.0.0.1:{server.server_port}/",wait_until="networkidle")
                page.evaluate("async()=>{window.portCC=await System.import('cc')}")
                page.wait_for_function("()=>portCC.director.getScene()?.name==='airplane'")
                reference=page.evaluate((repo / source_probe).read_text(encoding="utf8"))
            finally:
                browser.close()
    finally:
        server.shutdown();server.server_close()
    reference.update({"schema_version":1,"source_commit":manifest["commit"],"browser_errors":errors})
    reference_path=output / "source.json"
    reference_path.write_text(json.dumps(reference,indent=2),encoding="utf8")
    if errors: raise ValueError("Source browser errors; inspect retained reference")
    native=output / "native.json"
    mode = ["--resolution", "180x320", "--fixed-fps", "60"] if graphical else ["--headless"]
    command=[str(args.godot.resolve()),*mode,"--path",str(args.target.resolve()),"--script",str(repo / native_probe),"--","--reference",str(reference_path),"--output",str(native)]
    result=subprocess.run(command,capture_output=True,text=True,encoding="utf8",errors="replace",timeout=90)
    (output / "godot-stdout.log").write_text(result.stdout,encoding="utf8")
    (output / "godot-stderr.log").write_text(result.stderr,encoding="utf8")
    if not native.exists() or result.stderr:
        raise ValueError("Native particle comparison failed; inspect retained logs")
    report=json.loads(native.read_text(encoding="utf8"))
    report.update({"source_commit":manifest["commit"],"source_sha256":digest(reference_path),
        "tool_sha256":{name:digest(repo/name) for name in ["scripts/compare_creator_particle_births.py","tests/engine/creator_particle_birth_random.js",source_probe,native_probe]},
        "target_sha256":{name:digest(args.target/name) for name in ["project.godot","Main.tscn","scene-data.json","creator_particles.gd"]},
        "web_sha256":{p.relative_to(args.web).as_posix():digest(p) for p in sorted(args.web.rglob("*.js"))}})
    if entry_script:
        path=Path(entry_script).resolve()
        report["tool_sha256"][path.relative_to(repo).as_posix()]=digest(path)
    (output / "comparison.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    print(json.dumps({key:report[key] for key in ["passed","cases","checks","maximum_error","failures"]}))
    return 0 if result.returncode == 0 and report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
