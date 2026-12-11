import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from anything_to_godot.laya2d import draft_project

UUID = '22222222-2222-4222-8222-222222222222'


def png(width, height):
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    raw = b''.join(b'\0' + bytes([20, 160, 220, 255]) * width for _ in range(height))
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b'')


class LayaDraftTests(unittest.TestCase):
    def test_auto_sized_clip_anchor_uses_resolved_frame_size(self):
        with tempfile.TemporaryDirectory() as directory:
            source=self.fixture(directory)
            path=source/'assets/Game.ls';data=json.loads(path.read_text())
            data['_$child'][0].pop('width');data['_$child'][0].pop('height')
            path.write_text(json.dumps(data));output=Path(directory)/'out'
            report=draft_project(source,'assets/Game.ls',output)
            self.assertEqual(report['mapping']['digit']['resolved_size'],[18,24])
            self.assertEqual(report['mapping']['digit']['resolved_pivot'],[9,12])
            self.assertIn('position = Vector2(-9.0, -12.0)',(output/'Main.tscn').read_text())

    def fixture(self, directory, version='3.1.4'):
        source = Path(directory).resolve() / 'source'
        (source / 'assets').mkdir(parents=True)
        (source / 'Demo.laya').write_text(json.dumps({'version': version}))
        (source / 'assets/skin.png').write_bytes(png(178, 24))
        (source / 'assets/skin.png.meta').write_text(json.dumps({'uuid': UUID}))
        (source / 'assets/Game.ls').write_text(json.dumps({'_$id': 'root', '_$type': 'Scene', '_$child': [
            {'_$id': 'digit', '_$type': 'Clip', 'name': 'Digit', 'x': 12, 'y': 13,
             'width': 36, 'height': 48, 'anchorX': .5, 'anchorY': .5, 'rotation': 90,
             'skin': 'res://' + UUID, 'clipX': 10, 'index': 9}]}))
        return source

    def test_single_clip_with_explicit_size_crops_instead_of_scaling_full_atlas(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.fixture(directory)
            path = source / 'assets/Game.ls'
            data = json.loads(path.read_text())
            data['_$child'][0].update(clipX=1,index=0,clipWidth=12)
            path.write_text(json.dumps(data))
            output = Path(directory) / 'port'
            draft_project(source, 'assets/Game.ls', output)
            self.assertIn('region = Rect2(0.0, 0, 12.0, 24)', (output/'Main.tscn').read_text())

    def test_old_clip_rounding_padding_pivot_and_source_immutability(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.fixture(directory)
            before = {str(p): p.read_bytes() for p in source.rglob('*') if p.is_file()}
            output = Path(directory) / 'port'
            report = draft_project(source, 'assets/Game.ls', output)
            scene = (output / 'Main.tscn').read_text()
            self.assertIn('region = Rect2(162, 0, 16, 24)', scene)
            self.assertIn('margin = Rect2(0, 0, 2, 0)', scene)
            self.assertIn('position = Vector2(-18.0, -24.0)', scene)
            self.assertIn('scale = Vector2(2.0, 2.0)', scene)
            self.assertEqual(report['mapping']['digit']['node_path'], 'Content/Digit_0')
            self.assertNotIn('_$child', report['mapping']['root']['properties'])
            self.assertFalse(report['gameplay_translated'])
            self.assertEqual(before, {str(p): p.read_bytes() for p in source.rglob('*') if p.is_file()})

    def test_new_clip_rounding_differs_and_unknown_version_is_not_guessed(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.fixture(directory, '3.4.1')
            output = Path(directory) / 'port'
            draft_project(source, 'assets/Game.ls', output)
            self.assertIn('region = Rect2(153, 0, 17, 24)', (output / 'Main.tscn').read_text())
            (source / 'Demo.laya').write_text('{"version":"3.3.2"}')
            with self.assertRaisesRegex(ValueError, 'verified source version'):
                draft_project(source, 'assets/Game.ls', Path(directory) / 'unknown')
            self.assertFalse(list(Path(directory).glob('.laya-draft-*')))

    def test_uncovered_types_and_runtime_are_explicit(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.fixture(directory)
            (source / 'assets/Game.ls').write_text(json.dumps({'_$id': 'root', '_$type': 'Scene',
                '_$runtime': 'res://11111111-1111-4111-8111-111111111111', '_$child': [
                    {'_$id': 'custom', '_$type': 'Particle2D', 'left': 3}]}))
            report = draft_project(source, 'assets/Game.ls', Path(directory) / 'port')
            self.assertEqual({d['code'] for d in report['diagnostics']},
                             {'runtime-not-translated', 'uncovered-node', 'property-needs-adaptation'})

    def test_invalid_png_scene_escape_existing_output_and_cleanup(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.fixture(directory)
            output = Path(directory) / 'port'
            (source / 'assets/skin.png').write_bytes(b'not png')
            with self.assertRaisesRegex(ValueError, 'PNG header'):
                draft_project(source, 'assets/Game.ls', output)
            self.assertFalse(output.exists())
            self.assertFalse(list(Path(directory).glob('.laya-draft-*')))
            outside = Path(directory) / 'outside.ls'
            outside.write_text('{}')
            with self.assertRaisesRegex(ValueError, 'source-contained'):
                draft_project(source, '../outside.ls', output)
            output.mkdir()
            with self.assertRaisesRegex(ValueError, 'exists'):
                draft_project(source, 'assets/Game.ls', output)

    def test_duplicate_runtime_variables_are_not_silently_resolved(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.fixture(directory)
            (source / 'assets/Game.ls').write_text(json.dumps({'_$id':'root','_$type':'Scene','_$child':[
                {'_$id':'first','_$type':'Box','name':'Message','_$var':True},
                {'_$id':'last','_$type':'Image','name':'Message','_$var':True}]}))
            report = draft_project(source, 'assets/Game.ls', Path(directory) / 'port')
            self.assertEqual(report['variable_bindings'], {'Message':['first','last']})
            self.assertEqual(report['diagnostics'][-1]['code'], 'duplicate-variable-binding')


if __name__ == '__main__':
    unittest.main()
