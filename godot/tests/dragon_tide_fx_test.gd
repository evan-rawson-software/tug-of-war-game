# What the Dragonkin and the Tidefolk do is seen and heard (docs/unit-abilities.md): every event their rules send is drawn from its start to its
# end on a real battle view, leaves nothing behind and has a sound; the two waves roll from tower to tower; and what lasts on a unit is drawn while
# it lasts: a flyer brought down sinks and climbs again, a Dragon is bigger and has wings, wrath and haste show.
#   godot --headless --path . -s godot/tests/dragon_tide_fx_test.gd
extends "res://godot/tests/test.gd"

const View := preload("res://godot/battle/battle_view.tscn")
const Units := preload("res://godot/battle/battle_units.gd")
const Sounds := preload("res://godot/ui/core/sound_map.gd")
const DT := 0.05
# event: whose, how long, and which of battle_fx.gd's small shapes must be there while it lives ("" for none of its own)
const EVENTS := {
	"kindle": ["dr_shadow", 0.5, "flame"], "dread": ["t_earth", 0.6, "joint"], "down": ["dr_storm", 0.5, ""], "boil": ["t_fire", 0.6, "drop"], "breath": ["n_kaelith", 0.7, "flame"],
	"scales": ["n_kaelith", 0.4, "flame"], "wings": ["n_kaelith", 0.6, "flame"], "dragonform": ["n_kaelith", 1.0, "flame"], "dragon": ["dr_earth", 1.2, "flame"],
	"sunthrow": ["dr_light", 0.35, "lance"], "hoard": ["dr_earth", 0.7, "coin"], "fury": ["dr_shadow", 0.5, ""], "moonmend": ["t_light", 0.6, "cut"],
	"grasp": ["n_nereza", 0.9, "joint"], "kraken": ["n_nereza", 1.0, "joint"], "tentacle": ["n_nereza", 0.4, "joint"], "surge": ["c_pier", 0.6, "drop"],
}
var view
var st: Dictionary

func run() -> bool:
	await process_frame
	view = View.instantiate(); root.add_child(view); view.auto_draw = false
	await process_frame
	_all_there()
	for calm in [false, true]:
		view.fx.calm = calm; view.power.set_calm(calm)
		for a in EVENTS: _seen(a)
		for k in ["tide", "high", "wave"]: for side in 2: _rolls(k, side)
	_between()
	_falls()
	_leaps()
	_dragon()
	_shoots()
	_hatches()
	_lasts()
	view.queue_free(); await process_frame
	return true

# no event of the rules is missing from the list
func _all_there() -> void:
	var re := RegEx.create_from_string("Sim\\.ab\\(st, \"(\\w+)\"")
	for m in re.search_all(FileAccess.get_file_as_string("res://godot/sim/dragon_tide.gd")): ok(EVENTS.has(m.get_string(1)), m.get_string(1) + " is tested here")
	for k in ["tide", "hightide", "wave"]: ok(Sounds.EFFECT.has(k), k + " has a sound")

func _lane() -> void:
	st = Sim.newBattle(["h_earth"], Sim.rollEnemy(3))
	Sim.startRound(st)
	st.units.clear(); st.bySide[0].clear(); st.bySide[1].clear()
	for s in st.sides: s.towerCd = 1e9
	view.show_battle(st)

func _put(id: String, side: int, pos: float, lat := 0.0) -> Sim.Unit:
	var def: Dictionary = GD.DEF[id]; var spec: Dictionary = def.unit.duplicate(true)
	spec.traits = {}
	var u := Sim.makeUnit(st, side, spec, pos, null, def.faction, def.element, false, lat)
	u.hero = def.get("hero", false); u.spd = 0.0; u.cd = 1e9
	return u

static func by(a: float, b: float, d: float) -> bool: return absf(a - b) <= d

func _tick() -> void:
	st.t += DT; view.alpha = 1.0; view.draw(DT)
	for f in st.fx: f.t -= DT
	st.fx = st.fx.filter(func(f): return f.t > 0)

