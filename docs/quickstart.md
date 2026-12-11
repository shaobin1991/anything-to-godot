# Quickstart

English | [简体中文](quickstart.zh-CN.md)

Use Python 3.11+. The core CLI needs no third-party runtime packages or API key. This guide uses a checkout or extracted source distribution, which includes the example inputs and helper scripts. Run the examples from that directory and keep outputs outside it.

## Install and check the CLI

```sh
python -m pip install .
anything-to-godot --version
anything-to-godot engines --json
```

The installed CLI uses the same commands as `python scripts/dev.py`. A wheel-only installation includes the shared skill bundle, but not the source examples, checkout-only scripts or full documentation; see [distribution and installation](preview-release.md#distribution-and-installation). The engine list distinguishes available workflows from general whole-project conversion.

## Draft a Creator 2.4 scene

```sh
python scripts/dev.py inspect-creator --source /path/to/creator-project --output ../ports/inspection
python scripts/dev.py draft-creator2d --source /path/to/creator-project --output ../ports/scene
```

Open the generated `project.godot` in Godot 4.7. Review the node/asset mappings and diagnostics before adapting scripts, callbacks and runtime layout. The output is a static scene draft. See the [Creator 2.4 guide](migration/cocos-creator-24.md).

`inspect-creator` also reads supported Creator 3.x projects. Imported Creator 3.3 assets and prepared reference ports have separate prerequisites in [supported workflows](first-usable.md).

## Work with an agent

Install the [anything-to-godot skill](agent-skill.md) with `anything-to-godot skill install --agent codex --user` (or `--agent codebuddy`, `--agent gemini`, `--agent grok`), then supply the tool checkout, source project, Godot version and independent destination. For example:

> Use $anything-to-godot. Inspect the Creator project at /work/game, draft supported scenes into /work/ports/game, then adapt the remaining behavior using the API mappings. Compare gameplay with the original and report unresolved differences.

The agent uses the same CLI and [migration knowledge](migration/README.md). Keep the source read-only and preserve the output reports as adaptations proceed.

## Find another workflow

- [Supported inputs and outputs](first-usable.md)
- [CLI reference](cli.md) and `python scripts/dev.py --help`
- [Reference-project inputs](validation-inputs.md)
- [Development and tests](../CONTRIBUTING.md)
