# Unit abilities on the lane: one burst
# when each ability event ('ab' in st.fx) starts, what it draws while it lives (rings rolling out, beams, the harpoon's
# rope, the breach shell's arc, the sniper's aim line), the unit's own ability move (battle_units.gd play_ability),
# and the markers its statuses leave on units every frame (a howl's blue glow, consecrated gold, bristling glints,
# burning, slowed frost, the head markers for challenged, marked, weakened and blinded, stunned stars).
# The demo paints an icon atlas for some markers; here they are coloured glows and sparks from the same batches as the
# other effects (a look choice of the port). Everything only reads the battle.
extends RefCounted

const L := preload("res://godot/battle/battle_lane.gd")
const Sim := preload("res://godot/sim/sim.gd")
const Units := preload("res://godot/battle/battle_units.gd")
const Sea := preload("res://godot/battle/dragon_tide_fx.gd")      # what the Dragonkin and the Tidefolk do
const TraitMark := preload("res://godot/ui/core/trait_mark.gd")
const POP := 0.20          # how long the burst of a unit that splits shows
const POPS := 6             # more of them at once than this, and each throws less about
const COL := {"fire": "#F28A3C", "frost": "#9FD8F5", "storm": "#D9C8FF", "earth": "#C9A66B", "shadow": "#B9A4E6", "light": "#F2E3A0",
	"gold": "#ffd76a", "dust": "#c9b08a", "bone": "#efe6d2", "blood": "#ff3b2a", "heal": "#c8ffd0", "drain": "#8fe07a", "soul": "#5fe39a"}
const T0 := {"spears": 0.35, "challenge": 0.5, "consecrate": 3.0, "howl": 0.6, "bristle": 2.0, "harpoon": 0.25, "breach": 0.45, "charge": 0.3,
	"hook": 0.85, "hooked": 0.4, "spray": 0.3, "quake": 0.5, "pierce": 0.2, "execute": 0.3, "drain": 0.4, "mend": 0.35, "grave": 0.9, "rise": 0.9, "harvest": 0.6,
	"snipe": 0.25, "dive": 0.5, "gdive": 0.5, "fling": 0.5, "cinder": 0.5, "blaze": 0.6, "feast": 0.5, "stomp": 0.5,
	"dig": 0.4, "surface": 0.5, "pounce": 0.35, "mob": 0.25, "trample": 0.5, "lockon": 0.25, "relay": 0.2, "reassemble": 0.6, "mirror": 0.6, "lure": 0.5, "meltdown": 0.6, "charged": 0.5, "song": 0.7, "snare": 0.35, "snap": 1.5, "wake": 0.9, "tremor": 0.7, "relight": 0.9, "split": 0.5, "blink": 0.35, "clap4": 0.6, "hammer": 0.5, "renew": 0.6, "levelup": 1.0,
	"riposte": 0.3, "bark": 0.6, "rebirth": 0.8, "trophy": 0.6, "inferno": 0.6, "lance": 0.3, "sunburst": 0.7, "field": 0.8, "rebuild": 0.8, "starlight": 0.9}   # (what lasts as long as its card says has the event's own t: vanish, undying, blizzard)
# moves whose key moment (the throw, the stamp) must come this soon after the event, in seconds, because what they do is seen at once: they skip the rest of their wind-up
const SOON := {"harpoon": 0.04, "breach": 0.04, "pounce": 0.2, "blink": 0.2, "spears": 0.25, "consecrate": 0.3, "stomp": 0.3, "trample": 0.3, "challenge": 0.4, "clap4": 0.06, "hammer": 0.04,
	"grasp": 0.1, "kraken": 0.12, "moonmend": 0.2, "hoard": 0.15, "dragonform": 0.25, "bark": 0.12, "rebirth": 0.2, "undying": 0.2, "blizzard": 0.2, "inferno": 0.04, "lance": 0.04, "sunburst": 0.15, "field": 0.2}
const AT_TARGET := ["quake", "pierce", "execute", "drain", "grave", "harvest", "fling", "feast", "mob", "lockon", "relay", "embertrail", "snap", "blizzard", "kindle", "dread", "down", "boil", "tentacle", "scales"]
const TO_ALLY := ["bark", "rebirth"]      # it happens to the ally `on`; b is where the hero stands
const STAR := Color("#45f0b4")           # Aether's own
const QUIET := ["snap", "trophy", "starlight", "kindle", "dread", "scales", "tentacle", "surge", "dragon", "levelup"]         # the HUD's portrait doesn't stir for these

var fx                     # battle_fx.gd
var _st: Array = []        # [event, its points] per live event (matched by identity, like battle_fx's _seen)
var last_song := ""         # the element of the last Spiresinger who called the tower
var sea: Sea
var _flying: Array = []    # harpoons, breach shells and snipe streaks in the air

func _init(f) -> void:
	fx = f
	sea = Sea.new(self)

func clear() -> void:
	_st.clear(); _flying.clear(); sea.clear()

func _state_of(f: Dictionary):
	for e in _st:
		if is_same(e[0], f): return e[1]
	return null

static func _c(k: String) -> Color:
	return Color(COL.get(k, k))

static func _ease(k: float) -> float:
	return 1.0 - pow(1.0 - clampf(k, 0.0, 1.0), 3.0)

func _live(units, id):
	if id == null: return null
	var r = units.recs.get(int(id))
	return r if r != null and r.dying < 0 else null

func _near(units, pos: float, lat: float, not_side: int):
	var best = null; var bd := 2.2
	var x := L.wx(pos); var z: float = fx.way.z(pos, lat)
	for r in units.recs.values():
		if r.dying >= 0 or r.side == not_side: continue
		var d: float = (r.x - x) * (r.x - x) + (r.z - z) * (r.z - z)
		if d < bd: bd = d; best = r
	return best

func _mid(units, r, fly: bool) -> float:
	return units.top_of(r) * 0.55 if r != null else (2.4 if fly else 1.0)

# ---------- drawing helpers on fx's batches ----------
func _ring(x: float, z: float, rx: float, rz: float, c: Color, a: float, y := 0.06) -> void:
	if a <= 0.01 or rx <= 0.01: return
	fx.rings.add_xf(Transform3D(Basis.from_scale(Vector3(rx * 2.0, 1, rz * 2.0)), Vector3(x, y, z)), Color(c, minf(1.0, a)))

func _glow_ground(x: float, z: float, rx: float, rz: float, c: Color, a: float) -> void:
	if a <= 0.01: return
	fx.patches.add_xf(Transform3D(Basis.from_scale(Vector3(rx * 2.2, 1, rz * 2.2)), Vector3(x, 0.05, z)), Color(c, minf(1.0, a)))

# stones thrown up round a point (from y up, out to R), falling back as k goes to 1
func _rubble(at: Vector3, k: float, n: int, R: float, y: float, c0 := Color("#6a6257"), c1 := Color("#4a443c")) -> void:
	for i in n:
		var a := i * 2.399; var far := R * (0.55 + 0.45 * fmod(i * 0.618, 1.0)); var high := 1.4 + 1.8 * fmod(i * 0.377, 1.0)
		var q := minf(1.0, k * (1.25 + 0.3 * fmod(i * 0.21, 1.0))); var s := (0.11 + 0.13 * fmod(i * 0.733, 1.0)) * minf(1.0, (1.0 - k) * 6.0)
		var p := Vector3(at.x + cos(a) * (0.7 + far * q), maxf(0.08, y * (1.0 - q) + 4.0 * high * q * (1.0 - q)), at.z + sin(a) * (0.7 + far * q) * 0.9)
		fx.stones.add_xf(Transform3D(Basis(Vector3(cos(a), 0.4, sin(a)).normalized(), k * 9.0 + i).scaled(Vector3(s, s * 0.75, s * 1.2)), p), c0 if i % 3 else c1)

func _glow(p: Vector3, s: float, c: Color, a: float) -> void:
	if a <= 0.01: return
	fx.glow.add(p, s, Color(c, minf(1.0, a)))

func _beam(a: Vector3, b: Vector3, thick: float, c: Color, al: float) -> void:
	if al <= 0.01: return
	fx._beam(a, b, thick, Color(c, minf(1.0, al)))

func _emit(p: Vector3, v: Vector3, life: float, s0: float, s1: float, c: Color, a0: float, g := 0.0, drag := 1.5) -> void:
	fx._emit(fx._glows, 900, p, v, life, s0, s1, c, a0, g, drag)

func _puff(p: Vector3, v: Vector3, life: float, s0: float, s1: float, c: Color, a0: float) -> void:
	fx._emit(fx._puffs, 420, p, v, life, s0, s1, c, a0, 0.0, 2.0)

# ---------- an event starts ----------
func start(f: Dictionary, units) -> void:
	var name: String = str(f.get("a", ""))
	if f.get("pos") == null: return
	var actor = _live(units, f.get("id"))
	var fly: bool = f.get("fly", false) == true
	var s := {"t0": maxf(0.05, float(T0.get(name, f.get("t", 0.4)))), "a": fx.way.at(float(f.pos), float(f.lat)), "b": Vector3.ZERO,
		"r": float(f.get("r", 0.0)) if f.get("r") != null else 0.0, "reach": 0.0, "col": _c("storm")}
	var at_target: bool = name in AT_TARGET
	var near = _near(units, float(f.pos), float(f.lat), int(f.s)) if at_target and not name in ["grave", "fling", "embertrail", "blizzard"] else null
	s.a.y = _mid(units, near, false) if at_target else _mid(units, actor if actor != null else _near(units, float(f.pos), float(f.lat), 1 - int(f.s)), name == "dive" or name == "gdive")
	if actor != null and not at_target: s.a.x = actor.x; s.a.z = actor.z
	if name in TO_ALLY:
		var it = _live(units, f.get("on"))
		if it != null: s.a = Vector3(it.x, _mid(units, it, false), it.z)
		s.b = fx.way.at(float(f.b.pos), float(f.b.lat), _mid(units, actor, false))
	elif f.get("b") != null and f.b.get("pos") != null:
		var bx := L.wx(float(f.b.pos)); var bz: float = fx.way.z(float(f.b.pos), float(f.b.lat))
		var own = actor if name == "drain" else null
		var nb = own if own != null else (null if name == "breach" else _near(units, float(f.b.pos), float(f.b.lat), 1 - int(f.s) if name in ["mend", "drain"] else int(f.s)))
		var by := 2.6 if name == "breach" else _mid(units, nb, fly)
		if own != null: bx = own.x; bz = own.z
		s.b = Vector3(bx, by, bz); s.to = nb
		if name == "spray":
			var dl := Vector2(float(f.b.pos) - float(f.pos), float(f.b.lat) - float(f.lat)).length()
			if dl < 1e-3: dl = 1.0
			var k: float = (s.r if s.r > 0 else dl) / dl
			s.reach = Vector2(s.b.x - s.a.x, s.b.z - s.a.z).length() * k
	else:
		s.b = s.a
	if name == "song" and actor != null: last_song = str(actor.u.se); s.col = Color(L.ECOL.get(actor.u.se, COL.storm))
	if name == "split":      # out of the middle of the one that fell, wherever the copies stand
		var was = units.recs.get(int(f.id)); var top: float = units.top_of(was) if was != null else 2.0
		if was != null: s.a.x = was.x; s.a.z = was.z; s.air = was.type == "flyer"
		if was != null and s.air: top += was.kind.mid * was.kind.scale * 0.4
		s.a.y = top * 0.52; s.r = clampf(0.6 + 0.45 * top * (0.7 if s.get("air", false) else 1.0), 1.2, 2.8); s.col = TraitMark.colour("splitting")
	if name == "pierce" and actor != null: s.col = Color(L.ECOL.get(actor.u.se, COL.storm))
	_st.append([f, s])
	# the unit's own move (Classic's `ability` action on the reworked seven, else its attack), and the HUD's portrait
	if actor != null and units.play_move(actor, name): pass      # a hero: a clip named like the event
	elif f.get("id") != null and name in ["spears", "challenge", "consecrate", "howl", "bristle", "harpoon", "breach", "feast", "stomp", "dig", "surface", "pounce", "trample", "reassemble", "mirror", "lure", "meltdown", "song", "snare", "wake", "hook", "clap4", "hammer", "bark", "rebirth", "undying", "blizzard", "inferno", "lance", "sunburst", "field", "grasp", "kraken", "moonmend", "hoard", "dragonform"]:
		units.play_ability(int(f.id), "dig" if name == "dig" else "ability", maxf(0.0, actor.kind.ability_hit - SOON[name]) if actor != null and SOON.has(name) else 0.0)
	elif name == "blink" and actor != null: units.play_ability(int(f.id), "ability", maxf(0.0, actor.kind.ability_hit - SOON.blink))      # it bursts out of its shadow where it comes out
	if f.get("id") != null and not name in QUIET: fx.ability_used.emit(int(f.id))
	if f.get("up") != null: units.rise(int(f.up), s.a)
	fx.heard.emit(name, s.a)
	if not sea.burst(name, f, s, units): _burst(name, f, s, units)

