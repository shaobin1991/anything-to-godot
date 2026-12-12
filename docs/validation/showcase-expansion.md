# Six-engine reference collection

English | [简体中文](showcase-expansion.zh-CN.md)

The collection includes 13 references across six source-engine families: three for Cocos Creator and two for each other family, covering games, tutorials and an official interactive sample. All examples are [deployed for browser play](https://shaobin1991.github.io/anything-to-godot-examples/); editable Godot projects, source manifests and build instructions are maintained in the [separate examples repository](https://github.com/shaobin1991/anything-to-godot-examples), outside the tool package. These are tool-assisted, agent-authored ports, not general gameplay conversion support.

## Pinned sources

| Source engine | Pinned original | Play online |
|---|---| --- |
| Cocos2d-x | [2048](https://github.com/dzzhyk/2048_Game-Cocos2d-x/tree/136e44d521f836a1f96351e433d275b1ab86c2c8) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/cocos-2048/) |
| Cocos2d-x | [BlockGame](https://github.com/josue-lopes/BlockGame/tree/e380a5ec47de0166d3205cb2b27f9170b63e7297) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/cocos-blockgame/) |
| Cocos Creator | [FlappyBird](https://github.com/Ade0408/FlappyBird/tree/91653b12158962b61eb8292413dd5b876610869e) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/creator-flappy/) |
| Cocos Creator | [Official airplane tutorial](https://github.com/cocos/cocos-tutorial-airplane/tree/2aa02adc51144327a163356f019a77560eb04460) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/creator-airplane/) |
| Cocos Creator | [Star Catcher](https://github.com/iakud/star-catcher/tree/534c8ce4df87a3fc89ec161f5b2f08f9afa40f8c) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/creator-star-catcher/) |
| Unity | [TicTacToe](https://github.com/kadzyly/TicTacToe/tree/542ad1a79c2322e113b7c851b15c10b2a1b08d9a) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/unity-tictactoe/) |
| Unity | [Pong](https://github.com/enessfk/pong-game/tree/908c5313a2943835b16bfc219e9e873904fafaf4) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/unity-pong/) |
| Unreal Engine | [PingPong](https://github.com/rbmoman/pingpong/tree/b79906391a11bdc1e88078581cae512bdf4cad8f) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/unreal-pong/) |
| Unreal Engine | [Tetris](https://github.com/Marron510/UnrealTetris/tree/65a85b85bdf399382d7b2116fff324dfaae086a3) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/unreal-tetris/) |
| LayaAir | [Official snake sample](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/samples/2d/InputDevice_GluttonousSnake.ts) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/laya-snake/) |
| LayaAir | [HitMole](https://github.com/victorruan/HitMole/tree/6084c875362f67b6866a636ba2d249617fe72384) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/laya-hitmole/) |
| Egret | [Snake](https://github.com/barrychen38/snake/tree/700c8ffdbced02d8e185cdd42168cbc7a85adbbf) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/egret-snake/) |
| Egret | [Finger Guess](https://github.com/chenyinkai/egret-games/tree/e541ba79f25f8968d8f32c877d0abab5b9810b51/fingerGuess) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/egret-finger-guess/) |

The source repositories use MIT root licenses; redistribution still requires a component-by-component review. Preserve source revisions, engine versions, licenses and asset notices when distributing a port.

## Verification boundaries

The airplane tutorial uses imported Creator 3.3.2 assets and an independent reference profile. See [external inputs](../validation-inputs.md#creator-airplane) for preparation and the [gameplay contract](../../specs/0009-creator-tutorial-gameplay.md) for checks and remaining acceptance. Historical comparisons retain their stated scopes. The public collection separately provides Web Release exports and browser interaction checks for all 13 projects; see [building and verifying the examples](https://github.com/shaobin1991/anything-to-godot-examples#verify-and-deploy).

- Editable projects, successful exports, actual input, rule comparisons and full native-engine execution are separate evidence. Case records state versions, inputs, covered checks, unconfirmed items and source/target differences; a scoped pass is not whole-game equivalence.
- Legacy Creator or Laya 1.x examples do not extend Creator 2.4/Laya 3.x automated tool coverage. Egret resource tools provide bounded inspection/image assets; the reference gameplay remains agent-authored.
- Some native rule comparisons compile unchanged source functions with declared fixtures. They do not establish full Unity/Unreal execution, physics or rendering parity.
- Font substitutions, physics-backend differences, desktop sensor simulation, unavailable online services and untested hardware remain explicit limitations. Do not add win/restart mechanics absent from an original interactive sample.

<a id="external-records-and-distribution"></a>

## Access and distribution

Installing the tool does not supply these games or their native engines. Obtain the pinned source above, prepare the dependencies of the selected workflow and verify the target independently. A game-specific difference does not establish a general API rule.

Before publication, follow the [showcase requirements](../examples.md#public-showcase-requirements) and review asset, font, audio and runtime licenses separately. Technical acceptance does not authorize publication, and the tool's MIT license does not replace upstream terms.
