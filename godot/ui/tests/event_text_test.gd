# What an event does is easy to see (Evan, 2027-01-02: "the text of the event is small and can be easy to miss"): on every event, alone and in a team
# of four, it stands right under the event's name, no writing on the screen is larger but the name's, none of it is cut off, and it keeps clear of the
# cards, the buttons and everything else. With a small and a full deck, few and many relics, at three window sizes and two text sizes.
# Run: godot --headless --path . -s godot/ui/tests/event_text_test.gd -- --instant
extends "res://godot/tests/test.gd"

const Shots := preload("res://godot/ui/tools/event_shots.gd")

var main: Node
var at := ""

func frames(n := 4) -> void:
	for i in n: await process_frame

func run() -> bool:
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://event_text/save"; steam.local_dir = "user://event_text/steam"
	steam.delete_file("run")
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://event_text/chronicle.json"
	root.add_child(main)
	await frames()
	gs.access.calm = true   # nothing slides in
	var relics: Array = GD.RUN.RELICS.map(func(r): return r.id)
	for px in [Vector2i(1280, 800), Vector2i(1920, 1080), Vector2i(2560, 1080)]:
		root.size = px; await frames()
		for text in ["normal", "xlarge"]:
			gs.access.text = text; main.apply_theme()
			for n in [1, 4]:
				for cards in [5, 14]:
					for ev in Shots.kinds():
						if n == 1 and ev.get("id") == "sundered": continue
						at = "%s, %s text, %d players, %d cards, %s" % [px, text, n, cards, ev.title]
						Shots.meet(main, ev, n, cards, relics.slice(0, 2 if cards == 5 else 12))
						await frames(6)
						look(ev)
						if n > 1: main.coop_leave(); await frames(1)
	gs.access.text = "normal"; main.apply_theme()
	return true

func look(ev: Dictionary) -> void:
	var s: Control = main.screen
	var board: Control = s.find_child("EventText", true, false)
	ok(board != null, at + ": it says what it does")
	if board == null: return
	var box := board.get_global_rect()
	var view := root.get_visible_rect()
	ok(view.encloses(box), "%s: the board is on the screen (%s of %s)" % [at, box, view])
	var lines: Array = board.find_children("*", "Label", true, false)
	var said := " ".join(lines.map(func(l): return l.text))
	if ev.kind == "bargain":
		var e: Dictionary = Run.EVENT(ev.id)
		ok(e.cost in said and e.gain in said and "Your next battle" in said, at + ": its cost and its gain")
		ok(("Everyone must accept" in said) == e.get("team", false), at + ": who has to accept")
	var large := 0
	for l in lines:
		large = maxi(large, l.get_theme_font_size("font_size"))
		ok(box.grow(1).encloses(l.get_global_rect()) and l.get_line_count() == l.get_visible_line_count() and l.size.y >= l.get_minimum_size().y, "%s: \"%s\" is whole" % [at, l.text])
	# the name right over it, and nothing else as large
	for l in s.find_children("*", "Label", true, false):
		if not l.is_visible_in_tree() or l in lines: continue
		var r: Rect2 = l.get_global_rect()
		if l.text == ev.title: ok(box.position.y - r.end.y < 30 and r.end.y <= box.position.y + 1, "%s: under its name (%d)" % [at, box.position.y - r.end.y])
		else: ok(l.get_theme_font_size("font_size") < large, "%s: \"%s\" is as large as what it does" % [at, l.text])
	# clear of the rest, and the rest of itself
	var boxes := {"the board": box}
	if s.shelf_node() != null:
		for i in s.shelf_node().items.size(): boxes["card %d" % i] = s.shelf_node().tile(i).get_global_rect()
	for x in [s.find_child("Inspector", false, false), main.team_strip]:
		if x != null and x.is_visible_in_tree(): boxes[x.name] = x.get_global_rect()
	for b in s.find_children("*", "Button", true, false):
		if b.text in ["Leave", "Accept", "Change", "Transform"]: boxes[b.text] = b.get_global_rect()
	if s._count != null: boxes["the count"] = s._count.get_parent().get_parent().get_global_rect()
	var names := boxes.keys()
	for i in names.size():
		var scrolls: bool = str(names[i]).begins_with("card") and _scroll(s.shelf_node()) != null
		ok(scrolls or view.grow(1).encloses(boxes[names[i]]), "%s: %s is on the screen (%s)" % [at, names[i], boxes[names[i]]])
		for j in i: ok(not boxes[names[i]].grow(-1).intersects(boxes[names[j]].grow(-1)), "%s: %s lies on %s" % [at, names[i], names[j]])
	if ev.kind == "bargain" and ev.id != "oath": ok(boxes["Accept"].position.y - box.end.y < 60, at + ": and the buttons right under it")

func _scroll(n: Node) -> ScrollContainer:
	while n != null and not n is ScrollContainer: n = n.get_parent()
	return n
