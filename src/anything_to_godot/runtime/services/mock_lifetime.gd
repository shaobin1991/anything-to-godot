extends Node
## Process-lifetime cleanup for the pinned SDK's editor-only singleton cache.
## Never used in a mobile export; no upstream files are modified.

func _exit_tree() -> void:
	MobileAds._current_on_initialization_complete_listener = null
	MobileAds._current_on_ad_inspector_closed_listener = null
	MobileAds._plugin = null
	AdView._plugin = null
	AdSize._plugin = null
	InterstitialAdLoader._plugin = null
	InterstitialAd._plugin = null
	RewardedAdLoader._plugin = null
	RewardedAd._plugin = null
	var factory = load("res://addons/admob/internal/mock/mock_admob_factory.gd")
	factory._mocks.clear()
	AdMobMediationBackend.waiting.clear()
