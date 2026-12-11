<a id="0002-cocos2d-x-code-created-board-game-reference"></a>

# 0002：Cocos2d-x 代码创建棋盘游戏参考

[English](0002-cocos2dx-2048-code-mvp.md) | 简体中文

状态：已实现，限定于固定版本的参考配置，不是通用 C++ 翻译器。

<a id="inputs-environment-and-rights"></a>

## 输入、环境与授权

来源为 [dzzhyk/2048_Game-Cocos2d-x](https://github.com/dzzhyk/2048_Game-Cocos2d-x)，固定 commit `136e44d521f836a1f96351e433d275b1ab86c2c8`。保留其 MIT 许可和作者声明。源 README 要求单独安装 Cocos2d-x，但未固定准确引擎版本；验证配置使用 3.17.2，不将其称为已确认的原始引擎版本。

按[外部输入合约](../docs/validation-inputs.zh-CN.md)配置 `ANYTHING_TO_GODOT_VALIDATION_ROOT`。参考游戏与预备玩法模板另行提供。目标为 Godot 4.6.3，使用 GDScript 在运行时创建 Control 节点。

该配置覆盖代码定义的经典模式，不复制来源不明的 test.ttf、图片或音频。使用 Godot 默认字体，保留中文文案及卡片颜色；源音频、精确字体外观和完整后台暂停/恢复等价不在已验收范围内。

<a id="behavior-contract"></a>

## 行为合约

- `migrate-sample cocos2dx-2048 --source DIR --output NEW_DIR` 校验选定源码和 LICENSE 的 SHA256 后，生成独立 Godot 工程和迁移报告；拒绝源版本不符。
- 输出必须尚不存在，且与源目录互不包含。保护人工编辑；先校验再写入，只清理本次操作创建的中转内容。
- 提供经典模式菜单、4×4 棋盘及两张初始卡片、方向移动、单次合并、计分/最高分，以及仅有效移动后生成卡片。无路可走时保存记录并重开。
- 源 `table[row][column]` 的 row=0 位于底部，目标布局翻转 Y。保留 `endX+50` / `endY+50` 手势判断及其短手势偏置；方向键和 R 重开是报告中明确说明的桌面扩展。
- 达到 2048 不终止游戏，源实现允许继续合并。在配置验收范围内保留源 1.5 秒过渡行为。
- 相同 seed 不代表跨引擎随机序列相同。算法对照使用固定棋盘并禁用生成；完整流程另查卡片生成数量和值域。

<a id="implementation-boundary"></a>

## 实现边界

参考由 agent 编写的 GDScript 模板实现。CLI 校验源版本、组装模板、输出报告并隔离目录；生成时不解释任意 C++，也不调用模型。

该配置未实现可编辑菜单/棋盘场景资产、修改后输入的增量迁移或其他游戏的自动转换。

<a id="acceptance"></a>

## 验收

1. 离线 CLI 检查拒绝缺失/变更的源文件、已存在输出及目录重叠；验证源字节不变和输出可复现。
2. 执行 Godot 解析与运行，检查菜单进入、初始化、输入、移动、合并、计分、无效移动、结束、重开和隔离的最高分持久化。
3. 抽取四个真实源移动函数，配合最小 Card 容器编译。边界与生成棋盘逐一对照状态、分数增量、变更标记和结束判定；这证明算法行为，不代替原引擎运行。
4. 在声明的 Cocos 配置中运行原版。原引擎事件/渲染检查与 C++ 算法对照分开；未做的视觉、触摸及音频检查明确保留。
5. 声明导出应用通过时，执行可选[导出验收工具](../docs/testing.zh-CN.md#exported-reference-acceptance)，包括正常用例、故意改错输入和普通启动控制。

<a id="reference-documentation"></a>

## 参考资料

[参考实现说明](../docs/validation/cocos2dx-2048.zh-CN.md)记录源/目标位置、语义、已知差异与有界检查；[验证输入](../docs/validation-inputs.zh-CN.md#cocos2dx-2048)定义来源与复现方式。参考结果和配方均不扩大自动转换范围。
