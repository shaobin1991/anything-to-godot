<a id="creator-24-project-and-static-scene-mappings"></a>

# Creator 2.4 工程与静态场景映射

[English](cocos-creator-24.md) | 简体中文

范围：Creator 2.4.x 工程检查及 Godot 4.7 静态二维草稿。以下运行配方描述人工适配，自动覆盖以[规范 0027](../../specs/0027-creator24-scene-draft.zh-CN.md)为准。

| 领域 | 实现及验证 |
|---|---|
| 工程清单 | [检查器](../../src/anything_to_godot/creator_inspection.py)、[元数据/引用测试](../../tests/test_creator_inspection.py) |
| 静态场景与帧清单 | [场景草稿器](../../src/anything_to_godot/creator2d.py)、[合成场景测试](../../tests/test_creator2d.py) |
| 运行脚本、模型、UI、服务 | 迁移指导；在目标工程适配并验证 |

离线测试覆盖序列化变换、锚点、裁剪、尺寸、文本、图集几何和诊断。引擎导入、源/目标渲染及玩法另验；运行指导不增加自动 JavaScript/玩法翻译。

<a id="project"></a>

## 工程

<a id="project-metadata-and-references"></a>

### 工程元数据与引用

规则 ID：`cocos-creator.v2-4.project.inventory`。

Creator 2.4 在 project.json 声明 `engine: cocos-creator-js` 和版本，可同时存在无关 npm package.json。Creator 3 的 package.json 元数据优先并独立校验。拒绝未知版本，不根据目录名推断。

场景是 .fire 对象数组，局部 __id__ 限于当前文档，资产用 UUID。保留压缩脚本标识、元数据子资产及原组件数据。

