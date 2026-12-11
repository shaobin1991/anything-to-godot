(options = {}) => {
    const cc = window.portCC;
    cc.director.pause();
    const scene = cc.director.getScene();
    const gm = scene.getChildByName('gameManager').getComponent('GameManager');
    const ui = scene.getChildByName('Canvas').getComponent('UIMain');
    const bg = scene.getChildByName('movingSceneBg').getComponent('MovingSceneBg');
    if (gm.isGameStart || gm.node.children.length || gm.bulletRoot.children.length || !ui.gameStart.active || ui.gameOver.active) {
        throw new Error('Replay requires the original fresh menu state');
    }
    gm._init(); bg._init();
    const vector = v => [v.x,v.y,v.z];
    let ticks = 0;
    const countTick = () => ticks++;
    cc.director.on(cc.Director.EVENT_BEFORE_UPDATE, countTick);
    const combat = options.scenario === 'combat';
    const progression = options.scenario === 'progression';
    const maximumFrames = progression ? 1500 : combat ? 480 : 48;
    const frameCount = options.frame_count ?? maximumFrames;
    if (!Number.isInteger(frameCount) || frameCount < 1 || frameCount > maximumFrames) throw new Error('Invalid bounded capture frame count');
    let currentFrame = -1;
    const randomState = window.portReplayRandom;
    const originalSpawn = gm.createEnemyPlane;
    if (combat || progression) {
        randomState.scenario = options.scenario;
        gm.createEnemyPlane = function () {
            const before = randomState.calls.length;
            const wasActive = randomState.active;
            randomState.active = true;
            randomState.frame = currentFrame;
            try {
                const result = originalSpawn.call(this);
                if (randomState.calls.length - before !== 2) throw new Error('Controlled enemy random scope changed');
                return result;
            } finally {
                randomState.active = wasActive;
            }
        };
    }
    const originalUpdate = gm.update;
    const originalProp = gm.createBulletProp;
    if (progression) {
        for (const name of ['update', 'createBulletProp']) {
            const original = gm[name];
            gm[name] = function (...args) {
                const wasActive = randomState.active;
                randomState.active = true;
                randomState.frame = currentFrame;
                try { return original.apply(this, args); }
                finally { randomState.active = wasActive; }
            };
        }
    }
    const events = progression ? [{frame:0,kind:'press'},{frame:1,kind:'release'},
        {frame:2,kind:'drag',delta:[800,0]},{frame:3,kind:'press'}] : combat ? [{frame:0,kind:'press'},{frame:1,kind:'release'},
        {frame:2,kind:'press'},{frame:90,kind:'release'},
        {frame:360,kind:'restart'},{frame:361,kind:'press'}] : [{frame:0,kind:'press'},{frame:1,kind:'release'},
        {frame:2,kind:'press'},{frame:5,kind:'drag',delta:[100,50]},
        {frame:16,kind:'release'},{frame:20,kind:'press'},
        {frame:30,kind:'release'}];
    const frames=[];
    for (let frame=0;frame<frameCount;frame++) {
        currentFrame = frame;
        if (progression && frame > 3) {
            const prop = gm.node.children.find(n => ['bulletH','bulletM','bulletS'].includes(n.name) && n.position.z > 7);
            const desiredX = prop ? prop.position.x : 40;
            const dx = (desiredX - gm.playerPlane.node.position.x) / 0.05;
            if (Math.abs(dx) > 1e-8) events.push({frame,kind:'drag',delta:[dx,0]});
        }
        for (const event of events.filter(e=>e.frame===frame)) {
            if (event.kind==='press') ui._touchStart({},null);
            else if (event.kind==='release') ui._touchEnd({},null);
            else if (event.kind==='restart') {
                if (!ui.gameOver.active) throw new Error('Expected actual game over before restart');
                ui.reStart();
            }
            else ui._touchMove({getDelta:()=>new cc.Vec2(event.delta[0],-event.delta[1])},null);
        }
        cc.director.resume(); cc.director.tick(1/60); cc.director.pause();
        frames.push({frame,cached_game_delta:cc.director.getDeltaTime(),started:gm.isGameStart,
            shooting:gm._isShooting,player:vector(gm.playerPlane.node.position),
            life:gm.playerPlane._currLife,score:gm._score,
            hud_score:gm.gameScore.string,settlement_score:gm.gameOverScore.string,
            blood_scale:vector(gm.playerPlane.bloodFace.scale),blood_visible:gm.playerPlane.blood.active,
            explosion_visible:gm.playerPlane.explode.active,
            pages:[ui.gameStart.active,ui.game.active,ui.gameOver.active],
            shoot_elapsed:gm._currShootTime,enemy_elapsed:gm._currCreateEnemyTime,
            background:[bg.bg01.position.z,bg.bg02.position.z],
            bullets:gm.bulletRoot.children.map(n=>({name:n.name,position:vector(n.position)})),
            enemies:gm.node.children.map(n=>({name:n.name,position:vector(n.position)}))});
        if (progression) Object.assign(frames[frames.length-1], {combination:gm._combinationInterval,bullet_type:gm._bulletType});
    }
    cc.director.off(cc.Director.EVENT_BEFORE_UPDATE,countTick);
    gm.createEnemyPlane = originalSpawn;
    gm.update = originalUpdate; gm.createBulletProp = originalProp;
    return {engine:cc.VERSION,ticks,events,frames,scenario:options.scenario || 'opening',
        physics:{backend:cc.PhysicsSystem.instance.physicsWorld.constructor.name,fixed_step:cc.PhysicsSystem.instance.fixedTimeStep},
        random_calls:combat || progression ? randomState.calls : [],
        scope:progression ? '1500 fixed original frames with input-driven prop pursuit, two mode changes and controlled formation/prop decisions; no arbitrary-seed, device-input or full-image equivalence' : combat ? '480 original director/physics frames with controlled enemy decisions, native contact score/death/settlement/restart and HUD state; no arbitrary-seed, formation/prop, device-input or full-image equivalence' : '48 original director frames with UI handler inputs before enemy encounters; no device-input or full-image equivalence'};
}
