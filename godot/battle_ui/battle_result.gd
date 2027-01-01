# What a battle comes to when it is over (battle_controller.gd report): what every building did, both towers, and what beat you in a line. The
# battle's report (battle_report.gd), Run history and the end screen read it.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Icons := preload("res://godot/ui/core/icons.gd")

var ctl
var st: Dictionary

func _init(controller) -> void:
	ctl = controller; st = ctl.st

func report() -> Dictionary:
	var p = ctl.side(); var e = ctl.foe()
	var T0 = st.sides[0]; var T1 = st.sides[1]
	var w: bool = ctl.won()
	var title := "Victory" if w else ("You quit: counts as a loss" if st.get("quit", false) else "Defeat")
	var rows := _rows_of(p)
	var erows := []
	for b in Sim.owned(e) + e.sold: erows.append(_credit_row(b, e))
	for who in ["lord", "headsman"]:   # the last boss himself, and the Headsman's Purse's champion: no building sent them
		var u = st.get(who)
		if u != null:
			var c = e.champCount
			erows.append({"name": u.name, "level": 0, "path": null, "path_name": "", "dmg": maxf(0.0, u.dmgDone - c.over), "gate": c.gate, "taken": c.taken, "healed": c.healed,
				"kills": u.kills, "aura": false, "sup": 0.0, "def": {}, "dt": u.dt, "who": who})
	erows.sort_custom(func(a, b): return a.dmg > b.dmg)
	# the reason you lost, and the same in a few words for the end of the run
	var why := ["", ""] if w else ["", "You left the battle"] if st.get("quit", false) else _what_beat(_team_rows(erows, e)) if erows.size() or st.timeUp else ["", ""]
	return {"won": w, "title": title, "quit": st.get("quit", false), "round": st.round,
		"boss": st.enemy.name if st.get("lord") != null else "", "you": [ceilf(maxf(0, T0.towerHp)), T0.towerMaxHp], "enemy": [ceilf(maxf(0, T1.towerHp)), T1.towerMaxHp],   # rounded up, as over the battle
		"bounty": [p.bounty, e.bounty], "rows": rows, "erows": erows, "dealt": p.dealt, "taken": p.taken,
		"towers": [_tower_row(p.team), _tower_row(e.team)], "rest": [_rest_rows(p), _rest_rows(e)], "tamed": [_count_row(p.tameCount), _count_row(e.tameCount)], "giant": _giant(),
		"bonus": ctl.bonus_lines(p), "enemy_bonus": ctl.bonus_lines(e), "beat": why[0], "beat_short": why[1]}

# a side's buildings, the most damage first
func _rows_of(s) -> Array:
	var rows := []
	for b in Sim.owned(s) + s.sold: rows.append(_credit_row(b, s))
	rows.sort_custom(func(a, b): return a.dmg > b.dmg)
	return rows

# the Sleeping Giant's, for each side: he fought for one of them
func _giant() -> Array:
	return range(2).map(func(i): return _count_row(st.sides[i].giantCount))

# co-op: what of the report is one player's own
func part_of(s) -> Dictionary:
	var e = ctl.foe()
	return {"rows": _rows_of(s), "rest": [_rest_rows(s), _rest_rows(e)], "tamed": [_count_row(s.tameCount), _count_row(e.tameCount)], "giant": _giant(), "bonus": ctl.bonus_lines(s), "bounty": [s.bounty, e.bounty]}

# in co-op the whole enemy team's buildings, so that every player reads the same reason: the rows of the base you faced, and the others'
func _team_rows(erows: Array, faced) -> Array:
	var out := erows.duplicate()
	for s in st.sides:
		if s.team == faced.team and not is_same(s, faced):
			for b in Sim.owned(s) + s.sold: out.append(_credit_row(b, s))
	return out

