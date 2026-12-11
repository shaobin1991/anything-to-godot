(options = {}) => {
    const cc = window.portCC;
    const mode = options.mode || 'controlled';
    if (!['controlled', 'animation', 'live'].includes(mode)) throw new Error('Unknown scene capture mode');
    cc.director.pause();
    cc.profiler.hideStats();
    document.body.style.cssText = 'margin:0;padding:0;overflow:hidden';
    const canvas = document.querySelector('canvas');
    const gl = canvas.getContext('webgl2') || canvas.getContext('webgl');
    const graphics = {context_attributes:gl.getContextAttributes(),samples:gl.getParameter(gl.SAMPLES),
        renderer:gl.getParameter(gl.RENDERER),version:gl.getParameter(gl.VERSION)};
    for (let parent = canvas.parentElement; parent && parent !== document.body; parent = parent.parentElement) {
        parent.style.cssText = 'position:absolute;left:0;top:0;margin:0;padding:0;border:0;border-radius:0;width:720px;height:1280px';
    }
    cc.view.resizeWithBrowserSize(false);
    cc.view.setFrameSize(720, 1280);
    cc.view.setDesignResolutionSize(720, 1280, cc.ResolutionPolicy.SHOW_ALL);
    cc.view.setCanvasSize(720, 1280);
    const scene = cc.director.getScene();
    const walk = node => {
        if (options.reset) {
            for (const animation of node.getComponents(cc.Animation)) {
                animation.stop();
                if (animation.enabled && node.activeInHierarchy && animation.playOnLoad && animation.defaultClip) {
                    animation.play(animation.defaultClip.name);
                    const state = animation.getState(animation.defaultClip.name);
                    state.setTime(0); state.sample();
                }
            }
            for (const particle of node.getComponents(cc.ParticleSystem)) {
                particle.stop(); particle.clear();
                if (particle.enabled && node.activeInHierarchy && particle.playOnAwake) particle.play();
            }
        }
        if (mode !== 'live') {
            for (const particle of node.getComponents(cc.ParticleSystem)) {
                particle.stop(); particle.clear(); particle.enabled = false;
            }
        }
        if (mode === 'controlled') {
            for (const animation of node.getComponents(cc.Animation)) {
                if (!animation.defaultClip) continue;
                const state = animation.getState(animation.defaultClip.name) || animation.createState(animation.defaultClip);
                state.play(); state.pause(); state.setTime(node.name === 'fightBoxSettlement' ? 0.8 : 0); state.sample();
            }
        }
        for (const child of node.children) walk(child);
    };
    walk(scene);
    const gm = scene.getChildByName('gameManager').getComponent('GameManager');
    const ui = scene.getChildByName('Canvas').getComponent('UIMain');
    const bg = scene.getChildByName('movingSceneBg').getComponent('MovingSceneBg');
    const labels = [];
    const inspectLabels = node => {
        for (const label of node.getComponents(cc.Label)) {
            if (!node.activeInHierarchy) continue;
            const context = label._assemblerData?.context;
            const measured = context?.measureText(label.string);
            const drawCalls = [];
            if (context) {
                const fillText = context.fillText;
                context.fillText = function (...args) {
                    drawCalls.push({args,baseline:this.textBaseline,align:this.textAlign});
                    return fillText.apply(this,args);
                };
                try { label.updateRenderData(true); }
                finally { context.fillText = fillText; }
            }
            labels.push({text:label.string,font:context?.font,font_size:label.fontSize,line_height:label.lineHeight,
                content_size:[node.getComponent(cc.UITransform).contentSize.width,node.getComponent(cc.UITransform).contentSize.height],
                canvas:[context?.canvas.width,context?.canvas.height],
                draw_calls:drawCalls,metrics:measured ? {ascent:measured.actualBoundingBoxAscent,descent:measured.actualBoundingBoxDescent,font_ascent:measured.fontBoundingBoxAscent,font_descent:measured.fontBoundingBoxDescent} : null});
        }
        for (const child of node.children) inspectLabels(child);
    };
    inspectLabels(scene);
    const animations = [], particles = [];
    const details = (node, path) => {
        for (const animation of node.getComponents(cc.Animation)) {
            const state = animation.defaultClip ? animation.getState(animation.defaultClip.name) : null;
            animations.push({path,clip:animation.defaultClip?.name || '',active:node.activeInHierarchy,
                time:state?.time ?? null,duration:state?.duration ?? null,loop:animation.defaultClip?.wrapMode === 2});
        }
        for (const particle of node.getComponents(cc.ParticleSystem)) {
            const count=particle.processor ? particle.getParticleCount() : 0;
            const cohorts=particle.processor ? (particle.processor._particles.data || particle.processor._particles._data).slice(0,count).map(p=>({
                age:p.startLifetime-p.remainingLifetime,lifetime:p.startLifetime,seed:p.randomSeed,
                position:[p.position.x,p.position.y,p.position.z],velocity:[p.velocity.x,p.velocity.y,p.velocity.z],
                ultimate_velocity:[p.ultimateVelocity.x,p.ultimateVelocity.y,p.ultimateVelocity.z],
                size:[p.size.x,p.size.y,p.size.z],color:[p.color.x,p.color.y,p.color.z,p.color.w],frame:p.frameIndex})) : [];
            particles.push({path,active:node.activeInHierarchy,enabled:particle.enabled,time:particle.time,
                count:particle.processor ? count : null,cohorts,world_position:[node.worldPosition.x,node.worldPosition.y,node.worldPosition.z],
                color_module:particle.colorOverLifetimeModule.enable,size_module:particle.sizeOvertimeModule.enable});
        }
        for (const child of node.children) details(child, path ? path + '/' + child.name : child.name);
    };
    details(scene, '');
    const controls = mode === 'controlled' ? {mode,particles:false,animation_clip_time:0,settlement_clip_time:0.8,resolution:[720,1280]} :
        {mode,particles:mode === 'live',animation_clock:'automatic after explicit visual restart',random_particle_births:'uncontrolled',resolution:[720,1280]};
    if (options.particle_random != null) Object.assign(controls,{particle_random:options.particle_random,
        particle_random_draws:window.portBirthRandom?.draws.length || 0,random_particle_births:'fixed uniform particle input; not a portable seed'});
    return {engine:cc.VERSION,graphics,player:[gm.playerPlane.node.position.x,gm.playerPlane.node.position.y,gm.playerPlane.node.position.z],
        pages:[ui.gameStart.active,ui.game.active,ui.gameOver.active],score:gm._score,
        bullets:gm.bulletRoot.children.length,background:[bg.bg01.position.z,bg.bg02.position.z],life:gm.playerPlane._currLife,
        hud_score:gm.gameScore.string,settlement_score:gm.gameOverScore.string,
        labels,animations,particles,controls};
}
