<a id="creator-particle-texture-pixels"></a>

# Creator 粒子纹理像素

[English](0015-creator-texture-pixels.md) | 简体中文

状态：已实现；解码像素与受控图像是独立门槛。

<a id="contract"></a>

## 合约

3.3准备从粒子材质及 `renderer._mainTexture` 收PNG，显式设lossless、关闭自动3D压缩、alpha边缘修复与premultiplied转换。其他格式/消费者走原路径；共享纹理仍用同一配置并保留身份。

`scene-data.json` 的 `texture_imports` 映射 `res://assets/...png` 到参数，编辑器导入前写.import。源只读，新输出。它保留PNG解码值，不复现任意源压缩/预处理/mipmap/sampler。

默认alpha-border可在不改PNG/alpha时改低alpha RGB，故文件哈希不证明导入像素。运行/导出用普通CompressedTexture2D，不是游戏运行时直接读raw PNG。

<a id="verification"></a>

## 验证

目标headless运行 `validate_creator_texture_pixels.gd -- --source SOURCE_PROJECT --output NEW_REPORT.json`。核对每个导入参数及双方RGBA8，报告尺寸、数据和像素哈希；清单为空失败。这里source是含assets的已导入工程，不是外层教程仓库。

图像比较器还哈希实际emitter载入纹理，与固定仓库 `airplane/assets/` 比；缺清单、越界路径、像素或图门槛错均非零，图和像素结果分开。该比较器source仍指外层固定教程。

负对照只改全透明像素RGB、不改alpha，也必须拒绝。原生覆盖11张PNG，IoU>=0.97、前景MAE<=2/255保持不变；像素相同不豁免前景失败，不代表完整特效。

定义：[ResourceImporterTexture](https://docs.godotengine.org/en/4.6/classes/class_resourceimportertexture.html)，尤其 `process/fix_alpha_border`、`process/premult_alpha`、`compress/mode`、`detect_3d/compress_to`。
