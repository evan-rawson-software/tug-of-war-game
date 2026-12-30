# Checks the unit stage's scenes (godot/ui/core/stage_scenes.gd, docs/cards.md): every unit has one for its ability and one for each of
# its two paths, a hero one for each of its five abilities; each is short, and in each the ability it is there to show really happens under the battle's own rules (`shows`).
# Arguments: -- words   only the buildings with one of them in their id or name (h_fire, "h_", Pikeyard); it then prints a line for each
extends "res://godot/tests/test.gd"

const Rig := preload("res://godot/ui/core/unit_stage_rig.gd")
const Scenes := preload("res://godot/ui/core/stage_scenes.gd")
const L := preload("res://godot/battle/battle_lane.gd")

# once the tree runs: the stage needs a window
func _initialize() -> void:
	(func(): super._initialize()).call_deferred()

func run() -> bool:
	var rig := Rig.new()
	root.add_child(rig)
	rig.set_process(false)
	ok(rig.veil.modulate.a == 1.0, "the veil hides the stage until its ground is in")
	rig.open(GD.DEF.h_fire, 1, null, Rig.SIZE); rig.hold()
	ok(rig.field != null and rig.veil.modulate.a == 0.0, "a still picture has no veil")
	for def in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS + GD.HERO_BUILDINGS:
		if def.get("unit") == null: continue
		if args.size() and not Array(args).any(func(w): return w in str(def.id) or w in str(def.name)): continue
		var said := []
		var hero := Sim.isHero(def)
		for part in range(1, def.abilities.size() + 1) if hero else ["", "A", "B"]:
			var key: String = def.id + str(part)
			var s := Scenes.play(def, str(part))
			ok(not s.is_empty(), key + " has no scene")
			if s.is_empty(): continue
			ok(float(s.secs) >= 1.5 and float(s.secs) <= 5.0, "%s takes %s seconds" % [key, s.secs])
			ok(s.cast[0].who == "me", key + ": the first of its cast isn't my unit")
			ok(not s.get("shows", []).is_empty(), key + " doesn't say what it shows")
			var left := _missing(rig, def, part if hero else 1 if part == "" else 4, null if hero or part == "" else part)
			if hero: ok(rig.scene.name == def.abilities[part - 1].name and rig.plan.size() == part + 1, "%s: at level %d it plays all he knows, the newest last" % [key, part])
			ok(left.is_empty(), "%s never shows %s" % [key, left])
			said.append("%s %.1fs%s" % [key, s.secs, "" if left.is_empty() else " MISSING %s" % [left]])
		if args.size(): print("  ".join(said))
	rig.free()
	return true

# plays a building's last scene and returns what it should have shown and didn't
func _missing(rig: Rig, def: Dictionary, level: int, path) -> Array:
	rig.open(def, level, path, Vector2(236, 184))
	for c in rig.plan[-1].cast:      # the others' models, which the game loads in the background
		if c.who != "me" and c.who != "dummy": rig.units.kind(rig.units.slug_of(Rig._spec_of(c.who)[0]))
	rig.begin(rig.plan.size() - 1)
	ok(rig.at == rig.plan.size() - 1, "%s: its last scene doesn't play" % def.id)
	if rig.scene.get("siege", false):   # the tower they strike is where the picture has it (it stood 20 m short while the lane had grown)
		ok(near(L.wx(Sim.enemyTowerPos(rig.state, 0) + 3.5), L.TOWER_X[1]), "%s: the enemy tower isn't where it is struck" % def.id)
	var left: Array = rig.scene.shows.duplicate()
	while rig.t < float(rig.scene.secs) - 0.05 and left.size():
		rig.step(L_DT)
		for f in rig.state.fx:
			left.erase(str(f.a) if f.k == "ab" else str(f.k))
		if rig.state.golds.size(): left.erase("gold")
		for w in left.duplicate():
			if not w is Array: continue
			var u = rig.cast[int(w[0])]
			if u == null: continue
			var v = u.get(w[1]) if w[1] in u else null
			if v is bool and v or (v is float or v is int) and v > 0: left.erase(w)
	return left

const L_DT := 0.05
