# Cocos2d-x BlockGame reference

English | [简体中文](cocos2dx-blockgame.zh-CN.md)

## Source and adaptation

Source: [josue-lopes/BlockGame](https://github.com/josue-lopes/BlockGame/tree/e380a5ec47de0166d3205cb2b27f9170b63e7297), revision `e380a5ec47de0166d3205cb2b27f9170b63e7297`. The source is MIT licensed, copyright 2018 josue-lopes. The game draws geometry and uses no external artwork, fonts, audio or service SDKs. Source notices accompany the editable target and Web export. Native reference execution uses Cocos2d-x 3.17.2; the game does not declare an exact source version. The target baseline is Godot 4.6.3.

The port starts from original source, using inspection to organize method/class context. The target preserves the indexing and column-count rules of `Board::GetIndexFromCoords` and `Board::GetNumberOfColumns`; game state, event handling and rendering are adapted by an agent. This record validates bounded gameplay behavior, not a general source converter.

The original immediately opens the board. Left/right taps move, up rotates and holding down enables fast fall until release. There is no added score, menu or restart screen. On reaching the source's terminal row, the board resets automatically. The original 400 × 800 board is partially clipped by the default 960 × 640 desktop viewport; the port preserves this layout.

## Source behavior retained

- `GetRandomTetrominoBlock` returns a cached shared pointer. Each shape keeps its orientation between appearances; spawning does not clone/reset it.
- Failed rotation restores tile offsets but advances rotation state. No wall kicks are invented.
- `Update(float)` accumulates binary32 time, moves at most one row when due, and resets its timer to zero. Excess time is discarded. The source fast-fall threshold is the binary32 result of 2 / 10.
- Board counter updates occur even on repeated writes. Line clearing and top-down row shifting keep original ordering. Game-over inspection uses spawn row 15, not the top row.
- Drawing keeps source-space gameplay state and converts rectangles at the rendering boundary. Cocos 3.17.2's default DrawNode line width is 2. Float-to-byte color conversion truncates; the source orange channel becomes 127 rather than 128.

## Controlled native and target checks

Checks dated 2026-11-25 compare 2,763 ordered snapshots against original GameScene, Board, BlockManager and Tetromino code in a Cocos2d-x 3.17.2 host. The disposable header replaces only the random selection call with a recorded tape. Platform bootstrap is supplied by the probe. Scheduled automatic updates are disabled; the probe supplies float deltas to original update callbacks and dispatches actual engine keyboard press/release events. Reset/set/clear/next operations are explicit fixtures, not natural player events.

Compared fields include board occupancy/colors/count, every cached shape's position/offsets/rotation/color, active shape, timer, fast-fall state and random consumption. Discrete fields match exactly; floating tolerance is `1e-9`, with observed maximum error zero. Deliberately resetting cached rotation or retaining excess timer time is rejected. The same model checks and controls pass in the custom agent engine; this is compatibility evidence for logic, not custom-engine rendering.

The native window is created hidden with GLFW's visibility hint before creation, and reports invisible/unfocused at 960 × 640. Source images use RenderTexture. Godot logic runs headlessly and browser checks use headless Edge. No visible editor/game window or foreground takeover is required.

## Rendering and ordinary play

Five state-conditioned source/target images include initial/entry, cleared rows, terminal reset and a later game state. The temporary Web rendering build has a state-injection bridge; that bridge is absent from the ordinary release. Independent logic checks above establish state correspondence.

At 960 × 640, visible cell-center RGB error is zero and colored-mask intersection-over-union is at least 0.995. Four images match exactly. The cleared-row image has mean absolute channel error about 0.011 on the 0–255 scale, confined to a small boundary difference. Acceptance gates use center-channel error ≤1 and colored-mask IoU ≥0.9; full-animation pixel identity is not claimed. Native default line width and color-byte rounding are aligned before recording this residual.

The uninstrumented Web release also responds to actual browser left/right/up/down input; held-down/release, 600 ms of post-release stability and rendered movement are checked without a state bridge. This is ordinary-player smoke acceptance, not synchronized wall-clock/random-stream comparison or OS-native keyboard verification. Mobile layouts, background lifecycle and all future random sequences remain outside acceptance.

## Reproduction

The 2026-11-25 results above are historical observations. This package supplies neither that port nor its recorded random tape, ordered fixture sequence, instrumentation and comparison scripts. The pinned source and field/threshold descriptions alone cannot reproduce the exact 2,763-snapshot run; this page is not a runnable acceptance procedure for the current package.

To publish a reproducible case, supply those versioned inputs and scripts alongside the port, including hashes, source/target build and execution commands, and comparison commands. A new independent validation may use the state fields and thresholds above, but must record its own inputs, counts and results instead of claiming to repeat the historical run. See [validation input requirements](../examples.md).

Long-session memory/resource release and native lifecycle transitions have not been accepted by these checks.
