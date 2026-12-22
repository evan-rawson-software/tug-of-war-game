# The battle camera ("Lanewatch"): frames the lane like src/lane3d.js (both towers in view, the lane running from the
# bottom left up to the top right, your tower at the bottom), and lets the player look around: drag to pan (mouse, one
# finger), wheel or pinch to zoom toward the pointer, the right stick (tow_look_x / tow_look_y) to pan. The view stays
# over the lane. Two framings: the battle view (the whole lane) and the build view (your base end), with a smooth
# glide between them (set_build_view).
extends Camera3D

const L := preload("res://godot/battle/battle_lane.gd")
const EL := deg_to_rad(50.0)       # how far the camera looks down (the framing)
const EL_CLOSE := deg_to_rad(36.0) # zoomed right in it looks along the lane more, like a game camera
const ZOOM_MIN := 0.22
const ZOOM_MAX := 1.3
const DRAG_PX := 12.0              # how far a press may move (pixels at 1080p) and still be a click; a finger half as far again
const GLIDE := 0.9                 # seconds from one framing to the other

var lane_half := L.LANE_HALF
var base_box := Rect2(-39.35, -4.35, 8.7, 8.7)   # (x, z) of the player's base; the build view frames it
var build_k := 0.0                 # 0 battle view, 1 build view
var build_goal := 0.0
var zoom := 1.0                    # what the player asked for (smoothed into _zoom)
var pan := Vector3.ZERO            # how far the player moved the view along the ground
var _zoom := 1.0
var _pan := Vector3.ZERO
var _fit_battle := {}
var _fit_build := {}
var _aspect := 0.0
var _drag := false                 # a mouse button is down on the field
var dragging := false              # and has moved far enough to be a drag, not a click (kept until the next press)
var _drag_from := Vector2.ZERO
var _touches := {}
var _pinch_d := 0.0
var _look := Vector2.ZERO          # right stick, signed
# how much of the screen the HUD covers at the top (x) and the bottom (y), as fractions of its height: both framings fit
# the lane (or the base) into the part left between them, as an RTS keeps the map above its console
var inset := Vector2.ZERO

func set_inset(v: Vector2) -> void:
	if v.is_equal_approx(inset): return
	inset = v
	refit()

func _ready() -> void:
	fov = 32.0
	near = 0.5
	far = 400.0
	refit()

# ---------- framing (lane3d.js fitAz) ----------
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

func refit() -> void:
	var sz := get_viewport().get_visible_rect().size if is_inside_tree() else Vector2(16, 9)
	_aspect = sz.x / maxf(1.0, sz.y)
	var lw := 2 * (lane_half * L.SZ) + 1.2
	var pts := []
	for x in [L.TOWER_X[0] - 1.4, L.TOWER_X[1] + 1.4]:
		for z in [-lw / 2, lw / 2]: pts.append(Vector3(x, 0, z))
	for x in L.TOWER_X: pts.append(Vector3(x, 6.2, 0))
	_fit_battle = {}
	var a := 12
	while a <= 78:
		var f := _fit_az(deg_to_rad(a), Vector2(0.9, 0.84), pts, _aspect, false)
		if _fit_battle.is_empty() or f.d < _fit_battle.d: _fit_battle = f
		a += 6
	var bp := []
	for x in [base_box.position.x, base_box.end.x]:
		for z in [base_box.position.y, base_box.end.y]: bp.append(Vector3(x, 0.6, z))
	bp.append(Vector3(base_box.position.x + 0.6, 2.0, base_box.end.y - 0.6))
	bp.append(Vector3(L.TOWER_X[0] + 1, 0, 0))
	_fit_build = {}
	a = 12
	while a <= 84:
		var f := _fit_az(deg_to_rad(a), Vector2(0.96, 0.9), bp, _aspect, true)
		if _fit_build.is_empty() or f.d < _fit_build.d: _fit_build = f
		a += 6

func set_lane_half(h: float) -> void:
	if is_equal_approx(h, lane_half): return
	lane_half = h
	refit()

func set_base_box(r: Rect2) -> void:
	base_box = r
	refit()

func set_build_view(on: bool, instant := false) -> void:
	build_goal = 1.0 if on else 0.0
	if instant: build_k = build_goal

# back to the framing, no pan or zoom
func reset_view() -> void:
	zoom = 1.0; pan = Vector3.ZERO

# centres the view on a point of the ground (keeps the zoom)
func centre_on(p: Vector3) -> void:
	var f := _frame()
	pan = Vector3(p.x - f.tgt.x, 0, p.z - f.tgt.z)
	_clamp()

# skip the smoothing (for screenshots)
func snap() -> void:
	_zoom = zoom; _pan = pan; build_k = build_goal
	_apply()

