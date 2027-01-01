# The first battle of a session: the screen is added and started in the same frame, as the run's router does, and no
# pointer has moved yet. No HUD panel may cover the battlefield (Evan, 2026-12-21: "a big dark rectangle appears on the
# screen in the middle and then goes away when I move the mouse": the status strip was laid out before its text had a
# width, about 2,000 pixels tall, and kept that size until something laid the HUD out again).
# And the models' looks that the battles before it showed are let go once there are too many.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/first_frame_test.gd
extends SceneTree

const HOLDERS := ["Banner"]      # full-screen holders that draw nothing themselves

func _init() -> void:
	_run.call_deferred()

func _run() -> void:
	var fails := 0
	var Ink = load("res://godot/ink/ink.gd")
	var shown = Ink.Source.new(); Ink._src["test"] = shown      # the looks of an evening of battles (ink.gd trim)
	for size in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		root.size = size
		var s = load("res://godot/battle_ui/battle_screen.tscn").instantiate()
		root.add_child(s)
		var Ctl = load("res://godot/battle_ui/battle_controller.gd")
		for i in 300: shown.meshes["look %d" % i] = null
		s.start(Ctl.sample_setup(7), {"record": {}})
		if shown.meshes.size(): print("FAIL: a battle begins with every look of the battles before it still in memory"); fails += 1
		await process_frame
		await process_frame
		var vs: Vector2 = s.hud.root.get_viewport_rect().size
		for c in s.hud.root.get_children():
			if not (c is Control) or not c.visible or String(c.name) in HOLDERS or c.name == "Console": continue
			var r: Rect2 = c.get_global_rect()
			if r.size.y > vs.y * 0.35 or r.position.y < -1.0:
				print("FAIL %s: %s covers %s of %s two frames in" % [size, c.name, r, vs]); fails += 1
		s.queue_free()
		await process_frame
	print("first frame test: %s" % ("OK" if fails == 0 else "%d failures" % fails))
	quit(1 if fails else 0)
