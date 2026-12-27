# The scenes of the run's stops in Ink Legend: the Forge, the market, an event, rewards, the camp, the war table and the run's end. Each stands on a
# place of its own (place.gd), with modelled props (props.gd) and whatever the screen shows there. stage.gd calls build(); the older art sets keep the
# painted scenes in stage.gd. The screens' panels lie over the right third and the lower half of the picture: what matters stands left of the middle, high up.
extends RefCounted

const Pal := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const GD := preload("res://godot/sim/game_data.gd")

# a scene's name -> its place
static func place_of(name_: String, d: Dictionary) -> String:
	if name_ == "end": return "won" if d.get("won", false) else "lost"
	return "event" if name_ == "vat" else name_

static func build(stage, name_: String, d: Dictionary) -> void:
	match name_:
		"anvil": _anvil(stage, d)
		"market": _market(stage, d)
		"event": _event(stage, d)
		"vat": _vat(stage, d)
		"spoils": _spoils(stage, d)
		"camp": _camp(stage, d)
		"war": _war(stage, d)
		"end": _end(stage, d)

# the Forge, by night (and the smith's events): your buildings stand in the light of the hearth
static func _anvil(s, d: Dictionary) -> void:
	var steel := {"tier": 1}
	var at := Vector3(-3.9, 0, -3.5)
	s.put("forge", "hearth", at, 0.30, 0.95, steel)
	s.lamp(at + Vector3(0.7, 1.9, 1.9), 2.4, 11.0)
	s.put("forge", "bellows", Vector3(-7.0, 0, -2.4), 0.15, 0.95, steel)
	s.put("forge", "coalheap", Vector3(-6.6, 0, -0.2), 0.3)
	s.put("forge", "anvil", Vector3(-1.2, 0, -0.9), -0.25, 0.95, steel)
	s.put("forge", "trough", Vector3(-3.8, 0, 0.5), 0.25, 0.95, steel)
	s.put("forge", "rack", Vector3(-0.3, 0, -4.7), -0.05, 1.05, steel)
	s.put("forge", "grindstone", Vector3(2.2, 0, -4.6), -0.5)
	s.put("forge", "ingots", Vector3(6.4, 0, -4.2), 0.35, 1.0, steel)
	s.put("common", "crate", Vector3(4.0, 0, -4.9), 0.3)
	s.put("common", "barrel", Vector3(5.0, 0, -4.8))
	var defs: Array = d.get("defs", []); var n := mini(defs.size(), 7)
	for i in n:
		var a := (i - (n - 1) / 2.0) * 0.40
		s.mini(defs[i], Vector3(sin(a) * 3.9 + 3.6, 0, -cos(a) * 2.2 - 0.2), -a * 0.7 - 0.1, 0.66)
	s.set_view({"t": Vector3(3.6, -0.3, 0.4), "dist": 13.5, "el": 20.0, "az": 4.0, "sway": 0.0, "fitw": 1.6})

