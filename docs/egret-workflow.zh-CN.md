# Egret 检查与图片资产

[English](egret-workflow.md) | 简体中文

使用 Python 3.11+ 和含 egretProperties.json、resource/default.res.json 的常规 Egret 5.x 源工程。命令无需安装 Egret 或提供 API key，不执行源码。

```sh
anything-to-godot inspect-egret --source /work/original --output /work/inspection
anything-to-godot convert-egret-assets --source /work/original --output /work/image-assets
```

输出使用源目录外的新路径，已有输出受到保护。检查结果保留资源／分组名称、缺失引用、声明帧率等入口属性、源文件摘要和 TypeScript 类／事件／资源调用文本线索。实现玩法前需继续阅读原始函数和场景构建代码；文本线索不是语法树，也不能证明调用实际执行。

资产转换创建含 Sprite2D 场景和原图副本的可编辑 Godot 工程。打开 project.godot，再打开 sprites/ 下的场景编辑；不指定主场景。asset-report.json 将原名映射到场景。支持 PNG／JPEG 图片及未旋转、使用 PNG 的图集帧；AtlasTexture 保留打包区域、偏移及逻辑尺寸。左上原点的精灵不等于还原了源场景的位置、锚点、遮罩或显示树层级。

检查未转换项：缺失文件、不支持格式／类型、旋转帧和九宫格元数据。这两个资源命令不翻译音效、位图字体、EXML、动画或玩法；支持的静态皮肤使用独立的 [EXML 工作流](egret-exml.zh-CN.md)。空清单可能合法地生成零个精灵。不能为了报告完整而编造替代资产或删掉原版行为。

随后结合 [Egret 映射](migration/egret.zh-CN.md)及迁移 skill 适配源显示树、输入和更新归属。匹配原版实际生效的按帧／按时间行为及启动状态。独立对照原版与目标流程，用户要求修改前保留原版问题。这两个命令不能证明整游戏验证完成。

输出复制可用的根源许可，并单独附工具 MIT 声明；分发前仍需逐组件核对权利。准确限制见[规格 0045](../specs/0045-egret-resource-workflow.zh-CN.md)，验收见[验证要求](examples.zh-CN.md)。
