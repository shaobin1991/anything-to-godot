# 0001: Offline CLI entrypoint

English | [简体中文](0001-cli-bootstrap.zh-CN.md)

Status: implemented.

## Scope

Provide a standalone Python CLI entrypoint and capability discovery. Python 3.11+ is required; runtime and unit tests use the standard library, and distribution uses setuptools. Individual inspection and migration workflows have separate specifications; this specification covers help, version reporting and the engine capability list.

The distribution and CLI are `anything-to-godot`; the Python module is `anything_to_godot`, and the portable skill is `$anything-to-godot` in `skills/anything-to-godot/`. Configuration uses the `ANYTHING_TO_GODOT` prefix.

## Behavior and acceptance

| Command | Behavior |
|---|---|
| `--help` | Show available commands; exit 0 |
| `--version` | Show the installed version; exit 0 |
| `engines` | Show engine status and available CLI workflows |
| `engines --json` | Emit only JSON to stdout, with schema_version=1, all six engines status=partial and cli_workflows listing available commands; conversion_available=false means general whole-project conversion is unavailable |
| Missing or unknown subcommand | Report a usage error; exit 2 without a success report |

The list contains unity, unreal, cocos-creator, cocos2d-x, layaair and egret. These discovery commands do not access the network, invoke an engine or model, modify inputs or the current directory, or read private local paths. Tests exercise the module entrypoint in a subprocess independently of the working directory.

## Boundaries

An engine appearing in the list does not mean arbitrary projects can be converted. The available workflows and their limitations are documented in the [CLI reference](../docs/cli.md) and [preview scope](../docs/preview-release.md). New commands require an implemented workflow and a corresponding specification; placeholder commands must not claim conversion support.

The wheel includes `inspect-unity`, `inspect-unreal` and `draft-unity-scene`. The first two invoke supplied native editors; the third drafts static scenes from native context. Their arguments and boundaries are defined in the CLI reference and individual workflow specifications; none claims whole-project conversion.

LayaAir is partial through `inspect-laya`, `draft-laya2d`, version-scoped `draft-laya-ui` and agent guidance. Static drafts do not translate gameplay; specs 0036–0037 and 0046 define their contracts. Egret's inspection, image assets and EXML commands have separate contracts in specs 0045 and 0047.
