# Writes docs/building-roster.md from game_data.json, so the roster always matches the game.
# Run: godot --headless --path . -s godot/bots/make_roster.gd
extends SceneTree

const GD := preload("res://godot/sim/game_data.gd")
const Run := preload("res://godot/run/run.gd")
const CT := preload("res://godot/ui/core/card_text.gd")

static func n(v) -> String:
	return Run.jstr(v)
static func pct(v: float) -> String:
	return n(snappedf(v * 100, 0.001)) + "%"

func _initialize() -> void:
	GD.ensure()
	var C := GD.CFG
	var spawners := GD.BUILDINGS.filter(func(b): return b.kind == "spawner").size()
	var o := ["# Building roster (generated from godot/data/game_data.json)", "",
		"Do not edit by hand: run `godot --headless --path . -s godot/bots/make_roster.gd`. Most numbers are placeholders chosen so the game plays; `docs/numbers.md` says which ones Evan decided. The eight factions have %d buildings (%d spawners and %d auras); each commander's own building and the unique ones come after them. Every building but the heroes' has two upgrade paths, picked at level %s in battle (Evan approved the draft on 2026-12-19)." % [GD.BUILDINGS.size(), spawners, GD.BUILDINGS.size() - spawners, n(C.pathLevel)], "",
		"## Numbers for every battle",
		"- Round length %s seconds. Starting gold %s. Base income %s in round 1, growing by %s every round." % [n(C.roundTime), n(C.startGold), n(C.baseIncome), n(C.incomeGrowth)],
		"- Gold mine, up to level %s: +%s gold a round for the first level, each later one brings %s more than the one before; the first costs %s, each later one %s more. The enemy's levels all bring %s and cost %s more each." % [n(C.mineMax), n(C.mineIncome), n(C.mineIncomeStep), n(C.mineBaseCost), n(C.mineStepCost), n(C.mineIncome), n(C.foeMineStepCost)],
		"- Tower: %s life, %s damage every %s seconds, range %s. Upgrade: +%s life and +%s damage for the first level, each later level giving %s of the one before; costs %s%s, up to level %s." % [n(C.towerHp), n(C.towerDmg), n(C.towerIvl), n(C.towerRng), n(C.towerUpHp), n(C.towerUpDmg), pct(C.towerUpDecay), n(C.towerUpCost), " then +%s per level" % n(C.towerUpStep) if C.towerUpStep else " a level", n(C.towerMax)],
		"- The tower's element, picked at level %s: it counts as one building of that element, and its shots carry the effect. %s" % [n(C.towerElementAt), " ".join(GD.ELEMENTS.map(func(e): return e + ": " + CT.tower_shot(e)))],
		"- The tower's faction, picked at level %s out of those you brought: it counts as one building of that faction." % n(C.towerFactionAt),
		"- Structure armor: Siege deals %s to towers, everything else %s." % [pct(C.structSiege), pct(C.structOther)],
		"- Lane: %s long and %s wide. Units have body size and cannot overlap on the same layer (ground or air)." % [n(C.laneLen), n(C.laneHalf * 2)],
		"- Grid: %s by %s, with %s tiles open. That is the enemy's. A run starts with a smaller one that grows by land (pieces of 4 tiles): %s without a commander, %s." % [n(C.gridW), n(C.gridH), n(GD.START_CELLS.size()), n(GD.base_of({"id": "", "base": GD.RUN.LAND.base})[0].size()), ", ".join(GD.RUN.COMMANDERS.map(func(c): return "%s %s" % [c.name, n(GD.base_of(c)[0].size())]))],
		"- Building levels: no cap. Each level adds %s of base unit health and damage, times a quarter more, the same for every unit; upgrades add no units. Level cost is %s of base price, rising by %s per level. Auras give affected units +10%% health and damage per level." % [pct(C.upgradeStat), pct(C.upBase), pct(C.upStep)],
		"- Upgrade paths: level %s (or arriving at it) picks path A or B for the battle. After the pick each level also adds %s of the path's number (placeholder); paths marked \"does not grow\" have no number to scale. Splash, chain and area effects stay within the %s-enemy splash cap." % [n(C.pathLevel), pct(C.pathGrow), n(C.splashCap)],
		"- Every building arrives at level 1, but for Ser Odrane's and, in Endless, a Perfect one that was upgraded. An upgrade between battles rolls its health and damage again, at least %s better (run layer)." % ("a colour" if int(Run.CFG().upgradeRanks) == 1 else "%s colours" % n(Run.CFG().upgradeRanks)),
		"- Copies cost the same as the first. Selling refunds in full in the phase placed, %s later." % pct(C.sellLater),
		"- You bring your whole deck, each building to be placed once.", "",
		"## Count bonuses and level-6 perks"]
	for k in GD.BONUS_INFO:
		var i: Array = GD.BONUS_INFO[k]
		var at := GD.steps(k)
		o.append("- %s, %s. At %d: %s. At %d: %s. At %d, %s." % [k, i[0], at[0], i[1], at[1], i[2], at[2], i[3]])
	o.append("")
	for f in GD.FACTIONS:
		o.append_array(["## " + f, ""])
		for b in GD.BUILDINGS.filter(func(x): return x.faction == f): o.append_array(entry(b, C))
	o.append_array(["## Commander buildings", "", "Each comes with its commander and is never on offer.", ""])
	for b in GD.COMMANDER_BUILDINGS: o.append_array(entry(b, C))
	o.append_array(["## Hero buildings", "", "Gold, one a faction, one of each a run. Each sends one hero, who levels up as enemies die near him and learns an ability a level up to level 5 (docs/heroes.md).", ""])
	for b in GD.HERO_BUILDINGS: o.append_array(entry(b, C))
	o.append_array(["## Unique buildings", "", "A run finds one at most (an Endless run one in each loop). They have no roll.", ""])
	for b in GD.UNIQUE_BUILDINGS: o.append_array(entry(b, C))
	o.append("## Summoned units")
	for u in GD.SUMMONS.values(): o.append("- " + unit(u, "", ": "))
	FileAccess.open("res://docs/building-roster.md", FileAccess.WRITE).store_string("\n".join(o) + "\n")
	quit()

