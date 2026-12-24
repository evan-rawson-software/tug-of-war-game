# What your buildings count for in each faction and element once they all stand (relics that add one included), with the
# 2, 4 and 6 marks where a bonus switches on. The battle counts the same way (sim.gd tagCounts). Factions first, then
# elements, the most first.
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
	return Sim.tagCounts(defs, Run.tagBonus(run))

static func count(run: Dictionary, extra = null) -> Dictionary:
	var n := {}
	var c := _tags(run, extra)
	for tag in c: n[("f" if tag in GD.FACTIONS else "e") + tag] = int(c[tag])
	return n

# what an offered building brings its faction and element to: {tag: [now, with it]} (Kit.badges shows it). An Aether building brings
# the elements it counts for; and when you own one, a count that moves because the highest element changed is told too
static func brings(run: Dictionary, def: Dictionary) -> Dictionary:
	var now := _tags(run)
	var then := _tags(run, def)
	return _moved(now, then, [def.faction] + (Sim.topElements(then) if def.element == GD.AETHER else [def.element]))

static func _moved(now: Dictionary, then: Dictionary, always: Array) -> Dictionary:
	var n := {}
	for tag in always + GD.ELEMENTS.filter(func(el): return int(now.get(el, 0)) != int(then.get(el, 0))):
		n[tag] = [int(now.get(tag, 0)), int(then.get(tag, 0))]
	return n

# the elements this run's Aether buildings count for now
static func aether_as(run: Dictionary) -> Array:
	return Sim.topElements(_tags(run))

# what a relic brings its faction or element to, the same way; nothing for one with a rule of its own
static func relic_brings(run: Dictionary, id: String) -> Dictionary:
	var r = Run.RELIC(id)
	if r == null or not r.get("tag"): return {}
	var more := Run.tagBonus(run)
	more[r.tag] = more.get(r.tag, 0) + 1
	return _moved(_tags(run), Sim.tagCounts(_defs(run), more), [r.tag])

# what giving the building with this key a new faction or element (axis) brings that tag to: [now, then]. For the tag it has now: what it
# falls to once it becomes `to` instead
static func retag_brings(run: Dictionary, key, axis: String, tag: String, to = null) -> Array:
	var defs := _defs(run)
	for i in defs.size():
		if run.pool[i].key == key:
			defs[i] = defs[i].duplicate()
			if to != null: defs[i][axis] = to
	return [int(_tags(run).get(tag, 0)), int(Sim.tagCounts(defs, Run.tagBonus(run)).get(tag, 0))]

# what your element counts move to once the building with this key is Aether (the Hollow Star): what it will count for, and every other that moves
static func star_brings(run: Dictionary, key) -> Dictionary:
	var then := Sim.tagCounts(run.pool.map(func(p): return Run.defFor(p if p.key != key else p.merged({"element": GD.AETHER}, true))), Run.tagBonus(run))
	return _moved(_tags(run), then, Sim.topElements(then))

# ---------- what a bonus does, in one line (Evan, 2026-12-23: "When choosing relics, if they affect a bonus, say what the bonus does") ----------
# All of it comes from GD.BONUS_INFO: [name, what it does at 2, its number at 4 (or what it adds), what 6 adds]
static func bonus_at(tag: String, step: int) -> String:
	var i: Array = GD.BONUS_INFO[tag]
	var does: String = i[1]
	if step == 6: does = i[3].get_slice(": ", 1)
	elif step == 4:
		var pct := RegEx.create_from_string("\\d+%")
		var more: Array = pct.search_all(i[2]).map(func(m): return m.get_string())
		if more.size() and pct.search_all(does).size() == more.size():   # the same words with the numbers of 4
			for m in pct.search_all(does): does = does.erase(m.get_start(), m.get_string().length()).insert(m.get_start(), more.pop_front())
		else: does += ", " + i[2]
	return does
static func bonus_name(tag: String, step: int) -> String:
	return GD.BONUS_INFO[tag][3].get_slice(":", 0) if step == 6 else GD.BONUS_INFO[tag][0]

# n: the count [now, then]. The step it reaches, by name; else, `next`, the one still ahead; "" when there is none.
static func bonus_line(tag: String, n: Array) -> String:
	var to := int(n[1])
	for step in [6, 4, 2]:   # a count can jump by more than one, when your Aether buildings move to it
		if int(n[0]) < step and to >= step: return _line(tag, step, "")
	for step in [2, 4, 6]:
		if to < step: return _line(tag, step, "At %d: " % step)
	return ""
# what a count gives now, or what the first step would
static func bonus_now(tag: String, n: int) -> String:
	return _line(tag, 6 if n >= 6 else 4 if n >= 4 else 2, "") if n >= 2 else bonus_line(tag, [n, n])
static func _line(tag: String, step: int, ahead: String) -> String:
	var who := "" if step == 6 else ", %s only" % tag if step == 2 else ", whole army"
	return "[b]%s%s[/b]%s: %s." % [ahead, bonus_name(tag, step), who, bonus_at(tag, step)]

func setup(run: Dictionary) -> Control:
	add_theme_constant_override("h_separation", 14); add_theme_constant_override("v_separation", 8)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	refresh(run)
	return self

func refresh(run: Dictionary, extra = null) -> void:
	for c in get_children(): c.queue_free()
	var n := count(run, extra)
	var keys := n.keys()
	keys.sort_custom(func(a, b): return a[0] > b[0] if a[0] != b[0] else (n[a] > n[b] if n[a] != n[b] else a < b))
	for k in keys:
		var tex: Texture2D = Icons.faction(k.substr(1), 64) if k[0] == "f" else Icons.element(k.substr(1), 64)
		var ch := Kit.chip(tex, str(n[k]), "Subhead", 30, "%s: %d" % [k.substr(1), n[k]])
		if k[0] == "e": Kit.ElementTip.put(ch, k.substr(1), "%s: %d" % [k.substr(1), n[k]])
		var pips := Kit.rich("", "")
		pips.fit_content = true; pips.autowrap_mode = TextServer.AUTOWRAP_OFF; pips.custom_minimum_size.x = 80
		for f in ["normal_font_size", "bold_font_size"]: pips.add_theme_font_size_override(f, Kit.Theme_.least(20))
		var pt := ""
		for m in [2, 4, 6]:
			pt += ("[bgcolor=#c9932f][color=#2a1a08][b] %d [/b][/color][/bgcolor] " % m) if int(n[k]) >= m else ("[bgcolor=#2e2833][color=#8d8592] %d [/color][/bgcolor] " % m)
		pips.text = pt
		pips.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		ch.add_child(pips)
		add_child(ch)
