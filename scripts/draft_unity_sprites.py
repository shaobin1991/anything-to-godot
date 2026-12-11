"""Compatibility entry point; implementation ships in anything_to_godot.helpers."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from anything_to_godot.helpers import draft_unity_sprites as _implementation
from anything_to_godot.helpers.draft_unity_sprites import *

sys.modules[__name__] = _implementation
if __name__ == "__main__":
    _implementation.main()
