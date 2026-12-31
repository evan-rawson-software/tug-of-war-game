# Checks the Blender unit models the battles draw, read straight from the GLB files (battle_units.gd draws them): every unit and
# summon has a model, full and light; each one reads, is rigidly bound, has its four actions, stands on the ground facing +Z, and
# its light copy moves exactly like the full one and has kept what the unit holds whole (shafts, strings, blades, guards); and the attack clip's hit frame lands on the tick the battle deals the damage, for
# every unit at its own attack speed. The seven Classic units whose abilities have a body move have a fifth clip, 'ability', short,
# with finite poses and no foot through the ground. The same checks run on every Warband model in assets/units/v2/ (the second art
# set; see docs/art-sets.md), with its meta json, its optional fifth action (ability) and its own hit frame.
# Ink Legend (docs/ink-legend.md): every unit has its full and its light model there too, with moves of its own (docs/unit-moves.md):
# blows inside their clips, loops that close, feet that keep up; a body, and what each element grows on it at each level; a look is one mesh for all who wear it; and each thing a look
# shows (element, level, finish, rarity, side) changes something in it.
# Arguments: -- list     prints a line for each model
# TOW_UNITS_DIR in the environment: check another copy of assets/units (a scratch tree, while models are being made)
extends "res://godot/tests/test.gd"

const BU := preload("res://godot/battle/battle_units.gd")
const Ink := preload("res://godot/ink/ink.gd")
const BM := preload("res://godot/battle_ui/building_models.gd")
const Heroes := preload("res://godot/battle/tools/hero_defs.gd")
const FPS := 24.0
const ACTIONS := ["idle", "walk", "attack", "die"]
# the bones of what a unit holds or carries, by how their names begin; and the units whose many parts need a bigger light copy
const HELD := ["weapon", "cleaver", "sword", "lance", "hammer", "axe", "pike", "staff", "club", "blade", "spear", "dagger", "bow", "str", "arrow", "gun", "censer", "shield", "hand", "g_hand", "l_hand", "pole"]
const HEAVY := ["bone_colossus", "bonehurler", "dawn_cannon", "doomflinger", "earthshaker", "furnace_golem", "greater_demon", "ironhide", "stone_titan"]
# the units with an ability move (the 'ability' clip, played when the battle signals the ability) and how long each may run
const ABILITY := {"pikeman": 0.6, "winterguard_knight": 0.7, "paladin": 0.9, "frost_wolf": 0.9, "ironhide": 0.5, "wyvern_rider": 0.7, "dawn_cannon": 0.7}

# the last boss, one of him and seen big, has more triangles and a finer texture in his light copy than a unit of a crowd, and
# a sixth action, 'emerge': he comes out of his gate (godot/battle/warlord.gd)
const BOSS := "the_ashen_warlord"
const BOSS_LIGHT := [12000, 2400 * 1024]
# the Sleeping Giant, one of him and as long as the lane is wide, may have as many; and he has clips for his sleep in place of an ability (_giant)
const GIANT := "sleeping_giant"

var dir := "res://assets/units"
var units := {}   # slug -> its numbers in game_data.json
var bu: Node3D    # the drawing code, for its attack timing

static func _files(d: String) -> Array:
	return Array(DirAccess.get_files_at(d)).filter(func(f): return f.ends_with(".glb")).map(func(f): return f.trim_suffix(".glb")) if DirAccess.dir_exists_absolute(d) else []

func run() -> bool:
	if OS.get_environment("TOW_UNITS_DIR") != "": dir = OS.get_environment("TOW_UNITS_DIR")
	bu = BU.new()
	# every unit name in the data maps to a model
	var index: Array = JSON.parse_string(FileAccess.get_file_as_string(dir + "/index.json")).map(func(e): return e.slug)
	# units made only in Warband (the Beastkin, the Automata and the commanders' own)
	var only_v2 := {}
	for e in JSON.parse_string(FileAccess.get_file_as_string(dir + "/v2/index.json")): only_v2[e.slug] = true
	for u in (GD.BUILDINGS + GD.COMMANDER_BUILDINGS).filter(func(b): return b.get("unit") != null and not b.unit.has("look")).map(func(b): return b.unit) + GD.SUMMONS.values():
		var s: String = u.name.to_lower().replace(" ", "_")
		if BU.MODEL.has(s):   # drawn with another unit's model
			ok((BU.MODEL[s] in index or only_v2.has(BU.MODEL[s])) and bu.slug_of(u) == s, u.name + " borrows a model that isn't there")
			continue
		units[s] = u
		if s == GIANT: continue      # made for Ink Legend only, like the heroes
		if only_v2.has(s):
			ok(FileAccess.file_exists(dir + "/v2/lod/%s.glb" % s), u.name + " has no Warband model, and no Classic one to fall back on")
			continue
		ok(s in index, "%s has no model in assets/units/index.json (%s)" % [u.name, s])
		ok(FileAccess.file_exists(dir + "/%s.glb" % s), u.name + " has no full model")
		ok(FileAccess.file_exists(dir + "/lod/%s.glb" % s), u.name + " has no light model")
		ok(BU.HIT.has(s), u.name + " has no hit frame in battle_units.gd HIT")
		ok(bu.slug_of(u) == s, "%s is drawn as %s, not with its own model" % [u.name, bu.slug_of(u)])
	for b in GD.BUILDINGS + GD.UNIQUE_BUILDINGS + GD.COMMANDER_BUILDINGS:   # with its own model, or the one it borrows (lent.gd)
		if b.get("unit") == null or not b.unit.has("look"): continue
		var s: String = bu.slug_of(b.unit); var own: String = b.unit.name.to_lower().replace(" ", "_")
		if s == own or Ink.has_unit(own): units[own] = b.unit
		if s != own: ok(s in index or only_v2.has(s), b.unit.name + " borrows a model that isn't there")
	for b in Heroes.all() + Heroes.drafts().filter(func(b): return b.get("unit") != null): if Ink.has_unit(Heroes.slug(b)): units[Heroes.slug(b)] = b.unit
	_champions()
	for s in BU.HIT: ok(s in index or only_v2.has(s), "hit frame for an unknown model " + s)
	for s in index:
		if not units.has(s): print("note: model ", s, " is not used by any unit")
	for s in index:
		if units.has(s): _classic(s)

	# ---------- Warband (assets/units/v2/): every model already there ----------
	# A unit with no Warband light copy is fine (the game draws its Classic model). What is there must read and pass every check above.
	var v2 := {}
	for s in _files(dir + "/v2") + _files(dir + "/v2/lod"): v2[s] = true
	var ready := 0
	for s in v2:
		if not units.has(s): print("note: Warband model ", s, " is not a unit of the Classic set (the game will not load it)")
		elif _warband(s): ready += 1
	print("Warband models: %d of %d units ready (the rest draw their Classic model)" % [ready, units.size()])
	bu.free()
	if dir == "res://assets/units": _ink()
	return true

