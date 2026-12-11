<a id="0006--official-rigid-body-physics-scene-migration"></a>

# 0006 官方刚体物理场景迁移

[English](0006-official-physics.md) | 简体中文

外部输入需设置 `ANYTHING_TO_GODOT_VALIDATION_ROOT`，见[输入合约](../docs/validation-inputs.zh-CN.md)。游戏及模板不随产品附带。

状态：交互场景与限定检查已实现，完整体验等价未建立，见[范围](../docs/validation-inputs.zh-CN.md#official-physics)。

<a id="scope-and-inputs"></a>

## 范围与输入

迁移官方Cocos2d-x3.17.2的 `PhysicsDemoOneWayPlatform` 及 `tests/cpp-tests/Classes/PhysicsTest` 必要辅助。这是测试应用内的完整交互场景，不是整个测试套件。固定tag、哈希、资产和声明。目标Godot4.6.3/GDScript。

<a id="behavior-contract"></a>

## 行为合约

保留源960x640布局、向下98单位/s²重力、y=50地面、中心200x50静态平台，球初始在中心减(0,50)、向上150单位/s；从下穿过平台，从上落地。保留精灵缩放、形状和材质意图，提供拖拽与debug显示。独立宿主只替换测试导航，宿主变化另记。

生成核对哈希、使用独立新输出、报告未知行为及后端差异，拒绝已有目标。预备移植由agent编写，不是自动C++转换，也不能从单模板宣称支持双迁移模式。

<a id="acceptance-and-evidence"></a>

## 验收与证据

用实际Cocos引擎运行源，保留原方法及明确的测试宿主改动。Godot执行导入和交互/自动检查，记录初始几何、固定步、穿越、落地、拖拽清理及可用时截图。接触法线与Godot单向碰撞是需验证的限定替代，不预设求解器可互换。

现有固定步361记录含按下/移动/释放；位置回归门槛0.5像素，限定原生适配后通过。它不取代整体验收；严格同帧速度和更广设备/交互仍有缺口，报告中保留，见[物理映射](../docs/migration/cocos2dx-physics.zh-CN.md)。

可运行或“能落地”不能证明体验等价。量化差异，没做的视觉/真机/手动验证注明未做。导航套件不在范围，玩法、布局和物理交互不能静默省略。
