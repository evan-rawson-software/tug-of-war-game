# The Tempering Anvil (src/run-ui.js renderUpgradeNode): one free head start; the chosen pool building arrives one
# level higher in every battle for the rest of the run. The forge in 3D with your buildings round it.
extends "res://godot/ui/core/screen.gd"

const Shelf := preload("res://godot/ui/core/shelf.gd")

var _shelf: Shelf
var _keys: Array = []

func shows_hud() -> bool: return true
func can_pause() -> bool: return true
func music() -> String: return "camp"
func shelf_node() -> Node: return _shelf

func enter(_d := {}) -> void:
	guide_screen = "upgradeNode"
	var run: Dictionary = main.run
	var N: Dictionary = Run.NAMES()
	var col := make_column(10)
	col.add_child(Kit.ribbon(N.get("upgradeNode", "Upgrade"), "One free head start: one of your buildings arrives one level higher in every battle for the rest of the run.", "red"))
	col.add_child(Kit.spacer(0, 0, true))
	var box := make_inspector()
	_keys = Run.upgradable(run).filter(func(k): return Run.entry(run, k) != null)
	var items := []
	for k in _keys:
		var p = Run.entry(run, k)
		var d = Run.defFor(p)
		items.append({"def": d, "foot": "Lv %d → %d" % [1 + int(p.get("head", 0)), 2 + int(p.get("head", 0))],
			"detail": _detail.bind(p), "actions": _actions.bind(k, d)})
	col.add_child(section("Choose a building to temper"))
	if items.is_empty():
		col.add_child(Kit.label("No building in your deck can take a head start.", "Sub"))
	else:
		_shelf = Shelf.new()
		_shelf.setup(items, {"inspector": box, "sel": 0, "columns": mini(7, items.size()), "width": 156, "gap": 14})
		_shelf.activated.connect(func(i): main.run_act("upgradeNode", [_keys[i]]))
		col.add_child(centered(_shelf))
	main.stage.show_scene("anvil", {"defs": items.map(func(x): return x.def)}, "forge%d@%s" % [int(run.seed), str(run.at)])
	action_bar([Kit.btn("Leave without a head start", "", func(): main.run_act("leave"), "back")])

func _detail(p: Dictionary) -> Control:
	var d = Run.defFor(p)
	var extra := "[b]Head start:[/b] %s" % Run.describeHeadStart(p, 1)
	if int(p.get("head", 0)): extra += "\n[color=#6b5638]Now: %s[/color]" % Run.describeHeadStart(p)
	extra += "\n[color=#6b5638]For the rest of the run, like enemy buildings that arrive upgraded. In-battle levels go on top.[/color]"
	return Kit.sheet(d, {"picture": main.pictures.picture(d), "title": main.pool_title(p), "extra": extra})

func _actions(k: String, d: Dictionary) -> Array:
	var b := Kit.btn("Temper " + d.name, "gold", func(): main.run_act("upgradeNode", [k]), "main")
	b.custom_minimum_size = Vector2(440, 70)
	return [b]

func default_focus() -> Control:
	return _shelf.tile(0) if _shelf else null
