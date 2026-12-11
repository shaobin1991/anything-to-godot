# Cocos2d-x foundation mappings

English | [简体中文](cocos2dx-foundations.zh-CN.md)

Scope: Cocos2d-x **3.17.2**, Godot **4.6/GDScript**, with platform/backend supplied by the project. Pinned headers below are official declaration/documentation fallbacks; the `v3x` manual/API describes the 3.x family, not every patch. Each `cocos2dx.foundations-*` entry has basis **official-definition + document-derived**, implementation **proposed**, verification **unverified**. Referenced existing API entries retain their own narrower states. Minimum-check names refer to [the shared contracts](foundations.md#minimum-validation-contracts); the proposed recipes have no runtime acceptance.

## Runtime

### Application and Director

ID: `cocos2dx.foundations.entry`. Definitions: [ApplicationProtocol declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/platform/CCApplicationProtocol.h), [Director declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/base/CCDirector.h), [Godot SceneTree](https://docs.godotengine.org/en/4.6/classes/class_scenetree.html).

Application startup/background/foreground callbacks and Director scene management serve different roles. Map the initial scene to `application/run/main_scene`, per-scene setup to an explicit root script, and shared services to deliberately selected Autoloads. Godot runs its SceneTree loop; do not call the old `mainLoop` from `_process`. Map scene-stack push/pop to a retained-state stack only if the source uses it; changing scenes alone does not reproduce it. Check ENTRY, including one-time initialization and background handling.

### Scheduler and updates

ID: `cocos2dx.foundations.loop`. Definitions: [Scheduler declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/base/CCScheduler.h), [Godot processing](https://docs.godotengine.org/en/4.6/classes/class_node.html).

Source scheduled updates have priority; scheduled callback `repeat` means `repeat + 1` invocations. Use `_process(delta)` for frame-driven work and `_physics_process(delta)` for fixed-step work only after checking the source phase. Use Timer or an accumulator with explicit initial delay, count, pause policy and cleanup. A Timer name match does not establish ordering or catch-up behavior. Keep frame-based source formulas frame-based unless a time-based change is requested. Check LOOP and callback cancellation on scene exit.

## Scene and display

### Node and View coordinates

ID: `cocos2dx.foundations.space`. Definitions: [Node transform/anchor declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCNode.h), [Godot Node2D](https://docs.godotengine.org/en/4.6/classes/class_node2d.html), [Godot Control](https://docs.godotengine.org/en/4.6/classes/class_control.html), [Godot 3D coordinates and metric scale](https://docs.godotengine.org/en/4.6/tutorials/3d/introduction_to_3d.html).

Source positions are parent-relative; anchor-relative points, content size, design resolution and physical pixels are distinct. Determine a basis, length scale and origin per space before converting positions, dimensions, velocities or gravity. A root point can use `(x,H-y)` only under an explicitly aligned bottom-left to top-left 2D convention; this is not a nested-rectangle or 3D rule. Record the source 3D convention rather than inferring it from the target. Godot 3D's meter convention does not establish a source point-to-meter factor. Existing `cocos2dx.node.position` remains unverified. Check SPACE, including nonzero anchors and parent scale/rotation.

### Node hierarchy

ID: `cocos2dx.foundations.tree`. Definitions: [source scene graph and z-order](https://docs.cocos2d-x.org/cocos2d-x/v3/en/basic_concepts/scene.html), [Godot CanvasItem](https://docs.godotengine.org/en/4.6/classes/class_canvasitem.html).

Preserve parent transforms separately from source local/global draw order. Map UI to Control and 2D/3D world objects to Node2D/Node3D; choose canvas layers and z ordering explicitly. Serialization ownership and runtime parentage are separate in Godot. Detach, pool and destroy are separate operations; use the existing [Node API entries](cocos2dx.md#node). Check TREE, including negative/positive order and reparenting without a world-pose jump.

### Sprite display

ID: `cocos2dx.foundations.display`. Definitions: [Sprite declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCSprite.h), [Godot Sprite2D](https://docs.godotengine.org/en/4.6/classes/class_sprite2d.html), [AtlasTexture](https://docs.godotengine.org/en/4.6/classes/class_atlastexture.html).

Map a source frame to a texture region plus its trim, original size, pivot and rotation metadata. Sprite2D centering/offset or a composed UI rectangle must reproduce the source anchor. Preserve filtering, alpha, tint and clipping. An atlas texture rectangle alone does not reconstruct trimmed or rotated frames. Check DISPLAY with an asymmetric image and border markers, including the viewport edge.

### Label

ID: `cocos2dx.foundations.text`. Definitions: [Label declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCLabel.h), [Godot Label](https://docs.godotengine.org/en/4.6/classes/class_label.html).

Distinguish TTF, system-font and bitmap-font sources. Map string and alignment to Label, rich markup to an explicit RichTextLabel conversion, and font assets to imported target fonts. Preserve bounding box, line spacing, outline, fallback and intended overflow; equal nominal font size does not prove equal metrics. Follow [existing Label entries](cocos2dx.md#label), whose visual equivalence is unverified. Check TEXT and font redistribution terms.

### Widgets and layout

ID: `cocos2dx.foundations.ui`. Definitions: [Button state textures](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/ui/UIButton.h), [Godot Control layout/input](https://docs.godotengine.org/en/4.6/classes/class_control.html).

Map controls by behavior: Button/TextureButton for stateful activation, containers for computed layout, NinePatchRect for suitable scale-nine panels and clipping controls for scroll/mask behavior. Derive anchors/offsets from the source rectangle. Preserve press/release timing and input interception separately from appearance. A container controlling a child can overwrite a manually assigned rectangle. Check UI and INPUT; do not globally replace every source Node with Control.

### Sprite3D

ID: `cocos2dx.foundations.model`. Definitions: [Sprite3D model declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/3d/CCSprite3D.h), [Godot MeshInstance3D](https://docs.godotengine.org/en/4.6/classes/class_meshinstance3d.html).

Source model containers can include meshes, materials and skinning. Use an importable interchange asset or a separately validated decoder, then construct Node3D/MeshInstance3D and required animation/skeleton components. Renaming `.c3b` to a Godot extension is not conversion. Preserve units, winding, normals, material slots and bind/rest poses when present. Unsupported model features require a specific adapter or a reported gap. Check MODEL before evaluating lighting differences.

### Camera

ID: `cocos2dx.foundations.camera`. Definitions: [Cocos 3.x Camera API](https://docs.cocos2d-x.org/api-ref/cplusplus/v3x/d6/d2b/classcocos2d_1_1_camera.html), [Godot Camera3D](https://docs.godotengine.org/en/4.6/classes/class_camera3d.html).

The source exposes orthographic/perspective projections and camera masks. Map 2D camera movement to Camera2D where appropriate, and 3D views to Camera3D. Derive FOV axis, aspect policy and orthographic extents; preserve near/far and layer meaning rather than copying mask bits blindly. Godot allows one current 3D camera per viewport; simultaneous source views may require separate viewports/composition. Check CAMERA by projected landmarks, not screenshots alone.

## Animation

### Actions and animation

ID: `cocos2dx.foundations.animation`. Definitions: [Cocos Actions](https://docs.cocos2d-x.org/cocos2d-x/v3/en/actions/), [Godot Tween](https://docs.godotengine.org/en/4.6/classes/class_tween.html), [AnimationPlayer](https://docs.godotengine.org/en/4.6/classes/class_animationplayer.html).

Infer a script-driven Tween for procedural property changes and AnimationPlayer/AnimatedSprite2D for appropriate authored tracks or frame animation. `MoveTo` is absolute; `MoveBy` is relative. Sequence/parallel composition needs explicit target steps, duration, easing curve and callback order. A source action template/clone is not a reusable completed Godot Tween: create a fresh, owner-bound tween for each run. Verify repeats, interruption and removal; similarly named easing functions need sampled curve comparison. Check ANIMATION, including color/opacity normalization and rotation units.

## Files and communication

### FileUtils and UserDefault

ID: `cocos2dx.foundations.save`. Definitions: [FileUtils writable-path and file APIs](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/platform/CCFileUtils.h), [Godot file paths](https://docs.godotengine.org/en/4.6/tutorials/io/data_paths.html), [FileAccess](https://docs.godotengine.org/en/4.6/classes/class_fileaccess.html).

Separate packaged reads (`res://`) from saves (`user://`). Map small settings through the existing [UserDefault recipe](cocos2dx.md#userdefault); use explicit JSON/binary serialization for structured saves. Preserve key defaults, encoding, numeric types, flush timing and failures. Search-path resolution and source save formats need an explicit path/schema mapping or importer. Godot serialization is not automatically compatible with source files. Check SAVE, including a fresh process and a previous-version save.

### HttpClient and WebSocket

ID: `cocos2dx.foundations.network`. Definitions: [HttpClient declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/network/HttpClient.h), [WebSocket delegate](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/network/WebSocket.h), [Godot HTTPRequest](https://docs.godotengine.org/en/4.6/classes/class_httprequest.html), [WebSocketPeer](https://docs.godotengine.org/en/4.6/classes/class_websocketpeer.html).

Map HTTP method/headers/body and completion to a request owner; preserve transport result separately from HTTP status. A single HTTPRequest is not a concurrent-request pool. WebSocketPeer requires polling; preserve text versus binary messages, close/error paths and the server protocol. Cancel or disregard callbacks for destroyed owners. Match timeout units, TLS, authentication and export permissions for the actual platform; do not replace an existing wire protocol with Godot multiplayer RPC. Check NETWORK against a controlled endpoint.

## Ownership and assets

### Ref and CPP ownership

ID: `cocos2dx.foundations.memory`. Definitions: [Ref retain/release/autorelease](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/base/CCRef.h), [Godot node deletion](https://docs.godotengine.org/en/4.6/tutorials/scripting/nodes_and_scene_instances.html), [RefCounted](https://docs.godotengine.org/en/4.6/classes/class_refcounted.html).

Source Ref objects use reference counts and autorelease-pool boundaries; other C++ values may use RAII or explicit ownership. Map scene objects to Node ownership with explicit `queue_free`, and suitable shared data to Resource/RefCounted. `remove_child` does not destroy an object. Godot reference-counted cycles need explicit breaking/weak references. Translate ownership intent rather than retaining `release` calls against every target object. Check MEMORY, pooled callbacks and non-Ref dependencies separately.

Shared ownership also preserves mutable object identity. Two copied `std::shared_ptr` values can refer to the same object; replacing them with independent coordinate/value records loses that alias. Keep a shared Resource/RefCounted object, or explicitly reconcile every dependent record before evaluating callbacks or terminal conditions. Minimum check: mutate through one owner, observe through another, then remove/reuse the object and repeat. This is a document-derived ownership recipe, not an implemented alias-analysis converter. See the [shared_ptr definition](https://learn.microsoft.com/en-us/cpp/standard-library/shared-ptr-class?view=msvc-170).

### TextureCache

ID: `cocos2dx.foundations.asset`. Definitions: [TextureCache declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/renderer/CCTextureCache.h), [Godot ResourceLoader](https://docs.godotengine.org/en/4.6/classes/class_resourceloader.html), [Resource](https://docs.godotengine.org/en/4.6/classes/class_resource.html).

Source loading/cache removal and target resource ownership differ. Map imported resources through load/ResourceLoader; use `load_threaded_request`, status checks and completed retrieval when an asynchronous contract is needed. Releasing a cache entry is not freeing every user. Drop explicit long-lived owners when unloading and retain shared resources still in use. Preload, loaded resource and instantiated nodes are different stages. Check ASSET; file paths and subresource identities need a manifest mapping.

## Rendering and simulation

### SpriteBatchNode and performance

ID: `cocos2dx.foundations.render`. Definitions: [SpriteBatchNode 3.x](https://docs.cocos2d-x.org/api-ref/cplusplus/v3x/dd/d2f/classcocos2d_1_1_sprite_batch_node.html), [Godot AtlasTexture](https://docs.godotengine.org/en/4.6/classes/class_atlastexture.html), [MultiMesh](https://docs.godotengine.org/en/4.6/classes/class_multimesh.html), [GPU optimization](https://docs.godotengine.org/en/4.6/tutorials/performance/gpu_optimization.html).

A source batch node groups compatible sprites sharing a texture. Preserve the image, draw order, blend/material state and clipping, then evaluate shared textures/materials and target batching for the selected renderer. A shared atlas does not guarantee one draw call. MultiMesh is an instancing alternative for suitable repeated geometry, with whole-object culling and behavioral constraints; it is not a sprite-parent replacement. Record frame time, draw calls and memory at fixed settings; no speedup is claimed. Check RENDER before applying pooling, LOD or instancing.

### Particles

ID: `cocos2dx.foundations.particle`. Definitions: [ParticleSystem modes and position types](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCParticleSystem.h), [Godot CPUParticles2D](https://docs.godotengine.org/en/4.6/classes/class_cpuparticles2d.html), [ParticleProcessMaterial](https://docs.godotengine.org/en/4.6/classes/class_particleprocessmaterial.html).

Distinguish source gravity/radius modes and free/relative/grouped position behavior. Derive emission capacity/rate, duration, angle units, curves and space mapping to native CPU/GPU particles. A radius/orbit behavior may need a bounded adapter; material support does not prove identical integration. Do not apply Creator-specific seed or prewarm observations to Cocos2d-x. Check PARTICLE using asymmetric textures and moved/scaled parents.

### Physics

ID: `cocos2dx.foundations.physics`. Use the canonical [Cocos2d-x physics mappings](cocos2dx-physics.md) and their source/target references. PhysicsWorld/PhysicsBody semantics map to native Godot bodies/shapes plus measured configuration differences; an API-level match does not establish solver equivalence. Align units, scaled geometry, mass/inertia, damping, material combination, masks, fixed step and callback phase first. Do not translate a physics library before demonstrating a native capability gap. Check PHYSICS; existing platform/drag results remain partial.

### Input

ID: `cocos2dx.foundations.input`. Definitions and existing scope: [EventListenerTouchOneByOne / Touch](cocos2dx.md#eventlistenertouchonebyone-and-touch), [Godot Input](https://docs.godotengine.org/en/4.6/classes/class_input.html).

Infer event-driven `_input`/`_unhandled_input` or GUI handling according to consumption and ownership. Keep pointer IDs, cancellation and coordinate conversion explicit. Polling global Input state is not equivalent to consuming an event in a control. Check INPUT and source listener priority before changing dispatch behavior.
