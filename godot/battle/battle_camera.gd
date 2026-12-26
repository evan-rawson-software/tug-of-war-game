# The battle camera ("Lanewatch"): frames the lane (both towers in view, the lane running from the
# bottom left up to the top right, your tower at the bottom), and lets the player look around as in an RTS: WASD or the
# arrow keys, the mouse at the screen's edge, a drag (left or middle button, one finger) and the right stick
# (tow_look_x / tow_look_y) pan; wheel or pinch zooms toward the pointer; look_at_base, look_at and reset_view jump. The
# view stays over the lane. Two framings: the battle view (the whole lane) and the build view (your base end), with a
# smooth glide between them (set_build_view).
# It turns all the way round what the middle of the view shows (turn): a right drag, the [ and ] keys held, two fingers
# twisting, or the right stick with LT (tow_view) held. The player's angle stays until reset_view: settle_view frames the
# lane or the base again as seen from there. All else here (the fits, pan, the limits) is reckoned as if it weren't turned.
# The keys and the edge work only while the screen that owns the camera says so (keys, arrows), and follow Settings >
# Controls (GameSettings.controls: edge_pan, camera_speed).
extends Camera3D

const L := preload("res://godot/battle/battle_lane.gd")
const EL := deg_to_rad(50.0)       # how far the camera looks down (the framing)
const EL_CLOSE := deg_to_rad(36.0) # zoomed right in it looks along the lane more, like a game camera
const FOV := 32.0
const HUD := Vector2(70.0, 240.0) / 1080.0   # the battle HUD's share of the screen at the top and the bottom (battle_hud.gd sets inset to it)
const ZOOM_MIN := 0.22
const ZOOM_MAX := 1.3
const DRAG_PX := 12.0              # how far a press may move (pixels at 1080p) and still be a click; a finger half as far again
const GLIDE := 0.9                 # seconds from one framing to the other
const TURN_PX := 0.0045            # radians a pixel of a right drag turns (at 1080p): 90 degrees in a third of the screen's height
const TURN_RATE := 1.9             # radians a second, by key or stick
const TURN_MAX := 5.0              # and the fastest it swings by itself (Home)
const TURN_HOME := 0.09            # let go this near the usual angle, it goes there
const TWIST := 0.16                # two fingers turn this far before the view does: a pinch isn't quite straight
const WIDE_MAX := 1.45             # seen along the lane, a framing goes no further off than this: the units would be specks

var lane_half := L.LANE_HALF
var foe_x: float = L.TOWER_X[1]    # where the enemy's tower stands
var way := L.Way.new()             # where the lanes lie: two of them take more room halfway
var base_box := Rect2(-39.35, -4.35, 8.7, 8.7)   # (x, z) of the player's base; the build view frames it
var row := false                   # co-op: base_box holds a row of bases across the lane's end. The build view looks over them along the lane, and
                                   # the battle view has them in it
var build_k := 0.0                 # 0 battle view, 1 build view
var build_goal := 0.0
var zoom := 1.0                    # what the player asked for (smoothed into _zoom)
var moved := false                 # the player has moved the view since the last reset_view
var pan := Vector3.ZERO            # how far the player moved the view along the ground
var turn := 0.0                    # how far the player turned the view, radians; 0 the usual angle (smoothed into _turn)
var settled := 0.0                 # the turn the framings are made for
var calm := false                  # Accessibility > Calm effects: the view jumps back to the usual angle rather than swinging
var _zoom := 1.0
var _pan := Vector3.ZERO
var _turn := 0.0
var _turning := false              # the right button drags
var _keyed := false                # a key or the stick turns
var _view_held := false            # LT
var _twist := 0.0                  # how far two fingers have turned
var _twist_a := INF                # their angle
var _wholes := {}                  # _whole's answers
var _fit_battle := {}
var _fit_build := {}
var _aspect := 0.0
var _drag := false                 # a mouse button is down on the field
var dragging := false              # and has moved far enough to be a drag, not a click (kept until the next press)
var _drag_from := Vector2.ZERO
var _touches := {}
var _pinch_d := 0.0
var _look := Vector2.ZERO          # right stick, signed
# keys and the screen's edge
const EDGE_PX := 6.0               # how close to the edge the mouse pans (pixels at 1080p)
const CROSS := 1.5                 # seconds a held key takes to move the view by its own width
var keys := false                  # WASD and the edge pan (a menu, dialog or text field: off)
var arrows := false                # so do the arrow keys (off while they move a focus)
var edge_pan := true
var speed := 1.0
var _mouse := Vector2.INF          # where the mouse is; INF until it moves, after a touch or a stick, or outside
var _focused := true
var _edge_t := 0.0                 # how long it has been at the edge (the pan eases in)
# how much of the screen the HUD covers at the top (x) and the bottom (y), as fractions of its height: both framings fit
# the lane (or the base) into the part left between them, as an RTS keeps the map above its console
var inset := Vector2.ZERO

