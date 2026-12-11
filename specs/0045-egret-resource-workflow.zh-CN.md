# 0045：Egret 资源工作流

[English](0045-egret-resource-workflow.md) | 简体中文

<a id="scope"></a>

## 范围

为常规 Egret 5.x 工程提供可复用的离线上下文和可编辑图片资产。玩法仍由 agent 依据原版代码适配。不执行源码、不下载依赖、不展开 EXML，也不翻译 TypeScript。

<a id="interface"></a>

## 接口

| 命令 | 输入 | 输出 |
|---|---|---|
| `inspect-egret --source SOURCE --output NEW` | 根目录 egretProperties.json、resource/default.res.json，可选 index.html 和 src/ | schema_version 1 的 inspection-report.json，含版本、入口属性、模块、资源、分组、未解析引用、类／调用文本线索及摘要 |
| `convert-egret-assets --source SOURCE --output NEW` | 同一工程、PNG／JPEG 图片及使用 PNG 的 sheet JSON | 可编辑 Sprite2D 场景、原图副本、AtlasTexture 区域／留白、project.godot、inspection-report.json 及 asset-report.json |

源工程只读，源与输出不得互相包含；拒绝已存在的输出及链接／reparse 路径。资源路径必须是相对本地正斜杠路径，不得越级、带查询或片段。全部成功后才提交临时输出；错误返回 1，不发布输出；缺失／不支持资源在报告中明确列出。通用 conversion_available 仍为 false，Egret CLI 状态为 partial。

<a id="asset-semantics"></a>

## 资产语义

资源名称映射为报告键，不直接当作文件路径。图集帧使用“图集名.帧名”，不猜测有歧义的裸子键。保留 x/y/w/h、offX/offY 和 sourceW/sourceH；逻辑尺寸缺省为偏移加打包尺寸。要求像素几何为非负整数，区域位于 PNG 头声明的尺寸内，逻辑画布足以包含裁剪帧。旋转帧和非图片类型报告为未转换。保留原图字节和可用的根许可，另附工具许可。根许可不等于所有资产均可分发。

图片九宫格元数据不会转成 NinePatchRect。生成精灵使用左上原点，不还原源场景的变换和层级。不生成主场景或玩法。空资源清单合法，生成零个图片资产，不表示游戏转换通过。文本线索可能来自注释或未执行代码，不是语法树符号解析。

限制：沿用 JSON／文件数量边界，资源每项 64 MiB、图集尺寸 32768，并限制生成帧数量。只检查 PNG 文件头，不完整解码；原生导入／渲染需另行验证。测试覆盖源保护、偏移、缺失资源、不支持帧／类型、无效几何、版本拒绝、目录隔离及输出保护。运行证据需注明实际 Godot／源版本及覆盖属性，不把资产转换等同于整游戏一致。
