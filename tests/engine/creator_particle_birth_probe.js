() => {
    const cc = window.portCC;
    if (!['3.3.2', '3.4.2'].includes(cc.VERSION)) throw new Error('Particle birth probe requires Creator 3.3.2 or 3.4.2');
    cc.director.pause();
    const scene = cc.director.getScene(), nodes = [], cases = [];
    const collect = (node,path) => {
        if (node.getComponent(cc.ParticleSystem)) nodes.push({node,path});
        for (const child of node.children) collect(child,path ? path + '/' + child.name : child.name);
    };
    collect(scene,'');
    const vector = value => [value.x,value.y,value.z];
    const tapes = [[0.1],[0.25],[0.5],[0.75],[0.9],[0.13,0.27,0.61,0.43,0.79,0.91,0.17,0.31]];
    for (const {node,path} of nodes) {
        for (let parent=node;parent && parent !== scene;parent=parent.parent) parent.active=true;
        cc.director.resume();cc.director.tick(1/60);cc.director.pause();
        const system = node.getComponent(cc.ParticleSystem);
        const shape=system.shapeModule,thickness=shape.radiusThickness;
        const originalRotation=shape.rotation.clone(), originalPosition=shape.position.clone();
        const configurations=tapes.map(tape=>({tape,thickness}));
        if (window.portBirthShapeTransforms === true) configurations.push({tape:tapes[5],thickness,rotation:[15,25,35],position:[0.25,0.5,-0.25]});
        if (shape.enable && [1,2,4].includes(shape.shapeType)) {
            for (const value of [0,0.35]) configurations.push({tape:tapes[5],thickness:value});
        }
        for (const [index,configuration] of configurations.entries()) {
            const tape=configuration.tape;
            shape.radiusThickness=configuration.thickness;
            shape.rotation=configuration.rotation ? new cc.Vec3(...configuration.rotation) : originalRotation;
            shape.position=configuration.position ? new cc.Vec3(...configuration.position) : originalPosition;
            system.stop();system.clear();system.prewarm=false;
            system.rateOverTime.mode=0;system.rateOverTime.constant=0;
            const random = window.portBirthRandom;
            random.tape=tape;random.draws=[];random.index=0;random.active=true;
            try {
                system.play();system.emit(1,1/60);
                if (system.getParticleCount() !== 1) throw new Error('Birth probe requires exactly one particle');
                const particle=(system.processor._particles.data || system.processor._particles._data)[0];
                cases.push({path,name:path.replaceAll('/','-')+'-'+index,tape,radius_thickness:configuration.thickness,draws:[...random.draws],
                    shape_rotation:vector(shape.rotation),shape_position:vector(shape.position),
                    start_lifetime:particle.startLifetime,position:vector(particle.position),velocity:vector(particle.velocity),
                    size:vector(particle.startSize).slice(0,2),euler:vector(particle.startEuler),
                    color:[particle.startColor.x,particle.startColor.y,particle.startColor.z,particle.startColor.w],
                    random_seed:particle.randomSeed});
            } finally { random.active=false;system.stop();system.clear(); }
        }
        shape.radiusThickness=thickness;
        shape.rotation=originalRotation;shape.position=originalPosition;
    }
    const seeds=[0,1,2,100,32767,32768,65535,2147483646,...Array.from({length:100},(_,i)=>(i*15485863)%2147483647)];
    return {engine:cc.VERSION,cases,pseudo_random:seeds.map(seed=>({seed,value:cc.math.pseudoRandom(seed)})),
        scope:'Fixed uniform inputs and immediate post-emit birth state; no prewarm, motion, lifetime-module or image parity'};
}
