"""Exercise standalone helpers with synthetic inputs and isolated targets."""
import importlib.util
import base64
import gzip
import json
import plistlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def particle_values():
    keys = ('particleLifespan particleLifespanVariance duration angle angleVariance speed speedVariance '
            'radialAcceleration radialAccelVariance tangentialAcceleration tangentialAccelVariance '
            'startParticleSize startParticleSizeVariance finishParticleSize finishParticleSizeVariance '
            'rotationStart rotationStartVariance rotationEnd rotationEndVariance '
            'sourcePositionVariancex sourcePositionVariancey gravityx gravityy sourcePositionx sourcePositiony').split()
    values = dict.fromkeys(keys, 0.0)
    for prefix in ('startColor', 'startColorVariance', 'finishColor', 'finishColorVariance'):
        for channel in ('Red', 'Green', 'Blue', 'Alpha'):
            values[prefix + channel] = 1.0
    values.update(emitterType=0, blendFuncSource=770, blendFuncDestination=1,
                  particleLifespan=1.0, maxParticles=20, textureFileName='spark.png')
    return values


class StandaloneToolsTests(unittest.TestCase):
    def run_tool(self, name, *args):
        return subprocess.run([sys.executable, str(ROOT / 'scripts' / name), *map(str,args)], capture_output=True, text=True)

    def test_particle_assets_preserve_edits_and_reject_unsupported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'source'
            project = root / 'target'
            source.mkdir()
            project.mkdir()
            (project / 'project.godot').write_text('config_version=5\n')
            texture = project / 'textures'
            texture.mkdir()
            (texture / 'spark.png').write_bytes(b'synthetic texture; no renderer invoked')
            values = particle_values()
            values.update(sourcePositionx=27, sourcePositiony=63)
            plist = source / 'AnyEffect.plist'
            plist.write_bytes(plistlib.dumps(values))
            args = ['--source',source,'--project',project,'--textures',texture]
            result = self.run_tool('convert_cocos_particles.py',*args)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('position = Vector2(27, -63)', (project / 'effects/AnyEffect.tscn').read_text())
            editable = project / 'effects/AnyEffect.tres'
            editable.write_text(editable.read_text()+'; user edit\n')
            self.assertEqual(self.run_tool('convert_cocos_particles.py',*args).returncode,0)
            self.assertTrue(editable.read_text().endswith('; user edit\n'))
            self.assertEqual(self.run_tool('convert_cocos_particles.py',*args,'--check').returncode,0)
            runtime = project / 'cocos_particles/particles.gd'
            runtime.write_text('; local runtime edit')
            self.assertNotEqual(self.run_tool('convert_cocos_particles.py',*args).returncode,0)
            values['blendFuncDestination'] = 771
            plist.write_bytes(plistlib.dumps(values))
            uncovered = self.run_tool('convert_cocos_particles.py', *args)
            self.assertEqual(uncovered.returncode, 3)
            diagnostic = json.loads(uncovered.stderr)
            self.assertEqual(diagnostic['status'], 'uncovered')
            self.assertEqual(diagnostic['reason_code'], 'blend_factors')
            values['emitterType'] = 99
            plist.write_bytes(plistlib.dumps(values))
            invalid = self.run_tool('convert_cocos_particles.py', *args)
            self.assertEqual(invalid.returncode, 2)
            self.assertEqual(json.loads(invalid.stderr)['status'], 'invalid_input')

    def test_radius_assets_defaults_and_preserve_edits(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, project = root / 'source', root / 'target'
            source.mkdir()
            (project / 'textures').mkdir(parents=True)
            (project / 'project.godot').write_text('config_version=5\n')
            (project / 'textures/spark.png').write_bytes(b'fixture; renderer not invoked')
            values = particle_values()
            values.update(emitterType=1, maxRadius=90.5, maxRadiusVariance=12.0,
                          minRadius=-1.0, rotatePerSecond=-120.5, rotatePerSecondVariance=15.0)
            for key in ('speed', 'speedVariance', 'gravityx', 'gravityy'):
                values.pop(key)
            (source / 'Orbit.plist').write_bytes(plistlib.dumps(values))
            args = ['--source', source, '--project', project, '--textures', project / 'textures']
            converted = self.run_tool('convert_cocos_particles.py', *args)
            self.assertEqual(converted.returncode, 0, converted.stderr)
            resource = project / 'effects/Orbit.tres'
            text = resource.read_text()
            for expected in ('emitter_mode = 1', 'start_radius = 90.5', 'end_radius = -1.0',
                             'end_radius_variance = 0.0', 'orbit_speed_degrees = 120.5'):
                self.assertIn(expected, text)
            resource.write_text(text + '; artist adjustment\n')
            self.assertEqual(self.run_tool('convert_cocos_particles.py', *args).returncode, 0)
            self.assertTrue(resource.read_text().endswith('; artist adjustment\n'))
            self.assertEqual(self.run_tool('convert_cocos_particles.py', *args, '--check').returncode, 0)
            values['configName'] = 'named-designer-schema'
            (source / 'Orbit.plist').write_bytes(plistlib.dumps(values))
            rejected = self.run_tool('convert_cocos_particles.py', *args)
            self.assertEqual(rejected.returncode, 3)
            self.assertEqual(json.loads(rejected.stderr)['reason_code'], 'particle_designer_config')

    def test_embedded_png_defaults_and_overwrite_guard(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, project = root / 'source', root / 'target'
            source.mkdir()
            project.mkdir()
            (project / 'project.godot').write_text('config_version=5\n')
            png = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aX2kAAAAASUVORK5CYII=')
            values = particle_values()
            for key in ('rotationStart', 'rotationStartVariance', 'rotationEnd', 'rotationEndVariance'):
                values.pop(key)
            values['textureImageData'] = base64.b64encode(gzip.compress(png, mtime=0)).decode('ascii')
            original = plistlib.dumps(values)
            (source / 'Embedded.plist').write_bytes(original)
            args = ['--source', source, '--project', project, '--textures', project / 'textures']
            result = self.run_tool('convert_cocos_particles.py', *args)
            self.assertEqual(result.returncode, 0, result.stderr)
            decoded = project / 'textures/_embedded/Embedded.png'
            self.assertEqual(decoded.read_bytes(), png)
            self.assertIn('start_rotation_degrees = 0.0', (project / 'effects/Embedded.tres').read_text())
            self.assertEqual(self.run_tool('convert_cocos_particles.py', *args, '--check').returncode, 0)
            self.assertEqual((source / 'Embedded.plist').read_bytes(), original)
            decoded.write_bytes(b'edited texture')
            self.assertNotEqual(self.run_tool('convert_cocos_particles.py', *args).returncode, 0)
            self.assertEqual(decoded.read_bytes(), b'edited texture')

    def test_embedded_payload_bounds_and_format(self):
        spec = importlib.util.spec_from_file_location('particles', ROOT / 'scripts/convert_cocos_particles.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.MAX_TEXTURE_BYTES = 32
        for payload in (b'not PNG', b'\x89PNG\r\n\x1a\n' + b'x' * 100):
            encoded = base64.b64encode(gzip.compress(payload)).decode('ascii')
            with self.assertRaises(ValueError):
                module.embedded_png(encoded)
        compressed = gzip.compress(b'\x89PNG\r\n\x1a\n')
        for payload in (compressed[:-4], compressed + b'trailing'):
            with self.assertRaises(ValueError):
                module.embedded_png(base64.b64encode(payload).decode('ascii'))

    def test_particle_target_cannot_overlap_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'project.godot').write_text('config_version=5\n')
            result = self.run_tool('convert_cocos_particles.py', '--source', root, '--project', root, '--textures', root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('independent directories', result.stderr)
            self.assertFalse((root / 'data').exists())

    def test_services_copy_is_idempotent_and_rejects_edits(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project/'project.godot').write_text('config_version=5\n')
            args = ['--project',project]
            for _ in range(2):
                result = self.run_tool('prepare_platform_services.py',*args)
                self.assertEqual(result.returncode,0,result.stderr)
            settings = project/'services/service_settings.tres'
            settings.write_text('; custom settings')
            self.assertNotEqual(self.run_tool('prepare_platform_services.py',*args).returncode,0)
            self.assertEqual(settings.read_text(),'; custom settings')

    def test_sdk_archive_path_cannot_escape_project(self):
        spec = importlib.util.spec_from_file_location('sdk_installer',ROOT/'scripts/install_platform_sdks.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as directory:
            module.PROJECT = Path(directory)/'project'
            with self.assertRaises(ValueError):
                module.write('../escape',b'unsafe')
            module.write('addons/example.gd',b'original')
            module.write('addons/example.gd',b'original')
            with self.assertRaises(RuntimeError):
                module.write('addons/example.gd',b'changed upstream')
