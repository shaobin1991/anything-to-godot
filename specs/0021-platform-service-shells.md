# Platform service shells

English | [简体中文](0021-platform-service-shells.zh-CN.md)

Status: rewarded-video stub and explicit local mock; real SDK integration is not implemented.

## Scope

External platform services use a reserved interface while gameplay migration proceeds. Classify their impact: optional presentation, a gameplay gate/reward, or an essential dependency. Preserve the caller's branch and completion contract. A gameplay-critical library is not made equivalent by replacing it with an empty method; retain an explicit migration gap when a shell cannot exercise the required behavior.

Do not add real ads, purchases, analytics, authentication or other service SDKs as part of this shell. The first implementation is an engine-independent GDScript rewarded-video surface for Godot 4.6, installed deliberately into a target project. It is not automatically detected or wired into existing profiles.

## Interface and behavior

`ad_service.gd` extends Node. `is_ad_available(placement)` returns false in the default STUB backend. Explicit MOCK mode uses `mock_available`. `show_rewarded_video(placement, callback)` completes asynchronously with a dictionary containing `placement`, `backend`, `simulated`, `status`, `reward_earned`. Status is `unsupported`, `unavailable`, `completed`, `failed`, `cancelled`, `busy` or `invalid_placement`. Only explicit mock completion sets `reward_earned=true`; no real playback or verified reward is represented.

MOCK has selectable completed/failed/cancelled outcomes and no network, video UI, SDK initialization, credentials or payment activity. Configuration is captured when the request is made. Reject an overlapping request as busy without disturbing the accepted one. Each request has at most one callback; all callbacks are deferred. Empty placement is invalid. Callback owners that are freed, queued for deletion or detached from the tree receive no completion. Exiting or freeing the service invalidates pending callbacks. Use owner-bound methods; a lambda capturing other objects still requires caller lifetime checks.

Logs identify stub/mock calls. A migration report must name the substituted SDK and affected source calls, chosen backend, affected gameplay branches, simulation checks and outstanding real integration. Mock success validates the game's local success branch only. Reward verification, fraud prevention, network behavior, real cancellation and platform compliance remain unimplemented.

## Validation

The maintained headless `tests/engine/validate_ad_service.gd` runs in a fresh external Godot project containing the runtime script as `res://ad_service.gd`. Supply `--output NEW_JSON`. Check default unsupported, explicit no-ad availability, mock success/failure/cancellation, deferred delivery, overlapping requests, configuration capture, invalid placement, callback owner destruction and service exit. Retain real engine version, per-check results and logs outside the product tree. A mock pass cannot upgrade source SDK compatibility or full-game acceptance.
