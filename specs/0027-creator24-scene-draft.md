# Creator 2.4 inspection and static 2D scene drafts

English | [简体中文](0027-creator24-scene-draft.zh-CN.md)

Text diagnostics distinguish NONE/content-sized labels, SHRINK labels and RESIZE_HEIGHT labels. The static draft retains saved geometry and does not implement runtime text sizing or parent reflow. Text assignment, localization and dependent Layout updates require an adapter and rendered boundary checks; wrap flags alone do not establish layout equivalence.

Scope: Creator 2.4.x projects declaring `engine: cocos-creator-js` and a patch version in `project.json`; Creator 3.x inspection remains supported independently through `package.json`. Legacy scenes use serialized `.fire` object arrays. Inspect local object references, compressed script UUIDs and recursive metadata without executing scripts or modifying source inputs.

`draft-creator2d --source SOURCE --output NEW_DIRECTORY` creates independent Godot 4.7/GDScript-independent static scene assets from inspected Creator 2.4 nodes. Preserve node hierarchy, local 2D translation/rotation/scale, active state, color, opacity, source identity and serialized component records. Support PNG/JPEG sprite-frame regions, `.plist` metadata texture indirection, simple clockwise-packed rotated frames, trim-mode-dependent anchor/offset placement, native nine-patch borders, plain labels and button hit rectangles. Crop coordinates must not affect node placement. Preserve serialized button callbacks as metadata; do not execute or claim to translate arbitrary JavaScript.

Explicit diagnostics identify unresolved frame assets, rotated sliced frames, unsupported components, non-2D transforms, widgets/layout, clipping and gameplay requirements. A successful draft is not a playable or behavior-equivalent port. Source-engine execution, callbacks, animation, physics and services require additional work and validation. No generic conversion support is implied in the engine inventory.

Sprites without a serialized initial frame also produce an advisory with their component object index. Keep the existing static renderer omission; do not invent a texture or infer a missing resource. A script may assign the frame later, or the component may be intentionally empty. Runtime assignment and use require separate review.

Export `sprite-frames.json` for bounded runtime adapters: UUID-keyed resolved frame geometry and source texture paths, including frames not used by serialized renderers. Copy their resolved textures and index their hashes. Preserve alias ambiguity as lists of UUIDs, not silent last-writer selection. Record unresolved frames and source version; this inventory does not prove runtime assignment or execution. The report's `sprite_frames` field names the manifest.

For unexecuted custom components, also list public serialized properties whose value is explicitly `null`, excluding the engine-owned `node` link. These advisory diagnostics include the component object index and sorted `properties`; private names, absent fields and other empty/falsy values are excluded. Null does not establish that a reference is required or missing from the project: it may be optional or assigned by code. Do not fail generation, infer runtime usage or replace the value. The advisory is part of `draft-creator2d`, not a new `inspect-creator` runtime validator.

Output must be new and outside the source and product. Stage output atomically, index source hashes and source-to-target node paths, and preserve copied asset provenance. Reject invalid references, hierarchy cycles, escaping paths and invalid numeric transforms. Use source-authored fixtures for transforms, trims, disabled state, text escaping, hierarchy and unresolved-asset diagnostics. Parse and load actual Godot scenes separately from offline assertions; record tests not run.

Sprite sizing: apply CUSTOM=0, TRIMMED=1 (default), RAW=2 to shared node content dimensions before drafting component geometry. This is independent of the `trim` flag; test authored, frame and original dimensions with both trim values.

Label wrapping: retain `_enableWrapText` for constrained overflow modes using native word wrapping with fallback breaks. Overflow NONE remains unwrapped. Emit a diagnostic for SHRINK because wrapping alone does not implement source font-size reduction. Font metrics, dynamic layout and exact source line breaking still require runtime validation.
