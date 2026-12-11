()=>{
 const cc=portCC,scene=cc.director.getScene(),system=window.portBlendSystem,node=system.node;
 if(cc.VERSION!=='3.4.2')throw new Error('Blend probe requires Creator 3.4.2');
 cc.director.pause();cc.profiler.hideStats();
 const originalTexture=system.getMaterialInstance(0).getProperty('mainTexture');
 node.parent=scene;
 for(const child of scene.children)if(child!==node)child.active=false;
 node.active=true;node.setPosition(0,0,0);node.setScale(1,1,1);node.setRotationFromEuler(0,0,0);node.layer=cc.Layers.Enum.DEFAULT;
 const canvas=document.querySelector('canvas');document.body.style.cssText='margin:0;padding:0;overflow:hidden';
 for(let p=canvas.parentElement;p&&p!==document.body;p=p.parentElement)p.style.cssText='position:absolute;left:0;top:0;width:400px;height:400px;margin:0;padding:0;border:0';
 cc.view.resizeWithBrowserSize(false);cc.view.setFrameSize(400,400);cc.view.setDesignResolutionSize(400,400,cc.ResolutionPolicy.SHOW_ALL);cc.view.setCanvasSize(400,400);
 const cn=new cc.Node('BlendCamera');cn.parent=scene;cn.setPosition(0,0,10);const camera=cn.addComponent(cc.Camera);
 camera.projection=cc.Camera.ProjectionType.ORTHO;camera.orthoHeight=5;camera.near=.1;camera.far=100;camera.clearFlags=cc.Camera.ClearFlag.SOLID_COLOR;camera.clearColor=new cc.Color(0,0,0,255);camera.visibility=cc.Layers.Enum.DEFAULT;
 system.stop();system.clear();system.prewarm=false;system.loop=false;system.duration=10;system.bursts=[];system.startSize3D=true;system.startRotation3D=false;system.renderer.renderMode=0;
 for(const name of ['shapeModule','colorOverLifetimeModule','sizeOvertimeModule','velocityOvertimeModule','rotationOvertimeModule','textureAnimationModule','forceOvertimeModule','limitVelocityOvertimeModule'])if(system[name])system[name].enable=false;
 for(const [key,value]of Object.entries({startLifetime:10,startSpeed:0,rateOverTime:0,rateOverDistance:0,gravityModifier:0,startSizeX:4,startSizeY:4,startSizeZ:1,startRotationZ:0})){system[key].mode=0;system[key].constant=value}
 window.portParticleBlendCase=async test=>{
  system.stop();system.clear();
  const image=new Image();image.src=test.url;await image.decode();const texture=new cc.Texture2D();texture.image=new cc.ImageAsset(image);
  const material=system.getMaterialInstance(0);material.setProperty('mainTexture',test.use_original_texture?originalTexture:texture);
  system.startColor.mode=0;system.startColor.color=new cc.Color(...test.color);
  system.play();system.emit(1,0);system.update(1/60);system.processor.updateRenderData();
  const p=(system.processor._particles.data||system.processor._particles._data)[0];
  await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
  return {count:system.getParticleCount(),technique:material.technique,color:[p.color.x,p.color.y,p.color.z,p.color.w]};
 };
 return {version:cc.VERSION,technique:system.sharedMaterials[0].technique};
}
