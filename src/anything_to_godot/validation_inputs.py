"""Locate caller-supplied validation projects without bundling them in the product."""

import os
from pathlib import Path


def validation_path(relative: str) -> Path:
    configured = os.environ.get("ANYTHING_TO_GODOT_VALIDATION_ROOT")
    if not configured:
        raise ValueError("Set ANYTHING_TO_GODOT_VALIDATION_ROOT to an external validation directory; see docs/validation-inputs.md.")
    root = Path(configured).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("ANYTHING_TO_GODOT_VALIDATION_ROOT must be a directory.")
    result = (root / relative).resolve(strict=True)
    if not result.is_relative_to(root):
        raise ValueError("Validation input escapes ANYTHING_TO_GODOT_VALIDATION_ROOT.")
    return result
