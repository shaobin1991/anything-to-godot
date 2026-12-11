# Native 3D contact-response checks

English | [简体中文](0041-native-contact-response.zh-CN.md)

## Scope

Check GodotPhysics3D 4.6.3 at 60 Hz using isolated equal-mass sphere pairs, without rendering, assets or a source engine. This checks the native side of a physics mapping; it does not establish cross-engine contact equivalence.

Each sphere has radius 0.125, zero gravity/damping/friction and bounce 0.125. Use opposite X velocities of magnitude 1, 3 or 6 with initial center separation 2 or 2.02. Test default shape bias with 16 solver iterations, explicit shape bias 0.2 with 16 iterations, and default shape bias with 32 iterations. Shape bias zero selects the engine default, not zero correction. Read actual server contact/state at the documented [snapshot phase](../docs/migration/cocos-creator-34.md#physics-snapshot-publication).

## Acceptance

All 18 cases must produce a native contact. Equal-mass head-on rebound must match the combined bounce 0.25 within `1e-5`. Changing the tested bias/iteration settings must preserve the first-contact rebound within that tolerance. The low-shape-bias position control must distinguish positional correction from physical rebound; unchanged positions are an invalid control.

`tests/engine/validate_physics_contact_response.gd` takes `--output NEW_ABSOLUTE_JSON`. Require an existing output parent, the stated engine/backend/tick rate and no pre-existing output. Record actual engine version, configuration, first-contact position/velocity, check counts and failures; exit nonzero on failure. Destroy owned bodies before exit and reject runtime errors. Outputs remain outside the checkout.

Broader velocities, unequal mass, oblique impacts, angular/friction coupling, stacks, other backends/versions and complete gameplay require separate checks. A fixed native restitution regression must not overwrite source-dependent compliance or penetration observations.
