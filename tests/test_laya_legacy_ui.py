"""Legacy schema adapters share the current static writer; synthetic inputs only."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from anything_to_godot.laya_legacy_ui import draft_ui
from test_laya2d import png


class LegacyUITests(unittest.TestCase):
    def test_empty_image_skin_matches_omitted_skin(self):
        with tempfile.TemporaryDirectory() as directory:
            source, path = self.fixture(directory)
            data = {'type': 'View', 'compId': 1, 'props': {'width': 100, 'height': 100},
                    'child': [{'type': 'Image', 'compId': 2, 'props': {}}]}
            results = []
            for index, skin in enumerate([None, '']):
                data['child'][0]['props'] = {} if skin is None else {'skin': skin}
                path.write_text(json.dumps(data))
                output = Path(directory) / f'out{index}'
                draft_ui(source, 'laya/pages/Demo.ui', output, '1.7.19.1beta')
                results.append((output / 'Main.tscn').read_bytes())
            self.assertEqual(results[0], results[1])

    def fixture(self, root):
        source=Path(root)/'source'
        (source/'laya/pages').mkdir(parents=True)
        (source/'laya/assets/comp').mkdir(parents=True)
        (source/'bin/libs').mkdir(parents=True)
        (source/'bin/libs/laya.core.js').write_text('Laya.version="1.7.19.1beta";')
        (source/'laya/assets/comp/skin.png').write_bytes(png(178,24))
        (source/'LICENSE').write_text('Synthetic source notice')
        data={'type':'View','compId':1,'props':{'width':800,'height':600},'child':[
            {'type':'Clip','compId':2,'props':{'x':12,'y':13,'var':'digits','skin':'comp/skin.png','clipX':'10','index':'9','anchorX':.5,'anchorY':.5}},
            {'type':'Button','compId':3,'props':{'x':20,'skin':'comp/skin.png','stateNum':'2','var':'button'}},
            {'type':'Box','compId':4,'props':{},'animations':[{'nodes':[{'target':2}]}]}]}
        path=source/'laya/pages/Demo.ui';path.write_text(json.dumps(data))
        return source,path

    def test_legacy_normalization_slicing_auto_size_pivot_and_source_protection(self):
        with tempfile.TemporaryDirectory() as root:
            source,path=self.fixture(root)
            before={p.relative_to(source).as_posix():p.read_bytes() for p in source.rglob('*') if p.is_file()}
            output=Path(root)/'out'
            report=draft_ui(source,'laya/pages/Demo.ui',output,'1.7.19.1beta')
            self.assertEqual(report['source_version'],'1.7.19.1beta')
            self.assertEqual(report['source_schema'],'legacy-ui')
            self.assertEqual(report['mapping']['2']['resolved_size'],[18,24])
            self.assertEqual(report['mapping']['2']['resolved_pivot'],[9,12])
            self.assertEqual(report['mapping']['3']['resolved_size'],[178,12])
            self.assertEqual(report['variable_bindings']['digits'],['2'])
            scene=(output/'Main.tscn').read_text()
            self.assertIn('region = Rect2(162, 0, 16, 24)',scene)
            self.assertIn('margin = Rect2(0, 0, 2, 0)',scene)
            self.assertIn('position = Vector2(-9.0, -12.0)',scene)
            self.assertIn('animation-not-translated',[d['code'] for d in report['diagnostics']])
            self.assertEqual((output/'source-ui.json').read_text().strip(),json.dumps(json.loads(path.read_text()),ensure_ascii=False,indent=2))
            self.assertEqual(before,{p.relative_to(source).as_posix():p.read_bytes() for p in source.rglob('*') if p.is_file()})
            with self.assertRaises(ValueError):draft_ui(source,'laya/pages/Demo.ui',output,'1.7.19.1beta')

    def test_version_mismatch_paths_and_invalid_properties_do_not_publish(self):
        for field,value in [('skin','../../outside.png'),('clipX','not-a-number'),('index',1.5),('visible','false')]:
            with self.subTest(field=field),tempfile.TemporaryDirectory() as root:
                source,path=self.fixture(root);data=json.loads(path.read_text());data['child'][0]['props'][field]=value;path.write_text(json.dumps(data))
                output=Path(root)/'out'
                with self.assertRaises(ValueError):draft_ui(source,'laya/pages/Demo.ui',output,'1.7.19.1beta')
                self.assertFalse(output.exists())
        with tempfile.TemporaryDirectory() as root:
            source,path=self.fixture(root)
            with self.assertRaises(ValueError):draft_ui(source,'../Demo.ui',Path(root)/'out','1.7.19.1beta')
            with self.assertRaises(ValueError):draft_ui(source,'laya/pages/Demo.ui',source/'out','1.7.19.1beta')
            (source/'bin/libs/laya.core.js').write_text('Laya.version="3.4.1";')
            with self.assertRaises(ValueError):draft_ui(source,'laya/pages/Demo.ui',Path(root)/'out','1.7.19.1beta')

    def test_unsupported_skin_and_duplicate_ids_are_explicit(self):
        with tempfile.TemporaryDirectory() as root:
            source,path=self.fixture(root);data=json.loads(path.read_text());data['child'][0]['props']['skin']='comp/missing.png';path.write_text(json.dumps(data))
            report=draft_ui(source,'laya/pages/Demo.ui',Path(root)/'out','1.7.19.1beta')
            self.assertIn('uncovered-texture',[d['code'] for d in report['diagnostics']])
            data['child'][1]['compId']=2;path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):draft_ui(source,'laya/pages/Demo.ui',Path(root)/'duplicate','1.7.19.1beta')


if __name__=='__main__':unittest.main()
