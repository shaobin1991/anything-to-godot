# Cocos2d-x validation project: 2048

English | [简体中文](cocos2dx-2048.zh-CN.md)


This record introduces the prepared 2048 validation project and its implementation trace. Reusable API guidance is maintained in the [engine API reference](../migration/cocos2dx.md). Source commit: `136e44d521f836a1f96351e433d275b1ab86c2c8` of dzzhyk/2048_Game-Cocos2d-x. The original engine version is unpinned; local source validation used Cocos2d-x 3.17.2. Target: Godot 4.6.3 / GDScript, code-created UI. See the [behavior spec](../../specs/0002-cocos2dx-2048-code-mvp.md).

Source files: [GameScene.cpp](../validation-inputs.md#cocos2dx-2048), [Card.cpp](../validation-inputs.md#cocos2dx-2048), [MainMenu.cpp](../validation-inputs.md#cocos2dx-2048). Target files: [game.gd](../validation-inputs.md#cocos2dx-2048), [board.gd](../validation-inputs.md#cocos2dx-2048), [Main.tscn](../validation-inputs.md#cocos2dx-2048).

## Project implementation trace

Every row below is `sample-implemented` unless marked otherwise. These are implementation correspondences, not executable replacement rules.

| ID | Source API or behavior | Godot implementation | Conditions and differences |
|---|---|---|---|
| validation.cocos2dx.scene-rebuild | `Scene::create`, `Layer::create`, `addChild` | Root `Control`, `_clear_content`, `add_child` | Rebuilds menu/board content under one root; source scene stack is not reproduced. |
| validation.cocos2dx.display-geometry | `LayerColor::create`, `setPosition`, `Color4B` | `_rect`: `ColorRect`, `position`, `size`, `Color8` | For this fixed untransformed layout, top Y = `1136 - source_y - height`; not a universal position replacement. |
| validation.cocos2dx.label-layout | `Label::createWithTTF` / `createWithSystemFont`, `setString`, font size and color | `_label`, `_refresh`: `Label.text`, theme overrides, explicit label boxes | Uses Godot default font. Font metrics, baseline and anchor behavior differ; pixel equivalence is not established. |
| validation.cocos2dx.menu-activation | Menu label hit test and touch callback | `Button.pressed.connect(_start_game)` | Godot button activation replaces the source touch-began interaction; exact press/release timing differs. |
| validation.cocos2dx.swipe-input | `EventListenerTouchOneByOne`, `Touch::getLocation` | `_input`: `InputEventScreenTouch`, pointer ID; mouse path added | `swipe_direction` reverses Y and preserves integer truncation and the source `+50` bias. Not a general event-dispatch adapter. |
| validation.cocos2dx.board-move | `doUp/doDown/doLeft/doRight`, `Card` number access | `Board.move`, `cells`, `score` | Source row zero remains the bottom row. Merge once per move; separate pure board logic from presentation. |
| validation.cocos2dx.tile-spawn | Recursive `CCRANDOM_0_1` tile generation | `Board.spawn`: enumerate empty cells, `RandomNumberGenerator` | Keeps intended uniform empty-cell selection and 90% 2 / 10% 4 distribution. RNG stream differs; full board returns false. |
| validation.cocos2dx.tile-appearance | `Card::setNumber`, scoreboard labels | `_refresh`: colors, text, font-size thresholds | Retains palette and empty appearance. Score font-size boundary uses continuous ranges, including the source gap at exactly 100000. |
| validation.cocos2dx.best-score-save | `UserDefault` integer high score | `_ready`, `_save_best`: `ConfigFile`, `user://` | New save path and key; does not import original saves. Save at game over; check errors. Validation uses an isolated save. |
| validation.cocos2dx.scene-fade | `TransitionFade::create(1.5, ...)`, scene change | `_fade_to_new_game`: overlay, two tweens, state guard | 0.75 s fade out plus 0.75 s fade in; preserves duration intent, not scene-stack semantics or exact lifecycle timing. |
| validation.cocos2dx.round-restart | `checkGameOver` | `Board.is_game_over`, `apply_move`, `_finish_round` | Check after a successful move and spawn. Reaching 2048 is not terminal. Save then restart. |
| validation.cocos2dx.audio-font-resources | Source audio, font files, background audio lifecycle | `unsupported` | Not ported. See generated report; choosing Godot audio/font APIs would be a proposed recipe, not verified support. |

## Verification ledger

States follow the [verification contract](../migration/README.md#api-reference-and-verification-contract). Source revision and engine scope are stated above. The [reproduction commands](../validation-inputs.md#cocos2dx-2048), [C++ oracle extraction](../../scripts/make_2048_reference.py), [case generation](../../scripts/generate_2048_cases.py) and [Godot assertions](../../tests/engine/validate_2048.gd) are repository evidence. Recorded coverage is 4028 C++ comparison cases and 21 Godot runtime checks; local run artifacts are not distributed. New PRs must provide their own dated/versioned results.

| ID | Verification | Existing checks and remaining gaps |
|---|---|---|
| validation.cocos2dx.scene-rebuild | `partial` | Menu, board construction and restart execute; complete scene-stack, ownership and lifecycle equivalence are unchecked. |
| validation.cocos2dx.display-geometry | `unverified` | UI nodes exist at runtime, but no geometry/color comparison validates this coordinate recipe. |
| validation.cocos2dx.label-layout | `unverified` | Labels exist; glyphs, text layout, font metrics and visual equivalence have no comparison checks. |
| validation.cocos2dx.menu-activation | `partial` | Injected mouse click starts the game; source touch-began timing and all button input modes are unchecked. |
| validation.cocos2dx.swipe-input | `partial` | Four swipe directions, small-swipe bias and injected touch/mouse merge paths pass; multi-touch, cancellation, device input and all viewport transforms are unchecked. |
| validation.cocos2dx.board-move | `verified-in-scope` | 4028 fixed cases compare board values, score delta, changed flag and terminal state to the extracted C++ logic. Coverage is the case set, not every possible board. |
| validation.cocos2dx.tile-spawn | `partial` | Initial/spawn counts, no spawn after invalid move and full-board rejection pass; statistical distribution and source RNG equivalence are unchecked. |
| validation.cocos2dx.tile-appearance | `unverified` | No dedicated palette, label-content or font-threshold assertions. |
| validation.cocos2dx.best-score-save | `verified-in-scope` | `save high score` and `high score persisted` assert target ConfigFile save/load of best=128 in an isolated file. Original save import, startup loading and I/O failure recovery are outside this claim. |
| validation.cocos2dx.scene-fade | `partial` | Menu and game-over transitions finish before the 1.6-second wait ends; exact fade curve, phase timing and source lifecycle equivalence are unchecked. |
| validation.cocos2dx.round-restart | `partial` | Terminal state participates in 4028 comparisons; a terminal successful move starts transition and restarts with two tiles. Full lifecycle equivalence is unchecked. |
| validation.cocos2dx.audio-font-resources | `unverified` | Unsupported; no audio/font/background-lifecycle evidence. |

## Project implementation notes

### Coordinates and anchors

For a bottom-left positioned rectangle of height `h` in this fixed-height screen:

```gdscript
node.position = Vector2(source_x, 1136 - source_y - h)
```

A centered label instead needs its measured box and half-size offset; see `_label`. Do not apply the rectangle formula blindly to labels, nested transforms, `Node2D`, or rotated/scaled parents. General layouts must account for the source anchor, parent transform, viewport and Godot layout model. Current engine checks verify node counts and input behavior, not all rendered geometry.

### Input and preserved source quirks

Convert touch coordinates back to the source orientation before calculating the swipe. Preserve source integer truncation and `delta + 50` comparisons. A short rightward gesture can therefore still mean left. Fixing that behavior is a separate product change. Direction keys and R restart are explicit desktop additions.

### Pure logic and presentation

`Board.move` works on 16 integer cells and returns whether the board changed. `apply_move` then updates the best score, spawns a tile, refreshes UI, and checks for game over. Keep that order: an invalid move must not spawn a tile. This split permits comparison against the source C++ without depending on rendering or audio.

### Ownership and transitions

`_clear_content` removes the old subtree and calls `queue_free`; it does not translate Cocos `autorelease` literally. The fade overlay remains outside that subtree so rebuilding the board cannot delete it. `transitioning` blocks overlapping input and transitions. Detached or reference-counted objects need their own lifetime analysis in future ports.

### Editable scenes

The current `Main.tscn` only holds the root and attached script. Extracting stable menu/board structure into editable scenes is `proposed`. Define which values the editor owns before doing so; startup code must not overwrite intentional layout edits. Keep random tile generation in runtime logic.

## Validation and limits

[validate_2048.gd](../../tests/engine/validate_2048.gd) compares board values, score delta, change detection and terminal state against C++ results, then checks menu activation, fade completion, node counts, keyboard/touch/mouse input, spawn counts, invalid moves, high-score persistence and restart. [Reference extraction](../../scripts/make_2048_reference.py) and [case generation](../../scripts/generate_2048_cases.py) provide the oracle; [sample instructions](../validation-inputs.md#cocos2dx-2048) explain reproduction.

CLI tests independently cover source verification, read-only behavior, output isolation and reproducibility. Original-engine checks and the C++ logic oracle establish separate claims. For exported targets, use the [exported reference acceptance procedure](../testing.md#exported-reference-acceptance). Neither generation nor bounded runtime checks assert full visual equality, exact RNG equality, audio support, scene-stack parity, all-platform packaging or complete background lifecycle parity. Preserve actual run results in validation reports.

## Applying these notes to another project

Reuse the semantic questions and test approach. Re-check each mapping against that project's versions, transforms, resources and behavior. The fixed hashes intentionally reject changed sample code; a new project needs a new scope and validation, not bypassed hash checks. No mapping in this document is automatically executed by the CLI.
