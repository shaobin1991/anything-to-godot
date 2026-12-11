# Creator stretched particle geometry

English | [简体中文](0024-creator-stretched-particles.zh-CN.md)

Status: verified-in-scope for eight controlled geometry cases; textured effect fidelity remains partial.

Scope: Creator 3.3.2 CPU stretched billboards, local simulation/drawing scale and Godot 4.6.3 Compatibility. The [renderer manual](https://docs.cocos.com/creator/3.3/manual/en/particle-system/renderer.html) separates velocity and size contributions. Runtime white-quad controls additionally establish the U-axis convention, front anchor and local-to-world velocity transform.

For the checked planar cases, width is particle size X times drawing scale X. Length is particle size Y times drawing scale Y times lengthScale, plus world-speed magnitude times velocityScale. U=1 is at the particle position and U=0 extends backwards along projected motion. The quad faces the camera. Transform local velocity by the emitter basis, without the native instance's particle-size scale. Preserve V orientation through the facing basis. Camera-parallel/zero velocity, negative scales, shear, arbitrary camera rotations, gravity and wider module combinations require additional checks.

`scripts/compare_creator_particle_stretch.py` compares controlled source-rendered white quads to actual native images. Cases vary velocity/size contributions, direction, emitter rotation and nonuniform scale. The source probe reads the rendered WebGL framebuffer and stores PNG evidence, not geometry calculated from a target formula. Require foreground IoU >=0.97 and foreground RGB MAE <=2/255, correct source/Godot viewport sizes and clean errors. Require a failing adapter as a negative control. Blank/background pixels cannot dilute these metrics.

A real tutorial replay remains separate evidence. A sparse layer's failed foreground check cannot be waived because broad scene-region checks pass. Matching geometry does not validate its blending, sampling, lifecycle or complete-scene parity.

The reference uses source commit `2aa02adc51144327a163356f019a77560eb04460`, Creator 3.3.2 and Godot 4.6.3 Windows Compatibility, with four-sample MSAA. The fixture supplies static velocity independently of native motion and freezes only after a valid native birth update. Validate the actual adapter's world-velocity binding separately; these geometry controls do not cover the complete birth/motion pipeline.
