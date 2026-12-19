# Your base on the battlefield: the build board behind your tower (the browser demo's basePiece in src/screens3d.js,
# set into the lane like src/lane3d.js setBase). A bevelled stone slab with brass corner caps; grass tiles you can
# build on, paving under buildings, dark rubble on tiles still locked (gold pins on the ones that open next round);
# the buildings' painted models; the gold mine beside it. While placing: the tiles that fit glow, a ghost of the
# building follows the pointer or the controller's cursor (gold where it fits, red where it doesn't), and lines show
# the partners and auras it would touch. A selected building gets a gold outline and lines to its partners and auras.
#
# Board space: one tile = one unit, tile (x, y) centred at (x - (gw-1)/2, top, y - (gh-1)/2); the node is scaled by
# BASE_S in the world. Row 0 is the back (toward the far side of the screen), x grows toward the lane.
extends Node3D

const Sim := preload("res://godot/sim/sim.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Kit := preload("res://godot/battle/battle_kit.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const BM := preload("res://godot/battle_ui/building_models.gd")
const TILE_SHADER := preload("res://godot/battle_ui/shaders/tile_glow.gdshader")
const LINK_SHADER := preload("res://godot/battle_ui/shaders/link_glow.gdshader")
const OVERLAY_SHADER := preload("res://godot/battle_ui/shaders/ghost_overlay.gdshader")

const BASE_S := 1.1
const TOP := 0.6                 # the tiles' top (board space)
const ECOL := {"Fire": "#ffa040", "Frost": "#9fe4ff", "Storm": "#d9c8ff", "Earth": "#c8f07a", "Shadow": "#c79cff", "Light": "#fff3b0"}

var gw := 7
var gh := 7
var ctl                           # battle_controller.gd
var fx_parent: Node3D             # where bursts go (the battle view)
var calm := false
var view_side = null              # show this side's base instead of the player's (the report's enemy base)
var team := 0                     # the team colour of the models' plinths and pennants
var quiet := false                # make the models again without the drop and dust (a settings change)
var cursor := Vector2i(-1, -1)    # the controller's tile cursor (-1: none)
var hover := Vector2i(-1, -1)     # the pointer's tile
var models := {}                  # uid -> {node, key}
var _tiles: MeshInstance3D
var _glows := {}                  # Vector2i -> MeshInstance3D
var _ghost: Node3D
var _ghost_key := ""
var _ghost_over: ShaderMaterial
var _sel: Node3D
var _links: MeshInstance3D
var _mine: Node3D
var _mine_label: Label3D
var _mine_lv := -1
var _unlocked := {}
var _t := 0.0
var _drops := {}                  # uid -> time since it landed (the drop and bounce)
var _pops := {}                   # uid -> time since it levelled up
var _hops := {}                   # uid -> time since it sent units out
var _waits := {}                  # uid -> Label3D over a building waiting for its path pick
var _marks: Node3D                # the rule relics' markers (gold gems over the buildings they affect, the pennant)

func _ready() -> void:
	GD.ensure()
	gw = int(Sim.C("gridW")); gh = int(Sim.C("gridH"))
	scale = Vector3.ONE * BASE_S
	_build_slab()
	_tiles = MeshInstance3D.new(); _tiles.name = "Tiles"; add_child(_tiles)
	for y in gh:
		for x in gw:
			var m := MeshInstance3D.new()
			var pm := PlaneMesh.new(); pm.size = Vector2(0.96, 0.96)
			m.mesh = pm
			var mat := ShaderMaterial.new(); mat.shader = TILE_SHADER
			m.material_override = mat
			m.position = Vector3(tx(x), TOP + 0.035, tz(y))
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.visible = false
			add_child(m)
			_glows[Vector2i(x, y)] = m
	_sel = Node3D.new(); _sel.name = "Selection"; add_child(_sel)
	_links = MeshInstance3D.new(); _links.name = "Links"
	var lm := ShaderMaterial.new(); lm.shader = LINK_SHADER; _links.material_override = lm
	_links.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_links)
	_ghost_over = ShaderMaterial.new(); _ghost_over.shader = OVERLAY_SHADER
	_marks = Node3D.new(); _marks.name = "RelicMarks"; add_child(_marks)
	_build_mine()