func _burst(name: String, f: Dictionary, s: Dictionary, units) -> void:
	var A: Vector3 = s.a; var B: Vector3 = s.b
	match name:
		"spears":
			fx.flash(B, Color("#fff4d6"), 1.7, 0.14); fx.sparks(B, Color("#e8e2d0"), 9, 4.5, 0.3, 0.09, -8, 0.8)
			var d := Vector3(B.x - A.x, 0, B.z - A.z).normalized()
			for i in 5:
				var k := i / 4.0 * 0.9
				_puff(Vector3(B.x - d.x * k, 0.15, B.z - d.z * k), Vector3(d.x * 1.2, 0.35 + randf() * 0.3, d.z * 1.2), 0.5 + randf() * 0.2, 0.18, 0.55, _c("dust"), 0.6)
		"challenge":
			fx.flash(A + Vector3(0, 0.2, 0), Color("#e6f6ff"), 2.4, 0.2); fx.sparks(A + Vector3(0, 0.2, 0), _c("frost"), 14, 5, 0.35, 0.09, -4, 0.6)
		"consecrate":
			fx.flash(Vector3(A.x, 0.8, A.z), Color("#fff1b0"), 3, 0.3); fx.sparks(Vector3(A.x, 0.4, A.z), _c("gold"), 18, 4, 0.6, 0.1, 3, 1.6)
			fx.puffs(Vector3(A.x, 0.1, A.z), Color("#f3e2a8"), 5, 0.7, 0.7, 0.9, 0.3, 0.35)
		"howl":
			var r = _live(units, f.get("id"))
			var dx := sin(r.yaw) if r != null else (-1.0 if int(f.s) else 1.0)
			var dz := cos(r.yaw) if r != null else 0.0
			var m := A + Vector3(dx * 0.6, 0.3, dz * 0.6)
			fx.flash(m, Color("#dff3ff"), 1.4, 0.18)
			for i in 7: _puff(m, Vector3(dx * 3 * (0.6 + randf() * 0.6), 0.6 * (0.5 + randf()), dz * 3 * (0.6 + randf() * 0.6)), 0.6 * (0.7 + randf() * 0.6), 0.18, 0.7, Color("#e8f6ff"), 0.6)
			fx.sparks(m, _c("frost"), 6, 2.5, 0.5, 0.07, 0, 1)
		"bristle":
			fx.flash(A, Color("#f0f4ff"), 2.0, 0.15); fx.sparks(A, Color("#dfe6ee"), 14, 5, 0.3, 0.08, -10, 0.25)
		"harpoon":
			_flying.append({"kind": "harpoon", "from": A, "to": B, "t": 0.0, "dur": f.get("air", 0.16)})
		"breach":
			fx.flash(A, Color("#fff0c0"), 1.6, 0.12); fx.puffs(A, Color("#d8d0c0"), 3, 0.5, 0.5, 0.3, 0.6, 0.5)
			_flying.append({"kind": "breach", "from": A, "to": B, "t": 0.0, "dur": f.get("air", 0.38), "arc": 1.6})
		"charge":
			fx.flash(B, Color("#efe6ff"), 2.2, 0.2); fx.sparks(B, Color("#e6f3ff"), 12, 6, 0.35, 0.09, -8, 1); fx.puffs(Vector3(A.x, 0.2, A.z), _c("dust"), 3, 0.5, 0.5, 0.5, 0.4, 0.45)
		"hook":
			fx.puffs(Vector3(A.x, 0.15, A.z), _c("dust"), 3, 0.5, 0.5, 0.5, 0.3, 0.45)
		"hooked":  # it lands before him: dust thrown on past the Lancer, stones, a few sparks off the hook
			fx.puffs(Vector3(A.x, 0.2, A.z), _c("dust"), 12, 0.9, 0.7, 1.1, 0.4, 0.75); fx.sparks(Vector3(A.x, 0.4, A.z), Color("#fff1c8"), 9, 4.5, 0.35, 0.09, -9, 1.0)
		"spray":
			var d := Vector3(B.x - A.x, 0, B.z - A.z)
			if d.length() < 1e-3: d = Vector3(1, 0, 0)
			d = d.normalized()
			var reach := maxf(0.5, s.reach)
			var a0 := atan2(d.z, d.x)
			var cols := [Color("#F28A3C"), Color("#ffd27a"), Color("#ff5a1f")]
			fx.flash(A + d * 0.6, Color("#ffb15a"), 1.0, 0.12)
			for i in 30:
				var a := a0 + (randf() - 0.5) * 0.75
				var v := reach / 0.2 * (0.55 + randf() * 0.55)
				_emit(A + d * 0.5, Vector3(cos(a) * v, (randf() - 0.3) * 1.2, sin(a) * v), 0.3 + randf() * 0.14, 0.12, 0.55, cols[i % 3], 0.9, 2.0, 2.0)
			for i in 3: _puff(A + d * reach * 0.7, Vector3(d.x, 1.2, d.z), 0.8, 0.3, 0.8, Color("#5b4e4a"), 0.4)
		"quake":
			fx.flash(Vector3(A.x, 0.5, A.z), Color("#e8d3a6"), 2.2, 0.2); fx.sparks(Vector3(A.x, 0.3, A.z), Color("#9b968d"), 12, 4, 0.6, 0.14, -14, 1.6)
			var rr := maxf(0.8, s.r * 0.7)
			for i in 10:
				var a := i / 10.0 * TAU
				_puff(Vector3(A.x + cos(a) * rr * L.SX, 0.15, A.z + sin(a) * rr * L.SZ), Vector3(cos(a) * 0.8, 0.5, sin(a) * 0.8), 0.8, 0.3, 0.8, _c("earth"), 0.55)
		"pierce":
			fx.flash(A, Color("#efe6ff"), 1.0, 0.12); fx.sparks(A, s.col, 6, 3.5, 0.25, 0.08); fx.flash(B, Color("#efe6ff"), 1.0, 0.12); fx.sparks(B, s.col, 6, 3.5, 0.25, 0.08)
		"execute":
			fx.sparks(A, Color("#ff4a3a"), 12, 5, 0.35, 0.09, -8, 0.8); fx.flash(A, Color("#ff6a5a"), 1.5, 0.12)
		"drain":
			fx.flash(A, _c("drain"), 1.0, 0.15)
		"mend":
			fx.flash(B, _c("heal"), 1.4, 0.22); fx.sparks(B - Vector3(0, 0.3, 0), Color("#e8ffe0"), 10, 2, 0.6, 0.08, 2.5, 1.2)
		"grave", "rise":  # a Skeleton climbs out of the ground: earth and bones thrown up, in a green light
			fx.puffs(Vector3(A.x, 0.15, A.z), Color("#4a4050"), 6, 0.6, 0.7, 0.5, 0.6, 0.55); fx.sparks(Vector3(A.x, 0.4, A.z), _c("bone"), 14, 5, 0.6, 0.12, -10, 2.2)
			fx.flash(Vector3(A.x, 0.8, A.z), _c("soul"), 2.6, 0.25)
		"harvest":
			fx.sparks(A, Color("#d8c8ff"), 6, 2, 0.5, 0.07, 1.5, 1.4)
		"feast":  # Bone feast: a bone burst where the unit fell; the bones fly to the Colossus (per frame)
			fx.sparks(A, _c("bone"), 8, 3, 0.4, 0.08, -4, 1.2); fx.puffs(Vector3(A.x, 0.2, A.z), Color("#4a4050"), 3, 0.4, 0.5, 0.3, 0.4, 0.45)
		"stomp":  # Brimstone stomp: a fiery shock under the Greater Demon, embers and dark smoke
			fx.flash(Vector3(A.x, 0.4, A.z), Color("#ff8a3a"), 2.8, 0.22)
			for c in [_c("fire"), Color("#ff5a1f")]: fx.sparks(Vector3(A.x, 0.3, A.z), c, 10, 6, 0.55, 0.12, -10, 1.4)
			var rs := maxf(0.8, s.r * 0.8)
			for i in 10:
				var a := i / 10.0 * TAU
				_puff(Vector3(A.x + cos(a) * rs * L.SX, 0.15, A.z + sin(a) * rs * L.SZ), Vector3(cos(a) * 0.8, 0.5, sin(a) * 0.8), 0.8, 0.3, 0.8, Color("#3c3030"), 0.55)
		"snipe":
			_flying.append({"kind": "snipe", "from": A, "to": B, "t": -0.1, "dur": 0.1})
		"dive":
			fx.flash(A, Color("#e9f7ff"), 1.8, 0.18); fx.sparks(A, _c("frost"), 10, 3, 0.4, 0.08, -3, 0.5)
		"gdive":
			fx.flash(A, Color("#d8d2c8"), 1.4, 0.15); fx.puffs(A, Color("#a59c8e"), 4, 0.5, 0.5, 0.4, 0.2, 0.5)
		"fling":
			fx.puffs(Vector3(A.x, 0.15, A.z), _c("dust"), 9, 0.7, 0.7, 0.9, 0.4, 0.6); fx.sparks(Vector3(A.x, 0.2, A.z), Color("#d8c7a6"), 6, 3, 0.4, 0.07, -12, 1.4)
		"blaze":  # Wildfire: a burning enemy bursts. It is in the thick of the fight, so the fire goes up over the heads, toward the camera
			var up: Vector3 = A + Vector3(0, 0.5, 0) + fx._eye().z * 1.3
			fx.elements.hit(fx.elements.number("Fire"), up, Vector3.RIGHT, 4, true, 0.0, 1.35)
			fx.flash(up, Color("#ffb15a"), 3.6, 0.22); fx.flash(up, Color("#fff1c0"), 1.8, 0.12)
			for c in [Color("#ffd27a"), Color("#ff5a1f")]: fx.sparks(up, c, 8, 7, 0.6, 0.14, -6, 1.4)
			fx.puffs(up, Color("#4a3c38"), 5, 0.8, 0.9, 0.7, 1.3, 0.5)
		"cinder":
			fx.flash(A, Color("#ffb15a"), 3.4, 0.25); fx.flash(A, Color("#fff1c0"), 1.6, 0.12)
			for c in [Color("#F28A3C"), Color("#ffd27a"), Color("#ff5a1f")]: fx.sparks(A, c, 9, 7, 0.6, 0.13, -6, 1.2)
			fx.puffs(A, Color("#4a3c38"), 7, 0.9, 1.1, 0.8, 1.1, 0.5)
		# Beastkin and Automata (Evan, 2026-12-22)
		"embertrail":
			fx.sparks(Vector3(A.x, 0.2, A.z), Color("#ffb04a"), 5, 2, 0.5, 0.08, -2, 1.2)
		"dig":
			fx.puffs(Vector3(A.x, 0.2, A.z), _c("dust"), 9, 0.8, 0.8, 0.9, 0.5, 0.65); fx.sparks(Vector3(A.x, 0.3, A.z), Color("#7a5a38"), 14, 4, 0.6, 0.14, -12, 1.6)
		"surface":
			fx.puffs(Vector3(A.x, 0.2, A.z), _c("dust"), 10, 0.9, 0.8, 1.0, 0.7, 0.65); fx.sparks(Vector3(A.x, 0.3, A.z), Color("#7a5a38"), 20, 6, 0.7, 0.16, -13, 1.8)
			fx.flash(Vector3(A.x, 0.5, A.z), Color("#e8d3a6"), 1.8, 0.16)
		"pounce":
			fx.flash(B, Color("#c9b5f0"), 1.7, 0.14); fx.sparks(B, Color("#efe6ff"), 9, 5, 0.3, 0.09, -8, 0.8); fx.puffs(Vector3(A.x, 0.15, A.z), _c("dust"), 2, 0.4, 0.4, 0.4, 0.3, 0.45)
		"blink":  # Shadowstep: dark smoke where it stood, and a cut of violet light where it comes out
			A = fx.way.at(float(f.pos), float(f.lat))
			fx.puffs(Vector3(A.x, 0.5, A.z), Color("#3a3050"), 8, 0.6, 0.7, 0.8, 0.7, 0.75); fx.sparks(Vector3(A.x, 0.9, A.z), _c("shadow"), 8, 3, 0.4, 0.09, -2, 0.8)
			fx.flash(B, Color("#d9c8ff"), 1.9, 0.16); fx.sparks(B, Color("#efe6ff"), 10, 5, 0.35, 0.09, -5, 0.8); fx.puffs(Vector3(B.x, 0.4, B.z), Color("#3a3050"), 4, 0.5, 0.5, 0.6, 0.5, 0.5)
		"mob":
			fx.sparks(A + Vector3(0, 0.2, 0), Color("#3a3448"), mini(6, 1 + int(f.get("n", 1))), 2.5, 0.4, 0.09, -3, 0.8)
		"trample":
			var rt := maxf(0.8, s.r)
			for i in 8:
				var a := i / 8.0 * TAU
				_puff(Vector3(A.x + cos(a) * rt * L.SX * 0.7, 0.15, A.z + sin(a) * rt * L.SZ * 0.7), Vector3(cos(a), 0.6, sin(a)), 0.7, 0.3, 0.8, Color("#dfe9f2"), 0.55)
		"lockon":
			pass
		"relay":
			fx.flash(B, Color("#dfe9ff"), 1.0, 0.12)
		"reassemble":
			fx.sparks(Vector3(A.x, 0.2, A.z), Color("#9b968d"), 14, 3, 0.6, 0.15, 3, 1.4); fx.puffs(Vector3(A.x, 0.15, A.z), _c("dust"), 5, 0.6, 0.6, 0.6, 0.4, 0.5)
			fx.flash(A, Color("#8fe0e4"), 1.5, 0.2)
		"mirror":  # a fallen Decoy's copy steps out of shards of glass
			fx.sparks(Vector3(A.x, 0.4, A.z), Color("#dff6ff"), 18, 4, 0.6, 0.12, -4, 1.4); fx.flash(A, Color("#b9ecff"), 2.2, 0.24)
		"lure":
			fx.flash(A + Vector3(0, 0.2, 0), Color.WHITE, 2.4, 0.2); fx.sparks(A + Vector3(0, 0.2, 0), Color("#dff6ff"), 10, 4, 0.4, 0.09, -2, 0.8)
		"meltdown":
			fx.flash(A, Color("#ff8a3a"), 3, 0.3); fx.sparks(A, Color("#ffd27a"), 16, 6, 0.6, 0.12, -8, 1.2); fx.puffs(A + Vector3(0, 0.6, 0), Color("#e2ddd3"), 8, 0.8, 1.0, 1.0, 1.6, 0.55)
		"charged":
			fx.flash(A, Color("#fff3b0"), 1.8, 0.2); fx.sparks(A, Color("#8fe0e4"), 8, 3, 0.4, 0.08, 1, 0.8)
		"relight":  # Widow's Lantern: it stands up again as itself, in a warm light
			fx.flash(Vector3(A.x, 0.5, A.z), Color("#ffe2a0"), 2.4, 0.28); fx.sparks(Vector3(A.x, 0.3, A.z), Color("#ffd98a"), 14, 2.6, 0.7, 0.09, 3.0, 1.2)
		"snare":  # it comes down on the road (battle_snares.gd draws it)
			fx.puffs(Vector3(A.x, 0.15, A.z), _c("dust"), 5, 0.5, 0.5, 0.7, 0.3, 0.5); fx.sparks(Vector3(A.x, 0.3, A.z), _c("shadow"), 6, 2, 0.4, 0.08, -2, 0.8)
		"snap":  # and shuts round its victim
			fx.snares.snap(f)
			fx.flash(Vector3(A.x, 0.7, A.z), Color("#f3ecff"), 2.0, 0.14); fx.sparks(Vector3(A.x, 0.5, A.z), Color("#fff1d8"), 14, 5, 0.35, 0.09, -9, 1.2)
			fx.puffs(Vector3(A.x, 0.15, A.z), _c("dust"), 6, 0.6, 0.6, 0.9, 0.4, 0.55)
		# the commanders' own units (Evan, 2026-12-23: "Build all 4")
		"song":  # Tower song: the note leaves her; the rings and the falling light are drawn as it lives
			fx.flash(A + Vector3(0, 0.9, 0), s.col, 1.7, 0.22); fx.sparks(A + Vector3(0, 0.9, 0), s.col, 7, 2.2, 0.6, 0.09, 2.0, 1.4)
		"wake":  # Slumber's end: the ground bursts round the Titan, more with each one
			var n := minf(5.0, float(f.get("n", 1))); var R := 1.5 + 0.22 * n
			fx.flash(Vector3(A.x, 0.6, A.z), Color("#e8d3a6"), 3.0 + 0.3 * n, 0.3); fx.sparks(Vector3(A.x, 0.6, A.z), Color("#c8f07a"), 18, 6, 0.8, 0.2, 1.5, 1.4)
			for i in 14:
				var a := i / 14.0 * TAU
				_puff(Vector3(A.x + cos(a) * R, 0.2, A.z + sin(a) * R * 0.9), Vector3(cos(a) * 1.6, 0.8, sin(a) * 1.4), 1.1 + randf() * 0.4, 0.9, 1.9 + 0.12 * n, Color("#e9dcc0"), 0.9)
			fx.shake(0.22 + 0.05 * n)
		"tremor":  # Last tremor: the mountain comes down
			fx.flash(Vector3(A.x, 0.7, A.z), Color("#e8d3a6"), 3.6, 0.28); fx.sparks(Vector3(A.x, 0.4, A.z), Color("#fff1a0"), 10, 5, 0.5, 0.1, -3, 0.9)
			for i in 12:
				var a := i / 12.0 * TAU
				_puff(Vector3(A.x + cos(a) * 0.8, 0.2, A.z + sin(a) * 0.8), Vector3(cos(a) * 3.2, 0.6, sin(a) * 3.0), 1.1 + randf() * 0.3, 0.9, 2.0, Color("#e9dcc0"), 0.9)
			fx.shake(0.3)
		# heroes (Evan, 2026-12-29)
		"clap4":  # Thunderclap: the ground bursts under her; Thunderstorm: the sky comes down on her as well
			var big: bool = f.get("big", false); var rx: float = s.r * L.SX; var rz: float = s.r * L.SZ
			fx.flash(Vector3(A.x, 0.6, A.z), Color("#efe6ff"), 3.0 if big else 2.4, 0.2); fx.sparks(Vector3(A.x, 0.4, A.z), Color("#e6f3ff"), 22 if big else 12, 7, 0.45, 0.11, -9, 1)
			for i in 14:
				var a := i / 14.0 * TAU
				_puff(Vector3(A.x + cos(a) * rx * 0.55, 0.15, A.z + sin(a) * rz * 0.55), Vector3(cos(a) * rx * 1.5, 0.6, sin(a) * rz * 1.5), 0.8 + randf() * 0.3, 0.4, 1.0, _c("dust"), 0.75)
			if big: fx.scars.thunder(A.x, A.z); fx.shake(0.14)
		"hammer": fx.puffs(Vector3(A.x, 0.15, A.z), _c("dust"), 3, 0.5, 0.5, 0.5, 0.3, 0.45)   # (its flight: hammer_flies)
		# Corvin
		"riposte": fx.flash(B, Color("#e6d9ff"), 2.2, 0.14); fx.sparks(B, Color("#efe6ff"), 14, 6.5, 0.35, 0.1, -8, 1)
		"vanish":  # he goes up in smoke where the kill was; what trails him is drawn as it lives
			fx.puffs(Vector3(A.x, 0.5, A.z), SMOKE, 9, 0.7, 0.8, 0.8, 0.9, 0.8); fx.sparks(A, _c("shadow"), 8, 3, 0.5, 0.09, 1.5, 0.9)
		# Linnea
		"bark": pass   # (leaves: _leaves)
		"rebirth":
			fx.flash(Vector3(A.x, 0.7, A.z), Color("#d6ff9a"), 2.8, 0.28); fx.sparks(Vector3(A.x, 0.3, A.z), Color("#b8f06a"), 14, 2.8, 0.7, 0.1, 2.5, 1.4)
			_again(units, f, "stand")
		# Drogath
		"undying":  # Too angry to die: a roar, and he burns with rage until it is over
			fx.flash(A, Color("#ff5a3a"), 4.0, 0.3); fx.sparks(A, Color("#ff3b2a"), 18, 7, 0.55, 0.13, -5, 1.2); fx.puffs(Vector3(A.x, 0.2, A.z), _c("dust"), 8, 0.7, 0.7, 1.3, 0.4, 0.6); fx.shake(0.12)
		"trophy": pass   # (quiet: it comes with every kill)
		# Morthen
		"blizzard":
			fx.flash(Vector3(A.x, 0.8, A.z), Color("#dff4ff"), 3.4, 0.3); fx.sparks(Vector3(A.x, 0.4, A.z), Color("#cfefff"), 18, 6, 0.6, 0.12, -4, 1.4)
			for id in f.get("ids", []):      # Deep freeze: ice shuts round each of them
				var r = _live(units, id)
				if r != null: fx.sparks(Vector3(r.x, 0.5, r.z), Color("#e6f8ff"), 8, 4, 0.4, 0.1, -9, 1.2)
		# Ixara
		"inferno":
			fx.flash(A, Color("#ffb15a"), 3.2, 0.2)
			for c in [Color("#ffd27a"), Color("#ff5a1f")]: fx.sparks(A, c, 12, 7, 0.55, 0.13, -5, 0.8)
		# Saela
		"lance":
			fx.flash(A, Color("#fff1b0"), 1.8, 0.14)
			_flying.append({"kind": "lance", "from": A, "to": B, "r": s.get("to"), "units": units, "t": 0.0, "dur": f.get("air", 0.2)})
		"sunburst": fx.flash(A + Vector3(0, 1.4, 0), Color("#fff1b0"), 4.2, 0.3)
		# Aurum
		"field":
			fx.flash(A, Color("#ffe9a0"), 3.2, 0.25)
			for r in units.recs.values():      # whoever stands inside has a shield now
				if r.dying < 0 and r.side == int(f.s) and r.id != f.id and Vector2(r.u.pos - float(f.pos), r.u.lat - float(f.lat)).length() <= s.r: fx.sparks(Vector3(r.x, 0.3, r.z), _c("gold"), 5, 1.6, 0.6, 0.09, 2.5, 1.4)
		"rebuild":
			fx.puffs(Vector3(A.x, 0.3, A.z), Color("#e6d9b8"), 7, 0.8, 0.7, 1.2, 0.5, 0.6); fx.sparks(A, Color("#ffd76a"), 14, 6, 0.5, 0.12, -9, 1.2)
			_again(units, f, "build")
		"starlight": pass   # Aether's bonus as a round begins: drawn as it lives
		"levelup":
			fx.flash(A, Color("#fff1b0"), 3.4, 0.3)
			for c in [Color("#ffe08a"), Color("#c9a8ff")]: fx.sparks(Vector3(A.x, 0.4, A.z), c, 14, 4.5, 0.8, 0.12, -2, 1.6)
			var u = _live(units, f.get("id"))
			if u != null: units.relook(u)
			fx.levelled.emit(int(f.id), A)
		"renew":
			fx.sparks(Vector3(A.x, 0.3, A.z), _c("gold"), 7, 1.4, 0.7, 0.08, 2.5, 1.4)
		_:
			var u = _live(units, f.get("id"))
			var c := Color("#ffffff")
			if u != null: c = Color(L.ECOL.get(u.u.se, L.FCOL.get(u.u.sf, "#ffffff")))
			fx.flash(A, c, 1.4, 0.2)

