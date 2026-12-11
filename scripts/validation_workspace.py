"""Compatibility entry point; implementation ships in anything_to_godot.helpers."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from anything_to_godot.helpers import validation_workspace as _implementation
from anything_to_godot.helpers.validation_workspace import *

sys.modules[__name__] = _implementation
