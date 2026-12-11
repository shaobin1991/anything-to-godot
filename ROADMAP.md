# Roadmap

English | [简体中文](ROADMAP.zh-CN.md)

Anything to Godot develops three areas: tools, API modules and agent workflows. The goal is accurate migration, editable results and verifiable progress. Priorities may change with practical needs; there are no fixed release dates. See [supported workflows](docs/first-usable.md) for available capabilities and version scope.

<a id="priorities"></a>

## Current focus

Prepare the first release: improve installation, command documentation and reference examples across existing workflows so users can find the right entry point, obtain editable output and understand what still needs adaptation.

## Near-term directions

| Module | Direction | Expected outcome |
|---|---|---|
| Tools | Expand scene, prefab, UI, animation and particle conversion; improve asset references and diagnostics | Supported assets can be converted independently into Godot scenes and resources, with uncovered content identified |
| API modules | Extend versioned API and behavior mappings and reusable runtime adapters | Projects and neighboring versions can reuse verified methods with explicit preconditions |
| Agent | Improve the skill, host integration, task breakdown and difference-checking procedures | Agents can work through complete migrations, retain gaps and correct results using checks |

Input replay, state/event traces, image comparisons and export checks will help improve these workflows. Prioritize reusable methods and tools for recurring problems encountered during real migrations.

<a id="source-engine-and-framework-tracks"></a>

## Future exploration

- Extend engine versions and component coverage according to project needs.
- Evaluate sources such as Three.js and Bevy, starting with small, scoped migration workflows.
- Improve platform-service adapters and integrate real advertising or leaderboard SDKs as needed.

These directions are not scheduled and do not indicate implemented support.

<a id="onboarding-an-engine-or-framework"></a>
<a id="pick-up-a-contribution"></a>

## Contribute

Start with a missing API mapping, an unsupported asset property or a reproducible migration difference. See [Contributing](CONTRIBUTING.md) for the process and the [onboarding checklist](docs/migration-contributions.md#onboarding-an-engine-or-framework) for adding an engine. Released changes belong in the [changelog](CHANGELOG.md).
