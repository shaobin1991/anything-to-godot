# 0035：Unity 导入音频 PCM 检查

[English](0035-unity-audio-pcm.md) | 简体中文

状态：已实现；原生回归范围为 Windows 上的 Unity 2021.3.45f2。

## 合约

`inspect-unity --audio-pcm` 可选读取所选已保存场景的序列化依赖集合中的主 AudioClip 资产，使用现有一次性副本流程和已安装的编辑器。默认检查不加载这个依赖 Audio 模块的可选辅助程序，也不导出 PCM。

上下文报告增加按资产路径去重的 `audio_clips`。每项记录资产及源文件摘要、原生构建目标、实际生效的平台导入设置、帧数、采样率、声道数和导出状态。成功记录引用相对路径 `audio/<guid>-<local-id>.f32` 并包含 SHA-256 摘要。文件为交错排列的小端 float32 采样，不归一化、不混音、不重采样、不量化。

只读取已经使用 DecompressOnLoad 且数据能同步加载的片段；不为读取而改变导入设置。缺少导入器、不支持的加载类型、加载未完成/失败、GetData 失败、非有限采样以及超过 16,000,000 个交错采样的片段均生成明确的不可用记录，不输出 PCM。没有片段时列表为空，不代表音频等价。启动器发布结果前验证成功 PCM 记录的安全相对路径、字节数与摘要。

源内容不变，不覆盖已有输出。解码数据仍受资产许可证约束。本导出不覆盖混音器图/效果、声部包络、输出设备转换、运行时创建/流式音频、子资产片段及可听结果等价。

## 验证

合成原生回归读取被引用的 PCM WAV，检查帧数、采样率、声道数和导出采样，并要求被引用的流式片段保持不可用。

```sh
python tests/check_unity_sprites.py --unity /tools/Unity --godot /tools/godot --workspace /work/unity-audio
```
启动器测试拒绝逃逸路径、截断数据和摘要不符的记录，并确认辅助程序为显式可选。编辑器读取成功不能证明其他平台或引擎版本的播放器等价；需要保真时应与相应播放器的导入采样对照。

定义：Unity [Audio Clip 导入器](https://docs.unity3d.com/2021.3/Documentation/Manual/class-AudioClip.html) 与 [AudioClip.GetData](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/AudioClip.GetData.html)。
