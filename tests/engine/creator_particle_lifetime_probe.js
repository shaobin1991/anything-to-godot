async () => {
    if(portCC.VERSION !== '3.3.2')throw new Error('Lifetime probe requires Creator 3.3.2');
    const cc=portCC;cc.director.pause();
    const scene=cc.director.getScene();
    const node=scene.getChildByName('plane01').getChildByName('tailFlame').getChildByName('flame01');
    node.parent=scene;node.setPosition(0,0,0);node.setRotationFromEuler(0,0,0);node.setScale(1,1,1);
    const system=node.getComponent(cc.ParticleSystem);
    system.stop();system.clear();system.prewarm=false;system.loop=true;system.duration=20;system.simulationSpeed=1;
    const constant=(range,value)=>{range.mode=0;range.constant=value;};
    const ranged=range=>{range.mode=3;range.constantMin=0;range.constantMax=1;};
    system.startRotation3D=true;system.startSize3D=false;system.renderer.renderMode=0;
    for(const [name,value] of [['startLifetime',10],['startSpeed',0],['rateOverTime',0],['gravityModifier',0],['startSizeX',1],['startSizeY',1],['startSizeZ',1],['startRotationX',0],['startRotationY',0],['startRotationZ',0]])constant(system[name],value);
    const seeds=Array.from({length:233280},(_,i)=>i);
    const cases=[];
    const selected=new Set([0,1,2,3,7,11,100,23327,58320,116640,174960,209952,233279,...Array.from({length:80},(_,i)=>(i*15485863)%233280)]);
    if(new Uint8Array(new Uint32Array([0x01020304]).buffer)[0]!==4)throw new Error('Little-endian selector encoding required');
    Object.assign(portBirthRandom,{active:true,tape:[0.5],index:0,draws:[]});
    try {
        for(const kind of ['rotation','velocity','speed','size','frame']) {
            for(const name of ['shapeModule','colorOverLifetimeModule','sizeOvertimeModule','velocityOvertimeModule','rotationOvertimeModule','textureAnimationModule'])system[name].enable=false;
            constant(system.startSpeed,kind==='speed'?1:0);
            if(kind==='rotation'){system.rotationOvertimeModule.enable=true;ranged(system.rotationOvertimeModule.z);}
            if(kind==='velocity'||kind==='speed'){
                const module=system.velocityOvertimeModule;module.enable=true;module.space=1;
                for(const name of ['x','y','z'])kind==='velocity'?ranged(module[name]):constant(module[name],0);
                kind==='speed'?ranged(module.speedModifier):constant(module.speedModifier,1);
            }
            if(kind==='size'){system.sizeOvertimeModule.enable=true;system.sizeOvertimeModule.separateAxes=false;ranged(system.sizeOvertimeModule.size);}
            if(kind==='frame'){
                const module=system.textureAnimationModule;module.enable=true;module.numTilesX=1;module.numTilesY=1;module.animation=0;module.cycleCount=1;
                constant(module.startFrame,0);ranged(module.frameOverTime);
            }
            system.stop();system.clear();system.play();system.emit(1,1/60);
            const particle=(system.processor._particles.data||system.processor._particles._data)[0];
            const output=new Uint32Array(seeds.length*(kind==='velocity'?3:1));
            const samples=[];
            for(const seed of seeds){
                particle.randomSeed=seed;particle.remainingLifetime=particle.startLifetime;
                particle.position.set(0,0,0);particle.velocity.set(0,0,kind==='speed'?-1:0);
                particle.animatedVelocity.set(0,0,0);particle.ultimateVelocity.set(0,0,0);
                particle.rotation.set(0,0,0);particle.deltaQuat.set(0,0,0,1);
                system.update(1/60);
                const values=kind==='rotation'?[2*Math.atan2(particle.deltaQuat.z,particle.deltaQuat.w)*60]:kind==='velocity'?[particle.animatedVelocity.x,particle.animatedVelocity.y,particle.animatedVelocity.z]:kind==='speed'?[-particle.ultimateVelocity.z]:kind==='size'?[particle.size.x]:[particle.frameIndex];
                if(selected.has(seed))samples.push({seed,values});
                for(let axis=0;axis<values.length;axis++){
                    if(!Number.isFinite(values[axis])||values[axis]<0||values[axis]>=1)throw new Error('Invalid unit-range selector output');
                    output[seed*values.length+axis]=Math.round(values[axis]*233280);
                }
            }
            const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',output.buffer))).map(v=>v.toString(16).padStart(2,'0')).join('');
            cases.push({kind,checks:output.length,selector_uint32_le_sha256:hash,samples});
        }
    } finally {portBirthRandom.active=false;system.stop();system.clear();}
    return {engine:cc.VERSION,cases,scope:'All integer particle seeds 0..233279 in isolated unit-range lifetime modules; encoded selector hashes plus unquantized samples; not full trajectories or images'};
}