# the market and the Quartermaster: what is for sale lies on the counters
static func _market(s, d: Dictionary) -> void:
	s.put("market", "stall_long", Vector3(-5.3, 0, -3.3), 0.22, 1.05)
	s.put("market", "stall_round", Vector3(-0.5, 0, -4.1), 0.0, 1.05)
	s.put("market", "wagon", Vector3(4.3, 0, -3.9), -0.16, 1.05)
	s.put("market", "well", Vector3(8.6, 0, -2.2), 0.3)
	s.put("market", "cart", Vector3(-8.8, 0, -1.4), 0.9)
	s.put("market", "goods", Vector3(-3.0, 0, 0.0), 0.2, 1.1)
	s.put("common", "lamppost", Vector3(-2.9, 0, -4.9), 0.0, 1.1)
	s.put("common", "lamppost", Vector3(7.0, 0, -4.6), 0.0, 1.1)
	s.put("common", "sacks", Vector3(1.9, 0, -2.0), 0.3)
	s.put("common", "crate", Vector3(6.9, 0, -2.0), 0.3)
	s.put("common", "barrel", Vector3(-7.4, 0, -2.6))
	s.put("common", "chest", Vector3(1.6, 0, 0.6), -0.2, 0.9)
	# a counter's middle, its turn, how far apart two wares lie on it
	var tops := [[Vector3(-5.35, 0.98, -3.0), 0.22, 1.05], [Vector3(-0.5, 0.98, -2.95), 0.0, 0.95], [Vector3(4.45, 1.0, -2.75), -0.16, 1.05]]
	var shown: Array = d.get("items", []).filter(func(it): return it.get("def") != null and it.kind == "building")
	for k in shown.size():
		if shown[k].get("sold", false): continue
		var on: int = k * 3 / maxi(shown.size(), 1); var first := ceili(on * shown.size() / 3.0); var many := ceili((on + 1) * shown.size() / 3.0) - first
		var c: Array = tops[on]; var x: float = (k - first - (many - 1) / 2.0) * c[2]
		s.mini(shown[k].def, c[0] + Vector3(x * cos(c[1]), 0.0, -x * sin(c[1])), c[1] + 0.3, 0.46)
	s.set_view({"t": Vector3(4.0, -0.5, 0.0), "dist": 15.0, "el": 20.0, "az": 0.0, "sway": 0.0, "fitw": 1.6})

# an event: standing stones on the ridge at dusk, every faction's banner behind them, the building it is about on the altar
static func _event(s, d: Dictionary) -> void:
	for i in 9:
		var a := (i - 4) * 0.38; var p := Vector3(sin(a) * 5.6 - 0.2, 0, -cos(a) * 3.4 - 0.9)
		s.put("stops", ["stone_a", "stone_b", "stone_c", "stone_b"][i % 4], p, -a * 0.7, [1.1, 1.0, 1.15][i % 3], {"el": GD.ELEMENTS[i % GD.ELEMENTS.size()]})
	s.put("stops", "altar", Vector3(0, 0, -1.6), 0.2, 0.92, {"el": "Aether"})
	var def = d.get("def")
	if def != null: s.mini(def, Vector3(0, 0.43, -1.6), 0.5, 1.15)
	else: s.bob(s.put("stops", "gem", Vector3(0, 1.75, -1.6), 0.0, 1.2, {"el": "Aether"}))
	for i in GD.FACTIONS.size():
		var x := (i - (GD.FACTIONS.size() - 1) / 2.0) * 1.72
		var b: Node3D = s.put("common", "banner", Vector3(x, 0, -5.9 + absf(x) * 0.12), -x * 0.03, 0.95, {"cloth": Pal.FCOL[GD.FACTIONS[i]]})
		_sign(b, Icons.faction(GD.FACTIONS[i], 128))
	var n := GD.ELEMENTS.size()
	for i in n:
		var a := (i - (n - 1) / 2.0) * 0.44; var p := Vector3(sin(a) * 3.5, 0, -cos(a) * 1.3 - 1.0 + absf(a) * 0.9)
		s.put("stops", "cradle", p, a, 0.62)
		s.bob(s.put("stops", "gem", p + Vector3(0, 0.80, 0), a, 0.62, {"el": GD.ELEMENTS[i]}))
	for x in [-6.6, 6.4]:
		s.put("common", "brazier", Vector3(x, 0, -2.0)); s.lamp(Vector3(x, 1.9, -1.7), 0.55, 6.0)
	s.set_view({"t": Vector3(4.2, -0.2, 0.0), "dist": 15.5, "el": 20.0, "az": 0.0, "sway": 0.0, "fitw": 1.6})

