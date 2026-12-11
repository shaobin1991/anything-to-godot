() => {
    const cc = window.portCC;
    if (cc.VERSION !== '3.4.2') throw new Error('Emission probe requires Creator 3.4.2');
    const system = window.portEmissionSystem;
    const random = window.portBirthRandom;
    const inputs = window.portEmissionCases;
    if (!system || !random || !inputs) throw new Error('Supply emitter, random wrapper and cases');
    cc.director.pause();
    const Burst = cc.Burst || system.bursts[0]?.constructor;
    if (!Burst) throw new Error('Supply an emitter with a burst constructor');
    system.node.parent = cc.director.getScene();
    system.node.active = true;
    system.node.setPosition(0, 0, 0);
    system.node.setRotationFromEuler(0, 0, 0);
    system.node.setScale(1, 1, 1);
    const constant = (range, value) => { range.mode = 0; range.constant = value; };
    const configure = (range, definition) => {
        range.mode = definition.mode;
        if (definition.mode === 0) range.constant = definition.constant;
        else if (definition.mode === 3) {
            range.constantMin = definition.constantMin;
            range.constantMax = definition.constantMax;
        } else if (definition.mode === 1) {
            range.multiplier = definition.multiplier;
            range.spline.assignSorted(definition.spline._times, definition.spline._values);
        } else throw new Error('Unsupported fixture curve');
    };
    const cases = [];
    for (const test of inputs) {
        system.stop(); system.clear();
        system.prewarm = false;
        system.playOnAwake = false;
        system.loop = test.loop;
        system.duration = test.duration;
        system.simulationSpeed = 1;
        system.capacity = test.capacity;
        system.renderCulling = false;
        system.startSize3D = false;
        system.startRotation3D = false;
        system.renderer.renderMode = 0;
        for (const name of ['shapeModule', 'colorOverLifetimeModule', 'sizeOvertimeModule', 'velocityOvertimeModule', 'rotationOvertimeModule', 'textureAnimationModule', 'forceOvertimeModule', 'limitVelocityOvertimeModule']) {
            if (system[name]) system[name].enable = false;
        }
        for (const [key, value] of Object.entries({startDelay: 0, rateOverDistance: 0, startSpeed: 0, gravityModifier: 0, startSizeX: 1, startSizeY: 1, startSizeZ: 1, startRotationZ: 0})) constant(system[key], value);
        configure(system.startLifetime, test.lifetime);
        configure(system.rateOverTime, test.rate);
        for (const [key, definition] of Object.entries(test.birth || {})) configure(system[key], definition);
        system.bursts = test.bursts.map(definition => {
            const burst = new Burst();
            burst.time = definition._time;
            burst.repeatCount = definition._repeatCount;
            burst.repeatInterval = definition.repeatInterval;
            configure(burst.count, definition.count);
            return burst;
        });
        const originalEmit = system.emit;
        const calls = [];
        let tick = 0;
        system.emit = function (count, extension) {
            const before = system.getParticleCount();
            const result = originalEmit.call(this, count, extension);
            calls.push({tick, requested: count, accepted: system.getParticleCount() - before, extension});
            return result;
        };
        Object.assign(random, {active: true, tape: [0.13], index: 0, draws: []});
        const snapshots = [];
        try {
            system.play();
            for (const [index, delta] of test.deltas.entries()) {
                tick = index + 1;
                const action = test.actions?.[String(tick)];
                if (action === 'clear') system.clear();
                if (action === 'restart') { system.stop(); system.clear(); system.play(); }
                if (test.drive === 'director') {
                    for (const child of cc.director.getScene().children) {
                        if (child !== system.node) child.active = false;
                    }
                    cc.director.resume();
                    cc.director.tick(delta);
                    cc.director.pause();
                } else system.update(delta);
                const count = system.getParticleCount();
                const particles = (system.processor._particles.data || system.processor._particles._data).slice(0, count);
                snapshots.push({tick, count, cohorts: particles.map(p => ({age: p.startLifetime - p.remainingLifetime, lifetime: p.startLifetime, birth_speed: Math.hypot(p.velocity.x, p.velocity.y, p.velocity.z), birth_size: p.startSize.x, birth_angle: p.startEuler.z}))});
            }
            if (new Uint8Array(new Uint32Array([0x01020304]).buffer)[0] !== 4) throw new Error('Little-endian delta encoding required');
            const deltaBytes = test.deltas.map(delta => Array.from(new Uint8Array(new Float64Array([delta]).buffer)));
            cases.push({configuration: {...test, delta_bytes: deltaBytes}, calls, snapshots});
        } finally {
            random.active = false;
            system.emit = originalEmit;
            system.stop(); system.clear();
        }
    }
    return {engine: cc.VERSION, cases, scope: 'Initialized explicit-play emitters; declared direct updates or Director ticks; counts, accepted births and cohort parameters with fixed uniforms; no rendering, pool order or activation-phase acceptance'};
}
