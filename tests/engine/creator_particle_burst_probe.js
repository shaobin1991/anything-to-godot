() => {
    const cc = window.portCC;
    if (cc.VERSION !== '3.3.2') throw new Error('Burst probe requires Creator 3.3.2');
    cc.director.pause();
    const scene = cc.director.getScene();
    const template = scene.getChildByPath('plane01/explode/genericexplosionbigsheet');
    const cases = [];
    for (const dt of [1 / 60, 1 / 30, 0.07, 0.12, 0.35, 0.5, 1.0]) {
        const node = cc.instantiate(template);
        node.active = false;
        const system = node.getComponent(cc.ParticleSystem);
        system.playOnAwake = false;
        system.prewarm = false;
        system.loop = false;
        system.startLifetime.mode = 0;
        system.startLifetime.constant = 1;
        system.rateOverTime.mode = 0;
        system.rateOverTime.constant = 0;
        for (const name of ['startSpeed', 'gravityModifier']) {
            system[name].mode = 0;
            system[name].constant = 0;
        }
        for (const name of ['shapeModule', 'colorOverLifetimeModule', 'sizeOvertimeModule',
            'velocityOvertimeModule', 'rotationOvertimeModule', 'textureAnimationModule']) system[name].enable = false;
        scene.addChild(node);
        node.active = true;
        system.stop(); system.clear();
        const calls = [], snapshots = [];
        const emit = system.emit;
        system.emit = function (...args) {
            const value = emit.apply(this, args);
            calls.push({time: this.time, count: args[0], lifetime_extension: args[1]});
            return value;
        };
        try {
            system.play();
            for (let step = 0; step < Math.ceil(1.5 / dt); step++) {
                system.update(dt);
                const pool = system.processor._particles.data || system.processor._particles._data;
                snapshots.push({time: system.time, count: system.getParticleCount(),
                    cohorts: pool.slice(0, system.getParticleCount()).map(particle => ({
                        age: particle.startLifetime - particle.remainingLifetime, lifetime: particle.startLifetime}))});
            }
            const encoded = new DataView(new ArrayBuffer(8));
            encoded.setFloat64(0, dt, true);
            cases.push({dt, dt_bytes: Array.from(new Uint8Array(encoded.buffer)), calls, snapshots});
        } finally {
            system.emit = emit;
            system.stop(); system.clear(); node.destroy();
        }
    }
    return {engine: cc.VERSION, cases, scope: 'Fresh single-group non-looping burst count/age/lifetime; no rendering or activation-phase equivalence'};
}