# the Alchemist's Vat, a stand-in made of what there is until it has a model of its own (docs/run-layer.md): a great tub of bubbling green
# among his goods, and the buildings that go in, or came out, on a pedestal at either side
static func _vat(s, d: Dictionary) -> void:
	var at := Vector3(0, 0, -1.9)
	var tub: MeshInstance3D = s.put("common", "barrel", at, 0.3, 2.6)
	var glow := StandardMaterial3D.new(); glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; glow.albedo_color = Color("#74d987")
	var top: float = tub.mesh.get_aabb().end.y * 2.6
	var brew := MeshInstance3D.new(); var disc := CylinderMesh.new(); disc.height = 0.06; disc.top_radius = tub.mesh.get_aabb().size.x * 2.6 * 0.36; disc.bottom_radius = disc.top_radius
	brew.mesh = disc; brew.material_override = glow; brew.position = at + Vector3(0, top, 0); s._root.add_child(brew)
	for b in [[Vector3(-0.35, 0.05, 0.3), 0.2], [Vector3(0.3, 0.3, 0.0), 0.26], [Vector3(0.0, 0.85, 0.1), 0.13]]:
		var m := MeshInstance3D.new(); var ball := SphereMesh.new(); ball.radius = b[1]; ball.height = 2 * b[1]
		m.mesh = ball; m.material_override = glow; m.position = at + Vector3(0, top, 0) + b[0]
		s._root.add_child(m); s.bob(m, false)
	var defs: Array = d.get("defs", [])
	for i in 2:
		var x := -2.9 if i == 0 else 2.9
		s.put("stops", "pedestal", Vector3(x, 0, -1.3), i * 0.7, 1.05)
		if i < defs.size(): s.mini(defs[i], Vector3(x, 0.88, -1.3), 0.45, 1.0)
	s.put("market", "goods", Vector3(-5.6, 0, -3.2), 0.4, 1.1); s.put("common", "crate", Vector3(4.9, 0, -3.6), 0.3); s.put("common", "sacks", Vector3(6.3, 0, -3.0), -0.2)
	for i in 5: s.put("stops", ["stone_a", "stone_b", "stone_c"][i % 3], Vector3((i - 2) * 2.7, 0, -5.4 + absi(i - 2) * 0.4), i, 1.1, {"el": GD.ELEMENTS[i]})
	for x in [-6.9, 6.7]:
		s.put("common", "brazier", Vector3(x, 0, -1.6)); s.lamp(Vector3(x, 1.9, -1.3), 0.55, 6.0)
	s.set_view({"t": Vector3(4.2, -0.2, 0.0), "dist": 15.5, "el": 20.0, "az": 0.0, "sway": 0.0, "fitw": 1.6})

# a banner's sign, on its cloth
static func _sign(b: Node3D, tex: Texture2D) -> void:
	if tex == null: return
	preload("res://godot/ui/stage/props.gd").picture(b, tex, Vector3(0.02, 2.45, 0.20), 0.80, true)

# what you may take after a fight, on pedestals before your tents
static func _spoils(s, d: Dictionary) -> void:
	var defs: Array = d.get("defs", []); var prizes: Array = d.get("relics", []).map(func(id): return Icons.relic(id, 256)) + d.get("boons", []).map(func(id): return Icons.boon(id, 256))
	var n := defs.size() + prizes.size()
	for i in n:
		var x := (i - (n - 1) / 2.0) * 2.75; var z := -absf(x) * 0.22 - 1.4
		s.put("stops", "pedestal", Vector3(x, 0, z), i * 0.7, 0.92)
		if i < defs.size(): s.mini(defs[i], Vector3(x, 0.78, z), 0.45, 0.88)
		else: s.bob(s.picture(prizes[i - defs.size()], Vector3(x, 1.85, z + 0.1), 1.55), false)
	s.put("common", "chest", Vector3(-7.4, 0, 0.0), 0.5, 1.15)
	s.put("common", "campfire", Vector3(7.6, 0, 0.6), 0.0, 0.85); s.lamp(Vector3(7.6, 1.2, 0.8), 0.18, 4.0)
	s.put("common", "logseat", Vector3(9.4, 0, 0.0), 1.2)
	s.put("common", "tent", Vector3(-8.6, 0, -4.4), 0.7, 1.05); s.put("common", "tent", Vector3(8.4, 0, -4.8), -0.6, 1.0)
	s.put("common", "banner", Vector3(-6.3, 0, -4.6), 0.2, 1.05); s.put("common", "banner", Vector3(6.2, 0, -4.8), -0.2, 1.05)
	s.set_view({"t": Vector3(4.8, -0.2, 1.2), "dist": 19.0, "el": 19.0, "az": 0.0, "sway": 0.0, "fitw": 1.6})

