"""Keep private work and generated files out of preview staging."""

import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
try:
    SPEC = importlib.util.spec_from_file_location("build_preview", SCRIPTS / "build_preview.py")
    MODULE = importlib.util.module_from_spec(SPEC)
    SPEC.loader.exec_module(MODULE)
finally:
    sys.path.remove(str(SCRIPTS))


class PreviewDistributionTests(unittest.TestCase):
    def test_artifact_inventory_excludes_old_versions_and_unrelated_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            current = ['anything_to_godot-0.1.0-py3-none-any.whl', 'anything_to_godot-0.1.0.tar.gz']
            for name in current + ['anything_to_godot-0.0.1.tar.gz', 'manual-notes.txt']:
                (root / name).write_bytes(b'fixture')
            self.assertEqual([item['name'] for item in MODULE.artifact_inventory(root, '0.1.0')], current)
            self.assertEqual((root / 'manual-notes.txt').read_bytes(), b'fixture')
            (root / current[1]).unlink()
            with self.assertRaises(FileNotFoundError):
                MODULE.artifact_inventory(root, '0.1.0')

    def test_only_product_files_are_staged(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            expected = {'README.md', 'LICENSE', 'pyproject.toml', 'src/pkg/main.py', 'skills/anything-to-godot/SKILL.md', 'tests/fixtures/input.cpp'}
            excluded = {'AGENTS.md', 'SESSION.md', 'discussions/notes.md', 'artifacts/result.json', 'src/pkg/__pycache__/main.pyc', '.git/config', 'scripts/output.log', 'src/pkg/.godot/cache', 'build/output.py'}
            for name in expected | excluded:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('fixture')
            self.assertEqual({p.relative_to(root).as_posix() for p in MODULE.source_files(root)}, expected)


if __name__ == "__main__":
    unittest.main()