func set_inset(v: Vector2) -> void:
	if v.is_equal_approx(inset): return
	inset = v
	refit()

func _ready() -> void:
	fov = FOV
	near = 0.5
	far = 400.0
	refit()
	var gs := get_node_or_null("/root/GameSettings")
	if gs:
		var read := func(sec): if sec == "controls": edge_pan = gs.controls.edge_pan; speed = gs.controls.camera_speed / 100.0
		read.call("controls")
		gs.changed.connect(read)

# ---------- framing ----------
func _place(az: float, d: float, tgt: Vector3, el: float = EL) -> Transform3D:
	var pos := Vector3(tgt.x - cos(el) * cos(az) * d, tgt.y + sin(el) * d, tgt.z + cos(el) * sin(az) * d)
	return Transform3D(Basis.looking_at(tgt - pos, Vector3.UP), pos)

func _ndc(t: Transform3D, p: Vector3, aspect: float) -> Vector2:
	var q := t.affine_inverse() * p
	var th := tan(deg_to_rad(fov) / 2.0)
	return Vector2(q.x / -q.z / (th * aspect), q.y / -q.z / th)

func _fit_az(az: float, margin: Vector2, pts: Array, aspect: float, centre: bool) -> Dictionary:
	var tgt := Vector3(0, 0.6, 0)
	if centre:
		tgt = Vector3.ZERO
		for p in pts: tgt += p
		tgt /= pts.size()
	var d := 60.0
	var th := tan(deg_to_rad(fov) / 2.0)
	for it in 12:
		var t := _place(az, d, tgt)
		var lo := Vector2(9, 9); var hi := Vector2(-9, -9)
		for p in pts:
			var v := _ndc(t, p, aspect)
			lo = lo.min(v); hi = hi.max(v)
		# the free band between the HUD's top and bottom, in NDC (y up)
		var y_hi := 1.0 - 2.0 * inset.x; var y_lo := -1.0 + 2.0 * inset.y
		var c := (lo + hi) / 2.0 - Vector2(0, (y_hi + y_lo) / 2.0)
		var s := maxf((hi.x - lo.x) / 2.0 / margin.x, (hi.y - lo.y) / 2.0 / (margin.y * maxf(0.2, (y_hi - y_lo) / 2.0)))
		var hh := d * th; var hw := hh * aspect
		tgt += t.basis.x * c.x * hw + t.basis.y * c.y * hh
		d *= s
	return {"az": az, "d": d, "tgt": tgt}

# which way it looks at a battle on a screen this wide, with this much HUD over it: {az, el, fov}. The unit stage on the
# building sheets looks the same way (unit_stage_rig.gd), so a unit shows there as it does on the lane
static var _looks := {}
static func lane_look(aspect: float, hud := HUD) -> Dictionary:
	var key := [snappedf(aspect, 0.01), hud]
	if _looks.has(key): return _looks[key]
	var c := new()
	c.fov = FOV
	c.inset = hud
	c._fit(aspect)
	var out := {"az": c._fit_battle.az, "el": EL, "fov": FOV}
	c.free()
	_looks[key] = out
	return out

