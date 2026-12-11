# Prepare, check and export a reference in one command

English | [简体中文](sample-pipeline.zh-CN.md)

`run-sample` connects prepared migration, a freshly compiled source-logic reference, target checks and optional Web export. It currently accepts only the pinned `cocos2dx-2048` profile. The Godot gameplay adaptation is already authored; this command does not translate new C++ projects or invoke a model. For a new project, an agent must resolve unsupported behavior before it can have this repeatable path.

## Run

This command requires a separately prepared, matching profile. Its gameplay templates are not distributed with the package and cannot be obtained by checking out the upstream source alone. Without that profile, use the source-inspection and agent migration workflows instead.

Supply the matching source and external profile from [validation inputs](validation-inputs.md#cocos2dx-2048), Godot 4.6.3, and a working C++17 compiler. MSVC `cl` requires a configured developer shell; other supported compilers use GNU-style `-std=c++17` and `-o` arguments. The command does not install tools, edit PATH or download export templates.

```sh
anything-to-godot run-sample cocos2dx-2048 \
  --source /games/original \
  --output /ports/verified-game \
  --workspace /work/sample-run \
  --godot /tools/godot \
  --cxx /tools/g++ \
  --export-web
```

Set `ANYTHING_TO_GODOT_VALIDATION_ROOT` before running. `--output` must be new and independent of inputs and scratch. The fixed workspace is tool-owned; it retains the latest report/logs while temporary `work/` is removed after success or failure. Existing or edited deliveries are never overwritten. Omit `--export-web` to check without export templates. All Godot processes run headlessly; there is no automatic window or preview server.

## Output and failures

- `project/`: clean editable Godot project and notices.
- `checks/`: extracted source C++/notices, fresh reference cases, positive and negative-control receipts, engine notices and logs.
- `web/`: optional Web Release files and accessible license notices. Serve this directory with a local HTTP server; opening its HTML as a file is insufficient.
- `run-report.json`: stage status, source/profile/tool hashes, engine/compiler identity, comparison results and scope.

A nonzero exit means the requested path did not complete. Failed runs publish no output bundle; read the fixed workspace's `run-report.json` and `logs/`. A stage that exits zero can still fail on script/import errors or missing/invalid receipts. An intentionally wrong score implementation must fail comparison. The clean project/export contains no injected check scripts, reference cases or native oracle binary.

## What passing establishes

The command freshly extracts and compiles original board movement/terminal-state code with a minimal non-rendering Card shim. It compares 4,028 deterministic board cases, then checks target menu entry, initialization, directional input, score, spawn conditions, isolated record storage, game-over transitions and restart. Source and target random streams are not assumed equal.

These checks cover logic and target event paths, not original Cocos rendering/input equivalence. Audio and source fonts remain explicit gaps. Web status is `exported`, not browser-verified: run browser interaction and image checks separately. Arbitrary games, other profiles/engine versions, device input and mobile packaging require additional contracts and evidence. See [spec 0038](../specs/0038-sample-pipeline.md) and [the reference record](validation/cocos2dx-2048.md).

For `--export-web`, also provide `web-font.ttf` and `WEB_FONT_LICENSE.txt` in the external profile directory. A licensed font is bundled with the project and selected in the Web export to avoid relying on desktop system fallback for Chinese UI. The editable project retains its native fallback. The export copy imports first, then enables the font override: startup theme initialization precedes cold resource import. The command records font hashes and retains its notice; check required glyphs in the browser. It does not claim source-font equivalence or establish permission from the file name alone.

The cold-import ordering rule is scoped to Godot 4.6.3: [ThemeDB startup initialization](https://github.com/godotengine/godot/blob/4.6.3-stable/scene/theme/theme_db.cpp) loads the configured project font. The pipeline imports before enabling that setting and rejects the observed loader errors; the regression checks this order.
