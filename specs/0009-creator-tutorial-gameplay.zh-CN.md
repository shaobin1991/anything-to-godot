<a id="creator-tutorial-gameplay-profile"></a>

# Creator 教程玩法配置

[English](0009-creator-tutorial-gameplay.md) | 简体中文

外部输入：按[验证输入说明](../docs/validation-inputs.zh-CN.md)配置 `ANYTHING_TO_GODOT_VALIDATION_ROOT`。不捆绑参考游戏和预备玩法模板。

状态：玩法配置已实现；完整游戏验收仍须满足下列检查。

<a id="scope-and-preparation"></a>

## 范围与准备

[官方教程配置](../docs/validation-inputs.zh-CN.md#creator-airplane)将规范 0008 的确定性场景/资产与 agent 编写的玩法移植组合，不是任意 Creator 工程的 TypeScript 翻译器。`scripts/prepare_creator_airplane.py` 校验固定版本包、代码、资产及元数据（244 个文件），要求匹配的 Creator 导入库和检查结果，并生成新的独立输出。

辅助脚本复制带署名的 GDScript 模板及源 MIT 许可，调用指定 Godot 执行导入、场景构建和玩法安装。日志与 `migration-report.json` 区分生成和运行验证。引擎失败时保留诊断，拒绝已有输出，不静默修复或覆盖已编辑目标。产品不捆绑源游戏或编辑器。

<a id="implemented-behavior"></a>

## 已实现行为

- 首次按下启动，之后持续按下射击；保留源拖拽增益并显式转换屏幕 Y。玩法忽略模拟事件，避免触摸再作为鼠标处理；原生 GUI 仍可消费模拟鼠标。
- 保留三种子弹、两种敌人、两种编队、源计时阈值、逐帧移动、十秒模式推进及源随机道具的重复 H 分支。60 FPS 上限匹配预期帧率；低帧率仍像源一样改变每秒位移。
- 原生 Area3D 盒体采用源分组/掩码。源 PhysX 重复碰撞体规避方案改为每角色一个语义触发器，不将摩擦 100 翻译成物理材质。这不是通用刚体转换。
- 对象池分离节点、保留实例状态，场景退出时释放分离节点。延迟接触检查激活代次和当前状态，避免重复命中。除非源代码如此，否则复用不重置源计时器。
- 连接生命、得分、结算、原生重启/返回按钮、原音频流和背景循环。[原生粒子适配器](0010-creator-native-particles.zh-CN.md)绘制火焰、爆炸及背景效果；保真范围以粒子合约和图像检查为准。

<a id="verification"></a>

## 验证

`tests/engine/validate_creator_gameplay.gd` 通过原生视口输入、触摸/模拟鼠标对、重复原生区域接触、池复用、死亡、重启、返回测试目标。使用 Godot 4.6.3 并保留报告；不能替代真机触摸和音频验收。

`scripts/capture_creator_airplane_source.py` 在调用方提供的隔离浏览器中运行独立构建的 Creator 3.3.2 Web 应用，检查源哈希、记录构建 JS 哈希，并用显式参数调用原组件。探针为 `tests/engine/creator_airplane_oracle.js`；Python 脚本需要可选 Playwright，不是核心包依赖。输出必须新建且位于两个输入之外。

`tests/engine/compare_creator_gameplay.gd` 比较 17 组/215 个标量，数值容差 `1e-5`；通过受控目标输入复现记录的随机结果。一个仅源端忽略接触的用例描述后端规避行为，明确不直接比较回调；原生语义接触另有测试。报告用 SHA-256 绑定源 oracle 与目标脚本。单方法调用不能证明完整帧循环或物理等价。

`tests/engine/capture_creator_gameplay.gd` 在 720×1280 捕获菜单、运行、结算。宿主手动推进玩法、显式请求渲染、记录进度并设看门狗；截图本身不是源图像比较。

<a id="remaining-acceptance"></a>

## 尚需验收

解决粒子保真缺口，与源比较动画播放及完整帧顺序，并在相同分辨率下比较布局/渲染。资产再分发审查、权利及署名独立处理。可玩或局部方法比较通过，不代表完整迁移。
