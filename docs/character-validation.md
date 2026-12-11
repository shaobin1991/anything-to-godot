# Character asset validation

English | [简体中文](character-validation.zh-CN.md)

After importing and saving the target, run in a fresh process:

```sh
godot --headless --path /target --script /repository/scripts/check_character_assets.gd -- res://character.tscn /work/expected.json
```

The expectations map AnimationPlayer paths relative to the scene root to required library-qualified clips:

```json
{"players": {"Actor/AnimationPlayer": ["locomotion/walk", "locomotion/idle"]}}
```

Derive expectations from the source inventory. Require exit 0, JSON `passed=true`, nonzero `checks` and clean engine logs. Retain stdout/stderr externally. Empty player maps and clip lists are invalid. Only declared players are checked for animation tracks; all scene meshes with explicit Skin resources are checked for bindings.

The schema-v1 report includes engine identity, scene/expectation hashes, expected/available clips, Skin bindings, errors and gaps. Missing players/clips, empty tracks/keys, unresolved transform nodes/bones, invalid Skeleton3D paths, empty Skin binds and invalid bind bones fail. Non-transform property/event tracks appear in `gaps` for separate validation. Scene hashes do not cover external libraries/meshes; retain their inventories and hashes too.

The helper does not save or enter the scene into the tree. Instantiation can execute script initializers: use trusted resources and a disposable target copy where initialization may write data. This is a structure check; `behavior_verified=false` and `deformation_verified=false`. Valid but wrong paths, missing mesh/Skin, weights, rest poses, scale and controller semantics need independent checks. Report resource generation, gameplay integration and visual fidelity separately.

Set `GODOT_BIN` and run `python -B -m unittest discover -s tests -p test_character_assets.py -v`. Original synthetic resources save independent libraries for two skeleton paths, reload in a fresh process and sample both bone poses through AnimationPlayer. Bad paths, missing clips, empty keys and bindings are failing controls. Converter repairs also need their own two-instance base/override save/reload regression; this fixture does not exercise external controller conversion.

For deformation acceptance, use a weighted mesh and animated bone with declared rest/bind transforms and fixed sample times. Compare actual off-screen silhouettes or vertices against independent expectations. Wrong skeleton binding and track path must fail. Sampled poses do not prove continuous playback, transitions, root motion or retargeting. References: [AnimationPlayer](https://docs.godotengine.org/en/4.6/classes/class_animationplayer.html), [MeshInstance3D](https://docs.godotengine.org/en/4.6/classes/class_meshinstance3d.html), [Skin](https://docs.godotengine.org/en/4.6/classes/class_skin.html).
