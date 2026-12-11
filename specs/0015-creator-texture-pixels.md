# Creator particle texture pixels

English | [简体中文](0015-creator-texture-pixels.zh-CN.md)

Status: implemented; decoded-pixel and controlled rendering validation are separate gates.

## Contract

Creator 3.3 scene preparation collects PNG dependencies from particle materials and `renderer._mainTexture`. For those resources, it writes explicit Godot texture import settings: lossless compression, disabled automatic 3D compression, no alpha-border repair and no premultiplied-alpha conversion. Other texture consumers/formats retain their existing preparation path. A texture shared with another material uses the same declared import settings; resource identity is preserved.

The `scene-data.json` `texture_imports` dictionary maps each `res://assets/...png` resource to these parameters. Preparation writes its `.import` sidecar before the editor import. Source files remain read-only and generation requires independent new output. These settings preserve the decoded source PNG; they do not reproduce arbitrary source-engine compression, preprocessing, mipmaps or sampler settings.

Godot's default alpha-border repair can alter RGB at low-alpha pixels while leaving the copied PNG and alpha channel unchanged. File hashes therefore cannot establish pixel identity after import. Runtime uses ordinary imported `CompressedTexture2D` resources, including on export; loading raw PNGs at game runtime is not the implementation.

## Verification

Run `validate_creator_texture_pixels.gd` headlessly against a prepared target with `-- --source SOURCE_PROJECT --output NEW_REPORT.json`. The validator checks each declared import parameter and compares native texture readback against the corresponding source image after both are decoded to RGBA8. Report dimensions/data equality and both pixel hashes. An empty declaration inventory fails. The source argument is the imported Creator project containing `assets/`, not the enclosing tutorial repository.

The particle image comparator additionally captures RGBA8 hashes from textures actually loaded by emitters. It compares them against the pinned tutorial repository's `airplane/assets/` images. Missing inventories, paths outside the source project, mismatched pixels or failed image gates produce a nonzero result. Reports retain image results separately from texture-pixel results. The comparator's `--source` remains the enclosing pinned tutorial repository.

The offline regression changes RGB in a fully transparent pixel while retaining alpha; the pixel guard must reject it. Native checks cover the pinned tutorial's 11 particle PNGs. Controlled image thresholds remain unchanged: foreground IoU at least 0.97 and foreground RGB MAE at most 2/255. Pixel equality does not waive a failed overlap gate or establish complete particle/game fidelity.

Reference: [Godot 4.6 ResourceImporterTexture](https://docs.godotengine.org/en/4.6/classes/class_resourceimportertexture.html), especially `process/fix_alpha_border`, `process/premult_alpha`, `compress/mode` and `detect_3d/compress_to`.
