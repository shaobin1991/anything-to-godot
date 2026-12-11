# External validation inputs

English | [简体中文](validation-inputs.zh-CN.md)

The product contains tool source, technical contracts, API mappings and reusable tests. Source games, prepared game templates, reference ports, downloaded SDKs and run artifacts are external inputs. They are not shipped in the Python package.

## Configure inputs

Prepared-profile commands require caller-provided templates and manifests as well as source games. These files are not included in the distribution, and an upstream game checkout alone is insufficient. This variable configures optional reference checks; it is not required for ordinary inspection or asset conversion.

If you have the matching inputs, set `ANYTHING_TO_GODOT_VALIDATION_ROOT` to a directory with this layout:

```text
validation/
  samples/
    cocos2dx-2048/source/
    official-physics/
    creator-airplane/
  profiles/
    cocos2dx_2048/
```

PowerShell:

```powershell
$env:ANYTHING_TO_GODOT_VALIDATION_ROOT = 'D:/validation'
```

POSIX shell:

```sh
export ANYTHING_TO_GODOT_VALIDATION_ROOT=/work/validation
```

This variable is used only by commands consuming prepared reference profiles. `engines` and `inspect-creator` do not need it. The resolver requires existing inputs and rejects paths escaping the configured root. Missing input configuration is an error for profile commands. Hash and license checks remain in effect when configured. No files are downloaded automatically.

Choose source, output, build, package and cache directories outside the product checkout. Outputs must also be independent of the source and use a fresh path. Small synthetic inputs in `tests/fixtures/` are formal regression fixtures, not bundled game projects.

## Cocos2dx 2048

The prepared profile uses external `profiles/cocos2dx_2048/{source.json,project.godot,Main.tscn,game.gd,board.gd}` and a caller-supplied source matching its manifest, including `LICENSE`. The source is pinned to `dzzhyk/2048_Game-Cocos2d-x`, commit `136e44d521f836a1f96351e433d275b1ab86c2c8`. Preserve the original MIT notice and file headers. See [the behavior contract](../specs/0002-cocos2dx-2048-code-mvp.md) and [validation scope](validation/cocos2dx-2048.md).

The verified [sample pipeline](sample-pipeline.md) uses the Cocos2dx 2048 profile. Web export additionally requires caller-supplied `profiles/cocos2dx_2048/web-font.ttf` and `WEB_FONT_LICENSE.txt`, with appropriate rights and glyph coverage. Fonts remain external inputs; the package does not download or bundle a game font.

## Official physics

External `samples/official-physics/` contains `source.json`, `reference.json`, source files/Images/licenses in `source/` and the independently authored reference project in `godot/`. The source is Cocos2d-x 3.17.2, commit `1528ea01d2749b4ef65e97f79cffa6135fe13c4d`. The preparation and native-host helpers use these inputs. See [the contract](../specs/0006-official-physics.md) and [physics mappings](migration/cocos2dx-physics.md).

## Creator airplane

Distinguish the original repository root from the imported Creator project. Comparison helpers take `--source` at the repository root containing `LICENSE` and `airplane/`; preparation takes `--project` at the imported project containing `package.json`, `assets/` and `library/`. They may be separate directories. Keep the pinned hashes intact rather than copying missing files into an incomplete comparison input.

External `samples/creator-airplane/` contains `source.json` and the attributed gameplay template `godot/{game.gd,actor.gd,SOURCE_LICENSE.txt}`. The source is `cocos/cocos-tutorial-airplane`, commit `2aa02adc51144327a163356f019a77560eb04460`. The caller supplies a matching imported Creator 3.3.2 project and inspection output, and independently supplies the original Web build for browser comparisons. The template is a prepared manual port, not a general TypeScript translator. See [the gameplay contract](../specs/0009-creator-tutorial-gameplay.md) and [Creator mappings](migration/cocos-creator.md).

## Run checks

From the checkout, keep bytecode and logs outside it:

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
```

For PowerShell, set `$env:PYTHONDONTWRITEBYTECODE='1'` before the same Python command. Preparation contract tests create their own small synthetic sources, manifests and templates through `tests/fixture_inputs.py`; they run without this environment variable. They check deterministic copies, hash rejection, source preservation and output isolation, not historical-game behavior. Directory-redirection tests use real junctions on Windows and directory symlinks on POSIX. Engine/browser checks remain explicit and require their declared engines, assets and fresh output paths. A skipped check is not validation evidence.

## LayaAir official reference

The official LayaAir reference is not a built-in `migrate-sample` profile. See the [reference description](validation/laya-snake.md) for source provenance, engine version and check scope. The package does not supply its port or case-specific verification scripts.