func refit() -> void:
	var sz := get_viewport().get_visible_rect().size if is_inside_tree() else Vector2(16, 9)
	_fit(sz.x / maxf(1.0, sz.y))

# what each framing has to show
func _battle_points() -> Array:
	var lw := 2 * (lane_half * L.SZ) + 1.2
	var pts := []
	for x in [L.TOWER_X[0] - 1.4, foe_x + 1.4]:
		for z in [-lw / 2, lw / 2]: pts.append(Vector3(x, 0, z))
	for x in [L.TOWER_X[0], foe_x]: pts.append(Vector3(x, 6.2, 0))
	if row:
		for z in [bases.position.y, bases.end.y]: pts.append(Vector3(bases.position.x + ROW_CUT, 0, z))
	if way.gap:
		for x in [L.TOWER_X[0] + way.full, foe_x - way.full]:
			for z in [-lw / 2 - way.wide, lw / 2 + way.wide]: pts.append(Vector3(x, 3.0 if z < 0.0 else 0.0, z))      # the far one's units clear of the counts under the round
	return pts

func _build_points() -> Array:
	var bp := []
	for x in [base_box.position.x, base_box.end.x]:
		for z in [base_box.position.y, base_box.end.y]: bp.append(Vector3(x, 0.6, z))
	if row:   # and room over them for the tower's price
		for z in [base_box.position.y, base_box.end.y]: bp.append(Vector3(base_box.end.x + ROW_OVER, 0.6, z))
		return bp
	bp.append(Vector3(base_box.position.x + 0.6, 2.0, base_box.end.y - 0.6))
	bp.append(Vector3(L.TOWER_X[0] + 1, 0, 0))
	return bp

# the bases themselves (base_box is what the build view makes room for: more, where the HUD is in the way)
var bases := Rect2()
const ROW_AZ := 0.0   # which way the build view looks at a row: a quarter turn from where it looks at one base, as the bases are turned
const ROW_CUT := 4.2               # metres of a row the battle view may cut off: the mines
const ROW_OVER := 3.0              # metres past a row that the build view leaves room for
func set_row(on: bool, r: Rect2) -> void: row = on; bases = r

func _fit(aspect: float) -> void:
	_aspect = aspect
	_wholes = {}
	var pts := _battle_points()
	_fit_battle = {}
	var a := 12
	while a <= 78:
		var f := _fit_az(deg_to_rad(a), Vector2(0.9, 0.84), pts, _aspect, false)
		if _fit_battle.is_empty() or f.d < _fit_battle.d: _fit_battle = f
		a += 6
	var bp := _build_points()
	_fit_build = {}
	if row: _fit_build = _fit_az(ROW_AZ, Vector2(0.96, 0.9), bp, _aspect, true); return
	a = 12
	while a <= 84:
		var f := _fit_az(deg_to_rad(a), Vector2(0.96, 0.9), bp, _aspect, true)
		if _fit_build.is_empty() or f.d < _fit_build.d: _fit_build = f
		a += 6

# the two framings seen from a turn: how many times as far off they stand (k), and how far along the ground their middle
# moves (at). [battle, build]
func _whole(by: float) -> Array:
	var a := wrapf(snappedf(by, 0.02), -PI, PI)
	if absf(a) < 0.01: return NOT_TURNED
	if _wholes.has(a): return _wholes[a]
	if _wholes.size() > 64: _wholes = {}
	var out := []
	for w in [[_fit_battle, Vector2(0.9, 0.84), _battle_points(), false], [_fit_build, Vector2(0.96, 0.9), _build_points(), true]]:
		var f := _fit_az(w[0].az + a, w[1], w[2], _aspect, w[3])
		var at := _middle(_place(f.az, f.d, f.tgt)) - _middle(_place(w[0].az, w[0].d, w[0].tgt))
		out.append({"k": maxf(1.0, f.d / w[0].d), "at": Vector3(at.x, 0, at.z)})
	_wholes[a] = out
	return out
