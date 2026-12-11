# Contributing

English | [简体中文](CONTRIBUTING.zh-CN.md)

## Repository contents

Use the [documentation maintenance contract](docs/documentation-maintenance.md) to separate human guides, agent instructions, shared migration rules and executable interface facts. The [reader index](docs/README.md) provides their entry points.

Keep tool source, technical contracts, API mappings and reusable tests in the checkout. Small synthetic regression inputs belong in `tests/fixtures/`. Source games, prepared game templates, reference projects, SDKs, generated projects, build outputs, caches, screenshots and run logs belong in external directories. Temporary probes and design/discussion records are also external. See [external validation inputs](docs/validation-inputs.md) for the supported input configuration.

Read the relevant spec before implementing a capability. The CLI provides scoped inspection and scene/resource tools; gameplay adaptation uses the migration skill and versioned rules. Check [supported workflows](docs/first-usable.md) for current coverage.

## Deliver one reviewable change

1. Read current capability output and the matching spec/rules. For a bug, identify the failing input and expected behavior; for a substantial capability, define its inputs, outputs, unsupported scope and acceptance before implementation.
2. For a PR, prepare changes in your fork or contribution branch based on the target repository's `main`, unless maintainers specify otherwise. Keep each PR focused on one independently explainable issue; related changes can stay together. Explain the order of dependent PRs.
3. Keep exploratory scripts, full games and raw evidence external. Promote only a reusable implementation, minimal shareable fixture and maintainable technical rule into the product.
4. Patch the smallest responsible layer. Check existing engine-family rules first; isolate version/API differences in an adaptation rather than scattering conditions or duplicating the whole pipeline. Prefer existing modules and simple code over single-use frameworks.
5. Run checks matching the changed behavior, then update the contract, report and canonical knowledge together. State skipped checks and stale evidence; code existing is not a runtime pass.
6. Review the proposed diff and exclude unrelated changes and generated output from the commit. Explain the problem, resulting behavior, compatibility and validation; keep unfinished work as a draft or explicitly bound its scope.

Do not submit abandoned implementations, temporary debug output or placeholders that conceal problems. Retain useful diagnostics and unused parameters required by language conventions. Keep raw failed-experiment records external; preserve design rationale, necessary attribution and comments explaining non-obvious behavior in the relevant code or documentation.

### Coordinate work and leave a handoff

Before substantial work, put the problem, intended scope, acceptance checks and dependencies in the existing issue or spec. Check for overlapping work and state which shared contracts or modules will change. Small fixes can use a short issue or PR description; a second planning document is not required. Local-only work can keep this record externally until a contribution is requested.

Keep progress, scope and dependencies current in the corresponding issue or PR, linking relevant branches, patches or specs. No separate status document is required. When blocked, identify the missing input or decision. Update the original record when scope changes so that descriptions remain consistent.

When pausing or handing off, record the current revision (or file hashes for an archive), completed behavior, exact checks and outcomes, remaining gaps and next action. Link external evidence with enough commands and input versions to reproduce it without relying on a personal absolute path. Never clean another contributor's work to make a checkout appear clean; identify pre-existing changes and keep the contribution separable.

These coordination rules are maintained here for humans and agents alike. The [agent entry point](docs/agents.md) routes to this contract rather than maintaining another checklist.

## Local development

### Before requesting review

1. In your local anything-to-godot checkout, inspect `git status --short`, unstaged and staged diffs, and files you intend to add. Include only changes relevant to this contribution in the commit. Leave unrelated local files and pre-existing changes in the working tree; do not delete or revert them to clean up the submission.
2. Run the relevant checks below and `git diff --check`. Record exact commands and outcomes in the PR; identify external-input skips and runtime checks not run.
3. Run `python scripts/check_repository.py` against the Git index. Inspect untracked files separately: the check does not inventory them. `.gitignore` prevents accidental additions but does not remove already tracked artifacts.
4. Verify affected local documentation links and compare command examples with current CLI help. Update the authoritative contract rather than copying rules into another guide.
5. Use the [PR template](.github/PULL_REQUEST_TEMPLATE.md). Keep unresolved work as explicit follow-ups; do not describe a draft or a skipped runtime check as complete.

For a ZIP checkout, do not initialize Git merely to satisfy these steps. Supply a reviewed, explicit path manifest to the hygiene checker and describe its limited scope. Branch, index and diff checks require a real Git checkout. Automated CI checks are defined in [checks.yml](.github/workflows/checks.yml); passing local checks does not establish that CI ran.

Python 3.11+ and Git are sufficient for the offline core:

```sh
python scripts/dev.py --help
python scripts/dev.py engines --json
python -m unittest discover -s tests -v
python scripts/check_repository.py
python scripts/check_documentation.py
```

Optional editable installation: `python -m pip install -e .`, then `anything-to-godot` or `python -m anything_to_godot`. Installation requires setuptools 77.0.0+ and may download build tooling. The development launcher needs no installation. Never put credentials in arguments, code or fixtures.

