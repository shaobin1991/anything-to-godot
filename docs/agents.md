<a id="agent-entry-point"></a>

# Agent entry point

English | [简体中文](agents.zh-CN.md)

Execute migrations through the maintained [migration skill](../skills/anything-to-godot/SKILL.md). This page routes to authoritative material instead of duplicating the skill or rule ledger. Human installation and invocation instructions are in [skill setup](agent-skill.md).

<a id="select-the-material"></a>

## Select the material

| Task | Read or run |
| --- | --- |
| Discover executable capabilities | `python scripts/dev.py --help`, `python scripts/dev.py engines --json`; [tool contracts](../skills/anything-to-godot/references/tools.md) |
| Execute a bounded migration | [Skill](../skills/anything-to-godot/SKILL.md) and [workflow](../skills/anything-to-godot/references/workflow.md) |
| Reuse migration knowledge | [Knowledge index](migration/README.md), matching engine family/subsystem, then version adaptation |
| Handle another Creator version | [Family reuse](migration/cocos-creator-family.md); neighboring-version findings require verification |
| Implement a capability | Matching [specification](../specs/README.md), [architecture](architecture.md), implementation and tests |
| Request review | [Contribution checks](../CONTRIBUTING.md#before-requesting-review) and [PR template](../.github/PULL_REQUEST_TEMPLATE.md) |
| Coordinate or resume work | [Scope, status and handoff contract](../CONTRIBUTING.md#coordinate-work-and-leave-a-handoff) |
| Understand external services | [Platform services](platform-services.md); distinguish unavailable, mock and real |
| Record a finding | [Contribution contract](migration-contributions.md) and existing rule identifiers |

Read only the relevant route, following links when semantics or evidence are missing. Candidate knowledge is not implemented support; generation, import, execution and behavior comparison are separate outcomes.

<a id="report-the-outcome"></a>

## Report the outcome

State inputs/versions, output, reused rule identifiers, adaptations, checks actually performed and remaining gaps. Keep source games, generated targets and evidence external. Follow the complete skill constraints; this page does not replace them.