const NOT_TURNED := [{"k": 1.0, "at": Vector3.ZERO}, {"k": 1.0, "at": Vector3.ZERO}]

func set_lane(h: float, x1: float, w := L.Way.new()) -> void:
	if is_equal_approx(h, lane_half) and is_equal_approx(x1, foe_x) and w.wide == way.wide: return
	lane_half = h; foe_x = x1; way = w
	refit()
	far_out = _far_off()

# how much further off it stands to show this whole lane than it would for solo's
var far_out := 1.0
func _far_off() -> float:
	if _fit_battle.is_empty(): refit()
	if not row and is_equal_approx(lane_half, L.LANE_HALF) and is_equal_approx(foe_x, L.TOWER_X[1]) and way.gap == 0.0: return 1.0
	var c := new()
	c.fov = fov; c.inset = inset; c.base_box = base_box
	c._fit(_aspect)
	var out: float = _fit_battle.d / c._fit_battle.d
	c.free()
	return out

# how many times as far off as in the usual battle view a turned camera stands: the haze and the shadows begin that much later
func further() -> float:
	if _turn == 0.0 or _fit_battle.is_empty(): return 1.0
	return lerpf(1.0, clampf(1.1 * _frame().d * _zoom / _fit_battle.d, 1.0, 3.0), smoothstep(0.0, 0.5, absf(wrapf(_turn, -PI, PI))))

func build_dist() -> float: return _fit_build.d
func set_base_box(r: Rect2) -> void:
	base_box = r
	refit()

func set_build_view(on: bool, instant := false) -> void:
	build_goal = 1.0 if on else 0.0
	if instant: build_k = build_goal

# back to the usual view: the framing, no pan, zoom or turn
func reset_view() -> void:
	turn = 0.0
	if calm: _turn = 0.0
	settle_view()

# back to the framing, no pan or zoom, but from the angle the player turned to
func settle_view() -> void:
	_settle(turn)
	zoom = 1.0; pan = Vector3.ZERO; moved = false

# makes the framings for another turn; what shows now stays, and glides from there
func _settle(a: float) -> void:
	if _fit_battle.is_empty(): refit()
	if a == settled: return
	var was := _frame()
	settled = a
	var now := _frame()
	_zoom *= was.d / now.d; _pan += was.tgt - now.tgt

# where the view is, to come back to; the player's angle stays as it is then
func place() -> Dictionary:
	return {"settled": settled, "zoom": zoom, "pan": pan, "moved": moved}

func come_back(to: Dictionary) -> void:
	_settle(to.settled)
	zoom = to.zoom; pan = to.pan; moved = to.moved

# turns the view round its middle, the camera swinging to the left seen from above (to the right: less than 0)
func turn_by(a: float) -> void:
	turn += a

# the turn is over: near the usual angle it goes there, and it is counted from there the short way round
func _turn_done() -> void:
	var t := wrapf(turn, -PI, PI)
	_turn += t - turn; turn = t
	if absf(turn) < TURN_HOME: turn = 0.0

# centres the free part of the screen on a point of the ground (keeps the zoom)
func centre_on(p: Vector3) -> void:
	moved = true
	pan += p - _looking_at(); pan.y = 0
	_clamp()

# goes to a point of the ground, no further out than showing span (1: as much as the framing that shows the whole lane)
func look_at_point(p: Vector3, span: float) -> void:
	zoom = minf(zoom, span * _fit_battle.d / _frame().d)
	centre_on(p)

func look_at_base() -> void:
	var c := base_box.get_center()
	look_at_point(Vector3(c.x, 0, c.y), _fit_build.d / _fit_battle.d)

# how far round from where it looks at one base it looks now, the player's turn aside
func quarter() -> float: return _frame().az - deg_to_rad(84.0)

