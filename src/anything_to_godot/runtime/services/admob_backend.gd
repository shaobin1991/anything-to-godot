class_name AdMobMediationBackend
extends GameAdsBackend
## Adapter for the pinned Poing Studios plugin. Mediation selection stays in AdMob.

var settings: GameServiceSettings
var mock := false
var initialized := false
var active := true
var loading := {"interstitial":false,"rewarded":false}
var ads := {}
var loaders := {}
var banner: AdView
var banner_visible := false
var consent_form: ConsentForm
static var sdk_initialized := false
static var sdk_initializing := false
static var waiting: Array[WeakRef] = []

func initialize(configuration: GameServiceSettings) -> void:
	settings = configuration
	mock = OS.get_name() not in ["Android","iOS"]
	if mock and (not settings.desktop_mock_ads or not OS.has_feature("editor")):
		initialization_completed.emit(false,"Ads are unavailable on this desktop build.")
		return
	if mock and get_tree().root.get_node_or_null("SDKMockLifetime") == null:
		var lifetime := load("res://services/mock_lifetime.gd").new() as Node
		lifetime.name = "SDKMockLifetime"
		get_tree().root.add_child.call_deferred(lifetime)
	if not mock and not Engine.has_singleton("PoingGodotAdMob"):
		initialization_completed.emit(false,"Native AdMob plugin is missing from this mobile export.")
		return
	var error := settings.live_configuration_error()
	if not error.is_empty():
		initialization_completed.emit(false,error)
		return
	if mock:
		_initialize_mobile_ads()
	else:
		UserMessagingPlatform.consent_information.update(ConsentRequestParameters.new(),_consent_updated,_consent_failed)

func _consent_updated() -> void:
	if not active: return
	var information := UserMessagingPlatform.consent_information
	if information.get_consent_status() == ConsentInformation.ConsentStatus.REQUIRED and information.get_is_consent_form_available():
		UserMessagingPlatform.load_consent_form(func(form: ConsentForm):
			if not active: return
			consent_form = form
			form.show(_consent_form_closed),_consent_failed)
	else: _consent_form_closed(null)

func _consent_form_closed(error: FormError) -> void:
	consent_form = null
	if not active: return
	if error != null: _consent_failed(error)
	else: _initialize_if_consent_allows()

func _consent_failed(error: FormError) -> void:
	if not active: return
	# A prior session's valid consent may still allow requests after an update error.
	if not _initialize_if_consent_allows(): initialization_completed.emit(false,"Consent flow: "+error.message)

func _initialize_if_consent_allows() -> bool:
	var status := UserMessagingPlatform.consent_information.get_consent_status()
	if status in [ConsentInformation.ConsentStatus.NOT_REQUIRED,ConsentInformation.ConsentStatus.OBTAINED]:
		_initialize_mobile_ads()
		return true
	initialization_completed.emit(false,"Consent does not currently allow ad requests.")
	return false

func _initialize_mobile_ads() -> void:
	if sdk_initialized:
		_initialized()
		return
	waiting.append(weakref(self))
	if sdk_initializing: return
	sdk_initializing = true
	var listener := OnInitializationCompleteListener.new()
	listener.on_initialization_complete = _sdk_initialized
	MobileAds.initialize(listener)

static func _sdk_initialized(_status: InitializationStatus) -> void:
	sdk_initialized = true
	sdk_initializing = false
	var pending := waiting.duplicate()
	waiting.clear()
	for reference in pending:
		var backend: AdMobMediationBackend = reference.get_ref()
		if is_instance_valid(backend): backend._initialized()

func _initialized() -> void:
	if not active: return
	initialized = true
	initialization_completed.emit(true,"Editor mock ads" if mock else "AdMob Mediation initialized")

func is_loaded(format: String) -> bool:
	return initialized and ads.has(format) and ads[format] != null

func load_ad(format: String) -> void:
	if not active or not initialized or is_loaded(format) or loading.get(format,true): return
	loading[format] = true
	if format == "interstitial":
		var callback := InterstitialAdLoadCallback.new()
		callback.on_ad_loaded = func(ad: InterstitialAd): _loaded(format,ad)
		callback.on_ad_failed_to_load = func(error: LoadAdError): _load_failed(format,error.message)
		var loader := InterstitialAdLoader.new()
		loaders[format] = loader
		loader.load(settings.unit_id(format),AdRequest.new(),callback)
	elif format == "rewarded":
		var callback := RewardedAdLoadCallback.new()
		callback.on_ad_loaded = func(ad: RewardedAd): _loaded(format,ad)
		callback.on_ad_failed_to_load = func(error: LoadAdError): _load_failed(format,error.message)
		var loader := RewardedAdLoader.new()
		loaders[format] = loader
		loader.load(settings.unit_id(format),AdRequest.new(),callback)

func _load_failed(format: String, message: String) -> void:
	loading[format] = false
	if active: ad_failed.emit(format,message)

func _loaded(format: String, ad: RefCounted) -> void:
	loading[format] = false
	if not active:
		ad.destroy()
		return
	ads[format] = ad
	var content := FullScreenContentCallback.new()
	content.on_ad_dismissed_full_screen_content = func(): _closed(format)
	content.on_ad_failed_to_show_full_screen_content = func(error: AdError):
		ad_failed.emit(format,error.message)
		_closed(format)
	ad.full_screen_content_callback = content
	ad_loaded.emit(format)

func show_ad(format: String, request_id := 0) -> void:
	if not is_loaded(format): return
	if format == "rewarded":
		var listener := OnUserEarnedRewardListener.new()
		listener.on_user_earned_reward = func(item: RewardedItem):
			if active: reward_received.emit(request_id,item.amount,item.type)
		ads[format].show(listener)
	else: ads[format].show()

func _closed(format: String) -> void:
	if ads.has(format):
		ads[format].destroy()
		ads.erase(format)
	if active:
		ad_closed.emit(format)
		load_ad(format)

func set_banner_visible(visible: bool) -> void:
	banner_visible = visible
	if not visible:
		if banner != null: banner.hide()
		banner_pixels_changed.emit(0)
		return
	if not initialized or not settings.banner_enabled: return
	if banner != null:
		banner.show()
		banner_pixels_changed.emit(maxi(0,banner.get_height_in_pixels()))
		return
	banner = AdView.new(settings.unit_id("banner"),AdSize.BANNER,AdPosition.BOTTOM)
	banner.ad_listener.on_ad_loaded = func():
		if not active: return
		if banner_visible:
			banner.show()
			banner_pixels_changed.emit(maxi(0,banner.get_height_in_pixels()))
		else: banner.hide()
	banner.ad_listener.on_ad_failed_to_load = func(error: LoadAdError):
		if active:
			banner_pixels_changed.emit(0)
			ad_failed.emit("banner",error.message)
	banner.load_ad(AdRequest.new())

func privacy_options_required() -> bool:
	return not mock and initialized and UserMessagingPlatform.consent_information.get_privacy_options_requirement_status() == ConsentInformation.PrivacyOptionsRequirementStatus.REQUIRED

func show_privacy_options() -> void:
	if privacy_options_required():
		UserMessagingPlatform.show_privacy_options_form(func(error: FormError):
			if error != null: ad_failed.emit("privacy",error.message))

func shutdown() -> void:
	active = false
	for ad in ads.values(): ad.destroy()
	ads.clear()
	loaders.clear()
	if banner != null:
		banner.destroy()
		banner = null

func _exit_tree() -> void:
	shutdown()