# what beat you, with one reason: flyers your army couldn't fight, armor that halved your damage, or else the damage type
# that hurt most and what resists it (docs/ui-wording.md). The buildings it names are those that hurt your tower most; those that did most
# damage at all only when none of them touched it (critic pass 25: it blamed the Ember Range where a Gargoyle took the whole tower). [the report's line, the end screen's few words]
const FEW_AIR := 0.15    # at most this share of your units could fight flyers
const HALVED := 0.75    # at least this share of your damage hit armor that resists it
func _what_beat(erows: Array) -> Array:
	if st.burned: return ["Your tower burned down before you won.", "Your tower burned down"]
	var why := _reason(erows)
	if not st.timeUp: return why
	if why[0] == "": return ["Time ran out. The enemy tower had more health left.", "Time ran out"]
	return ["Time ran out. " + why[0], why[1].replace("Beaten by", "Out of time against")]

# out of time there may be none (["", ""]): no enemy building did damage
func _reason(erows: Array) -> Array:
	var by := {}   # copies of a building count as one
	var gate := {}   # what each took off your tower
	var deals := {}   # the damage type of each one's units
	var flies := {}
	var all := 0.0
	for r in erows:
		by[r.name] = float(by.get(r.name, 0.0)) + float(r.dmg)
		all += float(r.dmg)
		gate[r.name] = float(gate.get(r.name, 0.0)) + float(r.get("gate", 0.0))
		var u = r.def.get("unit")
		if u != null:
			deals[r.name] = u.dt
			if u.kind == "flying": flies[r.name] = true
	for who in ["lord", "headsman"]:
		if st.get(who) != null: deals[st[who].name] = st[who].dt
	var top: Array = by.keys()
	var at_tower: bool = gate.values().any(func(x): return x > 0)
	var did := gate if at_tower else by
	top.sort_custom(func(a, b): return did[a] > did[b] if did[a] != did[b] else by[a] > by[b])
	var sent := 0; var air := 0; var raw := 0.0; var res := {}   # your army's, with your partners' in co-op
	for s in st.sides:
		if s.team != ctl.side().team: continue
		sent += s.sent; air += s.sentAir; raw += s.raw
		for t in s.resisted: res[t] = res.get(t, 0.0) + s.resisted[t]
	var fly: Array = top.filter(func(n): return flies.has(n) and by[n] > 0)
	var fly_dmg: float = fly.reduce(func(x, n): return x + by[n], 0.0)
	# flyers that went past your army for the tower, and took most of it: they beat you, whoever won the lane
	var at_gate: Array = fly.filter(func(n): return gate[n] > 0)
	if at_gate.reduce(func(x, n): return x + gate[n], 0.0) > gate.values().reduce(func(x, y): return x + y, 0.0) / 2:
		at_gate.sort_custom(func(a, b): return gate[a] > gate[b])
		fly = at_gate; fly_dmg = all
	if fly.size() and (fly[0] == top[0] or fly_dmg >= all / (2 if air else 3)) and air <= sent * FEW_AIR:
		return ["%s %s flyers. %s of your units could hit them." % [" and ".join(fly.slice(0, 2)), "sends" if fly.size() == 1 else "send", "Few" if air else "None"],
			"Beaten by flyers that %s of your units could hit" % ("few" if air else "none")]
	var hurt: bool = top.size() > 0 and did[top[0]] > 0
	top = top.slice(0, 2).filter(func(n): return did[n] > 0) if hurt else top.slice(0, 1)
	var text := ("Most damage to your tower came from " if at_tower else "Most of the damage came from ") + " and ".join(top)
	var first := "" if st.timeUp else text + ". "   # after "Time ran out." the armor alone is the reason
	for t in res:
		if res[t] >= raw * HALVED:
			var arm := _resists(t)
			if arm == "Unarmored": return [first + "Unarmored enemies halved your %s damage." % t, "Beaten by unarmored enemies that halved your %s damage" % t]
			return [first + "Enemy %s armor halved your %s damage." % [arm, t], "Beaten by %s armor that halved your %s damage" % [arm, t]]
	if st.timeUp and not hurt: return ["", ""]
	var short := "Beaten by " + " and ".join(top)
	var worst := ""; var wv := -1.0
	for t in ctl.DMG:
		var took := 0.0
		for x in st.sides:
			if x.team == ctl.side().team: took += float(x.taken.get(t, 0.0))
		if took > wv: wv = took; worst = t
	# the advice is about the one named first: with two of different types, only that one is named, with its own type
	if hurt and deals.has(top[0]):
		worst = deals[top[0]]
		if top.size() > 1 and deals.get(top[1]) != worst: text = top[0] + (" hurt your tower most" if at_tower else " did the most damage")
	if st.twists.has("rust"): return [text + ", mostly %s damage." % worst, short]   # nobody has armor
	var ah := _resists(worst)
	if _wears(ah) >= 0.5: return [text + ", mostly %s damage." % worst, short]   # no advice to build what you had
	return [text + ", mostly %s damage. " % worst + ("Unarmored units resist it." if ah == "Unarmored" else "%s armor resists it." % ah), short]

