# 应用图标

[English](application-icons.md) | 简体中文

应用身份属于迁移验收范围，需要与场景内 Sprite 分开检查。本文覆盖 Cocos2d-x 3.13.1 的来源检查和 Godot 4.7 配置；其他版本需核对对应导出器。

## 确认来源

先检查平台工程，不要仅按文件名选图。Android 沿 manifest 的 `android:icon` 查找各密度资源，参见[对应版本的 Cocos2d-x 模板](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.13.1/templates/cpp-template-default/proj.android/AndroidManifest.xml)。Apple 工程检查 AppIcon 资产目录，Windows 检查资源脚本及 ICO 引用。如果平台工程缺失，Resources 中的方形图片只能算候选：需目视确认，并记录其平台用途未验证。不能把依赖插件、示例工程的图标当作游戏图标。

优先选择分辨率最高的原始美术，保留源文件只读，将选定图片复制到目标工程。来源路径、哈希及尺寸记录在迁移记录中。放大低分辨率图片不能恢复细节；扁平图标也不能未经审阅就声称已拆成自适应前景、背景或单色图。

## 配置 Godot

设置 `application/config/icon`，即 `project.godot` 的 `[application]` 中的 `config/icon`，指向例如 `res://assets/icon.png` 的工程内图片。

| 显示位置 | 配置与验收 |
| --- | --- |
| 工程及运行窗口 | 配置项目图标；单独检查运行窗口和任务栏，不把编辑器运行按钮当作游戏图标 |
| Windows EXE | 导出预设启用 `application/modify_resources=true`；检查 `application/icon` 覆盖及可能存在的 `application/config/windows_native_icon`。工程图标正确，也可能因未写入 EXE 资源而保留引擎图标 |
| Android 桌面 | 检查 `launcher_icons/*` 覆盖。主图标至少 192×192；自适应前景、背景和可选主题图至少 432×432。安装后检查圆形、圆角方形裁剪 |
| iOS | 检查当前版本的 `icons/*` 覆盖和生成的 AppIcon 目录，包括 1024 像素商店图；设备显示单独验收 |

Windows 可从 PNG/WebP/SVG 自动生成 ICO；手工 ICO 应包含 16、32、48、64、128、256 像素尺寸，才能替换所有默认尺寸。参见 [Windows 图标](https://docs.godotengine.org/en/4.7/tutorials/export/changing_application_icon_for_windows.html)、[Android 图标](https://docs.godotengine.org/en/4.7/tutorials/export/exporting_for_android.html#providing-launcher-icons)、[iOS 导出选项](https://docs.godotengine.org/en/4.7/classes/class_editorexportplatformios.html)。项目图标回退不等于自适应分层或商店美术迁移完成。

## 检查与验证

在源码检出环境中，对工程外的目标项目运行只读检查：

```sh
godot --headless --path /target/Godot --script /tools/anything-to-godot/scripts/check_application_icons.gd -- --source-icon /source/Resources/icon.png
```

可选来源参数检查逐字节复制；经过人工审阅的格式转换可不传此参数。schema-1 JSON 报告项目图标缺失、非方形、来源不一致、Windows 资源写入关闭及预设覆盖路径无效。低分辨率作为警告报告，不代表美术质量合格。这是配置检查，不是图标转换器、完整平台校验或安装显示测试；项目级 ICO/ICNS 覆盖仍需人工检查。配置错误返回 1，`platform_display_verified` 始终为 false。

分别保留原图识别、工程配置、导出包图标资源和安装后系统显示的证据。用新 EXE 文件名或新包版本区分系统图标缓存与旧导出包；不要自动清理用户缓存。原始证据存工程外，缺少高清图作为发布缺口记录。`tests/test_application_icons.py` 的引擎集成测试使用 `GODOT_BIN`，普通离线测试缺少引擎时跳过。
