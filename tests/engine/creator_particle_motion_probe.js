() => {
    const cc = window.portCC;
    if (cc.VERSION !== '3.4.2') throw new Error('Motion probe requires Creator 3.4.2');
    const system = window.portMotionSystem;
    const random = window.portBirthRandom;
    if (!system || !random) throw new Error('Supply an initialized emitter and birth random wrapper');
    cc.director.pause();
    const node = system.node;
    node.parent = cc.director.getScene();
    node.active = true;
    node.setPosition(0, 0, 0);
    node.setScale(1, 1, 1);
    const constant = (range, value) => { range.mode = 0; range.constant = value; };
    const range = (curve, low, high) => { curve.mode = 3; curve.constantMin = low; curve.constantMax = high; };
    const vector = value => [value.x, value.y, value.z];
    const clocks = [
        {name: '60hz', lifetime: 0.55, deltas: Array(60).fill(1 / 60)},
        {name: '30hz', lifetime: 0.7, deltas: Array(40).fill(1 / 30)},
        {name: 'variable', lifetime: 0.6, deltas: Array.from({length: 60}, (_, i) => [1 / 120, 1 / 30, 1 / 60][i % 3])},
        {name: 'exact-boundary', lifetime: 0.25, deltas: Array(16).fill(1 / 32)},
        {name: 'linear-curve', curve: 0, lifetime: 0.55, deltas: Array(60).fill(1 / 60)},
        {name: 'step-curve', curve: 1, lifetime: 7 / 32, deltas: Array(16).fill(1 / 32)},
        {name: 'cubic-curve', curve: 2, lifetime: 0.55, deltas: Array(60).fill(1 / 60)},
    ];
    const cases = [];
    for (const gravity of [0, 1, -0.5]) {
        for (const rotation of [[0, 0, 0], [15, 25, 35]]) {
            for (const clock of clocks) {
                if (gravity === 0 && clock.curve === undefined) continue;
                for (const uniform of [0.13, 0.73]) {
                    system.stop();
                    system.clear();
                    node.setRotationFromEuler(...rotation);
                    system.prewarm = false;
                    system.loop = false;
                    system.duration = 10;
                    system.simulationSpeed = 1;
                    system.bursts = [];
                    system.startRotation3D = false;
                    system.startSize3D = false;
                    system.renderer.renderMode = 0;
                    for (const key of ['shapeModule', 'colorOverLifetimeModule', 'sizeOvertimeModule', 'velocityOvertimeModule', 'rotationOvertimeModule', 'textureAnimationModule', 'forceOvertimeModule', 'limitVelocityOvertimeModule']) {
                        if (system[key]) system[key].enable = false;
                    }
                    for (const [key, value] of Object.entries({startLifetime: clock.lifetime, startSpeed: 2.5, rateOverTime: 0, rateOverDistance: 0, gravityModifier: gravity, startSizeX: 1, startSizeY: 1, startSizeZ: 1, startRotationZ: 0})) constant(system[key], value);
                    const velocity = system.velocityOvertimeModule;
                    velocity.enable = true;
                    velocity.space = 1;
                    range(velocity.x, 0.25, 0.75);
                    range(velocity.y, -0.5, 0.25);
                    range(velocity.z, -0.3, 0.7);
                    range(velocity.speedModifier, 0.5, 1.5);
                    const velocityCurves = {};
                    if (clock.curve !== undefined) {
                        for (const [key, values, multiplier] of [['x', [0.2, 0.8, -0.2], 0.75], ['speedModifier', [0.5, 1.6, 0.8], 1.25]]) {
                            const times = [0, 0.5, 1];
                            const keys = values.map(value => ({value, interpolationMode: clock.curve, leftTangent: 0.2, rightTangent: -0.75, tangentWeightMode: 0, easingMethod: 0}));
                            velocity[key].mode = 1;
                            velocity[key].multiplier = multiplier;
                            velocity[key].spline.assignSorted(times, keys);
                            velocityCurves[key] = {mode: 1, multiplier, spline: {_times: times, _values: keys}};
                        }
                    }
                    Object.assign(random, {active: true, tape: [uniform], index: 0, draws: []});
                    const snapshots = [];
                    try {
                        system.play();
                        system.emit(1, clock.deltas[0]);
                        for (const [tick, delta] of clock.deltas.entries()) {
                            system.update(delta);
                            const count = system.getParticleCount();
                            if (count > 1) throw new Error('Motion fixture emitted extra particles');
                            const state = {tick: tick + 1, count};
                            if (count) {
                                const p = (system.processor._particles.data || system.processor._particles._data)[0];
                                Object.assign(state, {position: vector(p.position), velocity: vector(p.velocity), ultimate_velocity: vector(p.ultimateVelocity), age: p.startLifetime - p.remainingLifetime, lifetime: p.startLifetime});
                            }
                            snapshots.push(state);
                        }
                        if (snapshots[0].count !== 1 || snapshots.at(-1).count !== 0) throw new Error('Fixture must cover birth and expiry');
                        const q = node.rotation;
                        cases.push({name: `${gravity}/${rotation.join(',')}/${clock.name}/${uniform}`, clock: clock.name, gravity, uniform, quaternion: [q.x, q.y, q.z, q.w], lifetime: clock.lifetime, velocity_curves: velocityCurves, deltas: clock.deltas, draws: [...random.draws], snapshots});
                    } finally {
                        random.active = false;
                        system.stop();
                        system.clear();
                    }
                }
            }
        }
    }
    return {engine: cc.VERSION, cases, scope: 'Controlled birth through expiry; zero or nonzero local gravity plus ranged velocity/speed, identity or rotated emitter, explicit source updates; no scheduler or rendered-motion acceptance'};
}
