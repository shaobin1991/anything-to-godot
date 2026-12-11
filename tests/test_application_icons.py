"""Bounded native configuration checks with synthetic, external projects."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import struct
import zlib


ROOT = Path(__file__).resolve().parents[1]
GODOT = os.environ.get('GODOT_BIN')


@unittest.skipUnless(GODOT, 'Set GODOT_BIN for native icon checks')
class ApplicationIconTests(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.project = Path(self.scratch.name)
        self.icon = self.project / 'icon.png'
        def chunk(kind, data):
            return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
        self.icon.write_bytes(b'\x89PNG\r\n\x1a\n'
                              + chunk(b'IHDR', struct.pack('>2I5B', 1, 1, 8, 6, 0, 0, 0))
                              + chunk(b'IDAT', zlib.compress(b'\x00\xff\x00\x00\xff'))
                              + chunk(b'IEND', b''))
        self.config = self.project / 'project.godot'
        self.config.write_text('config_version=5\n[application]\nconfig/icon="res://icon.png"\n')

    def check(self, *args):
        godot = Path(GODOT)
        if godot.name.endswith('_console.exe'):
            godot = godot.with_name(godot.name.replace('_console.exe', '.exe'))
        result = subprocess.run([str(godot), '--headless', '--path', str(self.project),
                                 '--script', str(ROOT / 'scripts/check_application_icons.gd'),
                                 '--', *map(str, args)], capture_output=True, text=True, timeout=30)
        reports = [json.loads(line) for line in result.stdout.splitlines() if line.startswith('{')]
        self.assertEqual(len(reports), 1, result.stdout + result.stderr)
        return result.returncode, reports[0]

    def test_original_copy_passes_with_resolution_warning(self):
        code, report = self.check('--source-icon', self.icon)
        self.assertEqual(code, 0)
        self.assertTrue(report['passed'])
        self.assertTrue(report['warnings'])
        self.assertFalse(report['platform_display_verified'])

    def test_missing_icon_fails(self):
        self.config.write_text('config_version=5\n')
        code, report = self.check()
        self.assertEqual(code, 1)
        self.assertFalse(report['passed'])

    def test_disabled_windows_resource_writing_fails(self):
        (self.project / 'export_presets.cfg').write_text(
            '[preset.0]\nplatform="Windows Desktop"\n[preset.0.options]\napplication/modify_resources=false\n')
        code, report = self.check()
        self.assertEqual(code, 1)
        self.assertTrue(any('disabled' in e for e in report['errors']))

    def test_missing_override_fails(self):
        (self.project / 'export_presets.cfg').write_text(
            '[preset.0]\nplatform="Android"\n[preset.0.options]\nlauncher_icons/main_192x192="res://absent.png"\n')
        code, report = self.check()
        self.assertEqual(code, 1)
        self.assertTrue(any('override' in e for e in report['errors']))

    def test_source_mismatch_fails(self):
        other = self.project / 'other.png'
        other.write_bytes(b'not the source')
        code, report = self.check('--source-icon', other)
        self.assertEqual(code, 1)
        self.assertTrue(any('byte-identical' in e for e in report['errors']))