# goes close to one base of a row
func look_at_one(r: Rect2) -> void:
	var c := r.get_center(); var pts := []
	for x in [r.position.x, r.end.x]:
		for z in [r.position.y, r.end.y]: pts.append(Vector3(x, 0.6, z))
	var f := _frame()
	zoom = clampf(minf(1.0, _fit_az(f.az + turn, Vector2(0.9, 0.86), pts, _aspect, true).d / f.d), _zoom_min(), _zoom_max())
	centre_on(Vector3(c.x, 0, c.y))

# how many times as far off the whole lane fits from this angle as from the usual one
func whole_lane() -> float:
	return _whole(turn)[0].k

func look_at_lane() -> void:
	var w: Dictionary = _whole(turn)[0]
	zoom = _fit_battle.d * w.k / _frame().d
	centre_on(Vector3((L.TOWER_X[0] + foe_x) / 2.0, 0, 0) if turn == 0.0 else _middle(_place(_fit_battle.az, _fit_battle.d, _fit_battle.tgt)) + w.at)

# the ground the middle of the free part of the screen shows once the view has caught up
func _looking_at() -> Vector3:
	return _middle(_unturned(zoom, pan))

func _unturned(z: float, by: Vector3) -> Transform3D:
	var f := _frame()
	return _place(f.az, f.d * z, f.tgt + by, _el(z * f.k))

func _middle(t: Transform3D) -> Vector3:
	var y := (inset.y - inset.x) * tan(deg_to_rad(fov) / 2.0)     # between the HUD's top and bottom
	var d := t.basis * Vector3(0, y, -1)
	return t.origin + d * (-t.origin.y / d.y)

# the camera, turned round what the middle of its view shows
func _pose(z: float, by: Vector3, a: float) -> Transform3D:
	var t := _unturned(z, by)
	if a == 0.0: return t
	var c := _middle(t); var b := Basis(Vector3.UP, a)
	return Transform3D(b * t.basis, c + b * (t.origin - c))

# the ground a point of the screen will show once the view has caught up
func ground_ahead(screen: Vector2) -> Vector3:
	var t := _pose(zoom, pan, turn)
	var vs := get_viewport().get_visible_rect().size
	var th := tan(deg_to_rad(fov) / 2.0)
	var d := t.basis * Vector3((screen.x / vs.x * 2.0 - 1.0) * th * vs.x / vs.y, (1.0 - screen.y / vs.y * 2.0) * th, -1)
	return t.origin + d * (-t.origin.y / d.y) if d.y < -1e-4 else Vector3.INF

# where a point will show then, in pixels
func goal_point(p: Vector3) -> Vector2:
	return (_ndc(_pose(zoom, pan, turn), p, _aspect) * Vector2(0.5, -0.5) + Vector2(0.5, 0.5)) * get_viewport().get_visible_rect().size

# where a point shows in the battle view, before the player moves it, in shares of the screen
func battle_point(p: Vector3) -> Vector2:
	return _ndc(_place(_fit_battle.az, _fit_battle.d, _fit_battle.tgt), p, _aspect) * Vector2(0.5, -0.5) + Vector2(0.5, 0.5)

# the box a side's tower fills there, from its foot to its life bar
func tower_box(i: int) -> Rect2:
	var x0: float = L.TOWER_X[0] if i == 0 else foe_x
	var out := Rect2(battle_point(Vector3(x0, 4.0, 0)), Vector2.ZERO)
	for x in [-1.6, 1.6]:
		for z in [-1.6, 1.6]:
			for y in [0.0, 9.0]: out = out.expand(battle_point(Vector3(x0 + x, y, z)))
	return out

# how far down the lane's near edge is there, at a share of the screen's width
func lane_edge(x: float) -> float:
	var z := lane_half * L.SZ + 0.6
	var a := battle_point(Vector3(L.TOWER_X[0], 0, z)); var b := battle_point(Vector3(foe_x, 0, z))
	return lerpf(a.y, b.y, (x - a.x) / (b.x - a.x))

