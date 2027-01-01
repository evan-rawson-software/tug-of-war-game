# The units on the lane: every unit in the battle state drawn with its Blender model (assets/units, the light copies
# by default), with normal skeletal animation (an AnimationPlayer per unit, advanced by hand on the battle's clock so
# it pauses and speeds up with the fight). Instances are pooled per model and reused; nothing is made per frame.
# Timing: the walk plays as fast as the ground goes by, the attack clip is
# placed so its hit frame lands when the battle deals the damage (from u.cd and the moment cd jumps back up), a struck
# unit flinches and flashes (u.hit), a dodge leans aside, and a unit the battle removed plays its death, then sinks.
#
# Art sets (docs: /mnt/project-files art-warband-coordination.md): "classic" (assets/units/) or "warband"
# (assets/units/v2/), from GameSettings.debug.art_set or the command line's --art=warband. A unit with no Warband file
# yet falls back to its Classic one. Changing the setting swaps the models live (the units pop in again). A Warband
# model's optional `ability` clip plays once through play_ability(unit id), then blends back to walk or idle.
extends Node3D

# a unit's blow lands now, or its shot leaves now (the moment its attack sound plays):
# type (soldier, brute, archer, flyer, siege, caster), its building's element (casters sound like it), where, at what
signal attacked(type: String, element, from: Vector3, to: Vector3, name: String)
signal fell(at: Vector3)   # a unit has just died
signal arrived(how: String, at: Vector3)   # new units come onto the lane (entrances.gd Come.how); a whole wave of them says so once