# where the board sits in the battle (lane3d.js setBase): behind your tower, centred on the lane's line
static func world_pos() -> Vector3:
	GD.ensure()
	var gw_ := float(Sim.C("gridW"))
	var hw := (gw_ + 0.9) / 2 * BASE_S
	return Vector3(L.TOWER_X[0] - 3.3 - 0.6 - hw, 0, 0)

# the ground the build view frames: the board and the mine
static func world_box() -> Rect2:
	GD.ensure()
	var gw_ := float(Sim.C("gridW")); var gh_ := float(Sim.C("gridH"))
	var c := world_pos()
	var hw := (gw_ + 0.9) / 2 * BASE_S; var hd := (gh_ + 0.9) / 2 * BASE_S
	var mx := c.x + (-(gw_ - 1) / 2 - 2.3) * BASE_S - 0.9
	var mz := ((gh_ - 1) / 2 - 1) * BASE_S
	var x0 := minf(c.x - hw, mx)
	return Rect2(x0, -hd, c.x + hw - x0, maxf(hd, mz + 1.2) + hd)

func tx(x: float) -> float: return x - (gw - 1) / 2.0
func tz(y: float) -> float: return y - (gh - 1) / 2.0

# ---------- the slab and the mine ----------
func _build_slab() -> void:
	var k := Kit.new(5)
	k.add(Kit.box(gw + 0.9, 0.5, gh + 0.9), "#8f8372", "stone", Vector3(0, 0.25, 0))
	k.add(Kit.box(gw + 0.3, 0.06, gh + 0.3), "#6e6458", "stone", Vector3(0, 0.5, 0))
	# a carved lip round the top and a darker skirt, so it reads as a game board
	for sz in [-1, 1]:
		k.add(Kit.box(gw + 0.95, 0.08, 0.12), "#5c5560", "stone", Vector3(0, 0.46, sz * (gh / 2.0 + 0.42)))
	for sx in [-1, 1]:
		k.add(Kit.box(0.12, 0.08, gh + 0.95), "#5c5560", "stone", Vector3(sx * (gw / 2.0 + 0.42), 0.46, 0))
	for sx in [-1, 1]:
		for sz in [-1, 1]:
			k.add(Kit.cyl(0.16, 0.2, 0.14, 10), "#e3b24f", "metal", Vector3(sx * (gw / 2.0 + 0.3), 0.55, sz * (gh / 2.0 + 0.3)))
			k.add(Kit.ball(0.07, 8, 5), "#e3b24f", "metal", Vector3(sx * (gw / 2.0 + 0.3), 0.64, sz * (gh / 2.0 + 0.3)))
	var m := MeshInstance3D.new(); m.name = "Slab"; m.mesh = k.bake(); add_child(m)

func _build_mine() -> void:
	_mine = Node3D.new(); _mine.name = "GoldMine"
	_mine.position = Vector3(tx(0) - 2.3, 0, tz(gh - 1) - 1)
	var k := Kit.new(9)
	k.add(Kit.box(1.6, 1.2, 1.0), "#8f8372", "stone", Vector3(0, 0.6, -0.3))
	k.add(Kit.box(1.75, 0.12, 1.1), "#6e6458", "stone", Vector3(0, 1.24, -0.3))
	k.add(Kit.box(0.7, 0.75, 0.05), "#2a1d14", "glow", Vector3(0, 0.38, 0.21))
	k.add(Kit.box(0.12, 0.9, 0.12), "#6a4428", "wood", Vector3(-0.4, 0.45, 0.25))
	k.add(Kit.box(0.12, 0.9, 0.12), "#6a4428", "wood", Vector3(0.4, 0.45, 0.25))
	k.add(Kit.box(1.0, 0.12, 0.14), "#6a4428", "wood", Vector3(0, 0.92, 0.25))
	k.add(Kit.box(0.6, 0.3, 0.4), "#55545c", "metal", Vector3(0.1, 0.3, 0.8))
	for sx in [-1, 1]:
		k.add(Kit.cyl(0.09, 0.09, 0.05, 10), "#3a3340", "metal", Vector3(0.1 + sx * 0.24, 0.12, 0.8), Vector3(0, 0, PI / 2))
	for i in 5:
		k.add(Kit.ball(0.1, 8, 6), "#e3b24f", "metal", Vector3(-0.05 + i * 0.07, 0.5, 0.8))
	# rails from the mouth
	for sx in [-1, 1]:
		k.add(Kit.box(0.04, 0.03, 1.3), "#55545c", "metal", Vector3(sx * 0.2, 0.02, 0.75))
	var m := MeshInstance3D.new(); m.mesh = k.bake(); _mine.add_child(m)
	var lamp := OmniLight3D.new(); lamp.light_color = Color("#ffb347"); lamp.omni_range = 2.2; lamp.light_energy = 0.0; lamp.position = Vector3(0, 0.6, 0.6); lamp.name = "Lamp"
	_mine.add_child(lamp)
	_mine_label = _label3d("Gold mine Lv 0", 0.34)
	_mine_label.position = Vector3(0, 1.9, -0.2)
	_mine.add_child(_mine_label)
	add_child(_mine)