# ---------- every frame while each event lives ----------
# fly: the same, but a battle or round that ends lets what is in the air finish its way
func frame(fxl: Array, units, sdt: float, t: float, fly: float) -> void:
	for f in fxl:
		if f.get("k") != "ab": continue
		var s = _state_of(f)
		if s == null: continue
		var k := clampf(1.0 - float(f.t) / s.t0, 0, 1)
		var al := minf(1.0, float(f.t) * 8.0)
		if not sea.draw(str(f.a), f, s, k, al, sdt, t, units): _draw(str(f.a), f, s, k, al, sdt, t, units)
	var keep := []
	for e in _st:
		for f in fxl:
			if is_same(f, e[0]): keep.append(e); break
	_st = keep
	_step_flying(fly)

func _draw(name: String, f: Dictionary, s: Dictionary, k: float, al: float, sdt: float, t: float, units) -> void:
	var A: Vector3 = s.a; var B: Vector3 = s.b
	match name:
		"spears":
			if k < 0.4: _beam(A + Vector3(0, 0.1, 0), B, 0.11, Color("#f4ead2"), al * (1 - k / 0.4))
			var rr := 0.4 + 1.1 * _ease(k)
			_ring(B.x, B.z, rr, rr, _c("dust"), (1 - k) * 0.8)
		"challenge":
			var rr := maxf(1.0, s.r) * _ease(minf(1.0, k * 1.6))
			_ring(A.x, A.z, rr * L.SX, rr * L.SZ, _c("frost"), (1 - k) * 0.95)
			_glow_ground(A.x, A.z, rr * L.SX, rr * L.SZ, _c("frost"), (1 - k) * 0.25)
			var ids = f.get("ids")
			if ids is Array:
				for i in mini(12, ids.size()):
					var r = _live(units, ids[i])
					if r != null: _beam(A + Vector3(0, 0.2, 0), Vector3(r.x, units.top_of(r) * 0.6, r.z), 0.05, _c("frost"), (1 - k) * 0.7)
		"consecrate":
			var age: float = s.t0 - float(f.t)
			var fade := minf(1.0, float(f.t) / 0.8)
			var rr := maxf(0.8, s.r) * _ease(minf(1.0, age / 0.25))
			var pulse := 0.8 + 0.2 * sin(t * 5)
			_ring(A.x, A.z, rr * L.SX, rr * L.SZ, _c("gold"), 0.85 * fade * pulse)
			_ring(A.x, A.z, rr * L.SX * 0.62, rr * L.SZ * 0.62, _c("light"), 0.4 * fade)
			_glow_ground(A.x, A.z, rr * L.SX * 1.05, rr * L.SZ * 1.05, _c("gold"), 0.32 * fade)
			if age < 0.4: _ring(A.x, A.z, rr * L.SX * (1 + age), rr * L.SZ * (1 + age), Color("#fff6d8"), 1 - age / 0.4)
			if sdt > 0 and randf() < sdt * 14 * fade:
				var a := randf() * TAU; var d := sqrt(randf()) * rr
				_emit(Vector3(A.x + cos(a) * d * L.SX, 0.2, A.z + sin(a) * d * L.SZ), Vector3(0, 1.1, 0), 0.8, 0.1, 0.03, Color("#fff1b0"), 0.9, 0.4, 0.2)
		"howl":
			var R := maxf(1.0, s.r)
			_ring(A.x, A.z, R * L.SX * _ease(k), R * L.SZ * _ease(k), Color("#e6f6ff"), (1 - k) * 0.85)
			var k2 := maxf(0.0, (k - 0.2) / 0.8)
			if k2 > 0: _ring(A.x, A.z, R * L.SX * _ease(k2), R * L.SZ * _ease(k2), _c("frost"), (1 - k2) * 0.6)
		"bristle":
			if k < 0.15: _ring(A.x, A.z, 0.6 + k * 8, 0.6 + k * 8, Color("#dfe6ee"), 1 - k / 0.15)
		"charge":
			fx._lightning(A + Vector3(0, 0.3, 0), B, _c("storm"), 0.07, al, int(floor(t * 14)) * 7 + 5)
			if k < 0.5: fx._lightning(B + Vector3(0.6, 5, -0.4), B, Color("#cfe8ff"), 0.06, al * (1 - k * 2), int(floor(t * 14)) * 3 + 9)
		"hook":
			_chain(f, s, units, sdt)
		"hooked":
			var rr := 0.5 + 1.3 * _ease(k)
			_ring(A.x, A.z, rr, rr, _c("dust"), (1 - k) * 0.95)
		"quake":
			var R := maxf(1.0, s.r)
			_ring(A.x, A.z, R * L.SX * _ease(k), R * L.SZ * _ease(k), _c("earth"), (1 - k) * 0.95)
			_glow_ground(A.x, A.z, R * L.SX * _ease(k), R * L.SZ * _ease(k), Color("#a88a5a"), (1 - k) * 0.35)
			var k2 := maxf(0.0, (k - 0.25) / 0.75)
			if k2 > 0: _ring(A.x, A.z, R * L.SX * 0.7 * _ease(k2), R * L.SZ * 0.7 * _ease(k2), Color("#e0c48c"), (1 - k2) * 0.7)
		"pierce":
			_beam(A, B, 0.2, s.col, al * 0.45); _beam(A, B, 0.05, Color.WHITE, al)
		"execute":
			var p := _ease(minf(1.0, k * 4))
			_glow(A, 1.6 + 0.6 * p, _c("blood"), al * 0.7)
			_beam(A + Vector3(-0.4, 0.5, 0) * p, A + Vector3(0.4, -0.5, 0) * p, 0.07, Color.WHITE, al)
		"drain":
			_beam(A, B, 0.06, _c("drain"), al * 0.3)
			for i in 5:
				var p := fmod(k * 1.6 + i / 5.0, 1.0); var w := sin(p * PI)
				var q := A.lerp(B, p) + Vector3(0, w * 0.6, 0)
				_glow(q, 0.65, _c("drain"), al * w); _glow(q, 0.25, Color("#f0fff0"), al * w)
		"mend":
			_beam(A + Vector3(0, 0.5, 0), B, 0.3, Color("#b8f5c8"), al * 0.35); _beam(A + Vector3(0, 0.5, 0), B, 0.08, Color("#f2fff4"), al * 0.85)
			_glow(B, 1.3, _c("heal"), al * 0.5)
		"grave", "rise":
			var R := 0.6 + 0.9 * _ease(k)
			var up := 4.2 * _ease(minf(1.0, k * 2.5))
			_ring(A.x, A.z, R, R, _c("soul"), 1 - k); _glow_ground(A.x, A.z, 1.7, 1.7, _c("soul"), al * 0.7)
			for i in 6:   # a pillar of light, higher than any unit in the crowd round it
				var y := up * i / 5.0
				_glow(Vector3(A.x, y, A.z), 1.5 - 0.14 * i, _c("soul"), al * 0.6); _glow(Vector3(A.x, y, A.z), 0.55 - 0.05 * i, Color("#eafff0"), al * 0.7)
		"harvest":
			var y: float = A.y + 2.2 * _ease(k); var sw := sin(k * 9) * 0.2
			_glow(Vector3(A.x + sw, y, A.z), 0.8, Color("#c9b6ff"), al); _glow(Vector3(A.x + sw, y, A.z), 0.3, Color.WHITE, al)
			for i in range(1, 4): _glow(Vector3(A.x + sin((k - i * 0.05) * 9) * 0.2, y - i * 0.22, A.z), 0.5 - i * 0.1, _c("shadow"), al * (1 - i * 0.25))
		"feast":  # three bone shards arc from the fallen unit into the Colossus
			for i in 3:
				var p := clampf(k * 1.4 - i * 0.12, 0.0, 1.0); var w := sin(p * PI)
				if p <= 0 or p >= 1: continue
				var q := A.lerp(B, p) + Vector3(0, w * 1.2, 0)
				_glow(q, 0.55, _c("bone"), al * w); _glow(q, 0.2, Color.WHITE, al * w)
			if k > 0.6: _glow(B, 1.8, _c("bone"), al * (1 - k) * 1.5)
		"stomp":
			var R := maxf(1.0, s.r)
			_ring(A.x, A.z, R * L.SX * _ease(k), R * L.SZ * _ease(k), _c("fire"), (1 - k) * 0.95)
			_glow_ground(A.x, A.z, R * L.SX * _ease(k), R * L.SZ * _ease(k), Color("#ff5a1f"), (1 - k) * 0.45)
		"snipe":
			if k < 0.5: _beam(A, B, 0.03, Color("#ff6b5a"), 0.9 * (1 - k / 0.5))
			var rs := 1.3 - 0.5 * _ease(minf(1.0, k * 2))
			_ring(B.x, B.z, rs * 0.5, rs * 0.5, Color("#ff6b5a"), al * 0.9, 0.08)
			_glow(B + Vector3(0, 0.2, 0), 0.6, Color("#ff9a8a"), al * 0.6)
		"dive":
			var r = _live(units, f.get("id"))
			if r != null:
				var y: float = units.top_of(r) * 0.55
				_glow(Vector3(r.x, y, r.z), 1.4, _c("frost"), al * 0.5)
				if sdt > 0:
					for i in 2: _emit(Vector3(r.x + (randf() - 0.5) * 0.4, y + (randf() - 0.5) * 0.4, r.z + (randf() - 0.5) * 0.4), Vector3(0, -0.3, 0), 0.45, 0.24, 0.04, Color.WHITE if i else _c("frost"), 0.85, 0, 1)
		"gdive":
			var r = _live(units, f.get("id"))
			if r != null and sdt > 0:
				var y: float = units.top_of(r) * 0.55
				_puff(Vector3(r.x + (randf() - 0.5) * 0.4, y, r.z + (randf() - 0.5) * 0.4), Vector3(0, 0.2, 0), 0.6, 0.25, 0.7, Color("#a59c8e"), 0.5)
		"fling":
			var rr := 0.3 + 1.4 * _ease(k)
			_ring(A.x, A.z, rr, rr, _c("dust"), (1 - k) * 0.7)
		"split":  # it swells first (battle_units.gd), then bursts
			var age: float = s.t0 - float(f.t) - Units.SWELL
			if age < 0.0: return
			if not s.has("open"): s.open = true; _pop(f, s)
			var q := age / POP
			if q < 1.0:      # on the camera's side of whoever stands round it, or a crowd hides it
				var eye: Basis = fx._eye()
				fx.pops.add_xf(Transform3D((eye * Basis(Vector3.BACK, float(int(f.id) % 7))).scaled_local(Vector3.ONE * s.r * (0.8 + 0.6 * _ease(q))), A + eye.z * 3.5), s.col)
			if not s.get("air", false):
				var R: float = s.r * (0.5 + 0.9 * _ease(k))
				_ring(A.x, A.z, R, R * 0.9, s.col, (1.0 - k) * 0.9)
		"cinder", "blaze":
			var R := maxf(1.0, s.r)
			_ring(A.x, A.z, R * L.SX * _ease(k), R * L.SZ * _ease(k), _c("fire"), 1 - k)
			_glow_ground(A.x, A.z, R * L.SX * _ease(k), R * L.SZ * _ease(k), Color("#ff7a2a"), (1 - k) * 0.5)
		"embertrail":  # burning ground, for as long as it burns
			var r := maxf(0.6, s.r) * 0.8
			var a := minf(1.0, float(f.t) * 2) * minf(1.0, (s.t0 - float(f.t)) * 6 + 0.2); var fl := 0.85 + 0.15 * sin(t * 9 + A.x * 3)
			_glow_ground(A.x, A.z, r * L.SX, r * L.SZ, Color("#ff6a1f"), 0.55 * a * fl); _glow(Vector3(A.x, 0.3, A.z), 0.6 * fl, Color("#ffb04a"), 0.7 * a)
			if sdt > 0 and randf() < sdt * 5: _emit(Vector3(A.x + (randf() - 0.5) * r, 0.2, A.z + (randf() - 0.5) * r), Vector3(0, 1.2, 0), 0.6, 0.08, 0.02, Color("#ffb04a"), 0.9, 0, 0.5)
		"surface":
			var R := 2.2 * _ease(k)
			_ring(A.x, A.z, R * L.SX, R * L.SZ, _c("earth"), (1 - k) * 0.9)
		"pounce":
			for i in 5:
				var p := minf(1.0, k * 2) - i * 0.07
				if p > 0: _glow(A.lerp(B, p) + Vector3(0, sin(p * PI) * 0.9, 0), 0.7 - i * 0.1, _c("shadow"), al * (1 - k) * (1 - i * 0.18))
		"trample":
			var R := maxf(1.0, s.r) * _ease(k)
			_ring(A.x, A.z, R * L.SX, R * L.SZ, _c("frost"), (1 - k) * 0.85)
		"lockon":
			var r = _live(units, f.get("id")); var n := minf(10.0, float(f.get("n", 1))) / 10.0
			if r != null: _beam(Vector3(r.x, units.top_of(r) * 0.6, r.z), A, 0.03 + 0.05 * n, Color("#8fe0e4"), al * (0.25 + 0.5 * n))
			_glow(A, 0.5 + 0.5 * n, Color("#bff4f6"), al * (0.3 + 0.4 * n))
		"relay":
			fx._lightning(A, B, Color("#bfe4ff"), 0.05, al, int(floor(t * 14)) * 5 + 3)
		"lure":
			var R := 1.8 * _ease(k)
			_ring(A.x, A.z, R, R, Color("#dff6ff"), 1 - k); _glow(A + Vector3(0, 0.3, 0), 1.4 * (1 - k) + 0.3, Color.WHITE, al * 0.8)
		"charged":
			var R := 0.6 + 0.8 * _ease(k)
			_ring(A.x, A.z, R, R, Color("#fff3b0"), 1 - k)
		"relight":
			var R := 0.5 + 0.7 * _ease(k)
			var up := 3.4 * _ease(minf(1.0, k * 2.5))
			_ring(A.x, A.z, R, R, Color("#fff0c4"), 1 - k); _glow_ground(A.x, A.z, 1.8, 1.8, Color("#ff9d2e"), al * 0.8)
			for i in 6:   # a soft pillar of light, thinner toward its top
				var y := up * i / 5.0
				_glow(Vector3(A.x, y, A.z), 1.7 - 0.16 * i, Color("#ffa53a"), al * 0.7); _glow(Vector3(A.x, y, A.z), 0.7 - 0.07 * i, Color("#fff6dc"), al * 0.8)
		"song":  # rings of sound roll off her, two notes rise swaying, and a ring closes on the enemy the tower is to strike
			var r = _live(units, f.get("id")); var x: float = r.x if r != null else A.x; var z: float = r.z if r != null else A.z
			for i in 3:
				var q := k * 1.5 - i * 0.22
				if q > 0.0 and q < 1.0: _ring(x, z, 0.4 + 1.5 * _ease(q), (0.4 + 1.5 * _ease(q)) * 0.9, s.col, (1 - q) * 0.9)
			for i in 2:
				var q := clampf(k * 1.25 - i * 0.2, 0.0, 1.0)
				if q > 0.0 and q < 1.0:
					var p := Vector3(x + (i * 2 - 1) * 0.35 + sin(q * 8.0 + i * 2.0) * 0.18, A.y + 0.9 + 1.9 * q, z); var na := sin(q * PI)
					_glow(p, 0.62, s.col, na); _glow(p, 0.26, Color.WHITE, na); _beam(p + Vector3(0.09, 0, 0), p + Vector3(0.09, 0.42, 0), 0.045, s.col.lightened(0.4), na); _beam(p + Vector3(0.09, 0.42, 0), p + Vector3(0.26, 0.3, 0), 0.05, s.col.lightened(0.4), na)
			var c := minf(1.0, k * 2.6)
			if k < 0.55: _ring(B.x, B.z, 1.5 - 0.9 * _ease(c), 1.5 - 0.9 * _ease(c), s.col, 0.9 * c, 0.08); _glow_ground(B.x, B.z, 0.9, 0.9, s.col, 0.5 * c)
		"clap4":
			var big: bool = f.get("big", false); var q := _ease(minf(1.0, k * 2.4)); var rx: float = s.r * L.SX * q; var rz: float = s.r * L.SZ * q
			_ring(A.x, A.z, rx, rz, Color("#6a58d8"), (1 - k) * 1.2, 0.07); _ring(A.x, A.z, rx * 0.8, rz * 0.8, Color("#e6dcff"), (1 - k) * 0.8, 0.065); _glow_ground(A.x, A.z, rx, rz, Color("#8f7cff"), (1 - k) * (0.75 if big else 0.5))
			var h := (2.3 if big else 1.6) * sin(PI * minf(1.0, k * 1.25 + 0.14))      # the bolts shoot up out of the ring, then sink back
			if k < 0.55: fx.shocks.add_xf(Transform3D(Basis.from_scale(Vector3(rx, h, rz)) * Basis(Vector3.UP, fx._eye().get_euler().y), Vector3(A.x, 0.05, A.z)), BOLT)
			var sd := int(floor(t * 16)) * 11
			for i in 7:      # and lightning runs round it
				var a := (i + sd * 0.13) / 7.0 * TAU; var b := a + 0.75
				fx._lightning(Vector3(A.x + cos(a) * rx * 0.8, 0.25, A.z + sin(a) * rz * 0.8), Vector3(A.x + cos(b) * rx * 0.95, 0.3, A.z + sin(b) * rz * 0.95), BOLT, 0.05, al, sd + i, true)
			if big and k < 0.55:
				for i in 3:      # out of the sky, with a kink on the way
					var to := Vector3(A.x + (i - 1) * 0.5, A.y * (1.6 if i == 1 else 0.2), A.z + (0.0 if i == 1 else 0.5)); var mid := to + Vector3((i - 1) * 1.6 + 0.7 * sin(sd + i * 2.0), 4.2, -0.6); var w := 0.11 if i == 1 else 0.075
					fx._lightning(Vector3(A.x + (i - 1) * 1.2, 13, A.z - 1.5), mid, BOLT, w, 1 - k / 0.55, sd + i * 31, true); fx._lightning(mid, to, BOLT, w, 1 - k / 0.55, sd + i * 17, true)
		"levelup":  # a gold pillar shoots up round him, and two rings roll out
			var r = _live(units, f.get("id")); var x: float = r.x if r != null else A.x; var z: float = r.z if r != null else A.z
			for i in 2:
				var q := clampf(k * 1.5 - i * 0.25, 0.0, 1.0); var R := 0.8 + 2.0 * _ease(q)
				if q > 0.0 and q < 1.0: _ring(x, z, R, R * 0.9, [Color("#ffb928"), Color("#b48cff")][i], (1 - q) * 1.2)
			for i in 10:
				var q := clampf(k * 1.6 - (i * 3 % 10) * 0.06, 0.0, 1.0); var p := Vector3(x + cos(i * TAU / 10) * 1.15, 0.2 + A.y * 2.6 * q, z + sin(i * TAU / 10) * 1.0)
				if q > 0.0 and q < 1.0: fx._beam(p, p + Vector3(0, 1.1 * sin(PI * q), 0), 0.1, Color("#ffd76a", 0.95), fx.streaks)
			_glow_ground(x, z, 1.9, 1.9, _c("gold"), (1 - k) * 0.9); _glow(Vector3(x, A.y * (0.6 + k), z), 2.6, Color("#ffe9a8"), sin(PI * k) * 0.7)
		"renew":
			var r = _live(units, f.get("id")); var x: float = r.x if r != null else A.x; var z: float = r.z if r != null else A.z
			var R := 0.8 + 0.9 * _ease(k); _ring(x, z, R, R, Color("#ffb928"), 1 - k)
			for i in 7:      # short strokes of gold rise round it
				var q := clampf(k * 1.5 - (i * 3 % 7) * 0.07, 0.0, 1.0); var p := Vector3(x + cos(i * TAU / 7) * 1.05, 0.3 + A.y * 2.0 * q, z + sin(i * TAU / 7) * 0.95)
				if q > 0.0 and q < 1.0: fx._beam(p, p + Vector3(0, 0.55 * sin(PI * q), 0), 0.09, Color("#ffc93c", 0.95), fx.streaks)
			_glow_ground(x, z, 1.2, 1.2, _c("gold"), (1 - k) * 0.6); _glow(Vector3(x, A.y * (0.5 + k), z), 1.6, Color("#ffe9a8"), sin(PI * k) * 0.5)
		"starlight":  # stars climb round it, more and higher the stronger it has made the unit
			var r = _live(units, f.get("id"))
			if r == null: return
			var much := clampf(float(f.get("much", 0.5)), 0.0, 1.0); var top: float = units.top_of(r); var n := 3 + roundi(4 * much)
			var R := (0.75 + 0.5 * much) * (0.7 + 0.5 * _ease(k))
			_ring(r.x, r.z, R, R * 0.9, STAR, (1 - k) * 1.1); _glow_ground(r.x, r.z, R, R * 0.9, STAR, (1 - k) * 0.7)
			for i in n:
				var q := clampf(k * 1.35 - 0.35 * float(i) / n, 0.0, 1.0)
				if q <= 0.0 or q >= 1.0: continue
				var a := i * TAU / n + k * 2.4; var p := Vector3(r.x + cos(a) * R, 0.2 + (top + 0.4) * q, r.z + sin(a) * R * 0.8)
				fx.stars.add_xf(Transform3D(fx._eye() * Basis(Vector3.BACK, a).scaled(Vector3.ONE * (0.42 + 0.3 * much) * sin(PI * q)), p), STAR)
		"riposte":  # one cut up and one down through the enemy, on the camera's side of the crowd
			var eye: Basis = fx._eye(); var way := 1.0 if B.x >= A.x else -1.0
			for i in 2:
				var q := k * 1.7 - i * 0.45
				if q > 0.0 and q < 1.0: fx.bits.cut.add_xf(Transform3D(eye * Basis(Vector3.BACK, (1.0 - 2.0 * i) * (_ease(q) * 1.9 - 1.1) + (0.0 if way > 0 else PI)) * Basis.from_scale(Vector3(1.0, 1.0, 1.0) * (1.5 - 0.25 * i) * sin(PI * minf(1.0, q * 0.8 + 0.2))), B + eye.z * 1.6 - Vector3(way * 0.7, 0, 0)), Color("#8a63e0"))
		"vanish":
			var r = _live(units, f.get("id"))
			if r != null:
				_glow_ground(r.x, r.z, 1.1, 1.0, Color("#8a63e0"), 0.6 * al); _ring(r.x, r.z, 0.85, 0.75, Color("#6a4fb0"), 0.5 * al)
				if sdt > 0 and randf() < sdt * 20: _puff(Vector3(r.x + (randf() - 0.5) * 0.7, 0.3 + randf() * A.y, r.z + (randf() - 0.5) * 0.5), Vector3(0, 0.7, 0), 0.7, 0.3, 0.75, SMOKE, 0.65)
		"bark":
			var r = _live(units, f.get("on"))
			if r != null: _leaves(B, r, units, k, 11, 1.25, 0.5)
		"rebirth":
			var r = _live(units, f.get("on")); var at: Vector3 = A if r == null else Vector3(r.x, A.y, r.z)
			var R := 0.6 + 1.0 * _ease(k)
			_ring(at.x, at.z, R, R * 0.9, Color("#5fae2e"), (1 - k) * 1.2); _glow_ground(at.x, at.z, 1.8, 1.7, Color("#9be04a"), al * 0.8)
			for i in 6:      # a soft pillar of green light, as over a Skeleton that rises
				var y := 3.6 * _ease(minf(1.0, k * 2.5)) * i / 5.0
				_glow(Vector3(at.x, y, at.z), 1.5 - 0.14 * i, Color("#9be04a"), al * 0.55); _glow(Vector3(at.x, y, at.z), 0.6 - 0.05 * i, Color("#f4ffdc"), al * 0.6)
			if r != null: _leaves(B, r, units, k, 13, 0.8, 1.5)
		"undying":
			var r = _live(units, f.get("id"))
			if r != null: _rage(r, units, s.t0 - float(f.t), al, sdt, t)
		"trophy":  # a tooth drops onto his chain
			var r = _live(units, f.get("id")); var q := k / 0.55
			if r != null:
				var top: float = units.top_of(r); var near: Vector3 = fx._eye().z * 0.9 * r.size
				if q < 1.0: fx.bits.ice.add_xf(Transform3D((fx._eye() * Basis(Vector3.BACK, PI + 0.5 * sin(q * 9.0))).scaled_local(Vector3.ONE * 0.95 * minf(1.0, q * 8.0)), Vector3(r.x, lerpf(top + 1.9, top * 0.8, q * q), r.z) + near), Color("#f3e6c4"))
				else: _glow(Vector3(r.x, top * 0.62, r.z) + near, 0.9, Color("#ffcf7a"), (1 - k) * 1.6)
		"blizzard": _storm(f, s, units, sdt, t)
		"inferno":  # she spins, and two burning cuts run out round her as the glaives leave
			var q := _ease(k); var turn := q * 4.6
			_ring(A.x, A.z, 2.3 * q, 2.1 * q, Color("#e8541a"), (1 - k) * 1.2); _glow_ground(A.x, A.z, 2.3 * q, 2.1 * q, Color("#ff7a2a"), (1 - k) * 0.7)
			if k < 0.75:
				for i in 2: fx.bits.cut.add_xf(Transform3D((Basis(Vector3.RIGHT, 0.35) * Basis(Vector3.UP, i * PI - turn) * Basis(Vector3.RIGHT, -PI / 2)).scaled_local(Vector3(1, 1, 1.6) * (0.9 + 1.1 * q) * minf(1.0, (0.75 - k) * 5.0)), Vector3(A.x, A.y, A.z)), Color("#ff6a1f"))
		"lance": pass   # (_step_flying)
		"sunburst": _sun(f, s, k, al, units)
		"field":  # a dome of gold ribs grows over them and fades from the top down; it is open, so the fight shows through it
			var r = _live(units, f.get("id")); var x: float = r.x if r != null else A.x; var z: float = r.z if r != null else A.z
			var q := _ease(minf(1.0, k * 2.2)); var rx: float = s.r * L.SX * q; var rz: float = s.r * L.SZ * q; var out := minf(1.0, (1 - k) * 2.2)
			_ring(x, z, rx, rz, Color("#e0a020"), out, 0.07); _glow_ground(x, z, rx, rz, _c("gold"), out * 0.45)
			var on := func(a: float, up: float) -> Vector3: return Vector3(x + cos(a) * cos(up) * rx * 0.95, 0.1 + sin(up) * 3.4 * q, z + sin(a) * cos(up) * rz * 0.95)
			for i in 10:
				for j in 5:
					var c := clampf(out * 2.2 - j * 0.28, 0.0, 1.0)
					if c > 0.02: _stroke(on.call(i * TAU / 10 + k * 0.5, j * 0.29), on.call(i * TAU / 10 + k * 0.5, (j + 1) * 0.29), 0.085 - 0.008 * j, Color("#ffc93c"), c)
				_stroke(on.call(i * TAU / 10 + k * 0.5, 0.58), on.call((i + 1) * TAU / 10 + k * 0.5, 0.58), 0.06, Color("#ffe08a"), out * 0.9)
		"rebuild":  # his plates and wheels fly in from all round, and he stands there again (entrances.gd `again`)
			var q := minf(1.0, k / 0.30); var size := 1.4; var r = _live(units, f.get("id"))
			if r != null: size = r.size
			if k < 0.42:
				var s0 := minf(1.0, (0.42 - k) * 9.0)
				for i in 14:
					var a := i * 2.399; var far := (1.7 + 0.8 * fmod(i * 0.618, 1.0)) * size * (1.0 - q * q) + 0.25
					var p := Vector3(A.x + cos(a) * far, 0.25 + A.y * 1.7 * fmod(i * 0.377, 1.0) * q + sin(q * PI) * 0.8, A.z + sin(a) * far); var turn := Basis(Vector3(cos(a), 0.4, sin(a)).normalized(), k * 14.0 + i)
					if i % 3 == 0: fx.bits.cog.add_xf(Transform3D(turn.scaled_local(Vector3.ONE * 0.42 * size * s0), p), Color.WHITE)
					else: fx.stones.add_xf(Transform3D(turn.scaled_local(Vector3(0.24, 0.09, 0.3) * size * s0), p), Color("#e8b53a") if i % 3 == 1 else Color("#c9ced6"))
			else:
				if not s.has("up"): s.up = true; fx.flash(A, Color("#fff1b0"), 3.4, 0.25); fx.sparks(A, _c("gold"), 14, 5, 0.5, 0.11, -6, 1)
				var o := (k - 0.42) / 0.58; var R := size * (0.8 + 1.0 * _ease(o))
				_ring(A.x, A.z, R, R * 0.9, Color("#e0a020"), (1 - o) * 1.2); _glow_ground(A.x, A.z, R, R, _c("gold"), (1 - o) * 0.7)
				fx.bits.cog.add_xf(Transform3D(Basis(Vector3.UP, o * 1.6).scaled_local(Vector3(1, 0.3, 1) * R * 1.05 * minf(1.0, (1 - o) * 4.0)), Vector3(A.x, 0.08, A.z)), Color.WHITE)
		"wake":
			var R := (2.6 + 0.3 * minf(5.0, float(f.get("n", 1)))) * _ease(k)
			_ring(A.x, A.z, R, R * 0.9, _c("earth"), (1 - k) * 0.95); _glow_ground(A.x, A.z, R, R * 0.9, Color("#c8f07a"), (1 - k) * 0.4)
			_rubble(A, k, 12 + int(minf(5.0, float(f.get("n", 1)))), 2.6, 0.0)
			var k2 := maxf(0.0, (k - 0.3) / 0.7)
			if k2 > 0: _ring(A.x, A.z, R * 0.7 * _ease(k2), R * 0.63 * _ease(k2), Color("#e0c48c"), (1 - k2) * 0.7)
		"tremor":
			var R := maxf(2.0, s.r)
			_ring(A.x, A.z, R * L.SX * 1.15 * _ease(k), R * L.SZ * _ease(k), Color("#fff1a0"), (1 - k) * 0.95); _glow_ground(A.x, A.z, R * L.SX * _ease(k), R * L.SZ * _ease(k), Color("#a88a5a"), (1 - k) * 0.5)
			_rubble(A, k, 18, 3.4, 1.6)
			var k2 := maxf(0.0, (k - 0.22) / 0.78)
			if k2 > 0: _ring(A.x, A.z, R * L.SX * 0.8 * _ease(k2), R * L.SZ * 0.75 * _ease(k2), _c("earth"), (1 - k2) * 0.8)

