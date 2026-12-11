# Application icons

English | [简体中文](application-icons.zh-CN.md)

Application identity is part of migration acceptance, separately from scene sprites. These rules cover Cocos2d-x 3.13.1 source inspection and Godot 4.7 configuration. Other versions require checking their exporter contracts.

## Find the source

Inspect platform projects before selecting an image by filename. On Android, follow `android:icon` in the manifest to its resource variants; see the [versioned Cocos2d-x template](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.13.1/templates/cpp-template-default/proj.android/AndroidManifest.xml). For Apple projects inspect AppIcon asset-catalog entries; for Windows inspect the resource script and referenced ICO. If platform projects are missing, a square image in Resources is only a candidate: inspect it visually and record that platform assignment is unverified. Do not select dependency/plugin/sample icons as the game identity.

Choose the highest-resolution original artwork. Preserve it read-only and copy the chosen file into the target project. Record source path/hash and dimensions externally. Upscaling a small image does not recover missing artwork. Do not invent adaptive foreground/background or monochrome artwork from a flattened icon without review.

## Configure Godot

Set `application/config/icon` (`config/icon` in the `[application]` section of `project.godot`) to a project-local image such as `res://assets/icon.png`.

| Surface | Configuration and acceptance |
| --- | --- |
| Project/running application | Project icon; inspect the running window/taskbar independently of editor play controls |
| Windows EXE | Export preset `application/modify_resources=true`; inspect `application/icon` override and `application/config/windows_native_icon` if present. An unchanged executable can retain the engine icon even with a correct project icon |
| Android launcher | Inspect `launcher_icons/*` overrides. Main icon requires at least 192x192; adaptive foreground/background and optional themed artwork require at least 432x432. Verify round/squircle launcher masks after installation |
| iOS | Inspect version-specific `icons/*` export overrides and generated AppIcon catalog, including the 1024px store image. Verify on a device separately |

Windows accepts PNG/WebP/SVG for automatic ICO generation. A manually supplied ICO needs 16, 32, 48, 64, 128 and 256px entries to replace all default sizes. See [Windows icons](https://docs.godotengine.org/en/4.7/tutorials/export/changing_application_icon_for_windows.html), [Android icons](https://docs.godotengine.org/en/4.7/tutorials/export/exporting_for_android.html#providing-launcher-icons), and [iOS export options](https://docs.godotengine.org/en/4.7/classes/class_editorexportplatformios.html). Project-icon fallback does not prove adaptive layers or store-quality artwork were migrated.

## Check and verify

From a source checkout, run the read-only check against the external target project:

```sh
godot --headless --path /target/Godot --script /tools/anything-to-godot/scripts/check_application_icons.gd -- --source-icon /source/Resources/icon.png
```

The optional source argument asserts byte-identical copying; omit it for a deliberately reviewed conversion. Schema-1 JSON reports missing/non-square project images, source mismatch, disabled Windows resource writing and missing/non-project preset overrides. Low resolution is a warning, not silent success on artwork quality. This is a configuration check, not an icon converter, exhaustive platform validator or package/display test. Native ICO/ICNS project overrides still need manual inspection. Exit 1 means a configuration error; `platform_display_verified` always remains false.

Acceptance needs separate evidence: original asset identification, configured project, icon resources in an exported package, and installed OS display. Use a new executable filename or package version to distinguish stale OS icon caches from stale exports. Never clear user caches automatically. Keep raw evidence external and record missing high-resolution sources as a release gap. Engine integration tests in `tests/test_application_icons.py` use `GODOT_BIN`; ordinary offline tests skip them when unavailable.
