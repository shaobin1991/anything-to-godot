# Validation project requirements

English | [简体中文](examples.zh-CN.md)

Validation games and reference ports are external inputs. Their manifests identify source URL/revision, files and hashes, engine versions, licenses, configuration and expected behavior. See [external validation inputs](validation-inputs.md).

Generate targets into a fresh external directory. Preserve source inputs and attribution. Store logs, screenshots, native builds and comparison reports outside the checkout. Temporary probes and one-off experiments also remain external.

Reusable tests belong in `tests/`; small synthetic parser and protocol fixtures belong in `tests/fixtures/`. Tests state their conditions, assertions and unchecked scope. Installing dependencies, importing assets, launching a scene and matching player-visible behavior establish different claims.

Compare source and target with aligned settings and recorded inputs. Include boundary and negative controls. Report unsupported behavior, intentional differences and failed gates explicitly. A runnable reference profile does not establish general engine conversion or complete visual equivalence.

## Public showcase requirements

Showcase examples should have public source, explicit licensing and a verifiable migration scope.

Only games with an explicit open-source license are eligible for the public example collection. A public repository without a license is not sufficient. Pin the upstream revision and link its license; retain the original copyright and license text in redistributed source and builds. See [GitHub's licensing guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository) and [third-party notices](third-party.md).

Before publishing a case, inventory the files actually distributed, including fonts, images, models, audio, shaders and native plugins. Record each component's source, applicable license, required notices and modifications. Check separate asset and dependency terms rather than assuming the repository's root license covers every file. Resolve unclear permissions by excluding or replacing the component with a documented, permitted alternative, or obtaining permission. Screenshots and videos also require review of the content they show.

A case page identifies the original project and author, pinned revision, target engine, tool-generated and agent-authored work, checks performed and remaining differences. Describe it as an independent migration example; do not imply upstream endorsement. Keep technical acceptance separate from permission to publish.

Web demos and downloadable builds include an accessible credits/license page and the applicable full license texts with the distributed artifacts. Meet any source-availability or other obligations of their actual licenses. The tool's MIT license does not replace upstream terms. Review the final export inventory, including bundled engine/runtime components, before publication. Games, exports and review evidence remain outside the product checkout.

Play the [Web gallery](https://shaobin1991.github.io/anything-to-godot-examples/) or open the editable Godot ports in the [examples repository](https://github.com/shaobin1991/anything-to-godot-examples). See the [reference collection](validation/showcase-expansion.md) for pinned originals and verification scope. Their complete target projects are not included in the package; a reference port does not establish a general gameplay converter for its engine.
