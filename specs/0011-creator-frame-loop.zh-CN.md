<a id="creator-frame-loop-comparison"></a>

# Creator 帧循环对照

[English](0011-creator-frame-loop.md) | 简体中文

状态：限定开场、受控战斗及模式/道具推进验证，不是全游戏验收。

<a id="controlled-combat-scenario"></a>

## 受控战斗

`--scenario combat` 将开场延长至480固定帧，覆盖射击/释放、原生接触加分、五次受击死亡、结算及第360帧重启。源必须真实到达game over，不能注入伤害/死亡。同时采集HUD及血迹/爆炸可见性。

加载引擎前装随机包装，仅在GameManager.createEnemyPlane的直接randomRangeInt调用范围启用，按固定build调用栈识别；粒子等随机不干预。每次出生两次受控调用，新页面完整重跑状态及随机带，目标精确消费、不多不少。范围为两敌类型和中线接触，不涵盖任意种子、后续模式/道具、设备或完整画面。

源在组件运动后解触发，目标延迟Area3D信号不能令对象多走一步。参考配置运动后用原生形状查询，保留几何/过滤与代次保护，不替换碰撞结果或引入第三方求解器；只覆盖受测默认单线程。

scheduleOnce首tick初始化，池所有者禁用时暂停，重启可保留待完成延迟；区分新/已完和中断计时器。坐标用double累计，外部或pool/show改position后重新同步。

<a id="mode-and-prop-progression-scenario"></a>

## 模式与道具推进

`--scenario progression` 运行1500帧跨两个真实十秒模式回调。经原UI拖拽移到安全道，接近道具时追逐。记录源处理器产生的事件并原样回放，不能直接设位置/生命/子弹/道具/碰撞。采集combination、bullet type，源必须包含两次切换和真实H拾取。

随机包装另限制GameManager.update阵型决策和createBulletProp选择，保留caller/frame/ratio并重复源状态和随机带，粒子不变。该场景特定左道个体、两阵型及H后M，不代表任意输入/随机；目标仍精确消费。

循环回调首调度tick初始化并在组件后执行，新道具当tick不移动。float32 native候选可能“接触”而double仍分离；仅对identity basis/parent盒，按原scalar位置和序列化中心/尺寸过滤分离候选，保留精确相接及真重叠。这不是碰撞枚举或求解器替代，不覆盖变换盒或native漏检。

<a id="opening-contract"></a>

## 开场合约

默认源3.3.2以1/60显式director tick运行48次，走原按压/释放/拖拽处理器，不逐个手调玩法update。新页面重复一致后与Godot自动_process固定60Hz比。结束在遇敌前，不能替代战斗/设备/画面验收。以新菜单起步，不能gameOver重置而改变隐藏文字和动画。

`director.getDeltaTime()` 为cached game-loop时间，不是手动tick参数；仅诊断，不参与该字段等值。检查实际update次数及玩法计时符合1/60，不能重命名成精确模拟delta。

比较玩家位置/生命、分数、射击/计时、背景及有序子弹/敌人。数值容差2e-5单位/秒，结构/数量/bool/string精确。报告失败、哈希、范围和双方错误；源只读，新输出在双方工程之外。

背景在GDScript scalar float中保留JS double累计，每帧一次写Vector3。直接逐帧累加Vector3.z会反复float32舍入，改变轨迹甚至wrap帧。
