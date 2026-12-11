<a id="0007--read-only-cocos-creator-project-inspection"></a>

# 0007 只读 Cocos Creator 工程检查

[English](0007-creator-inspection.md) | 简体中文

状态：已实现只读清单，运行迁移独立处理。

<a id="scope-and-contract"></a>

## 范围与合约

`inspect-creator --source PROJECT --output NEW_DIR` 读取3.x的 `package.json` 或2.4.x的 `project.json`、元数据及场景/prefab/材质/动画JSON。旧工程声明 `engine: cocos-creator-js` 和2.4补丁版本，场景用 `.fire`。可共存无关npm包；显式Creator package优先且需验证。

索引UUID/子资源、压缩脚本类ID、类型和引用，保存文档供定点查询。不执行JS/TS、不启动Creator、不改源、不转换API或宣称可运行Godot。2D草稿见 [0027](0027-creator24-scene-draft.zh-CN.md)。

输出版本化 `inspection-report.json`、`assets.json` 和独立文档，保留哈希、未解析UUID及实例覆盖，不猜缺失继承值。拒绝损坏元数据/数组、重复UUID、非法本地引用、源输出重叠、已有目标和路径逃逸；stage成功后发布，不把二进制资产装入报告。

场景/prefab为对象数组，材质/动画可为单对象。JSON<=8MiB，嵌套<=64，清单<=20000文件，这是工具限制不是引擎限制。哈希覆盖package/元数据/文档，不涵盖全部二进制或脚本正文。

退出0仅表示检查完成，未知外部/内置引用仍列出；1输入或I/O失败且无部分输出；2用法错误。无需引擎、模型或网络。

<a id="acceptance"></a>

## 验收

合成夹具覆盖UUID/脚本解码、子资产、覆盖、未知引用、隔离、只读、损坏引用和失败发布。检查固定官方3.3.2教程以提供后续迁移输入，不以清单数量推导转换率。