# skip the smoothing (for screenshots)
func snap() -> void:
	_zoom = zoom; _pan = pan; _turn = turn; build_k = build_goal
	_apply()

# ---------- every frame ----------
func _process(dt: float) -> void:
	var sz := get_viewport().get_visible_rect().size
	if absf(sz.x / maxf(1.0, sz.y) - _aspect) > 1e-3: refit()
	if build_k != build_goal:
		build_k = move_toward(build_k, build_goal, dt / GLIDE)
	_turn_keys(minf(dt, 0.1))
	if _look.length() > 0.15 and not _view_held:
		moved = true
		# the stick pans along the screen's right and up, laid on the ground
		var right := Vector3(global_basis.x.x, 0, global_basis.x.z).normalized()
		var up := Vector3(-global_basis.z.x, 0, -global_basis.z.z).normalized()
		pan += (right * _look.x - up * _look.y) * 26.0 * _zoom * speed * dt
	_pan_keys(minf(dt, 0.1))
	_confine()
	_clamp()
	var k := 1.0 - exp(-dt * 14.0)
	_zoom = lerpf(_zoom, zoom, k)
	_pan = _pan.lerp(pan, k)
	_turn = move_toward(_turn, lerpf(_turn, turn, k), TURN_MAX * dt)
	if absf(_turn - turn) < 1e-4: _turn = turn
	_apply()

# [ and ] held (Age of Empires IV has them), or the right stick while LT is: ] and right look to the right, as the stick does
# when it pans
func _turn_keys(dt: float) -> void:
	var v := _look.x if _view_held and absf(_look.x) > 0.2 else 0.0
	if keys and _focused and not _with_others(): v += float(Input.is_physical_key_pressed(KEY_BRACKETRIGHT)) - float(Input.is_physical_key_pressed(KEY_BRACKETLEFT))
	if v != 0.0: turn_by(-clampf(v, -1.0, 1.0) * TURN_RATE * speed * dt)
	elif _keyed: _turn_done()
	_keyed = v != 0.0

static func _with_others() -> bool:
	return Input.is_key_pressed(KEY_CTRL) or Input.is_key_pressed(KEY_ALT) or Input.is_key_pressed(KEY_META)

# held keys and the mouse at the edge: one direction, never faster on a diagonal, a screen's width in CROSS seconds
# whatever the zoom
func _pan_keys(dt: float) -> void:
	var v := Vector2.ZERO
	if keys and _focused:
		v = _held_keys()
		var edge := _edge()
		_edge_t = _edge_t + dt if edge != Vector2.ZERO else 0.0
		v = (v + edge * minf(1.0, 0.3 + _edge_t * 3.0)).limit_length(1.0)
	if v == Vector2.ZERO: return
	moved = true
	var right := Vector3(global_basis.x.x, 0, global_basis.x.z).normalized()
	var up := Vector3(-global_basis.z.x, 0, -global_basis.z.z).normalized()
	var width: float = 2.0 * _frame().d * _zoom * tan(deg_to_rad(fov) / 2.0) * _aspect
	pan += (right * v.x + up * v.y) * width / CROSS * speed * dt

func _held_keys() -> Vector2:
	if _with_others(): return Vector2.ZERO
	var arr := arrows and not Input.is_key_pressed(KEY_SHIFT)     # Shift+arrows move the board's tile cursor
	var on := func(letter: int, arrow: int) -> float: return 1.0 if Input.is_physical_key_pressed(letter) or (arr and Input.is_key_pressed(arrow)) else 0.0
	return Vector2(on.call(KEY_D, KEY_RIGHT) - on.call(KEY_A, KEY_LEFT), on.call(KEY_W, KEY_UP) - on.call(KEY_S, KEY_DOWN)).limit_length(1.0)

