# The console's map of the lane (the RTS minimap): the battlefield seen from above, filling its frame, with your base and its
# buildings, both great towers as they stand (their upgrades, their damage, their life), every unit in its side's colour, a glow where the two
# armies meet, and the camera's view as a box on the ground. Click or drag on it to move the camera there. Reads the
# battle and the camera; changes neither but the camera's pan. The map itself never turns: once the player has turned the view, a
# compass comes up in its empty corner, its needle the way the usual view looks, and a press on it goes back there.
#
# Reading it: yours are round shields, theirs are spearheads, so the side never hangs on colour alone; wings mean it
# flies; the bigger the body, the bigger the mark; a crown marks a champion and the last boss himself.
#
# Its cost: the ground and the towers are pictures, taken again only when what they show changes (map_pictures.gd). The
# units are drawn again on each battle tick, not each frame, all out of one picture (textures/map/marks.svg).
extends Control

signal usual_pressed          # the compass: back to the usual view

const L := preload("res://godot/battle/battle_lane.gd")
const Board := preload("res://godot/battle_ui/base_board.gd")
const Sim := preload("res://godot/sim/sim.gd")
const UI := preload("res://godot/battle_ui/ui_skin.gd")
const Keys := preload("res://godot/battle_ui/keys.gd")
const Pictures := preload("res://godot/battle_ui/map_pictures.gd")
const ICON := preload("res://godot/battle_ui/shaders/map_icon.gdshader")
const MARKS := preload("res://godot/battle_ui/textures/map/marks.svg")
const CELL := 64.0
const AS_BIG := [1.0, 1.16]     # the two sides' marks look the same size: a spearhead fills less of its box than a shield
const MARK := {"foot": 0, "wing": 2, "crown": 4, "shadow": 5, "glow": 6, "ring": 7}   # foot and wing: + the side
const WIDE := 1.3             # the map shows the ground this much wider across the lane than along it: room for the armies
const STILL := 0.6            # seconds the base must stay as it is before its picture is taken again (a building lands first)
const HURT := 0.45            # seconds a tower's hit shows

var ctl
var view:                     # battle_view.gd
	set(v):
		view = v
		if pictures: pictures.view = v
var calm := false             # Accessibility: Calm effects
var pictures: Node
var _ground: TextureRect
var _base: Control            # your buildings
var _glow: Control            # and over them those whose big bonus just went off (strike)
var _struck := []             # [side, their uids, the colour]
var _glow_tw: Tween
var _marks: Control           # towers, front, units
var _box: Control             # the camera's view
var compass: Button           # shows while the view is turned
var _towers: Array = []       # a TextureRect a side
var _drag := false
var _t := 0.0
var _xf := Transform2D()
var _k := 1.0                 # pixels to a metre along the lane
var _fit_key := []
var _seen := ""               # what the ground's picture shows, and
var _due := -1.0              # how long until it is taken again (-1: it is up to date)
var _due_check := 0.0
var _clock := -1.0
var _picked := -1                  # the unit ringed on the map as it was last drawn
var _cam_seen := []
var _hp := [-1.0, -1.0]
var _hurt := [0.0, 0.0]
var _front := PackedFloat32Array()   # where the armies meet in each strip of the lane, eased
var _front_a := 0.0

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	clip_contents = true
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	pictures = Pictures.new(); pictures.name = "Pictures"; add_child(pictures); pictures.view = view
	_ground = TextureRect.new(); _ground.name = "Ground"; _ground.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; _lay(_ground)
	if pictures.painted: _ground.texture = pictures.painted.get_texture()
	_base = Control.new(); _base.name = "Base"; _lay(_base); _base.draw.connect(_draw_base)
	_glow = Control.new(); _glow.name = "Struck"; _lay(_glow); _glow.draw.connect(_draw_struck); _glow.visible = false
	for i in 2:
		var t := TextureRect.new(); t.name = "Tower%d" % i; t.mouse_filter = Control.MOUSE_FILTER_IGNORE
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		var tm := ShaderMaterial.new(); tm.shader = ICON; t.material = tm
		if pictures.tower_vp.size(): t.texture = pictures.tower_vp[i].get_texture()
		add_child(t); _towers.append(t)
	_marks = Control.new(); _marks.name = "Marks"; _lay(_marks); _marks.draw.connect(_draw_marks)
	_box = Control.new(); _box.name = "View"; _lay(_box); _box.draw.connect(_draw_view)
	compass = Button.new(); compass.name = "Compass"; compass.flat = true; compass.visible = false; compass.focus_mode = Control.FOCUS_NONE
	compass.tooltip_text = "Usual view (%s)" % Keys.label("ResetView")
	for s in ["normal", "hover", "pressed"]: compass.add_theme_stylebox_override(s, StyleBoxEmpty.new())
	compass.draw.connect(_draw_compass)
	compass.pressed.connect(func(): usual_pressed.emit())
	add_child(compass)

