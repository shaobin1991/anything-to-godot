# Cocos2d-x source inspection

English | [简体中文](cocos-source-inspection.zh-CN.md)

Use inspection to select relevant original source for agent-guided migration. The command inventories textual evidence; gameplay adaptation uses the [skill](agent-skill.md) and [versioned API mappings](migration/cocos2dx.md).

```sh
anything-to-godot inspect-cocos2dx --source /games/project --output /ports/context --summary
```

The project must contain exactly one `Classes/` or `src/Classes/` tree with `cocos2d.h` include evidence. Output must be fresh and independent of the source. No editor, compiler, network or model is required. See [spec 0039](../specs/0039-cocos2dx-source-inspection.md) for bounds and failures.

`inspection-report.json` records source hashes, an optional known engine version, document paths and qualified method candidates. `documents/` retains original source, locations, includes, class declarations, bounded scalar constants, API/scheduler hints and literal resource references. A supplied root LICENSE is retained as `SOURCE_LICENSE.txt` with its hash. `--summary` keeps stdout compact without reducing saved evidence.

Read only the relevant records and their original declarations/callers. Method candidates and hints are lexical evidence, not compiler-resolved bindings or a complete AST. Unknown versions remain unknown. Macros, templates, inherited state and in-class definitions may require direct source reading. Successful inspection establishes no gameplay conversion or runtime verification.