func _bits() -> int: return view.fx.bits.values().reduce(func(n, b): return n + b.n, 0)

func _seen(a: String) -> void:
	var E: Array = EVENTS[a]; var x := {}
	_lane()
	var me := _put(E[0], 0, 45.0); var ally := _put("h_earth", 0, 47.0, 2.0); var foe := _put("e_frost" if a == "down" else "h_fire", 1, 53.0)
	view.draw(DT); view.draw(DT)
	var at = me
	match a:
		"kindle", "boil", "tentacle": at = foe; x = {"r": 3.0}
		"dread": at = foe; x = {"on": foe.id}
		"down": at = foe; x = {"on": foe.id}; foe.flying = false; foe.downT = 9.0
		"breath": x = {"b": Sim.pt(foe), "r": 3.5}
		"scales": at = foe; x = {"on": foe.id}
		"wings": x = {"b": Sim.pt(foe), "r": 4.0}
		"sunthrow": x = {"b": Sim.pt(foe), "fly": false, "air": 0.3}
		"hoard": x = {"r": 6.0, "ids": [ally.id]}
		"fury", "moonmend": x = {"ids": [ally.id]}
		"grasp": x = {"ids": [foe.id]}; foe.dragOn = true
		"kraken": x = {"ids": [foe.id]}
	var heard := [0]; var hear := func(kind: String, _at: Vector3): if kind == a: heard[0] += 1
	view.fx.heard.connect(hear)
	Sim.ab(st, a, me, at, E[1], x)
	var most := 0; var drawn := 0
	for i in int(E[1] / DT) + 26:
		_tick()
		if E[2] != "": most = maxi(most, view.fx.bits[E[2]].n)
		drawn = maxi(drawn, view.fx.glow.n + view.fx.streaks.n + view.fx.puff.n + view.fx.rings.n)
	view.fx.heard.disconnect(hear)
	ok(drawn > 0, a + " lights up")
	ok(E[2] == "" or most > 0, a + " shows its " + E[2])
	ok(_bits() == 0, "%s leaves nothing behind: %d" % [a, _bits()])
	ok(heard[0] == 1 and Sounds.ABILITY.has(a), a + " is heard once")

# a wave runs all the way from its side's tower to the other's, the big ones higher
var _high := {}
func _rolls(k: String, side: int) -> void:
	_lane()
	var mine := _put("t_earth", side, 50.0); var foe := _put("h_earth", 1 - side, 55.0)
	st.sides[side].levels["Tidefolk"] = 4
	view.draw(DT); view.draw(DT)
	var from := foe.pos; var x0: float = view.units.recs[foe.id].x
	if k == "wave": foe.pos += 8.0 * (1 if side == 0 else -1)
	st.fx.append({"k": "wave" if k == "wave" else "tide", "s": side, "o": side, "t": 1.6 if k == "wave" else 1.2, "strip": -1, "high": k == "high"})
	var xs := []; var top := 0.0; var held := 0.0
	for i in 40:
		_tick()
		var b = view.fx.bits.swell
		if b.n: xs.append(b.buf[3]); top = maxf(top, Vector3(b.buf[1], b.buf[5], b.buf[9]).length())
		if i == 1:
			held = absf(view.units.recs[foe.id].x - x0)
			var c: Color = view.fx.abilities.sea._waves[0].col
			ok(c.b > c.r if side == 0 else c.r > c.b, "%s is %s" % [k, "blue, yours" if side == 0 else "red, the enemy's"])
	var who := "%s, side %d" % [k, side]
	ok(xs.size() >= 20, "%s is seen for a second or more: %d frames" % [who, xs.size()])
	var dir := 1.0 if side == 0 else -1.0
	ok(range(1, xs.size()).all(func(i): return (xs[i] - xs[i - 1]) * dir > 0) and absf(xs[-1] - xs[0]) > 45.0, who + " rolls from tower to tower")
	ok(view.fx.bits.swell.n == 0 and view.fx.abilities.sea._waves.is_empty(), who + " is gone after that")
	if side == 0: _high[k] = top
	elif k == "wave": ok(_high.tide < _high.high and _high.high < _high.wave, "each is higher than the one before: %s" % [_high])
	if k == "wave":
		ok(held < 0.5, "%s: nobody is thrown back before the water is there (%.2f)" % [who, held])
		ok(by(view.units.recs[foe.id].x, x0 + 4.0 * dir, 0.2) and from != foe.pos, who + ": then it is where the rules have it")
	ok(not mine.dead, who)