# a champion (the Champion's Dais) is its unit's own model made bigger: clearly so, on the ground, and its blow on the same frame
func _champions(art := "warband") -> void:
	GD.ensure()
	bu.art_set = art
	for name in ["Pikeman", "Grunt", "Thunder Rider", "Frostwing", "Ironhide", "Dawn Cannon"]:
		var b: Dictionary = GD.BUILDINGS.filter(func(x): return x.get("unit") != null and x.unit.name == name)[0]
		var k: BU.Kind = bu.kind(bu.slug_of(b.unit))
		var by := BU.grown(k)
		ok(by >= 1.25 and by <= BU.CHAMPION, "%s as a champion is %.2f times as big" % [name, by])
		ok(by * k.crown * k.scale <= maxf(BU.TALL, 1.25 * k.crown * k.scale) + 0.01, name + " is too tall as a champion")

# reads one file; says what is wrong with it if it can't
func _read(who: String, path: String) -> Model:
	var m := Model.new()
	m.read(path)
	ok(m.err == "", "%s does not read: %s" % [who, m.err])
	return m if m.err == "" else null

func _list(who: String, F: Model, L: Model, hit: int) -> void:
	if not "list" in args: return
	var m := L if L else F
	print("%-28s triangles %5d full %4d light, top %.2f m, hit %d/%d, ability %.2f s, shot from %s" % [who, F.tris if F else 0, L.tris if L else 0, m.top, hit, m.clips.attack.n - 1,
		m.clips.ability.dur if m.clips.has("ability") else 0.0, m.launch])

func _classic(slug: String) -> void:
	var F := _read(slug + " full", dir + "/%s.glb" % slug)
	var L := _read(slug + " light", dir + "/lod/%s.glb" % slug)
	if F == null or L == null: return
	var flyer: bool = units[slug].kind == "flying"
	var hit: int = BU.HIT.get(slug, 0)
	for m in [F, L]:
		var who: String = slug + (" full" if m == F else " light")
		_one(who, slug, m, 0.12, hit)
		# the ability move: there exactly for the seven, as long as asked (within 0.15 s), the same in both copies, and a
		# ground unit's lowest point on every frame no further below the ground than at rest allows
		var A = m.clips.get("ability")
		ok((A != null) == ABILITY.has(slug), who + (" has an ability clip but is not one of the units with an ability move" if A != null else " has no ability clip"))
		if A == null or not ABILITY.has(slug): continue
		ok(absf(A.dur - ABILITY[slug]) <= 0.15, "%s: ability clip runs %.2f s, not about %s" % [who, A.dur, ABILITY[slug]])
		var low := INF
		for f in A.n: low = minf(low, m.span(A.skin[f]).x)
		ok(flyer or low >= -0.12, "%s: ability clip goes %.3f m below the ground" % [who, -low])
		ok(not flyer or low >= 0.3, "%s: flyer comes down to %.2f m in its ability clip" % [who, low])
		# it starts and ends close to the idle stance, so it blends in and out without a jump: every bone within 25 cm
		for f in [0, A.n - 1]:
			var d := _apart(A.origin[f], m.clips.idle.origin[0], range(m.bones.size()))
			ok(d <= 0.25, "%s: ability clip frame %d is %.2f m from the idle stance" % [who, f, d])
	ok(L.tris <= (4600 if slug in HEAVY else 3200), "%s: light model has %d triangles" % [slug, L.tris])
	ok(L.bytes <= (650 if slug in HEAVY else 600) * 1024, "%s: light model is %d bytes" % [slug, L.bytes])
	_same_moves(slug, F, L)
	_whole(slug, F, L)
	_timing(slug, slug, L, hit)
	_list(slug, F, L, hit)

# whether the game has a Warband model to draw for this unit
func _warband(slug: String) -> bool:
	var who := "Warband " + slug
	var meta = {}
	var mp := dir + "/v2/meta/%s.json" % slug
	# the game draws a Warband model as soon as its file is there, so the frame its blow lands on must be known
	ok(FileAccess.file_exists(mp), who + " has no meta json, so nothing says when its blow lands")
	if FileAccess.file_exists(mp):
		var json := JSON.new()
		var good := json.parse(FileAccess.get_file_as_string(mp)) == OK and json.data is Dictionary
		ok(good, "%s: meta json does not read: %s" % [who, json.get_error_message()])
		if good: meta = json.data
	ok(meta.get("slug", slug) == slug, "%s: meta json names %s" % [who, meta.get("slug")])
	# battle_units.gd kind() lands the blow on the meta's frame, else on Classic's
	var hit := int(meta.get("hit", BU.HIT.get(slug, 0)))
	var got := {}
	for k in ["full", "light"]:
		var path := dir + ("/v2/%s.glb" if k == "full" else "/v2/lod/%s.glb") % slug
		if not FileAccess.file_exists(path): continue
		var m := _read("%s %s" % [who, k], path)
		if m == null: continue
		got[k] = m
		_one("%s %s" % [who, k], slug, m, 0.15, hit)
		# the meta's frame counts and key frames match the model
		var acts: Dictionary = meta.get("actions", {})
		for a in acts:
			if m.clips.has(a): ok(absf(acts[a] - (m.clips[a].n - 1)) <= 1, "%s %s: %s has %d frames, the meta says %d" % [who, k, a, m.clips[a].n - 1, acts[a]])
		ok(not acts.has("ability") or m.clips.has("ability"), "%s %s: the meta lists an ability action the model lacks" % [who, k])
		if meta.has("hit"): ok(meta.hit > 0 and meta.hit <= m.clips.attack.n - 1, "%s %s: hit frame %d is past the attack" % [who, k, meta.hit])
		if m.clips.has("ability") and meta.has("abilityHit"):
			ok(meta.abilityHit >= 0 and meta.abilityHit <= m.clips.ability.n - 1, "%s %s: ability key frame %d is outside its clip" % [who, k, meta.abilityHit])
	var F: Model = got.get("full")
	var L: Model = got.get("light")
	if F == null: print("note: ", who, " has a light copy but no full model" if L else " did not read")
	if L:
		var most: Array = BOSS_LIGHT if slug == BOSS else ([4600, 850 * 1024] if slug in HEAVY else [3200, 700 * 1024])
		ok(L.tris <= most[0], "%s: light model has %d triangles" % [who, L.tris])
		ok(L.bytes <= most[1], "%s: light model is %d bytes" % [who, L.bytes])
		if F:
			_same_moves(who, F, L)
			_whole(who, F, L)
	elif F: print("note: ", who, " has no light copy yet (the battles draw its Classic model)")
	if L == null and F == null: return false
	_timing(who, slug, L if L else F, hit)
	if slug == BOSS: _boss(who, L if L else F, meta)
	_list(who, F, L, hit)
	# about as tall as its Classic model (the battle is laid out around those heights)
	var old := Model.new()
	old.read(dir + "/lod/%s.glb" % slug, true)
	var top: float = (L if L else F).top
	if old.err == "" and absf(top / old.top - 1) > 0.15: print("note: %s stands %.2f m, Classic %.2f m" % [who, top, old.top])
	return L != null