# ---------- the heroes' ----------
const SMOKE := Color("#3a3050")

# a stroke that shows on pale ground too: a body of its colour with light in it
func _stroke(a: Vector3, b: Vector3, thick: float, c: Color, al: float) -> void:
	if al <= 0.01: return
	fx._beam(a, b, thick, Color(c, minf(1.0, al)), fx.streaks); _beam(a, b, thick * 2.0, c, al * 0.3)

# the unit an event raised again gets up, though it never left the lane (entrances.gd)
func _again(units, f: Dictionary, how: String) -> void:
	var r = _live(units, f.get("on"))
	if r != null and units.entrances != null and r.boss == null: units.entrances.again(r, how)

# leaves fly from the hero (from) to unit r and wind up round it, from `wide` of its width to `end` of it
func _leaves(from: Vector3, r, units, k: float, n: int, wide: float, end: float) -> void:
	var top: float = units.top_of(r); var eye: Basis = fx._eye()
	for i in n:
		var q := k * 1.3 - i * 0.3 / n
		if q <= 0.0 or q >= 1.0: continue
		var on := minf(1.0, q / 0.35); var up := clampf((q - 0.25) / 0.75, 0.0, 1.0)
		var a := i * 2.399 + q * 6.0; var w: float = (0.45 + lerpf(wide, end, up) * 0.75) * r.size
		var p := from.lerp(Vector3(r.x + cos(a) * w, 0.25 + top * 0.95 * up * (0.6 + 0.4 * fmod(i * 0.618, 1.0)), r.z + sin(a) * w), _ease(on)) + Vector3(0, sin(on * PI) * 1.1, 0) + eye.z * 0.6
		fx.bits.leaf.add_xf(Transform3D((eye * Basis(Vector3.BACK, a * 1.3) * Basis(Vector3.RIGHT, 0.7 * sin(q * 11.0 + i))).scaled_local(Vector3.ONE * (0.62 + 0.2 * fmod(i * 0.377, 1.0)) * minf(1.0, (1.0 - q) * 5.0)), p), Color("#7cc832") if i % 3 else Color("#c9a24a"))
	_ring(r.x, r.z, r.size * 1.15, r.size * 1.05, Color("#4f9a28"), sin(PI * minf(1.0, k * 1.1)))
	if k > 0.45: _glow(Vector3(r.x, top * 0.5, r.z) + eye.z * r.size, 2.2 * r.size, Color("#b8f06a"), (1 - k) * 0.9)