const L := preload("res://godot/battle/battle_lane.gd")
const Players := preload("res://godot/run/player_colors.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const Lent := preload("res://godot/battle/lent.gd")           # whose model a unique without one wears
const Warlord := preload("res://godot/battle/warlord.gd")   # what only the last boss does
const Ink := preload("res://godot/ink/ink.gd")               # the Ink Legend art set
const Traits := preload("res://godot/battle/unit_traits.gd") # what its building's trait hangs on a unit
const Collar := preload("res://godot/battle/unit_collar.gd") # what a tamed unit wears
const Flinch := preload("res://godot/battle/unit_flinch.gd") # how a struck one gives way
const Weapon := preload("res://godot/battle/thrown_weapon.gd")   # a hero's hammer or ring on its way
const Sleeper := preload("res://godot/battle/sleeper.gd")     # the giant in the middle of the lane, till he gets up
const Entrances := preload("res://godot/battle/entrances.gd") # how a new unit comes onto the lane
const UNIT_SHADER := preload("res://godot/battle/shaders/unit.gdshader")

const METRE := 1.2                               # world units per metre of the models
# The Skeleton and the Flung Goblin, which a fight calls up in the middle of the crowd, are drawn bigger than they were modelled, so that they are
# as easy to see as the smaller units a building sends (Evan, 2026-12-29: "Check the size of other spawned units like skeletons and goblins")
const SIZE := {"skeleton": 1.15, "flung_goblin": 1.4, "ironhide": 0.82, "stone_titan": 0.9, "the_ashen_warlord": 1.36, "the_headsman": 1.9, "sleeping_giant": 2.75}
const MODEL := {"the_headsman": "grunt"}         # units drawn with another's model, in their own size and look
const FPS := 24.0
# the attack frame (24 a second) on which the blow lands
# (Classic's; a Warband model's own meta json gives its frames)
const HIT := {
	"winterguard_knight": 10, "pikeman": 10, "frostbreaker": 11, "nightblade": 9, "grunt": 10, "cinder_ghoul": 10, "wight": 11,
	"fallen_lancer": 10, "skeleton": 11, "flung_goblin": 10, "ironhide": 12, "greater_demon": 11, "bone_colossus": 13,
	"ember_archer": 12, "stormbow": 12, "headhunter": 12, "rimefiend": 12, "runecaster": 10, "flame_adept": 10, "pale_priest": 10,
	"storm_tyrant": 10, "frostwing": 10, "wyvern_rider": 10, "wraith": 10, "gargoyle": 10, "dawn_cannon": 9, "doomflinger": 11,
	"bonehurler": 11, "thunder_rider": 10, "paladin": 10, "firebrand": 10, "earthshaker": 13, "frost_wolf": 10, "shade_imp": 10,
}
# a champion (one unit that stands for a whole group: the Champion's Dais): its own model this much bigger, but no taller than TALL
# world units, so one that is big already grows less. A gold ring and a pool of light lie under its feet
const CHAMPION := 1.55
const CHAMP_COL := Color("#ffd36a")
const TALL := 4.6
# a hero (a hero building's one unit) is drawn this much bigger, on a gold ring with four points
const HERO := 1.25
# the Cradle's Titans: each is drawn this much bigger than the one before, up to TITAN_MOST
const TITAN_STEP := 0.05
const TITAN_MOST := 1.2
# Splitting: the fallen one swells for a blink (SWELL) and bursts, and its two small copies hop out of it to where the rules have them.
# They are drawn smaller than it was (part_of): a tall unit's by the most, a short one's by the least, so that every copy is easy to see in a crowd
# and still clearly the smaller one (Evan, 2026-12-29: "When units split they are too small and hard to see"; they were all 0.6). All by the battle's clock, and only drawn: in the rules they stand and fight at once
const SWELL := 0.10
const HOP := 0.40
const PIECE := Vector2(0.7, 0.85)                # the smallest and the biggest share of its size
const PIECE_STEP := 0.08                         # and how much of it each world unit of its height takes off
# The rules set them down side by side across the lane, where one hides the other: so they come down this far apart along it too (each way, for
# a unit of the usual size) and close up as they walk on
const APART := 0.95
const JOIN := 0.9
const EVERY := [0, 0, 4, 3, 2]                   # by power stage: one blow in this many is a flourish
const GROW := [0.0, 0.0, 0.03, 0.07, 0.12]       # and how much bigger the body is drawn
const SLIDE := 14.0          # how fast a jump slides off (per battle second: most of it gone in 0.15 s)
const SOUL := Color("#5fe39a")                   # the ring and the light under it
const HASTE := 1.25          # a step this many times its own speed is still a step, and not a throw
const BLINK := 1.5           # a slide longer than this (world units) is a blink
# Dragonkin and Tidefolk (docs/unit-looks.md). A Dragon (Dragon form, 6 Dragonkin, and Kaelith's) is drawn with the model of this name;
# whoever has a dragon of its own is that one
const DRAGON := "dragon"
const DRAGON_OF := {"kaelith_embermaw": "kaelith_dragon"}
const TURNS := 0.45          # seconds the new Dragon takes to grow to its full size,
const TURN_FROM := {"dragon": 0.45, "kaelith_dragon": 1.15}      # from this share of it (Kaelith's own move has made him bigger than that by then)
const FALLS := 0.28          # a flyer brought down is on the ground in this many seconds,
const CLIMBS := 0.6          # and up again in these
const LEAP := 0.42           # Kaelith's leap to the back line
const WAVE_T := 1.6          # how long the event of Oren's wave lives (dragon_tide.gd)
const SWEPT := 8.0           # how fast those whom Oren's wave throws back slide, against SLIDE,
const TOSS := 0.45           # how long they are off their feet,
const FLUNG := 0.85          # and until they are where the rules have them: those walk back at once, long before the water comes, so here they are thrown further
const LAUNCH := ["arrow", "load", "flash", "barrel", "tip", "loop"]
# flyers that shoot: the bone each of their two blows shoots from, whose far end the shot leaves (`spit`)
const SPITS := {"wyvern_rider": ["jaw", "tip"], "spark_drone": ["tip", "tip"], "wraith": ["hand_R", "hand_R"], "saela_sunfeather": ["tip", "tip"], "dragon": ["tip", "tip"], "thunderdrake": ["tip", "tip"], "coinwyrm": ["tip", "tip"], "moonray": ["load", "tip"], "kaelith_dragon": ["tip", "tip"], "kaelith_embermaw": ["jaw", "jaw"]}
const MOUTHS := ["steamcaller"]    # casters whose spell leaves their launch bone, as a hero's does (the others' from the height of a man's chest)
const BRUTES := ["The Ashen Warlord", "The Headsman", "Ironhide", "Earthshaker", "Greater Demon", "Bone Colossus", "Rimehorn", "Furnace Golem", "Stone Titan", "Sleeping Giant"]
const SWINGS := ["attack", "attack2", "grand"]    # Rec.anim while it strikes
const DEATH := {"soldier": 2.1, "brute": 2.3, "archer": 2.1, "caster": 2.1, "flyer": 2.3, "siege": 2.3}
const FALLBACK := {"flying": "frostwing", "siege": "doomflinger", "caster": "flame_adept", "ranged": "ember_archer"}
const BALL := {"dawn_cannon": "#34343a", "doomflinger": "#7fae4a", "bonehurler": "#e6dcc4"}
const ART_DIRS := {"classic": "res://assets/units/", "warband": "res://assets/units/v2/", "ink": "res://assets/ink/units/"}

class Kind:
	var slug: String
	var scene: PackedScene
	var mats: Array = []          # one ShaderMaterial per surface, shared by every instance
	var hit := 0.4
	var attack_len := 1.0
	var die_len := 2.0
	var stride := 0.0
	var walk_len := 1.0
	var top := 2.0
	var low := 0.0                # its lowest point: how far a flyer hangs over the ground
	var mid := 1.0                # how high its body is, for a flyer that rolls
	var launch := -1
	var spits := []               # SPITS: [bone, the place on it] for its blow and its other blow
	var scale := METRE
	var art := "classic"          # the set its file came from (a Warband unit may fall back to Classic)
	var ability_len := 0.0        # the `ability` clip's length, 0 if the model has none
	var clips := {}               # every clip's length, by name
	var ability_hit := 0.0        # its key frame, in seconds
	var moves := {}               # a hero's own moves, named like the battle events that call for them: [key frame, seconds from the event to it] (docs/unit-moves.md)
	var second_len := 0.0         # the `attack2` clip: its other blow, struck in turn with the first. 0 if the model has none
	var second_hit := 0.0
	var second_fit: Looks.Fit = null   # and that one's trail
	var flinch: Flinch.Fit = null
	var biped := false
	var crown := 1.6              # the top of its head, a rider's where it has one: a top roll's gems circle there
	var fit: Looks.Fit = null     # its rarity and level pieces, made for this model (unit_looks.gd)
	var own := false              # his model brings its own fire and armour, so none of those pieces go on it (warlord.gd)
	var own_fit: Looks.Fit = null # the trail of his other blow
	var tip := Vector3.ZERO       # his blade's far end
	var marks := {}               # its meta json: the frames things happen on
	var ink: Ink.Source = null    # an Ink Legend model: what its looks are put together from
	var pool: Array = []
	var trait_fit: Traits.Fit = null   # where a trait's part goes on it, read when the first unit needs it (seat())
	var collar_fit: Collar.Fit = null  # and a tamed one's collar (neck())

class Rec:
	var id: int
	var u
	var kind: Kind
	var node: Node3D
	var mi: MeshInstance3D
	var ap: AnimationPlayer
	var skel: Skeleton3D
	var side := 0
	var type := "soldier"
	var px := 0.0
	var pz := 0.0
	var cx := 0.0
	var cz := 0.0
	var x := 0.0
	var z := 0.0
	var pos := 0.0                # its lane place at the last tick drawn, to see a jump
	var lat := 0.0
	var ox := 0.0                 # what is left of a jump (knockback, blink, a shove) to slide off
	var oz := 0.0
	var hauled := false           # on a Chain hook at the last tick drawn
	var yaw := 0.0
	var age := 0.0
	var dying := -1.0
	var t := 0.0
	var spd := 0.0
	var walk := 0.0
	var atk_t := 9.0
	var cd := 0.0
	var beat := 0.0               # seconds from its last blow to the next, when its pace changes (Rage, Fire dance)
	var hit_prev := 0.0
	var hit_t := 9.0
	var dodge_t := 9.0
	var in_r := false
	var anim := ""
	var aw := 0.0
	var aw_hit := 0.0             # when that swing's blow lands, in its clip
	var ca := -1.0
	var tg_pos := Vector3.ZERO
	var fx := Vector4(-1, -1, -1, -1)
	var seen := false
	var hp_f := -1.0
	var chip := 1.0
	var chip_t := 0.0
	var size := 1.0               # how wide it stands: its shadow and rings
	var big := 1.0                # a champion's body, against its own kind's
	var tall := 1.0               # a later Titan's, against the first one's
	var abil_t := -1.0            # seconds into a play_ability, -1 when none
	var abil_clip := ""
	var from := Vector2.ZERO      # where it stood when that began
	var look := Looks.Look.new()  # its rarity, level and path (unit_looks.gd)
	var dress: MeshInstance3D     # the pieces that show them
	var trail = null              # its weapon's streak while it swings (unit_power.gd)
	var swings := 0               # blows struck
	var crowd := 0.0              # 0..1: how packed the lane is round it
	var faint := 0
	var grand := false            # this swing is a flourish
	var second := false           # it is the other blow (attack2)
	var flinch := Flinch.State.new()
	var ca_prev := -1.0
	var boss: Warlord = null      # the last boss himself: what only he does
	var special := ""             # its building's trait (unit_traits.gd)
	var shell := 0.0              # how much of a Shielded unit's bubble shows
	var part := 1.0               # a small copy's body, against a whole one's (Splitting)
	var lift := 0.0               # how much higher a small flyer hangs, so that it flies where its kind does
	var splits := false           # it fell and split: it swells and is gone
	var turned := false           # it is drawn as the Dragon it has become
	var form := 1.0               # how far that Dragon has grown, 0 to 1
	var reared := false           # Kaelith has begun to turn: his own move comes first
	var down := 0.0               # how far a flyer that was brought down has sunk, 0 to 1
	var drop := 0.0               # and that in world units
	var leap := -1.0              # Kaelith in the air: seconds, -1 when he isn't
	var jump := Vector2.ZERO      # and how far off he was when he left
	var swept := 0.0              # seconds until Oren's wave reaches it: it stays where it stood till then
	var washed := false           # and it slides with the water
	var wave = null               # the last wave that threw it,
	var stood := Vector2.ZERO     # where it stood then,
	var toss := -1.0              # seconds since the water threw it up, -1 when that is over,
	var flung := 0.0              # and how far the rules threw it
	var hop := -1.0               # a small copy's way out of the one it was: seconds since that fell, -1 when it has landed
	var away := 0.0               # and how far up or down the lane it comes down first
	var out := Vector3.ZERO       # from its own place back to where that one fell
	var raised := false           # a fallen unit that got up as a Skeleton: a green ring marks it
	var come: Entrances.Come = null   # how it comes onto the lane, while it does (entrances.gd)

var full_models := false          # true: the full models instead of the light copies
var recs := {}                    # unit id -> Rec
var kinds := {}                   # slug -> Kind
static var _fits := {}             # model path -> its pieces (unit_looks.gd), kept between battles
var shadows                       # sprite batches (battle_fx.gd)
var rings
var light                         # soft light on the ground (battle_fx.gd): under a champion's feet
var crests                        # the gold rings under heroes (battle_fx.gd)
var selected := -1
var pointed := -1                 # the unit under the mouse, where a click would take it
var player_cols := false          # co-op: each player's units in their own colour, and a ring in it at their feet
var power                         # unit_power.gd: the rings, motes, trails and bursts of high-level units
var traits: Traits                # the parts that show the units' traits
var collars: Collar               # what tamed units wear
var entrances: Entrances = null   # set by battle_view.gd: without it (a building's little stage) units just pop in
var home_of := Callable()         # (unit) -> where the building that sent it stands in the world, or null (battle_screen.gd)
var _fresh := true                # the first look at a battle: whoever is on the lane has been there
var look_of: Callable             # a test's own looks: (unit) -> Looks.Look
var _st := {}
var _slug_of := {}
var art_set := ""                 # the art set the models came from ("" until the first one loads)

func _ready() -> void:
	traits = Traits.new(); traits.name = "Traits"; add_child(traits)
	collars = Collar.new(); collars.name = "Collars"; add_child(collars)
	var gs := get_node_or_null("/root/GameSettings")
	if gs and gs.has_signal("changed"): gs.changed.connect(func(sec): if sec == "debug": refresh_art())

# the two sides' cloth: standard, or the colourblind-safe pair (docs/accessibility.md)
static var safe_teams := false
static func team_col(side: int) -> Color:
	if side >= Players.FIRST: return Color(Players.cloth(side)[0])
	return Color(["#2f7fd8", "#e39400"][side]) if safe_teams else Color(L.TEAMS[side].main)

# whose colour a unit wears: its side's, or in co-op its player's (player_colors.gd)
func whose(u) -> int: return Players.FIRST + (int(u.owner) >> 1) if player_cols and u.side == 0 and not u.giant else int(u.side)

# the setting changed: the units on the lane change their cloth
func set_safe(on: bool) -> void:
	safe_teams = on; Looks.safe = on; Collar.set_safe(on)
	for r in recs.values():
		var tc := team_col(whose(r.u))
		if r.kind.ink: r.mi.set_meta("team", Ink.team_no(whose(r.u), on))
		else: r.mi.set_instance_shader_parameter("team_col", Vector3(tc.r, tc.g, tc.b))
		if r.dying < 0: Looks.show(r.mi, r.dress, r.look, 0.0, r.faint)      # its roll's colours, and Calm effects
	if power: power.set_teams(team_col(0), team_col(1))

# the older art sets' models wear their side's and element's colours by instance uniforms. An ink one has them in its material, and must get none it has no
# use for: they take one of the simple renderer's 256 places all the same (ink.gd feel())
static func tint(mi: MeshInstance3D, tc: Color, ec: Color) -> void:
	if mi.has_meta("ink"): return
	mi.set_instance_shader_parameter("team_col", Vector3(tc.r, tc.g, tc.b)); mi.set_instance_shader_parameter("elem_col", Vector3(ec.r, ec.g, ec.b))
	mi.set_instance_shader_parameter("fx", Vector4.ZERO)

func slug_of(u) -> String:
	if _slug_of.has(u.name): return _slug_of[u.name]
	var s: String = String(u.name).to_lower().strip_edges().replace(" ", "_")
	if not MODEL.has(s):
		if art_set == "": art_set = wanted_art()
		var by := Lent.unit(s)       # a unique's unit has a model only in Ink Legend: the other sets borrow one
		if not (ART_DIRS.keys() if by == "" else [art_set, "warband", "classic"]).any(func(a): return ResourceLoader.exists(_file(s, a))): s = by if by != "" else FALLBACK.get(u.kind, "grunt")
	_slug_of[u.name] = s
	return s

# are the two older art sets' models here? The builds leave them out (export_presets.cfg)
static func older_art() -> bool: return ResourceLoader.exists("res://assets/units/v2/lod/grunt.glb")
# the art set to draw: the command line's --art=classic|warband|ink, else Settings > Debug, else Classic
static func wanted_art() -> String:
	if not older_art(): return "ink"
	for a in OS.get_cmdline_user_args() + OS.get_cmdline_args():
		if a.begins_with("--art="):
			var v := a.substr(6).to_lower()
			if ART_DIRS.has(v): return v
	var ml := Engine.get_main_loop()
	var gs = ml.root.get_node_or_null("/root/GameSettings") if ml is SceneTree else null
	if gs != null and gs.has_method("art_set"):
		var v := str(gs.art_set())
		if ART_DIRS.has(v): return v
	return "classic"

func _file(slug: String, art: String) -> String:
	return ART_DIRS[art] + ("%s.glb" if full_models else "lod/%s.glb") % MODEL.get(slug, slug)

# the file for a unit in the art set drawn now, else the other set's: a Warband file may still be missing, and the
# Beastkin and Automata were never made in Classic
func _path(slug: String) -> String:
	if art_set == "": art_set = wanted_art()
	for a in [art_set, "warband", "classic", "ink"]:      # (what was made for Ink Legend only is drawn so in the older sets too)
		for p in [_file(slug, a), _light(slug, a)]:
			if ResourceLoader.exists(p): return p
	return _file(slug, art_set)

# the light copy
static func _light(slug: String, art: String) -> String:
	return ART_DIRS[art] + "lod/%s.glb" % MODEL.get(slug, slug)

# picks up a changed art set: the models are made again from the other folder (cheap: a battle's few kinds)
func refresh_art() -> void:
	var want := wanted_art()
	if want == art_set: return
	clear()
	_drop_pools()
	kinds.clear(); _slug_of.clear()
	art_set = want

# the pooled models are off the scene tree, so they are freed by hand when the battle scene goes (a run's battles would
# pile them up otherwise, until the renderer runs out of per-unit colours and draws units grey and see-through)
func _drop_pools() -> void:
	for k in kinds.values():
		for n in k.pool: n.free()
		k.pool.clear()

func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE: _drop_pools()

# plays a unit's `ability` clip once (its attack where the model has none), then it blends back to walk or idle.
# Returns false if that unit isn't on the lane. When abilities fire is the rules' business, not this file's.
# clip: another one-off clip the model may have (the Burrowback's `dig`)
# late: how far into the clip it starts
func play_ability(id: int, clip := "ability", late := 0.0) -> bool:
	var r: Rec = recs.get(id)
	if r == null or r.dying >= 0 or r.u.giant and r.u.riseT > 0.0: return false      # (the giant is getting up: sleeper.gd)
	if r.abil_t >= 0 and r.anim == "ability": r.anim = ""      # one move cuts another short
	r.abil_clip = clip if r.kind.clips.has(clip) else "attack"
	r.abil_t = late
	r.from = Vector2(r.x, r.z)
	return true

# an ability event may have a move of its own on this unit, a clip named like it. False if it has none
const MOVE_OF := {"riposte": "parry", "undying": "roar", "rebirth": "roots", "lance": "dive"}   # events that share a clip or go by another name
func play_move(r: Rec, event: String) -> bool:
	if not r.kind.moves.has(event): event = MOVE_OF.get(event, event)
	var m = r.kind.moves.get(event)
	return m != null and r.kind.clips.has(event) and play_ability(r.id, event, maxf(0.0, float(m[0]) / FPS - float(m[1])))

# a Burrowback on its way under: its body still shows, where it dug in, while the rules already move it along below
static func diving(r: Rec) -> bool:
	return r.u.dugT > 0 and r.abil_t >= 0 and r.abil_clip == "dig"

# a Skeleton gets up at this place. A skull shows it over the crowd (battle_overlay.gd), also when the Skeleton is down again at once
var risen: Array = []             # [where, seconds ago, whose]
func rise(id: int, at: Vector3) -> void:
	var r: Rec = recs.get(id)
	if r != null: r.raised = true
	risen.append([Vector3(at.x, 0, at.z), 0.0, whose(r.u) if r != null else 0])

static func type_of(u) -> String:
	if u.kind == "flying": return "flyer"
	if u.kind == "siege": return "siege"
	if u.kind == "caster": return "caster"
	if u.kind == "ranged": return "archer"
	return "brute" if u.name in BRUTES else "soldier"

# ---------- models ----------
func kind(slug: String) -> Kind:
	if kinds.has(slug): return kinds[slug]
	var k := Kind.new()
	k.slug = slug
	var path := _path(slug)
	k.art = "ink" if path.begins_with(ART_DIRS.ink) else ("warband" if path.begins_with(ART_DIRS.warband) else "classic")
	k.scene = load(path)
	if k.art == "ink": var q := Ink.unit_scene(path); k.scene = q[0]; k.ink = q[1]
	k.scale = METRE * SIZE.get(slug, 1.0)
	var n: Node3D = k.scene.instantiate()
	var mi: MeshInstance3D = _mesh_of(n)
	if k.ink: Ink.dress(mi, k.ink, 0)
	for s in mi.mesh.get_surface_count() if k.ink == null else 0:
		var sm: Material = mi.mesh.surface_get_material(s)
		var m := ShaderMaterial.new(); m.shader = UNIT_SHADER
		var nm := sm.resource_name.to_lower() if sm else ""
		m.set_shader_parameter("kind", 1 if nm.begins_with("team") else (2 if nm.begins_with("glow") else 0))
		if sm is BaseMaterial3D: m.set_shader_parameter("tex", sm.albedo_texture)
		Looks.body(m)
		k.mats.append(m)
	var ap: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
	for a in ["idle", "walk"]:
		if ap.has_animation(a): ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	k.attack_len = ap.get_animation("attack").length
	k.die_len = ap.get_animation("die").length
	k.walk_len = ap.get_animation("walk").length
	for a in ap.get_animation_list(): k.clips[String(a)] = ap.get_animation(a).length
	if ap.has_animation("ability"):
		ap.get_animation("ability").loop_mode = Animation.LOOP_NONE
		k.ability_len = ap.get_animation("ability").length
	var meta: Dictionary = k.ink.meta if k.ink else (_meta(slug) if k.art == "warband" else {})
	k.marks = meta
	k.moves = meta.get("moves", {})
	k.own = slug == Warlord.SLUG
	k.hit = minf(k.attack_len, (float(meta.hit) if meta.get("hit") != null else float(HIT.get(MODEL.get(slug, slug), roundi(k.attack_len * FPS * 0.4)))) / FPS)
	k.ability_hit = minf(k.ability_len, float(meta.abilityHit) / FPS) if meta.get("abilityHit") != null else k.ability_len * 0.4
	k.second_len = float(k.clips.get("attack2", 0.0))
	k.second_hit = minf(k.second_len, float(meta.get("hit2", meta.get("hit", 10))) / FPS)
	var sk: Skeleton3D = n.find_child("Skeleton3D", true, false)
	k.flinch = Flinch.fit(sk)
	for b in LAUNCH:
		var i := sk.find_bone(b)
		if i >= 0: k.launch = i; break
	if k.ink: for b in SPITS.get(slug, []): k.spits.append([sk.find_bone(b), Warlord.far_end(mi, sk, b)])
	k.biped = sk.find_bone("thigh_L") >= 0 or (sk.find_bone("leg_L") >= 0 and sk.find_bone("arm_L") >= 0)
	var aabb := k.ink.box if k.ink else mi.get_aabb()
	var head := sk.find_bone("head")
	k.top = minf(aabb.end.y, sk.get_bone_global_rest(head).origin.y + 0.45) if head >= 0 else aabb.end.y
	if k.own and sk.find_bone("crown") >= 0: k.top = sk.get_bone_global_rest(sk.find_bone("crown")).origin.y + 0.55   # his bar clears the fire
	k.low = maxf(0.0, aabb.position.y)
	k.mid = k.top * 0.6
	for b in ["chest", "body"]:
		if sk.find_bone(b) >= 0: k.mid = sk.get_bone_global_rest(sk.find_bone(b)).origin.y; break
	var rider := sk.find_bone("rhead")
	k.crown = maxf(k.top, sk.get_bone_global_rest(rider).origin.y + 0.4 if rider >= 0 else 0.0)
	# how far one walk cycle carries a two-legged unit: a planted foot slides back one step while the other swings
	var fl := sk.find_bone("foot_L"); var fr := sk.find_bone("foot_R")
	if meta.has("stride"): k.stride = float(meta.stride)      # measured when its clips were made (tools/blender/ink/moves.py)
	elif fl >= 0 and fr >= 0:
		add_child(n)
		ap.play("walk")
		var lo := [1e9, 1e9]; var hi := [-1e9, -1e9]
		for f in 13:
			ap.seek(k.walk_len * f / 12.0, true)
			for j in 2:
				var zz := sk.get_bone_global_pose([fl, fr][j]).origin.z
				lo[j] = minf(lo[j], zz); hi[j] = maxf(hi[j], zz)
		k.stride = 2 * maxf(hi[0] - lo[0], hi[1] - lo[1])
		remove_child(n)
	var rare := _rarity(slug)
	var key := path + slug if MODEL.has(slug) else path
	k.fit = _fits.get(key)
	if k.fit == null:
		k.fit = Looks.Fit.new() if k.own or k.ink else Looks.fit(mi, sk, rare[0], rare[1], k.top)
		if not (type_of(rare[2]) in ["archer", "siege", "caster"]):
			add_child(n)
			Looks.sweep(k.fit, n, mi, sk, ap, k.hit, "attack", k.ink != null)
			remove_child(n)
		_fits[key] = k.fit
	if k.second_len > 0 and k.fit.trail != null:
		k.second_fit = _fits.get(key + " attack2")
		if k.second_fit == null:
			k.second_fit = Looks.Fit.new()
			add_child(n)
			Looks.sweep(k.second_fit, n, mi, sk, ap, k.second_hit, "attack2", k.ink != null)
			remove_child(n)
			_fits[key + " attack2"] = k.second_fit
	if k.own:
		k.tip = Warlord.far_end(mi, sk)
		k.own_fit = _fits.get(key + " ability")
		if k.own_fit == null:
			k.own_fit = Looks.Fit.new()
			if k.ability_len > 0:
				add_child(n)
				Looks.sweep(k.own_fit, n, mi, sk, ap, k.ability_hit, "ability", k.ink != null)
				remove_child(n)
			_fits[key + " ability"] = k.own_fit
	n.free()
	kinds[slug] = k
	return k

# a Warband model's frames (docs/art-sets.md), {} when it has none
static func _meta(slug: String) -> Dictionary:
	var p: String = ART_DIRS.warband + "meta/%s.json" % MODEL.get(slug, slug)
	if not FileAccess.file_exists(p): return {}
	var j = JSON.parse_string(FileAccess.get_file_as_string(p))
	return j if j is Dictionary else {}

# which rarity and element a model's pieces are made for: [tier, element, {name, kind}], from the building that sends it
static func _rarity(slug: String) -> Array:
	GD.ensure()
	for b in GD.BUILDINGS + GD.COMMANDER_BUILDINGS + GD.UNIQUE_BUILDINGS + GD.HERO_BUILDINGS:
		if b.get("unit") != null and String(b.unit.name).to_lower().replace(" ", "_") == slug:
			return [Looks.TIERS.get(b.rarity, 0), maxi(0, Looks.ELEMENTS.find(b.element)), b.unit]
	for q in GD.SUMMONS.values():
		if String(q.name).to_lower().replace(" ", "_") == slug: return [Looks.SUMMONS.get(q.name, [0, 0])[0], 0 if slug == Warlord.SLUG else 4, q]
	return [0, 5, {"name": slug, "kind": "melee"}]

static func _mesh_of(n: Node) -> MeshInstance3D:
	if n is MeshInstance3D: return n
	for c in n.get_children():
		var m := _mesh_of(c)
		if m: return m
	return null

# makes a few of each unit the bases will send out ahead of the fight (no hitch when the first ones appear)
func prefetch(st: Dictionary, per_kind := 4) -> void:
	var names := {}               # -> whether a top roll sends it, so its edge is made now too
	for sd in st.sides:
		for b in sd.placed:
			if b.def.get("unit") != null: names[b.def.unit.name] = names.get(b.def.unit.name, false) or Looks.made_of(b.def.get("roll")) >= Looks.MASTER
		for d in sd.loadout:
			if d is Dictionary and d.get("unit") != null: names[d.unit.name] = names.get(d.unit.name, false) or Looks.made_of(d.get("roll")) >= Looks.MASTER
	for sd in st.sides:
		for d in sd.placed.map(func(b): return b.def) + sd.loadout:
			if d is Dictionary and d.has("trait") and d.get("unit") != null: seat(kind(slug_of(d.unit))); Traits.mesh(d.trait)
	# before the first one turns
	if st.sides.any(func(s): return s is Object and s.lv("Dragonkin") >= 4): kind(DRAGON)
	for own in DRAGON_OF: if names.has(own.capitalize()): kind(DRAGON_OF[own])
	for nm in names:
		var slug := slug_of({"name": nm, "kind": ""})
		var k := kind(slug)
		while k.pool.size() < per_kind: k.pool.append(_make(k))
		if names[nm] and k.ink == null: Looks.hull(_mesh_of(k.pool[0]).mesh)
	# what a building or a fallen unit may call up: read now, not in the middle of the fight
	# (the last boss only where he comes)
	for q in GD.SUMMONS: if (q != "warlord" and q != "giant") or q == "giant" and st.has("giant") or q == "warlord" and (st.get("lord") != null or (st.sides.size() > 1 and st.sides[1].rules.get("warlord"))): kind(slug_of(GD.SUMMONS[q]))

func _make(k: Kind) -> Node3D:
	var n: Node3D = k.scene.instantiate()
	var mi := _mesh_of(n)
	if k.ink: Ink.dress(mi, k.ink, 0)
	for s in k.mats.size(): mi.set_surface_override_material(s, k.mats[s])
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var ap: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	Looks.dress(mi, k.fit)
	n.scale = Vector3.ONE * k.scale
	return n

func _acquire(u) -> Rec:
	var r := Rec.new()
	r.id = u.id; r.u = u; r.side = u.side
	r.kind = kind(model_of(u))
	r.node = r.kind.pool.pop_back() if r.kind.pool.size() else _make(r.kind)
	r.mi = _mesh_of(r.node)
	r.ap = r.node.find_child("AnimationPlayer", true, false)
	r.skel = r.node.find_child("Skeleton3D", true, false)
	r.type = type_of(u)
	var seed_v := (int(u.id) * 2654435761) & 0xFFFFFFFF
	r.t = (seed_v % 1000) / 97.0
	r.cd = u.cd; r.hit_prev = u.hit
	r.cx = L.wx(u.pos); r.cz = way.z(u.pos, u.lat); r.px = r.cx; r.pz = r.cz; r.x = r.cx; r.z = r.cz
	r.pos = u.pos; r.lat = u.lat
	r.yaw = PI / 2 if u.side == 0 else -PI / 2
	r.size = pow(maxf(0.8, u.rad) / 0.8, 0.8) * (1.15 if u.reborn else 1.0)
	r.big = grown(r.kind) if u.champion else 1.0
	r.tall = clampf(1.0 + TITAN_STEP * (u.nth - 1), 1.0, TITAN_MOST)
	r.size *= r.tall
	if u.giant: r.tall = Sleeper.awake(_st)
	if u.hero and r.big == 1.0: r.tall = HERO      # (its `rad` makes it wider already)
	if r.big > 1.0: r.size = r.big * 1.1
	r.turned = r.kind.slug != slug_of(u); r.form = 1.0
	r.size *= grown_by(r)
	r.lift = 0.0; r.part = 1.0; r.splits = false; r.hop = -1.0; r.out = Vector3.ZERO; r.come = null
	if u.piece:
		if r.big == 1.0: r.size = pow(maxf(0.8, u.rad / Sim.SPLIT_SIZE) / 0.8, 0.8) * r.tall
		r.part = part_of(r.kind)
		r.size *= r.part; r.tall *= r.part
		if r.type == "flyer": r.lift = r.kind.mid * r.kind.scale * r.big * (1.0 - r.part)
		_leap(r)
	add_child(r.node)
	r.node.visible = true
	var tc := team_col(whose(u))
	tint(r.mi, tc, Color(L.ECOL.get(u.se, L.FCOL.get(u.sf, "#b8b2a8"))))
	if r.kind.ink: r.mi.set_meta("team", Ink.team_no(whose(u), safe_teams))
	r.dress = r.mi.get_parent().get_node_or_null("Look")
	r.look = look_of.call(u) if look_of.is_valid() else Looks.of(_st, u)
	Looks.show(r.mi, r.dress, r.look)
	r.ap.play("idle")
	r.ap.seek(fmod(r.t, r.kind.walk_len * 2.0), true)
	r.anim = "idle"
	r.abil_t = -1.0
	r.special = Traits.of(u)
	r.boss = Warlord.new(r, r.kind.tip, power.fx if power else null, power) if r.kind.own else null
	return r

func _release(r: Rec) -> void:
	if power: power.drop(r)
	remove_child(r.node)
	r.ap.stop(); arm(r, true)
	if r.kind.ink: Ink.rest(r.mi)
	r.kind.pool.append(r.node)

# a goblin on its way through the air with a Doomflinger's stone: [its kind, its model], for battle_fx.gd to move about and give back
func thrown(by) -> Array:
	var q: Dictionary = GD.SUMMONS.gobling
	var k := kind(slug_of(q))
	var n: Node3D = k.pool.pop_back() if k.pool.size() else _make(k)
	add_child(n); n.visible = true
	var mi := _mesh_of(n); var tc := team_col(whose(by)); var ec := Color(L.ECOL.get(by.se, L.FCOL.get(by.sf, "#b8b2a8")))
	tint(mi, tc, ec)
	if k.ink: mi.set_meta("team", Ink.team_no(whose(by), safe_teams))
	Looks.show(mi, mi.get_parent().get_node_or_null("Look"), Looks.make("Bronze", 1, null, by.se, str(by.sf)))
	var ap: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
	ap.play("walk"); ap.seek(k.walk_len * 0.25, true)
	return [k, n]

# unit r's model once more, in its look and colours, for the weapon it throws (thrown_weapon.gd); caught() takes it back
func copy_of(r: Rec) -> Node3D:
	var n: Node3D = r.kind.pool.pop_back() if r.kind.pool.size() else _make(r.kind)
	add_child(n); n.visible = true
	var mi := _mesh_of(n); var tc := team_col(whose(r.u)); var ec := Color(L.ECOL.get(r.u.se, L.FCOL.get(r.u.sf, "#b8b2a8")))
	tint(mi, tc, ec)
	if r.kind.ink: mi.set_meta("team", Ink.team_no(whose(r.u), safe_teams))
	Looks.show(mi, mi.get_parent().get_node_or_null("Look"), r.look)
	(n.find_child("AnimationPlayer", true, false) as AnimationPlayer).stop()
	return n

func caught(q: Array) -> void:
	remove_child(q[1])
	q[0].pool.append(q[1])

func clear() -> void:
	weapons.clear()
	for r in recs.values(): _release(r)
	recs.clear(); risen.clear()
	if traits: traits.begin(); traits.end()
	if collars: collars.begin(); collars.end()
	_last_t = 0.0; _last_alpha = 1.0
	_lordless = false
	_fresh = true
	if entrances: entrances.clear()

# ---------- every frame ----------
# st: the battle; sdt: battle seconds since the last frame (0 while paused); alpha: how far into the next tick the
# drawing is (units are drawn between their last two places); ticked: the battle moved on since the last frame
# rdt: real seconds since the last frame. A unit that fell as the round ended goes on falling in the build phase
func update(st: Dictionary, sdt: float, alpha: float, ticked: bool, rdt := 0.0) -> void:
	var fall := rdt if st.phase != "combat" else sdt   # and one that falls as the battle ends, the last boss above all
	_sdt = sdt; _rdt = rdt; _st = st
	anim_usec = 0
	if (art_set == "ink") != _inked: _ink_marks(art_set == "ink")
	if power: power.begin(recs)
	# ticks since the last frame (2x and 4x speed run several); between ticks the drawing never goes back (a pause draws
	# the tick's end, then play picks up part-way through it)
	var n := 1
	if ticked:
		var gone: float = st.t - _last_t
		n = maxi(1, roundi((gone if gone >= 0 else float(st.t)) / L.DT))
		_last_t = st.t
	else:
		alpha = maxf(alpha, _last_alpha)
	_last_alpha = alpha
	var slide := exp(-sdt * SLIDE)
	for r in recs.values(): r.seen = false
	for u in st.units:
		if u.dead: continue
		var r: Rec = recs.get(u.id)
		if r == null:
			r = _acquire(u); recs[u.id] = r
			if r.boss and _lordless: r.boss.emerge()   # the gate has just burst before our eyes
			elif entrances and not _fresh and st.phase == "combat": entrances.begin(r)
			elif power and sdt > 0 and not u.piece: power.arrive(r)
		r.seen = true; r.u = u
		if ticked:
			_moved(r, u, n)
		_slid(r, slide, sdt)
		r = _turned(r, u, fall)
		var nx := lerpf(r.px, r.cx, alpha) + r.ox; var nz := lerpf(r.pz, r.cz, alpha) + r.oz
		if r.toss >= 0.0: nx += r.flung * 0.6 * sin(PI * r.toss / FLUNG)
		if r.hop >= 0.0:
			r.hop += fall
			var left := 1.0 - _hopped(r)
			nx += r.out.x * left + r.away * _apart(r); nz += r.out.z * left
		if r.come:
			entrances.step(r, nx, nz, fall, rdt)   # (fall: a round may end while one still comes, and it would stay unseen all build phase)
			if r.come:
				var off := entrances.off(r)
				nx += off.x; nz += off.z
		var mv := Vector2(nx - r.x, nz - r.z).length()
		r.x = nx; r.z = nz
		var own := r.boss.clock(st, sdt, rdt) if r.boss else sdt
		r.age += own
		_aim(r, u)
		_step(r, u, sdt, mv)
		_pose(r, u, own)
	for r in recs.values():
		if r.seen: continue
		if r.dying < 0:
			r.dying = 0.0; r.come = null
			r.splits = _split_of(r.id, "id") != null
			if not r.splits:
				r.ap.play("die", 0.15)
				r.anim = "die"
			r.fx = Vector4(-1, -1, -1, -1)
			if power:
				power.drop(r)
				if not r.splits: power.fall(r, top_of(r))
			if r.boss: r.boss.fall()
			if not r.splits: fell.emit(Vector3(r.x, 0.5, r.z))   # (the pop is heard instead)
		r.dying += fall
		if r.hop >= 0.0: r.hop += fall
		if r.dying > death_of(r):
			recs.erase(r.id); _release(r)
			continue
		_pose(r, r.u, fall)
	_lordless = st.get("lord") == null
	_fresh = false
	_marks()
	if entrances: entrances.draw(sdt if st.phase == "combat" else rdt, rdt)

# the battle moved unit u on by n ticks: its last two places. What its own speed can't explain (Set spears' knockback,
# bodies pushed apart) happens in one tick in the rules; here it becomes a quick slide instead of a pop
func _moved(r: Rec, u, n: int) -> void:
	var dp: float = u.pos - r.pos; var dl: float = u.lat - r.lat
	r.pos = u.pos; r.lat = u.lat
	var far := sqrt(dp * dp + dl * dl); var own: float = u.spd * HASTE * L.DT * n
	var hauled := r.hauled   # a chain drags it along evenly, tick by tick, the last one too
	r.hauled = u.dragOn
	if far > own + 1e-6 and not (u.dragOn or hauled):
		var k := 1.0 - own / far
		for f in _st.fx:
			if f.k == "wave" and f.s != u.side and f.t > WAVE_T - (n + 1.5) * L.DT and not is_same(f, r.wave):
				r.wave = f; r.washed = true; r.stood = Vector2(r.x, r.z); r.flung = dp * k * L.SX
				r.swept = _reach.call(r.x) if is_same(f, _wave) else INF      # (sweep() says for how long, this very frame)
		r.ox -= dp * k * L.SX; r.oz -= way.z(u.pos, u.lat) - way.z(u.pos - dp * k, u.lat - dl * k)
		dp -= dp * k; dl -= dl * k
	r.cx = L.wx(u.pos); r.cz = way.z(u.pos, u.lat)
	r.px = r.cx - dp * L.SX / n; r.pz = way.z(u.pos - dp / n, u.lat - dl / n)

# what is left of a jump slides off; Kaelith's leap runs its own course, and whom Oren's wave throws back waits for the water
func _slid(r: Rec, slide: float, sdt: float) -> void:
	if r.leap >= 0.0:
		r.leap += sdt
		var k := clampf(r.leap / LEAP, 0.0, 1.0)
		r.ox = r.jump.x * (1.0 - k); r.oz = r.jump.y * (1.0 - k)
		if k >= 1.0: r.leap = -1.0
		return
	if r.swept > 0.0:      # in the rules it is on its way back already: here it stands where it stood
		r.swept -= sdt
		r.ox = r.stood.x - lerpf(r.px, r.cx, _last_alpha); r.oz = r.stood.y - lerpf(r.pz, r.cz, _last_alpha)
		if r.swept <= 0.0: r.toss = 0.0
		return
	if r.toss >= 0.0: r.toss += sdt; if r.toss >= FLUNG: r.toss = -1.0
	if r.washed:
		slide = exp(-sdt * SWEPT)
		if absf(r.ox) < 0.1: r.washed = false
	r.ox *= slide; r.oz *= slide

# he leaves for the enemy back line: the rules have him there at once, here he flies over (dragon_tide_fx.gd)
func leap(r: Rec) -> void:
	r.leap = 0.0; r.jump = Vector2(r.ox, r.oz)

# Oren's wave f throws everybody back: each goes as the water reaches it. reach: (world x) -> seconds from now. He may send it between
# two ticks, so whoever it throws is seen to move (_moved) in this frame or a few later
var _wave = null                  # the last one of his that has been seen
var _reach := Callable()
func sweep(f: Dictionary, reach: Callable) -> void:
	_wave = f; _reach = reach
	for r: Rec in recs.values(): if r.swept == INF: r.swept = reach.call(r.x)

# ---------- a Dragon, and a flyer brought down ----------
static func is_dragon(u, st: Dictionary) -> bool:
	return u.dragon or u.formRound > 0 and u.formRound == int(st.get("round", 0)) and st.phase == "combat"

func model_of(u) -> String:
	var s := slug_of(u)
	return DRAGON_OF.get(s, DRAGON) if is_dragon(u, _st) else s

# how much of its full size a new Dragon has now
static func grown_by(r: Rec) -> float:
	return lerpf(TURN_FROM[r.kind.slug], 1.0, smoothstep(0.0, 1.0, r.form)) if r.turned and r.form < 1.0 else 1.0

# Kaelith rears up and swells first (his clip `dragonform`), and the Dragon takes his place in the pose it ends in
func _rears(r: Rec) -> bool:
	if not is_dragon(r.u, _st): return false
	if not r.reared: r.reared = play_move(r, "dragonform"); return r.reared
	return r.abil_t >= 0.0 and r.abil_clip == "dragonform" and r.abil_t < float(r.kind.clips.dragonform) - 0.5 / FPS

# it turns into a Dragon and back, sinks to the ground and climbs again. Returns its Rec, a new one if it got another model
func _turned(r: Rec, u, dt: float) -> Rec:
	if model_of(u) != r.kind.slug:
		if not _rears(r): r = _swap(r, u)
	elif r.form < 1.0:
		var was := grown_by(r)
		r.form = minf(1.0, r.form + dt / TURNS)
		r.size *= grown_by(r) / was
	var want := 1.0 if u.kind == "flying" and u.downT > 0.0 and not u.flying else 0.0
	if r.down != want:
		r.down = move_toward(r.down, want, dt / (FALLS if want else CLIMBS))
	if r.down > 0.0 or r.drop > 0.0:
		r.drop = maxf(r.kind.low - 0.08, 0.2 * r.kind.mid) * r.kind.scale * r.big * r.tall * grown_by(r) * smoothstep(0.0, 1.0, r.down) + r.lift * r.down
	return r

# the same unit in the model it has now, where it is and as it goes
func _swap(old: Rec, u) -> Rec:
	var r := _acquire(u)
	for p in ["px", "pz", "cx", "cz", "x", "z", "pos", "lat", "ox", "oz", "yaw", "age", "t", "spd", "walk", "atk_t", "cd", "beat", "hit_prev", "hit_t", "swings", "seen", "hp_f", "chip", "chip_t", "tg_pos", "down", "drop", "leap", "jump", "swept", "washed", "wave", "stood", "toss", "flung", "hauled", "raised"]: r.set(p, old.get(p))
	if r.turned: r.form = 0.0; r.size *= grown_by(r)
	if power:
		power.drop(old)
		if (old.reared or old.turned) and power.fx: power.fx.abilities.sea.turned(r, _st.phase == "combat", self)
	_release(old); recs[u.id] = r
	return r

# faces the target (else down the lane); in reach means the next blow lands when the cooldown ends
func _aim(r: Rec, u) -> void:
	var want := PI / 2 if u.side == 0 else -PI / 2
	var tg = u.tg if u.tg != null else u.wait   # it keeps its eyes on one that can't be aimed at for a moment
	if tg != null and not tg.dead:
		var dx: float = L.wx(tg.pos) - r.x; var dz: float = way.z(tg.pos, tg.lat) - r.z
		if dx * dx + dz * dz > 0.01: want = atan2(dx, dz)
		r.in_r = Vector2(tg.pos - u.pos, tg.lat - u.lat).length() <= u.rng + 0.05 and u.tg != null
		r.tg_pos = spot(Vector3(tg.pos, tg.lat, 1 if tg.flying else 0), u.side)
	else:
		if way.gap: want = atan2(signf(want), signf(want) * way.slope(r.x) * way.side(way.lane(u.lat)))   # down its own lane, which bends
		var tp: float = u.wall if u.wall >= 0 else L.LEN + (foe_x - L.TOWER_X[1]) / L.SX if u.side == 0 else 0.0
		r.in_r = absf(tp - u.pos) <= u.rng + 0.05
		r.tg_pos = spot(Vector3(_st.giant.pos, u.lat * 0.8, 3) if u.wall >= 0 else Vector3(tp, u.lat, 2), u.side)
	var dy := wrapf(want - r.yaw, -PI, PI)
	r.yaw += dy * clampf(_sdt * 8.0 + (1.0 if r.age < 0.05 else 0.0), 0.0, 1.0)

# how long its death lasts on the lane. The last boss takes his time
const LORD_DEATH := 3.2
func death_of(r: Rec) -> float: return LORD_DEATH if r.boss else (SWELL if r.splits else float(DEATH[r.type]))

# ---------- Splitting ----------
# the split that unit fell in (key "id"), or came out of ("ids"), while its event lives; null if none
func _split_of(id: int, key: String):
	for f in _st.fx:
		if f.get("k") == "ab" and f.a == "split" and (f.id == id if key == "id" else id in f.ids): return f
	return null

# a small copy that has just come out: it starts inside the one that fell, facing as that did
func _leap(r: Rec) -> void:
	var f = _split_of(r.id, "ids")
	if f == null: return
	var was: Rec = recs.get(f.id)
	r.hop = 0.0
	r.out = (Vector3(was.x, 0, was.z) if was != null else way.at(f.pos, f.lat)) - Vector3(r.x, 0, r.z)
	r.out.y = 0.0
	r.away = APART * r.size / r.part * (1.0 if f.ids[0] == r.id else -1.0)
	if was != null: r.yaw = was.yaw

# still inside the one it comes out of
static func inside(r: Rec) -> bool: return r.hop >= 0.0 and r.hop < SWELL or r.come != null and r.come.wait > 0.0

static func _apart(r: Rec) -> float:
	var q := (r.hop - SWELL) / HOP
	return smoothstep(0.0, 0.8, q) * (1.0 - smoothstep(1.0, 1.0 + JOIN / HOP, q))

# how far along its hop it is, 0 to 1 (over the ground: fast out of the burst, slower as it comes down)
func _hopped(r: Rec) -> float:
	var k := clampf((r.hop - SWELL) / HOP, 0.0, 1.0)
	return 1.0 - (1.0 - k) * (1.0 - k)

# with Ink Legend the marks round the units are cut from paper too: hard shadows, drawn rings and motes
var _inked := false
var _soft: Texture2D
static var _hard: GradientTexture2D
func _ink_marks(on: bool) -> void:
	_inked = on
	if power: power.set_ink(on)
	if shadows == null: return
	var m: StandardMaterial3D = shadows.mmi.material_override
	if _soft == null: _soft = m.albedo_texture
	if _hard == null:
		var g := Gradient.new(); g.set_color(0, Color(0.078, 0.067, 0.114, 0.52)); g.set_color(1, Color(0.078, 0.067, 0.114, 0.0))
		g.set_offset(0, 0.70); g.set_offset(1, 0.74)
		_hard = GradientTexture2D.new(); _hard.gradient = g; _hard.fill = GradientTexture2D.FILL_RADIAL; _hard.fill_from = Vector2(0.5, 0.5); _hard.fill_to = Vector2(1.0, 0.5); _hard.width = 128; _hard.height = 128
	m.albedo_texture = _hard if on else _soft

var weapons := Weapon.new(self)
var asleep := []                  # the giant's clip while he sleeps, and how far into it he is (sleeper.gd)
var _lordless := false          # the last frame drew this battle, and the last boss wasn't out yet
# where on the screen's lane an attack goes; at: as the rules keep it in Unit.struck
var foe_x: float = L.TOWER_X[1]   # where the enemy's tower stands
var way := L.Way.new()            # and where the lanes lie
func spot(at: Vector3, side: int) -> Vector3:
	if at.z == 2: return Vector3((foe_x if side == 0 else L.TOWER_X[0]) - (1.2 if side == 0 else -1.2), 2.8, L.wz(at.y) * 0.3)
	return way.at(at.x, at.y, 2.4 if at.z == 1 else 1.6 if at.z == 3 else 1.1)

# how far into the next tick the drawing is (0 to 1)
func part() -> float: return _last_alpha

var _sdt := 0.0
var _rdt := 0.0
var _last_t := 0.0
var _last_alpha := 1.0
var anim_usec := 0              # of the last update, the time spent in the animation players (engine side)

# the animation clock
func _step(r: Rec, u, sdt: float, mv: float) -> void:
	var frozen: bool = u.frozenT > 0 or u.stunT > 0 or u.dragOn   # on a hook its feet don't walk
	var dt := 0.0 if frozen else sdt
	r.t += dt
	if sdt > 0: r.spd = lerpf(r.spd, mv / sdt, minf(1.0, sdt * 10.0))
	if not frozen: r.walk = lerpf(r.walk, 1.0 if r.spd > 0.35 * r.size else 0.0, minf(1.0, sdt * 9.0))
	if u.cd > r.cd + 0.05:
		r.atk_t = 0.0; r.beat = u.cd
		r.tg_pos = spot(u.struck, u.side)   # not its target now: the blow may have killed that one, and it looks for the next
		r.swings += 1
		if power and not (r.type in ["archer", "siege", "caster"] or u.rng > 4.0): power.blow(r, r.tg_pos.lerp(Vector3(r.x, r.tg_pos.y, r.z), 0.25), r.grand)
		if r.boss: r.boss.landed(r.tg_pos, r.grand)
		attacked.emit(r.type, u.get("se"), Vector3(r.x, 1.2, r.z), r.tg_pos, str(u.name))
	else:
		r.atk_t += dt
	r.cd = u.cd
	if u.hit > r.hit_prev + 0.02:
		r.hit_t = 0.0
		if r.boss == null: Flinch.hit(r.flinch, r.type)
		if r.boss: r.boss.struck(u.hp / u.maxHp)
	else: r.hit_t += sdt
	if u.hit < 0 and r.hit_prev >= 0: r.dodge_t = 0.0
	else: r.dodge_t += sdt
	r.hit_prev = u.hit

# where the attack clip is, in seconds, or -1: the hit frame falls on the moment the
# battle deals the damage; a unit that attacks faster than its clip plays it faster to fit
# which: 0 its attack, 1 its other blow, 2 its ability move
func _attack_time(k: Kind, cd: float, atk_t: float, ivl: float, in_r: bool, which := 0) -> float:
	var D: float = [k.attack_len, k.second_len, k.ability_len][which]; var H: float = [k.hit, k.second_hit, k.ability_hit][which]
	var sp := maxf(1.0, D / maxf(0.2, (ivl if ivl > 0 else D) * 0.8))
	if atk_t >= 0 and atk_t * sp < D - H: return H + atk_t * sp
	if in_r and cd > 0 and cd * sp <= H: return H - cd * sp
	return -1.0

# where unit r's swing is (_attack_time), choosing at the start of each one whether it is a flourish: with power
# (level 4 and up) every few blows are, and the blow lands at the same moment either way
func _swing(r: Rec, u) -> float:
	var ivl: float = r.beat if u.trPace and r.beat > 0.0 else u.ivl      # (Rage, Fire dance)
	var ca := _attack_time(r.kind, u.cd, r.atk_t, ivl, r.in_r, _which(r))
	if ca < 0.0 or ca < r.ca_prev - 1e-4:
		var n: int = EVERY[r.look.stage]
		var g: bool = (power != null or r.kind.own) and n > 0 and (r.swings + r.id) % n == n - 1
		var other: bool = r.kind.second_len > 0 and (r.swings + r.id) % 2 == 1
		if g != r.grand or other != r.second:
			r.grand = g; r.second = other
			ca = _attack_time(r.kind, u.cd, r.atk_t, ivl, r.in_r, _which(r))
	r.ca_prev = ca
	return ca

func _which(r: Rec) -> int: return 2 if _own_clip(r) else (1 if r.second else 0)

# those who shoot or cast make their flourish with their own ability move; the rest leap and spin (_flourish)
func _own_clip(r: Rec) -> bool:
	return r.grand and r.kind.ability_len > 0 and (r.kind.own or r.type in ["archer", "siege", "caster"])

# what a flourish adds to the body: (lift, turn, pitch, roll). It is over when the blow lands
func _flourish(r: Rec) -> Vector4:
	if r.ca_prev < 0 or r.kind.own or power.calm: return Vector4.ZERO   # (the last boss's other blow is all in its clip)
	var k := r.kind
	var own := _own_clip(r); var hit: float = [k.hit, k.second_hit, k.ability_hit][_which(r)]
	var p := r.ca_prev / maxf(0.05, hit)
	var amp := 0.8 + 0.12 * r.look.stage
	if r.type == "siege":     # the whole engine kicks as it fires
		var q := (r.ca_prev - hit)
		return Vector4.ZERO if q < 0 else Vector4(0.12 * amp * exp(-6.0 * q) * absf(sin(q * 14.0)), 0, -0.16 * amp * exp(-5.0 * q) * cos(q * 11.0) * minf(1.0, q / 0.04), 0)
	if own: return Vector4(0.3 * amp * sin(PI * clampf(r.ca_prev / k.ability_len, 0, 1)), 0, 0, 0)
	if p >= 1.0: return Vector4.ZERO
	var up := sin(PI * pow(p, 0.75))
	var turn := TAU * smoothstep(0.12, 0.92, p)
	if r.type == "flyer": return Vector4(0.25 * amp * up, 0, 0, turn)
	if r.type == "brute" or not k.biped: return Vector4(0.62 * amp * up, 0, -0.2 * up, 0)
	return Vector4(0.5 * amp * up, turn, 0, 0)

func _pose(r: Rec, u, sdt: float) -> void:
	var k := r.kind
	var s := k.scale
	if r.boss and r.boss.coming(): s *= r.boss.size()
	elif r.age < 0.3 and r.come == null and r.hop < 0.0 and not u.giant:
		var q := r.age / 0.3 - 1.0
		s *= maxf(0.05, 1.0 + 2.2 * q * q * q + 1.2 * q * q)
	var dying := r.dying >= 0
	var ap := r.ap
	var a0 := Time.get_ticks_usec()
	var abil_was := r.abil_t
	var abil_len := float(k.clips.get(r.abil_clip, k.attack_len)) if r.abil_t >= 0 else 0.0
	if r.abil_t >= abil_len: r.abil_t = -1.0
	if dying:
		var D := death_of(r)
		if not r.splits: ap.advance(sdt * maxf(1.0, k.die_len / maxf(0.8, D - 0.5)))
	else:
		var frozen: bool = u.frozenT > 0 or u.stunT > 0 or u.dragOn   # on a hook its feet don't walk
		var ca := _swing(r, u)
		var which := _which(r)
		var clip: String = ["attack", "attack2", "ability"][which]
		var hit: float = [k.hit, k.second_hit, k.ability_hit][which]
		var swing: String = ["attack", "attack2", "grand"][which]
		var abil := r.abil_t >= 0
		if abil:
			# the ability clip plays once over whatever it was doing, then the walk or idle blends back in
			if r.anim != "ability":
				ap.play(r.abil_clip, 0.1)
				ap.seek(r.abil_t, false)
				r.anim = "ability"
			if not frozen: ap.advance(sdt); r.abil_t += sdt
		elif sdt > 0:
			r.aw = (1.0 if ca >= hit - 1e-6 else minf(1.0, r.aw + sdt / 0.08)) if ca >= 0 else maxf(0.0, r.aw - sdt / 0.12)
			r.aw_hit = hit
		if u.giant and u.riseT > 0.0: Sleeper.stir(r, u.riseT, _st, asleep); r.anim = "wake"
		elif r.come and r.come.how == "stand" and r.come.t < r.come.dur:      # its fall, backwards
			ap.play("die"); ap.seek(minf(k.die_len, 1.1) * (1.0 - r.come.k()), true); r.anim = "up"
		elif abil: pass
		elif ca >= 0:
			if r.anim != swing:
				ap.play(clip, 0.03 if ca >= hit - 1e-6 else 0.08)
				ap.seek(ca, false)
				ap.advance(0.0)
				r.anim = swing
			else:
				var d := ca - ap.current_animation_position
				if d >= 0.0 and d < 0.25: ap.advance(d)
				else: ap.seek(ca, true)
		else:
			var want := "walk" if r.walk >= 0.5 else "idle"
			if r.anim != want:
				ap.play(want, 0.14 if r.anim in SWINGS else 0.18)
				# a squad doesn't march in step, nor breathe as one
				ap.seek(fmod(r.t, float(k.clips.get(want, 1.0))), false)
				r.anim = want
			var rate := 1.0
			if want == "walk" and k.stride > 0.15:
				rate = clampf(r.spd / (k.scale * r.big * r.tall) / k.stride * k.walk_len, 0.45 if r.big > 1.0 else 0.6, 1.9)
			if not frozen: ap.advance(sdt * rate)
		if power and r.look.trails():
			var tf := k.own_fit if k.own and which == 2 else (k.second_fit if which == 1 else k.fit)
			if ca >= 0 and not abil and tf != null and tf.trail != null: power.trail(r, (ca - tf.trail_a) / (tf.trail_b - tf.trail_a), tf.trail)
			elif r.trail != null: power.drop(r)
		if Flinch.step(r.flinch, 0.0 if frozen else sdt): Flinch.bend(r.flinch, k.flinch, r.skel, 0.6 if power and power.calm else 1.0)
		if r.boss and sdt > 0: r.boss.bend(sdt, clampf(absf(ca - hit) / 0.2, 0.0, 1.0) if ca >= 0 else 1.0)
	anim_usec += Time.get_ticks_usec() - a0
	# the root: place, facing, size; a jolt back when struck, a lean aside on a dodge; sinking at the end of a death
	var h := 0.0; var d2 := 0.0; var y := 0.0
	if not dying:
		if r.hit_t < 0.5 and r.boss == null and not u.giant: h = r.hit_t / 0.05 if r.hit_t < 0.05 else exp(-9.0 * (r.hit_t - 0.05)) * cos(18.0 * (r.hit_t - 0.05))
		if r.dodge_t < 0.45: d2 = sin(minf(1.0, r.dodge_t / 0.45) * PI)
		if r.come: y = entrances.off(r).y
	elif not r.splits:
		var D := death_of(r)
		var kk := clampf((r.dying - (D - 0.6)) / 0.6, 0.0, 1.0)
		y = -kk * kk * maxf(0.8, 0.45 * k.top) * s
		if r.look.stage >= 2 and power:
			# a powerful unit burns away into its element instead of sinking
			y = 0.0
			var gone := clampf((r.dying - (D - 1.15)) / 1.0, 0.0, 1.0)
			Looks.show(r.mi, r.dress, r.look, gone, r.faint)
	s *= (1.0 + GROW[r.look.stage]) * r.big * r.tall * grown_by(r)
	var wide := 1.0      # squash and stretch: against its height
	if r.splits: s *= 1.0 + (0.12 if power != null and power.calm else 0.30) * minf(1.0, r.dying / SWELL); wide = 1.12
	if r.hop >= 0.0:
		var q := (r.hop - SWELL) / HOP
		if q >= 1.0 + JOIN / HOP: r.hop = -1.0
		elif q < 1.0: y += (1.4 + 0.6 * r.size) * 4.0 * maxf(0.0, q) * (1.0 - q); s *= lerpf(0.6, 1.0, minf(1.0, maxf(0.0, q) * 2.5)); wide = 0.88
		elif q < 1.3: wide = 1.0 + 0.28 * sin(PI * (q - 1.0) / 0.3)      # it lands
	y += r.lift - r.drop
	if r.leap >= 0.0: y += 2.6 * 4.0 * (r.leap / LEAP) * (1.0 - r.leap / LEAP)
	if r.toss >= 0.0 and r.toss < TOSS and not dying: y += (0.5 if power != null and power.calm else 1.3) / maxf(1.0, r.size) * 4.0 * (r.toss / TOSS) * (1.0 - r.toss / TOSS)
	if r.come:
		var sh := entrances.shape(r)
		s *= sh.x; wide /= sh.y
		entrances.along(r)
	var fl := Vector4.ZERO if dying or not r.grand or r.abil_t >= 0 or r.come else _flourish(r)
	if r.come: fl.z = entrances.roll(r)
	if r.toss >= 0.0 and r.toss < TOSS and not dying: fl.z -= (0.25 if power != null and power.calm else 0.7) * sin(PI * r.toss / TOSS)      # on its back in the water
	if r.down > 0.0 and not dying and not (power and power.calm): fl.w += 0.13 * r.down * sin(r.t * 7.0)      # it struggles to get up
	y += fl.x * s
	var fxx := sin(r.yaw); var fzz := cos(r.yaw)
	var back := 0.1 * h * s; var side := 0.22 * d2 * s
	var dives := not dying and diving(r)
	r.node.visible = (dying or dives or not (u.dugT > 0)) and not (r.splits and r.dying >= SWELL) and not inside(r) # Tunnel: once it is under, nothing to see but the earth it moves (battle_abilities.gd)
	var at := r.from if dives else Vector2(r.x, r.z)
	r.node.position = Vector3(at.x - fxx * back - fzz * side, y, at.y - fzz * back + fxx * side)
	r.node.basis = Basis.from_euler(Vector3(-0.16 * h + fl.z, r.yaw + fl.y, 0.22 * d2 + fl.w), EULER_ORDER_YXZ).scaled_local(Vector3(wide, 1.0 / wide, wide) * s)
	if u.giant and not dying: Sleeper.rising(r, u.riseT, _st)
	if fl.w or r.come and fl.z: r.node.position += Vector3(0, k.mid * s, 0) - r.node.basis.orthonormalized() * Vector3(0, k.mid * s, 0)   # a flyer rolls about its body, not the ground, and so does a goblin that tumbles
	# struck flash, frozen tint, cloak, and a pulse on glowing parts as a blow lands
	var f := Vector4.ZERO
	if not dying:
		f.x = clampf(u.hit / 0.15, 0.0, 1.0) * (0.45 if r.boss or u.giant else 1.0)   # these two are always being struck
		if r.come: f.x = -entrances.flat(r)      # new: still a cutout in its side's colour
		f.y = 1.0 if u.frozenT > 0 else 0.0
		f.z = 1.0 if u.cloaked or u.vanishT > 0 and r.leap < 0.0 or absf(r.ox) > BLINK and r.leap < 0.0 and not r.washed else 0.0   # a blink across the lane is a shadow while it slides
		if r.aw > 0 and r.anim in SWINGS:
			f.w = maxf(0.0, 1.0 - absf(ap.current_animation_position - r.aw_hit) / 0.3) * r.aw
	if not f.is_equal_approx(r.fx):
		r.fx = f
		if k.ink: Ink.feel(r.mi, f)
		else: r.mi.set_instance_shader_parameter("fx", f)
	if r.boss and not dying: r.boss.frame(sdt, abil_was)

# where unit r's shot leaves from: its model's launch bone, or its middle
func muzzle(r: Rec) -> Vector3:
	if r.kind.launch < 0: return Vector3(r.x, 1.4, r.z)
	return r.node.global_transform * r.skel.get_bone_global_pose(r.kind.launch).origin

# a hero who throws its hammer stands without it until it is back
func hand(r: Rec) -> Vector3:
	var b := r.skel.find_bone("hammer") if r.skel else -1
	return r.node.global_transform * r.skel.get_bone_global_pose(b).origin if b >= 0 else Vector3(r.x, top_of(r) * 0.6, r.z)

func arm(r: Rec, on: bool) -> void:
	var b := r.skel.find_bone("hammer") if r.skel != null else -1   # (a practice dummy has no bones)
	if b >= 0: r.skel.set_bone_pose_scale(b, Vector3.ONE if on else Vector3.ONE * 0.001)

# where a flyer's shot leaves from: its mouth or its weapon, as its blow has it; `was` for one with neither
func spit(r: Rec, was: Vector3) -> Vector3:
	if r.kind.spits.is_empty(): return was
	var b: Array = r.kind.spits[1 if r.anim == "attack2" else 0]
	return r.node.global_transform * r.skel.get_bone_global_pose(b[0]) * b[1] if b[0] >= 0 else was

# blob shadows under every unit, and the rings: shields, invulnerable, the selected unit, co-op players
func _marks() -> void:
	if shadows == null: return
	traits.begin(); collars.begin()
	for r in recs.values():
		if inside(r): continue
		var D := death_of(r)
		var fade := 1.0 - clampf((r.dying - (D - 0.8)) / 0.8, 0.0, 1.0) if r.dying >= 0 and not r.splits else 1.0
		var base := {"brute": 1.9, "siege": 2.1, "flyer": 1.3}.get(r.type, 1.5) as float
		var ss: float = base * r.size * fade
		var here := Vector3(r.x, 0.035, r.z)
		if r.boss and r.boss.coming(): here = r.boss.ground(); ss *= r.boss.size()
		shadows.add(here, ss, Color(1, 1, 1, 0.9 if r.type != "flyer" else lerpf(0.6, 0.9, r.down)))
		if power and not (r.come and r.come.air()) and not (r.boss and r.boss.coming() and not r.boss.stands()): power.mark(r, ({"brute": 0.95, "siege": 1.05}.get(r.type, 0.75) as float) * r.size, top_of(r), fade if r.dying < 0 else clampf(1.0 - r.dying, 0.0, 1.0))
		if r.special != "" and r.node.visible: traits.mark(r, seat(r.kind), _sdt if _st.phase == "combat" else _rdt)
		if r.node.visible and Collar.of(r.u): collars.mark(r, neck(r.kind), whose(r.u))
		if r.dying >= 0 or r.come and r.come.air(): continue
		var u = r.u
		if u.dugT > 0: continue
		var rr: float = ({"brute": 0.95, "siege": 1.05}.get(r.type, 0.75) as float) * r.size
		if player_cols and u.side == 0 and not u.giant:
			rings.add(Vector3(r.x, 0.05, r.z), rr * 1.12 * 2, Color(L.player_col(u.owner >> 1)))
		if r.special != "": rings.add(Vector3(r.x, 0.049, r.z), rr * 2, Traits.TraitMark.colour(r.special))
		if u.shield > 0 and r.special != "shielded": rings.add(Vector3(r.x, 0.052, r.z), rr * 0.9 * 2, Color("#C9C2B0"))
		if u.invT > 0: rings.add(Vector3(r.x, 0.054, r.z), rr * 1.05 * 2, Color("#F2E3A0"))
		if r.raised:
			if light: light.add(Vector3(r.x, 0.046, r.z), rr * 3.4, Color(SOUL, 0.38))
			rings.add(Vector3(r.x, 0.05, r.z), rr * 1.15 * 2, Color(SOUL, 0.95))
		if r.big > 1.0:   # a champion stands in a pool of light, inside a double gold ring
			var up := clampf(r.age / 0.4, 0.0, 1.0)
			if light: light.add(Vector3(r.x, 0.047, r.z), rr * 3.6 * up, Color(CHAMP_COL, 0.34))
			rings.add(Vector3(r.x, 0.05, r.z), rr * 1.08 * 2 * up, Color(CHAMP_COL, 0.95)); rings.add(Vector3(r.x, 0.051, r.z), rr * 0.93 * 2 * up, Color(CHAMP_COL, 0.5))
		if u.hero and crests: crests.add_xf(Transform3D(Basis.from_scale(Vector3.ONE * rr * 1.2 * clampf(r.age / 0.4, 0.01, 1.0)), Vector3(r.x, 0.05, r.z)), Color.WHITE)
		if u.id == pointed and u.id != selected: rings.add(Vector3(r.x, 0.055, r.z), rr * 1.25 * 2, Color(1.0, 0.92, 0.7, 0.6))
		if u.id == selected: rings.add(Vector3(r.x, 0.056, r.z), rr * 1.25 * 2, Color("#D9A441"))
	traits.end(); collars.end()
	if power:
		power.end()
		power.moments(_sdt if _st.phase == "combat" else _rdt)

# where a trait's part goes on a kind of unit: read from its model once (a few ms), and kept between battles
static var _seats := {}
func seat(k: Kind) -> Traits.Fit:
	if k.trait_fit: return k.trait_fit
	var key := k.scene.resource_path + k.slug + k.art
	if not _seats.has(key):
		var n: Node3D = k.scene.instantiate(); var mi := _mesh_of(n)
		if k.ink: Ink.dress(mi, k.ink, 0)
		_seats[key] = Traits.fit(n, mi, n.find_child("Skeleton3D", true, false), k.ink.box if k.ink else mi.get_aabb(), k.crown, _flies(k.slug))
		n.free()
	k.trait_fit = _seats[key]
	return k.trait_fit

# the same for a tamed unit's collar
static var _necks := {}
func neck(k: Kind) -> Collar.Fit:
	if k.collar_fit: return k.collar_fit
	var key := k.scene.resource_path + k.slug + k.art
	if not _necks.has(key):
		var n: Node3D = k.scene.instantiate(); var mi := _mesh_of(n)
		if k.ink: Ink.dress(mi, k.ink, 0)
		_necks[key] = Collar.fit(n, mi, n.find_child("Skeleton3D", true, false), k.ink.box if k.ink else mi.get_aabb(), k.crown)
		n.free()
	k.collar_fit = _necks[key]
	return k.collar_fit

static func _flies(slug: String) -> bool: return str(_rarity(slug)[2].kind) == "flying"

func top_of(r: Rec) -> float:
	return r.kind.top * r.kind.scale * (1.0 + GROW[r.look.stage]) * r.big * r.tall * grown_by(r) + r.lift - r.drop

# how big a small copy of this kind is drawn, against a whole one
static func part_of(k: Kind) -> float: return clampf(1.0 - PIECE_STEP * k.top * k.scale, PIECE.x, PIECE.y)

# how much bigger a champion of this kind is drawn
static func grown(k: Kind) -> float:
	return clampf(TALL / (k.crown * k.scale), 1.25, CHAMPION)
