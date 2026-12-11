# Legacy Cocos Creator mappings

English | [简体中文](cocos-creator-legacy.zh-CN.md)

Scope: Creator 1.0.1 application-managed Chipmunk behavior and Godot 4.6.3. These recipes are separate from Creator 2.4/3.x asset conversion.

## Physics — directly managed Chipmunk space

### Space.step — force and position phases

ID: `cocos-creator.legacy.cp.free-flight-phase`. Verification: `verified-in-scope` for the free-flight fixture in [spec 0025](../../specs/0025-chipmunk-motion-phase.md).

The observed source advances position using incoming velocity, then updates velocity with gravity. Align units, Y direction, damping and step size before comparing states.

For that no-contact case, native RigidBody2D with `custom_integrator=true` and a gravity update inside `_integrate_forces` reproduces the force phase. The [RigidBody2D contract](https://docs.godotengine.org/en/4.6/classes/class_rigidbody2d.html#class-rigidbody2d-property-custom-integrator) defines the override; the fixture establishes the checked phase. Contacts and variable dt require separate verification.

### Collision callbacks — event and removal phases

ID: `cocos-creator.legacy.cp.contact-phase`. Evidence: `runtime-observed` source behavior. Target contact adaptation is unimplemented in the product.

Preserve callback phase, display-state dependencies and post-step mutation. A source callback can emit an effect from a node's preceding display position while the physics state has already advanced. Keep visual rotation separate from body rotation.

Verify native contact-signal timing before using it as a callback replacement. Native [Shape2D queries](https://docs.godotengine.org/en/4.6/classes/class_shape2d.html#class-shape2d-method-collide) can support an explicitly coordinated event phase, but need independent ordering and membership checks.

Align material combination rules separately: Godot [PhysicsMaterial](https://docs.godotengine.org/en/4.6/classes/class_physicsmaterial.html) adds/subtracts bounce and selects friction according to its flags. Numeric coefficient equality alone is insufficient. Contact response, simultaneous events and removal are acceptance requirements in [spec 0026](../../specs/0026-creator-legacy-contact-lifecycle.md).

## Input — keyboard listeners

### Press/release — source state overrides

ID: `cocos-creator.legacy.input.key-overrides`. Evidence: `runtime-observed` on the source fixture; target implementation is unverified.

A controller that sets angular speed on each press uses last-pressed semantics. If releasing either direction clears speed, native axis polling would change the behavior while another key remains held. Preserve those transitions explicitly.

Read limits, rates, barrel dimensions and shot transforms from source configuration. Distinguish the sprite's visual angle from the physics body's angle. [Spec 0026](../../specs/0026-creator-legacy-contact-lifecycle.md) supplies the source probe.

## Ownership — node and independent body

### Node.destroy — external physics lifetime

ID: `cocos-creator.legacy.node.destroy-physics-owner`. Evidence: `runtime-observed` on the source fixture; target implementation is unverified.

Node retirement and independently managed physics-body retirement are separate operations. Preserve the source destruction boundary and deferred invalidation. Inspect later collisions before coupling a target rigid body's lifetime to its visual node.

This applies to the fixture's application-managed space, not every Creator physics component. Intentional repairs to source ownership behavior must be recorded as behavior changes.