func _lay(c: Control) -> void:
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(c)

func _process(dt: float) -> void:
	if not is_visible_in_tree() or ctl == null or ctl.st.is_empty(): return
	_t += dt
	_fit()
	_watch_ground(dt)
	var st: Dictionary = ctl.st
	var lively := false
	for i in 2:
		var sd = st.sides[i]
		if view: pictures.take_tower(i, view.field.towers[i])
		if _hp[i] >= 0.0 and sd.towerHp < _hp[i] - 0.5: _hurt[i] = HURT
		_hp[i] = float(sd.towerHp)
		if _hurt[i] > 0.0:
			_hurt[i] = maxf(0.0, _hurt[i] - dt); lively = true
			(_towers[i].material as ShaderMaterial).set_shader_parameter("flash", 0.0 if calm else _hurt[i] / HURT)
	# the marks: on each tick of the battle, and each frame only while something on the map itself moves
	var clock: float = st.round * 1000.0 + st.t + (0.5 if st.phase == "combat" else 0.0)
	if clock != _clock or lively or ctl.sel_unit >= 0 or _picked >= 0 or _front_a > 0.0 and st.phase != "combat":
		_clock = clock; _picked = ctl.sel_unit
		_find_front(st, dt)
		_marks.queue_redraw()
	if view and view.camera:
		var seen := [view.camera.global_transform, view.camera.inset, get_viewport_rect().size]
		if seen != _cam_seen:
			_cam_seen = seen; _box.queue_redraw()
			compass.visible = absf(view.camera._turn) > 0.03; compass.queue_redraw()

# ---------- where things are ----------
# the ground the map has to show: your base, the road from tower to tower
func _ground_points() -> Array:
	var n: int = ctl.players()
	var b: Rect2 = Board.row_box(n) if n > 1 else Board.world_box()      # every player's base
	var lh: float = (view.field.lane_half if view else L.LANE_HALF) * L.SZ + 0.8
	return [b.position, Vector2(b.end.x, b.position.y), b.end, Vector2(b.position.x, b.end.y),
		Vector2(L.TOWER_X[0], -lh), Vector2(L.TOWER_X[0], lh), Vector2(_tower_x(1) + 1.6, -lh), Vector2(_tower_x(1) + 1.6, lh)] + _bulge(lh)

# a split lane's swing out between the towers
func _way() -> L.Way: return view.way if view else L.Way.new()
func _bulge(lh: float) -> Array:
	var g := _way().wide; var out := []
	if g: for x in [L.TOWER_X[0] + _way().full, _tower_x(1) - _way().full]: for sd in [-1, 1]: out.append(Vector2(x, sd * (lh + g)))
	return out
func _at(u) -> Vector2: return to_map(L.wx(float(u.pos)), _way().z(float(u.pos), float(u.lat)))

func _tower_x(i: int) -> float: return L.TOWER_X[0] if i == 0 else (view.field.foe_x if view else L.TOWER_X[1])
func _len() -> float: return ctl.st.get("laneLen", L.LEN)

