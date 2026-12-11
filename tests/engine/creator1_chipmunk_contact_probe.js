(scenario) => {
    if (cc.ENGINE_VERSION !== '1.0.1') throw new Error('Expected Creator 1.0.1');
    if (!['floor','bullet-meteor','tangent','bullet-floor'].includes(scenario)) throw new Error('Unsupported scenario');
    cc.director.pause(); cc.director.stopAnimation();
    const g = cc.find('/game').getComponent('game');
    const scene = cc.director.getScene();
    let step = 0, insideStep = false;
    const events = [], samples = [];
    const originalStep = g.space.step;
    g.space.step = function(dt) {
        insideStep = true;
        try { return originalStep.call(this,dt); }
        finally { insideStep = false; }
    };
    for (const name of ['removeShape','removeBody']) {
        const original = g.space[name];
        g.space[name] = function(object) {
            events.push({step, kind:name, inside_step:insideStep, position:[object.body?.p.x ?? object.p.x, object.body?.p.y ?? object.p.y]});
            return original.call(this,object);
        };
    }
    const addChild = scene.addChild;
    scene.addChild = function(node) {
        if(node.name.startsWith('anim-explosion')) events.push({step,kind:'explosion',name:node.name,position:[node.x,node.y],inside_step:insideStep});
        return addChild.call(this,node);
    };
    cc.audioEngine.playEffect = () => {events.push({step,kind:'sound',inside_step:insideStep}); return 0;};
    const bodies = [];
    if(scenario !== 'bullet-floor') {
        g.createMeteor();
        const node = scene.children[scene.children.length-1];
        const body = node.getComponent('meteor').body;
        const p = scenario === 'floor' ? [300,150] : [400,300];
        const v = scenario === 'floor' ? [0,-100] : [0,0];
        body.setPos(cp.v(...p)); body.setVel(cp.v(...v)); node.setPosition(...p);
        bodies.push({kind:'meteor',node,body,component:node.getComponent('meteor')});
    }
    if(scenario !== 'floor') {
        g.createBullet(scenario==='tangent'?424.999:400,scenario==='bullet-floor'?150:200,200,0);
        const node=scene.children[scene.children.length-1];
        const component=node.getComponent('bullet'),body=component.body;
        if(scenario==='bullet-floor') body.setVel(cp.v(0,-100));
        bodies.push({kind:'bullet',node,body,component});
    }
    for(step=1;step<=60;step++) {
        g.update(1/60);
        for(const b of bodies) if(g.space.containsBody(b.body)) b.component.update(1/60);
        samples.push({step,bodies:bodies.map(b=>({kind:b.kind,present:g.space.containsBody(b.body),position:[b.body.p.x,b.body.p.y],velocity:[b.body.vx,b.body.vy],node:[b.node.x,b.node.y]}))});
    }
    return {version:cc.ENGINE_VERSION,scenario,dt:1/60,events,samples};
}
