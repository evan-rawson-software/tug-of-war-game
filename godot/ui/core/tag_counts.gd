# What your buildings count for in each faction and element once they all stand (relics that add one included), with the
# 2, 4 and 6 marks where a bonus switches on. The battle counts the same way (sim.gd tagCounts). Factions first, then
# elements, the most first. A building that waits in the inventory for its place counts too.
extends HFlowContainer

const Kit := preload("res://godot/ui/core/kit.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")

static func _defs(run: Dictionary) -> Array:
	return run.pool.map(func(p): return Run.defFor(p))

# extra: a building definition that isn't yours yet
static func _tags(run: Dictionary, extra = null) -> Dictionary:
	var defs := _defs(run)
	if extra != null: defs.append(extra)
	return _sum(run, defs, Run.tagBonus(run))

# the Twin Vow counts here as in battle: the biggest tags one building more, and the others only as what they are
static func _sum(run: Dictionary, defs: Array, bonus: Dictionary) -> Dictionary:
	var c := Sim.tagCounts(defs, bonus)
	if Run.hasPact(run, "vow"): Sim.vow(c)
	return c

# whether this many of a tag gives its bonuses: always, but for the tags the Twin Vow silences
static func _works(run: Dictionary, counts: Dictionary, tag: String) -> bool:
	if not Run.hasPact(run, "vow"): return true
	var order: Array = Sim.ssort((GD.FACTIONS + GD.ELEMENTS).filter(func(t): return counts.has(t)), func(a, b): return counts[b] - counts[a])
	return tag in order.slice(0, int(Sim.C("vowTags")))

static func count(run: Dictionary, extra = null) -> Dictionary:
	var n := {}
	var c := _tags(run, extra)
	for tag in c: n[("f" if tag in GD.FACTIONS else "e") + tag] = int(c[tag])
	return n

# what an offered building brings its faction and element to: {tag: [now, with it]} (Kit.badges shows it)
static func brings(run: Dictionary, def: Dictionary) -> Dictionary:
	var now := _tags(run)
	var then := _tags(run, def)
	var n := {}
	for tag in [def.faction, def.element]:
		if _works(run, then, tag): n[tag] = [int(now.get(tag, 0)), int(then[tag])]
	return n

# what a relic brings its faction or element to, the same way; nothing for one with a rule of its own
static func relic_brings(run: Dictionary, id: String) -> Dictionary:
	var r = Run.RELIC(id)
	if r == null or not r.get("tag"): return {}
	var with := Run.tagBonus(run)
	with[r.tag] = with.get(r.tag, 0) + 1
	var then := _sum(run, _defs(run), with)
	return {r.tag: [int(_tags(run).get(r.tag, 0)), int(then[r.tag])]} if _works(run, then, r.tag) else {}

# what giving the building with this key a new faction or element (axis) brings that tag to: [now, then]. For the tag it has now: what it
# falls to once it becomes `to` instead
static func retag_brings(run: Dictionary, key, axis: String, tag: String, to = null) -> Array:
	var defs := _defs(run)
	for i in defs.size():
		if run.pool[i].key == key:
			defs[i] = defs[i].duplicate()
			if to != null: defs[i][axis] = to
	return [int(_tags(run).get(tag, 0)), int(_sum(run, defs, Run.tagBonus(run)).get(tag, 0))]

func setup(run: Dictionary) -> Control:
	add_theme_constant_override("h_separation", 14); add_theme_constant_override("v_separation", 8)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	refresh(run)
	return self

func refresh(run: Dictionary, extra = null) -> void:
	for old in get_children(): old.queue_free()
	var n := count(run, extra)
	var c := _tags(run, extra)
	var keys := n.keys()
	keys.sort_custom(func(a, b): return a[0] > b[0] if a[0] != b[0] else (n[a] > n[b] if n[a] != n[b] else a < b))
	for k in keys:
		var tex: Texture2D = Icons.faction(k.substr(1), 64) if k[0] == "f" else Icons.element(k.substr(1), 64)
		var ch := Kit.chip(tex, str(n[k]), "Subhead", 30, "%s: %d" % [k.substr(1), n[k]])
		var pips := Kit.rich("", "")
		pips.fit_content = true; pips.autowrap_mode = TextServer.AUTOWRAP_OFF; pips.custom_minimum_size.x = 80
		pips.add_theme_font_size_override("normal_font_size", 20); pips.add_theme_font_size_override("bold_font_size", 20)
		var pt := ""
		for m in [2, 4, 6]:
			pt += ("[bgcolor=#c9932f][color=#2a1a08][b] %d [/b][/color][/bgcolor] " % m) if int(n[k]) >= m else ("[bgcolor=#2e2833][color=#8d8592] %d [/color][/bgcolor] " % m)
		pips.text = pt
		pips.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		ch.add_child(pips)
		if not _works(run, c, k.substr(1)): ch.modulate.a = 0.4   # stopped by the Twin Vow
		add_child(ch)
