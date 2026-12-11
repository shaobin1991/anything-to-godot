"""Run private-resource lifetime controls without an editor or visible window."""

from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    sys.path.insert(0, str(ROOT / "scripts"))
    from validation_workspace import validation_workspace

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", type=Path, required=True)
    parser.add_argument("--workspace", type=Path, required=True)
    args = parser.parse_args()
    binary = args.godot.resolve(strict=True)
    probe = ROOT / "tests/engine/check_resource_release.gd"
    helper = probe.with_name("resource_release.gd")
    report = {
        "passed": False,
        "binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "probe_sha256": hashlib.sha256(probe.read_bytes()).hexdigest(),
        "helper_sha256": hashlib.sha256(helper.read_bytes()).hexdigest(),
        "scope": "Private resource release and timeout controls; not hardware audio acceptance",
    }
    with validation_workspace(args.workspace, protected=(ROOT, binary)) as work:
        output = work.parent
        (output / "result.json").unlink(missing_ok=True)
        (work / "project.godot").write_text(
            'config_version=5\n[application]\nconfig/name="Resource release check"\n',
            encoding="utf-8",
        )
        cache = work / ".godot/global_script_class_cache.cfg"
        cache.parent.mkdir()
        cache.write_text("list=[]\n", encoding="utf-8")
        try:
            result = subprocess.run(
                [
                    str(binary),
                    "--headless",
                    "--fixed-fps",
                    "1000",
                    "--path",
                    str(work),
                    "--script",
                    str(probe),
                ],
                capture_output=True,
                timeout=30,
                creationflags=subprocess.CREATE_NO_WINDOW
                if sys.platform == "win32"
                else 0,
            )
            log = result.stdout + result.stderr
            (output / "godot.log").write_bytes(log)
            rows = [
                json.loads(line.split(b":", 1)[1])
                for line in log.splitlines()
                if line.startswith(b"RESOURCE_RELEASE:")
            ]
            report["observed"] = rows
            report["passed"] = (
                result.returncode == 0
                and b"ERROR:" not in log
                and b"leaked at exit" not in log
                and len(rows) == 1
                and rows[0]["passed"]
                and len(rows[0]["checks"]) == 4
            )
        finally:
            report["binary_unchanged"] = (
                hashlib.sha256(binary.read_bytes()).hexdigest()
                == report["binary_sha256"]
            )
            report["passed"] &= report["binary_unchanged"]
            (output / "result.json").write_text(
                json.dumps(report, indent=2) + "\n", encoding="utf-8"
            )
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