Use English for authored code, interfaces, specs and public contribution materials; translate human-readable documentation as needed. Preserve upstream fixtures, notices and game text. See the [language policy](docs/language-policy.md).

The [migration skill](skills/anything-to-godot/SKILL.md) is maintained in this repository. Keep command guidance in its bundled references, API knowledge canonical in `docs/migration/`, and installed copies synchronized deliberately; see [agent setup](docs/agent-skill.md).

## Scope and implementation

Name new code according to its language and module:

| Content | Naming convention |
|---|---|
| Python | Use `snake_case` for modules, functions and variables, `PascalCase` for classes, and `UPPER_SNAKE_CASE` for module-level constants. Name test files `test_*.py`. |
| GDScript | Use `snake_case` for script files, functions, variables and signals, `PascalCase` for `class_name`, and `UPPER_SNAKE_CASE` for constants and enum members. |
| Unity C# | Use `PascalCase` for types, methods and properties, and `camelCase` for parameters and local variables. Match the filename to the main type. Name serialized fields according to their data contract. |
| C++ and SDK interfaces | Follow the existing module style for authored helpers; retain required names for overrides, callbacks and SDK interfaces. |
| Documentation | Use `lowercase-with-hyphens.md` for ordinary topics, preserve standard entry points such as `README.md` and `CONTRIBUTING.md`, and use the `.zh-CN.md` suffix for Chinese translations. |

Existing CLI commands, JSON keys, rule IDs, source API names and resource identifiers are interface or data contracts; do not rewrite them merely to conform to a naming style. Preserve upstream names, source data and test snapshots. Do not mix unrelated renaming into changes to existing code.

Prefer standard-library or proven existing tools and avoid speculative frameworks. `src/anything_to_godot/` owns implementation; `scripts/` provides helpers, not a second migration core. Specs live in `specs/`, reusable migration knowledge in `docs/migration/`, small formal fixtures in `tests/fixtures/`, and checks in `tests/`. Personal research and large local artifacts remain outside the repository.

Structured CLI output needs a schema version; failures return nonzero. Sources stay read-only, outputs are isolated, and unsupported assets or behavior must be reported. Preserve manual target changes rather than silently overwriting them.

## Migration knowledge and validation

Contributions should help subsequent projects reuse established methods. Develop API mappings through official definitions, minimal-example checks and actual game integration checks; extract tools from repeatable, scriptable operations. See [turning migration findings into reusable capabilities](docs/migration-contributions.md#validate-and-generalize-findings) for the process.

Use the [migration contribution guide](docs/migration-contributions.md) for issue/PR evidence, including agent-discovered findings. Start with official definitions, derive a scoped conversion and minimally verify it. The [foundation index](docs/migration/foundations.md) routes basic subsystems; documentation-only proposals retain runtime state `unverified`.

Each migration capability must update its spec, source-to-target mappings, Godot implementation recipes, pitfalls, known differences and validation coverage. Follow the [knowledge recording convention](docs/migration/README.md). Separate sample-specific decisions from reusable rules and documented recipes from automated conversion support.

Link source symbols, target implementation and relevant checks. Record preserved source quirks and intentional fixes. A new mapping needs a version scope and evidence before broader support is claimed. Changes to behavior must update the report and affected knowledge and tests together.

API mapping PRs also link both official versioned references (or explicitly labeled official-source fallback), state `unverified`, `partial`, `verified-in-scope` or `stale`, and describe the precise validated claim. Include reproducible checks, versions, result and date/evidence revision before upgrading verification. Follow the [API reference and PR contract](docs/migration/README.md#api-reference-and-verification-contract); implementation status and runtime verification are independent.

Choose checks appropriate to the change; see [testing](docs/testing.md). Agent use neither adds unrelated checks nor replaces verification with model assertions. For documentation changes, check facts, links and examples; for behavior changes, run relevant regressions. Claims of engine or device compatibility require corresponding runtime evidence. Explicitly configure checks requiring credentials, real devices or paid services; core checks must not call paid services. Passing checks do not authorize publication.

## Third parties and review

Follow the [draft cleanup policy](docs/workspace-cleanup.md) after unit validation and before handoff. Remove superseded copies once required output is installed and dependencies are checked.

The repository hygiene check rejects prohibited tracked paths and large files; it does not prove license compliance, detect every secret or replace review. It runs in the existing offline CI. Git-free archives can supply an explicit JSON path list with `--paths-file`; that checks only the declared file set and does not establish Git cleanliness. See [documentation maintenance](docs/documentation-maintenance.md) for currently manual interface/document synchronization; generated-reference drift checking is not implemented.

Contributions to anything-to-godot are provided under the [MIT License](LICENSE). Before reuse, record fixed origin/version, license, scope, integration method and required notices. Check code and assets separately. Preserve third-party terms and use material with clear permission; see [third-party rules](docs/third-party.md).

See the [documentation index](docs/README.md), [roadmap](ROADMAP.md), [spec template](specs/TEMPLATE.md), and [PR rules](docs/pull-requests.md).
