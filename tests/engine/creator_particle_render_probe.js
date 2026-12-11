() => {
    const cc = window.portCC;
    const scene = cc.director.getScene();
    cc.director.pause();
    cc.profiler.hideStats();
    document.body.style.cssText = 'margin:0;padding:0;overflow:hidden';
    const canvas = document.querySelector('canvas');
    for (let parent = canvas.parentElement; parent && parent !== document.body; parent = parent.parentElement) {
        parent.style.cssText = 'position:absolute;left:0;top:0;margin:0;padding:0;border:0;border-radius:0;width:720px;height:1280px';
    }
    cc.view.resizeWithBrowserSize(false);
    cc.view.setFrameSize(720, 1280);
    cc.view.setDesignResolutionSize(720, 1280, cc.ResolutionPolicy.SHOW_ALL);
    cc.view.setCanvasSize(720, 1280);
    scene.getChildByName('Canvas').active = false;
    const disable = node => {
        for (const component of node.getComponents(cc.MeshRenderer)) component.enabled = false;
        for (const component of node.getComponents(cc.ParticleSystem)) {
            component.stop();
            component.clear();
            component.enabled = false;
        }
        for (const child of node.children) disable(child);
    };
    disable(scene);
    const nodes = {
        flame: scene.getChildByName('plane01').getChildByName('tailFlame').getChildByName('flame01'),
        sheet: scene.getChildByName('movingSceneBg').getChildByName('stone').getChildByName('lightningblue'),
        curve: scene.getChildByName('movingSceneBg').getChildByName('stone').getChildByName('coreWind'),
    };
    const node = nodes.flame;
    node.parent = scene;
    node.active = true;
    node.setPosition(0, 0, 0);
    node.setScale(1, 1, 1);
    node.setRotationFromEuler(0, 0, 0);
    let system = node.getComponent(cc.ParticleSystem);
    system.enabled = true;
    system.prewarm = false;
    system.loop = false;
    system.duration = 10;
    for (const name of ['shapeModule', 'colorOverLifetimeModule', 'sizeOvertimeModule', 'velocityOvertimeModule', 'rotationOvertimeModule', 'textureAnimationModule']) {
        system[name].enable = false;
    }
    const constant = (range, value) => { range.mode = 0; range.constant = value; };
    for (const [name, value] of [['startLifetime', 10], ['startSpeed', 0], ['rateOverTime', 0], ['gravityModifier', 0], ['startSizeX', 10], ['startSizeY', 20], ['startSizeZ', 1]]) {
        constant(system[name], value);
    }
    system.startSize3D = true;
    system.startRotation3D = true;
    const camera = scene.getChildByName('Main Camera').getComponent(cc.Camera);
    camera.clearFlags = 7;
    camera.clearColor = new cc.Color(0, 0, 0, 255);
    window.portParticleRenderCase = test => {
        system.stop();
        system.clear();
        system.enabled = false;
        const currentNode = nodes[test.profile || 'flame'];
        currentNode.parent = scene;
        currentNode.active = true;
        currentNode.setPosition(0, 0, 0);
        currentNode.setScale(1, 1, 1);
        currentNode.setRotationFromEuler(0, 0, 0);
        system = currentNode.getComponent(cc.ParticleSystem);
        system.enabled = true;
        system.stop();
        system.clear();
        system.prewarm = false;
        system.loop = false;
        system.duration = 10;
        system.startSize3D = true;
        system.startRotation3D = true;
        for (const name of ['shapeModule', 'colorOverLifetimeModule', 'sizeOvertimeModule', 'velocityOvertimeModule', 'rotationOvertimeModule', 'textureAnimationModule']) system[name].enable = false;
        for (const [name, value] of [['startLifetime', test.suite ? 1 : 10], ['startSpeed', 0], ['rateOverTime', 0], ['gravityModifier', 0], ['startSizeX', 10], ['startSizeY', test.profile && test.profile !== 'flame' ? 10 : 20], ['startSizeZ', 1]]) constant(system[name], value);
        if (test.profile === 'flame' && test.suite) system.colorOverLifetimeModule.enable = true;
        if (test.profile === 'sheet') system.textureAnimationModule.enable = true;
        if (test.profile === 'curve') {
            system.sizeOvertimeModule.enable = true;
            system.rotationOvertimeModule.enable = true;
            constant(system.rotationOvertimeModule.z, 6);
        }
        system.renderer.renderMode = test.render_mode;
        if (system.renderer._renderMode !== test.render_mode) throw new Error('Render mode was not applied');
        for (const [index, key] of ['startRotationX', 'startRotationY', 'startRotationZ'].entries()) {
            constant(system[key], test.angles[index] * Math.PI / 180);
        }
        const prewarm = test.suite?.startsWith('prewarm');
        if (prewarm) {
            constant(system.startSpeed, test.start_speed || 0);
            constant(system.gravityModifier, test.gravity || 0);
            if (test.front_camera) {
                camera.node.setPosition(0, 0, 30);
                camera.node.setRotationFromEuler(0, 0, 0);
            }
            system.loop = true;
            system.prewarm = true;
            system.duration = test.duration;
            system.simulationSpeed = test.speed;
            constant(system.startLifetime, test.lifetime);
            constant(system.rateOverTime, test.rate);
            system.play();
            for (let step = 0; step < (test.steps || 0); step++) system.update(1 / 60);
        } else {
            system.play();
            system.emit(1, test.suite ? 1 / 60 : 0);
            for (let step = 0; step < (test.steps || 1); step++) system.update(1 / 60);
        }
        system.processor.updateRenderData();
        const count = system.getParticleCount();
        if ((prewarm && count === 0) || (!prewarm && count !== 1)) throw new Error('Unexpected controlled particle count: ' + JSON.stringify({test, count}));
        const particles = (system.processor._particles.data || system.processor._particles._data).slice(0, count);
        const particle = particles[0];
        return {count, declared_3d: system.startRotation3D,
            ages: particles.map(p => p.startLifetime - p.remainingLifetime),
            lifetimes: particles.map(p => p.startLifetime), elapsed: system.time,
            positions: particles.map(p => [p.position.x, p.position.y, p.position.z]),
            start_lifetime: particle.startLifetime, remaining_lifetime: particle.remainingLifetime, frame_index: particle.frameIndex,
            color: [particle.color.x, particle.color.y, particle.color.z, particle.color.w],
            configured_angles: [system.startRotationX.constant, system.startRotationY.constant, system.startRotationZ.constant],
            start_euler: [particle.startEuler.x, particle.startEuler.y, particle.startEuler.z],
            start_quaternion: [particle.startRotation.x, particle.startRotation.y, particle.startRotation.z, particle.startRotation.w]};
    };
    const gl = canvas.getContext('webgl2') || canvas.getContext('webgl');
    return {engine: cc.VERSION, viewport: [720, 1280], ortho_half_height: camera.orthoHeight,
        graphics:{context_attributes:gl.getContextAttributes(),samples:gl.getParameter(gl.SAMPLES)},
        controls: 'Isolated original texture/material on black background; per-case fixed size/modules, explicit emission or loop prewarm, optional constant speed and manual 1/60 updates'};
}
