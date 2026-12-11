# Official LayaAir snake reference

English | [简体中文](laya-snake.zh-CN.md)

This is a bounded agent-authored port of an official interactive sample. It establishes a first LayaAir source-to-Godot workflow, not an automatic TypeScript converter. Reusable semantics belong in [LayaAir API mappings](../migration/layaair.md).

## Source and delivery

- Source: [InputDevice_GluttonousSnake.ts](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/samples/2d/InputDevice_GluttonousSnake.ts), revision `cee668349119fd9a94e707c8c12152e84d520da7`; package-declared LayaAir `3.4.1`.
- Source file SHA-256: `6f679be17117f4414ffaa6b38a163869a6f30bdb973541c05fd40cd4f37fc8b5`.
- Target: Godot 4.6.3, editable project and Web Release export, 640 × 480 logical resolution.
- License: the pinned repository's [MIT license](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/LICENSE) is retained with the port. The sample draws geometry; it introduces no image, font or audio assets.

The original steers through acceleration including gravity. Desktop arrows explicitly simulate those values; R restarts the standalone Godot port. These controls are additions. The source has no score, death or victory screen, and none is inferred during acceptance. Physical sensor input remains unverified.

**Known upstream defect:** eating tests the point between the head eyes, not the body. Eaten blue squares remain visible, cannot be eaten again and may cover the eyes; growth indicates a successful bite. An additional real-keyboard feeding check in the unmodified Web Release confirmed growth and retained food, separately from the model checks.

## Behavior checks

The 2026-11-25 check compared 13 controlled cases containing 1,056 snapshots. The original TypeScript sample was bundled without editing its implementation, using esbuild 0.25.0 and the pinned upstream engine. It executed in headless Edge with real upstream Sprite, Accelerator event dispatch and Timer implementations. Godot 4.6.3 ran the independently adapted model headlessly. The same 1,056 snapshots also passed against the custom agent engine; that is a separate compatibility check, not a replacement for the declared baseline.

The harness supplies deterministic random values, a controlled clock and acceleration events. It also places food at edge-test coordinates. The actual upstream Timer is advanced manually; this is controlled semantic testing, not acceptance of wall-clock scheduling or physical sensors.

Compared fields include target position, velocity, every segment's position/rotation, active and drawn food, child draw order and food deadlines. Numeric fields use absolute tolerance `1e-8`; lists and discrete values match exactly. Checks cover clamping, curved following, food growth, left/top versus right/bottom edges, the five-active-food cap and delayed-frame timer coalescing. The growth case reaches eight segments while three eaten food sprites remain drawn, preserving the upstream wrong-parent removal behavior.

Three deliberately incorrect target variants were rejected: inclusive right-edge food collision, delta-scaled frame motion and inverted Y motion. The successful trace was restored after these failing controls.

## Web and visual checks

The release Web export was run in a headless browser. Actual browser arrow-key input changed the rendered snake; R restored the seeded food placement. At equal 640 × 480 resolution, the initial orange snake foreground masks matched exactly. The food masks had intersection-over-union `0.950625`: Laya rasterized a 39 × 39 interior and Godot a 40 × 40 area at identical floating-point positions. The difference is confined to a one-pixel border and is recorded as a minor display difference.

This is an initial-layout and keyboard/restart smoke check, not complete pixel parity throughout gameplay. The sample has no audio or external SDKs to validate. Physical devices, orientation/permission handling and other LayaAir versions remain outside acceptance.

## Reproduction inputs

The package does not include this game's Godot port, browser build or case-specific check scripts. Reproduction requires the pinned source above, a matching LayaAir runtime and an independent Godot implementation, compared using the state and image checks described here. Installing the general tools does not reproduce this case.

Generation, source execution, numeric comparison and exported-browser input are separate acceptance stages. A future change to the source revision, model, view, export or engine makes the affected stage stale until rerun.