# Too angry to die: he glows red, steam shoots off his shoulders and the ground under him pulses. age: seconds since it began
func _rage(r, units, age: float, al: float, sdt: float, t: float) -> void:
	var top: float = units.top_of(r); var size: float = r.size; var eye: Basis = fx._eye(); var p := Vector3(r.x, top * 0.55, r.z)
	var beat := 0.5 + 0.5 * sin(t * (4.0 if fx.calm else 11.0)); var on := minf(1.0, age * 6.0) * al
	if age < 0.22: fx.pops.add_xf(Transform3D(eye.scaled_local(Vector3.ONE * size * (1.5 + 5.0 * age)), p + eye.z * -0.6), Color("#e0261a"))
	_glow(p + eye.z * 0.8 * size, size * (2.5 + 0.3 * beat), Color("#ff2a1a"), on * (0.42 + 0.16 * beat)); _glow_ground(r.x, r.z, size * 1.9, size * 1.8, Color("#ff2a1a"), on * 0.75)
	for i in 2:
		var q := fmod(age * 1.5 + i * 0.5, 1.0); _ring(r.x, r.z, size * (0.9 + 1.0 * q), size * (0.85 + 0.9 * q), Color("#d81f14"), on * (1 - q), 0.07)
	for i in 6:      # and tongues of red run up him
		var q := fmod(age * (0.9 if fx.calm else 1.7) + i * 0.618, 1.0); var b: Vector3 = Vector3(r.x, 0.2 + top * 1.05 * q, r.z) + eye.x * ((i % 3) - 1.0 + 0.3 * sin(i * 2.0)) * 0.75 * size + eye.z * 2.0 * size
		fx._beam(b, b + Vector3(0, 0.8 * size * sin(PI * q), 0), 0.15, Color("#f0200f" if i % 2 else "#ff7a3a", 0.95 * on), fx.streaks)
	if sdt <= 0: return
	for w in [-1.0, 1.0]:
		if randf() < sdt * (8 if fx.calm else 17): _puff(Vector3(r.x + w * 0.45 * size, top * 0.85, r.z) + eye.z * 0.3, Vector3(w * (1.4 + randf()), 1.3 + randf() * 0.8, 0), 0.6, 0.22 * size, 0.6 * size, Color("#f6e7e0"), 0.75)
	if randf() < sdt * 16: _emit(_on(r, top * 0.55, size, eye.z, 0.2, 1.5), Vector3(0, 2.0, 0), 0.5, 0.3 * size, 0.05, Color("#ff4a2a"), 0.95, 0, 0.5)

