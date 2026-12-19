# The camp before the boss, the Vigil Fire (Evan, 2026-12-19: "Both"; src/run-ui.js renderCamp): choose one of three,
# Rest (a life back, greyed out with full lives), Temper (one free head start, as at the Tempering Anvil: pick a
# building below) or Trade (a market). It can be left without choosing. The 3D camp at dusk behind it.
extends "res://godot/ui/core/screen.gd"

const Shelf := preload("res://godot/ui/core/shelf.gd")

var _shelf: Shelf
var _keys: Array = []
var _rest: Button
var _trade: Button

func shows_hud() -> bool: return true
func can_pause() -> bool: return true
func music() -> String: return "camp"

func enter(_d := {}) -> void:
	guide_screen = "camp"
	var run: Dictionary = main.run
	var N: Dictionary = Run.NAMES()
	var C: Dictionary = Run.CFG()
	var op: Dictionary = Run.campOptions(run)
	var lives_max := int(C.lives)
	var col := make_column(10)
	col.add_child(Kit.ribbon(N.get("camp", "Camp"), "The last stop before the boss. Choose one: a life back, a free head start, or a market. The boss waits on the next floor.", "teal"))
	col.add_child(Kit.spacer(0, 0, true))
	var row := Kit.hbox(18)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	_rest = _option(row, "Rest", "hp", "Get a life back (%d of %d now)." % [int(run.lives), lives_max], "Take a life back", op.life,
		"Your lives are full (%d of %d)." % [lives_max, lives_max], func(): main.act(Run.campChoose(main.run, "life")), "gold")
	_option(row, "Temper", "upgrade", "One free head start, as at the %s: pick a building below." % N.get("upgradeNode", "Tempering Anvil"), "Show the buildings", op.head,
		"Every building already has the most head start (%d levels)." % int(C.headMax), func(): if _shelf: _shelf.tile(0).grab_focus(), "")
	_trade = _option(row, "Trade", "shop", "Open a market: buy buildings, relics and tower upgrades, or sell a building.", "Open the market", op.shop, "",
		func(): main.act(Run.campChoose(main.run, "shop")), "")
	col.add_child(row)
	if op.head:
		var box := make_inspector()
		_keys = Run.upgradable(run).filter(func(k): return Run.entry(run, k) != null)
		var items := []
		for k in _keys:
			var p = Run.entry(run, k)
			var d = Run.defFor(p)
			items.append({"def": d, "foot": "Lv %d → %d" % [1 + int(p.get("head", 0)), 2 + int(p.get("head", 0))],
				"detail": _detail.bind(p), "actions": _actions.bind(k, d)})
		col.add_child(section("Or give one building a head start"))
		_shelf = Shelf.new()
		_shelf.setup(items, {"inspector": box, "sel": 0, "columns": mini(7, items.size()), "width": 150, "gap": 14})
		_shelf.activated.connect(func(i): main.act(Run.campChoose(main.run, "head", _keys[i])))
		col.add_child(centered(_shelf))
	main.stage.show_scene("camp", {"lives": int(run.lives)}, "camp%d@%s" % [int(run.seed), str(run.at)])
	action_bar([Kit.btn("Leave without choosing", "", func(): main.act(Run.leave(main.run)), "back")])

# one of the three choices: a dark card with a title, a line, and its button (or why it can't be taken)
func _option(row: Control, title: String, icon: String, text: String, label: String, ok: bool, why: String, fn: Callable, kind: String) -> Button:
	var p := Kit.panel("DarkFrame")
	p.custom_minimum_size = Vector2(370, 0)
	var v := Kit.vbox(10)
	p.add_child(v)
	var h := Kit.hbox(12)
	var tex: Texture2D = Icons.glyph(icon, Color("#ff8a7a"), 56) if icon == "hp" else Icons.badge(icon, 96)
	if tex: h.add_child(Kit.icon(tex, 52))
	h.add_child(Kit.label(title, "Subhead"))
	v.add_child(h)
	var t := Kit.label(text, "Sub", true)
	t.custom_minimum_size.x = 320
	v.add_child(t)
	if not ok and why != "":
		v.add_child(Kit.label(why, "Small", true))
	v.add_child(Kit.spacer(0, 0, true))
	var b := Kit.btn(label, kind if ok else "", fn, "main" if kind == "gold" else "")
	b.name = "Camp" + title
	b.disabled = not ok
	b.custom_minimum_size = Vector2(320, 64)
	v.add_child(b)
	row.add_child(p)
	return b

func _detail(p: Dictionary) -> Control:
	var d = Run.defFor(p)
	var extra := "[b]Head start:[/b] %s" % Run.describeHeadStart(p, 1)
	if int(p.get("head", 0)): extra += "\n[color=#6b5638]Now: %s[/color]" % Run.describeHeadStart(p)
	extra += "\n[color=#6b5638]For the rest of the run, like enemy buildings that arrive upgraded. In-battle levels go on top.[/color]"
	return Kit.sheet(d, {"picture": main.pictures.picture(d), "title": main.pool_title(p), "extra": extra})

func _actions(k: String, d: Dictionary) -> Array:
	var b := Kit.btn("Temper " + d.name, "gold", func(): main.act(Run.campChoose(main.run, "head", k)), "main")
	b.custom_minimum_size = Vector2(440, 70)
	return [b]

func default_focus() -> Control:
	if _rest and not _rest.disabled: return _rest
	return _trade
