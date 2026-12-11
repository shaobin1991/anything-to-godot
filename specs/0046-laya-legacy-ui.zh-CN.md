# 0046：旧版 LayaAir UI 草稿

[English](0046-laya-legacy-ui.md) | 简体中文

<a id="interface-and-scope"></a>

## 接口与范围

`draft-laya-ui --source SOURCE --scene laya/pages/View.ui --source-version 1.7.19.1beta --output NEW` 将一份旧版 .ui 文档适配到共享静态场景生成器，不伪装成 LayaAir 3.x 工程，也不要求 3.x 的 UUID 元数据。目前仅接受声明的旧版本；存在 bin/libs/laya.core.js 时，其 Laya.version 必须一致；核心文件缺失时，明确将版本依据标为用户声明。不执行源引擎或脚本。

读取旧版 type／props／child／compId，规范化已知有限数字字符串，保留唯一组件 ID 和导出变量绑定。从 laya/assets 解析本地 PNG 皮肤，拒绝链接和越界路径。重复 ID、非法属性失败；缺失／不支持的资产和行为产生诊断。草稿附原始 source-ui.json、源摘要和版本依据。

复用现有 Laya 3.x 静态生成器，包括容器、支持的皮肤表现、Clip 区域、源变换和子节点顺序。Button 仅生成初始皮肤，不暗示已还原回调、悬停／按下行为或标签。旧版 Clip 按向上取整切片，使用 AtlasTexture margin 保留末帧留白。解析皮肤／帧尺寸后再计算锚点；显式像素 pivot 独立处理。不提供九宫格、自动布局、容器自动尺寸、动画、脚本或完整字体／布局等价。动画保留在原始输入中并产生诊断。

<a id="output-and-protection"></a>

## 输出与保护

生成 Main.tscn、project.godot、PNG 副本、许可声明及 schema_version 1 的 draft-report.json。报告保留 source_version、source_schema=legacy-ui、目标基线 4.7.2、映射、解析后尺寸／pivot、变量绑定、诊断和 runtime_verification=not_run。生成静态场景不等于行为验收。视口使用根声明的宽高或明确默认值，不重建游戏相机。

源与输出隔离，拒绝覆盖已有输出。临时生成全部成功后才发布；非法输入返回 1。沿用文件／JSON 上限，限制深度 64 及节点数量。存在源许可时复制，并单独附工具许可。不把源引擎或整游戏纳入工具包。

<a id="acceptance"></a>

## 验收

合成检查覆盖数字规范化、不整除 Clip、自动尺寸锚点、显式 pivot、ID／绑定、不支持项诊断、源只读、已有输出保护、版本冲突、非法值和越界路径。共享改动保留现代 Laya 草稿回归。独立原生对照在相同源初始化状态使用原版 View.createView 及实际加载的 Godot 节点，以声明的数值容差比较变换、解析尺寸／pivot、可见性和透明度。不据此声称动画、按钮交互或像素等价。完整输入和运行历史外置。