# the lane runs from the bottom left up to the top right, as the camera shows it, turned by whatever fits the frame best
func _fit() -> void:
	var pts := _ground_points()
	var key := [size, pts]
	if key == _fit_key: return
	_fit_key = key
	var pad := Vector4(5, 13, 5, 5) * size.y / 172.0       # left, top (the enemy's tower stands up), right, bottom
	var room := size - Vector2(pad.x + pad.z, pad.y + pad.w)
	_k = 0.0
	for a in range(16, 40, 2):
		var turn := Transform2D(deg_to_rad(-a), Vector2.ZERO) * Transform2D(0.0, Vector2(1, WIDE), 0.0, Vector2.ZERO)
		var lo := Vector2(INF, INF); var hi := -lo
		for p in pts: var q: Vector2 = turn * p; lo = lo.min(q); hi = hi.max(q)
		var k := minf(room.x / (hi.x - lo.x), room.y / (hi.y - lo.y))
		if k <= _k: continue
		_k = k
		_xf = Transform2D(0.0, Vector2(k, k), 0.0, Vector2(pad.x, pad.y) + room / 2.0 - (lo + hi) / 2.0 * k) * turn
	pictures.lay(size, _xf.affine_inverse())
	var h := size.y * 0.235
	for i in 2:
		var t: TextureRect = _towers[i]
		t.size = Vector2(h * Pictures.TOWER_PX.x / Pictures.TOWER_PX.y, h)
		t.position = to_map(_tower_x(i), 0) - Vector2(t.size.x / 2, h * 0.88)
		(t.material as ShaderMaterial).set_shader_parameter("line", size.y / 172.0 * 1.4)
	compass.size = Vector2(1, 1) * size.y * 0.26; compass.position = Vector2(1, 1) * size.y * 0.02
	_seen = ""; _glow.queue_redraw()
	_clock = -1.0; _cam_seen = []

func to_map(x: float, z: float) -> Vector2:
	return _xf * Vector2(x, z)

func to_world(p: Vector2) -> Vector3:
	var q := _xf.affine_inverse() * p
	return Vector3(q.x, 0, q.y)

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		_drag = e.pressed
		if e.pressed: _move_camera(e.position)
		accept_event()
	elif e is InputEventMouseMotion and _drag:
		_move_camera(e.position); accept_event()
	elif e is InputEventScreenTouch and e.pressed:
		_move_camera(e.position); accept_event()
	elif e is InputEventScreenDrag:
		_move_camera(e.position); accept_event()

func _move_camera(p: Vector2) -> void:
	if view == null or view.camera == null: return
	view.camera.centre_on(to_world(p))

# ---------- the ground's picture ----------
func _watch_ground(dt: float) -> void:
	if view == null: return
	_due_check -= dt
	if _due_check <= 0.0: _due_check = 0.1; _look_at_base()
	if _due < 0.0: return
	_due -= dt
	if _due < 0.0: pictures.take_ground(_k * 2.0)

func _look_at_base() -> void:
	var now := "%d|%d|%s" % [view.field.get_instance_id(), view.field._seed, view.field.teams]
	for p in ctl.players():
		var s = ctl.st.sides[2 * p] if ctl.players() > 1 else ctl.side()
		now += "|%d|%s" % [s.unlocked.size(), s.mine]
		for b in s.placed: now += "|%d.%d.%s.%d.%d.%d" % [b.uid, b.level, b.path, b.x, b.y, b.rot]
	if now != _seen:
		_due = STILL if _seen != "" else 0.1
		_seen = now
		_base.queue_redraw()

# ---------- where the armies meet ----------
# the lane in STRIPS strips along it, each cut in BINS: the front in a strip is the cut with the fewest units on the wrong side
# of it, the middle of the gap when there is one. A strip hears its neighbours, so the line bends without tearing
const STRIPS := 5
const EACH := 3              # of a split lane: this many for every lane, and none hears another lane
const BINS := 34
var _count := PackedFloat32Array()
func _find_front(st: Dictionary, dt: float) -> void:
	var split := _way().gap > 0.0
	var many: int = EACH * _way().lanes if split else STRIPS
	var goal := PackedFloat32Array(); goal.resize(many)
	var both := [0, 0]
	if st.phase == "combat":
		_count.resize(many * BINS * 2); _count.fill(0.0)
		var lh: float = st.get("laneHalf", L.LANE_HALF)
		for u in st.units:
			if u.dead: continue
			var y := clampi(int((u.lat / lh * 0.5 + 0.5) * many), 0, many - 1)
			var x := clampi(int(u.pos * BINS / _len()), 0, BINS - 1)
			_count[(int(u.side) * many + y) * BINS + x] += 1.0
			both[int(u.side)] += 1
	var on: bool = both[0] > 0 and both[1] > 0
	_front_a = move_toward(_front_a, 1.0 if on else 0.0, dt * 3.0)
	if not on: return
	var row := PackedFloat32Array(); row.resize(BINS)      # theirs less yours, bin by bin
	for y in many:
		var wrong := 0.0
		for x in BINS:
			var mine := 0.0; var foe := 0.0
			for o in many:
				if split and o / EACH != y / EACH: continue
				var w: float = [1.0, 0.5, 0.2, 0.1, 0.05][absi(o - y)]
				mine += _count[o * BINS + x] * w; foe += _count[(many + o) * BINS + x] * w
			row[x] = foe - mine; wrong += mine
		var best := wrong; var a := 0; var b := 0
		for x in BINS:
			wrong += row[x]
			if wrong < best - 1e-4: best = wrong; a = x + 1; b = x + 1
			elif wrong < best + 1e-4 and b == x: b = x + 1
		goal[y] = clampf((a + b) * _len() / 2.0 / BINS, 0.0, _len())
	if _front.size() != many or _front_a < 0.05: _front = goal
	var ease := 1.0 - exp(-dt * 4.0)
	for y in many: _front[y] = lerpf(_front[y], goal[y], ease)

