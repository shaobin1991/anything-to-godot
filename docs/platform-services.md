# Platform service shells

English | [简体中文](platform-services.zh-CN.md)

Optional pinned AdMob Mediation and Game Center adapters are available through the [standalone tools](standalone-tools.md). The shell below remains independent; migration commands do not automatically wire the adapters. Reserve a small interface and preserve the game's unavailable, success, error and cancellation branches through explicit local simulation. First identify whether the dependency affects core gameplay. Optional service absence can be exercised with a stub; a reward/revive gate needs controlled mock outcomes. Essential simulation or content dependencies remain migration gaps if a shell cannot reproduce them.

## Rewarded video

Copy [ad_service.gd](../src/anything_to_godot/runtime/ad_service.gd) into the target and attach it to a deliberately owned Node. The default backend reports unsupported/unavailable and logs the missing implementation. Opt into MOCK explicitly to test gameplay branches:

```gdscript
var ads = preload("res://ad_service.gd").new()

func _ready() -> void:
    add_child(ads)
    ads.backend = ads.Backend.MOCK
    ads.mock_available = true
    ads.mock_outcome = ads.MockOutcome.COMPLETED

func request_revive() -> void:
    ads.show_rewarded_video("revive", _on_ad_result)

func _on_ad_result(result: Dictionary) -> void:
    if result.reward_earned:
        # MOCK exercises the local reward branch; no real ad was shown.
        revive_player()
    else:
        show_ad_unavailable(result.status)
```

`revive_player` and `show_ad_unavailable` are game-owned integration points, not runtime methods. `is_ad_available("revive")` queries simulated availability; the show call still returns a result when unavailable. MOCK can choose failed/cancelled, and callbacks are deferred. No video is displayed. There is no network, ad provider or platform plugin dependency. The shell is bundled as runtime source; existing migration commands do not automatically add or wire it.

Every result includes `backend` and `simulated`; keep that distinction in diagnostics and migration reports. Bind callbacks to their owning Node, and release the service with its chosen scene/service owner. A persistent service calling a pooled owner needs a caller-side activation guard. Do not treat local mock completion as proof of an ad SDK reward. Godot's [Callable validity](https://docs.godotengine.org/en/4.6/classes/class_callable.html) and [deferred calls](https://docs.godotengine.org/en/4.6/classes/class_object.html#class-object-method-call-deferred) define the target delivery primitives, not source SDK equivalence.

## Integration record and future backend

Record the source SDK/version and calls replaced, whether gameplay is gated, the reserved interface, stub/mock mode and outcomes checked. List the real integration as unimplemented. Preserve source reward/cancel semantics in the game-specific wrapper; do not assume all provider completion callbacks grant a reward.

Trace the active call chain for availability, result handling, displayed state and persistent state. Preserve the source commit point and distinguish a UI update from a stored-state change. Check success, cancellation, failure and duplicate callbacks, including scene exit and owner reuse. Bind provider callbacks and deferred UI tasks to their activation generation so a stale request cannot modify a later interaction. State separately which checks exercise source logic, a local mock or the real provider.

A future real backend should preserve the caller-facing contract while translating the provider's availability, asynchronous playback, error/cancel and verified reward events. It needs its own version/platform scope, notices and real tests. Other services receive interfaces only when encountered; there is no universal SDK router or prebuilt purchase/authentication simulator. See [spec 0021](../specs/0021-platform-service-shells.md) for the exact shell contract.
