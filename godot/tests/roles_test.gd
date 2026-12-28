# Every building's unit has a role (Evan, 2026-12-27: "I want units to fill roles so players have a reason to select a building other than
# its quality and its damage and armor types"), docs/roles.md: one the cards know, with numbers to match; no unit that fights from behind is
# built to last; a frail melee unit has a way out of a blow; and what those ways do, for either side.
#   godot --headless --path . -s godot/tests/roles_test.gd            -- list prints every unit's numbers
extends "res://godot/tests/test.gd"

const CT := preload("res://godot/ui/core/card_text.gd")
const BACK := ["ranged", "caster", "siege"]
const WAY_OUT := ["blink", "slip", "tunnel"]   # Shadowstep, Pounce, Tunnel
var st: Dictionary

func run() -> bool:
	_numbers()
	for side in 2:
		_shadowstep(side)
		_pounce(side)
	return true

func _numbers() -> void:
	var seen := {}
	for b in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS:
		if b.get("unit") == null:
			ok(not b.has("role"), b.id + ": an aura has no role")
			continue
		var u: Dictionary = b.unit
		var role: String = b.get("role", "")
		ok(CT.ROLES.has(role), "%s: a role the cards know, not \"%s\"" % [b.id, role])
		seen[role] = true
		if not b in GD.BUILDINGS: continue   # a commander's and the unique ones live off their own rule
		var dps: float = float(u.dmg) / float(u.ivl)
		var lasts: float = float(u.hp) / dps                        # seconds two of them would need to fell each other
		var bulk: float = float(u.hp) * float(u.n) * 500.0 / float(b.cost)
		var bite: float = dps * float(u.n) * 500.0 / float(b.cost)
		if "list" in args: print("%-10s %-19s %-7s %-12s lasts %5.1f  health %5.0f and damage %4.1f a second for 500 gold" % [b.id, u.name, u.kind, role, lasts, bulk, bite])
		if u.kind in BACK:
			ok(role != "Tank" and lasts < 10 and bulk < 115, "%s fights from behind, so it isn't built to last: %.1f s, %.0f health for 500 gold" % [u.name, lasts, bulk])
		if u.kind == "melee" and lasts < 7.5 and u.n < 4:
			ok(WAY_OUT.any(func(t): return u.traits.has(t)), "%s is a frail melee unit (%.1f s) and needs a way out of a blow" % [u.name, lasts])
		if role == "Tank": ok(u.kind == "melee" and lasts > 25 and bulk > 300, "%s is a tank: %.1f s, %.0f health for 500 gold" % [u.name, lasts, bulk])
		if role in ["Glass cannon", "Assassin"]: ok(lasts < 8, "%s hits hard for its health: %.1f s" % [u.name, lasts])
	for r in CT.ROLES: ok(seen.has(r), r + ": somebody has it")

func battle() -> void:
	st = Sim.newBattle([], {"pool": [], "opening": [], "seed": 5}, {"echo": {"rounds": []}})
	st.phase = "combat"; st.t = 0.0

func at(side: int, p: float) -> float:
	return p if side == 0 else float(GD.CFG.laneLen) - p

func put(side: int, p: float, traits := {}, kind := "melee", lat := 0.0) -> Sim.Unit:
	var u := Sim.makeUnit(st, side, {"name": "Test", "kind": kind, "hp": 1e5, "dmg": 10.0, "ivl": 1e9, "rng": 2.0 if kind == "melee" else 12.0, "spd": 0.0, "dt": "Slashing", "at": "Medium", "traits": traits},
		p, null, null, null, false, lat)
	u.cd = 1e9
	Sim.indexUnits(st); st.posIndex.load(st)
	return u

func _shadowstep(side: int) -> void:
	var every: float = GD.DEF.e_shadow.unit.traits.blink
	var fwd := 1.0 if side == 0 else -1.0
	# struck by an archer far off: no damage, and it stands behind the archer, where nobody can aim at it for a moment
	battle()
	var u := put(side, at(side, 40), {"blink": every})
	var bow := put(1 - side, at(side, 50), {}, "ranged", 1.5)
	Sim.hitUnit(st, bow, u)
	ok(u.hp == u.maxHp, "Shadowstep: the hit does nothing")
	ok((u.pos - bow.pos) * fwd > 0 and absf(u.pos - bow.pos) <= u.rng and u.lat == bow.lat, "it stands behind who struck it, within reach")
	ok(not Sim.aimable(u, true) and u.tg == bow, "out of sight, with its eyes on them")
	var was := u.pos
	Sim.hitUnit(st, bow, u)
	ok(u.hp < u.maxHp and u.pos == was, "the next hit lands")
	for i in ceili(every / 0.05) + 1: u.countDown(0.05)
	ok(Sim.aimable(u, true), "in sight again")
	var hp := u.hp
	Sim.hitUnit(st, bow, u)
	ok(u.hp == hp, "and dodges again after %d seconds" % every)
	# from the tower's shot: to the nearest enemy near it, or it just dodges where there is none
	battle()
	u = put(side, at(side, 40), {"blink": every})
	Sim.dealDamage(st, null, u, 50.0, "Piercing", {})
	ok(u.hp == u.maxHp and u.pos == at(side, 40), "nobody near: it dodges and stays")
	battle()
	u = put(side, at(side, 40), {"blink": every})
	put(1 - side, at(side, 60))
	var close := put(1 - side, at(side, 45))
	Sim.dealDamage(st, null, u, 50.0, "Piercing", {})
	ok(u.hp == u.maxHp and (u.pos - close.pos) * fwd > 0 and absf(u.pos - close.pos) < 3, "the tower's shot: behind the nearest enemy")
	# not from burning, and not while it can't move
	battle()
	u = put(side, at(side, 40), {"blink": every})
	bow = put(1 - side, at(side, 50), {}, "ranged")
	Sim.dealDamage(st, bow, u, 5.0, "Magic", {"tick": true})
	ok(u.hp < u.maxHp and u.blinkCd <= 0, "burning doesn't set it off")
	for what in ["stunT", "frozenT"]:
		u.set(what, 1.0)
		hp = u.hp
		Sim.hitUnit(st, bow, u)
		ok(u.hp < hp and u.blinkCd <= 0, "not with %s" % what)
		u.set(what, 0.0)

func _pounce(side: int) -> void:
	var T: Dictionary = GD.DEF.b_shadow.unit.traits
	battle()
	var u := put(side, at(side, 40), T)
	var foe := put(1 - side, at(side, 41))
	var other := put(1 - side, at(side, 41), {}, "melee", 1.0)
	Sim.hitUnit(st, u, foe)
	ok(not Sim.aimable(u, true) and near(u.vanishT, float(T.slip)), "Pounce: nobody can aim at it for a moment after")
	u.vanishT = 0.0
	Sim.hitUnit(st, u, foe)
	ok(Sim.aimable(u, true), "a second blow on the same enemy is no pounce")
	Sim.hitUnit(st, u, other)
	ok(not Sim.aimable(u, true), "a new enemy is")