# ---------- drawing ----------
func _put(cell: int, at: Vector2, s: float, col := Color.WHITE) -> void:
	_marks.draw_texture_rect_region(MARKS, Rect2(at - Vector2(s, s) / 2.0, Vector2(s, s)), Rect2(cell * CELL, 0, CELL, CELL), col)

func _draw_marks() -> void:
	if ctl == null or ctl.st.is_empty(): return
	var st: Dictionary = ctl.st
	var e := size.y / 172.0
	var cols := [UI.side_col(0).lightened(0.12), UI.side_col(1).lightened(0.12)]
	if _front_a > 0.0: _draw_front(st, cols, e)
	# co-op: your team's units each in their player's colour
	var team: Array = range(ctl.players()).map(func(p): return Color(L.player_col(p)).lightened(0.12)) if ctl.players() > 1 else []
	var col := func(u) -> Color: return cols[1] if u.side else (cols[0] if team.is_empty() or u.giant else team[u.owner >> 1])
	# the towers' life, under their feet
	for i in 2:
		var sd = st.sides[i]
		var f: float = clampf(float(sd.towerHp) / maxf(1.0, float(sd.towerMaxHp)), 0, 1)
		var r := Rect2(to_map(_tower_x(i), 0) + Vector2(-13, 6) * e, Vector2(26, 4) * e)
		_marks.draw_rect(r.grow(1.2 * e), Color("#140c10"))
		_marks.draw_rect(Rect2(r.position, Vector2(r.size.x * f, r.size.y)), UI.hp_grad(i)[1])
		_marks.draw_rect(Rect2(r.position, Vector2(r.size.x * f, r.size.y * 0.4)), UI.hp_grad(i)[0])
		if _hurt[i] > 0.0: _put(MARK.ring, to_map(_tower_x(i), 0), (34 + 14 * (1.0 - _hurt[i] / HURT)) * e, Color(cols[1 - i].lightened(0.4), _hurt[i] / HURT))
	if st.has("giant") and st.giant.asleep:   # how much of his health each side has taken, round him
		var p := to_map(L.wx(st.giant.pos), 0); var rr := 9.0 * e
		_marks.draw_circle(p, rr + 1.4 * e, Color("#140c10")); _marks.draw_circle(p, rr, Color("#4a3f4e")); _marks.draw_circle(p, rr * 0.6, Color("#a39c92"))
		for i in 2:
			var part: float = clampf(st.giant.dealt[i] / st.giant.max, 0.0, 1.0)
			if part > 0.0: _marks.draw_arc(p, rr * 0.8, PI / 2, PI / 2 + (TAU if i == 0 else -TAU) * part, 24, cols[i], rr * 0.4)
	if st.get("cart") != null and st.cart.up: _draw_cart(st, cols, e)
	if st.has("blade") and st.blade.by == null: _draw_blade(st, e)
	# The Outpost: a flag at the middle of the lane, in its holder's colour
	if st.has("outpost"):
		var at := to_map(L.wx(st.laneLen / 2.0), 0); var k := 1.25 * e
		var c: Color = Color("#efe4c8") if st.outpost.team < 0 else cols[st.outpost.team]
		for ink in [2.4 * e, 0.0]:
			_marks.draw_rect(Rect2(at + Vector2(-5, -11) * k, Vector2(1.6, 17) * k).grow(ink * 0.5), Color("#140c10") if ink > 0 else Color("#fff4d0"))
			var f := PackedVector2Array([at + Vector2(-3.4, -11) * k, at + Vector2(8, -11) * k, at + Vector2(5, -7) * k, at + Vector2(8, -3) * k, at + Vector2(-3.4, -3) * k])
			if ink > 0: f.append(f[0]); _marks.draw_polyline(f, Color("#140c10"), ink, true)
			else: _marks.draw_colored_polygon(f, c)
	# units: those on foot, then those in the air over their shadows, then whoever wears a crown
	var air := []
	var crowned := []
	var dot := 8.6 * e
	var headsman = st.get("headsman")
	for u in st.units:
		if u.dead: continue
		if u.lord or u.blade or u.champion and not u.piece or is_same(u, headsman): crowned.append(u); continue
		if u.flying: air.append(u); continue
		_put(int(u.side), _at(u), dot * _bulk(u) * AS_BIG[int(u.side)], col.call(u))
	for u in air:
		var p := _at(u)
		_put(MARK.shadow, p + Vector2(0, 2) * e, dot * 1.1)
		_put(MARK.wing + int(u.side), p - Vector2(0, 3) * e, dot * 1.62 * _bulk(u), col.call(u))
	for u in crowned:
		var p := _at(u)
		var s := dot * (2.5 if u.lord else (1.5 if u.champion and not u.blade else 1.9))
		var body := (MARK.wing if u.flying else MARK.foot) + int(u.side)
		if u.lord: _put(MARK.glow, p, s * 2.2, Color(1.0, 0.45, 0.12, 0.8))
		_put(body, p, s * (1.4 if u.flying else 1.0), col.call(u))
		_put(MARK.crown, p - Vector2(0, s * 0.55), s * 0.8)
	# the unit you picked
	if ctl.sel_unit >= 0:
		for u in st.units:
			if int(u.id) != ctl.sel_unit or u.dead: continue
			_put(MARK.ring, _at(u), dot * 2.6 * maxf(1.0, _bulk(u)) + (0.0 if calm else sin(_t * 6) * 1.2 * e), Color("#ffe89a"))
	# ability flashes: a ring where one fires
	for f in st.fx:
		if f.get("k") == "ab" and f.get("pos") != null:
			var a := clampf(float(f.t) * 3.0, 0, 0.9)
			_put(MARK.glow, _at(f), dot * 2.6, Color(1, 0.9, 0.55, a * 0.7))

