class_name GameAdsBackend
extends Node

signal initialization_completed(ok: bool, message: String)
signal ad_loaded(format: String)
signal ad_closed(format: String)
signal ad_failed(format: String, message: String)
signal reward_received(request_id: int, amount: int, type: String)
signal banner_pixels_changed(height: int)

func initialize(_settings: GameServiceSettings) -> void: pass
func is_loaded(_format: String) -> bool: return false
func load_ad(_format: String) -> void: pass
func show_ad(_format: String, _request_id := 0) -> void: pass
func set_banner_visible(_visible: bool) -> void: pass
func privacy_options_required() -> bool: return false
func show_privacy_options() -> void: pass
func shutdown() -> void: pass
