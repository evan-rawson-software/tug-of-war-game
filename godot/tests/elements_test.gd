# The element ring (Evan, 2026-12-22: "Elements should have a rock paper scissors effect but only maybe plus or minus 20 percent"):
# who beats whom, that every kind of damage follows the element of the unit that deals it, once, that towers and the last boss stay out
# of it, that the enemy AI and the test bot choose by it, and what the tooltips say.
extends "res://godot/tests/test.gd"

const Tip := preload("res://godot/ui/core/element_tip.gd")
const Smart := preload("res://godot/bots/smart_bot.gd")
var st: Dictionary

func run() -> bool:
	GD.ensure()
	_ring()
	_damage()
	_ai()
	_tips()
	return true

func near_eq(a: float, b: float, what: String) -> void:
	ok(absf(a - b) < 1e-4, "%s: %s, not %s" % [what, a, b])

func fresh() -> void:
	st = Sim.newBattle(["h_fire", "h_earth"], Sim.rollEnemy(3))
	st.phase = "combat"
	for s in st.sides:
		s.gold = 0.0; s.placed = []; s.cells = {}; s.counts = {}; s.levels = {}
	Sim.indexUnits(st)

func unit(side: int, el, o := {}) -> Sim.Unit:
	var u := Sim.makeUnit(st, side, {"name": "Dummy", "kind": o.get("kind", "melee"), "hp": 1e5, "dmg": 100.0, "ivl": 1.0, "rng": o.get("rng", 2.5), "spd": 0.0,
		"dt": "Slashing", "at": "Medium", "rad": 0.8, "traits": o.get("traits", {})}, o.get("pos", 50.0), null, null, el, false, o.get("lat", 0.0))
	u.cd = 0
	return u

func lost(u: Sim.Unit) -> float: return u.maxHp - u.hp

func _ring() -> void:
	ok(GD.ELEMENT_RING.size() == GD.ELEMENTS.size() and GD.ELEMENTS.all(func(e): return GD.ELEMENT_RING.count(e) == 1), "the ring holds every element once")
	var up := 1 + float(GD.CFG.elementEdge)
	var down := 1 - float(GD.CFG.elementEdge)
	near_eq(GD.CFG.elementEdge, 0.2, "20 percent (Evan)")
	for a in GD.ELEMENTS:
		var sum := 0.0
		for b in GD.ELEMENTS:
			sum += Sim.matchup(a, b)
			if Sim.matchup(a, b) > 1: near_eq(Sim.matchup(b, a), down, "%s beats %s, so %s is weak against it" % [a, b, b])
		near_eq(sum, 6.0, a + " beats one element and loses to one")
		near_eq(Sim.matchup(a, GD.BEATS[a]), up, a + " against what it beats")
		for x in [null, ""]: ok(Sim.matchup(a, x) == 1.0 and Sim.matchup(x, a) == 1.0, "no element, no effect")

func _damage() -> void:
	for x in [["Fire", "Frost", 1.2], ["Frost", "Fire", 0.8], ["Fire", "Light", 1.0], ["Fire", "Fire", 1.0], [null, "Fire", 1.0], ["Fire", null, 1.0]]:
		fresh()
		var a := unit(0, x[0]); var b := unit(1, x[1], {"pos": 51.0})
		Sim.hitUnit(st, a, b)
		near_eq(lost(b), 100 * x[2], "a blow of %s on %s" % x.slice(0, 2))
		var tower: float = st.sides[1].towerHp
		Sim.attack(st, a, null)
		near_eq(tower - st.sides[1].towerHp, 100, "towers have no element")
	# splash and chains follow the unit that deals them, and each unit they hit its own element
	fresh()
	var a := unit(0, "Fire", {"traits": {"splash": {"r": 5, "pct": 0.5}}})
	var main := unit(1, "Shadow", {"pos": 51.0}); var by := unit(1, "Frost", {"pos": 52.0, "lat": 1.0})
	Sim.hitUnit(st, a, main)
	near_eq(lost(main), 80, "the blow itself"); near_eq(lost(by), 60, "the splash on an element it beats")
	# a burn follows the ring once, also after the unit that lit it has fallen
	for dead in [false, true]:
		fresh()
		a = unit(0, "Fire", {"pos": 0.0}); var b := unit(1, "Frost", {"pos": 90.0})
		Sim.setBurn(b, a, 5.0, 10.0)
		a.dead = dead
		Sim.tick(st, 0.05)
		near_eq(lost(b), 10 * 0.05 * 1.2, "a burn%s" % (" of a fallen unit" if dead else ""))
	# bleeding, poison and reflected damage are shares of a blow the ring counted for already
	fresh()
	a = unit(0, "Fire", {"pos": 0.0, "traits": {"poison": 0.3}}); var b := unit(1, "Frost", {"pos": 90.0})
	Sim.hitUnit(st, a, b)
	near_eq(b.dotDps, 120 * 0.3 / 3, "poison is a share of the blow")
	var was := lost(b)
	Sim.tick(st, 0.05)
	near_eq(lost(b) - was, b.dotDps * 0.05, "poison doesn't count the ring twice")
	fresh()
	a = unit(0, "Fire"); b = unit(1, "Frost", {"pos": 51.0, "traits": {"bristle": 0.5}}); b.bristleT = 1.0
	Sim.hitUnit(st, a, b)
	near_eq(lost(a), 60, "spikes give back half of the 120")
	# burning ground, a fallen unit's last blast, and damage given an element of its own (a tower's)
	fresh()
	a = unit(0, "Earth", {"pos": 0.0}); b = unit(1, "Storm", {"pos": 90.0})
	Sim.zoneAt(st, a, {"pos": 90.0, "lat": 0.0}, 5.0, false)
	Sim.tick(st, 0.05)
	near_eq(lost(b), 100 * GD.CFG.zoneDps * 0.05 * 1.2, "burning ground")
	fresh()
	a = unit(0, "Light", {"traits": {"deathBurst": {"r": 3, "dmg": 50}}}); b = unit(1, "Shadow", {"pos": 51.0})
	Sim.kill(st, a, null, {})
	near_eq(lost(b), 50 * GD.TYPE_TABLE.Magic.Medium * 1.2, "a last blast")
	fresh()
	b = unit(1, "Shadow")
	Sim.dealDamage(st, null, b, 100, null, {}); near_eq(lost(b), 100, "a tower without an element")
	Sim.dealDamage(st, null, b, 100, null, {"el": "Light"}); near_eq(lost(b), 220, "a shot that has one")
	# the last boss himself is of no element, though he is drawn in fire
	fresh()
	a = unit(0, "Shadow"); b = unit(1, "Fire", {"pos": 51.0}); b.lord = true
	Sim.hitUnit(st, a, b); near_eq(lost(b), 100, "the Ashen Warlord has no element to beat")
	Sim.hitUnit(st, b, a); near_eq(lost(a), 100, "and beats none")
	# a building moved to another element sends units of the new one, and what they summon follows them
	var id: String = Run.defFor({"id": "u_storm", "faction": "Undead", "element": "Light"}).id
	st = Sim.newBattle([id], Sim.rollEnemy(3))
	st.sides[0].gold = 1e6
	for y in 8: for x in 8: if st.sides[0].placed.is_empty(): Sim.place(st, 0, id, x, y)
	Sim.startRound(st)
	var mine: Array = st.units.filter(func(u): return u.side == 0)
	ok(mine.size() > 0 and mine.all(func(u): return u.se == "Light"), "a changed building's units have its new element")
	ok(Sim.summon(st, 0, "skeleton", 10.0, mine[0]).se == "Light", "what a unit raises has its element")

