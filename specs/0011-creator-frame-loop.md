# Creator frame-loop comparison

English | [简体中文](0011-creator-frame-loop.zh-CN.md)

Status: bounded opening, controlled combat and mode/prop progression verification, not full-game acceptance.

## Controlled combat scenario

`--scenario combat` extends the opening trace to 480 fixed frames with firing/release, native contact-driven score and five-hit death, settlement and an available restart handler at frame 360. The source must actually reach game over before restart; the verifier must not inject damage or force a death state. Capture HUD text and player blood/explosion visibility as well as logical state.

Install the test random wrapper before loading the source engine. Activate it only while GameManager.createEnemyPlane runs, and select its direct randomRangeInt calls by the pinned build's observed call stack. Particle/other randomness remains untouched. Require exactly two controlled random calls per spawn, repeat the full gameplay trace and random-call tape in fresh pages, and require the native implementation to consume exactly that tape without leftovers or extra calls. This checks both enemy types and center-lane contacts; it does not establish arbitrary seeds, later ten-second formation/prop changes, native device input or full-image equivalence.

The pinned source resolves triggers after component movement. Native Area3D signals deferred until later must not move an actor again before contact is applied. The profile performs native shape queries after movement, retaining original collision geometry/filtering and generation guards. No substitute collision outcomes or third-party physics solver are permitted. Only the tested default single-threaded physics configuration is covered.

Source scheduleOnce initializes on its first scheduler tick, pauses when its pooled owner is disabled, and can retain a pending delay when re-enabled. Effect lifetime mapping must distinguish a fresh completed timer from an interrupted pending timer. Actor coordinates, like the background, retain double accumulation and resynchronize when a caller or pool/show changes the node position.

## Mode and prop progression scenario

`--scenario progression` runs 1500 fixed frames through two actual ten-second mode callbacks. Move through the original UI drag handler to a safe lane, then pursue a prop when it reaches the player's depth. Record these source-generated input events and replay the same events on the target; do not set player position, life, bullet type, prop position or collision results directly. Capture combination and bullet type alongside the shared frame fields. Require both mode changes and actual H-prop pickup before accepting the source trace.

The preload random wrapper additionally scopes direct GameManager.update formation decisions and createBulletProp selection. Keep particle randomness untouched, retain decision caller/frame/ratio, and repeat source state and tape in fresh pages. This bounded scenario deliberately chooses left-lane individual enemies, both formation modes and H then M props; it is not arbitrary random/input acceptance. Exact native tape consumption remains required.

Recurring mode callbacks initialize on their first scheduler tick and execute after component updates. Do not advance a newly spawned prop in that same callback tick. Native float32 box candidates may touch after the original double coordinates still show separation. For the profile's identity-basis, identity-parent boxes only, reject native candidates separated by original scalar positions and serialized box center/size. Preserve exact touching and genuine overlap. This is a candidate precision filter, not replacement collision enumeration or a rigid-body solver; transformed boxes and native false negatives remain outside this adapter's verified scope.

## Opening contract

The default opening scenario runs the pinned Creator 3.3.2 tutorial through 48 explicit director ticks at 1/60 seconds with input-handler press/release/drag events. Do not manually invoke individual gameplay update methods. Repeat the source trace in fresh browser pages and require identical gameplay snapshots before comparing with Godot's automatic `_process` frames at fixed 60 Hz. This opening interval ends before enemy encounters; its evidence does not replace the separate combat scenario or establish device-input/full-image equivalence. Start from fresh menu state; do not call gameOver merely to reset it, since that alters hidden settlement text and animation state.

The original `director.getDeltaTime()` reports cached game-loop time, not the parameter supplied to manual director ticks. Retain it as diagnostic metadata and exclude that field from trace equality; verify actual update count and observed gameplay timer progression against requested 1/60 steps. Do not relabel it as exact simulation delta.

Compare player position/life, score, shooting state/timers, background positions and ordered bullet/enemy snapshots. Numeric tolerance is 2e-5 world units or seconds, with exact structural/count/boolean/string comparisons. Report failures, hashes, scope and browser/native errors. Source input is read-only, output must be new and outside input projects, and preparation alone is not validation.

Preserve JavaScript double accumulation for background coordinates in scalar GDScript floats and write the resulting positions once per frame. Accumulating directly in Vector3.z repeats float32 rounding and changes the source trajectory and potentially its wrap frame.
