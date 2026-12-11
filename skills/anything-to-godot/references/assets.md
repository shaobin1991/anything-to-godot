# Scene, prefab and particle conversion

Use the selected repository's version-scoped rules and the actual converter's input contract. A source asset extension or similarly named component is insufficient to select a converter. No generic prefab or particle converter is implied by this checklist.

## Select and inventory

Start from the chosen playable route and follow its asset references. Record source document/object IDs, instance relationships, script/component types and dependencies such as textures, fonts, materials, animation clips and meshes. Resolve identifiers through the source project's metadata; filenames and node names are not stable object identity. Keep missing and externally supplied dependencies explicit.

Check code and asset permissions separately before redistributing a converted example. Keep source files read-only, use independent output and retain necessary attribution. Inspect report status and diagnostics, not just emitted filenames. Compare the converter's declared target version with the requested version and actual verification executable; a successful check in another version establishes only that tested compatibility scope.

Read only the matching route:

| Input | Repository contract |
|---|---|
| Cocos2d-x particle plist | Spec 0028 and `docs/standalone-tools.md` |
| Creator 2.4 scene/prefab | Spec 0027 and `docs/migration/cocos-creator-24.md` |
| Imported Creator 3.3 scene/prefab/animation | Specs 0008–0009 and `docs/migration/cocos-creator.md` |
| Creator 3.3 particles | Spec 0010 and the particular particle rule/check referenced by the API entry |
| Creator 3.4.2 CPU particle births | `docs/migration/cocos-creator-34.md` and spec 0010; general scene preparation remains version-gated |
| Unity/Unreal asset imports | Spec 0029 and `docs/external-engine-assets.md` |
| LayaAir static 2D scene | Specs 0036–0037 and `docs/laya-inspection.md` |

## Audit the selected asset

Track meaningful properties and relationships against the source. Mark each covered item as converted, adapted, intentionally different or unresolved, with its source location and target/diagnostic. Existing converter reports can provide this mapping; supplement gaps in the migration record. This audit is agent work unless the specific tool implements it. Do not claim an exhaustive field audit from a converter's success status.

For scenes and prefabs, check hierarchy, local versus world transforms, coordinate conversion, active/visible state, draw order, anchors/layout and component ownership. Inspect nested instances, inherited values, instance overrides and references across instance boundaries where present. Test two instances independently and exercise instantiate, release and reuse when the game uses them. A reusable scene with correct static geometry does not establish script binding, override or lifecycle equivalence.

For Cocos2d-x sprite-frame plists, identify the actual frame schema before extracting pixels. In a TexturePacker schema where `frame` stores logical width/height, a rotated frame occupies height-by-width pixels in the atlas. Undo rotation, restore the `sourceSize` canvas using `sourceColorRect` or the schema's equivalent offset, and retain the original anchor. Validate asymmetric rotated and trimmed frames, not only square sprites. Check atlas bounds and the restored canvas before saving. Resource pixels are not automatically scene units: derive content scale from the active source platform/search-path branch and retain missing resolution variants as a limitation. Use editable Godot scenes for reusable source UI layouts; default buttons and added explanatory copy do not establish visual fidelity.

Verify channel order and alpha mode independently of geometry. Read the actual texture version, pixel format and channel masks instead of assuming a platform byte order. PVR v2's alpha-presence flag does not specify premultiplication; Cocos uses a runtime override for that version ([versioned loader](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.16/cocos/platform/CCImage.cpp)). Inspect the source initialization and test asymmetric RGBA/BGRA markers and partial alpha before trusting extracted colors.

For data-driven boards and maps, classify each array before transforming coordinates. A row-major grid read as `height - 1 - y` must preserve that convention for every associated grid, including optional state/buff layers. Coordinate lists such as paired portals are not row-major grids and must not be reversed with them. Preserve pair indices, source position tables, looping sections and entry routes. Exercise multiple pairs and non-symmetric state grids; a first-level smoke run can miss these errors.

For particles, compare official definitions for the used properties: units and coordinate space, emitter placement, duration/loop, emission and bursts, lifetime, velocity/acceleration, size/color curves, random distributions, simulation step, material/blend and texture selection. Follow the actual version's rule before changing settings. Verify configuration separately from spawn scheduling, per-particle trajectories and rendered appearance. A finite-state smoke check does not establish the latter three.

For missing coverage, check whether Godot already supports the behavior and whether a configuration change or bounded adapter suffices. Keep unsupported serialized data and source identifiers available for agent adaptation; do not silently drop fields, flatten instances without documenting consequences, or translate an entire dependency library before establishing a capability gap. Missing script components need their actual gameplay behavior implemented, not an empty success callback.

## Verify and hand off

Check references after conversion and after relocating the delivered project. Import with the target engine and inspect errors. Run the chosen gameplay route with actual resource loading and instance creation. Compare source/target at the same viewport, simulation conditions and controlled inputs; declare any random-seed or timestep limitation. Apply the non-displaying validation requirements in `docs/testing.md`.

Deliver the editable asset, mappings, required notices and unresolved items with player-visible impact. Keep raw captures and test projects external. A mock service, static preview, successful import and behavior comparison are distinct outcomes.
