# Creator particle lifetime selectors

English | [简体中文](0018-creator-particle-lifetime-selectors.zh-CN.md)

Status: verified in the isolated Creator 3.3.2 selector domain; complete effect fidelity remains partial.

## Runtime contract

The version-scoped birth sampler retains a separate integer particle seed in `[0,233280)`. Lifetime modules use this seed, rather than the initial-parameter ratio. With `P(s) = ((s * 9301 + 49297) mod 233280) / 233280`, the observed selectors are:

| Module property | Selector |
|---|---|
| Rotation Z | `P(seed + 125292)` |
| Uniform size | `P(seed + 39825)` |
| Texture frame over time | `P(seed + 90794)` |
| Velocity speed modifier | `P(seed + 197866)` |
| Velocity X | `P(seed XOR 197866)` |
| Velocity Y | `P(seed XOR 156497)` |
| Velocity Z | `P(seed XOR 984136)` |

Apply these ratios to native angular velocity, size and static texture-frame parameters, ordinary velocity components and speed curves, and the existing combined-gravity position adapter. Preserve per-birth uniform draw order. Other source versions retain their existing policy until separately verified. Godot continues to simulate and draw ordinary particles.

This contract does not cover random start-frame selection, random color gradients, separate-axis size/rotation, nonlinear animated texture curves, force modules, trails, arbitrary frame rates or complete particle trajectories/images. See the [Creator particle modules](https://docs.cocos.com/creator/3.3/manual/en/particle-system/overview.html) and the [birth contract](0017-creator-particle-births.md).

## Verification

`python scripts/compare_creator_particle_lifetimes.py` accepts the same required `--web`, `--source`, `--browser`, `--target`, `--godot`, and fresh `--output` paths as the birth comparator. Both engines run headlessly. Require the pinned source and Creator 3.3.2 runtime, retain browser/native errors and implementation hashes, and reject native stderr or failed checks.

The original probe isolates one particle with unit-range lifetime modules, assigns every integer seed from zero through 233279, and records actual runtime outputs. It contains no expected selector formulas. Round each selector multiplied by 233280 to an unsigned 32-bit little-endian integer and hash the complete stream. Compare all five module domains, including three velocity components: 1,632,960 scalar values. Native binding checks additionally compare 644 unquantized original samples against actual configured angular velocity, birth velocity, initial speed, baked size curve and animation offset. The observed maximum binding error is below `3.2e-8`, within `2e-5` tolerance.

Incorrect domain fingerprints and incorrect unquantized samples must fail independently. Birth checks remain required because moving seed acquisition must preserve draw consumption and initial parameters. Parameter and fingerprint checks establish only their stated domain; full-scene image gates remain unchanged and separate.
