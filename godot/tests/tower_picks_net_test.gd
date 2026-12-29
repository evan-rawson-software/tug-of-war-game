# Every co-op player's own tower levels, element and faction (Evan, 2026-12-28), between copies of the game as in tower_aim_net_test.gd: everyone
# upgrades and picks at once with messages on their way, and every copy has the same levels, picks, counts and tower life; nobody's picks reach
# another player's bonuses; and a player who comes back, between two rounds or in a fight, has everyone's as they were.
#   godot --headless --path . -s godot/tests/tower_picks_net_test.gd
extends "res://godot/tests/tower_aim_net_test.gd"

const ELS := ["Fire", "Frost", "Storm", "Light"]
const FAS := ["Humans", "Orcs", "Undead", "Elves"]

func run() -> bool:
	for n in [2, 3, 4]: _everyone(n)
	for when in ["build", "combat"]: await _back(when)
	return true

# what every copy has of everyone's tower
func _state(x) -> Array:
	return x.battle.ctl.st.sides.map(func(s): return [s.towerLvl, s.towerEl, s.towerFa, s.towerDmgBonus, s.counts, s.gold, s.towerMaxHp, s.built, s.raised])

func _same(at: String) -> void:
	var is_ := l.map(_state)
	ok(is_.all(func(y): return y == is_[0]), "%s: the same on every copy: %s" % [at, is_])

# every player to this level, the picks as they come up; `late` presses before the answer to the last one is there
func _raise(to: Array) -> void:
	for i in 30:
		for p in l.size():
			var c = ctl(p)
			if c.needs_element(): c.choose_element(ELS[p])
			elif c.needs_faction(): c.choose_faction(FAS[p])
			elif c.side().towerLvl < to[p]: c.upgrade_tower()
		_go(0.25)
	for x in l: for p in l.size(): x.battle.ctl.st.sides[2 * p].gold = 5000.0

func _everyone(n: int) -> void:
	var at := "%d players" % n
	_team(n)
	for x in l: for s in x.battle.ctl.st.sides: if s.team == 0: s.gold = 20000.0
	_build()
	_go(0.5)
	var to: Array = [3, 1, 4, 0].slice(0, n)
	_raise(to)
	_same(at)
	for p in n:
		var s = ctl(0).st.sides[2 * p]
		ok(s.towerLvl == to[p] and s.towerEl == (ELS[p] if to[p] else "") and s.towerFa == (FAS[p] if to[p] >= 3 else ""), "%s: player %d has the levels and picks they asked for: %d %s %s" % [at, p + 1, s.towerLvl, s.towerEl, s.towerFa])
		for q in n:
			if q == p or to[q] == 0: continue
			var placed: int = s.placed.filter(func(b): return b.def.element == ELS[q]).map(func(b): return Sim.base_id(b.def)).reduce(func(a, b): return a if b in a else a + [b], []).size()
			ok(s.counts.get(ELS[q], 0) == placed, "%s: and nothing of player %d's %s" % [at, q + 1, ELS[q]])
	ok(ctl(0).st.sides[0].built == to.reduce(func(a, b): return a + b, 0), at + ": the tower counts everyone's levels")
	ok(_start(), at + ": the round starts")
	ok(_until(func(st): return st.phase == "build", 40.0), at + ": and ends")
	_go(0.5)
	_same(at + ", a round later")
	_in_step(at)
	_free_all()

func _back(when: String) -> void:
	_team(2)
	for x in l: for s in x.battle.ctl.st.sides: if s.team == 0: s.gold = 20000.0
	_build(); _go(0.5)
	# the levels go through the host's log here, so that the copy that comes back plays them again
	for i in 12:
		for p in 2:
			var c = ctl(p)
			if c.needs_element(): c.choose_element(ELS[p])
			elif c.side().towerLvl < 1 + p: c.upgrade_tower()
		_go(0.25)
	if when == "combat": _start(); _go(3.0)
	var gone = l[1]
	l[0]._miss(1, "lost")
	l[1] = _copy(1, ["A", "B"], [0.05, 0.05]); l[1].battle_started.connect(_opens.bind(l[1])); l[1].room.copies = l
	l[0].room.line.clear()
	l[0]._on_returned(1)
	for i in 600:
		_go(FRAME)
		await process_frame
		if l[1].battle.get("ctl") != null and not l[1].battle.late and not l[0].held() and not l[0].battle.away[1]: break
	ok(ctl(1) != null and ctl(1).st.phase == when, "back in the %s" % when)
	var s: Array = l.map(func(x): return [0, 2].map(func(k): var y = x.battle.ctl.st.sides[k]; return [y.towerLvl, y.towerEl, y.towerFa, y.built, y.raised]))
	ok(s[0] == s[1] and s[1][0][0] == 1 and s[1][0][1] == "Fire" and s[1][1][0] == 2 and s[1][1][1] == "Frost", "with everyone's levels and picks: %s" % [s])
	if when == "build": ok(ctl(1).upgrade_tower() == false, "asked"); _go(0.6); ok(ctl(0).st.sides[2].towerLvl == 3 and ctl(1).needs_faction(), "and can go on upgrading")
	if gone.battle.get("ctl") != null: gone.battle.ctl.net = null
	gone.room.free(); gone.free()
	_free_all()
