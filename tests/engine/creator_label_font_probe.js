() => {
    const cc = window.portCC;
    cc.director.pause();
    const scene = cc.director.getScene();
    cc.profiler.hideStats();
    const ui = scene.getChildByName('Canvas').getComponent('UIMain');
    ui.gameOver.active = true;
    const result = [];
    const walk = (node,path) => {
        for (const label of node.getComponents(cc.Label)) {
            if (!label._isSystemFontUsed || label.isBold || label.isItalic || label.isUnderline || label.string.includes('\n')) {
                throw new Error('Only plain single-line system labels are supported: '+path);
            }
            label.updateRenderData(true);
            const context = label._assemblerData?.context;
            if (!context) throw new Error('Expected pinned runtime label canvas: '+path);
            const calls = [];
            const original = context.fillText;
            context.fillText = function (...args) { calls.push({args,baseline:this.textBaseline}); return original.apply(this,args); };
            try { label.updateRenderData(true); }
            finally { context.fillText = original; }
            if (calls.length !== 1 || calls[0].baseline !== 'alphabetic') throw new Error('Unexpected label draw scope');
            const baseline = calls[0].args[2];
            const height = context.canvas.height;
            const chars = [...new Set([...label.string,...'0123456789'])];
            const advance = chars.map(c=>context.measureText(c).width);
            const width = Math.ceil(Math.max(...advance))+4;
            const cellHeight = height+4;
            const atlas = document.createElement('canvas');
            atlas.width = width*16; atlas.height=cellHeight*Math.ceil(chars.length/16);
            const ctx=atlas.getContext('2d');
            ctx.font=context.font;ctx.textAlign='left';ctx.textBaseline='alphabetic';ctx.fillStyle='white';
            const glyphs=chars.map((char,i)=>{
                const x=(i%16)*width+2,y=Math.floor(i/16)*cellHeight+2;
                ctx.fillText(char,x,y+baseline);
                return {code:char.codePointAt(0),x,y,width:width-4,height,advance:advance[i]};
            });
            const size=node.getComponent(cc.UITransform).contentSize;
            result.push({path,font_size:label.fontSize,font:context.font,baseline,canvas_height:height,
                content_height:size.height,atlas_width:atlas.width,atlas_height:atlas.height,glyphs,png:atlas.toDataURL('image/png'),
                original_text:label.string,static_png:/\D/.test(label.string) ? context.canvas.toDataURL('image/png') : null});
        }
        for(const child of node.children) walk(child,path+'/'+child.name);
    };
    walk(scene,scene.name);
    if(result.length!==6) throw new Error('Expected the pinned tutorial six labels');
    return {engine:cc.VERSION,labels:result};
}
