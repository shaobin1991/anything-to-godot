# Pull request guidelines

English | [简体中文](pull-requests.zh-CN.md)

Submit migration rules, validation results and agent findings through the [migration contribution guide](migration-contributions.md) and repository issue/PR templates. Separate official definitions, conversion inferences and runtime observations. Submit conclusions that can be reviewed independently; keep full conversations and temporary validation material outside the product tree.

## Scope

A PR solves one independently explainable and verifiable problem. Define a specification before a substantial behavior change; a small fix does not require a full design process. Keep required implementation, tests and documentation together, and separate unrelated changes.

Exclude unrelated renames, formatting, personal study notes, credentials, private source projects, build outputs and runtime caches. Adding an engine identifier alone does not establish support.

## Title and description

Describe the resulting behavior directly, such as Add read-only project inventory. No commit prefix is required. Use the PR template to explain the problem, final behavior, related specification/issue, actual validation and limitations. Keep simple fixes brief; explain compatibility and tradeoffs for complex migrations.

Report the commands and environment actually used rather than an unqualified claim that all tests pass. Performance results require reproducible methods as well as measurements. Identify deterministic generation, agent adaptation and external code where relevant; contributors remain responsible for explaining and maintaining the result.

## Review

- Does the behavior match the specification and user flow, including failure and boundary cases?
- Are sources read-only, paths safe, manual edits protected and resource mappings reliable?
- Are unsupported items and output states explicit?
- Does the change reuse suitable tools and preserve necessary dependency notices?
- Is the implementation understandable without unrelated refactoring?
- Do checks and documentation describe the current change?

Keep unresolved review findings and unmet acceptance conditions visible.
