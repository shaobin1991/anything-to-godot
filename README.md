# Anything to Godot

English | [简体中文](README.zh-CN.md)

**Agent-assisted game migration from Cocos2d-x, Cocos Creator, Unity, Unreal Engine, LayaAir and Egret to Godot.**

[Get started](docs/quickstart.md) · [Supported workflows](docs/first-usable.md) · [API mappings](docs/migration/README.md) · [Playable examples](#playable-migration-examples) · [Roadmap](ROADMAP.md) · [Contribute](CONTRIBUTING.md)

## Three modules

| Module | What it provides | Start here |
|---|---|---|
| **Tools** | Source/project inspection, scene and asset conversion, and repeatable validation commands. | [Tools and workflows](docs/first-usable.md) |
| **API mappings and adapters** | Versioned API and behavior mappings, semantic differences, and reusable Godot runtime adapters. | [API mappings](docs/migration/README.md) |
| **Agent** | A shared skill and workflow for source analysis, tool selection, gameplay adaptation and correction from validation results. The user supplies the coding-agent host and model. | [Agent setup](docs/agent-skill.md) |

<a id="what-you-can-use-today"></a>
<a id="supported-source-engines"></a>

## Supported source engines

Each engine has project and asset tools, plus API mappings, adapters or migration methods for agents.

| Source engine | Tools | API mappings and adaptation methods |
|---|---|---|
| **Cocos2d-x** | C++ source and resource inspection; gravity/radius particle plists converted into editable Godot assets. | [Node, coordinate, input, UI, action, storage and physics mappings](docs/migration/README.md#cocos2d-x); interval-action clock and motion-streak runtime adapters. |
| **Cocos Creator 2.4** | Project, prefab and resource-reference inspection; static 2D drafts preserving hierarchy, sprites, text and button regions. | [Mappings and adaptation rules for scene/UI bindings, action phases, numeric semantics, persistence and object lifetime](docs/migration/cocos-creator-24.md). |
| **Cocos Creator 3.x** | Project and reference inspection; scenes, meshes, animations and particle assets generated from imported 3.3 resources. | [Component lifecycle, prefab, camera, animation, particle and object-pool mappings](docs/migration/cocos-creator.md); animation, text and particle runtime adapters. |
| **Unity** | Native editor scene/component inspection, static Sprite/UI drafts, and optional Unidot asset import. | [Sprite geometry, coordinate-transform and UGUI layout mappings](docs/migration/README.md#unity); a UI Image mesh runtime adapter. |
| **Unreal Engine** | Native editor map, Actor, component and GameMode inspection; optional UnrealToGodot import of scene layouts, models and textures. | [Migration methods for effective defaults, component attachment, camera transforms, input ownership and gameplay](docs/migration/unreal.md). |
| **LayaAir** | 3.x project/reference inspection and static scene drafts; legacy .ui page conversion (1.7.19.1beta). | [Frame/millisecond timing, display-tree, coordinate, input and numeric mappings](docs/migration/layaair.md); a click-event runtime adapter. |
| **Egret** | 5.x project inspection, image/sheet conversion, and scoped EUI/EXML static skin and state-scene generation. | [Entry-point, display-tree, event, resource and atlas-frame mappings](docs/migration/egret.md); EUI layout and skin-state adaptation methods. |

See [supported workflows](docs/first-usable.md) for exact versions, component coverage and verification scope.

<a id="agent-setup"></a>
<a id="try-a-conversion"></a>
<a id="command-line-tools"></a>

## Quick start

Requires Python 3.11+. From the tool checkout, install the CLI and migration skill:

```sh
python -m pip install .
anything-to-godot skill install --agent codex --user
anything-to-godot skill check --agent codex --user
```

Give the agent your source project, target version and independent output directory:

> Use $anything-to-godot to port /work/game into /work/ports/game. Preserve the original gameplay and layout, compare against the original, and list unresolved differences.

Hosts include Codex, CodeBuddy, Gemini, Grok and Cursor; see [agent setup](docs/agent-skill.md) for the complete list and installation options. Core CLI commands need no API key; the agent uses its host's model configuration. See the [quickstart guide](docs/quickstart.md) for tool usage.

<a id="how-it-works"></a>

## How it works

```mermaid
flowchart LR
    A[Analysis and source baseline] --> B[Migration plan]
    B --> C[Asset and gameplay adaptation]
    C --> D[Compare and verify]
    D -- Pass --> E[Regression and delivery]
    D -- Correct differences --> C
```

Adapt, verify and correct each module, then run complete-flow regressions. See the [migration guide](docs/migration-playbook.md#workflow-overview) for detailed steps.

<a id="playable-migration-examples"></a>

## Playable migration examples

**13 migration examples across six source-engine families:** three for Cocos Creator and two for each other family. All are [playable online](https://shaobin1991.github.io/anything-to-godot-examples/). The ports have been manually playtested and checked through browser interactions; editable Godot projects and build instructions are in the [examples repository](https://github.com/shaobin1991/anything-to-godot-examples).

| Source engine | Original project | Play online |
| --- | --- | --- |
| Cocos2d-x | [2048](https://github.com/dzzhyk/2048_Game-Cocos2d-x/tree/136e44d521f836a1f96351e433d275b1ab86c2c8) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/cocos-2048/) |
| Cocos2d-x | [BlockGame](https://github.com/josue-lopes/BlockGame/tree/e380a5ec47de0166d3205cb2b27f9170b63e7297) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/cocos-blockgame/) |
| Cocos Creator | [FlappyBird](https://github.com/Ade0408/FlappyBird/tree/91653b12158962b61eb8292413dd5b876610869e) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/creator-flappy/) |
| Cocos Creator | [Official airplane tutorial](https://github.com/cocos/cocos-tutorial-airplane/tree/2aa02adc51144327a163356f019a77560eb04460) ([port and verification](docs/validation-inputs.md#creator-airplane)) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/creator-airplane/) |
| Cocos Creator | [Star Catcher](https://github.com/iakud/star-catcher/tree/534c8ce4df87a3fc89ec161f5b2f08f9afa40f8c) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/creator-star-catcher/) |
| Unity | [TicTacToe](https://github.com/kadzyly/TicTacToe/tree/542ad1a79c2322e113b7c851b15c10b2a1b08d9a) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/unity-tictactoe/) |
| Unity | [Pong](https://github.com/enessfk/pong-game/tree/908c5313a2943835b16bfc219e9e873904fafaf4) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/unity-pong/) |
| Unreal Engine | [PingPong](https://github.com/rbmoman/pingpong/tree/b79906391a11bdc1e88078581cae512bdf4cad8f) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/unreal-pong/) |
| Unreal Engine | [Tetris](https://github.com/Marron510/UnrealTetris/tree/65a85b85bdf399382d7b2116fff324dfaae086a3) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/unreal-tetris/) |
| LayaAir | [Official snake sample](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/samples/2d/InputDevice_GluttonousSnake.ts) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/laya-snake/) |
| LayaAir | [HitMole](https://github.com/victorruan/HitMole/tree/6084c875362f67b6866a636ba2d249617fe72384) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/laya-hitmole/) |
| Egret | [Snake](https://github.com/barrychen38/snake/tree/700c8ffdbced02d8e185cdd42168cbc7a85adbbf) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/egret-snake/) |
| Egret | [Finger Guess](https://github.com/chenyinkai/egret-games/tree/e541ba79f25f8968d8f32c877d0abab5b9810b51/fingerGuess) | [Play](https://shaobin1991.github.io/anything-to-godot-examples/egret-finger-guess/) |

Original-source links pin upstream revisions. Ports and Web builds are maintained in the separate examples repository, outside the tool package. See [verification scope](docs/validation/showcase-expansion.md), [reproduction requirements](docs/validation-inputs.md) and [asset distribution requirements](docs/examples.md#public-showcase-requirements).

<a id="migration-knowledge"></a>
<a id="contribute"></a>

## Contribute

The project improves through practical migrations and community contributions:

- **API mappings**: check official definitions, verify minimal examples, then validate integration in actual games.
- **Tools and adapters**: extract repeatable, reusable, scriptable operations into shared implementations with regression checks.
- **Migration findings**: contribute reproducible issues, version scope and evidence so subsequent projects can reuse established methods.

See [contributing](CONTRIBUTING.md) and the [migration contribution process](docs/migration-contributions.md#validate-and-generalize-findings). API knowledge lives in the [migration knowledge base](docs/migration/README.md).

<a id="technology"></a>

More: [Documentation](docs/README.md) · [Architecture](docs/architecture.md) · [Roadmap](ROADMAP.md)

<a id="license"></a>
<a id="disclaimer"></a>

## License

Anything to Godot uses the [MIT License](LICENSE). Third-party code, source games, assets and SDKs retain their own licenses; see [third-party notices](THIRD_PARTY_NOTICES.md). Use only material you have permission to process. Conversion grants no additional redistribution rights; review and test results before publishing. Third-party names identify migration targets and do not imply endorsement.
