# Prepare a release

English | [简体中文](releasing.zh-CN.md)

This guide prepares a reviewable candidate. Building packages does not publish them. The [preview contract](preview-release.md) defines supported workflows and exclusions; the [changelog](../CHANGELOG.md) describes the candidate contents.

Version numbers use ordinary numeric releases: `0.1.0`, `0.1.1`, `0.1.2`, and so on. Update the package version, changelog, release notes and installation examples together. Candidate is a review status, not an `a1` suffix or a requirement to mark the hosted release as a prerelease.


## Freeze the source

Use a clean standalone checkout with `pyproject.toml`, `.github/`, `src/`, `docs/`, `scripts/`, `tests/` and the shared skill at its root. Do not publish an archive of a personal workspace or external reference games. Preserve MIT and third-party notices. Review game code and asset redistribution separately before attaching demonstrations.

Finish candidate changes and commit locally. Record the Git revision, Python/Godot versions and external source hashes. Do not reuse an earlier package receipt after changing included files. A release tag must identify the exact tested commit, with its version matching `anything-to-godot --version`.

## Run the gates

```sh
python -m unittest discover -s tests -v
python scripts/check_repository.py
python scripts/check_documentation.py
python scripts/dev.py --version
python scripts/dev.py engines --json
python -m pip install build wheel "setuptools>=77.0.0"
python scripts/build_preview.py --workspace /external/checks/preview
```

The build creates source/wheel packages, verifies their notices and bundled files, checks extracted source documentation and installs the wheel in a clean offline environment. Its owned workspace retains `dist/`, `build.log` and `artifacts.json` while cleaning temporary work. Include all candidate files in Git before relying on the index-based repository check. The source-archive allowlist and package receipt provide an additional independent file inventory.

Set `GODOT_BIN` for the native icon checks. Run the selected versioned engine acceptance separately. At least one representative installed-wheel/source-archive workflow should reach target import and execution with failure sensitivity and output-edit protection. An agent-authored reference game is evidence for that game, not a universal translator. Report source-only scripts separately from installed CLI features; do not require external inputs for basic installation.

The standalone CI covers Windows/Linux and Python 3.11/3.13. It also supports manual dispatch and retains candidate artifacts. A local Windows pass is not a Linux CI pass. Inspect the actual run before recording the matrix as passed. Native engine, mobile SDK and host-client tests remain separate from offline CI.

## Assemble the review

Keep the candidate wheel/source archive, SHA-256 manifest, source receipt, exact validation commands and bounded results together outside the checkout. Link the selected reference workflow and known limitations. Include fresh reports and negative controls; distinguish failed, skipped and unobserved checks. The package's own MIT notices do not license external games or graphics.

Use [0.1.0 release notes](releases/0.1.0.md) as the draft body. Before publication, replace candidate wording with the actual release status, verify that the attached files match their hashes, and finish the project's review and publication approvals. Do not describe a draft or tag as an already published release.

After approval, create the independent repository if needed, push only the reviewed commit/tag, inspect hosted CI and create a release with the verified packages and checksums. Choose visibility and push targets explicitly. Building this project never creates repositories, sends review comments, pushes tags or uploads to PyPI automatically.
