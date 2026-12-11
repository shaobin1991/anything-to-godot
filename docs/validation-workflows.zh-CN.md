# 可重复执行的验证工作流

[English](validation-workflows.md) | 简体中文

`scripts/run_validation_plan.py` 将可信项目检查串成一条命令，并支持复用未变化的成功阶段。迁移单元选择、玩法适配及失败调查仍由 agent 负责；该工具执行声明的检查并记录证据。

## 准备计划

先准备独立原生轨迹、Agent [采集计划](gameplay-traces.zh-CN.md#optional-agent-engine-collection)、Godot 移植工程和外部 Agent 引擎。示例路径需要替换为真实输入；两端采集器的观测字段、坐标约定和数值编码必须一致。

```json
{
  "schema_version": 1,
  "sources": [
    "/checks/native.json",
    "/checks/collection.json",
    "/ports/game",
    "/tools/anything-to-godot/scripts",
    "/tools/anything-to-godot/src",
    "/tools/godot-agent-engine/agent/tools",
    "/tools/godot-agent-engine/agent/workers",
    "/tools/godot-agent-engine/bin/godot.windows.editor.x86_64.agent_editor.exe"
  ],
  "stages": [
    {
      "id": "target",
      "command": ["{python}", "/tools/anything-to-godot/scripts/collect_agent_trace.py", "--engine-root", "/tools/godot-agent-engine", "--editor", "/tools/godot-agent-engine/bin/godot.windows.editor.x86_64.agent_editor.exe", "--project", "/ports/game", "--plan", "/checks/collection.json", "--workspace", "{artifacts}/capture"],
      "outputs": ["capture/trace.json", "capture/report.json"],
      "checks": [{"file": "capture/report.json", "field": "status", "equals": "collected"}]
    },
    {
      "id": "compare",
      "command": ["{python}", "/tools/anything-to-godot/scripts/compare_gameplay_trace.py", "--source", "/checks/native.json", "--target", "{stage:target}/capture/trace.json", "--output", "{artifacts}/comparison.json"],
      "outputs": ["comparison.json"],
      "checks": [{"file": "comparison.json", "field": "passed", "equals": true}]
    }
  ]
}
```

按需添加已有源端采集器、资产检查、普通玩法冒烟及失败对照等阶段。源端观测应来自原始运行时，不能从移植实现生成期望状态。游戏专用适配器和本机计划留在产品外。`sources` 应声明脚本、导入的辅助依赖、源数据及运行时二进制；未声明的变化无法使缓存证据失效。

## 执行与恢复

```sh
python scripts/run_validation_plan.py --plan /checks/workflow.json --workspace /checks/validation-run
python scripts/run_validation_plan.py --plan /checks/workflow.json --workspace /checks/validation-run --resume
```

工作目录归工具所有，不放手工内容。命令不经过 shell，各阶段结果使用固定的 `results/ID/` 路径。命令失败、结果缺失或 JSON 验收失败时停止，保留日志，并清理临时工作内容。修正原因后恢复运行；只有声明输入、依赖及输出哈希均匹配，才复用成功阶段。重新执行阶段会替换该阶段自己的托管结果。

`workflow-report.json` 记录阶段状态、耗时、命令数及复用阶段；`checkpoints.json` 每次更新采用原子替换。复用证据会明确标识，不算新鲜引擎运行。计划或源变化会使检查点失效；不传 `--resume` 即完整重跑。

## 评估结果

完成仅表示计划声明的检查通过。接受迁移前仍需审阅独立源／目标比较、失败对照及实际输入／画面范围。受控步进不控制 `Time.get_ticks_usec()`、浏览器时钟、音频线程或外部服务；对齐这些时钟时应使用声明的时钟提供器或限定范围的原始回调驱动，再单独验证普通时钟及输入路径。

报告包含实测墙钟耗时和输出量。执行器不调用模型 API；宿主 agent 的 token 用量需宿主另外记录，工具无法获取。比较等价任务，区分启动／导入与采集耗时，并说明样本数和能力差异。headless 脚本与离屏渲染器不能直接作为等价画面性能对照。见[合约 0043](../specs/0043-validation-workflows.zh-CN.md)。