参考：[project structure](https://docs.cocos.com/creator/2.4/manual/en/getting-started/project-structure.html)、[scene management](https://docs.cocos.com/creator/2.4/manual/en/asset-workflow/scene-managing.html)。

<a id="establish-a-working-original-runtime"></a>

### 建立可工作的原运行环境

规则 ID：`cocos-creator.v2-4.oracle.bootstrap`。

用固定源实际运行后才作为比较参考。记录引擎版本、入口、源哈希、运行错误及服务边界。导入/构建成功不代表原游戏可工作。

模块加载副作用与 onLoad/start 分开检查。若需引导适配，应隔离并说明；兼容性改造的参考不能当作未经修改的源运行。

参考：[component lifecycle](https://docs.cocos.com/creator/2.4/manual/en/scripting/life-cycle-callbacks.html)。

<a id="pin-project-configuration-when-changing-source-revisions"></a>

### 切换源修订时固定工程配置

规则 ID：`cocos-creator.v2-4.project.config-baseline`。

引擎版本与游戏修订是独立基线。追踪配置加载器、语言/平台选择，保留选定文件哈希和符号，不替换为缓存表或首个同名文件。

同时比较表模式和数值，保留消费者的列解释、格式化和升级阈值。跨边界测试连续/批量操作、恢复状态及修饰量。游戏专属配置属于移植工程，不属于引擎适配器。

<a id="scene-components-and-assets"></a>

## 场景、组件与资产

<a id="static-2d-hierarchy"></a>

### 静态二维层级

规则 ID：`cocos-creator.v2-4.static.node2d-draft`。

平面局部位置 `(x,y)` → `(x,-y)`，局部 Z 旋转取反，保留 XY 缩放。场景根按设计高度平移，预制体包装根保持零原点。锚点/内容尺寸与层级变换分开。

SpriteFrame 区域映射为 AtlasTexture；.plist 经 rawTextureUuid 找图像。图集 crop 选择纹素，不成为节点偏移。trim 启用时可见帧拉伸到内容尺寸，否则相对原始尺寸缩放，用偏移定位可见中心并反转偏移 Y。

sizeMode 与 trim 独立：CUSTOM=0 保留编写尺寸，省略时默认 TRIMMED=1 使用帧尺寸，RAW=2 使用原尺寸。先处理 sizeMode，再推导 sprite/label/button 共用几何。

简单顺时针打包帧交换区域宽高、渲染 Sprite2D 旋转 -90 度、交换渲染缩放轴，保留父节点变换。九宫格用 NinePatchRect 边界；旋转九宫格产生诊断。

草稿保留禁用状态、普通 Label 和按钮矩形；受约束 Label 保留已保存换行。SHRINK、动态文字尺寸需适配。Widget、Layout、mask、回调及脚本仍明确诊断。

参考：[AtlasTexture](https://docs.godotengine.org/en/4.7/classes/class_atlastexture.html)、[trim](https://docs.cocos.com/creator/2.4/api/en/classes/Sprite.html#trim)、[sizeMode](https://docs.cocos.com/creator/2.4/api/en/classes/Sprite.html#sizemode)、[Creator 2.4.11 Sprite implementation](https://github.com/cocos/cocos-engine/blob/v2.4.11/cocos2d/core/components/CCSprite.js)。

<a id="include-resources-selected-by-runtime-code"></a>

### 包含运行代码选择的资源

规则 ID：`cocos-creator.v2-4.dynamic.resource-boundary`。

静态引用无法枚举运行资源。追踪名称构造器、常量及调用方，分别列出可达资源和未解析动态名。

初始 _spriteFrame 为 null 可是合法赋值目标；草稿器给建议并省略渲染器。新增渲染器或判定资产缺失前先读赋值组件。显式 null 自定义属性同样只是上下文建议，必填与否取决于声明和运行用法。

换帧时保留 CUSTOM/TRIMMED/RAW、源锚点及偏移。只有选定帧覆盖整图时才适合直接复制整图。加载时序和取消另验。

<a id="resolve-event-callbacks-within-their-source-document"></a>

### 在源文档内解析事件回调

规则 ID：`cocos-creator.v2-4.event.component-identity`。

点击事件可能旧组件名为空但 _componentId 非空；判定回调不存在前解析脚本/类元数据。保留 handler、自定义参数和目标文档。

逐个审计序列化入口，不以替代菜单代替检查。追踪实际调用、加载保护和组件设置顺序。可直接调用的方法可能无法经所有者到达，或早于操作初始化执行。显式记录源缺陷及刻意修复。

<a id="validate-the-instantiated-scene-after-rebinding"></a>

### 重绑定后验证实例场景

规则 ID：`cocos-creator.v2-4.scene.revision-bindings`。

在明确文档/层级范围内，把逻辑角色映射到稳定源身份。对象数组索引是局部的且会随修订变化；名称只是候选，保留歧义/未解析匹配。

实例化后检查实际节点路径、组件查找、引用数组和活跃状态。测试指针经实际全局变换转换，尤其镜像/缩放控件。身份只证明绑定，不证明行为。

<a id="preserve-prefab-identity-before-binding-runtime-state"></a>

### 绑定运行状态前保留预制体身份

规则 ID：`cocos-creator.v2-4.prefab.runtime-resources`。

可复用预制体保持为 PackedScene，控制器绑定源节点/组件身份。保留实例边界，嵌套预制体/覆盖另审。

draft-creator2d 导出 sprite-frames.json：UUID 键几何、纹理路径和列表形式歧义别名；包含不只被序列化渲染器引用的已解析帧，并复制纹理依赖。导出帧保留 `verification: not_run`，运行选择需适配。

图集补偿帧替换为未旋转纹理时，重置渲染器补偿并保留源节点变换。需要仅本节点 RGB 时作用于直接渲染器；Godot modulate 会影响后代。透明度及顺序另验。

参考：[Creator prefabs](https://docs.cocos.com/creator/2.4/manual/en/asset-workflow/prefab.html)。

<a id="scripts-and-models"></a>

## 脚本与模型

<a id="ownership-when-porting-model-objects"></a>

### 模型对象的所有权

规则 ID：`cocos-creator.v2-4.model.backreference`。

双向强持有会形成 RefCounted 环。与源图一致时，所有者方向强持有，反向使用非拥有引用。RefCounted 文档定义循环处理。

信号闭包也可能是持有边。测试重复构建、退场、回调取消；数值比较正确不证明清理无泄漏。

参考：[RefCounted contract](https://docs.godotengine.org/en/4.7/classes/class_refcounted.html)。

<a id="numeric-ports-retain-observable-side-effects"></a>

### 数值移植保留可观察副作用

规则 ID：`cocos-creator.v2-4.model.numeric-observation`。

替换自定义数值类型前检查实现。保留归一化修改、别名、尾数/指数表示、余数和舍入顺序。ECMAScript toFixed 的行为不保证其他格式化器可复现。

除非源合约要求整数，数值参数保持浮点。例如先取余再 `Math.floor(times / 2)` 与先转整数可观察结果不同。比较调用方与阈值，不只算术。

规则 ID：`cocos-creator.v2-4.model.value-boundary`。持久化 getter/setter 可复制原始表示到新数值对象；双向保留复制/别名语义。返回共享可变对象可能使读取操作修改存储货币。遵循具体访问器，不采用普遍复制策略。

参考：[ECMAScript toFixed](https://tc39.es/ecma262/multipage/numbers-and-dates.html#sec-number.prototype.tofixed)。

<a id="preserve-caller-scheduling-and-caches"></a>

### 保留调用方调度与缓存

规则 ID：`cocos-creator.v2-4.caller.frame-phases`。

同时移植推进模型的调用方，保留累计 delta、严格/包含阈值、清零/减去间隔、长帧截断及缓存失效。

转换锁阻止完成时保留状态。检查单 tick 多事件、相等边界、停止玩法和延迟帧。从构建开始即用隔离测试存档，检查新输出和引擎诊断。

<a id="trace-formula-selectors-through-persisted-state"></a>

### 通过持久化状态追踪公式选择

规则 ID：`cocos-creator.v2-4.persisted.formula-selector`。

每个公式选择状态都追踪初始化、序列化、恢复及转换。固定选择器下公式匹配不代表可达玩法匹配。

保留相关输出刻意不同的公式。可观察时比较原始表示，没有证据不要移动运算中的舍入位置。

<a id="ui-and-actions"></a>

## UI 与动作

<a id="action-phases-and-input-consumption"></a>

### Action 阶段与输入消费

规则 ID：`cocos-creator.v2-4.action.phased-pickup`。

保留组件更新、调度/action 和输入阶段。已观察 Creator 2.4.11 路径中组件更新先于 action manager，区间 action 首步初始化 elapsed。所选版本另验证 ActionInterval 端点/回调。

手动与自动输入沿用相同源规则。严格圆形拾取、重叠奖励遍历及无拾取才攻击分支，不能用矩形按钮替代。保留空间、不等式和循环行为。

参考：[ActionInterval](https://docs.cocos.com/creator/2.4/api/en/classes/ActionInterval.html)。

<a id="ui-choices-transactions-and-scene-lifetime"></a>

### UI 选择、事务和场景生命周期

规则 ID：`cocos-creator.v2-4.ui.state-lifetime`。

替换场景前识别页面选择、组件状态、进程全局标志和持久化值。保留选择顺序及重复项。

批量操作追踪报价、余额不足、确认/取消、逐项效果、保存/重载。区分已赚取未领取与可消费货币。读实际 rebuild 方法后再判断选择是否保留；余额或资格变化时刷新控件。

<a id="progress-models-and-retained-ui-bindings"></a>

### 进度模型与运行 UI 绑定

规则 ID：`cocos-creator.v2-4.progress.raw-render`。

原始进度与渲染比例分开。Creator 2.4.11 ProgressBar 保留原始值并限制绘制长度；编辑器范围提示不定义运行 setter 钳制。

规则 ID：`cocos-creator.v2-4.runtime.ui-bindings`。草稿节点重挂到弹窗/滚动容器时，独立记录运行路径，复查源索引引用及坐标空间。序列化不活跃与脚本激活分别保留。

参考：[ProgressBar](https://github.com/cocos/cocos-engine/blob/v2.4.11/cocos2d/core/components/CCProgressBar.js)。

<a id="separate-transition-clocks-from-layer-ownership"></a>

### 转换时钟与层所有权分离

规则 ID：`cocos-creator.v2-4.layer.action-boundaries`。

层所有者和转换一起移植。区分加载/打开保护、输入锁、并行动作、回调、逻辑退场及延迟销毁。

读取原时长、z 变化、延迟布局效果。新实例重置初态，复用实例按源保留；回调绑定实例代次，所有者重置时取消待创建。

生成角色区分 body 动作和 root 移动/淡出，每个 spawn 有独立视图。验证重复 action 长帧、自定义帧端点及真实退场；单 tween 或缓存 hide/show 不足以替代。

<a id="validate-scroll-input-and-page-routes"></a>

### 验证滚动输入与页面路由

用真实指针驱动检查行移动、长按、拖拽阈值、子按钮取消和事件消费。内容包装须让事件到达滚动所有者，弹窗不得透传玩法。

逐个检查源菜单目的地，以及可见的空、余额充足、长数值和本地化状态。引擎注入、操作系统交互及设备验收是不同检查，参见[测试指南](../testing.zh-CN.md)。

<a id="reflow-localized-and-dynamic-content"></a>

### 本地化及动态内容重排

规则 ID：`cocos-creator.v2-4.localized.content-reflow`。

NONE Label 赋值后计算内容尺寸；SHRINK 适配字号；RESIZE_HEIGHT 测量换行高度后更新父布局与滚动范围。草稿器保留已保存几何，对运行重排给诊断。

先绑定动态值再测量，保留锚点和原宽度上限。明确方向、resize 模式、缩放及子类型。富文本/颜色解析需要源定义；不要假定浏览器简写或原生适配自动复现 Creator。

<a id="audio"></a>

## 音频

<a id="audio-gates-and-shutdown-evidence"></a>

### 音频门控与关闭证据

规则 ID：`cocos-creator.v2-4.audio.gate-lifetime`。

保留设置变化与播放顺序；声音开关可能禁止自己的反馈，视觉效果设置可能只控制反馈、不控制奖励或其他玩法。

关闭检查：音频节点仍可处理时停止播放，推进待处理帧，退出前释放流引用。测试实际关闭路径并查引擎诊断。无人测试用 Dummy 后端，扬声器输出另验。按编码/后端验证清理，不假定通用延迟。

<a id="commands"></a>

## 命令

```sh
python scripts/dev.py inspect-creator --source /work/creator24-project --output /work/inspection-new
python scripts/dev.py draft-creator2d --source /work/creator24-project --output /work/static-draft-new
```

输出必须新建且位于源/产品之外。保留源哈希、映射及诊断。草稿生成、导入、渲染、源/目标行为比较是不同结果。
