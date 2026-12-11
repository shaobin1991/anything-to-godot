<a id="compare-gameplay-observations"></a>

# 对照玩法观察记录

[English](gameplay-traces.md) | 简体中文

资产导入和上下文检查不证明玩法等价。原引擎与 Godot 移植应在相同操作序列、时间步、初态和受控随机决策下独立记录观察结果。使用源码发行包中的工具对照：

```sh
python scripts/compare_gameplay_trace.py --source /checks/native.json --target /checks/godot.json --output /checks/comparison.json --approximate position --tolerance 0.00002
```

输入是包含非空、有序 `frames` 观察对象数组的 JSON 对象。观察记录可以代表模拟步或回调检查点，记录器必须说明是哪一种。两边必须使用相同的字段与嵌套结构。例如：

```json
{"frames":[{"tick":0,"event":"started","score":0,"position":[0.5,0.5]}]}
```

默认精确对照。重复 `--approximate` 可让指定顶层观察字段及其嵌套数值使用绝对误差阈值。未知近似字段、负数/非有限阈值、非法/空轨迹或非有限数值均失败。记录数量、键、数组长度、顺序、字符串、null 或布尔值不同均失败。相同数值的 JSON 整数/浮点表示视为一致，布尔值与数值保持区分。即使提供阈值，未选中的数值仍精确比较。不能为获得通过而将得分、胜者、接触对象、回调顺序、重置次数等离散事件改为近似字段。

输出必须是新文件，CLI 也拒绝将源文件与自身比较。退出码 0 表示所提供观察记录匹配；不匹配返回 1，并保存差异总数及前 20 项差异。非法输入在交付结果前失败。报告记录两边文件的 SHA-256、记录数量、近似字段、阈值及最大近似数值误差。`frames` 以外的元数据不比较。应另外保留记录器哈希、引擎身份、源版本、准备阶段改动、输入带和记录器范围；数据比较器无法证明这些来源真实。

启用捕获的计划、启动能力门槛及源端 Cocos 捕获配置，见[不显示窗口的渲染配方](offscreen-validation.zh-CN.md#godot-agent-engine-collection)。

<a id="capture-and-acceptance"></a>

<a id="optional-agent-engine-collection"></a>

## 可选 Agent 引擎采集

在 Windows 上，可以使用调用方单独提供的可信 Godot Agent Engine 源码目录、场景会话 API 和匹配的完整编辑器采集目标端观测。安装包不提供这个可选后端；辅助工具不下载引擎，也不改变迁移声明的 Godot 基准。后端不可用时，使用普通 Godot 检查。

```sh
python scripts/collect_agent_trace.py --engine-root /tools/godot-agent-engine --editor /tools/godot-agent-engine/bin/godot.windows.editor.x86_64.agent_editor.exe --project /ports/game --plan /checks/plan.json --workspace /checks/agent-trace
```

引擎检出被并发编辑时，先按[固定运行快照配方](offscreen-validation.zh-CN.md#godot-agent-engine-collection)准备，将编辑器和 API 副本传给采集命令。实际冻结输入仍受完整性检查；仅 Git 工作树不干净或时间戳变化不构成失败。

计划示例：

```json
{
  "schema_version": 1,
  "scene": "res://Main.tscn",
  "physics_hz": 60,
  "observations": {
    "position": {"path": "Player", "property": "position"}
  },
  "samples": [
    {"steps": 0},
    {"steps": 30, "inputs": [{"action": "move_right", "pressed": true}]},
    {"steps": 30},
    {"steps": 1, "inputs": [{"action": "move_right", "pressed": false}], "capture": true}
  ]
}
```

动作必须存在于工程 InputMap 中，按下状态跨采样点保持，直到显式释放。这不注入物理按键码，也不替代操作系统／设备输入验收。选择真实节点属性；对象和资源句柄属于各自会话，不适合跨运行比较。保留向量／颜色类型标签，或在比较前显式规范化两端独立采集的数据。

事件驱动的鼠标输入可使用 `{"x":400,"y":445,"pressed":true}` 并配对释放，省略 `pressed` 与 `button`，如 `{"x":450,"y":445}`，表示移动。分别检查按下、保持、拖动取消和松开；一次完整点击可能掩盖触发时机错误。坐标相对于视口，不移动桌面光标。初始 `initial` 与各采样点的 `assignments` 接受显式 `{path, property, value}` 条目。没有场景／资源句柄的模型状态可通过节点的只读 getter 暴露。时钟控制、回调驱动或状态设置都需单独声明，并保留不使用这些控制的正常时钟输入检查。

固定托管目录只保留最新的 `report.json`、`trace.json`、`runtime.log` 和可选 `captures.zip`，临时工程副本自动清理。默认 headless；请求截图时要求外部引擎具备启动安全的不可见窗口能力，并检查观测状态和帧计数未被截图推进。截图失败不会回退到可见窗口。可信工程的脚本和原生扩展在宿主机器上执行。

`session_cleanup` 表示引擎关闭，`scratch_cleanup` 表示外部托管目录清理。清理出错或 scratch 残留时整体结果失败，另保留 `collection_status`；已有观察仍可在原范围内检查。宿主拒绝的操作不能换包装重试。

`status=collected` 只表示观测采集成功，`behavior_verified=false`。应将 `trace.json` 与独立源端观测比较，并提供失败对照。PNG 有效不等于内容非空白或画面一致。报告记录编辑器、API 和计划哈希，构建来源需另外保留。见[合约 0042](../specs/0042-agent-scene-traces.zh-CN.md)。

## 采集与验收

可以通过[可重复验证计划](validation-workflows.zh-CN.md)串联采集、比较及失败对照。检查点保存声明检查的成功结果，不恢复 agent 推理，也不替代迁移记录。

1. 固定源版本并保留适用的源码/资产声明。在临时副本运行编辑器和构建，分别记录引擎版本适配与玩法改动。
2. 运行原版可执行文件或原生引擎代码，从真实方法、回调和状态中采集。重新写的实现不能作为源端判据。注明回调由正常循环驱动，还是通过有界原生探针调用。
3. 目标使用相同控制。随机行为在相同逻辑调用点消费相同决策结果带，并单独核对消费次数。记录带验证的是对应行为，不是两个随机数发生器等价。
4. 离散结果精确对照；按单位和实际影响选择数值阈值，并保留实测误差。只有最终分数相近，不能证明接触时序或中间状态等价。
5. 加入必须失败的玩法变异或观察值反例。独立检查正常启动、输入绑定、取消/重开及所需终局。截图或资产导入回执不能代替这些检查。
6. 在相同逻辑分辨率、相机、UI 布局与状态下另查渲染。空白/黑色截图应视为缺少证据。无头模式截屏可能为空，但玩法回调仍在执行；明确限定的原生离屏渲染属于另一种采集方法。Godot 光栅化/字体差异需另记视觉范围。

不能把源快照复制到目标，或直接回放完整输出状态来充当移植。只允许回放明确声明的输入、随机决策和初态；目标观察必须来自它实际运行的实现。有界轨迹通过不证明任意输入、变帧率、平台或完整游戏等价。参见[外部引擎工作流](external-engine-assets.zh-CN.md)、[测试](testing.zh-CN.md)及[规范 0030](../specs/0030-gameplay-traces.zh-CN.md)。
