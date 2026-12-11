<a id="optional-captured-label-glyphs-and-static-text"></a>

# 可选文本字形与静态文字采集

[English](0013-creator-label-fonts.md) | 简体中文

状态：限定采集/字体准备已实现，范围外排版另验。

`capture_creator_label_fonts.py --web WEB --source PINNED_SOURCE --browser BROWSER --output NEW` 先验源哈希，再采教程3.3.2六个plain单行系统label。查询canvas元数据，用Canvas2D栅格原字符和0–9，保留fractional advance、baseline、canvas/content高度及四幅整字图。拒绝未知风格/范围，记录源/build/probe及文件哈希。不复制字体二进制/SDK实现；栅格再分发权单独核对，当前用于本地验证。

`prepare_creator_airplane.py --label-fonts BUNDLE ...` 为可选，不给则保留系统字体。核对bundle版本/源身份、basename文件清单、哈希、字符覆盖及有限有界度量。六label路径、文本、字号、内容高均匹配，只把bundle数据复制进独立新输出。

使用原生FontFile，不做文本引擎；规范化fractional advance、baseline偏移和字形尺寸，行高与canvas高度分开。打包前持久化规范字体，否则外部.fnt可能重载原整数度量。保留CLAMP和字符换行，不插省略号；该选项禁用顶点像素吸附以保留小数UI位置。

受测bitmap后端按font units舍入advance，使用1024定点units及原生fractional fixed-size scaling，改cache尺寸前保留真实atlas矩形。验证运行载入资源、UV及可见像素，元数据不足。CLAMP先居中完整child文本块再裁剪，不能仅居中完整可见行。限定wrap/raster检查不证明任意文本像素一致。

四个常量label用TextureRect整图且保留Label/text，编辑文本切回采集字形、恢复原串再用整图；动态分数用原生数字字形。新字符需重采或系统字体。多行源、rich text、任意文字整形、平台/scale及完整视觉不在该配置范围。

验证菜单/开局、十位换行夹具及接触game-over，数字夹具不是玩法分数证据。保留原图门槛，检查运行字体度量、数字、静动切换、裁剪/wrap/配置。缺失或错bundle必须失败，不改源、不覆盖输出。
