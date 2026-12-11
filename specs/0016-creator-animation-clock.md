# Creator animation startup clock and scene playback checks

English | [简体中文](0016-creator-animation-clock.zh-CN.md)

Status: verified in the pinned tutorial's three clips at five automatic-playback snapshots; full particle/game acceptance remains incomplete.

## Native playback contract

Retain native AnimationPlayer, Bezier/value tracks, looping, clip speed and interpolation. The Creator 3.3.2 runtime samples a newly played clip's first update at zero time, then accumulates delta. A default Godot player instead advances during its first processed update, and `play()` does not immediately apply the initial pose. These differences can create a one-frame phase offset or expose an incorrect settlement pose before the first animation callback.

Scene preparation reads and hashes `package.json`. Only source Creator version exactly `3.3.2` enables `scene-data.json.animation_clock.first_update_zero`; absent or other versions retain the default native player clock pending their own comparison. For the enabled policy, scene construction attaches `creator_animation_player.gd` to each prepared AnimationPlayer. It selects native manual callback mode, samples zero on `animation_started`, holds the first process update and calls native `advance(delta)` thereafter while playing. The signal connection is retained across tree re-entry without duplication. It does not replace native interpolation or implement an animation engine. Arbitrary blends, queues, reverse playback, pause/resume, other source versions and variable-rate acceptance require their own evidence.

Reference: [Godot 4.6 AnimationPlayer.play](https://docs.godotengine.org/en/4.6/classes/class_animationplayer.html#class-animationplayer-method-play) documents deferred updates and `advance(0)`; [AnimationMixer manual callback mode](https://docs.godotengine.org/en/4.6/classes/class_animationmixer.html#enum-animationmixer-animationcallbackmodeprocess) retains explicit native advancement.

## Scene comparison modes

`compare_creator_scene_render.py` retains the existing `--web`, `--source`, `--browser`, `--target`, `--godot` and new independent `--output` contract. Optional Playwright/Pillow and graphics-capable Godot are required. Add `--mode`:

- `controlled` (default): the four cases in spec 0012, particles disabled, background/default clips sampled at zero and settlement at 0.8 seconds.
- `animation`: explicitly restart authored autoplay animations before simulation, then run ordinary director/process frames. Disable particles. Capture menu after 120 ticks, opening after 48, and contact-driven settlement after 303/327/351 ticks. Do not seek clips to prescribed times at capture.
- `live`: the same five automatic-playback cases with particles enabled after explicit restart/prewarm. Gameplay random decisions remain recorded/controlled; particle births remain uncontrolled. Retain raw image failures and particle diagnostics. This mode is diagnostic, not a declaration of complete game equivalence, including when a particular screenshot happens to pass.

[Spec 0017](0017-creator-particle-births.md) adds optional `--particle-random VALUE` to live mode, with fixed uniform particle inputs and separate gameplay controls. The default live mode remains uncontrolled. Even repeatable fixed-input images must retain failures and cannot establish arbitrary-seed equivalence.

Source HTML normalization precedes initialization. Each source case uses a fresh browser. The target uses a fresh scene per case, recorded inputs/random decisions, fixed 60 Hz and the existing unfocusable/non-topmost 180x320 window with internal 720x1280 rendering. Freeze animation and particle playback only after the requested simulation frames, without changing their final pose, for capture.

For automatic modes, compare clip identity, duration and local playback time for each active initialized source animation at tolerance `2e-5`. Source looping time is unbounded; compare it modulo clip duration, including the loop boundary. Retain native/source snapshots and exclude no mismatched clock from the overall result. Empty clock checks, missing clips, wrong duration, nonfinite time and a one-frame offset must fail. Particle counts/times are diagnostic; do not assert equality of uncontrolled random births.

Image and gameplay gates from spec 0012 remain unchanged. Five automatic-animation images cover 20 regions and 13 active clip-clock comparisons across the three clips. A passing pose table alone does not establish clock alignment, and passing animation-only images does not establish natural particle fidelity. A target without the adapter serves as a failing integration control.
