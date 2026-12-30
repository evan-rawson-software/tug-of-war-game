# The Siege Cart on the battle screen (rules: godot/tests/cart_test.gd): the chip under the round shows its way in both phases, it is drawn where
# the rules have it in the colour of who pushes it, a hit on a tower shows its number, and no other battle has any of it.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/cart_view_test.gd
extends "res://godot/tests/test.gd"

const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const Icons := preload("res://godot/ui/core/icons.gd")

func fr(n := 2) -> void:
	for i in n: await process_frame

func setup(twists: Array) -> Dictionary:
	var x: Dictionary = Ctl.sample_setup(7)
	x.opts["twists"] = twists
	return x

func run() -> bool:
	ok(Icons.TWIST.has("cart") and Sim.Twists.info("cart") != null, "it has its mark")
	var s = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(s); await fr(3)
	var gs := root.get_node_or_null("GameSettings")
	if gs: gs.guide.done = true
	s.start(setup(["cart"]), {"record": {}}); await fr(4)
	var st: Dictionary = s.ctl.st
	var cart = s.view.fx.cart
	var track = s.hud.track
	ok(track != null and track.is_visible_in_tree() and is_equal_approx(track.share, 0.5) and track.lead == -1, "its way is on the chip while you build")
	ok(cart.visible and is_equal_approx(cart.x, L.wx(st.cart.pos)), "it stands in the middle")
	s.ctl.start_round(); await fr(2)
	ok(st.phase == "combat", "the fight is on")
	st.units.clear(); Sim.indexUnits(st)
	for i in 3: Sim.makeUnit(st, 1, {"name": "Grunt", "kind": "melee", "n": 1, "hp": 1e6, "dmg": 0.0, "ivl": 1.0, "rng": 2.5, "spd": 0.0, "dt": "Slashing", "at": "Medium", "traits": {}}, 58.0, 0, "Orcs", "Earth", false, -4.0 + i * 4.0)
	for i in 200:
		await process_frame
		if st.cart.pos < 56.0 and st.t > 0.5: break
	await fr(20)
	ok(st.cart.lead == 1 and track.lead == 1 and track.share < 0.5, "the enemy pushes it, and the chip says so: %s, %.2f" % [st.cart, track.share])
	ok(absf(cart.x - L.wx(st.cart.pos)) < 0.6, "it is drawn where it is: %.2f, %.2f" % [cart.x, L.wx(st.cart.pos)])
	ok(cart.col.r > cart.col.b, "in the enemy's colour")
	st.cart.pos = 4.2
	for u in st.units: u.pos = 8.0
	for i in 200:
		await process_frame
		if cart.rams.size(): break
	ok(cart.rams.size() == 1 and cart.rams[0][0] == 0 and cart.rams[0][1] > 0 and not st.cart.up, "a hit on your tower shows its number")
	await fr(30)
	ok(not cart.on and not track.up, "and the cart is gone")
	s.start(setup([]), {"record": {}}); await fr(4)
	ok(not cart.visible and s.hud.track == null, "no other battle has one")
	s.queue_free(); await fr(2)
	return true
