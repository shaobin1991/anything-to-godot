<a id="documentation"></a>

# Anything to Godot documentation

English | [简体中文](README.zh-CN.md)

Choose an entry point by task: tools generate supported assets, API mappings and runtime modules address semantic differences, and agent workflows organize migration and verification.

<a id="use-anything-to-godot"></a>

## Get started

| Guide | Purpose |
|---|---|
| [Quickstart](quickstart.md) | Install and run the first command |
| [Supported workflows](first-usable.md) | Choose inputs, outputs and version scope |
| [Complete-game migration](migration-playbook.md) | Plan, adapt and verify the complete scope |
| [About the project](project-introduction.md) | Purpose and choice of Godot |

## Tools and assets

| Guide | Purpose |
|---|---|
| [CLI reference](cli.md) | Commands, reports and exit codes |
| [Cocos2d-x inspection](cocos-source-inspection.md) | Class and method context |
| [Cocos2d-x output modes](cocos2dx-output-modes.md) | Code and scene organization |
| [Creator inspection](creator-inspection.md) | Metadata and references |
| [LayaAir inspection and drafts](laya-inspection.md) | 3.x project and static scene workflows |
| [Legacy LayaAir UI](laya-legacy-ui.md) | Version-scoped .ui conversion |
| [Egret resources](egret-workflow.md) | 5.x inspection, images and sheets |
| [EUI/EXML assets](egret-exml.md) | Static skins and state scenes |
| [Particle assets and SDK helpers](standalone-tools.md) | Editable particle conversion and service integration |
| [Unity and Unreal asset imports](external-engine-assets.md) | External converter setup and use |

<a id="reuse-migration-rules"></a>

## API mappings and runtime modules

| Guide | Purpose |
|---|---|
| [API and behavior mappings](migration/README.md) | Find rules by engine, version and subsystem |
| [Game subsystem foundations](migration/foundations.md) | Entry, timing, coordinates, input and ownership |
| [Application icons](migration/application-icons.md) | Source artwork and platform configuration |
| [Platform services](platform-services.md) | Service interfaces, mocks and real SDK boundaries |

Mapping entries state versions, preconditions and evidence. A documented approach does not establish automated conversion or verified equivalence.

## Agent workflows

| Guide | Purpose |
|---|---|
| [Agent setup](agent-skill.md) | Install, invoke and update the shared skill |
| [Agent task routing](agents.md) | Select authoritative context for a task |

The installable execution entry is [SKILL.md](../skills/anything-to-godot/SKILL.md), with detailed procedures in its references/ directory. Host setup and execution guidance have separate responsibilities.

<a id="reference-workflows"></a>

## Validation and references

| Guide | Purpose |
|---|---|
| [Testing and acceptance](testing.md) | Select source/target checks |
| [Gameplay traces](gameplay-traces.md) | Compare ordered behavior observations |
| [Offscreen rendering](offscreen-validation.md) | Collect images without visible startup |
| [Character validation](character-validation.md) | Check saved animation and skin bindings |
| [Repeatable validation](validation-workflows.md) | Run checks with content-checked checkpoints |
| [Reference projects](examples.md) | Find maintained examples and their scope |
| [External validation inputs](validation-inputs.md) | Prepare source revisions and dependencies |
| [Sample pipeline](sample-pipeline.md) | Prepare, check and export a fixed profile |

Play the [Web examples](https://shaobin1991.github.io/anything-to-godot-examples/) and find their Godot projects in the [examples repository](https://github.com/shaobin1991/anything-to-godot-examples). Prepare original-source comparison inputs according to each case record. Named acceptance records include [LayaAir Snake](validation/laya-snake.md), [LayaAir multi-scene](validation/laya-hitmole.md) and [BlockGame](validation/cocos2dx-blockgame.md).

<a id="develop-and-contribute"></a>

## Development and contribution

| Guide | Purpose |
|---|---|
| [Contributing](../CONTRIBUTING.md) | Development setup and review |
| [Migration contributions](migration-contributions.md) | Rules, findings and engine onboarding |
| [Architecture](architecture.md) | Modules, interfaces and implementation boundaries |
| [Specifications](../specs/README.md) | Input, output and failure contracts |
| [Documentation maintenance](documentation-maintenance.md) | Ownership, structure and synchronization |
| [Language policy](language-policy.md) | Maintain translations and shared identifiers |
| [Pull requests](pull-requests.md) | Prepare reviewable changes |
| [Release preparation](releasing.md) | Build and verify distributions |
| [Draft cleanup](workspace-cleanup.md) | Remove superseded drafts after validation |

See [distribution scope and installation](preview-release.md), the [roadmap](../ROADMAP.md), the [changelog](../CHANGELOG.md), and [third-party usage](third-party.md) for licensing and dependency terms.