# your camp at night
static func _camp(s, _d: Dictionary) -> void:
	s.put("common", "campfire", Vector3(0, 0, 0.4), 0.0, 1.0); s.lamp(Vector3(0, 1.7, 0.6), 2.4, 10.5)
	s.put("common", "tent", Vector3(-3.9, 0, -2.9), 0.55, 1.05)
	s.put("common", "tent", Vector3(3.5, 0, -3.5), -0.45, 1.0)
	s.put("common", "banner", Vector3(-0.9, 0, -4.2), 0.15, 1.05)
	s.put("common", "logseat", Vector3(-2.0, 0, 1.5), 0.75); s.put("common", "logseat", Vector3(2.1, 0, 1.4), -0.8)
	s.put("market", "cart", Vector3(6.2, 0, -0.4), -0.7)
	s.put("common", "sacks", Vector3(-5.9, 0, 0.0), 0.3); s.put("common", "crate", Vector3(-6.3, 0, -1.2), 0.5); s.put("common", "barrel", Vector3(5.6, 0, -2.4))
	s.put("forge", "rack", Vector3(1.2, 0, -5.0), -0.1, 1.0, {"tier": 1})
	s.set_view({"t": Vector3(0, 0.8, -1.0), "dist": 11.0, "el": 22.0, "az": 10.0, "sway": 0.0, "fitw": 1.6})

# the war table (a co-op stop before its fight): your buildings on the map, the enemy's banners across from them
static func _war(s, d: Dictionary) -> void:
	var top := 2.0
	s.put("stops", "table", Vector3(0, top, 0), 0.0, 1.0, {"tier": 1})
	var defs: Array = d.get("defs", [])
	for i in defs.size(): s.mini(defs[i], Vector3((i - (defs.size() - 1) / 2.0) * 1.9, top + 0.2, 1.4), -0.25, 0.8)
	var foe: Array = d.get("enemy_factions", [])
	for i in foe.size():
		var b: Node3D = s.put("common", "banner", Vector3((i - (foe.size() - 1) / 2.0) * 2.6, top + 0.15, -2.3), 0.1, 0.62, {"cloth": Pal.FCOL.get(foe[i], Color.RED)}); _sign(b, Icons.faction(foe[i], 128))
	for x in [-5.9, 5.9]: s.put("stops", "candle", Vector3(x, top + 0.14, -2.7), x); s.lamp(Vector3(x, top + 1.4, -2.4), 0.9, 6.0)
	s.set_view({"t": Vector3(4.2, 1.7, 1.2), "dist": 14.5, "el": 38.0, "az": 0.0, "sway": 0.0, "fitw": 1.5})

# the run's end: the tower that fell, the winner's banners, what the battle left
static func _end(s, d: Dictionary) -> void:
	var won: bool = d.get("won", false); var mine := 0 if won else 1
	s.ruin(Vector3(0, 0, -2), 1 if won else 0)
	for i in 5:
		var a := (i - 2) * 0.62; s.put("common", "banner", Vector3(sin(a) * 5.4, 0, -cos(a) * 3.2 + 0.2), -a * 0.8, 1.0, {"team": mine})
	s.put("stops", "litter", Vector3(3.2, 0, 2.2), 0.4, 1.0, {"team": 1 if won else 0, "tier": 1}); s.put("stops", "litter", Vector3(-3.6, 0, 3.2), 2.2, 0.9, {"team": 1 if won else 0, "tier": 1})
	s.put("stops", "wreck", Vector3(-6.0, 0, 0.6), 0.5)
	if won:
		s.put("common", "campfire", Vector3(5.8, 0, 1.0), 0.0, 0.9); s.lamp(Vector3(5.8, 1.3, 1.2), 0.18, 4.0); s.put("common", "chest", Vector3(1.2, 0, 3.0), -0.3)
	else: s.lamp(Vector3(0.4, 2.6, 0.2), 0.7, 8.0)
	s.set_view({"t": Vector3(0, 1.2, -1.2), "dist": 21.0, "el": 22.0, "az": -10.0, "sway": 0.0, "fitw": 1.6})
