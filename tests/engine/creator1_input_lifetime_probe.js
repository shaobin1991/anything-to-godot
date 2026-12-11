async () => {
    if (cc.ENGINE_VERSION !== '1.0.1') throw new Error('Expected Creator 1.0.1');
    cc.director.pause(); cc.director.stopAnimation();
    const scene=cc.director.getScene(),g=cc.find('/game').getComponent('game');
    const cannon=cc.find('/cannon').getComponent('cannon');
    const samples=[];
    const snapshot=(name)=>samples.push({name,angle:cannon.angle,speed:cannon.angleSpeed,barrel:[cannon.barrelNode.x,cannon.barrelNode.y],barrel_height:cannon.barrelNode.height,barrel_position:cannon.barrelPosition});
    const key=(code,down)=>cc.eventManager.dispatchEvent(new cc.Event.EventKeyboard(code,down));
    snapshot('initial');
    key(cc.KEY.left,true);cannon.update(1);snapshot('left-clamp');
    key(cc.KEY.right,true);cannon.update(.25);snapshot('right-last-pressed');
    key(cc.KEY.left,true);cannon.update(.1);snapshot('left-last-pressed');
    key(cc.KEY.right,false);cannon.update(1);snapshot('other-release-stops');
    key(cc.KEY.right,true);cannon.update(10);snapshot('right-clamp');
    key(cc.KEY.right,false);
    key(cc.KEY.space,true);
    const node=scene.children[scene.children.length-1],component=node.getComponent('bullet'),body=component.body;
    const shot={position:[body.p.x,body.p.y],velocity:[body.vx,body.vy],body_angle:body.a,node_angle:node.rotation};
    component.update(9.999);
    const before={lifetime:component.lifeTime,node_valid:cc.isValid(node),body_present:g.space.containsBody(body)};
    component.update(.001);
    const requested={lifetime:component.lifeTime,node_valid:cc.isValid(node),body_present:g.space.containsBody(body)};
    cc.director.resume();cc.director.startAnimation();
    for(let i=0;i<30 && cc.isValid(node);i++) await new Promise(r=>setTimeout(r,10));
    cc.director.pause();cc.director.stopAnimation();
    const retired={node_valid:cc.isValid(node),body_present:g.space.containsBody(body)};
    return {version:cc.ENGINE_VERSION,samples,shot,before,requested,retired};
}
