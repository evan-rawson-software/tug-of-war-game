# What your buildings count for in each faction and element once they all stand (relics that add one included), with the
# 2, 4 and 6 marks where a bonus switches on. The battle counts the same way (sim.gd tagCounts). Factions first, then
# elements, the most first.
extends HFlowContainer

const Kit := preload("res://godot/ui/core/kit.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")

# what your relics add; the Allied Standard's to the faction you have most of (Sim._allied does it in the battle, for the whole team)
static func _bonus(run: Dictionary) -> Dictionary:
	var more := Run.tagBonus(run)
	if run.relics.has("r_allied") and run.pool.size():
		var top := Sim.topFaction(_defs(run), Run.copiesCount(run))
		more[top] = more.get(top, 0) + 1
	return more

# whether copies count too (Pell)
static func copies_count(run: Dictionary) -> bool: return Run.tagBonus(run).has(Sim.COPIES)

static func _defs(run: Dictionary) -> Array:
	return run.pool.map(func(p): return Run.defFor(p))

# extra: a building definition that isn't yours yet
static func _tags(run: Dictionary, extra = null) -> Dictionary:
	var defs := _defs(run)
	if extra != null: defs.append(extra)
	return _sum(defs, _bonus(run))

# what these buildings count for once they are yours: the Singing Spire takes the element most of them are of (Run.tune)
static func _sum(defs: Array, bonus: Dictionary) -> Dictionary:
	if defs.any(Sim.sings):
		var most := {"element": Sim.mostElement(defs, bonus)}
		defs = defs.map(func(d): return d.merged(most, true) if Sim.sings(d) else d)
	return Sim.tagCounts(defs, bonus)

static func count(run: Dictionary, extra = null) -> Dictionary:
	var n := {}
	var c := _tags(run, extra)
	for tag in c: n[("f" if tag in GD.FACTIONS else "e") + tag] = int(c[tag])
	return n

# what an offered building brings its faction and element to: {tag: [now, with it]} (Kit.badges shows it). An Aether building brings
# the elements it counts for; and a count that moves because the highest element changed, and your Aether buildings or the Singing Spire
# with it, is told too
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
	if r == null: return {}
	var up: Array = [r.tag] if r.get("tag") else [Sim.topFaction(_defs(run), Run.copiesCount(run))] if r.rule == "allied" and run.pool.size() else []   # Allied Standard: your top faction
	if up.is_empty(): return {}
	var more := _bonus(run)
	for tag in up: more[tag] = more.get(tag, 0) + 1
	return _moved(_tags(run), _sum(_defs(run), more), up)

# what giving the building with this key a new faction or element (axis) brings that tag to: [now, then]. For the tag it has now: what it
# falls to once it becomes `to` instead
static func retag_brings(run: Dictionary, key, axis: String, tag: String, to = null) -> Array:
	var defs := _defs(run)
	for i in defs.size():
		if run.pool[i].key == key:
			defs[i] = defs[i].duplicate()
			if to != null: defs[i][axis] = to
	return [int(_tags(run).get(tag, 0)), int(_sum(defs, _bonus(run)).get(tag, 0))]

# what your element counts move to once the building with this key is Aether (the Hollow Star): what it will count for, and every other that moves
static func star_brings(run: Dictionary, key) -> Dictionary:
	var then := _sum(run.pool.map(func(p): return Run.defFor(p if p.key != key else Run.starTurned(p))), _bonus(run))
	return _moved(_tags(run), then, Sim.topElements(then))

# ---------- what a bonus does, in one line (Evan, 2026-12-23: "When choosing relics, if they affect a bonus, say what the bonus does") ----------
# All of it comes from GD.BONUS_INFO: [name, what it does at 2, at 4, and "its name at 6: what it does"]; each line says itself who gets it
static func bonus_at(tag: String, step: int) -> String:
	var i: Array = GD.BONUS_INFO[tag]
	return i[3].get_slice(": ", 1) if step == 6 else i[step / 2]
static func bonus_name(tag: String, step: int) -> String:
	return GD.BONUS_INFO[tag][3].get_slice(":", 0) if step == 6 else GD.BONUS_INFO[tag][0]

# n: the count [now, then]. The step it reaches, by name; else, `next`, the one still ahead; "" when there is none.
static func bonus_line(tag: String, n: Array) -> String:
	var to := int(n[1])
	for step in [6, 4, 2]:   # a count can jump by more than one, when your Aether buildings or the Singing Spire move to it
		if int(n[0]) < step and to >= step: return _line(tag, step, "")
	for step in [2, 4, 6]:
		if to < step: return _line(tag, step, "At %d: " % step)
	return ""
# what a count gives now, or what the first step would
static func bonus_now(tag: String, n: int) -> String:
	return _line(tag, 6 if n >= 6 else 4 if n >= 4 else 2, "") if n >= 2 else bonus_line(tag, [n, n])
static func _line(tag: String, step: int, ahead: String) -> String:
	return "[b]%s%s:[/b] %s." % [ahead, bonus_name(tag, step), bonus_at(tag, step)]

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
