# 0031: Unity static Sprite drafts

English | [简体中文](0031-unity-sprite-draft.zh-CN.md)

Status: experimental source helper. [Usage and mappings](../docs/migration/unity-sprites.md).

## Contract

Accept a Unity 2021.3 schema-v1 native context with Sprite/material/source-size records and matching source inventory, an explicit saved scene, original project, independent new output and owned workspace. Do not invoke Unity, Unidot or gameplay during drafting. Check original input hashes and refuse stale context, redirected/escaped paths, invalid texture dimensions/geometry, unsupported versions and existing/overlapping targets.

Draft covered Simple planar PNG/JPEG Sprites using the recognized built-in Sprites/Default shader into flattened world-space Node2D/Sprite2D nodes. Preserve sub-asset string IDs, rect, pivot, pixels-per-unit, affine XY basis, flips, visibility, color and bounded sorting. List omitted Sprite inputs and actual unconverted component types. No covered input must fail without publication. Copy only selected original textures and supplied notices, with the tool license and correspondence report. Keep behavior and visual verification false; gameplay, physics, UI, animation and original hierarchy remain gaps; source camera drafting is opt-in and bounded below.

Use native TextureImporter source dimensions independently of imported dimensions. Scale source-image region/pivot coordinates and inversely scale drawing units per axis; retain original bytes and record both sizes. Native resampling/compression is not reproduced. Uniform material tint multiplies renderer tint; require default UVs, transparent queue, hidden renderer-color/flip, no texture overrides/pixel snap/external alpha sampling and recognized keywords. Reject unknown shader identities/settings as uncovered; validate material dependency hashes. Property blocks remain unconverted. Require fresh context instead of guessing absent metadata.

Publish only after rechecking the source inventory and context hash. Clean owned scratch on success and failure. Never overwrite editable targets or modify the source.

Optional `--camera` requires a fresh native context with exactly one active covered orthographic camera. Native inspection accepts explicit 1–8192 reference width/height (default 1280×720) and samples viewport projection without rendering/play mode. Reject partial viewports, nonstandard matrices/aspect, perspective, original render targets, nonunit world scale and nonplanar facing. Map reference half-height to Camera2D zoom, planar position/rotation, static layer/depth visibility and solid clear color. Other clear modes remain gaps. Report camera correspondence separately; this does not establish dynamic or rendered-image equivalence.

## Acceptance

Offline tests cover region/pivot/units/identity, stale assets, escaped inputs, overlapping or existing output, and unsupported inputs. Native Unity 2021.3.45f2 / Godot 4.6.3 checks compare actual transformed Sprite bounds for multiple sub-assets, a noncentral pivot, rotation, negative and nonuniform scales and flips. Compare distinct top/bottom decoded texture regions with native sampled pixels. Require a deliberately incorrect unit/pivot conversion to fail. Numeric geometry and decoded pixels are not full image or gameplay acceptance. Keep native games, generated targets and logs external.

Also require a native authored tint-material asset, JPEG import-size reduction, target decoded dimensions and color-input transfer, with a wrong-tint negative control. Pixel sample identities use asset path plus local ID. Offline checks cover changed material files, shader-name spoofing, unsupported material settings and independent X/Y source/import ratios. Camera projection and wrong-zoom controls remain required. These do not establish shader-rendered equivalence or arbitrary JPEG decoder equality.
