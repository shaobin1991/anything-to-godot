<a id="layaair-inspection-and-static-drafts"></a>

# LayaAir 检查与静态草稿

[English](laya-inspection.md) | 简体中文

使用离线工具准备 LayaAir 3.x 迁移。工具清点源证据，生成支持范围内的静态显示结构，由 agent 适配玩法及未解决功能。Python 3.11+ 即可运行，不启动 LayaAir、不安装引擎、不联网或调用模型。

```sh
anything-to-godot inspect-laya --source /games/project --output /ports/inspection
anything-to-godot draft-laya2d --source /games/project --scene assets/Scene.ls --output /ports/static-draft
```

输出必须是源工程外的新目录。工具保留源文件，拒绝已有输出。输入需含一个根目录 `*.laya` 元数据文件、`assets/`，以及可选的 `src/`、`settings/`。LayaAir 1.x/2.x 布局不同，不在覆盖范围。

<a id="inspection-evidence"></a>

## 清点证据

`inspection-report.json` 记录声明版本、设置/启动场景、脚本、序列化类型、资源引用、未解析 UUID 和源哈希。`assets.json` 将 UUID 映射到文件及元数据，包含脚本类 ID。解析后的场景/预制体分别保存在 `documents/`，让 agent 按需读取节点或脚本，不必将整个工程放进上下文。脚本符号列表仅是文本提示，不是解析后的调用图。

未解析 UUID 可能指向引擎内置资源或外部依赖。有元数据也不证明文件存在，需检查 `file_exists`。清点不展开预制体覆盖、不解码二进制动画或执行导入脚本。见[规范 0036](../specs/0036-laya-inspection.zh-CN.md)。

<a id="static-scene-output"></a>

## 静态场景输出

草稿包含原生 `Main.tscn`、`project.godot`、引用 PNG 副本、检查结果和 `draft-report.json`。源 ID 映射给出目标节点/内容路径及原属性，目标基线为 Godot 4.6.3。变换包装节点将轴心/锚点偏移与绘制几何分开，保留子节点顺序。

静态表示覆盖 Scene/View/Box/Sprite 容器、Image、Clip、Button 初始皮肤、简单 ProgressBar 填充和纯 Label/Text；文字需验证字体和基线。运行时脚本、动画、输入回调、布局约束、九宫格、自定义节点及预制体展开仍需诊断和适配。占位容器只保留树中位置，不实现未知节点的行为。

Clip 取整按版本处理：3.1.4 对按数量切帧使用向上取整，3.4.1 使用向下取整。旧版帧超出图集时，通过边缘留白保留逻辑尺寸。未验证版本遇到不能整除的帧网格会拒绝处理，不猜测。见[规范 0037](../specs/0037-laya-static-draft.zh-CN.md)及 [LayaAir 映射](migration/layaair.zh-CN.md)。

<a id="native-builds-and-acceptance"></a>

## 原版构建与验收

验证原版时使用独立安装的官方工具。[LayaAir CLI](https://github.com/layabox/layaair-cli)提供模板创建、Web 构建和预览命令。运行时及工程保留在工具仓库外，分别固定 CLI 和引擎版本：用新版 CLI 编译旧工程不证明旧引擎兼容。

适配草稿后，核对原版与目标的入口流程、交互、状态、定时器和资源生命周期。逻辑使用 headless，图像使用已确认不显示窗口的路径。生成、原生导入、执行和行为比较分别记录。真实音频/设备和资产再分发另行验收，工具的 MIT 许可不替代源工程及素材条款。

原生导出前检查 `scene_open_candidates` 和 `unlisted_scene_candidates`：代码中的场景跳转可能指向未列入 BuildSettings 的资源，动态跳转仍须另行检查。静态草稿报告还保留重名导出变量绑定；连接控件前应核对所选运行时的最终绑定。Clip 的负值／越界初始索引不在草稿支持范围内。