# ---------- every frame ----------
func _process(dt: float) -> void:
	var sz := get_viewport().get_visible_rect().size
	if absf(sz.x / maxf(1.0, sz.y) - _aspect) > 1e-3: refit()
	if build_k != build_goal:
		build_k = move_toward(build_k, build_goal, dt / GLIDE)
	if _look.length() > 0.15:
		# the stick pans along the screen's right and up, laid on the ground
		var right := Vector3(global_basis.x.x, 0, global_basis.x.z).normalized()
		var up := Vector3(-global_basis.z.x, 0, -global_basis.z.z).normalized()
		var speed := 26.0 * _zoom
		pan += (right * _look.x - up * _look.y) * speed * dt
	_clamp()
	var k := 1.0 - exp(-dt * 14.0)
	_zoom = lerpf(_zoom, zoom, k)
	_pan = _pan.lerp(pan, k)
	_apply()

func _frame() -> Dictionary:
	var k := smoothstep(0.0, 1.0, build_k)
	var tgt: Vector3 = _fit_battle.tgt.lerp(_fit_build.tgt, k)
	var az: float = lerpf(_fit_battle.az, _fit_build.az, k)
	var d: float = exp(lerpf(log(_fit_battle.d), log(_fit_build.d), k))
	return {"tgt": tgt, "az": az, "d": d}

func _apply() -> void:
	if _fit_battle.is_empty(): refit()
	var f := _frame()
	var el := lerpf(EL_CLOSE, EL, smoothstep(ZOOM_MIN, 0.9, _zoom))
	global_transform = _place(f.az, f.d * _zoom, f.tgt + _pan, el)

# the view's centre stays over the lane (a little more room around the ends and the base)
func _clamp() -> void:
	zoom = clampf(zoom, ZOOM_MIN, ZOOM_MAX)
	var f := _frame()
	var c: Vector3 = f.tgt + pan
	var hw := lane_half * L.SZ + 3.0
	var x0: float = minf(L.TOWER_X[0] - 4.0, base_box.position.x)
	var x1: float = L.TOWER_X[1] + 4.0
	c.x = clampf(c.x, x0, x1)
	c.z = clampf(c.z, -hw, hw)
	pan = c - f.tgt
	pan.y = 0

# ---------- input ----------
func _ground_at(screen: Vector2) -> Vector3:
	var o := project_ray_origin(screen)
	var d := project_ray_normal(screen)
	if absf(d.y) < 1e-4: return Vector3.INF
	var t := -o.y / d.y
	return o + d * t if t > 0 else Vector3.INF

func _zoom_at(screen: Vector2, factor: float) -> void:
	var before := _ground_at(screen)
	zoom = clampf(zoom * factor, ZOOM_MIN, ZOOM_MAX)
	_zoom = zoom; _pan = pan
	_apply()
	var after := _ground_at(screen)
	if before != Vector3.INF and after != Vector3.INF:
		pan += before - after; pan.y = 0
		_pan = pan
		_clamp(); _pan = pan
		_apply()

func _grab(from: Vector2, to: Vector2) -> void:
	var a := _ground_at(from); var b := _ground_at(to)
	if a == Vector3.INF or b == Vector3.INF: return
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
			if e.pressed: dragging = false; _drag_from = e.position
	elif e is InputEventMouseMotion and _drag and _touches.size() < 2:
		var finger: bool = e.device == InputEvent.DEVICE_ID_EMULATION
		if e.button_mask == 0 and not finger: _drag = false; return   # let go over the HUD
		var slop := DRAG_PX * get_viewport().get_visible_rect().size.y / 1080.0 * (1.5 if finger else 1.0)
		if not dragging and e.position.distance_to(_drag_from) < slop: return
		dragging = true
		_grab(e.position - e.relative, e.position)
	elif e is InputEventScreenTouch:
		if e.pressed: _touches[e.index] = e.position
		else: _touches.erase(e.index)
		_pinch_d = 0.0
	elif e is InputEventScreenDrag:
		_touches[e.index] = e.position
		if _touches.size() >= 2:
			dragging = true
			var k := _touches.keys()
			var a: Vector2 = _touches[k[0]]; var b: Vector2 = _touches[k[1]]
			var dd := a.distance_to(b)
			if _pinch_d > 0 and dd > 1: _zoom_at((a + b) / 2, _pinch_d / dd)
			_pinch_d = dd
	elif e is InputEventMagnifyGesture:
		_zoom_at(e.position, 1.0 / maxf(0.01, e.factor))
	elif e is InputEventPanGesture:
		_grab(e.position, e.position - e.delta * 4.0)
	elif e is InputEventJoypadMotion:
		var v: float = e.axis_value if absf(e.axis_value) > 0.12 else 0.0
		if e.is_action("tow_look_x"): _look.x = v
		elif e.is_action("tow_look_y"): _look.y = v