# the Golden Blade while nobody holds it: in the lane, or while you build before the tower of whose unit brings it
func _draw_blade(st: Dictionary, e: float) -> void:
	var b: Dictionary = st.blade
	var p: float = b.pos if b.own < 0 else (5.0 if st.sides[b.own].team == 0 else st.laneLen - 5.0)
	var at := to_map(L.wx(p), b.lat if b.own < 0 else 0.0); var k := 1.35 * e
	for q in [[3.4 * e, Color("#140c10")], [0.0, Color("#ffd34f")]]:
		for w in [[Vector2(0, 7), Vector2(0, -12), 2.8], [Vector2(-4.5, 2.5), Vector2(4.5, 2.5), 2.2]]:   # its point up and a little over, a guard low down
			_marks.draw_line(at + w[0].rotated(0.7) * k, at + w[1].rotated(0.7) * k, q[1], w[2] * k + q[0], true)

# the Siege Cart, in the colour of who pushes it, with a point the way it goes
func _draw_cart(st: Dictionary, cols: Array, e: float) -> void:
	var lead: int = st.cart.lead if st.phase == "combat" else -1
	var at := to_map(L.wx(st.cart.pos), 0); var d := (to_map(L.wx(st.cart.pos) + 1.0, 0) - at).normalized(); var s := Vector2(-d.y, d.x)
	var box := func(k: float) -> PackedVector2Array: return PackedVector2Array([at - (d * 7.5 + s * 5.0) * k * e, at + (d * 7.5 - s * 5.0) * k * e, at + (d * 7.5 + s * 5.0) * k * e, at + (-d * 7.5 + s * 5.0) * k * e])
	_marks.draw_colored_polygon(box.call(1.35), Color("#140c10")); _marks.draw_colored_polygon(box.call(1.0), Color("#e8dcc0") if lead < 0 else cols[lead])
	if lead >= 0:
		var w := d * (1.0 if lead == 0 else -1.0)
		for q in [[1.5, Color("#140c10")], [1.0, cols[lead]]]: _marks.draw_colored_polygon(PackedVector2Array([at + w * (10.5 * e) - s * 6.0 * e * q[0], at + w * (10.5 + 7.0 * q[0]) * e, at + w * (10.5 * e) + s * 6.0 * e * q[0]]), q[1])

