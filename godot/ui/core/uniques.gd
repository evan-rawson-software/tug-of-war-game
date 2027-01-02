# What the screens say and show about a unique building (Run.isUnique): its dark card with a crown, and on its sheet the line about what
# it depends on. A new unique adds its own case to line() and grow().
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Run := preload("res://godot/run/run.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const CROWN := "M3 18h18M4 15L3 7l5 4 4-7 4 7 5-4-1 8z"

static func is_one(def) -> bool:
	return def != null and def.get("unique", false)

# the run on screen, {} where there is none
static func my_run() -> Dictionary:
	var main := (Engine.get_main_loop() as SceneTree).root.get_node_or_null("Main")
	return main.run if main != null and main.get("run") is Dictionary else {}

# ---------- what it depends on ----------
# the empty places its deck has with this building in it. offered: it isn't yours yet, so it takes one of them
static func empty(run: Dictionary, def: Dictionary, offered := false) -> int:
	if not run.has("pool"): return 0
	var mine: bool = run.pool.any(func(e): return e.id == Sim.base_id(def))
	return maxi(0, Run.deckSize(run) - run.pool.size() - int(offered and not mine))

# how much stronger its unit is for them
static func grow(def: Dictionary, places: int) -> float:
	return 1.0 + minf(Sim.C("lonelyMax"), float(def.unit.traits.get("lonely", 0.0)) * places) if def.get("unit") != null else 1.0

# the line on its sheet (BBCode), "" for none. brings: what it takes your counts to (TagCounts.brings)
static func line(run: Dictionary, def: Dictionary, offered := false, brings := {}) -> String:
	if not run.has("pool"): return ""
	match Sim.base_id(def):
		"q_stag":
			var n := empty(run, def, offered)
			return "Empty places in your deck: [b]%d (+%s)[/b]" % [n, CT.pct(grow(def, n) - 1)]
		"q_lantern":   # why units revive at all, also before the bonus is on
			return _bonus_of("Undead", run, brings)
		"q_beggar":
			var bronze: int = run.pool.filter(func(e): return Run.BASE(e.id).rarity == "Bronze").size()
			return "Bronze buildings in your deck: [b]%d[/b]" % bronze
		"q_parley":
			var counts := Sim.tagCounts(run.pool.map(func(e): return Run.defFor(e)) + ([def] if offered else []), Run.tagBonus(run))
			return "Faction bonuses in your deck: [b]%d[/b]" % GD.FACTIONS.filter(func(f): return counts.get(f, 0) >= 2).size()
		"q_egg":
			var kin: int = run.pool.filter(func(e): return e.id != "q_egg" and Run.defFor(e).faction == "Dragonkin").size()
			return "Other Dragonkin buildings in your deck: [b]%d (+%s)[/b]" % [kin, CT.pct(float(def.unit.traits.brood) * mini(int(Sim.C("broodMax")), kin))]
		"q_whirlpool":   # what it makes stronger, also before the bonus is on
			return _bonus_of("Tidefolk", run, brings)
	return ""

# what the bonus a unique works with gives now
static func _bonus_of(tag: String, run: Dictionary, brings: Dictionary) -> String:
	var TC = load("res://godot/ui/core/tag_counts.gd")
	var have: int = brings[tag][1] if brings.has(tag) else int(TC.count(run).get("f" + tag, 0))
	if brings.has(tag) and [2, 4].any(func(m): return brings[tag][0] < m and have >= m): return ""   # the sheet says it already
	return TC.bonus_now(tag, mini(have, 4))   # (at 6 the name and the line are of the big one)

# a faction's bonus at 2, as it reads under The Parley Stone
static func stretched(text: String) -> String:
	for f in GD.FACTIONS:
		var one: String = Run.ONE_OF.get(f, f)
		text = text.replace("Enemies near your %s units" % one, "Enemies near any of your units").replace(" %s units" % one, " all your units").replace("%s units" % one, "All your units").replace("%s buildings" % one, "All your buildings")
	return text

# ---------- how it looks ----------
# a card's dark face, with this much room round its contents
static func face(x := 12, y := 12) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = Color("#2b1530")
	s.border_color = Pal.RCOL.Unique
	s.set_border_width_all(4); s.set_corner_radius_all(9)
	s.content_margin_left = x; s.content_margin_right = x; s.content_margin_top = y; s.content_margin_bottom = y
	s.shadow_color = Color(1.0, 0.72, 0.25, 0.28); s.shadow_size = 10
	return s

static func crown(px := 64) -> Texture2D:
	var Icons = load("res://godot/ui/core/icons.gd")
	return Icons.from_svg("crown_unique", "<svg viewBox=\"0 0 32 32\"><circle cx=\"16\" cy=\"16.8\" r=\"15\" fill=\"#000\" opacity=\".45\"/><circle cx=\"16\" cy=\"16\" r=\"15\" fill=\"#1a120c\"/><circle cx=\"16\" cy=\"16\" r=\"13.2\" fill=\"#7a1f4a\"/><circle cx=\"16\" cy=\"16\" r=\"13.2\" fill=\"none\" stroke=\"#ffd98a\" stroke-width=\"1.4\"/><g transform=\"translate(5.2 5) scale(.9)\"><path d=\"%s\" fill=\"#ffd98a\" stroke=\"#ffd98a\" stroke-width=\"1.6\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/></g></svg>" % CROWN, px)