func _label3d(t: String, h: float) -> Label3D:
	var l := Label3D.new()
	l.text = t
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.pixel_size = h / 64.0
	l.font_size = 48
	l.outline_size = 14
	l.modulate = Color("#f6e7c1")
	l.outline_modulate = Color(0.1, 0.06, 0.05, 0.95)
	l.no_depth_test = true
	l.render_priority = 5
	l.outline_render_priority = 4
	var f = load("res://godot/battle_ui/ui_skin.gd").font("display")
	if f: l.font = f
	return l

# ---------- keeping it in step with the battle ----------
func sync() -> void:
	if ctl == null or ctl.st.is_empty(): return
	var s = view_side if view_side != null else ctl.side()
	# tiles: rebuilt each time (tiles unlock between rounds, buildings pave theirs)
	var k := Kit.new(5)
	var rr := Kit.rng(5)
	var fresh := []
	for y in gh:
		for x in gw:
			var c := Vector2i(x, y)
			var X := tx(x); var Z := tz(y)
			if s.cells.has(c):
				k.add(Kit.box(0.94, 0.07, 0.94), "#b8aa90", "stone", Vector3(X, 0.54, Z))
			elif s.unlocked.has(c):
				k.add(Kit.box(0.94, 0.08, 0.94), "#7db24b", "leaf", Vector3(X, 0.54, Z))
				for i in 3:
					k.add(Kit.cone(0.035, 0.1 + rr.call() * 0.06, 4), "#72b14c" if i % 2 else "#4f9a45", "leaf", Vector3(X + (rr.call() - 0.5) * 0.7, 0.62, Z + (rr.call() - 0.5) * 0.7))
				if not _unlocked.is_empty() and not _unlocked.has(c): fresh.append(c)
			else:
				k.add(Kit.box(0.94, 0.1, 0.94), "#5c5560", "stone", Vector3(X, 0.55, Z))
				for i in 2:
					var sc: float = 0.28 + rr.call() * 0.2
					k.add(BM._dodeca(0.4), "#6e6874", "stone", Vector3(X + (rr.call() - 0.5) * 0.55, 0.62, Z + (rr.call() - 0.5) * 0.55), Vector3(0, rr.call() * 6, 0), Vector3(sc * (0.7 + rr.call() * 0.6), sc * (0.5 + rr.call() * 0.4), sc * (0.7 + rr.call() * 0.6)))
	_tiles.mesh = k.bake()
	for c in fresh: burst(Vector3(tx(c.x), TOP + 0.1, tz(c.y)), "unlock")
	_unlocked = s.unlocked.duplicate()
	# buildings: a model per building, made again when its level or path changes
	var seen := {}
	for b in s.placed:
		seen[b.uid] = true
		var key := "%s|%d|%s|%d|%d" % [b.def.id, b.level, b.path, b.w, b.h]
		var r = models.get(b.uid)
		if r == null or r.key != key:
			var fresh_b: bool = r == null
			if r != null: r.node.queue_free()
			var n := BM.model(b.def, {"lv": b.level, "team": team, "w": b.w, "h": b.h, "path": b.path if b.path != null else ""})
			n.name = "B%d" % b.uid
			n.position = Vector3(tx(b.x) + (b.w - 1) / 2.0, TOP - 0.02, tz(b.y) + (b.h - 1) / 2.0)
			add_child(n)
			models[b.uid] = {"node": n, "key": key, "b": b}
			if quiet: pass
			elif fresh_b and ctl.is_build() and view_side == null:
				_drops[b.uid] = 0.0
				burst(n.position + Vector3(0, 0.1, 0), "place")
			elif not fresh_b:
				_pops[b.uid] = 0.0
				burst(n.position + Vector3(0, 0.6, 0), "upgrade")
		# the path pick waiting: a bobbing gold mark over it
		var waits: bool = Sim.needsPath(b, b.level) and ctl.is_build() and view_side == null
		if waits and not _waits.has(b.uid):
			var l := _label3d("!", 0.9); l.modulate = Color("#ffd86a")
			add_child(l); _waits[b.uid] = l
		if _waits.has(b.uid):
			if not waits: _waits[b.uid].queue_free(); _waits.erase(b.uid)
			else: _waits[b.uid].position = Vector3(tx(b.x) + (b.w - 1) / 2.0, TOP + BM.top_of(b.def) + 0.55, tz(b.y) + (b.h - 1) / 2.0)
	for uid in models.keys():
		if not seen.has(uid):
			var n: Node3D = models[uid].node
			burst(n.position + Vector3(0, 0.3, 0), "sell")
			n.queue_free(); models.erase(uid)
			if _waits.has(uid): _waits[uid].queue_free(); _waits.erase(uid)
	_sync_marks(s)
	# the mine
	if s.mine != _mine_lv:
		if view_side != null: _mine_lv = s.mine
		if _mine_lv >= 0 and s.mine > _mine_lv: burst(_mine.position + Vector3(0, 0.8, 0.7), "coins")
		_mine_lv = s.mine
		_mine_label.text = "Gold mine Lv %d" % s.mine
		(_mine.get_node("Lamp") as OmniLight3D).light_energy = 0.0 if s.mine == 0 else 0.6 + 0.15 * s.mine
	_refresh_marks()

