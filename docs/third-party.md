# Third-party code and external assets

English | [简体中文](third-party.zh-CN.md)

Anything to Godot is distributed under the [MIT License](../LICENSE). This license covers the project's own work; third-party components and source-game materials retain their applicable terms and notices.

Record source URL, fixed revision, files, integration method and applicable notices for reused code. Preserve copyright and license notices when material is copied or distributed. Code, textures, models, audio, fonts and SDKs can have different terms; one project-level notice does not establish rights for every asset.

## Included Godot helper

The version-scoped color adapter uses approximation coefficients from Godot 4.6.3's [GLES tonemap helper](https://github.com/godotengine/godot/blob/4.6.3-stable/drivers/gles3/shaders/tonemap_inc.glsl), with an independently implemented inverse lookup. The Godot copyright and MIT permission notice are retained in [GODOT_LICENSE.txt](../src/anything_to_godot/runtime/GODOT_LICENSE.txt) and copied into generated Creator projects. The notice covers that reused helper. Compensation is scoped to Godot 4.6.3 Compatibility with the tested unshaded/default-tonemap setup.

## External reference projects

The [Unity/Unreal asset helper](external-engine-assets.md) uses caller-supplied or managed downloaded Unidot/UnrealToGodot copies. Their code is not vendored in this product. The [third-party inventory](../THIRD_PARTY_NOTICES.md) retains original license texts and distinguishes distributed helpers from optional tools. Generated projects retain notices, dependency hashes and any staging compatibility patch. Source-project and asset rights remain separate from these tool licenses.

Game sources, assets and prepared gameplay templates are not bundled. Fixed revisions and input layout are described in [external validation inputs](validation-inputs.md). External templates and generated outputs retain their source notices. Preparation helpers check source hashes and copy corresponding notices; they do not grant additional redistribution rights.

Creator editor/runtime terms are separate from a tutorial game's license. Callers supply compatible tools and source projects. The product does not bundle engine SDKs, editors, captured fonts or source-game asset collections.