func _edge() -> Vector2:
	if not edge_pan or _mouse == Vector2.INF or Input.get_mouse_button_mask() != 0: return Vector2.ZERO
	var vs := get_viewport().get_visible_rect().size
	var w := maxf(2.0, EDGE_PX * vs.y / 1080.0)
	return Vector2(float(_mouse.x >= vs.x - w) - float(_mouse.x < w), float(_mouse.y < w) - float(_mouse.y >= vs.y - w))

# full screen with a second monitor: the mouse stays on this one while the edge pans, or it would slip past the edge
var _confined := false
func _confine() -> void:
	var on := keys and edge_pan and _focused and DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]
	if on == _confined: return
	_confined = on
	Input.mouse_mode = Input.MOUSE_MODE_CONFINED if on else Input.MOUSE_MODE_VISIBLE

func _exit_tree() -> void:
	if _confined: _confined = false; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _notification(what: int) -> void:
	match what:
		NOTIFICATION_WM_MOUSE_EXIT: _mouse = Vector2.INF
		NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_WINDOW_FOCUS_OUT: _focused = false
		NOTIFICATION_APPLICATION_FOCUS_IN, NOTIFICATION_WM_WINDOW_FOCUS_IN: _focused = true

# where the mouse is, over the HUD too; none once a finger or a controller is what the player uses
func _input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and e.device != InputEvent.DEVICE_ID_EMULATION: _mouse = e.position
	elif e is InputEventScreenTouch or e is InputEventJoypadButton or (e is InputEventJoypadMotion and absf(e.axis_value) > 0.5): _mouse = Vector2.INF

func _frame() -> Dictionary:
	var k := smoothstep(0.0, 1.0, build_k)
	var tgt: Vector3 = _fit_battle.tgt.lerp(_fit_build.tgt, k)
	var az: float = lerpf(_fit_battle.az, _fit_build.az, k)
	var d: float = exp(lerpf(log(_fit_battle.d), log(_fit_build.d), k))
	if settled == 0.0: return {"tgt": tgt, "az": az, "d": d, "k": 1.0}
	var w := _whole(settled)
	var out: float = lerpf(minf(w[0].k, WIDE_MAX), minf(w[1].k, WIDE_MAX), k)
	return {"tgt": tgt + w[0].at.lerp(w[1].at, k), "az": az, "d": d * out, "k": out}

func _apply() -> void:
	if _fit_battle.is_empty(): refit()
	global_transform = _pose(_zoom, _pan, _turn)

func _el(z: float) -> float:
	return lerpf(EL_CLOSE, EL, smoothstep(ZOOM_MIN, 0.9, z))

# how far out the wheel goes: a little past the framing, and in the build view as far as the whole lane
func _zoom_max() -> float:
	return maxf(ZOOM_MAX, 1.1 * _fit_battle.d * _whole(turn)[0].k / _frame().d)

# how far in: as near to the ground on a bigger lane as on solo's
func _zoom_min() -> float:
	return ZOOM_MIN / lerpf(far_out, 1.0, build_k) / _frame().k

# the player drags the view, now
func held() -> bool: return _drag and dragging

# the view's centre stays over the lane (a little more room around the ends and the base)
func _clamp() -> void:
	zoom = clampf(zoom, _zoom_min(), _zoom_max())
	var at := _looking_at()
	var hw := lane_half * L.SZ + 3.0 + way.wide
	var x0: float = minf(L.TOWER_X[0] - 4.0, base_box.position.x)
	pan.x += clampf(at.x, x0, foe_x + 4.0) - at.x
	pan.z += clampf(at.z, -hw, hw) - at.z
	pan.y = 0

# ---------- input ----------
func _ground_at(screen: Vector2) -> Vector3:
	var o := project_ray_origin(screen)
	var d := project_ray_normal(screen)
	if absf(d.y) < 1e-4: return Vector3.INF
	var t := -o.y / d.y
	return o + d * t if t > 0 else Vector3.INF