# his button is pressed between two ticks: the picture gets the wave a frame before the units move
func _between() -> void:
	_lane()
	st.sides[0].cmd = GD.RUN.COMMANDERS.filter(func(c): return c.id == "oren")[0]
	var foe := _put("h_earth", 1, 60.0); view.draw(DT); view.draw(DT)
	var r = view.units.recs[foe.id]; var x0: float = r.x
	view.alpha = 0.3; Sim.DragonTide.wave(st, 0); view.draw(0.016); view.draw(0.016)
	_tick(); _tick()
	ok(absf(r.x - x0) < 0.3, "sent between two ticks, it still waits for the water: %.2f" % (r.x - x0))
	for i in 40: _tick()
	ok(by(r.x, x0 + 4.0, 0.2), "and is thrown as far: %.2f" % (r.x - x0))

# brought down, it sinks without a jump, stays down, and climbs again
func _falls() -> void:
	for id in ["e_frost", "b_storm", "o_storm", "de_earth", "u_shadow"]:
		_lane()
		var u := _put(id, 1, 55.0)
		for i in 8: _tick()
		var r = view.units.recs[u.id]; var up: float = r.node.position.y; var top: float = view.units.top_of(r)
		u.flying = false; u.downT = 1.0
		var worst := 0.0; var last := up
		for i in 12: _tick(); worst = maxf(worst, absf(r.node.position.y - last)); last = r.node.position.y
		ok(last < up - 0.25 and by(top - view.units.top_of(r), up - last, 0.02), "%s is down, and its bar with it (%.2f)" % [u.name, up - last])
		ok(worst < (up - last) * 0.5, u.name + " doesn't drop in one frame")
		ok(r.node.position.y + r.kind.low * r.kind.scale < 0.45, "%s is near the ground: %.2f" % [u.name, r.node.position.y + r.kind.low * r.kind.scale])
		u.flying = true; u.downT = 0.0
		for i in 20: _tick()
		ok(by(view.units.top_of(r), top, 0.01), u.name + " is up again")

# Kaelith flies over: he is seen between the two places, above the ground, and lands on the second
func _leaps() -> void:
	_lane()
	var me := _put("n_kaelith", 0, 45.0); _put("h_fire", 1, 62.0)
	view.draw(DT); view.draw(DT)
	var r = view.units.recs[me.id]; var x0: float = r.x; var y0: float = r.node.position.y
	var from := Sim.pt(me); me.pos = 60.0; Sim.ab(st, "wings", me, from, 0.6, {"b": Sim.pt(me), "r": 4.0})
	var up := 0.0; var between := 0
	for i in 14:
		_tick(); up = maxf(up, r.node.position.y - y0)
		if r.x > x0 + 1.0 and r.x < x0 + 6.5: between += 1
	ok(up > 1.5 and between >= 3, "he flies: %.1f up, %d frames on his way" % [up, between])
	ok(by(r.x, x0 + 7.5, 0.05) and by(r.node.position.y, y0, 0.05), "and lands")

