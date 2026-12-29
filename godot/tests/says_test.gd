# What a path, a bonus or a panel says is what comes (critic pass 26): Bleed and Poison darts deal their whole share, every dodge readies
# Ambush, burning ground is no hit, a Titan's panel counts its growth, an aura's Upgrade button stops at the most auras give, a building
# that its upgrade makes a champion shows its whole group before it too, and Fenja's cages say the level that sent the unit.
# Run: godot --headless --path . -s godot/tests/says_test.gd
extends "res://godot/tests/test.gd"

const Ctl := preload("res://godot/battle_ui/battle_controller.gd")
const NOBODY := {"name": "x", "factions": [], "elements": [], "pool": [], "opening": [], "seed": 5, "tier": 1}
var st

func run() -> bool:
	_drips(); _dodges(); _ground(); _titan(); _cap(); _champion(); _cage()
	return true

func fresh(ids := [], twists := [], rules := {}) -> void:
	st = Sim.newBattle(ids, NOBODY, {"player": {"gold": 1e6, "rules": rules}, "twists": twists})
	Sim.setUnlocked(st.sides[0], 30)
func mk(side: int, id: String, x: float, o := {}, lat := 0.0) -> Sim.Unit:
	return Sim.makeUnit(st, side, GD.DEF[id].unit.duplicate(true).merged(o, true), x, 0, GD.DEF[id].faction, GD.DEF[id].element, false, lat)
func ctl_with(ids: Array, rules := {}):
	var c = Ctl.new()
	c.start({"playerIds": ids, "enemy": NOBODY, "opts": {"player": {"gold": 1e6, "rules": rules}}})
	Sim.setUnlocked(c.side(), 30)
	return c
func nums(t: String) -> Array:   # the numbers of a line, without its icons
	var r := RegEx.create_from_string("\\[img[^\\]]*\\][^\\[]*\\[/img\\]|\\[[^\\]]*\\]|res://\\S*")
	return Array(r.sub(t, " ", true).split(" ", false)).map(func(x): return x.trim_prefix("+").trim_suffix("%")).filter(func(x): return x.is_valid_float()).map(func(x): return float(x))

func _drips() -> void:
	for x in [["bleed", 0.2, 0.7], ["poison", 0.3, 1.1], ["bleed", 0.2, 5.0]]:
		fresh(); Sim.startRound(st)
		var a := mk(0, "h_earth", 40, {"traits": {x[0]: x[1]}}); var foe := mk(1, "h_earth", 42, {"hp": 1e7})
		a.cd = 1e9; foe.cd = 1e9
		var hits := 0.0
		for i in 12:
			var was := foe.hp
			Sim.hitUnit(st, a, foe); hits += was - foe.hp
			for k in roundi(x[2] / 0.05): st.phase = "combat"; st.time = 1.0; Sim.tick(st, 0.05)
			a.pos = 40.0; foe.pos = 42.0; a.cd = 1e9; foe.cd = 1e9
		for k in 65: st.phase = "combat"; st.time = 1.0; Sim.tick(st, 0.05)
		var more: float = (1e7 - foe.hp - hits) / hits
		ok(absf(more - x[1]) < 0.03, "%s, a hit every %ss: %.3f more, not %s" % [x[0], x[2], more, x[1]])

func _dodges() -> void:
	for how in [{"blink": 5}, {"phase": 1.0}]:
		fresh(); Sim.startRound(st); st.sides[0].levels = {"Shadow": 6}
		var u := mk(0, "e_shadow", 40, {"traits": how}); var e := mk(1, "h_earth", 42)
		Sim.hitUnit(st, e, u)
		ok(u.hp == u.maxHp and u.ambush, "%s is a dodge, so the next attack is an Ambush" % [how])

func _ground() -> void:
	fresh([], ["scorch"]); Sim.startRound(st)
	var u := mk(0, "e_shadow", st.laneLen / 2.0, {"spd": 0.0}); mk(1, "h_earth", st.laneLen / 2.0 + 6, {"spd": 0.0, "hp": 1e6}, 3.0)
	u.sneakOn = false; u.cd = 1e9
	var at := u.pos
	for i in 12: Sim.tick(st, 0.05)
	ok(u.hp < u.maxHp and u.pos == at and u.blinkCd <= 0, "Scorched Ground burns a Nightblade and sets off no Shadowstep")

