# 0035: Unity imported audio PCM inspection

English | [简体中文](0035-unity-audio-pcm.zh-CN.md)

Status: implemented; native regression scoped to Unity 2021.3.45f2 on Windows.

## Contract

`inspect-unity --audio-pcm` optionally reads main AudioClip assets in the selected saved scenes' serialized dependency sets. It uses the installed editor in the existing disposable-copy workflow. The default inspection does not load this optional Audio-module helper or export PCM.

The context report adds `audio_clips`, deduplicated by asset path. Each record identifies the asset and its source hash, native build target, effective importer platform settings, frame count, sample rate, channels and export status. Successful records reference a relative `audio/<guid>-<local-id>.f32` file with a SHA-256 hash. The file contains interleaved little-endian float32 samples without normalization, mixing, resampling or quantization.

Read only clips already using DecompressOnLoad whose data loads synchronously. Do not change importer settings to make a read succeed. Missing importers, unsupported load types, pending/failed loads, unsuccessful GetData, nonfinite samples and clips over 16,000,000 interleaved samples produce explicit unavailable records and no PCM file. Absence of clips is an empty list, not audio parity. The launcher verifies successful PCM receipts (safe relative path, byte count and hash) before publishing.

Source content remains unchanged; existing outputs are never overwritten. Asset licenses continue to apply to decoded data. Mixer graphs/effects, voice envelopes, output-device conversion, runtime-created/streamed audio, subasset clips and audible equivalence are outside this export.

## Verification

Synthetic native regression reads a referenced PCM WAV, checks frames/rate/channels and its exported samples, and requires a referenced streaming clip to remain unavailable.

```sh
python tests/check_unity_sprites.py --unity /tools/Unity --godot /tools/godot --workspace /work/unity-audio
```
 Launcher tests reject escaped, truncated and mismatched-hash receipts and confirm the helper is opt-in. A successful editor read alone does not prove equivalence to a player on another platform or engine version; compare imported samples with the relevant player when fidelity requires it.

Definition: Unity [Audio Clip importer](https://docs.unity3d.com/2021.3/Documentation/Manual/class-AudioClip.html) and [AudioClip.GetData](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/AudioClip.GetData.html).
