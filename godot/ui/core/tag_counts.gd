# How many different buildings you own of each faction and element, with the 2, 4 and 6 marks where a bonus switches on.
# Factions first, then elements, the most first.
extends HFlowContainer

const Kit := preload("res://godot/ui/core/kit.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")

static func count(run: Dictionary) -> Dictionary:
	var n := {}
	var seen := {}
	for p in run.pool:
		var d = Run.defFor(p)
		for k in ["f" + d.faction, "e" + d.element]:
			if seen.has(k + d.id): continue      # copies of one building count once
			seen[k + d.id] = true
			n[k] = int(n.get(k, 0)) + 1
	return n

func setup(run: Dictionary) -> Control:
	add_theme_constant_override("h_separation", 14); add_theme_constant_override("v_separation", 8)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	refresh(run)
	return self

func refresh(run: Dictionary) -> void:
	for c in get_children(): c.queue_free()
	var n := count(run)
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
		add_child(ch)