# the last boss's way out of his gate: it starts behind his place, at the gate, ends in his stance, and its great moments lie in it;
# and his other blow is as long as his interval allows, with the blade in his `weapon` bone
func _boss(who: String, m: Model, meta: Dictionary) -> void:
	ok(m.clips.has("emerge") and m.clips.has("ability"), who + " lacks his emerge or his second blow")
	ok("weapon" in m.bones, who + " has no weapon bone")
	if not m.clips.has("emerge"): return
	var E: Dictionary = m.clips.emerge
	var hips := m.bones.find("hips")
	ok(E.origin[0][hips].z < -1.2, "%s comes out %.2f m behind his place, not from the gate" % [who, -E.origin[0][hips].z])
	var d := _apart(E.origin[E.n - 1], m.clips.idle.origin[0], range(m.bones.size()))
	ok(d <= 0.25, "%s: emerge ends %.2f m from the idle stance" % [who, d])
	for k in ["slam", "roar"]: ok(meta.get(k, 0) > 0 and meta[k] < E.n, "%s: the meta's %s is not in emerge" % [who, k])

# one model (full or light) on its own: rigid, painted, team cloth, sane bones and poses, on the ground, a sane height,
# and (archers and siege engines) a bone for its shots to leave from
func _one(who: String, slug: String, m: Model, ground: float, hit: int) -> void:
	ok(m.mixed == 0, "%s: %d vertices are not bound to a single bone" % [who, m.mixed])
	ok(m.mime in ["image/jpeg", "image/png"], who + " has no texture")
	ok(m.team, who + " has no team cloth")
	ok(m.bones.size() <= 255, who + " has too many bones")
	ok(units[slug].kind == "flying" or absf(m.low) <= ground, "%s does not stand on the ground at rest (%.3f m)" % [who, m.low])
	ok(m.top > 0.8 and m.top < 4.6, "%s: odd height %.2f m" % [who, m.top])
	ok(not m.missing_bone, who + ": a vertex names a missing bone")
	ok(not m.past_end, who + ": an index past the vertices")
	ok(not units[slug].kind in ["ranged", "siege"] or m.launch != "", "%s has no bone for its shots to leave from (one of %s)" % [who, ", ".join(BU.LAUNCH)])
	ok(hit > 0 and hit <= m.clips.attack.n - 1, "%s: hit frame %d is outside the attack (%d frames)" % [who, hit, m.clips.attack.n - 1])

# the furthest any of these bones is between two frames, along one axis; to: each bone's place in the second frame
static func _apart(a: PackedVector3Array, b: PackedVector3Array, to: Array) -> float:
	var worst := 0.0
	for i in a.size():
		var d := (a[i] - b[to[i]]).abs()
		worst = maxf(worst, maxf(d.x, maxf(d.y, d.z)))
	return worst

# the light copy has the same actions and moves the same: every bone's origin on every frame within 2 cm
func _same_moves(who: String, F: Model, L: Model) -> void:
	var to := F.bones.map(func(b): return L.bones.find(b))
	for i in to.size(): ok(to[i] >= 0, "%s: light model lacks bone %s" % [who, F.bones[i]])
	var worst := 0.0
	for a in ACTIONS + ["ability", "emerge"]:
		var f = F.clips.get(a)
		var l = L.clips.get(a)
		ok((f != null) == (l != null), "%s: %s is in the %s model but not the %s one" % ([who, a] + (["full", "light"] if f != null else ["light", "full"])))
		if f == null or l == null: continue
		ok(f.n == l.n, "%s: %s has %d frames in full, %d in light" % [who, a, f.n, l.n])
		if f.n != l.n or -1 in to: continue
		for i in f.n: worst = maxf(worst, _apart(f.origin[i], l.origin[i], to))
	ok(worst <= 0.02, "%s: light model moves differently from the full one by %.3f m" % [who, worst])

# timing and facing, on the model the battles draw
# points spread evenly over a bone's triangles, about 700 to the square metre: [points, the area each stands for]
static func _spread(V: PackedVector3Array) -> Array:
	var pts := PackedVector3Array(); var part := PackedFloat32Array()
	for i in range(0, V.size(), 3):
		var a := (V[i + 1] - V[i]).cross(V[i + 2] - V[i]).length() / 2.0
		var n := ceili(a * 700.0 + 0.001)
		for k in n:
			var x := fposmod(0.5 + k * 0.7548777, 1.0); var y := fposmod(0.5 + k * 0.5698403, 1.0)
			if x + y > 1.0: x = 1.0 - x; y = 1.0 - y
			pts.append(V[i] + (V[i + 1] - V[i]) * x * 0.98 + (V[i + 2] - V[i]) * y * 0.98); part.append(a / n)
	return [pts, part]

