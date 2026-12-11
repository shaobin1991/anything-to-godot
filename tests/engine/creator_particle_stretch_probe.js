() => {
    const cc = window.portCC;
    if (cc.VERSION !== '3.3.2') throw new Error('Stretch probe requires Creator 3.3.2');
    cc.director.pause();
    const scene = cc.director.getScene();
    const node = scene.getChildByPath('plane01/explode/path');
    for (let parent = node; parent; parent = parent.parent) parent.active = true;
    cc.director.resume(); cc.director.tick(1 / 60); cc.director.pause();
    const system = node.getComponent(cc.ParticleSystem);
    const disable = current => {
        for (const mesh of current.getComponents(cc.MeshRenderer)) mesh.enabled = false;
        for (const particle of current.getComponents(cc.ParticleSystem)) {
            particle.stop(); particle.clear(); particle.enabled = false;
        }
        for (const child of current.children) disable(child);
    };
    disable(scene);
    scene.getChildByName('Canvas').active = false;
    node.parent = scene; node.active = true;
    node.setPosition(0, 0, 0);
    system.enabled = true; system.prewarm = false; system.loop = false;
    system.bursts.length = 0;
    system.renderer.renderMode = 1;
    const constant = (range, value) => { range.mode = 0; range.constant = value; };
    for (const name of ['shapeModule', 'colorOverLifetimeModule', 'sizeOvertimeModule',
        'velocityOvertimeModule', 'rotationOvertimeModule', 'textureAnimationModule']) system[name].enable = false;
    for (const name of ['startSpeed', 'rateOverTime', 'gravityModifier', 'startRotationX', 'startRotationY', 'startRotationZ']) constant(system[name], 0);
    constant(system.startLifetime, 10);
    system.startSize3D = true; system.startRotation3D = false;
    const white = document.createElement('canvas'); white.width = white.height = 1;
    const context = white.getContext('2d'); context.fillStyle = 'white'; context.fillRect(0, 0, 1, 1);
    const texture = new cc.Texture2D(); texture.image = new cc.ImageAsset(white);
    system.getMaterialInstance(0).setProperty('mainTexture', texture);
    const camera = scene.getChildByName('Main Camera').getComponent(cc.Camera);
    camera.node.setPosition(0, 0, 30); camera.node.setRotationFromEuler(0, 0, 0);
    camera.orthoHeight = 10; camera.clearFlags = 7; camera.clearColor = new cc.Color(0, 0, 0, 255);
    cc.profiler.hideStats();
    cc.view.resizeWithBrowserSize(false);
    cc.view.setFrameSize(720, 1280); cc.view.setDesignResolutionSize(720, 1280, cc.ResolutionPolicy.SHOW_ALL);
    cc.view.setCanvasSize(720, 1280);
    const canvas = document.querySelector('canvas');
    const gl = canvas.getContext('webgl2') || canvas.getContext('webgl');
    if (canvas.width !== 720 || canvas.height !== 1280) throw new Error('Unexpected source framebuffer size');
    const image = document.createElement('canvas'); image.width = 720; image.height = 1280;
    const pixels = new Uint8Array(720 * 1280 * 4);
    const cases = [];
    const configurations = [
        ['size', 0, 1, [2, 0, 0], [1, 1, 1], 0],
        ['velocity', 1, 0, [2, 0, 0], [1, 1, 1], 0],
        ['combined', 0.5, 2, [2, 0, 0], [1, 1, 1], 0],
        ['vertical', 0, 1, [0, 2, 0], [1, 1, 1], 0],
        ['scaled-size', 0, 1, [2, 0, 0], [2, 3, 1], 0],
        ['rotated', 0, 1, [2, 0, 0], [1, 1, 1], 90],
        ['scaled-velocity', 1, 0, [2, 0, 0], [2, 3, 1], 0],
        ['diagonal', 0.5, 1, [2, 2, 0], [1, 1, 1], 0],
    ];
    for (const [name, velocity_scale, length_scale, velocity, scale, rotation] of configurations) {
        system.stop(); system.clear();
        node.setScale(...scale); node.setRotationFromEuler(0, 0, rotation);
        const size = [1, 1.5, 2];
        for (const [index, key] of ['startSizeX', 'startSizeY', 'startSizeZ'].entries()) constant(system[key], size[index]);
        system.renderer.velocityScale = velocity_scale; system.renderer.lengthScale = length_scale;
        system.play(); system.emit(1, 0); system.update(1 / 60);
        const particle = (system.processor._particles.data || system.processor._particles._data)[0];
        particle.position.set(0, 0, 0); particle.velocity.set(...velocity); particle.ultimateVelocity.set(...velocity);
        particle.size.set(...size); particle.color.set(255, 255, 255, 255);
        system.processor.updateRenderData(); camera.camera.update(true); cc.director.root.frameMove(0);
        gl.readPixels(0, 0, 720, 1280, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
        if (gl.getError() !== gl.NO_ERROR) throw new Error('Source framebuffer read failed');
        const flipped = new Uint8ClampedArray(pixels.length);
        for (let row = 0; row < 1280; row++) flipped.set(pixels.subarray(row * 720 * 4, (row + 1) * 720 * 4), (1279 - row) * 720 * 4);
        image.getContext('2d').putImageData(new ImageData(flipped, 720, 1280), 0, 0);
        cases.push({name, velocity_scale, length_scale, velocity, scale, rotation, size,
            source_png: image.toDataURL('image/png').split(',')[1]});
    }
    return {engine: cc.VERSION, cases, samples: gl.getParameter(gl.SAMPLES),
        scope: 'Single white stretched quads at explicit static state; camera-facing planar geometry only'};
}
