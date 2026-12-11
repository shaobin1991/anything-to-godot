# Creator particle billboard bounds

English | [简体中文](0020-creator-particle-bounds.zh-CN.md)

Status: bounded implementation; full scene acceptance remains partial.

## Definition and conversion

Godot [GeometryInstance3D](https://docs.godotengine.org/en/4.6/classes/class_geometryinstance3d.html#class-geometryinstance3d-property-extra-cull-margin) supports additional culling margin. [CPUParticles3D visibility bounds](https://docs.godotengine.org/en/4.6/classes/class_cpuparticles3d.html#class-cpuparticles3d-property-visibility-aabb) describe the region used for visibility. Shader-transformed billboard vertices can extend beyond the unrotated native mesh bounds; changing vertex orientation does not establish equivalent CPU-side bounds.

The Creator adapter keeps native bounds and adds a conservative margin for billboard modes 0 and 2. The document-derived radius is half the QuadMesh diagonal, multiplied by the maximum absolute uniform size-curve range and drawing-scale compensation. Refresh it at birth and when the emitter updates inherited scale. Stretched mode 1, shear and arbitrary projection/scale combinations remain outside this claim. This changes culling only; it does not change particle lifetime, position, texture or depth policy.

## Regression contract

Run graphical Godot 4.6.3 Compatibility with `--resolution 180x180 --path TARGET --script ABSOLUTE_PATH_TO/tests/engine/validate_creator_particle_bounds.gd -- --output NEW_JSON`. TARGET is the external pinned Creator tutorial profile and includes the current adapter. The check isolates its cloud emitter, uses a synthetic white 2x2 particle with disabled motion/modules, and renders internally at 128x128. The window is small, unfocusable and non-topmost.

The orthographic camera has size 4. Require four cases: particle center beyond the edge but geometry intersects (more than 100 white pixels), the same case with zero margin (zero), fully outside (zero), and centered inside (more than 100). The zero-margin case is a regression-sensitivity control. Fail on missing input, timeout, an existing output path or a failed case. The report includes actual engine/renderer, window policy, margins, lit counts and per-case results; preserve stderr separately and require it empty.

These checks validate the isolated horizontal billboard configuration. Keep controlled, automatic-animation and fixed-input live-scene checks separate; clipping controls alone do not establish whole-effect or complete-scene acceptance.