# Blizzard: wind runs round in the storm and carries flakes, more of it at the edge than over the fight; whom Deep freeze holds stands in crystals
func _storm(f: Dictionary, s: Dictionary, units, sdt: float, t: float) -> void:
	var A: Vector3 = s.a; var age: float = s.t0 - float(f.t); var on := minf(1.0, age * 4.0) * minf(1.0, float(f.t) * 2.0)
	var W := maxf(1.0, s.r) * (L.SX + L.SZ) * 0.5 * _ease(minf(1.0, age * 2.5)); var spin := age * (1.6 if fx.calm else 3.4); var eye: Basis = fx._eye()
	_ring(A.x, A.z, W * 1.02, W * 0.96, Color("#3f9fd8"), on * 0.95, 0.07); _ring(A.x, A.z, W * 0.8, W * 0.75, Color("#e6f8ff"), on * 0.6, 0.065)
	for i in 9:      # threads of wind
		var a := i * 2.399 - spin * (1.0 + 0.25 * (i % 3)); var R := W * (0.98 - 0.13 * (i % 3)); var y := 0.35 + 0.42 * (i % 5); var last := Vector3.ZERO
		for j in 5:
			var b := a - j * 0.2; var p := Vector3(A.x + cos(b) * R, y + 0.05 * j, A.z + sin(b) * R * 0.94) + eye.z * 0.8
			if j > 0: _stroke(last, p, 0.15 - 0.025 * j, Color("#4aa9e4") if i % 2 else Color("#f2fbff"), on * (0.9 - 0.15 * j))
			last = p
	for i in 9:      # flakes, blown round and down
		var q := fmod(age * (0.45 + 0.04 * (i % 4)) + i * 0.618, 1.0); var a := i * 2.399 - spin * 0.8; var R := W * (0.55 + 0.45 * fmod(i * 0.377, 1.0))
		fx.bits.flake.add_xf(Transform3D((eye * Basis(Vector3.BACK, spin + i)).scaled_local(Vector3.ONE * (0.42 + 0.14 * fmod(i * 0.733, 1.0)) * on * minf(1.0, minf(q, 1.0 - q) * 6.0 + 0.01)), Vector3(A.x + cos(a) * R, 3.0 * (1.0 - q) + 0.2, A.z + sin(a) * R * 0.94)), Color("#6cc3f2"))
	if sdt > 0 and randf() < sdt * 9:
		var a := randf() * TAU
		_puff(Vector3(A.x + cos(a) * W * 0.8, 0.3, A.z + sin(a) * W * 0.75), Vector3(sin(a) * 2.2, 0.3, -cos(a) * 2.0), 0.9, 0.5, 1.1, Color("#eaf7ff"), 0.6)
	for id in f.get("ids", []):
		var r = _live(units, id)
		if r == null or r.u.frozenT <= 0: continue
		var up: float = _ease(minf(1.0, age * 5.0)) * minf(1.0, r.u.frozenT * 6.0)
		for i in 5:      # leaning out from its feet, on the camera's side
			var a := lerpf(-0.35, PI + 0.35, i / 4.0); var at: Vector3 = Vector3(cos(a), 0, sin(a)) * 0.62 * r.size
			fx.bits.ice.add_xf(Transform3D((Basis(Vector3(at.z, 0, -at.x).normalized(), 0.38) * Basis(Vector3.UP, i * 1.7)).scaled_local(Vector3.ONE * r.size * (0.85 + 0.35 * (i % 2)) * up), Vector3(r.x + at.x, 0.0, r.z + at.z)), Color("#7fd0f7"))

