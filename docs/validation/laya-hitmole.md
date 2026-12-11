# LayaAir multi-scene reference

English | [简体中文](laya-hitmole.zh-CN.md)

This reference combines deterministic static scene drafts with an agent-authored gameplay adapter. It checks the source-to-Godot workflow beyond a single code-only example. It does not establish automatic TypeScript conversion or general LayaAir compatibility.

## Source and rights

Source: [onble/hitMole2_layaAir3.1.4](https://github.com/onble/hitMole2_layaAir3.1.4/tree/bd72bc9037131aca1336c5cf2b434657148fb95a), revision `bd72bc9037131aca1336c5cf2b434657148fb95a`. The project declares LayaAir 3.1.4 and retains its MIT code license. Its README attributes tutorial material to online/shared sources without establishing provenance for every image and audio asset. The reference is for local evaluation; asset redistribution has not been cleared. It is not a publicly distributable showcase package.

The package does not include the source game, its Godot port or case-specific validation artifacts.

## Preparation and implementation

`inspect-laya` inventories metadata, scripts, UUIDs and six scenes. `draft-laya2d` produces each static hierarchy, referenced PNGs and source-ID mappings. An explicit adapter composes these scenes and implements game state, input, resource switching, audio toggles, menus, countdown, scores, level progression and mole motions. The static generator does not implement that gameplay adapter.

The original is built in a disposable copy using official LayaAir CLI 3.4.1. All six scenes are explicitly included in the copy's export settings. Its gameplay scripts remain unchanged. Reference execution uses official 3.1.4 release libraries with a legacy startup adapter; compiler/exporter version and runtime version are recorded separately. This is not a run of the original 3.1.4 IDE. The target baseline is Godot 4.6.3 with a Web Release export.

## Acceptance

Checks dated 2026-11-25:

- 317 ordered snapshots compare actual native countdown, score rewards, clamping, pause, level progression, time-out and nine-mole show/hit/reset behavior with the target model. Numeric tolerance is `1e-9`; discrete state matches exactly. A deliberately incorrect reward of 101 instead of 100 is rejected.
- 13 separate timing snapshots exercise actual source Timer/Tween with controlled clock inputs: rise, hold, fall and global Timer pause/resume. Numeric tolerance is `1e-9`. A target variant that freezes tween wall time during pause is rejected.
- Headless-browser mouse clicks cover start, hit scoring, pass/next level, pause/resume, time-out/back, settings, music/effect toggles, help and restart. State/time setup uses a query-gated acceptance bridge; it is separate from normal-player input acceptance.
- Source/target screenshots cover initial, countdown, settings and help views at 800 × 600, plus help at 1000 × 800. Mean absolute RGB channel error is below 0.58 on the 0–255 scale for these images, against a limit of 3. The larger viewport retains a centered 800 × 600 canvas and white page margins. These snapshots do not establish pixel equivalence for all animation frames.

The controlled logic trace pauses native scheduling and directly invokes original callbacks. The timing check supplies clock values to the original Timer/Tween implementations. Neither result is a claim of identical wall-clock scheduling. Browser page/script errors fail acceptance; passing generation alone is insufficient.

The normal Web export was also run without the acceptance query or QA bridge: actual mouse clicks entered gameplay, the automatic countdown disappeared, moles appeared and the rendered score changed. The original ran with its normal timers and responded to actual hits. These unsynchronized smoke checks do not compare random sequences or wall-clock parity. The same 317 logic and 13 timing snapshots additionally passed in the custom agent engine headlessly; that is model compatibility, not custom-engine rendering acceptance.

## Agent-engine acceptance

The 2026-11-26 cycle additionally compares 45 ordered source/target observations using a real Agent scene session, including menu press/hold/release, out-and-back drag cancellation, immediate mole hits, progression, time-out, settings, help and restart. Source callbacks and random decisions are declared test inputs; the harness does not copy expected state into the target. Discrete values match exactly, with `1e-9` tolerance for the declared floating fields. An incorrect hit score is rejected. Three 800 × 600 static image pairs have mean RGB channel errors below 0.03 against the unchanged limit of 3.

A separate normal-clock smoke runs automatic countdown/spawning and actual pointer hits without the acceptance bridge or injected timer callbacks. Unsynchronized random runs are checked for responses, not identical scores. The stock Godot 4.6.3 headless baseline also matches the 45-point trace; it has no pixel capture and requires a separate per-case driver. Neither comparison establishes hardware input/audio fidelity or identical wall-clock scheduling.

Use [repeatable validation workflows](../validation-workflows.md) to combine asset checks, original/target collection and comparison. Implement project-specific recorders as needed; see [LayaAir mappings](../migration/layaair.md) for input semantics.

## Reproduction and remaining scope

The package does not include this game's port, build scripts or verification harness. Reproduction requires the pinned source, matching official runtime and an independently implemented target and collectors; compare the state, timing and image scope declared here.

Physical audio output, device input, mobile layouts, every random sequence and long-session resource behavior remain outside acceptance. Sound toggles are checked as interface behavior, not proof of hardware audio fidelity. The browser exit button retains the source's constrained window-close behavior without terminating the hosting application. Rules for Clip grids, exported variables, clocks and stage sizing are maintained in [LayaAir mappings](../migration/layaair.md).