# every separate piece of what the unit holds, 25 cm and longer, is still there in the light copy: the light surface lying on it
# (within 4 cm) adds up to a good part of its own. A shaft cut down to a sliver has a tenth or so (tools/blender/lod_cut.py)
func _whole(who: String, F: Model, L: Model) -> void:
	for b in F.bones.size():
		var bone: String = F.bones[b]
		if not HELD.any(func(h): return bone.begins_with(h)): continue
		var V: PackedVector3Array = F.faces[b]
		var up := {}
		var root := func(k):
			while up[k] != k: k = up[k]
			return k
		var key := func(v: Vector3) -> Vector3i: return Vector3i((v * 5000.0).round())
		for i in V.size():
			var k: Vector3i = key.call(V[i])
			if not up.has(k): up[k] = k
			if i % 3: up[root.call(k)] = root.call(key.call(V[i - 1]))
		var tris := {}; var box := {}
		for i in range(0, V.size(), 3):
			var p = root.call(key.call(V[i]))
			if not tris.has(p): tris[p] = PackedVector3Array(); box[p] = AABB(V[i], Vector3.ZERO)
			for j in 3: tris[p].append(V[i + j]); box[p] = box[p].expand(V[i + j])
		var l := _spread(L.faces[L.bones.find(bone)])
		for p in tris:
			var long: float = box[p].size.length()
			if long < 0.25: continue
			var f := _spread(tris[p]); var fp: PackedVector3Array = f[0]
			var near_it: AABB = box[p].grow(0.03)
			var full := 0.0; var got := 0.0
			for x in f[1]: full += x
			for i in l[0].size():
				var m: Vector3 = l[0][i]
				if not near_it.has_point(m): continue
				for q in fp:
					if m.distance_squared_to(q) < 0.0016: got += l[1][i]; break
			ok(got >= 0.4 * full, "%s: a %.2f m part of its %s is all but gone from the light model (%d%% left)" % [who, long, bone, roundi(100 * got / full)])

func _timing(who: String, slug: String, m: Model, hit: int) -> void:
	# faces +Z: a two-legged unit's feet point forward from the ankle (the toes are further along +Z than the bone)
	# (a flyer's head is ahead of its body instead)
	var u: Dictionary = units[slug]
	var foot := m.bones.find("foot_L")
	var head := m.bones.find("head")
	var at: PackedVector3Array = m.clips.idle.origin[0]
	if u.kind == "flying":
		ok(head < 0 or at[head].z > at[0].z, who + " does not face +Z (its head is behind its body)")
	elif foot >= 0:
		var corners := {}     # each place once: a corner is saved again for every hard edge and texture seam it lies on
		for p in m.verts[foot]: corners[Vector3i((p * 5000.0).round())] = p
		var z := 0.0
		for p in m.clips.idle.skin[0][foot] * PackedVector3Array(corners.values()): z += p.z
		ok(corners.size() > 0 and z / corners.size() > at[foot].z, who + " does not face +Z (its feet point back)")
	var k := BU.Kind.new()
	k.attack_len = m.clips.attack.dur
	k.hit = minf(k.attack_len, hit / BU.FPS)
	_beats(who, u, k)

# timing: a unit in reach attacking at its own speed, ticked like the battle's drawing (60 a second): on the tick its
# cooldown runs out and the damage is dealt, the attack clip must be on its hit frame
func _beats(who: String, u: Dictionary, k: BU.Kind) -> void:
	for ivl in [u.ivl, u.ivl / BU.HASTE, u.ivl * 1.5]:
		var dt := 1.0 / 60
		var play := dt * maxf(1, k.attack_len / (ivl * 0.8))   # how much of the clip goes by in a tick
		var cd: float = ivl * 0.7
		var atk_t := 9.0
		var prev := -1.0
		var off := 0.0
		var jump := ""
		for i in 480:
			cd -= dt
			if cd <= 0:
				cd = ivl
				atk_t = 0.0
			else: atk_t += dt
			var ca: float = bu._attack_time(k, cd, atk_t, ivl, true)
			if atk_t == 0: off = maxf(off, absf(ca - k.hit))
			# the clip runs on evenly within one attack, and the next wind-up never starts before the last blow is done
			var by := ca - prev
			if prev >= 0 and ca >= 0 and not (prev > k.attack_len - 0.1 and ca < 0.2) and (by > play + 1e-6 or by < (-1e-6 if atk_t == 0 else play - 1e-6)):
				jump = "%.3f to %.3f" % [prev, ca]
			prev = ca
		ok(jump == "", "%s: attack clip jumps at one attack every %.2f s, from %s" % [who, ivl, jump])
		ok(off <= 1e-6, "%s: hit frame is %.3f s off the damage at one attack every %.2f s" % [who, off, ivl])
		ok(k.attack_len / maxf(1, k.attack_len / (ivl * 0.8)) <= ivl, "%s: attack clip does not fit its interval, %.2f s" % [who, ivl])

# ---------- Ink Legend ----------
const INK_LIGHT := [5600, 7200]      # the light copy's triangles in its own element, at level 1 and level 10

func _ink() -> void:
	bu = BU.new()
	_champions("ink")
	for s in units:
		var who: String = "Ink Legend " + s
		var there := true
		for p in [Ink.unit_path(s, true), Ink.unit_path(s, false), Ink.DIR + "units/meta/%s.json" % s]:
			ok(FileAccess.file_exists(p), "%s: no %s" % [who, p])
			if not FileAccess.file_exists(p): there = false
		if not there: continue
		var k: BU.Kind = bu.kind(s)
		ok(k.art == "ink" and k.ink != null, who + " is not what the game draws")
		if k.ink != null: _ink_unit(who, s, k)
	bu.free()

