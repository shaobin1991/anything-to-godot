# Six-engine reference collection

English | [简体中文](showcase-expansion.zh-CN.md)

The collection includes 13 references across six source-engine families: three for Cocos Creator and two for each other family, covering games, tutorials and an official interactive sample. Godot projects and local Web builds are maintained separately and are not bundled with the tool; public demos are not deployed. These are tool-assisted, agent-authored ports, not general gameplay conversion support.

## Pinned sources

| Source engine | Pinned original |
|---|---|
| Cocos2d-x | [2048](https://github.com/dzzhyk/2048_Game-Cocos2d-x/tree/136e44d521f836a1f96351e433d275b1ab86c2c8) |
| Cocos2d-x | [BlockGame](https://github.com/josue-lopes/BlockGame/tree/e380a5ec47de0166d3205cb2b27f9170b63e7297) |
| Cocos Creator | [FlappyBird](https://github.com/Ade0408/FlappyBird/tree/91653b12158962b61eb8292413dd5b876610869e) |
| Cocos Creator | [Official airplane tutorial](https://github.com/cocos/cocos-tutorial-airplane/tree/2aa02adc51144327a163356f019a77560eb04460) |
| Cocos Creator | [Star Catcher](https://github.com/iakud/star-catcher/tree/534c8ce4df87a3fc89ec161f5b2f08f9afa40f8c) |
| Unity | [TicTacToe](https://github.com/kadzyly/TicTacToe/tree/542ad1a79c2322e113b7c851b15c10b2a1b08d9a) |
| Unity | [Pong](https://github.com/enessfk/pong-game/tree/908c5313a2943835b16bfc219e9e873904fafaf4) |
| Unreal Engine | [PingPong](https://github.com/rbmoman/pingpong/tree/b79906391a11bdc1e88078581cae512bdf4cad8f) |
| Unreal Engine | [Tetris](https://github.com/Marron510/UnrealTetris/tree/65a85b85bdf399382d7b2116fff324dfaae086a3) |
| LayaAir | [Official snake sample](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/samples/2d/InputDevice_GluttonousSnake.ts) |
| LayaAir | [HitMole](https://github.com/victorruan/HitMole/tree/6084c875362f67b6866a636ba2d249617fe72384) |
| Egret | [Snake](https://github.com/barrychen38/snake/tree/700c8ffdbced02d8e185cdd42168cbc7a85adbbf) |
| Egret | [Finger Guess](https://github.com/chenyinkai/egret-games/tree/e541ba79f25f8968d8f32c877d0abab5b9810b51/fingerGuess) |

The source repositories use MIT root licenses; redistribution still requires a component-by-component review. Preserve source revisions, engine versions, licenses and asset notices when distributing a port.

## Verification boundaries

The airplane tutorial uses imported Creator 3.3.2 assets and an independent reference profile. See [external inputs](../validation-inputs.md#creator-airplane) for preparation and the [gameplay contract](../../specs/0009-creator-tutorial-gameplay.md) for checks and remaining acceptance. Its results are separate from the other 12 examples' local Web playtest records; listing it does not constitute a fresh build or deployment.

- Editable projects, successful exports, actual input, rule comparisons and full native-engine execution are separate evidence. Case records state versions, inputs, covered checks, unconfirmed items and source/target differences; a scoped pass is not whole-game equivalence.
- Legacy Creator or Laya 1.x examples do not extend Creator 2.4/Laya 3.x automated tool coverage. Egret resource tools provide bounded inspection/image assets; the reference gameplay remains agent-authored.
- Some native rule comparisons compile unchanged source functions with declared fixtures. They do not establish full Unity/Unreal execution, physics or rendering parity.
- Font substitutions, physics-backend differences, desktop sensor simulation, unavailable online services and untested hardware remain explicit limitations. Do not add win/restart mechanics absent from an original interactive sample.

<a id="external-records-and-distribution"></a>

## Access and distribution

Installing the tool does not supply these games or their native engines. Obtain the pinned source above, prepare the dependencies of the selected workflow and verify the target independently. A game-specific difference does not establish a general API rule.

Before publication, follow the [showcase requirements](../examples.md#public-showcase-requirements) and review asset, font, audio and runtime licenses separately. Technical acceptance does not authorize publication, and the tool's MIT license does not replace upstream terms.
