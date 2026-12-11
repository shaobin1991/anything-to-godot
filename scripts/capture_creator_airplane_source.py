"""Capture a bounded behavior oracle from an independently built official tutorial."""

from validation_inputs import validation_path

import argparse
import functools
import hashlib
import http.server
import json
from pathlib import Path
import threading


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--web", required=True, type=Path)
    parser.add_argument("--source", required=True, type=Path, help="Pinned tutorial repository root")
    parser.add_argument("--browser", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    from playwright.sync_api import sync_playwright

    repository = Path(__file__).resolve().parents[1]
    manifest = json.loads((validation_path('samples/creator-airplane/source.json')).read_text(encoding="utf-8"))
    if args.output.exists():
        raise ValueError("Output must be new.")
    if args.output.resolve().is_relative_to(args.source.resolve()) or args.output.resolve().is_relative_to(args.web.resolve()):
        raise ValueError("Oracle output must be separate from the source repository and Web input.")
    for name, digest in manifest["sha256"].items():
        if hashlib.sha256((args.source / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Pinned source mismatch: {name}")
    if not (args.web / "index.html").is_file():
        raise ValueError("Expected a built Web project with index.html.")

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *_args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(args.web.resolve())))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    errors = []
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=str(args.browser), headless=True)
            page = browser.new_page(viewport={"width": 720, "height": 1280})
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(f"http://127.0.0.1:{server.server_port}/", wait_until="networkidle")
            page.evaluate("async () => { window.portCC = await System.import('cc'); }")
            page.wait_for_function("() => portCC.director.getScene()?.getChildByName('gameManager')?.getComponent('GameManager')?.playerPlane?._audioEffect != null")
            page.mouse.click(100, 100)
            result = page.evaluate((repository / "tests/engine/creator_airplane_oracle.js").read_text(encoding="utf-8"))
            if result["engine"] != "3.3.2":
                raise ValueError("The source oracle requires the pinned Creator 3.3.2 runtime.")
            result["source_commit"] = manifest["commit"]
            result["source_hashes"] = manifest["sha256"]
            result["web_script_sha256"] = {p.relative_to(args.web).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(args.web.rglob("*.js"))}
            result["browser_errors"] = errors
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8") as stream:
                json.dump(result, stream, ensure_ascii=False, indent=2)
            print(json.dumps({"engine": result["engine"], "cases": len(result["cases"]), "browser_errors": errors}))
            browser.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
