"""Font bundle identity and input preservation, without engine or network dependencies."""

import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from test_cli import ROOT

sys.path.insert(0,str(ROOT/'scripts'))
from prepare_creator_airplane import load_label_fonts


class CreatorLabelFontTests(unittest.TestCase):
    def test_bundle_identity_hashes_paths_and_glyph_inventory(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root/'0.png').write_bytes(b'fixture image bytes')
            (root/'0.fnt').write_text('page id=0 file="0.png"\n',encoding='utf8')
            glyphs=[{'code':ord(c),'x':0,'y':0,'width':1,'height':1,'advance':1} for c in '0123456789']
            font={'font_file':'0.fnt','font_size':30,'baseline':30,'canvas_height':50,'content_height':50.4,'original_text':'0','glyphs':glyphs}
            report={'schema_version':1,'engine':'3.3.2','source_commit':'fixed','fonts':{f'airplane/Canvas/{i}':dict(font,path=f'airplane/Canvas/{i}') for i in range(6)},'files_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in root.iterdir()}}
            def save(): (root/'fonts.json').write_text(json.dumps(report),encoding='utf8')
            save()
            self.assertEqual(len(load_label_fonts(root,'fixed')['fonts']),6)
            with self.assertRaisesRegex(ValueError,'identity'):load_label_fonts(root,'other')
            original=(root/'0.png').read_bytes()
            (root/'0.png').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'mismatch'):load_label_fonts(root,'fixed')
            (root/'0.png').write_bytes(original)
            report['fonts']['airplane/Canvas/0']['font_file']='../escape.fnt';save()
            with self.assertRaisesRegex(ValueError,'Unsafe'):load_label_fonts(root,'fixed')
            report['fonts']['airplane/Canvas/0']['font_file']='0.fnt'
            report['fonts']['airplane/Canvas/0']['glyphs']=glyphs[:-1];save()
            with self.assertRaisesRegex(ValueError,'Missing'):load_label_fonts(root,'fixed')
            report['fonts']['airplane/Canvas/0']['glyphs']=glyphs
            report['fonts']['airplane/Canvas/0']['font_size']=513;save()
            with self.assertRaisesRegex(ValueError,'metrics'):load_label_fonts(root,'fixed')
            report['fonts']['airplane/Canvas/0']['font_size']=30
            (root/'0.fnt').write_text('page id=0 file="0.png"\npage id=1 file="../escape.png"\n',encoding='utf8')
            report['files_sha256']['0.fnt']=hashlib.sha256((root/'0.fnt').read_bytes()).hexdigest();save()
            with self.assertRaisesRegex(ValueError,'texture reference'):load_label_fonts(root,'fixed')
            self.assertEqual((root/'0.png').read_bytes(),original)
