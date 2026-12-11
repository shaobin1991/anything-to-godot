"""Expose the package's external-input resolver to development scripts."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from anything_to_godot.validation_inputs import validation_path