func _ink_unit(who: String, slug: String, k: BU.Kind) -> void:
	var F := Ink.source(Ink.unit_path(slug, true)); var L: Ink.Source = k.ink
	var J: Dictionary = L.meta; var own: String = J.get("element", ""); var tier := int(J.get("tier", -1))
	ok(J.get("slug") == slug and own in Ink.ELEMENTS and tier in [0, 1, 2], who + ": its meta json is not its own")
	for S in [F, L]: ink_groups(who + (" full" if S == F else " light"), S)
	if not L.groups.has("base") or not F.groups.has("base"): return
	# its triangles, in its own element
	for i in 2:
		var n: int = Ink.mesh(L, own, tier, i * 2, 1).surface_get_array_index_len(0) / 3
		ok(n <= (BOSS_LIGHT[0] if slug in [BOSS, GIANT] else INK_LIGHT[i]), "%s: light model has %d triangles at level %d" % [who, n, i * 9 + 1])
	# it has moves of its own (docs/unit-moves.md): every clip the game plays, the same in the full and the light copy, blows inside them and quick enough for how
	# often it strikes, loops that close, and a walk whose feet keep up with it
	var fn: Node = Ink.unit_scene(Ink.unit_path(slug, true))[0].instantiate(); var ln: Node = k.scene.instantiate()
	var fa: AnimationPlayer = fn.find_child("AnimationPlayer", true, false); var la: AnimationPlayer = ln.find_child("AnimationPlayer", true, false)
	var acts: Dictionary = J.get("actions", {}); var u: Dictionary = units[slug]
	for a in ["idle", "walk", "attack", "die"]: ok(fa.has_animation(a), "%s: no %s clip" % [who, a])
	ok(fa.has_animation("ability") or J.has("moves") or slug in ["skeleton", "flung_goblin", GIANT], who + ": no ability clip")
	for q in {"burrowback": ["dig"], "the_ashen_warlord": ["emerge"], GIANT: ["sleep", "flinch", "wake"]}.get(slug, []): ok(fa.has_animation(q), "%s: no %s clip" % [who, q])
	ok(fa.get_animation_list().size() == la.get_animation_list().size() and fa.get_animation_list().size() == acts.size(), who + ": its two copies and its meta json don't have the same clips")
	for a in fa.get_animation_list():
		if la.has_animation(a): ok(_same_clip(fa.get_animation(a), la.get_animation(a)), "%s: the light copy's %s clip is not the full one's" % [who, a])
		ok(absf(fa.get_animation(a).length * BU.FPS - float(acts.get(String(a), -9))) < 1.5, "%s: its %s clip runs %.1f frames, the meta says %s" % [who, a, fa.get_animation(a).length * BU.FPS, acts.get(String(a))])
	ok(J.get("hit") != null and J.hit > 0 and J.hit < acts.attack, who + ": its blow lands outside its attack")
	ok(J.has("hit2") == acts.has("attack2") and (not acts.has("attack2") or J.hit2 > 0 and J.hit2 < acts.attack2), who + ": its second blow lands outside its clip")
	ok(not acts.has("ability") or J.get("abilityHit") != null and J.abilityHit >= 0 and J.abilityHit < acts.ability, who + ": its ability's moment is outside its clip")
	for a in J.get("moves", {}):      # a hero's moves, named like the events that call for them
		ok(k.moves.has(a) and acts.has(a) and J.moves[a][0] >= 0 and J.moves[a][0] < acts[a] and J.moves[a][1] >= 0.0, "%s: its move %s has no clip, or its moment is outside it" % [who, a])
		if acts.has(a): ok(acts[a] / BU.FPS <= 1.6, "%s: its move %s runs %.2f s" % [who, a, acts[a] / BU.FPS])
	for a in ["attack", "attack2"]: if acts.has(a) and u.get("ivl"): ok(acts[a] / BU.FPS <= maxf(1.0, float(u.ivl)) * 1.2, "%s: its %s clip runs %.2f s, but it strikes every %.2f" % [who, a, acts[a] / BU.FPS, u.ivl])
	if slug == BOSS: for q in [["slam", 40], ["roar", 52]]: ok(J.get(q[0]) == q[1], "%s: %s is on frame %s, not %d" % [who, q[0], J.get(q[0]), q[1]])
	if slug == GIANT: _giant(who, fn, fa)
	if u.kind != "flying" and u.kind != "siege" and J.get("stride") != null:
		var tall: float = BU.HERO if Heroes.all().any(func(b): return Heroes.slug(b) == slug) else 1.0      # a hero is drawn bigger, so its steps are longer
		var rate: float = float(u.spd) * 0.5 / (k.scale * tall) / float(J.stride) * acts.walk / BU.FPS
		ok(rate > 0.8 and rate < 1.3, "%s: its feet slide: the walk plays %.2f times as fast as it was made" % [who, rate])
	for a in ["idle", "walk"]: ok(_open(fa.get_animation(a)) < 0.03, "%s: its %s clip does not close" % [who, a])
	var fs: Skeleton3D = fn.find_child("Skeleton3D", true, false); var ls: Skeleton3D = ln.find_child("Skeleton3D", true, false)
	ok(range(fs.get_bone_count()).all(func(b): return ls.find_bone(fs.get_bone_name(b)) >= 0), who + ": the light copy lacks a bone")
	_beats(who, units[slug], k)
	ok(not units[slug].kind in ["ranged", "siege"] or k.launch >= 0, who + " has no bone for its shots to leave from")
	# it stands on the ground: all but what it holds (a great club leans into it), and what waits far under it for a clip (a cracked floor)
	var m := Ink.mesh(L, own, tier, 0, 1); var low := INF
	var at: PackedVector3Array = BM._posed(k.scene, m).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var skin: Skin = (ln.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).skin
	var bones: PackedInt32Array = m.surface_get_arrays(0)[Mesh.ARRAY_BONES]; var per := bones.size() / at.size()
	var held := range(skin.get_bind_count()).map(func(b): return HELD.any(func(h): return String(skin.get_bind_name(b)).begins_with(h)))
	for i in at.size(): if at[i].y > -3.0 and not held[bones[i * per]]: low = minf(low, at[i].y)
	ok(units[slug].kind == "flying" or absf(low) <= 0.15, "%s does not stand on the ground (%.2f m)" % [who, low])
	for n in [fn, ln]: n.free()
	ink_looks(who, L, func(mi, team, el, t, lev, finish): Ink.wear(mi, L, team, el, t, lev, finish))

