# Number and capability name

English | [简体中文](TEMPLATE.zh-CN.md)

Status: Draft / Accepted / Implemented / Superseded, with date and factual scope.

## Problem and scope

Who needs what result, under which trigger? Link the roadmap or issue. State what this capability includes and excludes.

## Inputs, environment and permission

Source engine/version, target Godot version, pinned sample, dependencies and licenses. Explain when these do not apply.

## Behavior contract

Inputs and outputs, object/asset mappings, errors, unsupported behavior, exit codes and report fields. Define reruns, cancellation and preservation of manual changes where relevant.

## Implementation and reuse

What deterministic tools, LLMs and humans each do; existing tools and their licenses; engine/model requirements. Avoid speculative infrastructure.

## Migration knowledge

Link new or reused entries in `docs/migration/`: stable mapping IDs, source semantics, Godot recipes, pitfalls, intentional differences, applicability and evidence. Distinguish documented guidance from automated rules. Explain if this is not a migration change.

## Acceptance

Concrete operations, observable results and failure/boundary cases. Define visual/behavior tolerances and separate offline checks from actual engine runs. Link evidence and limits after implementation.

## Risks and open decisions

Blockers and unverified assumptions. Do not silently change the target or lower acceptance criteria during implementation.
