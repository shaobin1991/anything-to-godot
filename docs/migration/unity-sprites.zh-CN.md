# Unity 2021.3：Sprite 渲染

[English](unity-sprites.md) | 简体中文

范围：将 Unity 2021.3 原生场景上下文生成 Godot 4.6 Sprite2D 静态快照。此源码工具独立于 Unidot，不转换玩法。见[合约 0031](../../specs/0031-unity-sprite-draft.zh-CN.md)。

<a id="sprite"></a>

## Sprite

<a id="rect-pivot-and-pixelsperunit"></a>

### rect、pivot 与 pixelsPerUnit

规则：`unity.sprite.pixel-geometry`。依据：official-definition、document-derived 与有界 runtime-observed。实现：有界静态草稿。验证：partial；几何、解码区域检查与视觉验收分开。

Unity 的 [rect](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Sprite-rect.html) 和 [pivot](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Sprite-pivot.html) 使用纹理像素。[pixelsPerUnit](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Sprite-pixelsPerUnit.html) 将像素与源世界单位联系起来。不能把像素轴心当作归一化锚点，也不能假定所有纹理缩放一致。

设 `U` 为每源世界单位对应的目标像素数，`P` 为 Sprite 的 pixels-per-unit。XY 位置转换为 `(U*x, -U*y)`。源文件与导入尺寸一致时，绘制缩放为 `U/P`。导入纹理高度为 `H`，Sprite 矩形为 `(x,y,w,h)`，目标区域为 `(x,H-y-h,w,h)`。[Sprite2D](https://docs.godotengine.org/en/4.6/classes/class_sprite2d.html) 设置 `centered=false`、绘制偏移 `(-pivot.x,pivot.y-h)` 并启用区域裁剪。翻转符号作用于绘制子节点，绕源轴心翻转，与父节点变换分开。尺寸不一致时应用下述逐轴修正。

<a id="texture-and-sub-asset-identity"></a>

### 纹理与子资产标识

通过资产路径及原生依赖中的准确字符串 local ID 找到原始 PNG/JPEG。保留 64 位 ID，不转为 JSON 数值。核对原生源文件清单、纹理/材质哈希和源/导入尺寸。打包 Sprite 和其他图像格式尚未覆盖。复制调用方指定的源许可声明；原始资产仍适用各自条款。图像按原始字节复制，不转码。

<a id="textureimporter"></a>

## TextureImporter

### GetSourceTextureWidthAndHeight

规则：`unity.sprite.source-import-size`。依据：official-definition、document-derived 与有界 runtime-observed。验证：几何及少量解码采样；缩放/过滤后的外观仍未验证。

[GetSourceTextureWidthAndHeight](https://docs.unity3d.com/jp/2021.3/ScriptReference/TextureImporter.GetSourceTextureWidthAndHeight.html) 提供独立于导入纹理的原始尺寸。原始尺寸为 `(Ws,Hs)`，导入尺寸为 `(Wi,Hi)` 时，令 `rx=Ws/Wi`、`ry=Hs/Hi`。区域 X/宽度及轴心 X 乘 `rx`，区域 Y/高度及轴心 Y 乘 `ry`；绘制缩放 X/Y 分别除以相同比例。保留原图时仍能保留导入后的世界几何，包括两轴比例不同的情况。不能直接把源图像像素当作导入 Sprite 的像素单位。

`texture_resolution_differences` 记录两套尺寸。不复现原生缩放核和压缩。JPEG 解码舍入、颜色配置、EXIF 方向及完整图像外观需要另行验收。原生夹具覆盖 64×32 JPEG 导入为 32×16；离线检查还覆盖 X/Y 不同比例。

<a id="transform"></a>

## Transform

### localToWorldMatrix

规则：`unity.sprite.planar-basis`。依据：document-derived 与有界 runtime-observed。世界 XY 基向量列 `(a,c)`、`(b,d)` 转为目标列 `(a,-c)`、`(-b,d)`。保留完整平面仿射基，可保留父变换产生的旋转、负缩放和剪切，不使用世界欧拉角及 lossyScale 重建。非平面基尚未覆盖。扁平快照不复现原始层级或动态世界 Z。Unity [flipX](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/SpriteRenderer-flipX.html) 只影响渲染，应将符号应用到图像子节点，不当作源变换或碰撞体变化。

<a id="spriterenderer"></a>

## SpriteRenderer

<a id="drawmode-sorting-visibility-and-material"></a>

### drawMode、排序、可见性与材质

只生成 Simple 绘制、无 mask/祖先 SortingGroup，并符合下述有界内置 shader 设置的草稿。保留原生启用/激活可见性、颜色与翻转状态。原生 `HasPropertyBlock` 在默认材质夹具中也可能为 true，不能仅凭它判断用户覆盖。受影响渲染器 ID 记录在 `unconverted_property_blocks`，不转换 property block 内容。按原生排序层值和 sorting order 排序。同值时使用层级顺序作为确定性占位；源相机距离排序仍未解决。纹理过滤/压缩、颜色空间与光栅化需要视觉检查。

<a id="material"></a>

## Material

<a id="color-and-spritesdefault-settings"></a>

### color 与 Sprites/Default 设置

规则：`unity.sprite.material-tint`。依据：official-definition、document-derived 及原生属性传递检查。渲染后的 shader 等价仍未验证。

Unity [Material.color](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Material-color.html) 表示材质主颜色，通常对应 `_Color`。[SpriteRenderer Color](https://docs.unity3d.com/2021.3/Documentation/Manual/class-SpriteRenderer.html) 提供顶点着色。对识别出的内置 `Sprites/Default` shader，将两者逐通道乘积写入 Sprite2D.modulate。这证明颜色输入的传递，不证明混合、gamma 或任意 property block 等价。不复制或翻译 Unity shader 代码。

识别原生内置 shader 资产标识，不只看名字。允许统一 Tint、单位 UV 缩放/零偏移、标准透明队列 3000、默认隐藏渲染颜色/翻转值、无材质纹理覆盖且无像素对齐的材质资产。不覆盖外部 alpha 采样；采样关闭时的 `ETC1_EXTERNAL_ALPHA` 关键字不产生 alpha 适配。其他关键字或设置明确列为遗漏。保留材质资产对应关系并核对依赖哈希。未知 shader 不能因同名而获得支持。

<a id="camera"></a>

## Camera

<a id="orthographicsize-rect-and-worldtoviewportpoint"></a>

### orthographicSize、rect 与 WorldToViewportPoint

规则：`unity.camera2d.orthographic-frame`。依据：official-definition、document-derived 与有界 runtime-observed。验证：partial，仅覆盖投影与静态可见性。

Unity [Camera.orthographicSize](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Camera-orthographicSize.html) 是半高。参考视口高度为 `H`、源半高为 `S`、目标单位为 `U` 时，[Camera2D.zoom](https://docs.godotengine.org/en/4.6/classes/class_camera2d.html) 为 `(H/(2*S*U), H/(2*S*U))`。位置转换为 `(U*x,-U*y)`，平面旋转取负；设置 `ignore_rotation=false`，不使用平滑、拖拽或限位。源 [WorldToViewportPoint](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Camera.WorldToViewportPoint.html) 使用左下角为原点的归一化坐标，参考屏幕点为 `(width*v.x,height*(1-v.y))`。

草稿命令加 `--camera` 启用。原生上下文检查接受 `--width`/`--height`（默认 1280/720，各为 1–8192）。工具在临时渲染目标上按此明确宽高比采样投影，不渲染、不进入 play mode，也不代表观察到了运行游戏的分辨率。生成工程使用相同参考视口。改变宽高比或运行时相机行为后需要重新验收。

要求恰好一个激活正交相机、完整归一化视口、标准投影/视图/宽高比、无原渲染目标、世界缩放为一、朝向 +Z；支持平面 Z 旋转。其他模式失败，不发布近似结果。将源图层掩码及非负近远裁剪范围应用到静态 Sprite 可见性。复制纯色清屏值；其他清屏模式/天空盒仍明确列为缺口。不实现动态剔除、多相机合成、UI 投影或完整渲染图像等价。

<a id="tool"></a>

## 工具

可选[参考 UI/文本快照](unity-ui.zh-CN.md)需要在原生检查及草稿命令中都加 `--ui`。这是受控 Overlay 布局，字体与运行时缺口另行记录。可与 Sprite/相机组合，也可用于纯 UI 场景。

先生成新的[原生场景上下文](../external-engine-assets.zh-CN.md#inspect-unity-gameplay-context)，再从源码发行包执行：

```sh
python -B scripts/draft_unity_sprites.py --source /source/unity-project --context /ports/unity-context/unity-context.json --scene Assets/Main.unity --output /ports/static-sprites --workspace /work/sprite-draft --units 100 --notice LICENSE
```

输出和工作目录须与源、上下文及产品独立。已有目标会被拒绝。输出包含 `Sprites.tscn`、纹理及 `sprite-draft-report.json`，记录渲染器/相机对应关系、遗漏和未转换组件类型。在 Godot 编辑器中打开场景查看；不加 `--camera` 时，普通启动取景不代表源画面。明确保留 `static_draft`、`behavior_verified=false` 和 `visual_verified=false`。成功和失败后均清理临时内容。

原生几何检查使用编辑器创建的双 Sprite PNG 及缩小导入的 JPEG、非中心轴心、父级旋转/非均匀缩放、子级负缩放、渲染器翻转和 Tint 材质资产。`tests/engine/check_unity_sprites.gd` 将实际 Godot 绘制边界与原生 `SpriteRenderer.bounds` 对照，并将 canvas 变换后的点与原生相机投影对照（容差 0.002 目标像素），检查传递的 Tint 数值。脚本需要生成工程，并以用户参数传入匹配的原生上下文和报告路径。相机检查包含平移、Z 旋转和静态图层可见性。错误轴心、zoom 和 Tint 对照必须失败。不覆盖玩法、遮罩、同序重叠或完整图像。

```sh
python -B tests/check_unity_sprites.py --unity /tools/Unity --godot /tools/godot --workspace /work/native-sprite-check
```

可选运行器会创建自己的微型源夹具，执行原生检查与草稿生成，再用 headless Godot 导入，要求失败对照被检测出来。PNG 解码采样使用每通道 0.005 容差，有界 JPEG 夹具为 0.01；只验证选定解码区域，不代表通用解码器或渲染等价。像素采样通过资产路径与 local ID 的组合标识匹配。需要已安装的引擎，不下载依赖。只保留最新证据，临时内容自动清理。
