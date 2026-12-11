class_name AppleGameCenterBackend
extends Node

signal failed(operation: String, message: String)
signal score_acknowledged(score: int)
signal authentication_changed(authenticated: bool)
signal panel_finished

var settings: GameServiceSettings
var bridge: Object
var authenticating := false
var panel_requested := false
var panel_open := false
var pending_score := -1
var inflight_score := -1
var acknowledged_score := -1

func initialize(configuration: GameServiceSettings, injected_bridge: Object = null) -> void:
	settings = configuration
	bridge = injected_bridge
	if bridge == null and OS.get_name() == "iOS" and Engine.has_singleton("GameCenterKit"):
		bridge = Engine.get_singleton("GameCenterKit")
	if bridge == null: return
	bridge.authenticated.connect(_authenticated)
	bridge.score_submitted.connect(_score_submitted)
	bridge.panel_closed.connect(_panel_closed)
	bridge.panel_failed.connect(_panel_failed)
	if not settings.leaderboard_id.strip_edges().is_empty(): authenticate()

func available() -> bool:
	return settings.game_center_enabled and bridge != null

func authenticate() -> void:
	if not available() or authenticating: return
	if bridge.is_authenticated():
		_authenticated(true,"")
		return
	authenticating = true
	bridge.authenticate()

func submit_best(score: int) -> void:
	if score < 0: return
	pending_score = maxi(pending_score,score)
	if not available() or settings.leaderboard_id.strip_edges().is_empty(): return
	if bridge.is_authenticated(): _flush_score()
	else: authenticate()

func _flush_score() -> void:
	if inflight_score >= 0 or pending_score <= acknowledged_score: return
	inflight_score = pending_score
	bridge.submit_score(settings.leaderboard_id,inflight_score)

func show_leaderboard() -> bool:
	if settings.leaderboard_id.strip_edges().is_empty():
		failed.emit("leaderboard","Leaderboard ID is not configured.")
		return false
	if not available():
		failed.emit("leaderboard","Game Center requires an iOS export with GameCenterKit and the Game Center entitlement.")
		return false
	if panel_open or panel_requested: return true
	panel_requested = true
	authenticate()
	return true

func _authenticated(ok: bool, message: String) -> void:
	authenticating = false
	authentication_changed.emit(ok)
	if not ok:
		if panel_requested:
			panel_requested = false
			failed.emit("leaderboard",message)
		else: failed.emit("authentication",message)
		return
	_flush_score()
	if panel_requested:
		panel_requested = false
		panel_open = true
		bridge.show_leaderboard(settings.leaderboard_id)

func _score_submitted(ok: bool, id: String, message: String) -> void:
	if id != settings.leaderboard_id or inflight_score < 0: return
	var sent := inflight_score
	inflight_score = -1
	if ok:
		acknowledged_score = maxi(acknowledged_score,sent)
		score_acknowledged.emit(sent)
		_flush_score()
	else: failed.emit("score",message)

func _panel_closed(_panel: String) -> void:
	panel_open = false
	panel_finished.emit()

func _panel_failed(_panel: String, message: String) -> void:
	panel_open = false
	failed.emit("leaderboard",message)
	panel_finished.emit()
