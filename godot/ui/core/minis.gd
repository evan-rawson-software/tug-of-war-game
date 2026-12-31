# Building miniatures for the menu scenes and the card pictures (the starting shop, rewards, market, loadout, the scouting sheet,
# the war table): the real building models of the battle (godot/battle_ui/building_models.gd), at level 1, with their flames, orbs and halos moving (animate). Their meshes are cached per look,
# so a scene of many costs one mesh each. A building with no recorded model falls back to the stand-in below: a stone plinth of the building's footprint, walls in its faction's material, a gable roof
# for spawners or a rune stone with a glowing crystal for auras, its element's crystal and its faction's banner, and
# one faction touch each (Dwarven chimney, Elven tree, Orcish stakes, Undead spire, Demon horns, Human timbers, Dragonkin wings, Tidefolk shells).
extends RefCounted

const Kit := preload("res://godot/battle/battle_kit.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const BM := preload("res://godot/battle_ui/building_models.gd")

const WALL := {"Humans": ["#ece0c4", "cloth"], "Dwarves": ["#a79c8c", "stone"], "Elves": ["#d6c497", "wood"], "Orcs": ["#9a6b45", "wood"], "Undead": ["#77727e", "stone"], "Demons": ["#4a2a30", "stone"], "Beastkin": ["#a98a5c", "wood"], "Automata": ["#8b979c", "metal"],
	"Dragonkin": ["#b99a72", "stone"], "Tidefolk": ["#6d8c97", "stone"]}
const ROOF := {"Humans": "#3d6fd6", "Dwarves": "#8f3a2a", "Elves": "#4f9a45", "Orcs": "#7c5233", "Undead": "#4a4350", "Demons": "#7c2a22", "Beastkin": "#7a7a34", "Automata": "#2f6a70", "Dragonkin": "#b8862a", "Tidefolk": "#256f92"}
const P := {"stone": "#bdb09a", "stoneD": "#8f8372", "wood": "#a5713f", "woodD": "#6a4428", "gold": "#e3b24f", "ink": "#231c26", "leaf": "#4f9a45", "leaf2": "#72b14c", "bark": "#6e4a2e", "bone": "#efe6d2"}

static func hexs(c: Color) -> String:
	return "#" + c.to_html(false)

# def: a building definition; o: {team (0 or 1, to dress it in a side's colours), no_guard (Warband art: without the
# unit at its door, as on the cards)}
static func model(def: Dictionary, o := {}) -> Node3D:
	if BM.has_model(str(def.get("base", def.id))):
		var m := BM.model(def, {"lv": 1, "team": int(o.get("team", -1)), "no_guard": bool(o.get("no_guard", false))})
		var top := float(m.get_meta("top", 1.6))
		m.set_meta("crystal_y", top)
		m.set_meta("height", top + 0.15)
		m.set_meta("real", true)
		return m
	return stand_in(def, o)

# moves a real model's flames, orbs and halos (still with Calm effects)
static func animate(m: Node3D, t: float, still := false) -> void:
	if m.get_meta("real", false): BM.animate(m, t, still)

static func stand_in(def: Dictionary, o := {}) -> Node3D:
	var K := Kit.new(hash(str(def.get("base", def.id))) & 0xFFFF)
	var w := float(def.get("w", 1))
	var h := float(def.get("h", 1))
	var fac: String = def.get("faction", "Humans")
	var el: String = def.get("element", "Fire")
	var wall: Array = WALL.get(fac, WALL.Humans)
	var fcol := hexs(Pal.FCOL.get(fac, Color.GRAY))
	var ecol := hexs(Pal.ECOL.get(el, Color.WHITE))
	var roof: String = ROOF.get(fac, "#7c5233")
	if o.has("team"):
		roof = BM.hex_of(int(o.team))
	var spawner: bool = def.get("kind", "spawner") == "spawner"
	var root := Node3D.new()
	# the plinth: cobbles with a darker rim
	K.add(Kit.box(w + 0.06, 0.16, h + 0.06), P.stoneD, "cobble", Vector3(0, 0.08, 0), Vector3.ZERO, Vector3.ONE, Vector2(w, h))
	K.add(Kit.box(w - 0.04, 0.06, h - 0.04), P.stone, "cobble", Vector3(0, 0.18, 0), Vector3.ZERO, Vector3.ONE, Vector2(w, h))
	var crystal_at := Vector3.ZERO
	if spawner:
		var ww := w - 0.3
		var hh := h - 0.3
		var wh := 0.75 + 0.12 * minf(w, h)
		K.add(Kit.box(ww, wh, hh), wall[0], wall[1], Vector3(0, 0.21 + wh / 2, 0), Vector3.ZERO, Vector3.ONE, Vector2(ww, wh))
		# a gable roof along the longer side: a triangular prism
		var along_x := w >= h
		var ln := (ww if along_x else hh) + 0.24
		var span := (hh if along_x else ww) + 0.24
		var rh := 0.55 + 0.18 * span
		var roof_y := 0.21 + wh
		K.push(Vector3(0, roof_y, 0), Vector3(0, 0 if along_x else PI / 2, 0))
		# the prism: a 3-sided cylinder laid along x with one edge up (its own z ends up pointing up, its x across)
		K.push(Vector3.ZERO, Vector3(0, 0, PI / 2))
		K.push(Vector3.ZERO, Vector3(0, PI / 2, 0))
		K.add(Kit.cyl(1.0, 1.0, 1.0, 3), roof, "roof", Vector3(0, 0, rh / 3.0), Vector3.ZERO, Vector3(span / 1.732, ln, rh / 1.5), Vector2(3, 1))
		K.pop()
		K.pop()
		K.add(Kit.box(ln + 0.06, 0.07, 0.09), P.woodD, "wood", Vector3(0, rh, 0))
		K.pop()
		crystal_at = Vector3(0, roof_y + rh + 0.28, 0)
		# a door on the front (+z) and two windows
		var fz := hh / 2 + 0.01 if along_x else hh / 2 + 0.01
		K.add(Kit.box(0.3, 0.46, 0.05), P.woodD, "wood", Vector3(0, 0.44, fz))
		K.add(Kit.box(0.36, 0.06, 0.06), P.stoneD, "stone", Vector3(0, 0.69, fz))
		for sx in [-1, 1]:
			if ww > 0.8:
				K.add(Kit.box(0.16, 0.2, 0.04), "#ffcf6b", "glow", Vector3(sx * (ww / 2 - 0.22), 0.21 + wh * 0.62, fz))
		match fac:
			"Humans":
				for sx in [-1, 1]:
					K.add(Kit.box(0.06, wh, 0.06), P.woodD, "wood", Vector3(sx * (ww / 2 - 0.02), 0.21 + wh / 2, fz))
				K.add(Kit.box(ww, 0.06, 0.06), P.woodD, "wood", Vector3(0, 0.21 + wh * 0.9, fz))
			"Dwarves":
				K.add(Kit.box(0.24, 0.9, 0.24), P.stoneD, "stone", Vector3(ww * 0.28, roof_y + 0.4, -hh * 0.2))
				K.add(Kit.box(0.3, 0.08, 0.3), P.stone, "stone", Vector3(ww * 0.28, roof_y + 0.86, -hh * 0.2))
			"Elves":
				K.push(Vector3(-w / 2 + 0.05, 0.16, -h / 2 + 0.1), Vector3.ZERO, Vector3.ONE * 0.45)
				K.add(Kit.cyl(0.12, 0.18, 1.6, 6), P.bark, "bark", Vector3(0, 0.8, 0))
				K.add(K.lumpy(0.7, 0.12, 1, true), P.leaf2, "leaf", Vector3(0, 1.9, 0))
				K.add(K.lumpy(0.5, 0.12, 1, true), P.leaf, "leaf", Vector3(0.35, 1.6, 0.2))
				K.pop()
			"Orcs":
				for i in 5:
					var x := -ww / 2 + ww * i / 4.0
					K.add(Kit.cone(0.07, 0.6, 5), P.bark, "bark", Vector3(x, 0.45, hh / 2 + 0.12), Vector3(0.35, 0, 0))
				K.add(Kit.ball(0.12, 7, 5), P.bone, "cloth", Vector3(0, 0.21 + wh * 0.85, fz + 0.04))
			"Undead":
				K.add(Kit.cyl(0.12, 0.2, 0.8, 6), wall[0], "stone", Vector3(-ww / 2 + 0.1, roof_y + 0.25, -hh / 2 + 0.1))
				K.add(Kit.cone(0.2, 0.7, 6), roof, "roof", Vector3(-ww / 2 + 0.1, roof_y + 0.98, -hh / 2 + 0.1))
			"Beastkin":
				for sx in [-1, 1]:
					K.add(Kit.cone(0.08, 0.6, 6), P.bone, "cloth", Vector3(sx * ln_half(ww, hh, along_x), roof_y + rh * 0.7, 0), Vector3(0, 0, -sx * 0.9))
			"Automata":
				K.add(Kit.cyl(0.09, 0.11, 0.8, 8), wall[0], "metal", Vector3(ww * 0.28, roof_y + 0.35, -hh * 0.2))
				K.add(Kit.torus(0.1, 0.025, 10), P.gold, "metal", Vector3(ww * 0.28, roof_y + 0.7, -hh * 0.2))
			"Dragonkin":   # a wing on each side of the ridge
				for sx in [-1, 1]:
					K.add(Kit.cone(0.26, 0.85, 3), P.gold, "metal", Vector3(sx * ln_half(ww, hh, along_x), roof_y + rh * 0.8, -0.05), Vector3(0, 0, -sx * 0.7), Vector3(1, 1, 0.2))
			"Tidefolk":    # shells along the ridge
				for sx in [-1, 0, 1]:
					K.add(Kit.cone(0.13, 0.34, 7), P.bone, "cloth", Vector3(sx * ln_half(ww, hh, along_x) * 0.7, roof_y + rh * 0.95, 0), Vector3(0, 0, -sx * 0.5))
			"Demons":
				for sx in [-1, 1]:
					K.add(Kit.cone(0.09, 0.55, 6), P.bone, "cloth", Vector3(sx * (ln_half(ww, hh, along_x)), roof_y + rh * 0.55, 0), Vector3(0, 0, -sx * 0.6))
	else:
		# an aura: a round rune stone on steps, a brass ring and a floating crystal of its element
		var rad := minf(w, h) * 0.38
		K.add(Kit.cyl(rad + 0.12, rad + 0.18, 0.18, 10), P.stoneD, "stone", Vector3(0, 0.27, 0))
		K.add(Kit.cyl(rad * 0.62, rad * 0.8, 0.7, 8), wall[0], wall[1], Vector3(0, 0.71, 0), Vector3.ZERO, Vector3.ONE, Vector2(2, 1))
		K.add(Kit.torus(rad * 0.75, 0.035, 14), P.gold, "metal", Vector3(0, 1.08, 0))
		for i in 4:
			var a := i / 4.0 * TAU + PI / 4
			K.add(Kit.box(0.12, 0.5, 0.12), P.stone, "stone", Vector3(sin(a) * (w / 2 - 0.12), 0.43, cos(a) * (h / 2 - 0.12)))
			K.add(Kit.ball(0.06, 6, 4), ecol, "glow", Vector3(sin(a) * (w / 2 - 0.12), 0.72, cos(a) * (h / 2 - 0.12)))
		crystal_at = Vector3(0, 1.55, 0)
	# the faction's banner on a pole at the back-left corner
	K.push(Vector3(-w / 2 + 0.12, 0.16, h / 2 - 0.12), Vector3(0, 0.3, 0), Vector3.ONE * 0.42)
	K.add(Kit.cyl(0.05, 0.065, 3.2, 6), P.woodD, "wood", Vector3(0, 1.6, 0))
	K.add(Kit.cone(0.1, 0.28, 6), P.gold, "metal", Vector3(0, 3.32, 0))
	K.add(Kit.box(0.95, 0.08, 0.08), P.woodD, "wood", Vector3(0.36, 2.98, 0))
	K.add(Kit.box(0.72, 1.3, 0.04), fcol, "cloth", Vector3(0.4, 2.28, 0))
	K.add(Kit.box(0.72, 0.07, 0.05), P.gold, "cloth", Vector3(0.4, 2.9, 0.01))
	for sx in [-1, 1]: K.add(Kit.cone(0.18, 0.4, 3), fcol, "cloth", Vector3(0.4 + sx * 0.18, 1.45, 0), Vector3(PI, 0, 0), Vector3(1, 1, 0.12))
	K.pop()
	var mi := MeshInstance3D.new()
	mi.mesh = K.bake()
	root.add_child(mi)
	# the element crystal: its own node so scenes can spin and bob it
	var cr := MeshInstance3D.new()
	var oct := SphereMesh.new(); oct.radius = 0.16 if spawner else 0.24; oct.height = oct.radius * 2; oct.radial_segments = 4; oct.rings = 1
	cr.mesh = oct
	cr.scale = Vector3(1, 1.6, 1)
	cr.position = crystal_at
	var cm := StandardMaterial3D.new()
	cm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	cm.albedo_color = Color(ecol)
	cm.emission_enabled = true
	cm.emission = Color(ecol)
	cm.emission_energy_multiplier = 1.4
	cr.material_override = cm
	cr.name = "Crystal"
	root.add_child(cr)
	root.set_meta("crystal_y", crystal_at.y)
	root.set_meta("height", crystal_at.y + 0.3)
	return root

static func ln_half(ww: float, hh: float, along_x: bool) -> float:
	return (ww if along_x else hh) / 2 + 0.05

# the key that decides a building's look: two buildings with the same key share a picture
static func look_key(def: Dictionary) -> String:
	return "%s|%s|%s|%s|%s|%s|%s" % [def.get("kind"), def.get("faction"), def.get("element"), def.get("w"), def.get("h"), def.get("base", def.id), BM.art()]