# whoever turns is drawn as the Dragon where it stands (Kaelith as his own, once he has reared up), grows to its full size, and is itself again
func _dragon() -> void:
	for id in ["h_earth", "h_fire", "o_storm", "n_kaelith"]:
		_lane()
		var u := _put(id, 0, 50.0)
		for i in 8: _tick()
		var r = view.units.recs[u.id]; var top: float = view.units.top_of(r); var size: float = r.size; var was: String = r.kind.slug; var x: float = r.x
		if id == "n_kaelith": u.formRound = st.round; Sim.ab(st, "dragonform", u, u, 1.0)
		else: u.dragon = true; Sim.ab(st, "dragon", u, u, 1.2)
		for i in 14: _tick()
		r = view.units.recs[u.id]
		if id == "n_kaelith": ok(r.kind.slug == was and r.anim == "ability", "he rears up first"); for i in 20: _tick()
		r = view.units.recs[u.id]
		ok(r.kind.slug == ("kaelith_dragon" if id == "n_kaelith" else "dragon") and by(r.x, x, 0.01), "%s has a Dragon's own model: %s" % [u.name, r.kind.slug])
		ok(r.form == 1.0 and view.units.top_of(r) > top and by(r.size, size, 0.01), "%s has grown to its full size: %.2f, before %.2f" % [u.name, view.units.top_of(r), top])
		if id == "n_kaelith": u.formRound = st.round - 1
		else: u.dragon = false
		for i in 14: _tick()
		r = view.units.recs[u.id]
		ok(r.kind.slug == was and by(r.x, x, 0.01) and by(view.units.top_of(r), top, 0.01) and by(r.size, size, 0.01), u.name + " is itself again")

# The Dragon and the new flyers shoot from their mouths, the Harpoon Cannon a harpoon out of its barrel
func _shoots() -> void:
	for q in [["h_fire", "orb", true], ["t_storm", "harpoon", false], ["t_fire", "orb", false], ["t_light", "orb", false], ["dr_light", "spear", false], ["dr_storm", "orb", false], ["dr_frost", "orb", false]]:
		_lane()
		var u := _put(q[0], 0, 45.0); var foe := _put("h_earth", 1, 53.0); u.dragon = q[2]; u.tg = foe
		view.draw(DT); view.draw(DT)
		u.cd = 0.05; Sim.tick(st, DT); view.draw(0.0)
		var got: Array = view.fx._shots.filter(func(s): return s.r != null and s.r.u == u); var r = view.units.recs[u.id]
		ok(got.size() == 1 and got[0].kind == q[1], "%s shoots its %s: %s" % [u.name, q[1], got.map(func(s): return s.kind)])
		if got.size(): ok(Vector2(got[0].from.x - r.x, got[0].from.z - r.z).length() < 3.5 and got[0].from.y > 0.3 and got[0].from.y < view.units.top_of(r) * 1.35 and got[0].from.y != 1.6, "%s: from itself (%s)" % [u.name, got[0].from - Vector3(r.x, 0, r.z)])

# The Golden Egg is broken from round 4 on
func _hatches() -> void:
	var BM = load("res://godot/battle_ui/building_models.gd"); var egg: Dictionary = GD.DEF.q_egg
	ok(range(1, 7).map(func(n): return BM.hatched({"round": n}, egg)) == [false, false, false, true, true, true], "it hatches in round 4")
	ok(not BM.hatched({"round": 9}, GD.DEF.h_earth) and not BM.hatched({"round": 9}, GD.DEF.q_whirlpool), "nothing else does")

# wrath only on hurt units of a side that has it, haste on whoever is hastened
func _lasts() -> void:
	_lane()
	var u := _put("dr_shadow", 0, 50.0)
	for i in 30: _tick()
	var calm_glow: int = view.fx.glow.n
	u.hp = u.maxHp * 0.2; _tick()
	ok(view.fx.bits.flame.n == 0 and view.fx.glow.n == calm_glow, "no wrath without the bonus")
	st.sides[0].levels["Dragonkin"] = 2; _tick()
	ok(view.fx.bits.flame.n == 1 and view.fx.glow.n > calm_glow, "it burns with it")
	u.hp = u.maxHp; _tick()
	ok(view.fx.bits.flame.n == 0, "not while it is whole")
	for i in 20: _tick()
	var before: int = view.fx.streaks.n
	u.quickT = 2.0; _tick()
	ok(view.fx.streaks.n > before, "whoever is hastened shows it")
