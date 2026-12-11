# About Anything to Godot

English | [简体中文](project-introduction.zh-CN.md)

Anything to Godot helps coding agents migrate source game projects to Godot using conversion tools, a migration skill and versioned API mappings. Its goal is to preserve how games play and look while making the result editable in Godot.

## Anything to Godot

The project supports source-based game migration through reusable tools, API modules and agent workflows across engines and versions. Maintained workflow documentation defines the actual coverage.

## Why Godot?

- **Friendly to agents.** GDScript and text-based scene/resource formats give agents files they can read, edit and review. The [command-line and headless workflow](https://docs.godotengine.org/en/4.6/tutorials/editor/command_line_tutorial.html) lets them import, run checks and export without driving the editor UI.
- **Open source.** Godot is [MIT-licensed](https://godotengine.org/license/). We can inspect how it works, follow a behavior down to the engine source, and improve the tools when something gets in the way.
- **Small and lightweight.** A compact, self-contained editor makes it convenient to set up local ports and repeatable checks. Less setup before we can get the game running.

Current engine coverage and version boundaries are listed in [supported workflows](first-usable.md). The project is licensed under [MIT](../LICENSE); source games and third-party components retain their own terms.
