class_name GamePlatformServices
extends Node

signal status_changed(service: String, message: String)
signal service_failed(service: String, message: String)
signal banner_pixels_changed(height: int)
signal reward_earned(request_id: int, amount: int, type: String)

@export var settings: GameServiceSettings = preload("res://services/service_settings.tres")
var ads: GameAdsBackend
var game_center: AppleGameCenterBackend
var ads_ready := false
var showing := ""
var continuation: Callable
var next_request := 0
var rewards := {}
var started := false

func _ready() -> void:
	start()

func start(injected_ads: GameAdsBackend = null, injected_game_center: Object = null) -> void:
	if started: return
	started = true
	game_center = AppleGameCenterBackend.new()
	add_child(game_center)
	game_center.failed.connect(func(operation: String,message: String):service_failed.emit(operation,message))
	game_center.initialize(settings,injected_game_center)
	if not settings.ads_enabled: return
	if injected_ads == null and settings.custom_ads_adapter == null and OS.get_name() not in ["Android","iOS"] and not settings.desktop_mock_ads:
		status_changed.emit("ads","Ads are unavailable on this desktop build.")
		return
	ads = injected_ads
	if ads == null:
		ads = settings.custom_ads_adapter.new() if settings.custom_ads_adapter != null else load("res://services/admob_backend.gd").new()
	add_child(ads)
	ads.initialization_completed.connect(_ads_initialized)
	ads.ad_closed.connect(_ad_closed)
	ads.ad_failed.connect(func(format: String,message: String):service_failed.emit("ads/"+format,message))
	ads.reward_received.connect(_reward_received)
	ads.banner_pixels_changed.connect(func(height: int):banner_pixels_changed.emit(height))
	ads.initialize(settings)

func _ads_initialized(ok: bool, message: String) -> void:
	ads_ready = ok
	status_changed.emit("ads",message)
	if not ok: return
	ads.load_ad("interstitial")
	ads.load_ad("rewarded")
	ads.set_banner_visible(settings.banner_enabled)

func try_interstitial(after_ad: Callable) -> bool:
	if not showing.is_empty() or not ads_ready: return false
	if not ads.is_loaded("interstitial"):
		ads.load_ad("interstitial")
		return false
	showing = "interstitial"
	continuation = after_ad
	ads.show_ad("interstitial")
	return true

func try_rewarded() -> bool:
	if not showing.is_empty() or not ads_ready: return false
	if not ads.is_loaded("rewarded"):
		ads.load_ad("rewarded")
		return false
	next_request += 1
	rewards[next_request] = false
	if rewards.size() > 128: rewards.erase(rewards.keys()[0])
	showing = "rewarded"
	ads.show_ad("rewarded",next_request)
	return true

func _reward_received(request_id: int, amount: int, type: String) -> void:
	if not rewards.has(request_id) or rewards[request_id] or amount <= 0: return
	rewards[request_id] = true
	reward_earned.emit(request_id,amount,type)

func _ad_closed(format: String) -> void:
	if format != showing: return
	showing = ""
	var callback := continuation
	continuation = Callable()
	if callback.is_valid(): callback.call()

func submit_best(score: int) -> void:
	if game_center != null and score > 0: game_center.submit_best(score)

func show_leaderboard() -> bool:
	return game_center.show_leaderboard() if game_center != null else false

func _exit_tree() -> void:
	continuation = Callable()
	if ads != null: ads.shutdown()
