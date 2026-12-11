<a id="cocos-creator-family-reuse-and-version-extensions"></a>

# Cocos Creator 引擎族：复用与版本扩展

[English](cocos-creator-family.md) | 简体中文

架构面向整个引擎族，包括尚未实现的版本；执行支持和验证仍以实际适配器及证据为限。未知版本是扩展对象，不表示所有知识都失效，也不表示已经能转换。

<a id="knowledge-layers"></a>

## 知识分层

<a id="effective-update-cadence"></a>

### 实际更新频率

源组件可能每次 update 固定减一个量，动作却按秒计时。需保留这个关系，包括引擎实际限帧及 update／动作顺序。即使常数全部复制正确，在目标显示器刷新率下直接执行同一函数也可能改变玩法。必要时明确源步进的唯一执行者，不靠修改重力、移动或跳跃参数补偿。这是依据源工程选择的配方，不是整个 Creator 引擎族固定频率的假设。

最小检查：在不同渲染频率下回放同一组定时输入，比较源步进次数和状态时刻，并加入直接随渲染更新的错误对照。一个刷新率下单次点击成功不足以证明正确。频率依据应来自源配置／运行观察，不假设所有 Creator 工程使用同一频率。

1. 跨引擎基础：所有权、数值、空间、输入消耗和证据合约，从[基础模块](foundations.zh-CN.md)及[跨模块检查](cross-cutting.zh-CN.md)进入。
2. Creator 共性语义：保留前提的一套规范 ID，版本实现通过链接关联，不复制权威规则。
3. 版本适配：工程/资产 schema、API、importer、物理后端、生命周期和调度差异，声明源/目标版本和未支持输入。
4. 工程配置：viewport、设置、插件、自定义脚本、服务和应用调度，与引擎通用结论分开。

共同层只包含证据支持的共性。单版本发现可成为其他版本候选，但候选适用性与验证通过是不同事实。

<a id="existing-reuse-candidates"></a>

## 已有复用候选

| 事项 | 已有入口 | 跨版本可复用部分 | 需验证或适配 |
|---|---|---|---|
| 资产/引用 | [3.3](cocos-creator.zh-CN.md)、[2.4](cocos-creator-24.zh-CN.md) | 源 ID、依赖、来源、未知引用诊断、独立输出 | 扩展名、schema、UUID、元数据、prefab 覆盖 |
| 2D 显示 | [2.4](cocos-creator-24.zh-CN.md)、[基础](foundations.zh-CN.md) | 分离局部变换、锚点、尺寸、纹理区域 | 3.x UITransform/Canvas 与 2.x 节点尺寸、运行 sizing |
| 所有权/状态 | [2.4](cocos-creator-24.zh-CN.md)、[跨模块](cross-cutting.zh-CN.md) | 所有者图、复制边界、持久/全局/组件状态、回调退休 | 实际对象语义、目标所有权、每条重载路径 |
| 时间/动作 | [基础](foundations.zh-CN.md)、[2.4](cocos-creator-24.zh-CN.md) | 调用者调度、输入/更新/动作阶段、阈值反例 | 调度顺序、action/tween API、物理步和批处理 |
| 物理 | [1.0.1](cocos-creator-legacy.zh-CN.md)、[基础](foundations.zh-CN.md)、[3.3](cocos-creator.zh-CN.md) | 对齐单位、几何、材质、tick 和轨迹的方法 | 后端和积分差异，Chipmunk/native/3D 不可互换 |
| 服务/运行 | [服务](../platform-services.zh-CN.md)、[2.4](cocos-creator-24.zh-CN.md) | 显式结果、奖励边界、隔离原版、清理检查 | 平台 SDK、原生桥、初始化和音频后端 |

这是发现索引，不是兼容矩阵；不宣称 3.3 实现已在 2.4 通过，反之亦然。

<a id="workflow-for-an-unseen-version"></a>

[3.4 适配记录](cocos-creator-34.zh-CN.md)复用粒子运行时，并以限定出生检查验收；导入后场景工具仍保留 3.3 版本门控。碰撞响应和效果图像缺口与配置／出生检查通过分别记录。

## 未见版本的处理流程

1. 确定引擎族、精确版本、子系统和配置；先查共性与相邻版本。
2. 列候选规则，比较定义、schema 和设置，分类为未变化、需适配、矛盾或未知。
3. 用小检查复用不变算法；表示/API 差异加版本适配，不因版本号变化就复制全转换器或重写已验证部分。
4. 执行最小可区分夹具，只对实际检查的行为扩范围；保留反例和其他版本证据。
5. 可执行工具继续显式能力检查：选适配器，或诊断缺失适配；候选知识不授权静默解析未知 schema。

每条规则区分 `verified_versions`、`candidate_versions`、前提、差异、实现位置和证据。当前可作为文档字段，没有自动解析器或通用注册表。未来选择机制应读取这些事实，不从大版本区间或文件名推断支持。

成功扩展应增加缺失差异和验证，同时复用已有知识；既不绕过能力门槛，也不形成孤立规则库。