# how the Sleeping Giant lies and gets up (sleeper.gd): one pose runs into the next, and getting up takes the time the rules give it
func _giant(who: String, n: Node, ap: AnimationPlayer) -> void:
	var sk: Skeleton3D = n.find_child("Skeleton3D", true, false)
	var at := func(clip: String, end: bool) -> PackedVector3Array:
		for b in sk.get_bone_count(): sk.reset_bone_pose(b)
		ap.play(clip); ap.seek(ap.get_animation(clip).length if end else 0.0, true); ap.advance(0.0)
		return PackedVector3Array(range(sk.get_bone_count()).map(func(b): return sk.get_bone_global_pose(b).origin))
	var all := range(sk.get_bone_count()); var lies: PackedVector3Array = at.call("sleep", false)
	for q in [["flinch", false, lies, "starts"], ["flinch", true, lies, "ends"], ["wake", false, lies, "starts"], ["wake", true, at.call("idle", false), "ends"]]:
		var d := _apart(at.call(q[0], q[1]), q[2], all)
		ok(d <= 0.25, "%s: %s %s %.2f m from where it should" % [who, q[0], q[3], d])
	ok(_open(ap.get_animation("sleep")) < 0.03, who + ": his sleep does not close")
	ok(lies[sk.find_bone("head")].z < -1.5 and lies[sk.find_bone("head")].y < 1.4 and lies[sk.find_bone("foot_L")].z > lies[sk.find_bone("head")].z + 2.0, who + " does not lie on his back with his head at the far side")
	var rise: float = GD.RUN.TWISTS.filter(func(t): return t.id == "giant")[0].v.rise
	ok(absf(ap.get_animation("wake").length - rise) < 0.1, "%s gets up in %.2f s, the rules give him %.2f" % [who, ap.get_animation("wake").length, rise])

# how far a loop's last pose is from its first (metres, or a turn's distance)
static func _open(a: Animation) -> float:
	var far := 0.0
	for i in a.get_track_count():
		var n := a.track_get_key_count(i)
		if n < 2: continue
		var x = a.track_get_key_value(i, 0); var y = a.track_get_key_value(i, n - 1)
		far = maxf(far, minf((x - y).length(), (x + y).length()) if x is Quaternion else x.distance_to(y))
	return far

static func _same_clip(a: Animation, b: Animation) -> bool:
	if a.get_track_count() != b.get_track_count(): return false
	for i in a.get_track_count():
		var ty := a.track_get_type(i); var j := b.find_track(a.track_get_path(i), ty)
		if j < 0: return false
		for k in 7:
			var t := a.length * k / 6.0
			match ty:
				Animation.TYPE_POSITION_3D: if a.position_track_interpolate(i, t).distance_to(b.position_track_interpolate(j, t)) > 0.01: return false
				Animation.TYPE_ROTATION_3D: if a.rotation_track_interpolate(i, t).angle_to(b.rotation_track_interpolate(j, t)) > 0.02: return false
	return true

# (building_models_test.gd checks its models with these two as well)
# a model has a body and what each element grows on it, each with all the shaders read
func ink_groups(who: String, S: Ink.Source) -> void:
	var need := ["base"]
	for e in Ink.ELEMENTS: for l in 3: need.append("E_%s_%d" % [e, l])
	for g in need: ok(S.groups.has(g), "%s: no %s" % [who, g])
	for g in S.groups:
		var a: Array = S.groups[g]
		for q in [Mesh.ARRAY_NORMAL, Mesh.ARRAY_TANGENT, Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_INDEX]: ok(a[q] != null and a[q].size() > 0, "%s: its %s lacks what its colours or lines are made from (array %d)" % [who, g, q])
		if a[Mesh.ARRAY_TEX_UV] != null: ok((a[Mesh.ARRAY_TEX_UV] as PackedVector2Array)[0].x >= 0.0 and (a[Mesh.ARRAY_TEX_UV] as PackedVector2Array)[0].x <= 1.0, "%s: %s has a colour the palette lacks" % [who, g])

# one mesh and one material for all who share a look, and another of what should differ. wear(mesh instance, side, element, rarity, level, finish)
func ink_looks(who: String, S: Ink.Source, wear: Callable) -> void:
	var on := func(team: int, el: String, t: int, lev: int, finish: float) -> Array:
		var mi := MeshInstance3D.new(); wear.call(mi, team, el, t, lev, finish)
		var out := [mi.mesh, mi.material_override]; mi.free(); return out
	var el: String = S.meta.element; var t := int(S.meta.tier); var other: String = "Fire" if el != "Fire" else "Frost"
	var a: Array = on.call(0, el, t, 0, 1.0); var twin: Array = on.call(0, el, t, 0, 1.0)
	ok(a[0] == twin[0] and a[1] == twin[1], who + ": two with one look don't share its mesh and material")
	var red: Array = on.call(1, el, t, 0, 1.0); var safe: Array = on.call(2, el, t, 0, 1.0)
	ok(red[0] == a[0] and safe[0] == a[0], who + ": the two sides don't share a mesh")
	for q in [[a, 0], [red, 1], [safe, 2]]: ok(q[0][1].get_shader_parameter("team") == Ink._v(Ink.TEAMS[q[1]][0]), "%s: not in the colour of side %d" % [who, q[1]])
	var e: Array = on.call(0, other, t, 0, 1.0)
	ok(e[0] != a[0] and e[1].get_shader_parameter("el") == Ink._v(Ink.ECOL[other]) and e[1].get_shader_parameter("eid") == float(Ink.ELEMENTS.find(other)), who + ": another element doesn't show")
	var n := []
	for lev in 3:
		var x: Array = on.call(0, el, t, lev, 1.0)
		n.append((x[0] as ArrayMesh).surface_get_array_index_len(0)); ok(x[1].get_shader_parameter("lev") == float(lev), "%s: level step %d doesn't show" % [who, lev])
	ok(n[0] < n[1] and n[1] < n[2], "%s: it doesn't grow with its level (%s)" % [who, n])
	var passes := []
	for f in [0.0, 1.0, 1.5, 2.0]:
		var x: Array = on.call(0, el, t, 0, f); var m: ShaderMaterial = x[1]; var p := 0
		ok(m.get_shader_parameter("rol") == f, "%s: a finish of %s doesn't show" % [who, f])
		while m != null: p += 1; m = m.next_pass
		passes.append(p)
	ok(passes == [2, 2, 3, 3], "%s: colour and pen line, and a border for a top roll (%s)" % [who, passes])
	if S.groups.has("W_0"): ok(on.call(0, el, t, 0, 0.0)[0] != a[0], who + ": a worn one has the mesh of a good one")
	ok(on.call(0, el, (t + 1) % 3, 0, 1.0)[1].get_shader_parameter("met") == Ink._v(Ink.METAL[(t + 1) % 3][0]), who + ": its rarity's metal doesn't show")

