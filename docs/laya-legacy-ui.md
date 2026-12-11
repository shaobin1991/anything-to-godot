# Drafting legacy LayaAir UI

English | [简体中文](laya-legacy-ui.zh-CN.md)

Use this workflow for a LayaAir 1.7.19.1beta project with a legacy .ui page and local PNG skins under laya/assets. It reuses the static scene writer used by the [3.x workflow](laya-inspection.md), with a separate version/schema adapter.

```sh
anything-to-godot draft-laya-ui --source /work/original --scene laya/pages/View.ui --source-version 1.7.19.1beta --output /work/ui-draft
```

Use a fresh output outside the source. Open project.godot with Godot 4.7.2 and inspect Main.tscn. The report maps original component IDs and exported variables to node paths. Read diagnostics before wiring gameplay. Source raw data is retained as source-ui.json; no source code executes.

Images and initial Button/Clip skins retain supported dimensions, transforms and child ordering. Auto-sized image/frame dimensions are resolved before anchor offsets. A numeric string such as stateNum is parsed only for a known numeric field. Invalid values fail rather than being guessed. Existing output is protected, including manual scene edits.

The draft does not reproduce button events/states, animations, nine-slice, dynamic layouts, atlas-only skins, scripts or font metrics. Adapt those against the original and compare actual source/target behavior. An empty or unsupported visual stays explicit; do not replace it with a successful no-op.

Verify the declared version against the original engine metadata. If the conventional bundled core is present, the tool rejects a conflicting version; without it the report records that the version is user-declared. The report's not_run runtime state describes generation, even when separately maintained reference checks have passed. See [spec 0046](../specs/0046-laya-legacy-ui.md) for the contract.
