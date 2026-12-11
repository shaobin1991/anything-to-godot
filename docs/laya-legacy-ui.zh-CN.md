# 生成旧版 LayaAir UI 草稿

[English](laya-legacy-ui.md) | 简体中文

用于含旧版 .ui 页面和 laya/assets 下本地 PNG 皮肤的 LayaAir 1.7.19.1beta 工程。通过独立的版本／格式适配层复用 [3.x 工作流](laya-inspection.zh-CN.md)的静态场景生成器。

```sh
anything-to-godot draft-laya-ui --source /work/original --scene laya/pages/View.ui --source-version 1.7.19.1beta --output /work/ui-draft
```

输出使用源目录外的新路径。用 Godot 4.7.2 打开 project.godot，检查 Main.tscn。报告将原始组件 ID、导出变量映射到节点路径；接入玩法前阅读诊断。原始数据保留为 source-ui.json，不执行源码。

图片及初始 Button／Clip 皮肤保留支持的尺寸、变换和子节点顺序。自动图片／帧尺寸在锚点偏移之前解析。stateNum 等数字字符串只在已知数字字段中解析；非法值直接失败，不猜测。已有输出及人工场景改动受到保护。

草稿不还原按钮事件／状态、动画、九宫格、动态布局、仅图集提供的皮肤、脚本和字体度量。这些需对照原版适配并检查真实两端行为。空表现或未支持项应明确报告，不用成功的空实现替代。

依据原版引擎元数据核对声明版本。存在常规路径的核心文件时，工具拒绝冲突版本；缺失时，报告注明版本由用户声明。报告的 not_run 表示本次命令只执行生成，即使另行维护的参考检查已通过，也不会假称本次运行做了原生验收。准确合约见[规格 0046](../specs/0046-laya-legacy-ui.zh-CN.md)。
