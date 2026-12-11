# Maintaining documentation

English | [简体中文](documentation-maintenance.zh-CN.md)

Write for users of the current product. Each page should explain a task, a concept or a reference contract, with prerequisites, expected results and relevant limitations. Keep navigation and section links stable.

## Documentation and code responsibilities

| Material | Responsibility |
|---|---|
| Root README and `docs/README.md` | Introduce the product and route readers to existing pages |
| Setup and task guides | Explain prerequisites, steps, expected results and troubleshooting |
| `docs/migration/` | Maintain canonical versioned API mappings, behavior differences and evidence |
| `src/anything_to_godot/runtime/` | Implement reusable Godot adapters; a documented mapping is not an implemented module |
| `skills/anything-to-godot/` | Guide agent operations and context selection; link canonical rules rather than duplicating them |
| `specs/`, CLI help and reports | Define testable contracts and executable interfaces |
| Architecture and contribution guides | Explain code boundaries, extension work and review requirements |
| Roadmap, CHANGELOG and issues | Describe priorities, release changes and concrete tasks respectively |

Public guides document maintained behavior, not conversations, investigation diaries or intermediate implementations. Reusable rules and synthetic examples must not depend on a particular game's names, level data or balance constants. Named examples belong in showcase or validation pages with provenance, license information and explicit scope. Preserve technical citations and required notices.

## Update the authoritative material

- Command change: update implementation/help, the applicable spec, CLI reference and skill tool reference.
- Mapping change: update its canonical entry, version preconditions and evidence. Guides may explain the rule; they should not maintain a second rule table.
- Workflow change: update agent procedures and human-facing instructions as appropriate. Keep host installation separate from execution rules.
- Navigation change: link existing material, preserve section aliases and update corresponding translations with shared identifiers.

Command references are currently hand-maintained. Any future generator must define its input authority, generated and manual regions, and drift-check command before those checks are advertised.

## Review changes

Check links, example commands, terminology, version scope and failure behavior. Separate implemented behavior from proposals, generation from execution, and scoped checks from whole-game acceptance. Report checks not run.

Run `python scripts/check_documentation.py` from the project root. It checks maintained language pairs, local links, anchors, navigation, shared rule IDs and fenced examples. It does not verify translation meaning, external websites or runtime behavior; review those claims separately.
