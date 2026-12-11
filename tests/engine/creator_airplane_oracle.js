() => {
    const cc = window.portCC;
    cc.director.pause();
    const scene = cc.director.getScene();
    const gm = scene.getChildByName('gameManager').getComponent('GameManager');
    const ui = scene.getChildByName('Canvas').getComponent('UIMain');
    const player = gm.playerPlane;
    const vec = v => [v.x, v.y, v.z];
    const bullet = node => {
        const c = node.getComponent('Bullet');
        return {position: vec(node.position), speed: c._bulletSpeed, direction: c._direction,
            enemy: c._isEnemyBullet, group: node.getComponent(cc.BoxCollider).getGroup()};
    };
    const clear = () => gm._destroyAll();
    const cases = {};
    gm.gameOver();
    ui.returnMain();
    gm._init();
    cases.initial = {position: vec(player.node.position), life: player._currLife, shoot_time: gm.shootTime, plane_speed: ui.planeSpeed};
    ui._touchStart({}, null);
    ui._touchEnd({}, null);
    cases.first_click = {started: gm.isGameStart, shooting: gm._isShooting, menu: ui.gameStart.active};
    ui._touchStart({}, null);
    ui._touchMove({getDelta: () => new cc.Vec2(100, -50)}, null);
    cases.drag = vec(player.node.position);
    gm.update(1 / 60);
    cases.first_shot = gm.bulletRoot.children.map(bullet);
    ui._touchEnd({}, null);
    clear();
    for (const [key, method] of [['m', 'createPlayerBulletM'], ['h', 'createPlayerBulletH'], ['s', 'createPlayerBulletS']]) {
        gm[method]();
        const before = gm.bulletRoot.children.map(bullet);
        for (const node of [...gm.bulletRoot.children]) node.getComponent('Bullet').update(0.001);
        cases[key] = {before, after: gm.bulletRoot.children.map(bullet)};
        clear();
    }
    gm.gameReStart();
    gm.isShooting(true);
    gm.update(0.1);
    const exact = gm.bulletRoot.children.length;
    gm.update(0.0001);
    cases.timer_boundary = [exact, gm.bulletRoot.children.length];
    gm.isShooting(false);
    clear();
    gm.createEnemyPlane();
    const enemy = gm.node.children[0];
    const enemyComp = enemy.getComponent('EnemyPlane');
    cases.enemy = {name: enemy.name, position: vec(enemy.position), speed: enemyComp._enemySpeed, need_bullet: enemyComp._needBullet};
    enemyComp.update(0.5);
    cases.enemy.exact_threshold_shots = gm.bulletRoot.children.length;
    enemyComp.update(0.001);
    cases.enemy.after = vec(enemy.position);
    cases.enemy.bullets = gm.bulletRoot.children.map(bullet);
    enemyComp._currCreateBulletTime = 0.49;
    enemyComp.show(gm, enemyComp._enemySpeed, true);
    cases.enemy.retained_timer = enemyComp._currCreateBulletTime;
    clear();
    for (const [key, method] of [['formation1', 'createCombination1'], ['formation2', 'createCombination2']]) {
        gm[method]();
        cases[key] = gm.node.children.map(node => ({position: vec(node.position), speed: node.getComponent('EnemyPlane')._enemySpeed, need_bullet: node.getComponent('EnemyPlane')._needBullet}));
        clear();
    }
    gm.createBulletProp();
    const prop = gm.node.children[0];
    const propComp = prop.getComponent('BulletProp');
    propComp.update(0.001);
    cases.prop = {name: prop.name, position: vec(prop.position), speed: propComp._propSpeed, x_speed: propComp._propXSpeed};
    propComp._onTriggerEnter({selfCollider: prop.getComponent(cc.BoxCollider)});
    cases.prop.bullet_type = gm._bulletType;
    clear();
    player.init();
    player._onTriggerEnter({otherCollider: {material: {friction: 100}, getGroup: () => 16}});
    cases.ignored_contact_life = player._currLife;
    cases.life = [];
    cases.blood_scale = [];
    for (let i = 0; i < 5; i++) {
        player._onTriggerEnter({otherCollider: {material: {friction: 0}, getGroup: () => 16}});
        cases.life.push(player._currLife);
        cases.blood_scale.push(player.bloodFace.scale.x);
    }
    gm.addScore();
    gm.addScore();
    gm.update(0);
    cases.game_over = {started: gm.isGameStart, visible: gm.gameOverPage.active, score: gm.gameOverScore.string, bullets: gm.bulletRoot.children.length, enemies: gm.node.children.length};
    ui.reStart();
    cases.restart = {started: gm.isGameStart, life: player._currLife, score: gm._score, bullet_type: gm._bulletType, position: vec(player.node.position)};
    gm.gameOver();
    ui.returnMain();
    cases.return_main = {started: gm.isGameStart, menu: ui.gameStart.active, over: ui.gameOver.active};
    const find = path => path.split('/').reduce((node, part) => node.getChildByName(part), scene);
    const pose = (node, path = '') => {
        const sprite = node.getComponent(cc.Sprite);
        const result = [{path, position: vec(node.position), scale: vec(node.scale), euler:vec(node.eulerAngles),
            rotation: [node.rotation.x,node.rotation.y,node.rotation.z,node.rotation.w],
            color: sprite ? [sprite.color.r,sprite.color.g,sprite.color.b,sprite.color.a] : null}];
        for (const child of node.children) result.push(...pose(child, path ? path + '/' + child.name : child.name));
        return result;
    };
    const animations = [];
    for (const [path,times] of [['movingSceneBg/stone',[0,0.125,0.25,0.5,0.75,1,1.5,2,2.5,3]],
        ['movingSceneBg/ball',[0,2,4,6,8]], ['Canvas/gameOver/fightBoxSettlement',[0,0.2,0.4,0.6,0.8]]]) {
        const root = find(path);
        const component = root.getComponent(cc.Animation);
        const state = component.getState(component.defaultClip.name);
        state.play();
        state.pause();
        const samples = [];
        for (const time of times) {
            state.setTime(time);
            state.sample();
            samples.push({time, nodes:pose(root)});
        }
        animations.push({path,name:component.defaultClip.name,speed:state.speed,samples});
    }
    const ps = find('plane01/tailFlame/flame01').getComponent(cc.ParticleSystem);
    const processor = ps.processor || ps._processor || {};
    const particle_probe = {count:ps.getParticleCount(),keys:Object.keys(ps),processor_keys:Object.keys(processor),
        processor_methods:Object.getOwnPropertyNames(Object.getPrototypeOf(processor))};
    const particle_samples = [];
    for (const path of ['plane01/tailFlame/flame01','movingSceneBg/stone/coreWind','cloudStars/smoke3','plane01/explode/glowparticlesgenericsheet']) {
        const node = find(path);
        const system = node.getComponent(cc.ParticleSystem);
        for (let parent=node;parent && parent!==scene;parent=parent.parent) parent.active=true;
        system.stop();
        system.clear();
        const prewarm = system._prewarm;
        system._prewarm=false;
        system.play();
        const snapshots=[];
        const motion_trace=[];
        let trackedParticle=null;
        for(let tick=1;tick<=60;tick++) {
            system.update(1/60);
            if(path.endsWith('glowparticlesgenericsheet')) {
                const storage=system.processor._particles;
                const particles=(storage.data || storage._data || []).slice(0,system.getParticleCount());
                if(!trackedParticle) trackedParticle=particles[0];
                if(trackedParticle && particles.includes(trackedParticle)) {
                    motion_trace.push({tick,position:vec(trackedParticle.position),velocity:vec(trackedParticle.velocity),
                        ultimate_velocity:vec(trackedParticle.ultimateVelocity),remaining_lifetime:trackedParticle.remainingLifetime,
                        start_lifetime:trackedParticle.startLifetime,random_seed:trackedParticle.randomSeed});
                }
            }
            if([1,20,30,60].includes(tick)) {
                const storage=system.processor._particles;
                const particles=(storage.data || storage._data || []).slice(0,system.getParticleCount());
                const scalarOrVector=value => typeof value==='number' || typeof value==='boolean' ? value :
                    value && ['x','y','z','w'].every(k=>typeof value[k]==='number') ? [value.x,value.y,value.z,value.w] :
                    value && ['x','y','z'].every(k=>typeof value[k]==='number') ? vec(value) :
                    value && ['r','g','b','a'].every(k=>typeof value[k]==='number') ? [value.r,value.g,value.b,value.a] : undefined;
                snapshots.push({tick,count:system.getParticleCount(),node_scale:vec(system.processor._node_scale),
                    storage_keys:Object.keys(storage),particles:particles.slice(0,2).map(p=>Object.fromEntries(
                        Object.entries(p).map(([k,v])=>[k,scalarOrVector(v)]).filter(([,v])=>v!==undefined)))});
            }
        }
        particle_samples.push({path,world_gravity:vec(cc.PhysicsSystem.instance.gravity),
            processor_gravity:typeof system.processor._gravity==='number' ? system.processor._gravity : vec(system.processor._gravity),
            world_rotation:[node.worldRotation.x,node.worldRotation.y,node.worldRotation.z,node.worldRotation.w],
            controls:{step:1/60,ticks:60,prewarm:false,original_prewarm:prewarm,random:'uncontrolled'},snapshots,motion_trace});
        system.stop();
        system._prewarm=prewarm;
    }
    return {schema_version: 1, engine: cc.VERSION, method: 'Original runtime component methods called manually with controlled arguments; no frame-loop or physics parity claim', cases,
        visual:{method:'Original AnimationState.sample at explicit clip times; controlled particle stepping with uncontrolled random values',animations,particle_probe,particle_samples,
            euler_probe: {angles:[20,30,40],quaternion:(()=>{const q=cc.Quat.fromEuler(new cc.Quat(),20,30,40);return [q.x,q.y,q.z,q.w];})()}}};
}
