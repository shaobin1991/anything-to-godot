# Creator projectile reference acceptance

English | [简体中文](creator-projectile.zh-CN.md)

This reference exercises agent-guided migration of a small 3D teaching project with native physics, reusable projectile instances and particles. It is a partial adaptation, not a completed parity claim or a built-in migration profile.

## Source and delivery

Source: [ichenpipi/cocos-case-projectile](https://github.com/ichenpipi/cocos-case-projectile/tree/ad95b682bcb38a67fcbcc48e12ae08ec89a6e03d), commit `ad95b682bcb38a67fcbcc48e12ae08ec89a6e03d`. Project metadata and the bundled desktop Web build declare Creator 3.4.2. Original observations use that bundled build locally, not a newly compiled Creator project. The project is community-authored and [MIT-licensed](https://github.com/ichenpipi/cocos-case-projectile/blob/ad95b682bcb38a67fcbcc48e12ae08ec89a6e03d/LICENSE); retain its copyright and license separately from font and engine notices.

The Godot 4.6.3 candidate uses extracted runtime geometry, resolved transforms and agent-authored gameplay. Its editable scene, projectile and effect resources remain external. The scene-preparation CLI is not widened to arbitrary Creator 3.4 input.

Player routes include pointer aiming/release to fire, four aiming modes, editable pitch/speed, trajectory visibility, explosion and cursor-surface options, plus camera distance control. There is no invented score, victory or restart flow; the original is a projectile sandbox.

## Evidence and remaining work

| Unit | Result and scope |
|---|---|
| Source startup | Bundled Web build runs in headless Edge with the Cannon.js backend and gravity `(0,-10,0)` |
| Aim/trajectory | 56 ordered original-runtime cases across four modes and two angle choices; 3,330 numerical checks pass at `1e-4`, observed maximum error about `8.33e-6`; the wrong fire-point reference is rejected |
| Particle birth | 25 controlled Creator 3.4.2 cases, 558 checks pass at `2e-5`, maximum error below `3.5e-8`; covers initial position/velocity, lifetime, size, Euler values, color, seed and random consumption, including shape translation and three-axis rotation |
| Free flight | Four original/Godot native fixtures show pre-contact position errors below `3.3e-7` after aligned initialization; this excludes contact response |
| Contact response | First source/server contact steps match in all four fixtures; target node/callback publication belongs to the next flush. Rebound and resting trajectories still differ despite aligned coefficients, centers and inertia. Collision parity has not passed |
| Contact diagnosis | Six original head-on conditions and 30 native parameter trials distinguish source compliance/penetration coupling from native restitution. A single-case bounce fit fails another condition; the maintained 18-case native fixture passes its 49 target-side checks, including an effective shape-bias position control |
| Particle material | Eight isolated technique-4 RGB cases pass at MAE ≤2/255 on opaque black; native offscreen synthetic RGBA cases are exact, real-texture cases remain below 0.34/255; standard Godot Web Release passes the same eight cases below 0.67/255; omitted particle-alpha multiplication is rejected |
| Particle motion | 68 controlled birth-to-expiry conditions, 3,040 observations and 21,726 checks pass at `2e-5`; maximum error below `5.4e-6`. Covers local gravity/velocity, ranged and linear/step/cubic curves, rotation and explicit clocks; wrong modifier order and early expiry are rejected |
| Particle emission | 42 conditions and 1,080 observations pass 8,440 checks; accepted births/counts match exactly. Three explicit-play conditions also pass 144 actual Director/Godot process frames and 618 checks. Capacity, duration, burst and cycle-phase variants are rejected |
| Explosion state | Three original emitter groups under explicit play and fixed uniforms: 90 count checks and 684 age/lifetime checks pass; 450 position components pass for the time-varying-axis adapter. Other native particle positions are outside this numeric check |
| Particle ordering | The original transparent queue orders the coincident batches as Spark, Smoke, Shockwave in both checked views. Explicit pivot compensation and priority mapping preserve that order without changing geometry or simulation; 35 synthetic native controls and the same 35 standard Godot Web controls also pass |
| Complete effect images | With the recorded ordering policy, four of eight visible checkpoints meet both unchanged gates (IoU ≥0.97 and foreground RGB MAE ≤2/255); maximum foreground MAE remains below 5/255. Four other checkpoints are empty and do not establish visible-effect parity. The residual image failures remain recorded |
| Remaining particles | Other emission/lifetime combinations, activation, pause/stop flags, prewarm and pool/draw ordering remain unverified |
| Browser input | Actual pointer releases fire twice, options clicks do not fire, four mode selections and the explosion toggle respond; positive DOM wheel deltas `120`/`240` produce matching target distances `38`/`50` |
| Wheel units/lifecycle | 13 source/target sequences pass: signed pixel/line/page inputs, horizontal/zero then vertical, consecutive mixed modes, detach/re-attach, duplicate target attach and UI blocking followed by gameplay input; queues drain and the wrong fixed factor is rejected |
| Presentation and wider input | Candidate Web export exists; editable field edge cases, touch/pinch, native device input, cursor animation and same-resolution image acceptance remain pending. Scene colors, shadows and UI details still differ |

The source reads the previous fire-point transform while calculating aim. Preserve that ordering and the source signed-angle behavior for antiparallel directions. Source/target numeric tolerances apply only to the listed tests; they are not permission to ignore a gameplay mismatch.

## Reproduction boundaries

Obtain the fixed upstream source and verify metadata/license before using assets. Serve its bundled `build/web-desktop` locally, confirm the loaded title/engine/scene and use a headless browser; a port number alone does not establish which application is served. Keep any runtime geometry extraction and probe outputs external and tied to source/build hashes.

Reusable public probes are [source particle births](../../tests/engine/creator_particle_birth_probe.js) and [native birth comparison](../../tests/engine/compare_creator_particle_births.gd). The source requires its already initialized engine as `window.portCC` and the scoped [random tape wrapper](../../tests/engine/creator_particle_birth_random.js). Instantiate the effect before collecting its emitters; enable `window.portBirthShapeTransforms` for the transform counterexample. For a prepared/imported target, run:

```sh
godot --headless --path /work/target --script /work/anything-to-godot/tests/engine/compare_creator_particle_births.gd -- --reference /work/evidence/source-births.json --output /work/evidence/native-births.json --particle-scene res://explosion.tscn
```

The target must have matching emitter paths, settings, textures and the current adapter installed. Use fresh comparison output; import the target's assets first. This command checks controlled births, not gameplay or rendering. The complete source/build snapshots and agent adaptation are external validation inputs, not bundled game files or an installed conversion command.

The [technique-4 material fixture](../../specs/0010-creator-native-particles.md#creator-342-technique-4-material-fixture) additionally supplies a reusable source setup, target scene script and eight case inputs. The external harness selects the actual Spark emitter; game-specific selection is not built into the probe. Captures use matched 400 × 400 orthographic views and compare only the central 120 × 120 RGB region. This material result does not upgrade the sandbox's contact response, full effect rendering or complete presentation acceptance.

Keep contact fixtures, negative controls and failed results available when refining the [3.4 rules](../migration/cocos-creator-34.md). Do not replace the documented partial result with successful import, generated-resource counts or an agent's own assessment.
