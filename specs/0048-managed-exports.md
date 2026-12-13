# 0048 Managed exports and cleanup

English | [简体中文](0048-managed-exports.zh-CN.md)

Use a separate external workspace per project. Export to `build/<platform>-<debug|release>/`. Windows and Android use the project directory name with an `.exe` or `.apk` extension. Standard Web builds require nonempty `index.html`, `index.js`, `index.wasm` and `index.pck` files.

Before launching Godot, require a unique preset name and a matching target platform. Accept trailing semicolon comments and preserve semicolons inside quoted values. Before publishing an Android build, check the APK container and require a nonempty `AndroidManifest.xml` at the ZIP root. Verify signing, installation and device behavior separately.

Reuse an output directory only for the same preset and Windows architecture. Read `binary_format/embed_pck` from the selected Windows preset. Unless embedding is enabled, require a nonempty matching `.pck` on both initial export and replacement.

Lock each output directory and validate the entry in owned staging. Record a project path digest and a complete inventory in the receipt. Omit the absolute project path. Reject redirects, unknown outputs, builds from other projects and manual changes. Restore the previous build if replacement fails. If cleanup fails after replacement, return the active entry and a cleanup warning. Require review of leftover backups before another export.

Automated offscreen checks reuse scratch and keep receipts, logs and captures in a separate evidence directory. Mark cleanup as pending during execution and write the final summary only after cleanup succeeds. Manual checks retain the runnable task.

Manual cleanup removes only the files or directories listed in the reviewed plan after verifying that their contents are unchanged.
