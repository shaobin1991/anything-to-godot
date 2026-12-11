<a id="cocos2d-x-source-inspection"></a>

# Cocos2d-x 源码检查

[English](cocos-source-inspection.md) | 简体中文

源码检查帮助 agent 选择迁移所需的原始上下文。命令整理文本证据，玩法适配由 [skill](agent-skill.zh-CN.md) 与[版本化 API 对照](migration/cocos2dx.zh-CN.md)指导。

```sh
anything-to-godot inspect-cocos2dx --source /games/project --output /ports/context --summary
```

工程须有且只有一棵 `Classes/` 或 `src/Classes/` 树，并有 `cocos2d.h` 引用证据。输出必须新建且独立于源。无需编辑器、编译器、网络或模型。输入限制与失败条件见 [spec 0039](../specs/0039-cocos2dx-source-inspection.zh-CN.md)。

`inspection-report.json` 记录源码摘要、可选的已知引擎版本、文档路径及限定方法候选。`documents/` 保留原始源码、位置、include、类声明、限定标量常量、API／调度提示及资源字面量。源根目录提供 LICENSE 时，将其连同摘要保存为 `SOURCE_LICENSE.txt`。`--summary` 减少 stdout，不删减磁盘证据。

按需读取相关记录及原始声明／调用方。方法候选和提示是词法证据，不是编译器解析结果或完整 AST。未知版本保持未知；宏、模板、继承状态及类内定义可能需要直接读源。检查成功不代表玩法转换或运行验收通过。
