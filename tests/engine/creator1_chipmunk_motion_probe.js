() => {
    if (cc.ENGINE_VERSION !== '1.0.1') throw new Error('Expected Creator 1.0.1');
    cc.director.pause();
    cc.director.stopAnimation();
    const game = cc.find('/game').getComponent('game');
    const scene = cc.director.getScene();
    const cases = [];
    for (const dt of [1 / 60, 1 / 30, 0.1]) {
        game.createBullet(400, 400, 400, 30);
        const node = scene.children[scene.children.length - 1];
        const component = node.getComponent('bullet');
        const body = component.body;
        const samples = [];
        for (let step = 1; step <= 20; step++) {
            game.update(dt);
            component.update(dt);
            samples.push({step, position: [body.p.x, body.p.y],
                velocity: [body.vx, body.vy], node: [node.x, node.y],
                angle: node.rotation, lifetime: component.lifeTime});
        }
        cases.push({dt, initial_position: [400, 400],
            initial_velocity: [Math.sin(Math.PI / 6) * 400, Math.cos(Math.PI / 6) * 400],
            gravity: [0, game.gravity], shape_size: [14, 22], samples});
    }
    return {version: cc.ENGINE_VERSION, cases};
}