# ---------- a GLB file: its geometry by bone, and where every bone is on every frame of its actions ----------
class Model:
	var err := ""               # why the file does not read
	var bytes := 0
	var tris := 0
	var bones: Array = []       # names
	var verts: Array = []       # for each bone, a PackedVector3Array: the vertices that follow it
	var faces: Array = []   # for each bone, a PackedVector3Array: the corners of its triangles, three by three
	var clips := {}             # action -> {n (frames), dur (seconds), origin: [the bones' places] by frame, skin: [the bones' transforms] by frame, for the first idle frame and the ability}
	var mixed := 0
	var missing_bone := false
	var past_end := false
	var team := false
	var mime := ""
	var low := 0.0              # the lowest point standing at rest
	var top := 0.0              # the top of the head at rest, else of the whole model
	var launch := ""            # the bone a shot leaves from
	var J: Dictionary
	var bin: PackedByteArray

	# rest: only what it needs to stand at rest
	func read(path: String, rest := false) -> void:
		var b := FileAccess.get_file_as_bytes(path)
		bytes = b.size()
		if bytes < 20 or b.decode_u32(0) != 0x46546C67: return _no("not a GLB file")
		if b.decode_u32(4) != 2: return _no("GLB version %d" % b.decode_u32(4))
		var off := 12
		while off + 8 <= bytes:
			var n := b.decode_u32(off)
			if off + 8 + n > bytes: return _no("the file is cut short")
			var part := b.slice(off + 8, off + 8 + n)
			if b.decode_u32(off + 4) == 0x4E4F534A:
				var json := JSON.new()
				if json.parse(part.get_string_from_utf8()) != OK or not json.data is Dictionary: return _no("its JSON is broken")
				J = json.data
			elif b.decode_u32(off + 4) == 0x004E4942: bin = part
			off += 8 + n
		if J.is_empty() or bin.is_empty(): return _no("GLB without its JSON or binary chunk")
		var nodes: Array = J.get("nodes", [])
		var mi := nodes.find_custom(func(n): return n.has("mesh") and n.has("skin"))
		if mi < 0: return _no("no skinned mesh")
		var skin: Dictionary = J.skins[nodes[mi].skin]
		bones = skin.joints.map(func(j): return nodes[j].get("name", "bone%d" % j))
		for i in BU.LAUNCH:
			if launch == "" and i in bones: launch = i
		_geometry(J.meshes[nodes[mi].mesh].primitives)
		if err == "": _bake(nodes, skin, ["idle"] if rest else ACTIONS + ["ability", "emerge"])
		if err != "": return
		var stand: Array = clips.idle.skin[0]
		var s := span(stand)
		var head := bones.find("head")
		low = s.x
		top = span([stand[head]], head).y if head >= 0 else s.y

	func _no(why: String) -> void:
		if err == "": err = why

	# an accessor's numbers: floats as they are, whole numbers one by one (weights kept as whole numbers come as 0 to 1)
	func numbers(i) -> Variant:
		var none := PackedFloat32Array()
		if i == null or i >= J.accessors.size(): _no("missing accessor"); return none
		var a: Dictionary = J.accessors[i]
		var size: int = {5121: 1, 5123: 2, 5125: 4, 5126: 4}.get(int(a.componentType), 0)
		var n: int = int(a.count) * {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a.type]
		if size == 0 or a.has("sparse") or not a.has("bufferView"): _no("a kind of accessor this test can't read"); return none
		var v: Dictionary = J.bufferViews[a.bufferView]
		if v.has("byteStride") and v.byteStride != size * n / a.count: _no("an accessor with gaps, which this test can't read"); return none
		var from := int(v.get("byteOffset", 0)) + int(a.get("byteOffset", 0))
		if from + n * size > bin.size(): _no("numbers past the end of the file"); return none
		var part := bin.slice(from, from + n * size)
		if a.componentType == 5126: return part.to_float32_array()
		var out := PackedInt32Array()
		if size == 1: out = PackedInt32Array(Array(part))
		elif size == 4: out = part.to_int32_array()
		else:
			out.resize(n)
			for k in n: out[k] = part.decode_u16(k * 2)
		return PackedFloat32Array(Array(out).map(func(x): return x / (pow(256, size) - 1))) if a.get("normalized", false) else out

	func _geometry(prims: Array) -> void:
		for b in bones: verts.append(PackedVector3Array()); faces.append(PackedVector3Array())
		for p in prims:
			if p.get("mode", 4) != 4: return _no("only triangle meshes are supported")
			var A: Dictionary = p.attributes
			if not (A.has("POSITION") and A.has("JOINTS_0") and A.has("WEIGHTS_0")): return _no("a primitive without position or skin")
			var pos: PackedFloat32Array = numbers(A.POSITION)
			var jo: PackedInt32Array = numbers(A.JOINTS_0)
			var we: PackedFloat32Array = numbers(A.WEIGHTS_0)
			var cnt := pos.size() / 3
			var idx := PackedInt32Array(range(cnt)) if not p.has("indices") else numbers(p.indices) as PackedInt32Array
			if err != "": return
			if jo.size() != cnt * 4 or we.size() != cnt * 4: return _no("a primitive with fewer bones than vertices")
			tris += idx.size() / 3
			for i in idx:
				if i >= cnt: past_end = true
			var mat: Dictionary = J.materials[p.material] if p.has("material") else {}
			if str(mat.get("name", "")).to_lower().begins_with("team") and cnt: team = true
			# the painted texture (all three materials share it)
			var tex = mat.get("pbrMetallicRoughness", {}).get("baseColorTexture")
			if tex != null and mime == "":
				var img: Dictionary = J.images[J.textures[tex.index].source]
				if img.has("bufferView"): mime = img.get("mimeType", "image/jpeg")
			# rigid binding: each vertex follows its heaviest bone, and nothing else
			var bone_of := PackedInt32Array(); bone_of.resize(cnt)
			for v in cnt:
				var best := v * 4
				for c in range(best + 1, best + 4) if we[best] < 0.99 else []:
					if we[c] > we[best]: best = c
				if we[best] < 0.99: mixed += 1
				if jo[best] >= bones.size(): missing_bone = true
				else: verts[jo[best]].append(Vector3(pos[v * 3], pos[v * 3 + 1], pos[v * 3 + 2]))
				bone_of[v] = jo[best]
			for i in idx.size():
				if past_end or missing_bone: break
				faces[bone_of[idx[i - i % 3]]].append(Vector3(pos[idx[i] * 3], pos[idx[i] * 3 + 1], pos[idx[i] * 3 + 2]))

	# every action's bones on every frame, 24 a second
	func _bake(nodes: Array, skin: Dictionary, wanted: Array) -> void:
		var N := nodes.size()
		var inv: PackedFloat32Array = numbers(skin.get("inverseBindMatrices"))
		if err != "": return
		var bind: Array[Transform3D] = []
		for b in bones.size():
			var o := b * 16
			bind.append(Transform3D(Vector3(inv[o], inv[o + 1], inv[o + 2]), Vector3(inv[o + 4], inv[o + 5], inv[o + 6]), Vector3(inv[o + 8], inv[o + 9], inv[o + 10]), Vector3(inv[o + 12], inv[o + 13], inv[o + 14])))
		var parent := range(N).map(func(_i): return -1)
		for i in N:
			for c in nodes[i].get("children", []): parent[c] = i
		# parents before their children
		var order := range(N).filter(func(i): return parent[i] < 0)
		for i in order:   # grows as it goes
			for c in nodes[i].get("children", []): order.append(int(c))
		var rest := []
		for n in nodes:
			if n.has("matrix"): return _no("a node with a matrix, which this test can't read")
			var t: Array = n.get("translation", [0, 0, 0])
			var r: Array = n.get("rotation", [0, 0, 0, 1])
			var s: Array = n.get("scale", [1, 1, 1])
			rest.append({"translation": Vector3(t[0], t[1], t[2]), "rotation": Quaternion(r[0], r[1], r[2], r[3]), "scale": Vector3(s[0], s[1], s[2])})
		for a in J.get("animations", []):
			if not a.name in wanted: continue
			# the parts that stand still in this action go into its rest pose; the others are sampled on each frame
			var pose := rest.map(func(r): return r.duplicate())
			var moving := {}
			var dur := 0.0
			for ch in a.channels:
				if not ch.target.has("node") or not ch.target.path in ["translation", "rotation", "scale"]: continue
				var s: Dictionary = a.samplers[ch.sampler]
				var times: PackedFloat32Array = numbers(s.input)
				var x: PackedFloat32Array = numbers(s.output)
				if err != "": return
				var turn: bool = ch.target.path == "rotation"
				var w := 4 if turn else 3
				var curve: bool = s.get("interpolation") == "CUBICSPLINE"   # its keys are the middle one of each three
				if times.is_empty() or x.size() != times.size() * w * (3 if curve else 1): return _no("an action with keys missing")
				var keys := []
				for k in times.size():
					var o := (k * 3 + 1 if curve else k) * w
					var v = Quaternion(x[o], x[o + 1], x[o + 2], x[o + 3]) if turn else Vector3(x[o], x[o + 1], x[o + 2])
					if not v.is_finite(): return _no("a pose is not a number")
					keys.append(v)
				dur = maxf(dur, times[-1])
				if keys.all(func(v): return v == keys[0]): pose[ch.target.node][ch.target.path] = keys[0]
				else: moving.get_or_add(int(ch.target.node), []).append([ch.target.path, times, keys, s.get("interpolation") == "STEP"])
			var still: Array = pose.map(_local)
			var n := maxi(2, roundi(dur * FPS) + 1)
			var clip := {"n": n, "dur": (n - 1) / FPS, "origin": [], "skin": []}
			clips[a.name] = clip
			var world: Array[Transform3D] = []
			world.resize(N)
			for f in n:
				var t := minf(f / FPS, dur)
				for i in order:
					var here: Transform3D = still[i]
					if moving.has(i):
						for m in moving[i]: pose[i][m[0]] = _sample(m[1], m[2], m[3], t)
						here = _local(pose[i])
					world[i] = world[parent[i]] * here if parent[i] >= 0 else here
				clip.origin.append(PackedVector3Array(skin.joints.map(func(j): return world[j].origin)))
				if a.name == "ability" or a.name == "idle" and f == 0: clip.skin.append(range(bones.size()).map(func(b): return world[skin.joints[b]] * bind[b]))
		for a in wanted:
			if not clips.has(a) and not a in ["ability", "emerge"]: return _no("the model has no \"%s\" action" % a)

	static func _local(p: Dictionary) -> Transform3D:
		return Transform3D(Basis(p.rotation.normalized()) * Basis.from_scale(p.scale), p.translation)

	static func _sample(times: PackedFloat32Array, keys: Array, step: bool, t: float) -> Variant:
		var i := times.bsearch(t, false) - 1   # the last key at or before t
		if i < 0: return keys[0]
		if i >= keys.size() - 1: return keys[-1]
		if step: return keys[i]
		var k := clampf((t - times[i]) / (times[i + 1] - times[i]), 0, 1)
		return keys[i].slerp(keys[i + 1], k) if keys[i] is Quaternion else keys[i].lerp(keys[i + 1], k)

	# the lowest and highest point (as x and y) of the whole model on a frame, or of the bone `only`, whose transform is then the one in skin
	func span(skin: Array, only := -1) -> Vector2:
		var out := Vector2(INF, -INF)
		for i in skin.size():
			var T: Transform3D = skin[i]
			# each vertex's height as an x, so sorting puts the lowest first and the highest last
			var h := Transform3D(Vector3(T.basis.x.y, 0, 0), Vector3(T.basis.y.y, 0, 0), Vector3(T.basis.z.y, 0, 0), Vector3(T.origin.y, 0, 0)) * (verts[i if only < 0 else only] as PackedVector3Array)
			if h.is_empty(): continue
			h.sort()
			out = Vector2(minf(out.x, h[0].x), maxf(out.y, h[-1].x))
		return out
