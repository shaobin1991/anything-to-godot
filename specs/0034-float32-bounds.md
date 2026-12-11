# 0034: Float32 axis-aligned bounds

English | [简体中文](0034-float32-bounds.zh-CN.md)

Status: implemented; native comparison scoped to Unity 2021.3.45f2 and Godot 4.6.3.

## Contract

[Float32Geometry](../src/anything_to_godot/runtime/float32_geometry.gd) exposes `axis_aligned_bounds_size(center, geometry_size) -> Vector2`. Inputs are a world-space rectangle center and nonnegative full dimensions, in the same units. Use the geometric center before the bounds query, not a center reconstructed from rounded bounds. It rounds inputs, half dimensions, each lower/upper bound and their difference to float32. Nonfinite input, negative dimensions or float32 overflow returns a nonfinite vector. Zero dimensions are supported. The helper has no mutable state.

This is an opt-in numerical adapter for active, axis-aligned rectangles with baked scale, not a Collider2D converter. Rotated/sheared shapes, disabled/inactive colliders, broad-phase fat bounds and collision skin are outside its contract. Convert units after reproducing source-space arithmetic when that arithmetic affects gameplay. Copy the helper with the tool MIT license when distributing it.

## Acceptance

The maintained [Unity fixture](../tests/fixtures/unity-bounds/BoundsProbe.cs) reads actual Collider2D.bounds for six center/size pairs, with both baked dimensions and Transform scale. It runs in a disposable Unity 2021.3 editor project without game assets. Compare all twelve native size vectors exactly as float32; check invalid inputs, overflow and zero dimensions. A deliberately incorrect geometry-size substitution must fail.

```sh
python tests/check_unity_bounds.py --unity /tools/Unity --godot /tools/godot-editor --workspace /work/unity-bounds
```

Reports bind fixture/helper hashes and engine versions. Temporary projects are cleaned on success and failure. Passing these size checks does not establish collision resolution, shape ordering, general Bounds conversion or whole-game equivalence.
