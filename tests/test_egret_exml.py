"""Synthetic EXML layouts/state skins; native rendering is separately checked."""
import json
from pathlib import Path
import tempfile
import unittest
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from anything_to_godot.egret_exml import convert_exml
import test_egret
from test_laya2d import png


class ExmlTests(unittest.TestCase):
    def test_state_root_size_and_constrained_anchor_offsets(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); source, path = self.fixture(root)
            path.write_text('''<e:Group xmlns:e="http://ns.egret.com/eui" width="100" width.down="200" height="80" states="up,down">
 <e:Image id="right" source="dot" width="20" height="10" right="0" anchorOffsetX="4"/>
 <e:Image id="left" source="dot" left="10" y="20" anchorOffsetX="4" anchorOffsetY="3"/>
</e:Group>''')
            report = convert_exml(source, 'resource/skins/Demo.exml', root / 'out')
            self.assertEqual(report['variants'][0]['mapping']['right']['reference_position'][0], 80)
            self.assertEqual(report['variants'][2]['mapping']['right']['reference_position'][0], 180)
            text = (root / 'out/states/state_001.tscn').read_text()
            self.assertIn('offset_left = 180.0', text)
            self.assertIn('offset_left = 10.0', text)
            self.assertIn('offset_top = 17.0', text)

    def test_jpeg_intrinsic_dimensions_and_invalid_header(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); source, path = self.fixture(root)
            # A SOF header is sufficient for this metadata reader, not decoder validation.
            image = source / 'resource/assets/photo.jpg'
            image.write_bytes(b'\xff\xd8\xff\xc0\x00\x0b\x08\x00\x1e\x00\x28\x01\x01\x11\x00\xff\xd9')
            manifest = source / 'resource/default.res.json'
            data = json.loads(manifest.read_text())
            data['resources'].append({'name': 'photo', 'type': 'image', 'url': 'assets/photo.jpg'})
            manifest.write_text(json.dumps(data))
            path.write_text('<e:Skin xmlns:e="http://ns.egret.com/eui" width="100" height="100"><e:Image id="photo" source="photo"/></e:Skin>')
            report = convert_exml(source, 'resource/skins/Demo.exml', root / 'out')
            self.assertEqual(report['variants'][0]['mapping']['photo']['reference_size'], [40, 30])
            image.write_bytes(b'\xff\xd8\xff\xc0\x00\x01')
            with self.assertRaisesRegex(ValueError, 'JPEG'):
                convert_exml(source, 'resource/skins/Demo.exml', root / 'invalid')
            self.assertFalse((root / 'invalid').exists())

    def fixture(self,root):
        source=test_egret.EgretTests().fixture(root)
        (source/'resource/skins').mkdir()
        text='''<e:Skin xmlns:e="http://ns.egret.com/eui" class="SyntheticSkin" width="400" height="300" states="up,down">
 <e:Group id="panel" left="10" right="20" top="15" height="200">
  <e:Image id="icon" source="atlas.trimmed" right="5" verticalCenter="0" width="50" height="60" alpha.down="0.5"/>
  <e:Image id="percent" source="dot" left="10%" top="20" width="50%" height="20"/>
  <e:Label id="title" x="5" y="5" width="200" height="40" text="Hello &amp; &quot;world&quot;" size="18" textColor="0x123456"/>
  <e:Image id="pressed" source="dot" x="8" y="9" width="10" height="11" includeIn="down"/>
 </e:Group>
 <e:Image id="pivoted" source="dot" x="100" y="250" width="40" height="20" anchorOffsetX="4" anchorOffsetY="5" rotation="30"/>
</e:Skin>'''
        path=source/'resource/skins/Demo.exml';path.write_text(text,encoding='utf-8')
        return source,path

    def test_assets_layout_parts_text_and_state_variants(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);source,path=self.fixture(root)
            before={p.relative_to(source).as_posix():p.read_bytes() for p in source.rglob('*') if p.is_file()}
            output=root/'out';report=convert_exml(source,'resource/skins/Demo.exml',output)
            self.assertEqual(report['states'],['up','down'])
            main,up,down=report['variants']
            self.assertEqual(main['mapping']['panel']['reference_size'],[370,200])
            self.assertEqual(main['mapping']['icon']['reference_position'],[315,70])
            self.assertEqual(main['mapping']['percent']['reference_size'],[185,20])
            self.assertEqual(main['mapping']['percent']['reference_position'],[37,20])
            self.assertNotIn('pressed',up['mapping']);self.assertIn('pressed',down['mapping'])
            self.assertEqual(main['mapping']['pivoted']['anchor_offset'],[4,5])
            text=(output/'Main.tscn').read_text(encoding='utf-8')
            self.assertIn('margin = Rect2(2,3,4,5)',text)
            self.assertIn('text = '+json.dumps('Hello & "world"'),text)
            self.assertIn('Color(1,1,1,0.5)',(output/down['scene']).read_text())
            self.assertEqual(before,{p.relative_to(source).as_posix():p.read_bytes() for p in source.rglob('*') if p.is_file()})
            with self.assertRaises(ValueError):convert_exml(source,'resource/skins/Demo.exml',output)

    def test_bindings_custom_layout_and_external_skins_are_diagnostics(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);source,path=self.fixture(root)
            path.write_text('''<e:Group xmlns:e="http://ns.egret.com/eui" xmlns:c="custom" width="100" height="100"><e:layout><e:VerticalLayout gap="5"/></e:layout><e:Button id="button" width="30" height="20" skinName="OtherSkin"/><e:Label id="bound" width="20" height="20" text="{data.text}"/><e:Image id="missing" source="unknown"/><c:Widget/></e:Group>''')
            report=convert_exml(source,'resource/skins/Demo.exml',root/'out')
            codes={d['code'] for d in report['diagnostics']}
            self.assertTrue({'layout-not-translated','component-behavior-not-translated','property-not-translated','binding-not-translated','unresolved-image-source','component-not-translated'}<=codes)
            self.assertFalse(report['behavior_verified']);self.assertFalse(report['visual_verified'])

    def test_invalid_xml_ids_paths_and_numbers_do_not_publish(self):
        bad=['<!DOCTYPE x [<!ENTITY boom "x">]><x/>','<broken>',
             '<e:Skin xmlns:e="http://ns.egret.com/eui" width="100" height="100"><e:Image id="a"/><e:Image id="a"/></e:Skin>',
             '<e:Group xmlns:e="http://ns.egret.com/eui" width="NaN" height="100"/>',
             '<e:Group xmlns:e="http://ns.egret.com/eui" width="100" height="100" visible="perhaps"/>']
        for xml in bad:
            with self.subTest(xml=xml),tempfile.TemporaryDirectory() as directory:
                root=Path(directory);source,path=self.fixture(root);path.write_text(xml)
                with self.assertRaises(ValueError):convert_exml(source,'resource/skins/Demo.exml',root/'out')
                self.assertFalse((root/'out').exists());self.assertFalse(list(root.glob('.egret-exml-*')))

    def test_skin_host_dimensions_must_be_explicit(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);source,path=self.fixture(root)
            path.write_text('<e:Skin xmlns:e="http://ns.egret.com/eui"/>')
            with self.assertRaises(ValueError):convert_exml(source,'resource/skins/Demo.exml',root/'missing')
            report=convert_exml(source,'resource/skins/Demo.exml',root/'out',320,240)
            self.assertEqual(report['reference_size'],(320,240))
            with self.assertRaises(ValueError):convert_exml(source,'../outside.exml',root/'unsafe')
            with self.assertRaises(ValueError):convert_exml(source,'resource/skins/Demo.exml',source/'inside')

    def test_untrimmed_scale9grid_becomes_editable_nine_patch(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);source,path=self.fixture(root)
            (source/'resource/assets/dot.png').write_bytes(png(40,30))
            path.write_text('<e:Skin xmlns:e="http://ns.egret.com/eui" width="200" height="100"><e:Image id="panel" source="dot" width="100" height="60" scale9Grid="1,3,8,8"/></e:Skin>')
            report=convert_exml(source,'resource/skins/Demo.exml',root/'out')
            scene=(root/'out/Main.tscn').read_text()
            self.assertIn('type="NinePatchRect"',scene)
            self.assertIn('patch_margin_left = 1',scene)
            self.assertIn('patch_margin_top = 3',scene)
            self.assertIn('patch_margin_right = 31',scene)
            self.assertIn('patch_margin_bottom = 19',scene)
            self.assertNotIn('nine-slice-not-translated',{d['code'] for d in report['diagnostics']})

    def test_state_elements_and_ambiguous_resource_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);source,path=self.fixture(root)
            path.write_text('<e:Skin xmlns:e="http://ns.egret.com/eui" width="100" height="100"><e:states><e:State name="normal"/><e:State name="disabled"/></e:states><e:Image id="image" source="dot" alpha.disabled="0.3"/></e:Skin>')
            report=convert_exml(source,'resource/skins/Demo.exml',root/'out')
            self.assertEqual(report['states'],['normal','disabled'])
            self.assertIn('Color(1,1,1,0.3)',(root/'out/states/state_001.tscn').read_text())
            manifest=source/'resource/default.res.json';data=json.loads(manifest.read_text());data['resources'].append({'name':'atlas.trimmed','type':'image','url':'assets/dot.png'});manifest.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError,'Ambiguous'):
                convert_exml(source,'resource/skins/Demo.exml',root/'ambiguous')
            self.assertFalse((root/'ambiguous').exists())


if __name__=='__main__':unittest.main()
