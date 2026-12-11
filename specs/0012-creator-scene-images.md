# Creator scene image comparison

English | [简体中文](0012-creator-scene-images.zh-CN.md)

Status: implemented controlled-image comparator. Captured labels and the render settings in spec 0014 are prerequisites for the reference configuration.

This spec describes the default `--mode controlled`. [Spec 0016](0016-creator-animation-clock.md) adds `animation` and `live` modes with explicit visual restart and automatic clip clocks. Their evidence is separate from the four controlled images below.

## Contract

Compare the pinned tutorial's menu, opening frame 47, an explicit ten-digit HUD fixture and contact-driven game over after 303 ticks at 720x1280 in original Creator 3.3.2 and Godot 4.6.3 Compatibility. Replay original input handlers and recorded gameplay random decisions through automatic native frames. The digit fixture changes HUD text only and does not claim a gameplay score. Source files stay read-only and output must be new and outside input projects.

Normalize the browser host size/border and hide its profiler. For controlled scene images only, disable all particles and sample each default animation at clip time zero in both engines. Keep authored textures, materials, mesh geometry, UI, camera and gameplay positions. These controls isolate scene rendering/layout; they must be reported and must not establish particle, animation-clock or complete gameplay image parity.

The settlement panel clip is sampled at 0.8 seconds to expose its final layout; other clips remain at zero. In pinned white-text regions additionally require at least 50 bright text pixels and target ink count between 70% and 140% of the source, so a missing small score glyph cannot pass a background-dominated regional average. This is an additional missing-content guard, not a substitute for the unchanged regional image gates.

Serve an in-memory normalized desktop HTML host before the engine initializes. Preserve the original host and built JS files. Resizing only after pausing the original can leave UI layout/batching at the old aspect; missing UI from that capture is not evidence that the target converter is wrong. Record the served host's hash. Require matching player/pages/score/bullet-count/background snapshots before image acceptance; counts and score are exact, continuous positions use 2e-5 tolerance and boolean types stay strict.

Capture original and target PNGs, retain a visible amplified difference image and compare full image, HUD, player and central scene regions separately. Require 720x1280 and nonempty/colorful images. Default gates are RGB mean absolute error <=2/255 and at most 1% of pixels with any channel error >16, independently in each region. Do not relax gates after seeing failures. Missing/shifted objects, bad colors and empty captures need negative controls. Keep failed comparisons and diagnose the first material/layout difference before changing the converter.

Record engine versions, source/target/probe hashes, scope, controls, state snapshots, browser errors, native logs and small/nonfocusable window configuration. Rendered output alone does not establish image equality. Document unsupported fonts/materials/render paths and unresolved visual differences.