# the share of the units your team sent in the last round that had this armor
func _wears(at: String) -> float:
	var n := 0; var all := 0
	for s in st.sides:
		if s.team == ctl.side().team:
			for u in s.spawnLog.values(): all += u.n; n += u.n if u.at == at else 0
	return float(n) / maxi(1, all)

func _resists(dt: String) -> String:
	for a in ctl.ARM:
		if float(GD.TYPE_TABLE[dt][a]) < 1: return a
	return ""

# one building in the report: what struck home (Building.counts(): no blow counts past what its target had left). An aura has no
# damage of its own: sup is what it added to the spawners round it, which their rows count too
func _credit_row(b, s = null) -> Dictionary:
	var c: Array = b.counts()
	var aura: bool = b.def.kind == "aura"
	return {"name": b.def.name, "level": b.level, "path": b.path, "path_name": ctl.path_names(b),
		"dmg": 0.0 if aura else c[0], "gate": b.gate, "taken": c[1], "healed": c[2], "kills": b.kills, "aura": aura, "sup": c[0] if aura else 0.0, "def": b.def, "sold": s != null and s.sold.has(b),
		"dt": (b.def if s == null else Sim.madeAs(s, b)).unit.dt if b.def.get("unit") != null else ""}

# a team's tower: its shots, and what the other team's units took off it. Partners share one
func _tower_row(team: int) -> Dictionary:
	var row := {"dmg": 0.0, "taken": 0.0, "healed": 0.0, "kills": 0}
	var life := 0.0
	for s in st.sides:
		if s.team != team: row.taken += s.towerDmgTotal; continue
		life = maxf(life, s.towerMaxHp)
		var c: Array = s.towerCount.counts()
		row.dmg += c[0]; row.healed += c[2]; row.kills += c[3]
	row.taken = minf(row.taken, life)   # the last blow counts no more than it had left
	return row

# what no building did: units that a bonus or a twist raised, and one row for each bonus that strikes by itself
func _rest_rows(s) -> Array:
	return [_count_row(s.restCount)] + s.tagCount.keys().map(func(tag): return _count_row(s.tagCount[tag]).merged({"name": bonus_name(tag), "icon": bonus_icon(tag)}))

# a bonus that strikes by itself, in a list of what did the damage
static func bonus_name(tag: String) -> String: return GD.BONUS_INFO[tag][0] if tag == "Tidefolk" else str(GD.BONUS_INFO[tag][3]).get_slice(":", 0)
static func bonus_icon(tag: String) -> Texture2D: return Icons.element(tag, 96) if GD.ELEMENTS.has(tag) else Icons.faction(tag, 96)

static func _count_row(count) -> Dictionary:
	var c: Array = count.counts()
	return {"dmg": c[0], "taken": c[1], "healed": c[2], "kills": c[3]}
