# Unreal Engine migration methods

English | [简体中文](unreal.zh-CN.md)

Use [native context inspection](../external-engine-assets.md) and versioned source-project definitions. These methods guide agent adaptation; they are not a Blueprint/C++ converter or an engine-wide API equivalence table.

| Step | Reusable method | Acceptance boundary |
|---|---|---|
| Entry | Identify the selected map, GameMode, controller, pawn and HUD actually instantiated | Class names or a C++ constructor alone do not establish active gameplay ownership |
| Effective values | Inspect constructor defaults, Blueprint/placed-instance overrides, component hierarchy and startup changes | Preserve the observed effective state; record unreadable assets or graphs rather than silently using constructor values |
| Transforms and camera | Compose attachment and spawn transforms, then coordinate/unit conversion; check camera field-of-view axis and viewport | A copied local camera offset is not a world framing result; test complete declared content and source clipping independently |
| Input | Resolve legacy action/axis settings or Enhanced Input mappings and activation; preserve key, sign, repeat and phase | Do not choose conventional controls from the game genre or label |
| Gameplay | Read actual Tick/collision/reset bodies and numeric field types; keep event ownership and assignment precision | Compiled unchanged functions with declared fixtures prove only those functions, not Unreal physics or lifecycle |
| Presentation | Reproduce source HUD/material/mesh drawing before diagnosing an unfamiliar effect | Procedural rectangles, scanlines, glow or unusual colors may be intentional source behavior |
| Comparison | Capture native and Godot startup, input, boundary events and resets separately | Asset import, a unit oracle and whole-game execution are different evidence |

Start with the [tool contracts](../external-engine-assets.md#version-scoped-rules), [cross-cutting checks](cross-cutting.md) and [gameplay trace comparison](../gameplay-traces.md). Each concrete API mapping still needs its versioned official definitions and evidence. Preserve source-existing issues and leave correction decisions to the user.