# the rule relics' markers: one bobbing gold gem per relic over each building it affects (its name on hover in the
# details panel), and the Mixed Ranks Pennant's flag on the board's back corner with its bonus
const RELIC_COL := {"r_skyhook": "#9fd8ff", "r_lone": "#ffd86a", "r_kinship": "#ff9a7a", "r_lattice": "#c8f07a"}
func _sync_marks(s) -> void:
	for c in _marks.get_children(): c.queue_free()
	var rm: Dictionary = ctl.relic_marks(s)
	for b in s.placed:
		var mk: Array = rm.by.get(b.uid, [])
		var top: float = TOP + clampf(BM.top_of(b.def), 1.0, 2.4) + 0.25
		for i in mk.size():
			var gm := MeshInstance3D.new(); gm.mesh = BM._octa(0.09)
			var mat := StandardMaterial3D.new(); mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mat.albedo_color = Color(RELIC_COL.get(mk[i], "#ffd86a"))
			gm.material_override = mat
			gm.position = Vector3(tx(b.x) + b.w - 0.72 - i * 0.24, top, tz(b.y) - 0.25)
			gm.set_meta("bob", i)
			_marks.add_child(gm)
	if rm.pennant != null:
		var k := Kit.new(3)
		var cx := -(gw / 2.0 + 0.3); var cz := -(gh / 2.0 + 0.3)
		k.add(Kit.cyl(0.035, 0.035, 1.1, 6), "#6a4428", "wood", Vector3(cx, 0.55 + 0.55, cz))
		k.add(Kit.box(0.5, 0.32, 0.02), "#c8473b", "cloth", Vector3(cx + 0.27, 1.45, cz))
		var m := MeshInstance3D.new(); m.mesh = k.bake(); _marks.add_child(m)
		var l := _label3d("+%d%%" % rm.pennant.pct, 0.3); l.position = Vector3(cx, 1.95, cz); _marks.add_child(l)