# Sunburst: a sun opens over her; its rays strike the enemies and rest softly on the allies it heals
func _sun(f: Dictionary, s: Dictionary, k: float, al: float, units) -> void:
	var me = _live(units, f.get("id")); var A: Vector3 = s.a; var eye: Basis = fx._eye()
	if me != null: A = Vector3(me.x, units.top_of(me) * 0.8, me.z)
	var near: Vector3 = eye.z * 1.8; var sun: Vector3 = A + Vector3(0, 1.5, 0) + near;      # (near: over the crowd and her own wings)
	var big := _ease(minf(1.0, k * 4.0)) * minf(1.0, (1 - k) * 3.5)
	fx.stars.add_xf(Transform3D((eye * Basis(Vector3.BACK, k * 1.6)).scaled_local(Vector3.ONE * 3.4 * big), sun), Color("#ffb928")); _glow(sun, 3.4 * big, Color("#ffe08a"), 0.7)
	for id in f.get("ids", []):
		var r = _live(units, id)
		if r == null: continue
		var to := Vector3(r.x, units.top_of(r) * 0.55, r.z) + near; var q := clampf(k / 0.22, 0.0, 1.0); var out := minf(1.0, maxf(0.0, 0.8 - k) * 3.0)
		_stroke(sun, sun.lerp(to, q), 0.16 * out, Color("#ffc21f"), out); _beam(sun, sun.lerp(to, q), 0.05, Color.WHITE, out)
		if q >= 1.0: fx.stars.add_xf(Transform3D((eye * Basis(Vector3.BACK, -k * 3.0)).scaled_local(Vector3.ONE * 1.9 * out), to), Color("#ffd24a")); _ring(r.x, r.z, 0.5 + 0.9 * k, 0.45 + 0.85 * k, Color("#e0a020"), out)
	for id in f.get("heals", []):
		var r = _live(units, id)
		if r == null: continue
		var top: float = units.top_of(r)
		_ring(r.x, r.z, r.size * (0.8 + 0.5 * k), r.size * (0.75 + 0.45 * k), Color("#58b84a"), (1 - k) * 1.1); _glow(Vector3(r.x, top * 0.5, r.z) + eye.z * 0.6, 1.8 * r.size, _c("heal"), sin(PI * k) * 0.6)
		for i in 4:      # short strokes rise round whoever is healed, as in `renew`
			var q := clampf(k * 1.4 - (i * 3 % 4) * 0.1, 0.0, 1.0); var p: Vector3 = Vector3(r.x, 0.2 + top * q, r.z) + eye.x * (i - 1.5) * 0.5 * r.size + near
			if q > 0.0 and q < 1.0: fx._beam(p, p + Vector3(0, 0.6 * sin(PI * q), 0), 0.12, Color("#4fc63a", 0.95), fx.streaks)

# Sun lance: the lance on its way, and the shaft of light it leaves for a moment
const LANCE := 3.6
const LINGER := 0.22
func _lance_flies(sh: Dictionary, k: float) -> void:
	var eye: Basis = fx._eye(); var near: Vector3 = eye.z * 2.4      # over the heads, and over her own wings
	var a: Vector3 = sh.from + near; var b: Vector3 = sh.to + near; var d := (b - a).normalized(); var p := a.lerp(b, minf(1.0, k))
	if k < 1.0:
		fx.bits.lance.add_xf(fx.Big.pose(p + d * LANCE * 0.3, d, LANCE), Color.WHITE); _glow(p, 2.0, Color("#ffe08a"), 0.8); _stroke(a, p, 0.16, Color("#ffc93c"), 0.95); _beam(a, p, 0.55, Color("#ffd24a"), 0.4)
		return
	var o: float = (sh.t - sh.dur) / LINGER
	_stroke(a, b, 0.34 * (1 - o), Color("#ffc21f"), 1 - o * 0.6); _beam(a, b, 0.14 * (1 - o), Color.WHITE, 1 - o); _beam(a, b, 0.9 * (1 - o), Color("#ffe08a"), (1 - o) * 0.4)
	fx.stars.add_xf(Transform3D((eye * Basis(Vector3.BACK, o)).scaled_local(Vector3.ONE * (2.3 + 1.0 * _ease(o)) * minf(1.0, (1 - o) * 3.0)), b), Color("#ffb928"))
	_ring(sh.to.x, sh.to.z, 0.6 + 1.1 * _ease(o), 0.55 + 1.0 * _ease(o), Color("#e0a020"), (1 - o) * 1.2)

# what a unit throws about as it bursts in two. One that explodes as well (Volatile) has its flash and smoke already
func _pop(f: Dictionary, s: Dictionary) -> void:
	var many := 0; var blast := false
	for e in _st:
		if e[0].a == "split": many += 1
		elif e[0].a == "cinder" and e[0].get("id") == f.id: blast = true
	var less := minf(1.0, float(POPS) / many)
	var at: Vector3 = s.a + fx._eye().z * 1.5
	fx.sparks(at, s.col, ceili(9 * less), 3.0 + s.r, 0.4, 0.10, -7.0, 1.0)
	if blast: return
	if not fx.calm and many <= POPS: fx.flash(at, s.col.lightened(0.2), s.r * 1.1, 0.12)
	fx.puffs(at, s.col.lightened(0.72), ceili(4 * less * (0.5 if fx.calm else 1.0)), 0.34 * s.r, 0.45, 0.45 * s.r, 0.5, 0.8)

# Chain hook: the hook flies out with the chain swinging behind it, bites, and the chain is hauled in with whoever is on it
func _chain(f: Dictionary, s: Dictionary, units, sdt: float) -> void:
	var air := float(f.get("air", 0.2)); var age: float = s.t0 - float(f.t)
	var me = _live(units, f.get("id")); var it = _live(units, f.get("to"))
	if me == null or s.has("off"): return
	var bit := age >= air
	if bit and not s.has("bit"):
		s.bit = true
		if it != null and it.u.dragOn: fx.sparks(Vector3(it.x, units.top_of(it) * 0.5, it.z), Color("#fff1c8"), 10, 5, 0.3, 0.1, -8, 0.8); fx.flash(Vector3(it.x, units.top_of(it) * 0.5, it.z), Color("#f4f7fa"), 1.6, 0.14)
	if bit and (it == null or not it.u.dragOn): s.off = true; return   # it stands before him, or it fell: the chain is let go
	var to: Vector3 = Vector3(it.x, units.top_of(it) * 0.5, it.z) if it != null else s.b
	var from := Vector3(me.x, units.top_of(me) * 0.85, me.z)   # over his shoulder, so his own line doesn't hide it
	var way := to - from
	from += Vector3(way.x, 0, way.z).normalized() * 0.45 * me.size
	var out := clampf(age / air, 0.0, 1.0)
	var tip := from.lerp(to, out); tip.y += sin(out * PI) * 1.0
	var d := tip - from; var ln := d.length()
	if ln < 0.3: return
	var dir := d / ln
	var side := dir.cross(Vector3.UP).normalized()
	var slack := (1.0 - out) * 0.35 + (0.0 if bit else 0.12)
	var n := maxi(1, int(ln / 0.46))
	for i in n:
		# from the hook's end back to his hand, so the links run through his hands and not through whoever is on the hook
		var at := tip - dir * (0.4 + i * 0.46)
		if (at - from).dot(dir) < 0.0: break
		var q := (at - from).length() / ln
		at += side * sin(q * 9.0 + age * 30.0) * slack * sin(q * PI) + Vector3(0, (0.55 if bit else 0.9) * sin(q * PI) * minf(1.0, ln / 5.0), 0)   # and it runs over the heads between them
		fx.links.add_xf(Transform3D(Basis(Quaternion(Vector3.UP, dir)) * Basis(Vector3.UP, PI / 2 * (i % 2)) * Basis.from_scale(Vector3(0.68, 0.68, 0.68)), at), Color("#c3ccd4"))
	fx.hooks.add_xf(Transform3D(Basis(Quaternion(Vector3.UP, dir)).scaled_local(Vector3.ONE * 1.15), tip), Color("#c3ccd4"))
	if bit and sdt > 0: _puff(Vector3(to.x + (randf() - 0.5) * 0.4, 0.15, to.z + (randf() - 0.5) * 0.5), Vector3(0, 0.6, 0), 0.6, 0.35, 0.95, _c("dust"), 0.7)

