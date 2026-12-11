<a id="0036-layaair-3x-project-inspection"></a>

# 0036：LayaAir 3.x 工程检查

[English](0036-laya-inspection.md) | 简体中文

<a id="contract"></a>

## 合约

`inspect-laya --source PROJECT --output NEW_DIRECTORY` 离线清点 LayaAir 3.x 工程，不执行脚本或启动编辑器。要求根目录恰有一个声明 3.x 版本的 `*.laya` JSON 对象，并存在 `assets/`。检查 `assets/`、`src/`、`settings/`，不扫描生成的引擎、library、node_modules 或构建目录。

输出包含 `inspection-report.json`、`assets.json` 和可单独读取的场景/预制体解析文档。保留原始属性、运行时/脚本 UUID、序列化资源引用和源哈希。未解析引用表示未知，不能直接判定资产缺失。脚本仅做文本清点，不解析或转换行为。

清点 `.meta` UUID、`.ls`、`.lh`、`.lprefab`、脚本路径及含启动场景的设置。重复 UUID、损坏 JSON、不支持的声明版本及不安全路径均失败，不发布输出。文件数上限 20,000，每个解析 JSON/脚本上限 8 MiB，序列化遍历深度上限 64。检查范围内拒绝符号链接和 reparse point。源与输出不可互相包含，拒绝已有输出，在输出父目录暂存并原子发布。失败后清理工具拥有的暂存目录。

<a id="acceptance-and-limits"></a>

## 验收与限制

用小型合成输入验证 UUID/运行时解析、未解析引用、源不变、版本/歧义错误、损坏/超大/过深数据、路径重定向及输出保护。通过独立于当前目录的真实 CLI 验证入口。独立提供的 3.1.4 和 3.4.1 工程检查与离线夹具测试分别记录。

不调用模型或网络，不导入资产、展开预制体、生成场景或翻译玩法。LayaAir 1.x/2.x 及非 UUID 外部引用方式需要单独合约。检查成功只代表清点完成。

`scene_open_candidates` 记录文本形式的 `Laya.Scene.open("path.ls")` 调用及行号；`unlisted_scene_candidates` 将已知场景与 BuildSettings 的启动／包含场景比较。提示可能匹配注释，无法解析别名和动态路径，不构成完整依赖图，也不自动修改导出配置。