# the glowing tiles, the ghost, the selection outline and the link lines: cheap, so redone on every change and move
func _refresh_marks() -> void:
	if view_side != null:
		for c in _glows: _glows[c].visible = false
		_draw_links(view_side, null, null, Vector2i.ZERO, Vector2i.ONE)
		return
	var s = ctl.side()
	var build: bool = ctl.is_build()
	var ok: Dictionary = ctl.ok_cells() if build else {}
	var at := Vector2i(-99, -99)
	var spot := cursor if cursor.x >= 0 else hover
	var ghost_cells := {}
	var ghost_ok := false
	var def = GD.DEF.get(ctl.sel_card) if ctl.sel_card != "" else null
	var f := Vector2i.ONE
	if build and def != null and spot.x >= 0:
		f = ctl.foot(def)
		at = ctl.anchor_for(spot.x, spot.y)
		ghost_ok = at.x > -99 and s.gold >= Sim.cost(s, def)
		if at.x <= -99:
			at = Vector2i(clampi(spot.x, 0, gw - f.x), clampi(spot.y, 0, gh - f.y))
		for dy in f.y:
			for dx in f.x: ghost_cells[Vector2i(at.x + dx, at.y + dy)] = true
	# the next tiles to open: gold pins
	var soon := {}
	if build:
		var n0: int = mini(GD.UNLOCK_ORDER.size(), (ctl.st.round - 1) * int(Sim.C("unlockPerRound")))
		for i in range(n0, mini(GD.UNLOCK_ORDER.size(), n0 + int(Sim.C("unlockPerRound")))): soon[GD.UNLOCK_ORDER[i]] = true
	for c in _glows:
		var m: MeshInstance3D = _glows[c]
		var mat: ShaderMaterial = m.material_override
		var mode := 0
		if ghost_cells.has(c): mode = 2 if ghost_ok else 3
		elif ok.has(c): mode = 1
		elif soon.has(c) and not s.unlocked.has(c): mode = 4
		if c == cursor and mode == 0 and build: mode = 5
		m.visible = mode > 0
		if mode > 0:
			var col: Color = [Color(0, 0, 0), Color("#ffd77a"), Color("#bff59a"), Color("#ff5a3c"), Color("#e8c477"), Color("#fff4d0")][mode]
			mat.set_shader_parameter("col", col)
			mat.set_shader_parameter("fill", [0.0, 0.2, 0.45, 0.45, 0.0, 0.18][mode])
			mat.set_shader_parameter("edge", [0.0, 0.9, 1.4, 1.2, 0.8, 1.4][mode])
			mat.set_shader_parameter("dash", 1.0 if mode == 4 else 0.0)
	# the ghost: the building's own model, floating a little over where it would go
	var gkey := ""
	if not ghost_cells.is_empty(): gkey = "%s|%d|%d" % [ctl.sel_card, f.x, f.y]
	if gkey != _ghost_key:
		if _ghost: _ghost.queue_free(); _ghost = null
		_ghost_key = gkey
		if gkey != "":
			_ghost = BM.model(def, {"lv": 1 + ctl.head_start(ctl.sel_card), "team": 0, "w": f.x, "h": f.y})
			_ghost.name = "Ghost"
			for mi in _ghost.find_children("*", "MeshInstance3D", true, false):
				(mi as MeshInstance3D).material_overlay = _ghost_over
				(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(_ghost)
	if _ghost:
		_ghost.position = Vector3(tx(at.x) + (f.x - 1) / 2.0, TOP + 0.12, tz(at.y) + (f.y - 1) / 2.0)
		_ghost_over.set_shader_parameter("col", Color("#ffe9a8") if ghost_ok else Color("#ff4a30"))
		_ghost_over.set_shader_parameter("amount", 0.22 if ghost_ok else 0.55)
	# the selected building's outline
	for c in _sel.get_children(): c.queue_free()
	var b = ctl.building(ctl.sel_uid) if build else null
	if b != null:
		var cx: float = tx(b.x) + (b.w - 1) / 2.0; var cz: float = tz(b.y) + (b.h - 1) / 2.0
		var gm := StandardMaterial3D.new(); gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; gm.albedo_color = Color("#ffd77a")
		for e in [[b.w, 0.07, 0, -b.h / 2.0], [b.w, 0.07, 0, b.h / 2.0], [0.07, b.h, -b.w / 2.0, 0], [0.07, b.h, b.w / 2.0, 0]]:
			var bx := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(e[0] + 0.07, 0.07, e[1]); bx.mesh = bm
			bx.material_override = gm; bx.position = Vector3(cx + e[2], TOP + 0.05, cz + e[3]); bx.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_sel.add_child(bx)
	_draw_links(s, b, def if not ghost_cells.is_empty() else null, at, f)

# the partner (element colour) and aura (gold) lines: for the ghost what it would touch, for a selection what it
# touches, and with neither every active partner pair, faintly
func _draw_links(s, b, gdef, at: Vector2i, f: Vector2i) -> void:
	var lines := []   # [from, to, colour, alpha]
	var centre := func(x) -> Vector3: return Vector3(tx(x.x) + (x.w - 1) / 2.0, TOP + 0.15, tz(x.y) + (x.h - 1) / 2.0)
	if gdef != null:
		var c := Vector3(tx(at.x) + (f.x - 1) / 2.0, TOP + 0.15, tz(at.y) + (f.y - 1) / 2.0)
		var near := {}
		for dy in f.y:
			for dx in f.x:
				for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					var u = s.cells.get(Vector2i(at.x + dx + o.x, at.y + dy + o.y))
					if u != null: near[u] = true
		for u in near:
			var n = Sim.byUid(s, u)
			if n == null: continue
			if n.def.element == gdef.element and n.def.faction != gdef.faction: lines.append([c, centre.call(n), Color(ECOL.get(gdef.element, "#ffffff")), 1.0])
			if (gdef.kind == "aura" and n.def.kind == "spawner") or (gdef.kind == "spawner" and n.def.kind == "aura"): lines.append([c, centre.call(n), Color("#ffd24a"), 0.9])
	elif b != null:
		var c: Vector3 = centre.call(b)
		for n in Sim.neighbors(s, b):
			if Sim.partner(n, b, s): lines.append([c, centre.call(n), Color(ECOL.get(b.def.element, "#ffffff")), 1.0])
		if b.def.kind == "aura":
			for n in Sim.auraTouch(s, b):
				if n.def.kind == "spawner": lines.append([c, centre.call(n), Color("#ffd24a"), 0.9])
		else:
			for a in s.placed:
				if a.def.kind == "aura" and Sim.auraTouch(s, a).has(b): lines.append([centre.call(a), c, Color("#ffd24a"), 0.9])
	else:
		var done := {}
		for a in s.placed:
			for n in Sim.neighbors(s, a):
				var key := "%d-%d" % [mini(a.uid, n.uid), maxi(a.uid, n.uid)]
				if done.has(key): continue
				done[key] = true
				if Sim.partner(n, a, s): lines.append([centre.call(a), centre.call(n), Color(ECOL.get(a.def.element, "#ffffff")), 0.45])
	if lines.is_empty():
		_links.mesh = null; return
	var im := ImmediateMesh.new()
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for ln in lines:
		var a: Vector3 = ln[0]; var e: Vector3 = ln[1]
		var d := e - a
		var len := d.length()
		var side := Vector3(-d.z, 0, d.x).normalized() * 0.06
		var hgt := 0.35 + len * 0.18
		var N := 14
		for i in N:
			var t0 := float(i) / N; var t1 := float(i + 1) / N
			var p0 := a + d * t0 + Vector3(0, sin(t0 * PI) * hgt, 0)
			var p1 := a + d * t1 + Vector3(0, sin(t1 * PI) * hgt, 0)
			var col: Color = Color(ln[2], ln[3])
			for q in [[p0 - side, t0, 0.0], [p0 + side, t0, 1.0], [p1 + side, t1, 1.0], [p0 - side, t0, 0.0], [p1 + side, t1, 1.0], [p1 - side, t1, 0.0]]:
				im.surface_set_color(col); im.surface_set_uv(Vector2(q[1] * len, q[2])); im.surface_add_vertex(q[0])
	im.surface_end()
	_links.mesh = im

# ---------- pointer and cursor ----------
func set_hover(c: Vector2i) -> void:
	if c == hover: return
	hover = c
	if ctl and not ctl.st.is_empty(): _refresh_marks()

func set_cursor(c: Vector2i) -> void:
	cursor = c
	if ctl and not ctl.st.is_empty(): _refresh_marks()

func move_cursor(d: Vector2i) -> bool:
	if cursor.x < 0:
		cursor = Vector2i(gw / 2, gh / 2)
	else:
		var n := cursor + d
		if n.x < 0 or n.x >= gw or n.y < 0 or n.y >= gh: return false
		cursor = n
	_refresh_marks()
	return true

# the tile under a point of the screen, or (-1, -1)
func cell_at(cam: Camera3D, p: Vector2) -> Vector2i:
	var inv := global_transform.affine_inverse()
	var o := inv * cam.project_ray_origin(p)
	var d := (inv.basis * cam.project_ray_normal(p)).normalized()
	if absf(d.y) < 1e-4: return Vector2i(-1, -1)
	var t := (TOP - o.y) / d.y
	if t < 0: return Vector2i(-1, -1)
	var h := o + d * t
	var x := floori(h.x + gw / 2.0); var y := floori(h.z + gh / 2.0)
	if x < 0 or x >= gw or y < 0 or y >= gh: return Vector2i(-1, -1)
	return Vector2i(x, y)

# the building under a point of the screen (its model's box, nearest first), or 0
func building_at(cam: Camera3D, p: Vector2) -> int:
	var best := 0; var bd := INF
	var o := cam.project_ray_origin(p); var d := cam.project_ray_normal(p)
	for uid in models:
		var n: Node3D = models[uid].node
		var mi: MeshInstance3D = n.get_node("Model/Still")
		var inv := mi.global_transform.affine_inverse()
		var hit = mi.mesh.get_aabb().grow(0.02).intersects_ray(inv * o, (inv.basis * d).normalized())
		if hit != null:
			var dist := o.distance_to(mi.global_transform * hit)
			if dist < bd: bd = dist; best = uid
	return best

func is_over_board(cam: Camera3D, p: Vector2) -> bool:
	return cell_at(cam, p).x >= 0 or building_at(cam, p) != 0

# a tile's place on the screen (the tutorial's highlight and the controller's prompts)
func cell_screen(cam: Camera3D, c: Vector2i) -> Vector2:
	return cam.unproject_position(global_transform * Vector3(tx(c.x), TOP, tz(c.y)))

func building_screen(cam: Camera3D, uid: int) -> Vector2:
	var r = models.get(uid)
	if r == null: return Vector2.INF
	return cam.unproject_position(r.node.global_position + Vector3(0, 0.6, 0))

func mine_screen(cam: Camera3D) -> Vector2:
	return cam.unproject_position(_mine.global_position + Vector3(0, 1.0, 0))

# ---------- life ----------
func hop_spawners() -> void:
	if ctl == null: return
	var i := 0
	for b in ctl.side().placed:
		if b.def.kind == "spawner":
			_hops[b.uid] = -0.06 * i
			i += 1

func _process(dt: float) -> void:
	_t += dt
	var pulse := 0.5 + 0.5 * sin(_t * 4.0)
	for c in _glows:
		var m: MeshInstance3D = _glows[c]
		if m.visible: (m.material_override as ShaderMaterial).set_shader_parameter("pulse", pulse)
	for c in _sel.get_children(): c.scale.y = 1.0 + 0.5 * sin(_t * 5.0)
	if _ghost:
		_ghost.position.y = TOP + 0.12 + 0.05 * sin(_t * 3.0)
		BM.animate(_ghost, _t, calm)
	for uid in _waits: _waits[uid].position.y += sin(_t * 4.0) * 0.004
	if not calm:
		for g in _marks.get_children():
			if g.has_meta("bob"): g.rotation.y = _t * 1.5; g.position.y += sin(_t * 2.4 + g.get_meta("bob")) * 0.002
	for uid in models:
		var n: Node3D = models[uid].node
		BM.animate(n, _t, calm)
		var s := Vector3.ONE; var y := 0.0
		if _drops.has(uid):
			var k: float = _drops[uid] / 0.45
			_drops[uid] += dt
			if k >= 1.0: _drops.erase(uid)
			else:
				# falls in from above, squashes on landing and springs back
				if k < 0.45: y = (1.0 - k / 0.45) * 1.6; s = Vector3(0.9, 1.12, 0.9)
				else:
					var q := (k - 0.45) / 0.55
					var w := sin(q * PI * 2.0) * (1.0 - q)
					s = Vector3(1 + w * 0.16, 1 - w * 0.22, 1 + w * 0.16)
		if _pops.has(uid):
			var k: float = _pops[uid] / 0.4
			_pops[uid] += dt
			if k >= 1.0: _pops.erase(uid)
			else: s *= 1.0 + sin(k * PI) * 0.18
		if _hops.has(uid):
			var t: float = _hops[uid]
			_hops[uid] += dt
			if t >= 0.0:
				var k := t / 0.35
				if k >= 1.0: _hops.erase(uid)
				else:
					var h := sin(k * PI)
					s *= Vector3(1 + h * 0.06, 1 + h * 0.14, 1 + h * 0.06)
					y += h * 0.12
		if calm: s = Vector3.ONE; y = 0.0 if not _drops.has(uid) else y
		n.scale = s
		n.position.y = TOP - 0.02 + y

# ---------- bursts (dust, sparkles, coins) ----------
static var _puff_mat: Material
static var _spark_mat: Material
func burst(p: Vector3, kind: String) -> void:
	if calm and kind != "place": return
	if _puff_mat == null:
		_puff_mat = _particle_mat("res://godot/battle/textures/puff.png", false)
		_spark_mat = _particle_mat("res://godot/battle/textures/glow.png", true)
	var cp := CPUParticles3D.new()
	cp.one_shot = true; cp.explosiveness = 0.95; cp.emitting = false
	cp.local_coords = false
	var qm := QuadMesh.new(); qm.size = Vector2(0.5, 0.5)
	cp.mesh = qm
	cp.position = p
	match kind:
		"place", "sell", "unlock":
			cp.amount = 14 if kind != "unlock" else 6
			cp.lifetime = 0.9
			cp.material_override = _puff_mat
			cp.direction = Vector3(0, 1, 0); cp.spread = 80.0
			cp.initial_velocity_min = 0.8; cp.initial_velocity_max = 1.8
			cp.gravity = Vector3(0, -0.6, 0)
			cp.damping_min = 1.5; cp.damping_max = 2.5
			cp.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE; cp.emission_sphere_radius = 0.35
			cp.scale_amount_min = 0.6; cp.scale_amount_max = 1.3
			cp.color = Color("#d9cbb0") if kind != "sell" else Color("#a89f95")
			var g := Gradient.new(); g.set_color(0, Color(1, 1, 1, 0.75)); g.set_color(1, Color(1, 1, 1, 0.0)); cp.color_ramp = g
			var sc := Curve.new(); sc.add_point(Vector2(0, 0.5)); sc.add_point(Vector2(1, 1.6)); cp.scale_amount_curve = sc
		"upgrade", "coins":
			cp.amount = 22
			cp.lifetime = 0.8
			cp.material_override = _spark_mat
			cp.direction = Vector3(0, 1, 0); cp.spread = 60.0
			cp.initial_velocity_min = 1.5; cp.initial_velocity_max = 3.2
			cp.gravity = Vector3(0, -5.0, 0)
			cp.scale_amount_min = 0.15; cp.scale_amount_max = 0.35
			cp.color = Color("#ffd86a")
			var g2 := Gradient.new(); g2.set_color(0, Color(1, 1, 0.9, 1)); g2.set_color(1, Color(1, 0.7, 0.2, 0)); cp.color_ramp = g2
	add_child(cp)
	cp.emitting = true
	get_tree().create_timer(cp.lifetime + 0.3).timeout.connect(cp.queue_free)

static func _particle_mat(path: String, add: bool) -> Material:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	if add: m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.vertex_color_use_as_albedo = true
	m.albedo_texture = load(path)
	m.no_depth_test = false
	return m
