# Creator particle depth comparison

English | [简体中文](0019-creator-particle-depth.zh-CN.md)

Status: bounded Godot 4.6.3 Compatibility adapter; complete image acceptance remains partial.

## Behavior

The pinned Creator 3.3.2 particle material passes use depth testing with strict `LESS`, without depth writes. The tutorial background and portal particles can be coplanar. Godot Compatibility's default equal-depth acceptance makes particles visible where the source rejects them. Do not move the original geometry or remove effects to conceal this difference.

For the version-scoped sampler on Godot 4.6.3 Compatibility, enable the particle shader's `strict_depth_test`. Read opaque depth with a nearest, non-repeating `hint_depth_texture` sampler and discard when `FRAGCOORD.z <= opaque_depth`, accounting for the target's reversed depth direction. Retain ordinary native depth testing and no particle depth writes. Other versions/renderers leave this additional comparison disabled pending their own validation. This is a scoped opaque-depth comparison, not a general source pipeline-state importer.

References: [Creator pass parameters](https://docs.cocos.com/creator/3.3/manual/en/material-system/pass-parameter-list.html), [Godot 4.6 spatial shader depth modes](https://docs.godotengine.org/en/4.6/tutorials/shaders/shader_reference/spatial_shader.html), [Godot depth texture reconstruction](https://docs.godotengine.org/en/4.6/tutorials/shaders/advanced_postprocessing.html).

## Checks and limits

Run graphical Godot with `--resolution 180x180 --fixed-fps 60 --path TARGET --script ABSOLUTE_PATH_TO/tests/engine/validate_creator_particle_depth.gd -- --output NEW_JSON`. The small, unfocusable, non-topmost window renders a blue opaque quad and a white particle-shader quad. The four checks require: behind is rejected, equal depth is rejected, a quad 0.01 units in front is visible, and disabling the depth comparison makes the equal-depth control visible. Require clean engine stderr.

Run controlled/automatic scene and particle image checks separately. Native cohort/parameter equality does not replace same-resolution image comparison. Preserve strict depth controls and unresolved full-scene differences in each migration report.

The depth fixture does not prove arbitrary projection/scale precision, subpixel coplanar edges, all multisample resolve cases, transparent depth writers or arbitrary source overrides. Preserve unresolved full-image differences and test these conditions before extending the claim.