func army(el: String) -> Dictionary:
	var t := Sim.newTally()
	t.n = 100.0; t.dmg.Slashing = 100.0; t.armor.Medium = 100.0; t.el[el] = 100.0
	return t

func _ai() -> void:
	fresh()
	var d: Dictionary = GD.DEF.h_fire
	for e in GD.ELEMENTS:
		var s := {}
		for x in GD.ELEMENTS: s[x] = EnemyAi.aiScore(st, d.merged({"element": x}, true), army(e))
		ok(s.values().max() == s[GD.BEATEN_BY[e]] and s.values().min() == s[GD.BEATS[e]], "against %s the enemy likes %s best and %s least" % [e, GD.BEATEN_BY[e], GD.BEATS[e]])
	near_eq(EnemyAi.aiScore(st, d, null), EnemyAi.aiScore(st, d.merged({"element": "Light"}, true), null), "it doesn't guess before it has seen your army")
	# an enemy whose pool holds the same building in every element buys the counter to what it saw
	for e in GD.ELEMENTS:
		var pool := GD.ELEMENTS.map(func(x): return Run.defFor({"id": "h_fire", "faction": "Humans", "element": x}).id)
		var en := Sim.rollEnemy(3); en.pool = pool; en.opening = []
		st = Sim.newBattle(["h_fire"], en, {"ai": {"delay": 0, "mistake": 0.0}})
		st.round = 2
		st.history[1] = army(e)
		st.sides[1].gold = Sim.cost(st.sides[1], GD.DEF[pool[0]]) * 1.05
		st.sides[1].mine = 9
		EnemyAi.aiBuild(st)
		var got: Array = st.sides[1].placed.map(func(b): return b.def.element)
		ok(got == [GD.BEATEN_BY[e]], "against %s it builds %s: %s" % [e, GD.BEATEN_BY[e], got])
	# with sight of your base (Watchful Foes) it reads the elements there
	st = Sim.newBattle(["h_storm"], Sim.rollEnemy(3))
	st.sides[0].gold = 1e6
	for y in 8: for x in 8: if st.sides[0].placed.is_empty(): Sim.place(st, 0, "h_storm", x, y)
	near_eq(EnemyAi.seenBase(st).el.Storm, EnemyAi.seenBase(st).n, "it reads elements from your base when it can see it")
	# co-op: the armies of all players count
	var t := Sim.newTally(); Sim._addTally(t, army("Fire")); Sim._addTally(t, army("Frost"))
	near_eq(Sim.elementFit("Shadow", t).x, 1.1, "half the army is Fire, which Shadow beats")
	ok(Smart.new().o.elements, "the test bot weighs elements too")

func _tips() -> void:
	for e in GD.ELEMENTS:
		var t := Tip.line(e)
		ok(GD.BEATS[e] in t and GD.BEATEN_BY[e] in t and "20%" in t, t)
		var v := Tip.view("Something first\n" + t)
		ok(v != null and v.get_child_count() == 3, "it is drawn with what the icon said before")
		v.free()
	ok(Tip.view("Range") == null, "other tooltips stay as they are")