# the flying parts of harpoon, breach and snipe
func _step_flying(sdt: float) -> void:
	var keep := []
	for sh in _flying:
		sh.t += sdt
		var k: float = sh.t / sh.dur
		var a: Vector3 = sh.from; var b: Vector3 = sh.to
		if sh.kind == "hammer":      # back to her hand, wherever she has gone since
			if sh.r.dying >= 0: continue
			b = sh.units.hand(sh.r)
		if sh.kind == "lance":      # after whoever it was meant for
			if sh.r != null and sh.r.dying < 0 and k < 1.0: sh.to = Vector3(sh.r.x, b.y, sh.r.z); b = sh.to
			if k >= 1.0 and not sh.has("hit"):
				sh.hit = true
				fx.flash(b, Color("#fff1b0"), 3.4, 0.22); fx.sparks(b, Color("#ffd24a"), 18, 7, 0.5, 0.13, -8, 1.2); fx.heard.emit("lance_hit", b)
			if sh.t < sh.dur + LINGER: keep.append(sh); _lance_flies(sh, k)
			continue
		if k >= 1.0:
			match sh.kind:
				"hammer": sh.units.arm(sh.r, true)
				"harpoon":
					fx.flash(b, Color.WHITE, 2.0, 0.12); fx.sparks(b, Color("#f4e2c0"), 10, 5, 0.3, 0.09, -10, 0.6)
				"breach":
					fx.flash(b, Color("#fff0c0"), 2.8, 0.25); fx.sparks(b, Color("#bdb09a"), 14, 6, 0.7, 0.14, -14, 1.4); fx.sparks(b, Color("#ffe6a0"), 8, 5, 0.3, 0.08, -6, 1)
					fx.puffs(Vector3(b.x, maxf(0.3, b.y - 1), b.z), Color("#b9ad98"), 8, 0.9, 1.0, 1.0, 0.8, 0.55)
				"snipe":
					fx.flash(b, Color("#ffe0c0"), 1.3, 0.12); fx.sparks(b, Color("#fff1c8"), 6, 3, 0.25, 0.07)
			continue
		keep.append(sh)
		if k < 0: continue
		match sh.kind:
			"hammer": hammer_flies(a.lerp(b, k) + Vector3(0, sin(k * PI) * 1.2, 0), a - b, 1.0 - k, sh.r, sh.units)
			"harpoon":
				var h := a.lerp(b, k)
				var dir := (b - a).normalized()
				_beam(a, h - Vector3(0, 0.05, 0), 0.035, Color("#d9c49a"), 0.95)
				_beam(h - dir * 0.9, h, 0.11, Color("#5a3b25"), 1.0)
				_beam(h - dir * 0.9, h, 0.3, Color("#fff1d0"), 0.45)
				_glow(h, 0.5, Color.WHITE, 0.8)
			"breach":
				var p := a.lerp(b, k); p.y += sin(k * PI) * float(sh.arc)
				_glow(p, 0.9, Color("#ffe6a0"), 0.9); _glow(p, 0.4, Color.WHITE, 1.0)
				if sdt > 0: _emit(p, Vector3((randf() - 0.5) * 0.4, (randf() - 0.2) * 0.4, (randf() - 0.5) * 0.4), 0.4, 0.28, 0.04, Color("#fff2c4") if randf() < 0.5 else Color("#ffd27a"), 0.85, 0, 1)
			"snipe":
				var h := a.lerp(b, k); var t0 := a.lerp(b, maxf(0.0, k - 0.45))
				_beam(t0, h, 0.07, Color("#fff0d0"), 0.9)
	_flying = keep

# Hammer throw: a hero's hammer turning over as it flies (battle_fx.gd has its way out, _step_flying its way back), and where it lands
const HAMMER := 1.7
const BOLT := Color("#8a74ff")
func hammer_flies(p: Vector3, dir: Vector3, t: float, r, units) -> void:
	var y := Basis(Vector3.UP, atan2(dir.x, dir.z)) * Basis(Vector3.RIGHT, t * (9.0 if fx.calm else 20.0))
	if units.Weapon.has(r, "hammer"): units.weapons.put(r, "hammer", p, y)      # her own
	else: fx.hammers.add_xf(Transform3D((y * Basis(Vector3.UP, PI / 2)).scaled_local(Vector3.ONE * HAMMER), p), units.team_col(units.whose(r.u)))      # (a unit without one of that name)
	_glow(p, 1.1, BOLT, 0.6)

func hammer_lands(at: Vector3, r, units) -> void:
	fx.flash(at, Color("#efe6ff"), 3.0, 0.2); fx.sparks(at, Color("#e6f3ff"), 16, 7, 0.45, 0.12, -9, 1); fx.puffs(Vector3(at.x, 0.2, at.z), _c("dust"), 6, 0.7, 0.7, 0.9, 0.5, 0.6)
	if at.y < 2.0: fx.scars.thunder(at.x, at.z)
	fx.heard.emit("bolt", at)
	_flying.append({"kind": "hammer", "from": at, "to": at, "r": r, "units": units, "t": 0.0, "dur": 0.55})

# somewhere on the side of unit r's body that faces the camera, from lo to hi of its middle's height
func _on(r, mid: float, size: float, near: Vector3, lo: float, hi: float) -> Vector3:
	return Vector3(r.x + (randf() - 0.5) * 0.9 * size, mid * randf_range(lo, hi), r.z) + near * size

# Starlight, Aether's bonus: stars circle the unit, one more and a little larger with every third of the most it can give
func _shines(r, u, top: float, size: float, t: float, ph: float) -> void:
	var much := clampf((u.star - 1) / (2 * Sim.C("starMax")), 0.0, 1.0)
	var n := 1 + mini(2, int(much * 3)); var R := 0.85 * size; var s := (0.34 + 0.22 * much) * size
	for i in n:
		var a := t * (0.8 if fx.calm else 2.2) + float(i) / n * TAU + ph
		var p := Vector3(r.x + cos(a) * R, top * 0.62 + sin(a * 2.0 + ph) * 0.18, r.z + sin(a) * R * 0.8)
		fx.stars.add_xf(Transform3D((fx._eye() * Basis(Vector3.BACK, a * 0.5)).scaled_local(Vector3.ONE * s), p), STAR); _glow(p, s * 1.7, STAR, 0.45)

# ---------- status markers: what abilities left on each unit, every frame ----------
func marks(st: Dictionary, units, sdt: float, t: float) -> void:
	var cam: Camera3D = units.get_viewport().get_camera_3d()
	sea.look(st)
	for r in units.recs.values():
		if r.dying >= 0: continue
		var u = r.u
		var top: float = units.top_of(r)
		var mid := top * 0.55
		var size: float = r.size
		var ph := float(r.id % 97) * 0.37
		var p := Vector3(r.x, mid, r.z)
		var near := (cam.global_position - p).normalized() * 1.4 if cam and (u.burnT > 0 or u.dotT > 0) else Vector3.ZERO
		var rr: float = ({"brute": 0.95, "siege": 1.05}.get(r.type, 0.75) as float) * size
		if u.dugT > 0:  # Tunnel: no body, only the earth moving over it (battle_units.gd hides the unit)
			_glow_ground(r.x, r.z, 1.1, 0.9, Color("#7a5a38"), 0.8)
			if sdt > 0 and randf() < sdt * 26: _puff(Vector3(r.x + (randf() - 0.5) * 0.7, 0.15, r.z + (randf() - 0.5) * 0.7), Vector3(0, 0.5, 0), 0.6, 0.3, 0.6, Color("#8a6b45"), 0.75)
			continue
		if u.melt:
			_glow(p, size * 2.1, Color("#ff6a1f"), 0.5 * (0.85 + 0.15 * sin(t * 15 + ph)))
			if sdt > 0 and randf() < sdt * 8: _puff(Vector3(r.x + (randf() - 0.5) * 0.6, top * 0.8, r.z), Vector3(0, 1.4, 0), 0.8, 0.2, 0.7, Color("#cfc8bd"), 0.4)
		sea.state(r, u, top, size, sdt, t, units)
		if u.star > 1: _shines(r, u, top, size, t, ph)
		if u.lockN > 0: _glow(Vector3(r.x, top * 0.8, r.z), size * (0.3 + 0.05 * u.lockN), Color("#8fe0e4"), 0.25 + 0.06 * u.lockN)
		var g := clampf(u.growth / 1.5, 0, 1)
		if g > 0.05: _glow(p, size * (1.9 + 0.7 * g), Color("#ff3b2a"), (0.18 + 0.32 * g) * (0.85 + 0.15 * sin(t * 6 + ph)))
		if u.howlT > 0: _glow(p, size * 2.3, Color("#6fc0ff"), 0.45 * minf(1.0, u.howlT * 4) * (0.85 + 0.15 * sin(t * 8 + ph)))
		if u.consT > 0:
			var a := minf(1.0, u.consT * 4)
			_glow(p, size * 2.0, _c("gold"), 0.22 * a); _ring(r.x, r.z, rr * 1.05, rr * 1.05, _c("gold"), 0.6 * a)
		if u.slowT > 0 and not (u.frozenT > 0):
			var a := minf(1.0, u.slowT * 4)
			_glow_ground(r.x, r.z, rr * 1.2, rr * 1.2, Color("#bfe6ff"), 0.55 * a); _glow(Vector3(r.x, mid * 0.7, r.z), size * 1.8, _c("frost"), 0.3 * a)
		if u.traits is Dictionary and u.traits.get("harvest") and st.has("sides"):
			var b = Sim.byUid(st.sides[u.owner], u.src) if u.owner < st.sides.size() and u.src else null
			var hv := float(b.harvest) if b != null else 0.0
			if hv > 0: _glow(p, size * 2, _c("shadow"), minf(0.5, 0.1 + hv * 0.02))
		if u.bristleT > 0:
			var a := minf(1.0, u.bristleT * 4)
			_glow(p, size * 1.9, Color("#dfe8f0"), 0.22 * a)
			for i in 3:
				var q := fmod(t * 2.2 + i / 3.0 + ph * 0.1, 1.0); var tw := sin(q * PI)
				_glow(Vector3(r.x + sin(ph + i * 2.1) * 0.45 * size, mid + (cos(ph * 1.7 + i * 2.6) * 0.45 + 0.15) * size, r.z + cos(ph + i * 2.1) * 0.45 * size), 0.5 * tw * size, Color.WHITE, a * tw)
		if u.ramp > 0 and u.traits is Dictionary and u.traits.get("ramp"):
			var n := mini(10, int(u.ramp)); var R := 0.75 * size
			for i in n:
				var a := t * 3.2 + float(i) / n * TAU + ph
				_glow(Vector3(r.x + cos(a) * R, mid + sin(t * 5 + i * 1.7) * 0.3 * size, r.z + sin(a) * R), 0.32 + 0.03 * n, _c("storm"), 0.95)
		if u.burnT > 0:   # its glow and flames are on the camera's side of the body, or the body hides them
			var a := minf(1.0, u.burnT * 4); var fl := 0.85 + 0.15 * sin(t * 17 + ph)
			_glow(Vector3(r.x, mid * 0.8, r.z) + near * size, size * 1.7, Color("#ff7a2a"), 0.42 * a * fl)
			if sdt > 0 and randf() < sdt * 18: _emit(_on(r, mid, size, near, 0.35, 1.25), Vector3(0, 1.7, 0), 0.5, 0.46 * size, 0.05, Color("#ff8a2e") if randf() < 0.6 else Color("#ffd05a"), 0.95 * a, 0, 0.5)
		if u.dotT > 0:   # bleeding or poisoned: it drips
			var col := Color("#8fe03a") if u.dotBy != null and u.dotBy.traits is Dictionary and u.dotBy.traits.get("poison") else Color("#e0263a")
			_glow(Vector3(r.x, mid * 0.8, r.z) + near * size, size * 1.4, col, 0.3 * minf(1.0, u.dotT * 4))
			if sdt > 0 and randf() < sdt * 12: _puff(_on(r, mid, size, near, 0.7, 1.4), Vector3(0, -2.4, 0), 0.6, 0.26 * size, 0.12, col, 0.95)
		if u.vulnT > 0: _glow(p, 0.95 * size, Color("#9fe4ff"), 0.5 * minf(1.0, u.vulnT * 4))
		if u.stunT > 0:
			for i in 3:
				var a := t * (2.0 if fx.calm else 5.0) + i / 3.0 * TAU
				_glow(Vector3(r.x + cos(a) * 0.5 * size, top + 0.15 + sin(a * 2) * 0.05, r.z + sin(a) * 0.35 * size), 0.42, Color("#fff1a0"), 1.0)
		# head markers side by side: challenged, marked, weakened, blinded
		var heads := []
		if u.tauntT > 0: heads.append([Color("#9FD8F5"), u.tauntT])
		if u.markT > 0: heads.append([Color("#ffb04a"), u.markT])
		if u.weakT > 0: heads.append([Color("#b07cff"), u.weakT])
		if u.blindT > 0: heads.append([Color("#8d8a9c"), u.blindT])
		if u.depth > 0: heads.append([Color("#2f9fd8"), u.depth])   # Crushing Depths, for good
		if heads.size():
			var y := top + (0.95 if u.stunT > 0 else 0.75) + sin(t * 3 + ph) * 0.05
			for i in heads.size():
				var hp := Vector3(r.x + (i - (heads.size() - 1) / 2.0) * 0.5, y, r.z)
				var a := minf(1.0, float(heads[i][1]) * 5)
				_glow(hp, 0.9, heads[i][0], 0.8 * a); _glow(hp, 0.35, Color.WHITE, 0.9 * a)
