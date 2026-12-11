class_name GameServiceSettings
extends Resource

@export_group("Advertising")
@export var ads_enabled := true
## Desktop previews use the upstream plugin's mock UI, never real ad traffic.
@export var desktop_mock_ads := false
@export var test_ads := true
@export var banner_enabled := true
## Optional adapter implementing GameAdsBackend. Null selects AdMob Mediation.
@export var custom_ads_adapter: Script
@export_group("Android Ad Units")
@export var android_banner := ""
@export var android_interstitial := ""
@export var android_rewarded := ""
@export_group("iOS Ad Units")
@export var ios_banner := ""
@export var ios_interstitial := ""
@export var ios_rewarded := ""
@export_group("Game Center")
@export var game_center_enabled := true
@export var leaderboard_id := ""

func unit_id(format: String, platform := OS.get_name()) -> String:
	var android := platform == "Android"
	if test_ads:
		var suffix: String = {"banner":"9214589741" if android else "2934735716",
			"interstitial":"1033173712" if android else "4411468910",
			"rewarded":"5224354917" if android else "1712485313"}[format]
		return "ca-app-pub-3940256099942544/"+suffix
	return str(get(("android_" if android else "ios_")+format)).strip_edges()

func live_configuration_error(platform := OS.get_name()) -> String:
	if test_ads: return ""
	var prefix := "admob/general/"+("android" if platform == "Android" else "ios")+"/app_id"
	var app_id := str(ProjectSettings.get_setting(prefix,""))
	if not app_id.contains("~") or app_id.begins_with("ca-app-pub-3940256099942544"):
		return "Set a production AdMob App ID in Project Settings before enabling live ads."
	for format in ["interstitial","rewarded"]+(["banner"] if banner_enabled else []):
		var id := unit_id(format,platform)
		if not id.contains("/") or id.begins_with("ca-app-pub-3940256099942544"):
			return "Set a production "+format+" ad unit ID before enabling live ads."
	return ""
