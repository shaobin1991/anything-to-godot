"""Run the local CLI without installation or modifying the caller's environment."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from anything_to_godot.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
