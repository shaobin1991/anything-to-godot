# Third-party notices

English | [简体中文](THIRD_PARTY_NOTICES.zh-CN.md)

anything-to-godot's own code uses the [MIT License](LICENSE). Third-party material retains its copyright, license and required notices. An integration listed here does not mean its converter, editor or SDK is bundled. Tool licenses do not grant rights to source games, assets or external editors. Project names identify compatibility and do not imply endorsement.

## Distributed material

The optional scene-trace collector loads the scene-session API from a caller-supplied Godot Agent Engine checkout. Its engine/API code and binaries are not bundled or downloaded by this integration. Godot and the Agent layer retain their upstream MIT licenses and copyright notices; preserve those notices when distributing those components.

| Component | Role and preserved notice |
|---|---|
| Godot 4.6.3 helper | Version-scoped rendering coefficients; original MIT notice in src/anything_to_godot/runtime/GODOT_LICENSE.txt |
| Cocos2d-x 3.13.1 particle adaptation | Particle semantics and random generator; original notices in src/anything_to_godot/runtime/cocos_particles/PARTICLE-NOTICE.txt |
| Cocos2d-x 3.16 motion streak adaptation | Fast-mode point aging and strip geometry; original notices in src/anything_to_godot/runtime/cocos_particles/MOTION-STREAK-NOTICE.txt |
| Cocos2d-x 3.17.2 interval-clock adaptation | Finite action timing semantics; original MIT notice in src/anything_to_godot/runtime/COCOS_ACTION_NOTICE.txt |
| External converter license documents | The unchanged MIT texts below accompany the dependency metadata and local compatibility-patch reference; converter implementations are obtained separately |

## Optional external converters

| Tool | Pinned source | License and handling |
|---|---|---|
| Unidot Importer | [V-Sekai/unidot_importer, 9719eaa2c5ac10c6444800913a06f28934f4dc34](https://github.com/V-Sekai/unidot_importer/tree/9719eaa2c5ac10c6444800913a06f28934f4dc34) | [Original MIT notice](licenses/unidot-MIT.txt); retained copyright includes Lyuma and contributors, lox9973, Hector Martin and Godot contributors |
| UnrealToGodot | [vortechU/UnrealToGodot, fb4f8cf1fe1021ae3762762f8ad68f36b0228d3b](https://github.com/vortechU/UnrealToGodot/tree/fb4f8cf1fe1021ae3762762f8ad68f36b0228d3b) | [Original MIT notice](licenses/unreal-to-godot-MIT.txt); copyright 2026 Yazan Albeetar |

Managed acquisition downloads exact archive revisions into an external cache and checks archive, extracted-tree and license hashes. It preserves the complete upstream archive rather than substituting this summary for original notices. The source helper copies backend code and its original license into the generated project, alongside EXTERNAL_TOOL_NOTICE.txt and the generation report.

The Unidot orthographic-camera compatibility change is applied only to the working copy. The report records the original dependency hashes, rule ID and modified-file hash. It does not claim the upstream project includes our change. Intentional caller-supplied tool variants use their own accompanying terms and are not verified as the managed pin merely because they share a directory name.

Unity, Unreal Engine, Godot executables, FBX converters, native SDKs and source-game assets are supplied independently under their own applicable terms. Listing or downloading a converter does not license these separate components or make them part of this distribution.

The Unidot nested-sequence parser patch is likewise staging-only, recording original dependency and modified-file hashes; it is not claimed as an upstream fix. Unity package inspection exports identity and hashes without distributing or converting package source; editor and package terms remain separate.
