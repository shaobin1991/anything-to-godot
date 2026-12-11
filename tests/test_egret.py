"""Synthetic resource/atlas regression cases; no game assets or source execution."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
import struct
import zlib
import os
import subprocess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from anything_to_godot.egret import inspect_project, convert_assets


class EgretTests(unittest.TestCase):
    def fixture(self, root):
        source = root / "source"
        (source / "resource/assets").mkdir(parents=True)
        (source / "src").mkdir()
        (source / "egretProperties.json").write_text('{"egret_version":"5.0.15","modules":[{"name":"egret"}]}')
        (source / "index.html").write_text('<div data-entry-class="Main" data-frame-rate="60" data-content-width="640">')
        (source / "src/Main.ts").write_text('class Main extends egret.DisplayObjectContainer { go() { RES.getRes("dot"); this.addEventListener(egret.Event.ENTER_FRAME, this.step, this); } }')
        def chunk(kind, data):
            return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data))
        png = b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b'\x00\xff\x00\x00\xff'))+chunk(b'IEND',b'')
        (source / "resource/assets/dot.png").write_bytes(png)
        (source / "LICENSE").write_text('Synthetic source notice')
        data = {"resources":[{"name":"dot","type":"image","url":"assets/dot.png"}, {"name":"atlas","type":"sheet","url":"assets/sheet.json"}, {"name":"audio","type":"sound","url":"missing.mp3"}],"groups":[{"name":"preload","keys":"dot,atlas,unknown"}]}
        (source / "resource/default.res.json").write_text(json.dumps(data))
        sheet = {"file":"dot.png","frames":{"trimmed":{"x":0,"y":0,"w":1,"h":1,"offX":2,"offY":3,"sourceW":5,"sourceH":6},"rotated":{"rotated":True},"default":{"x":0,"y":0,"w":1,"h":1}}}
        (source / "resource/assets/sheet.json").write_text(json.dumps(sheet))
        return source

    def test_inventory_and_editable_assets_preserve_pixels_offsets_and_notices(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=self.fixture(root)
            before={p.relative_to(source).as_posix():p.read_bytes() for p in source.rglob('*') if p.is_file()}
            report=inspect_project(source,root/'inspect')
            self.assertEqual(report['entry_attributes']['frame-rate'],['60'])
            self.assertEqual(report['scripts'][0]['classes'],[('Main','egret.DisplayObjectContainer')])
            self.assertEqual(report['groups'][0]['unresolved'],['unknown'])
            self.assertIn('missing_resource',[d['code'] for d in report['diagnostics']])
            converted=convert_assets(source,root/'target')
            self.assertEqual(len(converted['mapping']),3)
            self.assertEqual(converted['mapping'][1]['frame'],[0,0,1,1,2,3,5,6])
            text=(root/'target'/converted['mapping'][1]['scene']).read_text()
            self.assertIn('margin = Rect2(2, 3, 4, 5)',text)
            self.assertIn('filter_clip = true', text)
            self.assertEqual((root/'target/textures/00000.png').read_bytes(),before['resource/assets/dot.png'])
            self.assertEqual((root/'target/SOURCE_LICENSE').read_text(),'Synthetic source notice')
            self.assertEqual((root/'target/ANYTHING_TO_GODOT_LICENSE.txt').read_bytes(),(Path(__file__).resolve().parents[1]/'LICENSE').read_bytes())
            self.assertIn('rotated_frame',[x['reason'] for x in converted['unconverted']])
            self.assertEqual(converted['mapping'][2]['frame'],[0,0,1,1,0,0,1,1])
            self.assertFalse(converted['behavior_verified'])
            self.assertEqual(before,{p.relative_to(source).as_posix():p.read_bytes() for p in source.rglob('*') if p.is_file()})
            with self.assertRaises(ValueError):convert_assets(source,root/'target')

    def test_declared_sheet_subkeys_resolve_group_members(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); source = self.fixture(root)
            path = source / 'resource/default.res.json'
            data = json.loads(path.read_text())
            data['resources'][1]['subkeys'] = 'trimmed,default, spaced'
            data['groups'][0]['keys'] = 'trimmed,default,spaced,unknown'
            path.write_text(json.dumps(data))
            report = inspect_project(source, root / 'out')
            self.assertEqual(report['groups'][0]['unresolved'], ['spaced', 'unknown'])

    def test_unsafe_resources_duplicates_and_versions_leave_no_output(self):
        for url in ['../outside.png','https://example.com/a.png','/tmp/file.png','assets/dot.png?query=1']:
            with self.subTest(url=url), tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);source=self.fixture(root)
                (source/'resource/default.res.json').write_text(json.dumps({'resources':[{'name':'bad','type':'image','url':url}]}))
                with self.assertRaises(ValueError):convert_assets(source,root/'out')
                self.assertFalse((root/'out').exists())
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=self.fixture(root)
            manifest=source/'resource/default.res.json';data=json.loads(manifest.read_text());data['resources'].append(data['resources'][0]);manifest.write_text(json.dumps(data))
            with self.assertRaises(ValueError):inspect_project(source,root/'out')
            (source/'egretProperties.json').write_text('{"egret_version":"4.0.0"}')
            with self.assertRaises(ValueError):inspect_project(source,root/'out')

    def test_invalid_frame_fails_atomically_and_protected_paths_are_rejected(self):
        for bad in [{'w':8},{'x':'invalid'},{'sourceW':False}]:
            with self.subTest(bad=bad),tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);source=self.fixture(root)
                path=source/'resource/assets/sheet.json';data=json.loads(path.read_text());data['frames']['trimmed'].update(bad);path.write_text(json.dumps(data))
                with self.assertRaises(ValueError):convert_assets(source,root/'out')
                self.assertFalse((root/'out').exists())
                self.assertFalse(list(root.glob('.egret-assets-*')))
                with self.assertRaises(ValueError):inspect_project(source,source/'generated')
                with self.assertRaises(ValueError):inspect_project(source,root)

    def test_empty_manifest_is_a_valid_resource_free_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=self.fixture(root)
            (source/'resource/default.res.json').write_text('{}')
            self.assertEqual(convert_assets(source,root/'out')['mapping'],[])


    def test_cli_from_external_directory_and_capability_discovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=self.fixture(root)
            env=dict(os.environ,PYTHONPATH=str(Path(__file__).resolve().parents[1]/'src'),PYTHONUTF8='1')
            for command in ['inspect-egret','convert-egret-assets']:
                args=[sys.executable,'-m','anything_to_godot',command,'--source',str(source),'--output',str(root/command)]
                p=subprocess.run(args,cwd=root,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
                self.assertEqual(p.returncode,0,p.stderr)
                self.assertEqual(json.loads(p.stdout)['engine'],'egret')
                again=subprocess.run(args,cwd=root,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
                self.assertEqual(again.returncode,1)
                self.assertFalse(again.stdout)

    def test_linked_resource_is_rejected(self):
        from fixture_inputs import redirect_directory
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=self.fixture(root)
            outside = root / 'outside'; outside.mkdir()
            original = (source/'resource/assets/dot.png').read_bytes()
            (outside/'dot.png').write_bytes(original)
            redirect_directory(source/'resource/assets/redirect', outside)
            (source/'resource/default.res.json').write_text(json.dumps({'resources':[{'name':'link','type':'image','url':'assets/redirect/dot.png'}]}))
            with self.assertRaises(ValueError):convert_assets(source,root/'out')
            self.assertFalse((root/'out').exists())
            self.assertEqual((outside/'dot.png').read_bytes(), original)


if __name__=='__main__':unittest.main()