# a faction's own buildings stand under its name; the others say theirs
static func tag(b: Dictionary) -> String:
	return b.element if GD.BUILDINGS.has(b) else b.faction + " " + b.element + ("" if not b.has("commander") else ", " + str(GD.RUN.COMMANDERS.filter(func(c): return c.id == b.commander)[0].name))

static func entry(b: Dictionary, C: Dictionary) -> Array:
	var o := []
	o.append("**%s** (%s, %s, %s, %d tile%s, %s gold)" % [b.name, tag(b), b.kind, b.rarity, b.cells.size(), "s" if b.cells.size() > 1 else "", n(b.cost)])
	if b.has("unit"): o.append("- Unit: %s x %s" % [n(b.unit.n), unit(b.unit, ", range %s" % n(b.unit.rng) + (", speed %s" % n(b.unit.spd) if b.unit.kind == "flying" else ""), ", ")] + " Bounty %s gold." % n(b.bounty))
	if b.has("abilities"):
		for i in b.abilities.size(): o.append("- Lv %d, %s: %s" % [i + 1, b.abilities[i].name, b.abilities[i].text])
		return o + [""]
	o.append("- Ability: %s: %s" % CT.short(b))
	if b.kind == "aura": o.append("- Support: every spawner it touches deals %s more damage, and %s more for each level. Supports on one spawner add up, to at most %s more (placeholders)." % [pct(C.supportDmg), pct(C.supportStep), pct(C.supportCap)])
	for p in ["A", "B"]:
		var x: Dictionary = b.paths[p]
		o.append("- Path %s, %s: %s%s" % [p, x.name, x.text, " Grows %s of %s per level after %s%s." % [pct(C.pathGrow), n(x.v), n(C.pathLevel), ", until level " + n(x.growTo) if x.has("growTo") else ""] if x.get("grow") else " Does not grow."])
	o.append("")
	return o

static func unit(u: Dictionary, more: String, after_name: String) -> String:
	return "%s%s%s, %s damage, %s armor. Health %s, damage %s every %ss%s." % [u.name, after_name, u.kind, u.dt, u.at, n(u.hp), n(u.dmg), n(u.ivl), more]
