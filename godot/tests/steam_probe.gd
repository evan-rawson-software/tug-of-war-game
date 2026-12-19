# Prints whether the GodotSteam extension loaded and what SteamService decided (online or offline).
extends SceneTree
func _init() -> void:
	print("Steam class: ", ClassDB.class_exists("Steam"), " singleton: ", Engine.has_singleton("Steam"))
	await process_frame
	var s = root.get_node_or_null("SteamService")
	print("SteamService: ", s != null, " online: ", s.is_online() if s != null and s.has_method("is_online") else "n/a")
	quit()
