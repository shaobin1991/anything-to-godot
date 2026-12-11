# 0002: Cocos2d-x code-created board-game reference

English | [简体中文](0002-cocos2dx-2048-code-mvp.zh-CN.md)

Status: implemented for one pinned reference profile. This is not a general C++ translator.

## Inputs, environment and rights

The reference is [dzzhyk/2048_Game-Cocos2d-x](https://github.com/dzzhyk/2048_Game-Cocos2d-x), commit `136e44d521f836a1f96351e433d275b1ab86c2c8`. Preserve its MIT license and author notice. Its README requires a separate Cocos2d-x installation without pinning an exact engine version. The validation configuration uses Cocos2d-x 3.17.2; it must not be described as the confirmed original engine version.

Configure `ANYTHING_TO_GODOT_VALIDATION_ROOT` using the [external input contract](../docs/validation-inputs.md). Reference games and prepared gameplay templates are supplied separately. The target is Godot 4.6.3, with GDScript creating Control nodes at runtime.

This profile covers the code-defined classic mode. It does not copy the source's test.ttf, images or audio with unclear provenance. Use the Godot default font; retain Chinese text and tile colors. Source audio, exact font appearance and complete background pause/resume equivalence remain outside the accepted scope.

## Behavior contract

- `migrate-sample cocos2dx-2048 --source DIR --output NEW_DIR` verifies the selected source and LICENSE SHA256 values before producing an independent Godot project and migration report. Reject mismatched source revisions.
- The output must not exist or overlap the source. Preserve user edits. Validate before writing and clean only staging created by the current operation.
- Provide the classic-mode menu, a 4x4 board with two initial tiles, directional movement, single merges, score/best score, and tile creation only after valid moves. Save the record and restart when no move remains.
- Source `table[row][column]` has row 0 at the bottom; invert Y for target layout. Preserve the `endX+50` / `endY+50` gesture tests, including their short-swipe bias. Direction keys and R restart are explicit desktop additions in the report.
- Reaching 2048 does not end play because the source permits further merges. Preserve the source's 1.5-second transition behavior within the profile's acceptance.
- Matching seeds do not imply equal cross-engine random sequences. Compare algorithms using fixed boards with spawning disabled; check spawn count and value range separately in complete flows.

## Implementation boundary

An agent-authored GDScript template implements this reference. The CLI verifies source versions, assembles the template, writes reports and isolates output. It does not interpret arbitrary C++ or call a model during generation.

Editable menu/board scene assets, incremental migration of modified inputs and automatic conversion of other games are not implemented by this profile.

## Acceptance

1. Offline CLI checks reject missing/modified source files, existing output and overlapping paths; preserve source bytes and verify reproducible output.
2. Run Godot parsing and execution. Check menu entry, initialization, input, movement, merges, scoring, invalid moves, game-over handling, restart and isolated best-score persistence.
3. Extract the four actual source movement functions and compile them with a minimal Card container. Compare board state, score delta, change detection and terminal state on boundary and generated boards. This proves algorithm behavior, not original-engine execution.
4. Run the original using the declared Cocos configuration. Keep original-engine event/render checks separate from the C++ logic oracle. Unperformed visual, touch and audio checks remain explicit.
5. For exported-application claims, run the optional [exported acceptance harness](../docs/testing.md#exported-reference-acceptance), including positive, corrupted-input and ordinary-startup controls.

## Reference documentation

[Reference implementation notes](../docs/validation/cocos2dx-2048.md) explain source/target locations, semantics, known differences and bounded checks. [Validation inputs](../docs/validation-inputs.md#cocos2dx-2048) define source provenance and reproduction. Neither the reference results nor these recipes expand automatic conversion support.