func _titan() -> void:
	var c = ctl_with(["c_cradle"])
	var b = Sim.place(c.st, 0, "c_cradle", 1, 2)
	for r in [2, 3, 5, 9]:
		c.st.phase = "build"; c.st.round = r; c.st.units = []; Sim.indexUnits(c.st)
		var says: Dictionary = c.as_sent(c.side(), b)
		c.st.round = ceili(r / 3.0) * 3
		Sim.startRound(c.st)
		var t: Sim.Unit = c.st.units.filter(func(u): return u.name == "Stone Titan")[0]
		ok(is_equal_approx(says.hp, t.maxHp) and is_equal_approx(says.dmg, t.dmg), "round %d: the panel says %d health, the next Titan has %d" % [r, says.hp, t.maxHp])

func _cap() -> void:
	var c = ctl_with(["d_storm", "h_earth"])
	var pike = Sim.place(c.st, 0, "h_earth", 1, 3); var rod = Sim.place(c.st, 0, "d_storm", 4, 3)
	ok(Sim.has_same(Sim.auraTouch(c.side(), rod), pike), "the Rod stands beside the Pikeyard")
	var plain: float = Sim.effectiveSpec(c.side(), pike).dmg / (1 + 0.15)
	for i in 6:
		c.sel_uid = rod.uid
		var said: Array = nums(c.next_level())
		Sim.upgrade(c.st, 0, rod.uid, "B")
		var now: float = 100 * (Sim.effectiveSpec(c.side(), pike).dmg / plain - 1)
		ok(said.size() == 4 and absf(said[3] - now) < 0.6, "Lv %d: the button says +%s, it gives +%.0f%%" % [rod.level, said, now])

func _champion() -> void:
	var c = ctl_with(["c_dais", "h_fire", "h_earth"])
	var dais = Sim.place(c.st, 0, "c_dais", 3, 3)
	var got := []
	for id in ["h_fire", "h_earth"]:
		for at in c.side().unlocked:
			var b = Sim.place(c.st, 0, id, at.x, at.y)
			if b == null: continue
			if Sim.has_same(Sim.auraTouch(c.side(), dais), b): got.append(b); break
			Sim.sell(c.st, 0, b.uid)
	ok(got.size() == 2, "both stand beside the Dais")
	var other = got.filter(func(b): return not Sim.champions(c.side()).has(b))[0]
	var n: float = c.as_sent(c.side(), other).n; var one: float = c.as_sent(c.side(), other).hp
	c.sel_uid = other.uid
	var said: Array = nums(c.next_level())
	Sim.upgrade(c.st, 0, other.uid)
	ok(Sim.champions(c.side()).has(other) and n > 1 and absf(said[0] - n * one) <= 1 and absf(said[1] - c.as_sent(c.side(), other).hp) <= 1, "the whole group before and after: %s, %s of %s" % [said, n, one])

func _cage() -> void:
	var c = ctl_with(["h_earth", "c_pen"], {"commander": "fenja"})
	st = c.st
	var foe: Sim.SideState = st.sides[1]
	foe.gold = 0.0; foe.placed = []; foe.loadout = [GD.DEF.d_frost]; foe.gold = 1e6; Sim.setUnlocked(foe, 30)
	var b = Sim.place(st, 1, "d_frost", 3, 3)
	Sim.startRound(st)
	var u: Sim.Unit = st.units.filter(func(x): return x.src == b.uid and x.side == 1)[0]
	b.level += 2   # upgraded while its unit was still on the lane
	Sim.kill(st, u, mk(0, "h_earth", 30), {})
	st.sides[0].cages = Sim.cagesOf(st.sides[0])
	ok(u.kin.level == b.level - 2, "Lv %d sent it, whatever it is now (%d)" % [u.kin.level, b.level])
	var x: Dictionary = c.tame_choices()[0]
	ok(x.times == 2 and x.more == 0, "two of it without a Pen")
	st.phase = "build"
	Sim.place(st, 0, "c_pen", 3, 3)
	x = c.tame_choices()[0]
	ok(x.times == 2 and x.more == 1 and "+1 from Whistler's Pen: 50% health and damage" in x.tip, "and one weaker with it: " + str(x.tip).right(60))
