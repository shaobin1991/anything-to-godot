# Release scope and acceptance

English | [简体中文](preview-release.zh-CN.md)

The first version is `0.1.0`. It provides deterministic conversion tools, scoped Godot adapters and a portable migration skill. General whole-game conversion remains agent-guided. Generated output must be reviewed and verified against the original.

## Distribution and installation

Use the source distribution for documentation, scripts, skill, fixtures and CLI development. The wheel installs the CLI, native Unity/Unreal inspection helpers, Unity static drafting, runtime adapters and the shared skill installer/bundle; checkout-only scripts and external reference games are not installed as commands. Both distributions include the project MIT license and applicable bundled notices.

From an extracted source distribution, create a separate virtual environment if desired, install the project and check discovery:

```sh
python -m pip install .
anything-to-godot --version
anything-to-godot engines --json
python scripts/check_documentation.py
```

Python 3.11+ is required. Discovery, offline inspection and static drafting use the standard library and need no API key. Native Unity/Unreal inspection requires matching source editors; `run-sample` requires a C++ compiler and Godot, with matching templates for Web export. Install the [skill](agent-skill.md) into the host agent and prepare browser/image dependencies for the checks you select.

## Capability boundaries

See [supported workflows](first-usable.md) for available inputs, outputs, versions and limitations. Use [Quickstart](quickstart.md) for installation and [Agent setup](agent-skill.md) for host configuration.

Support follows the selected workflow's exact versions. Do not infer Godot 4.7 or native SDK compatibility from Godot 4.6.3 checks. Source-oriented and Godot-native organization are migration choices; the automated scene drafts do not implement every choice for every engine.

Release acceptance uses each workflow's declared baseline. A custom Godot build is an optional verification backend, not a package prerequisite or a replacement for that baseline. Its editor, native dependencies and exported applications need separate checks with matching build provenance. Passing an editor or headless trace does not establish exported-player compatibility.

Automated input injection, synthetic audio cleanup and static image checks have separate scopes. Real keyboard/device input, hardware sound/latency and complete visual adaptation need their own acceptance; see [testing](testing.md). Unsupported constructs and unresolved gameplay differences remain explicit exclusions or failures, not completed migration.

The optional native [physics reference](migration/cocos2dx-physics.md) remains experimental: its bounded position regression does not resolve the strict velocity/contact-timing differences. It is not an accepted physics-equivalence result for this preview. Preserve those failures when evaluating a physics-dependent port.

## Diagnostics and manual work

Read source locations, rule IDs, mappings and version conditions before correcting a draft. Particle `uncovered` means a missing converter implementation; invalid inputs and execution failures remain separate. No-op substitutes cannot establish gameplay equivalence.

Reports distinguish generation, engine execution and behavior comparison. Preserve unresolved logic/timing/lifetime errors as failures. Minor visual differences may be documented within the acceptance scope. Record the source/backend, target version, inputs and checks actually executed. See [testing](testing.md).

## Reproducible release checks

The build helper checks the unpacked source documentation and wheel contents, then creates a clean temporary environment, installs the wheel without network access and exercises capability discovery and source/asset inspection. Private input variables are removed for that smoke check. Its temporary environment is cleaned with staging. CI runs the same distribution checks separately from optional engine comparisons.

Run offline tests and documentation checks. Configure external inputs only for the reference checks that need them. For supported runtime claims, run the matching Godot/source comparisons and retain the actual results. Test exported applications separately from editor/headless script execution.

Build artifacts with a Python environment containing `build`, `wheel` and a setuptools version satisfying `pyproject.toml`:

```sh
python scripts/build_preview.py --workspace /work/checks/preview-build
```

The fixed owned workspace retains `dist/`, `artifacts.json` and `build.log`; staging in `work/` is cleaned even on failure. Do not put manual work there. The source archive includes reusable fixtures and tool documentation, while source games, SDK binaries and generated projects are not included.

A release candidate requires a clean-environment wheel installation, source-archive completeness, truthful capability discovery, protected user edits, working failure diagnostics and successful relevant runtime checks. Reference-only success does not expand support to arbitrary games. Publication, source/asset redistribution and target-device acceptance are separate steps.