# your buildings: each a block in your colour, in its own shape, with an ink line round it. In co-op every player's, in theirs
func _draw_base() -> void:
	if ctl == null or ctl.st.is_empty(): return
	var n: int = ctl.players()
	for p in n:
		var side = ctl.st.sides[2 * p]
		_draw_one(_base, side.placed, _from(p), Color(L.player_col(p)) if n > 1 else UI.side_col(0).lightened(0.18))

func _from(p: int) -> Transform2D:
	var n: int = ctl.players()
	return Transform2D(PI / 2 if n > 1 else 0.0, _flat(Board.world_pos(p, n)))

# a big bonus went off (bonus_signs.gd): its buildings light up here too, since a fight seldom has the base in view
func strike(side, uids: Array, col: Color) -> void:
	if calm or uids.is_empty(): return
	_struck = [side, uids, col.lightened(0.35)]
	_glow.visible = true; _glow.modulate.a = 1.0
	_glow.queue_redraw()
	if _glow_tw: _glow_tw.kill()
	_glow_tw = create_tween()
	_glow_tw.tween_interval(0.5)
	_glow_tw.tween_property(_glow, "modulate:a", 0.0, 0.8)
	_glow_tw.tween_callback(_glow.hide)

func _draw_struck() -> void:
	if _struck.is_empty() or ctl == null or ctl.st.is_empty(): return
	_draw_one(_glow, _struck[0].placed.filter(func(b): return _struck[1].has(b.uid)), _from(_struck[0].idx / 2), _struck[2])

func _flat(v: Vector3) -> Vector2: return Vector2(v.x, v.z)

# from: a place on that board, in metres from its middle, to the ground
func _draw_one(on: Control, placed: Array, from: Transform2D, col: Color) -> void:
	var mid := Vector2(Sim.C("gridW") - 1, Sim.C("gridH") - 1) / 2.0
	var e := size.y / 172.0
	var quad := func(tile: Vector2, x0: float, y0: float, x1: float, y1: float) -> PackedVector2Array:
		var out := PackedVector2Array()
		for q in [Vector2(x0, y0), Vector2(x1, y0), Vector2(x1, y1), Vector2(x0, y1)]:
			var w: Vector2 = from * ((tile - mid + q) * Board.BASE_S)
			out.append(to_map(w.x, w.y))
		return out
	var block := func(q: PackedVector2Array, c: Color):
		on.draw_colored_polygon(q, c)
		q.append(q[0]); on.draw_polyline(q, c, 0.8, true)      # smooths its edges
	for step in 2:
		for b in placed:
			var tiles: Array = Sim.tilesOf(b)
			for t in tiles:
				if step == 0:
					var ink: float = 0.5 + 0.9 * e / _k / Board.BASE_S
					block.call(quad.call(Vector2(t), -ink, -ink, ink, ink), Color("#140c12"))
					continue
				# a hair inside its tile where the building ends, flush with its next tile where it goes on
				var g := 0.44
				var x0 := -0.51 if tiles.has(t + Vector2i.LEFT) else -g; var x1 := 0.51 if tiles.has(t + Vector2i.RIGHT) else g
				var y0 := -0.51 if tiles.has(t + Vector2i.UP) else -g; var y1 := 0.51 if tiles.has(t + Vector2i.DOWN) else g
				block.call(quad.call(Vector2(t), x0, y0, x1, y1), col)

static func _bulk(u) -> float:
	return 1.7 if u.nth > 0 else 2.2 if u.giant else clampf(u.rad, 0.8, 1.7)      # (nth: a Stone Titan)

