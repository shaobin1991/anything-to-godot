<a id="cocos-creator-project-inspection"></a>

# Cocos Creator 工程检查

[English](creator-inspection.md) | 简体中文

检查后，已导入的 Creator 3.3 资产可通过独立[场景生成工具](../specs/0008-creator-scene-draft.zh-CN.md)准备；它展开限定 prefab 并构建目标资产。`inspect-creator` 仅负责只读清单。输入与范围见[官方教程参考记录](validation-inputs.zh-CN.md#creator-airplane)。

```sh
python scripts/dev.py inspect-creator --source /path/to/creator-project --output /path/to/new-inspection
```

Creator 3.x 工程在 `package.json` 声明版本；2.4.x 的元数据支持见 [spec 0007](../specs/0007-creator-inspection.zh-CN.md)。命令需要 Python 3.11+，离线执行，不运行工程脚本、不导入资产、不启动 Creator。源只读，输出必须独立且为新路径。成功表示清单完成，不代表运行迁移。

<a id="output"></a>

## 输出

- `inspection-report.json`：schema、引擎声明、类型统计、脚本压缩类 ID 与路径、未解析资产引用、输入哈希和限制。
- `assets.json`：UUID/子资产索引，含路径、importer、名称和元数据 user data。
- `documents/`：可独立查询的场景/prefab/材质/动画文档，保留原引用和 overrides。继承中缺少的属性不能当作零或空值。

先用报告定位，再查询相关文档或 UUID。工具不自动把全部代码放入 LLM，也不调用模型；检查本身不展平继承、不映射 Godot 组件、不解析编辑器内置资产。未知引用需核对对应引擎内置资源或依赖。

场景实例可覆盖脚本默认值，包括时序、速度和 prefab 内部组件引用。后续转换要保留属性及目标覆盖。结构清单不是行为证明。

<a id="failures-and-reproducibility"></a>

## 失败与复现

损坏 JSON/类型、重复 UUID 所有者、越界本地引用和逃逸路径会在发布输出前失败。限制及退出码见 [spec 0007](../specs/0007-creator-inspection.zh-CN.md)。哈希只覆盖已检查 JSON，不是全部游戏内容摘要；运行转换另做来源固定与资产/许可清单。
