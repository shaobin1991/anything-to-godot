# Cocos2d-x to Godot: 2D physics

English | [简体中文](cocos2dx-physics.zh-CN.md)

Scope: Cocos2d-x 3.17.2 / Chipmunk 7.0.1 to Godot 4.6.3 / GodotPhysics2D. These are version-scoped recipes, not automated API replacement rules. Prefer Godot's existing capabilities; investigate units, geometry, configuration and solver behavior before considering another library. Evidence comes from the [official scene validation project](../validation-inputs.md#official-physics).

## Selecting the implementation

Start with the native Godot body, shape, query or joint matching the required behavior. Before replacing a backend, compare source and target units and axes, scaled collision geometry, mass and inertia, gravity, damping, material combination rules, collision layers/masks, fixed timestep and solver settings. Use the same initial state and input sequence and identify the first differing physics tick. Separate contact-event timing, body state and rendered position when diagnosing an apparent mismatch.

Prefer matching configuration, then a bounded adapter using the native solver. If a required capability remains absent, evaluate an existing Godot-compatible library before translating source library code. Record the capability gap, configuration already compared and remaining behavioral differences. Similar class names or a visual mismatch alone do not establish that a library port is necessary.

## World — PhysicsWorld

### setGravity / step

ID: `cocos2dx.physics.world-step`. Relation: configuration plus integration recipe. Verification: `partial`.

[Cocos implementation](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/physics/CCPhysicsWorld.cpp) defaults to gravity `(0,-98)`. [Godot settings](https://docs.godotengine.org/en/4.6/classes/class_projectsettings.html#class-projectsettings-property-physics-2d-default-gravity) default to a downward magnitude of 980. For one source coordinate unit per target pixel, configure 98 and invert Y. Do not assume a universal meters-to-pixels conversion. Disable target default damping when the source has none and compare identical fixed timesteps.

Chipmunk advances position before velocity; Godot's ordinary integration uses updated velocity. Under constant gravity, this creates a per-step position difference of `gravity * dt²`. The [bounded body adapter](../validation-inputs.md#official-physics) corrects that displacement in [RigidBody2D._integrate_forces](https://docs.godotengine.org/en/4.6/classes/class_rigidbody2d.html#class-rigidbody2d-private-method-integrate-forces) when no contacts are reported. Enable contact reporting; applying the correction while supported by a surface can cause jitter. At a new rebounding contact, the adapter also compensates gravity applied before restitution using the tested pair coefficient. This is a constant-gravity, uniform-material recipe, not equivalence for arbitrary forces, damping or constraints.

## Bodies — PhysicsBody

### createCircle / createBox / createEdgeSegment

ID: `cocos2dx.physics.shapes`. Relation: native Godot shapes and body configuration. Verification: `partial`.

Use [RigidBody2D](https://docs.godotengine.org/en/4.6/classes/class_rigidbody2d.html), static bodies and collision shapes as appropriate. Inspect dimensions after source node scale, shape offsets, source edge border/radius and body type. A source circle created with radius 8 and node scale 2.6 has a final radius of 20.8; visual size alone does not establish collision size.

### setMass / material

ID: `cocos2dx.physics.material`. Relation: parameter translation with preserved derived state. Verification: `partial`.

[Cocos body code](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/physics/CCPhysicsBody.cpp) allows an explicit mass without recomputing the existing moment. Godot's automatically computed inertia must not silently replace it. For a scaled uniform-density circle, inspect `I = density * PI * radius⁴ / 2`, then preserve the observed source moment if mass was overridden separately.

Chipmunk multiplies the two material friction/restitution values; [Godot PhysicsMaterial](https://docs.godotengine.org/en/4.6/classes/class_physicsmaterial.html) uses different combination rules. For the tested pair with source values 0.5 on both shapes, a target friction of 0.25 and non-absorbent bounce of 0.125 on each shape reproduce the intended pair coefficients. This is not a general per-material mapping: arbitrary source pairs may require different handling. Validate both impact and resting contact; matching coefficients alone does not match solver timing.

## Contacts — EventListenerPhysicsContactWithBodies

### onContactBegin

ID: `cocos2dx.physics.one-way`. Relation: partial native alternative. Verification: `partial`.

For a source platform contact callback accepting only the downward-facing collision normal, a [one-way collision shape](https://docs.godotengine.org/en/4.6/classes/class_collisionpolygon2d.html#class-collisionpolygon2d-property-one-way-collision) can implement upward passage and landing from above. Determine shape orientation and collision ownership first. This does not translate arbitrary per-contact callbacks. Contact lifecycle, retention, solver penetration bias and impulse timing still differ between backends; retain quantified mismatches instead of claiming equivalence from a landing test.

## Joints — PhysicsJointPin

### construct / setMaxForce

ID: `cocos2dx.physics.drag`. Relation: combination recipe. Verification: `partial`.

The Cocos joint is a Chipmunk pivot. Godot [PinJoint2D](https://docs.godotengine.org/en/4.6/classes/class_pinjoint2d.html) has similar topology, but [PhysicsServer2D](https://docs.godotengine.org/en/4.6/classes/class_physicsserver2d.html#enum-physicsserver2d-jointparam) explicitly documents that GodotPhysics ignores `JOINT_PARAM_MAX_FORCE` for pin joints. Setting the parameter is not proof it constrains the solver.

The [current adapter](../validation-inputs.md#official-physics) retains the native point constraint and bounds its anchor demand using the picked-point effective mass matrix, angular inertia and maximum impulse `max_force * dt`. The configured bias is 0.15 at 60 Hz, matching the [Cocos joint wrapper](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/physics/CCPhysicsJoint.cpp), rather than assuming the underlying library default. This adds a local controller, not another physics engine. Retain separate pointer IDs and destroy anchor and constraint on release, cancellation and focus loss. The recorded center-drag path is compared; off-center, simultaneous constraints and forces during sustained collisions need further checks before claiming a general force-limit guarantee.

## Validation method

Compare recorded state at actual physics ticks, not rendered frames or elapsed wall-clock time. Godot may run several physics steps in one rendered frame while catching up; use `--fixed-fps 60` for the 60 Hz trace and assert consecutive `Engine.get_physics_frames()` values. A screenshot capture must not advance the source simulation before the image is read. Separate rendering capture from simulation recording.

[Trace comparison](../../scripts/compare_physics_traces.py) rejects missing/non-finite or misaligned frames and reports both position and velocity errors with explicit tolerances. A one-frame impact mismatch can have a small position error and a large instantaneous velocity error. It must remain visible in the report. Use the [validation guide](../validation-inputs.md#official-physics) for source provenance, reproduction and remaining player-experience checks.
