"""Capture plain tutorial system-label glyph rasters; font redistribution rights remain separate."""

from validation_inputs import validation_path

import argparse
import base64
import functools
import http.server
import json
from pathlib import Path
import threading

from compare_creator_particle_render import digest


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ['web','source','browser','output']:
        parser.add_argument('--'+name,required=True,type=Path)
    args=parser.parse_args()
    from playwright.sync_api import sync_playwright
    repo=Path(__file__).resolve().parents[1]
    fixed=json.loads((validation_path('samples/creator-airplane/source.json')).read_text(encoding='utf8'))
    out=args.output.resolve()
    if out.exists() or any(out.is_relative_to(p.resolve()) for p in [args.web,args.source]):
        raise ValueError('Output must be new and outside inputs')
    for name,h in fixed['sha256'].items():
        if digest(args.source/name)!=h: raise ValueError('Pinned source mismatch: '+name)
    host=(args.web/'index.html').read_text(encoding='utf8')
    if 'width: 1280px; height: 960px;' not in host: raise ValueError('Unexpected desktop host')
    host=host.replace('width: 1280px; height: 960px;','width: 720px; height: 1280px;').replace('width="1280" height="960"','width="720" height="1280"')
    host=host.replace('</head>','<style>body{margin:0}#GameDiv{border:0!important;margin:0!important}.header,.footer{display:none}</style></head>')
    out.mkdir(parents=True)
    (out/'host.html').write_text(host,encoding='utf8')
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*_args):pass
        def do_GET(self):
            if self.path=='/':
                data=host.encode('utf8');self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
            else:super().do_GET()
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(args.web.resolve())))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    errors=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=str(args.browser),headless=True)
            try:
                page=browser.new_page(viewport={'width':720,'height':1280})
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(f'http://127.0.0.1:{server.server_port}/',wait_until='load',timeout=60000)
                page.evaluate("async()=>{window.portCC=await System.import('cc');await document.fonts.ready;}")
                page.wait_for_function("()=>portCC.director.getScene()?.getChildByName('Canvas')?.getComponent('UIMain')?.gameStart?.active")
                result=page.evaluate((repo/'tests/engine/creator_label_font_probe.js').read_text(encoding='utf8'))
            finally:browser.close()
    finally:
        server.shutdown();server.server_close()
        (out/'browser-errors.json').write_text(json.dumps(errors),encoding='utf8')
    if errors or result['engine']!='3.3.2':raise ValueError('Original font capture failed')
    fonts={}
    for i,label in enumerate(result['labels']):
        png=base64.b64decode(label.pop('png').split(',',1)[1]);(out/f'{i}.png').write_bytes(png)
        static=label.pop('static_png')
        if static:
            (out/f'{i}-text.png').write_bytes(base64.b64decode(static.split(',',1)[1]))
            label['static_texture']=f'{i}-text.png'
        lines=[f'info face="Captured label" size={label["font_size"]} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=1 aa=1 padding=0,0,0,0 spacing=0,0',
               f'common lineHeight={label["canvas_height"]} base={round(label["baseline"])} scaleW={label["atlas_width"]} scaleH={label["atlas_height"]} pages=1 packed=0',
               f'page id=0 file="{i}.png"',f'chars count={len(label["glyphs"])}']
        for g in label['glyphs']:
            lines.append(f'char id={g["code"]} x={g["x"]} y={g["y"]} width={g["width"]} height={g["height"]} xoffset=0 yoffset=0 xadvance={round(g["advance"])} page=0 chnl=15')
        (out/f'{i}.fnt').write_text('\n'.join(lines)+'\n',encoding='utf8')
        label['font_file']=f'{i}.fnt';fonts[label['path']]=label
    report={'schema_version':1,'source_commit':fixed['commit'],'engine':result['engine'],'fonts':fonts,
            'files_sha256':{p.name:digest(p) for p in out.iterdir() if p.suffix in ['.fnt','.png']},
            'probe_sha256':digest(repo/'tests/engine/creator_label_font_probe.js'),
            'web_sha256':{p.relative_to(args.web).as_posix():digest(p) for p in args.web.rglob('*.js')},
            'scope':'Plain single-line labels and captured characters/digits only; local font rasters, no font files or SDK implementation. Font/asset redistribution rights remain unresolved.'}
    (out/'fonts.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(json.dumps({'labels':len(fonts),'output':str(out)}))


if __name__=='__main__':main()
