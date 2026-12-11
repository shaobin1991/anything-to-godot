"""Check advertised Godot options before launching an editor-only workflow."""
from pathlib import Path
import re
import subprocess


def advertised_options(help_text: str) -> set[str]:
    text = re.sub(r"\x1b\[[0-9;]*m", "", help_text)
    # Descriptions can mention unsupported flags; only read the option column.
    pattern = r"^\s*(?:-[A-Za-z0-9?],\s*)?(--[a-z0-9][a-z0-9-]*)\b"
    return {match.group(1) for line in text.splitlines() if (match := re.match(pattern, line))}


def require_godot_options(executable, required) -> set[str]:
    executable = Path(executable).resolve(strict=True)
    result = subprocess.run([str(executable), "--headless", "--help"], stdin=subprocess.DEVNULL,
                            capture_output=True, timeout=15)
    if result.returncode != 0:
        raise RuntimeError("Godot CLI capability query failed")
    options = advertised_options(result.stdout.decode("utf-8", errors="replace"))
    missing = set(required) - options
    if missing:
        raise ValueError("Godot executable is missing required CLI options: " + ", ".join(sorted(missing))
                         + ". Use an editor build for this workflow.")
    return options
