<a id="number-and-capability-name"></a>

# 编号与能力名称

[English](TEMPLATE.md) | 简体中文

状态：Draft / Accepted / Implemented / Superseded，注明日期及事实范围。

<a id="problem-and-scope"></a>

## 问题与范围

谁在什么触发条件下需要什么结果？链接 roadmap 或 issue，说明包含和排除内容。

<a id="inputs-environment-and-permission"></a>

## 输入、环境与权限

源引擎/版本、目标 Godot 版本、固定示例、依赖与许可；说明何时不适用。

<a id="behavior-contract"></a>

## 行为合约

输入/输出、对象/资产映射、错误、不支持行为、退出码、报告字段。适用时定义重跑、取消及人工修改保留策略。

<a id="implementation-and-reuse"></a>

## 实现与复用

分别说明确定性工具、LLM 和人工职责，已有工具及许可、引擎/模型要求。避免推测性基础设施。

<a id="migration-knowledge"></a>

## 迁移知识

链接 `docs/migration/` 新增/复用条目：稳定 ID、源语义、Godot 配方、陷阱、刻意差异、适用范围和证据。区分文档指导与自动规则；若非迁移变更则说明。

<a id="acceptance"></a>

## 验收

具体操作、可观察结果及失败/边界用例。定义视觉/行为容差，区分离线检查与实际引擎运行。实现后链接证据与限制。

<a id="risks-and-open-decisions"></a>

## 风险与待决项

阻塞及未验证假设；实现中不静默改变目标或降低验收标准。