func _zoom_at(screen: Vector2, factor: float) -> void:
	moved = true
	var before := _ground_at(screen)
	zoom = clampf(zoom * factor, _zoom_min(), _zoom_max())
	_zoom = zoom; _pan = pan
	_apply()
	_keep_under(screen, before)

# slides the view so that a point of the ground is where it was on the screen
func _keep_under(screen: Vector2, before: Vector3) -> void:
	var after := _ground_at(screen)
	if before == Vector3.INF or after == Vector3.INF: return
	pan += before - after; pan.y = 0
	_pan = pan
	_clamp(); _pan = pan
	_apply()

# turns at once, with the hand: round the middle of the view, or round a point of the screen
func _turn_now(a: float, round_at := Vector2.INF) -> void:
	var before := _ground_at(round_at) if round_at != Vector2.INF else Vector3.INF
	turn_by(a); _turn += a
	_apply()
	if before != Vector3.INF: moved = true; _keep_under(round_at, before)

func _grab(from: Vector2, to: Vector2) -> void:
	var a := _ground_at(from); var b := _ground_at(to)
	if a == Vector3.INF or b == Vector3.INF: return
	moved = true
	pan -= b - a; pan.y = 0
	_pan = pan
	_clamp(); _pan = pan
	_apply()

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP and e.pressed: _zoom_at(e.position, 0.88)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN and e.pressed: _zoom_at(e.position, 1.0 / 0.88)
		elif e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE]:
			_drag = e.pressed
			if e.pressed: dragging = e.button_index == MOUSE_BUTTON_MIDDLE; _drag_from = e.position; _turning = e.button_index == MOUSE_BUTTON_RIGHT
			elif _turning: _turning = false; _turn_done()
	elif e is InputEventMouseMotion and _drag and _touches.size() < 2:
		var finger: bool = e.device == InputEvent.DEVICE_ID_EMULATION
		if e.button_mask == 0 and not finger:   # let go over the HUD
			_drag = false
			if _turning: _turning = false; _turn_done()
			return
		var slop := DRAG_PX * get_viewport().get_visible_rect().size.y / 1080.0 * (1.5 if finger else 1.0)
		if not dragging and e.position.distance_to(_drag_from) < slop: return
		dragging = true
		if _turning: _turn_now(-e.relative.x * TURN_PX * 1080.0 / get_viewport().get_visible_rect().size.y)
		else: _grab(e.position - e.relative, e.position)
	elif e is InputEventScreenTouch:
		if e.pressed: _touches[e.index] = e.position
		else: _touches.erase(e.index)
		_pinch_d = 0.0
		if absf(_twist) > TWIST: _turn_done()
		_twist = 0.0; _twist_a = INF
	elif e is InputEventScreenDrag:
		_touches[e.index] = e.position
		if _touches.size() >= 2:
			dragging = true
			var k := _touches.keys()
			var a: Vector2 = _touches[k[0]]; var b: Vector2 = _touches[k[1]]
			var dd := a.distance_to(b)
			if _pinch_d > 0 and dd > 1: _zoom_at((a + b) / 2, _pinch_d / dd)
			_pinch_d = dd
			var an := a.angle_to_point(b)
			if _twist_a != INF:
				var by := wrapf(an - _twist_a, -PI, PI)
				_twist += by
				if absf(_twist) > TWIST: _turn_now(by, (a + b) / 2)
			_twist_a = an
	elif e is InputEventMagnifyGesture:
		_zoom_at(e.position, 1.0 / maxf(0.01, e.factor))
	elif e is InputEventPanGesture:
		_grab(e.position, e.position - e.delta * 4.0)
	elif e is InputEventJoypadMotion:
		var v: float = e.axis_value if absf(e.axis_value) > 0.12 else 0.0
		if e.is_action("tow_look_x"): _look.x = v
		elif e.is_action("tow_look_y"): _look.y = v
		elif e.is_action("tow_view"): _view_held = e.axis_value > 0.4
