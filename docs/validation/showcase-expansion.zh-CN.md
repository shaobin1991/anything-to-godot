# 六类源引擎参考案例

[English](showcase-expansion.md) | 简体中文

本案例集包含六类源引擎的 13 个参考项目：Cocos Creator 三个，其余各两个，涵盖游戏、教程和官方交互示例。全部案例已[公开部署，可在线试玩](https://shaobin1991.github.io/anything-to-godot-examples/)；Godot 工程、来源清单及构建流程在[独立案例仓库](https://github.com/shaobin1991/anything-to-godot-examples)维护，不随工具安装包分发。案例由 agent 配合限定范围的工具适配，不代表通用玩法转换能力。

## 固定来源

| 源引擎 | 原作固定版本 | 在线试玩 |
|---|---| --- |
| Cocos2d-x | [2048](https://github.com/dzzhyk/2048_Game-Cocos2d-x/tree/136e44d521f836a1f96351e433d275b1ab86c2c8) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/cocos-2048/) |
| Cocos2d-x | [BlockGame](https://github.com/josue-lopes/BlockGame/tree/e380a5ec47de0166d3205cb2b27f9170b63e7297) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/cocos-blockgame/) |
| Cocos Creator | [FlappyBird](https://github.com/Ade0408/FlappyBird/tree/91653b12158962b61eb8292413dd5b876610869e) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/creator-flappy/) |
| Cocos Creator | [官方飞机教程](https://github.com/cocos/cocos-tutorial-airplane/tree/2aa02adc51144327a163356f019a77560eb04460) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/creator-airplane/) |
| Cocos Creator | [Star Catcher](https://github.com/iakud/star-catcher/tree/534c8ce4df87a3fc89ec161f5b2f08f9afa40f8c) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/creator-star-catcher/) |
| Unity | [TicTacToe](https://github.com/kadzyly/TicTacToe/tree/542ad1a79c2322e113b7c851b15c10b2a1b08d9a) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/unity-tictactoe/) |
| Unity | [Pong](https://github.com/enessfk/pong-game/tree/908c5313a2943835b16bfc219e9e873904fafaf4) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/unity-pong/) |
| Unreal Engine | [PingPong](https://github.com/rbmoman/pingpong/tree/b79906391a11bdc1e88078581cae512bdf4cad8f) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/unreal-pong/) |
| Unreal Engine | [Tetris](https://github.com/Marron510/UnrealTetris/tree/65a85b85bdf399382d7b2116fff324dfaae086a3) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/unreal-tetris/) |
| LayaAir | [Official snake sample](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/samples/2d/InputDevice_GluttonousSnake.ts) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/laya-snake/) |
| LayaAir | [HitMole](https://github.com/victorruan/HitMole/tree/6084c875362f67b6866a636ba2d249617fe72384) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/laya-hitmole/) |
| Egret | [Snake](https://github.com/barrychen38/snake/tree/700c8ffdbced02d8e185cdd42168cbc7a85adbbf) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/egret-snake/) |
| Egret | [Finger Guess](https://github.com/chenyinkai/egret-games/tree/e541ba79f25f8968d8f32c877d0abab5b9810b51/fingerGuess) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/egret-finger-guess/) |

上述源项目根许可均为 MIT；具体文件和依赖的分发权仍需逐组件核查。分发移植结果时，保留源码版本、引擎版本、许可与资产声明。

<a id="verification-boundaries"></a>

## 验证边界

飞机教程使用 Creator 3.3.2 的已导入资源与独立参考配置，准备方式见[外部输入](../validation-inputs.zh-CN.md#creator-airplane)，检查与未完成验收见[玩法合约](../../specs/0009-creator-tutorial-gameplay.zh-CN.md)。历史对照结果仍按各自记录的范围解释；公开案例集另有覆盖全部 13 个项目的 Web Release 导出及浏览器交互检查，见[案例构建与验证](https://github.com/shaobin1991/anything-to-godot-examples#verify-and-deploy)。

- 可编辑工程、成功导出、实际输入、规则对照及完整原生引擎执行是不同证据。案例记录明确其版本、输入、检查范围、未确认项及源／目标差异，不用单次通过代表整款游戏等价。
- Creator 旧版或 Laya 1.x 案例不会扩大 Creator 2.4／Laya 3.x 工具的自动转换范围。Egret 资源工具提供限定检查／图片资产，参考玩法仍由 agent 适配。
- 部分原生规则使用未改写的源函数和声明过的替身环境对照，不能据此声称完整 Unity／Unreal 运行、物理或渲染一致。
- 字体替换、物理后端差异、桌面模拟传感器、未接入的在线服务及未验证的硬件行为需保留在案例边界中。源交互示例没有胜负或重开流程时，不自行补玩法。

<a id="external-records-and-distribution"></a>

## 获取与分发

工具安装不提供这些游戏或它们的原生引擎。复现时需取得表中固定版本的源码，按所选工作流准备依赖，并独立验证目标。具体游戏的差异不能直接推广为通用 API 规则。

公开分发前遵循[案例发布要求](../examples.zh-CN.md#public-showcase-requirements)，逐组件核对资产、字体、音频及运行时许可。技术验收不等于发布许可；工具的 MIT 许可不替代上游条款。