# the ground each army holds, in its colour, up to a bright line where they meet
func _draw_front(st: Dictionary, cols: Array, e: float) -> void:
	var lh: float = st.get("laneHalf", L.LANE_HALF) * L.SZ + 0.6
	var way := _way(); var n := _front.size()
	# a line across the lane, or one across each of them
	var each: int = n / way.lanes
	for k in way.lanes:
		var i0 := k * each; var i1 := i0 + each; var sd := way.side(k)
		var line := PackedVector2Array(); var backs := [PackedVector2Array(), PackedVector2Array()]
		var spot := func(pos: float, z: float) -> Vector2: return to_map(L.wx(pos), z + sd * way.out(L.wx(pos)))
		for i in range(i0, i1 + 1):
			var f := _front[i0] if i == i0 else (_front[i1 - 1] if i == i1 else (_front[i - 1] + _front[i]) / 2.0)
			f = clampf(f, 1.0, _len() - 1.0)      # almost at a tower the ground behind it is too thin to draw
			var z := (float(i) / n * 2.0 - 1.0) * lh
			if i == i0 and k > 0: z += 0.6      # its edge at a gap
			elif i == i1 and k < way.lanes - 1: z -= 0.6
			line.append(spot.call(f, z))
			backs[0].append(spot.call(maxf(0.0, f - 26.0), z)); backs[1].append(spot.call(minf(_len(), f + 26.0), z))
		for side in 2:
			var near := Color(cols[side], 0.42 * _front_a); var far := Color(cols[side], 0.0)
			for i in line.size() - 1:
				_marks.draw_polygon(PackedVector2Array([line[i], line[i + 1], backs[side][i + 1], backs[side][i]]), PackedColorArray([near, near, far, far]))
		_marks.draw_polyline(line, Color(0.08, 0.04, 0.05, 0.5 * _front_a), 4.0 * e, true)
		_marks.draw_polyline(line, Color(1.0, 0.95, 0.78, 0.9 * _front_a), 1.6 * e, true)

# the camera's view: where the screen's corners (above the console) meet the ground, its corners drawn heavier
func _draw_view() -> void:
	if view == null or view.camera == null: return
	var cam = view.camera
	var vs := get_viewport().get_visible_rect().size
	var top: float = vs.y * cam.inset.x
	var bot: float = vs.y * (1.0 - cam.inset.y)
	var pts := PackedVector2Array()
	for sp in [Vector2(0, top), Vector2(vs.x, top), Vector2(vs.x, bot), Vector2(0, bot)]:
		var g: Vector3 = cam._ground_at(sp)
		if g == Vector3.INF: g = cam._ground_at(Vector2(sp.x, lerpf(top, bot, 0.5)))
		if g == Vector3.INF: return
		pts.append(to_map(g.x, g.z))
	var e := size.y / 172.0
	_box.draw_colored_polygon(pts, Color(1, 0.97, 0.85, 0.07))
	var o := pts.duplicate(); o.append(pts[0])
	_box.draw_polyline(o, Color(0.06, 0.03, 0.04, 0.45), 3.0 * e, true)
	_box.draw_polyline(o, Color(1, 0.95, 0.8, 0.55), 1.0 * e, true)
	for i in 4:
		var a := pts[i].move_toward(pts[(i + 3) % 4], 9.0 * e); var b := pts[i].move_toward(pts[(i + 1) % 4], 9.0 * e)
		_box.draw_polyline(PackedVector2Array([a, pts[i], b]), Color(0.06, 0.03, 0.04, 0.7), 4.4 * e, true)
		_box.draw_polyline(PackedVector2Array([a, pts[i], b]), Color("#ffe9b0"), 2.2 * e, true)

func _draw_compass() -> void:
	var e := size.y / 172.0
	var c := compass.size / 2.0; var r := c.x * 0.82
	compass.draw_circle(c, r + 2.0 * e, Color("#140c10"), true, -1.0, true)
	compass.draw_circle(c, r, Color("#4a3626") if compass.is_hovered() else Color("#2b1f1c"), true, -1.0, true)
	compass.draw_arc(c, r, 0, TAU, 40, Color("#d9a441"), 1.8 * e, true)
	compass.draw_set_transform(c, view.camera._turn)
	var up := PackedVector2Array([Vector2(0, -0.74) * r, Vector2(0.27, 0) * r, Vector2(-0.27, 0) * r])
	var down := PackedVector2Array([Vector2(0, 0.74) * r, Vector2(-0.27, 0) * r, Vector2(0.27, 0) * r])
	compass.draw_colored_polygon(up, Color("#ffe9b0")); compass.draw_colored_polygon(down, Color("#8a6a48"))
