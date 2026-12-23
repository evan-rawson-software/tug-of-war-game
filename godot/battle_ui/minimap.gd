# The console's map of the lane (the RTS minimap): a painted top-down picture of the field with the road, your base,
# both towers with their life, every unit as a dot in its side's colour (the selected one ringed), and the camera's view
# as a box on the ground. Click or drag on it to move the camera there. Reads the battle and the camera; changes
# neither but the camera's pan.
extends Control

const L := preload("res://godot/battle/battle_lane.gd")
const Board := preload("res://godot/battle_ui/base_board.gd")
const Sim := preload("res://godot/sim/sim.gd")
const UI := preload("res://godot/battle_ui/ui_skin.gd")

var ctl
var view                      # battle_view.gd
var base_box := Rect2()       # the base on the ground (x, z)
# the ground the map shows (x, z): the lane, both towers and your base, with a little grass round them
var world := Rect2(-41.0, -11.0, 72.0, 22.0)
var _drag := false
var _t := 0.0

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	clip_contents = true

func _process(dt: float) -> void:
	_t += dt
	if is_visible_in_tree(): queue_redraw()

# the map is turned so the lane runs from the bottom left up to the top right, as the camera shows it; the ground
# rect `world` is fitted into the control turned by ANGLE
const ANGLE := deg_to_rad(-24.0)
func _xf() -> Transform2D:
	var rot := Transform2D(ANGLE, Vector2.ZERO)
	var lo := Vector2(INF, INF); var hi := Vector2(-INF, -INF)
	for c in [world.position, Vector2(world.end.x, world.position.y), world.end, Vector2(world.position.x, world.end.y)]:
		var q: Vector2 = rot * c
		lo = lo.min(q); hi = hi.max(q)
	var k := minf(size.x / (hi.x - lo.x), size.y / (hi.y - lo.y))
	var off := size / 2.0 - (lo + hi) / 2.0 * k
	return Transform2D(ANGLE, Vector2(k, k), 0.0, off)

func to_map(x: float, z: float) -> Vector2:
	return _xf() * Vector2(x, z)

func to_world(p: Vector2) -> Vector3:
	var q := _xf().affine_inverse() * p
	return Vector3(q.x, 0, q.y)

func _quad(x0: float, z0: float, x1: float, z1: float) -> PackedVector2Array:
	return PackedVector2Array([to_map(x0, z0), to_map(x1, z0), to_map(x1, z1), to_map(x0, z1)])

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

func _draw() -> void:
	# the field: grass shaded darker toward the edges, the road along the lane
	draw_rect(Rect2(Vector2.ZERO, size), Color("#1f2c17"))
	draw_colored_polygon(_quad(world.position.x, world.position.y, world.end.x, world.end.y), Color("#3f6a2c"))
	for i in range(1, 5):
		var g := world.grow(-i * 2.2)
		draw_colored_polygon(_quad(g.position.x, g.position.y, g.end.x, g.end.y), Color(0.36, 0.56, 0.24, 0.16))
	var lh: float = (ctl.st.get("laneHalf", L.LANE_HALF) if ctl and not ctl.st.is_empty() else L.LANE_HALF) * L.SZ
	# pale flagstones at your end, earth in the middle, burnt stone at the enemy's (battle_field.gd's road)
	var road := [Color("#a59d86"), Color("#8c7455"), Color("#4d443d")]
	draw_polygon(_quad(L.TOWER_X[0] - 2.0, -lh, 0.0, lh), PackedColorArray([road[0], road[1], road[1], road[0]]))
	draw_polygon(_quad(0.0, -lh, L.TOWER_X[1] + 2.0, lh), PackedColorArray([road[1], road[2], road[2], road[1]]))
	draw_polyline(PackedVector2Array([to_map(L.TOWER_X[0] - 2.0, -lh), to_map(L.TOWER_X[1] + 2.0, -lh)]), Color("#b5a88c"), 1.5)
	draw_polyline(PackedVector2Array([to_map(L.TOWER_X[0] - 2.0, lh), to_map(L.TOWER_X[1] + 2.0, lh)]), Color("#5e4428"), 1.5)
	if ctl and not ctl.st.is_empty() and ctl.st.get("twists", {}).has("scorch"):
		var half: float = float(ctl.st.twists.scorch.half) * L.SX
		draw_colored_polygon(_quad(-half, -lh, half, lh), Color(0.85, 0.25, 0.08, 0.45))
	# your base: a stone square
	if base_box.has_area():
		var q := _quad(base_box.position.x, base_box.position.y, base_box.end.x, base_box.end.y)
		draw_colored_polygon(q, Color("#6b6058"))
		var o := PackedVector2Array(q); o.append(q[0])
		draw_polyline(o, Color("#d9a441"), 1.5)
	if ctl == null or ctl.st.is_empty(): return
	var st: Dictionary = ctl.st
	# your buildings on the base: the tiles they stand on
	if base_box.has_area():
		var c0 := Board.world_pos()
		for c in st.sides[0].cells:
			var x: float = c0.x + (c.x - (Sim.C("gridW") - 1) / 2.0) * Board.BASE_S
			var z: float = c0.z + (c.y - (Sim.C("gridH") - 1) / 2.0) * Board.BASE_S
			draw_colored_polygon(_quad(x - 0.5, z - 0.5, x + 0.5, z + 0.5), UI.side_col(0).lightened(0.3))
	# towers: a block in the side's colour with its life under it
	for i in 2:
		var sd = st.sides[i]
		var c := to_map(L.TOWER_X[i], 0)
		var col := UI.side_col(i)
		var r := maxf(5.0, size.y * 0.045)
		draw_rect(Rect2(c - Vector2(r, r), Vector2(r, r) * 2), Color("#1a1210"))
		draw_rect(Rect2(c - Vector2(r, r) * 0.75, Vector2(r, r) * 1.5), col)
		var f: float = clampf(float(sd.towerHp) / maxf(1.0, float(sd.towerMaxHp)), 0, 1)
		draw_rect(Rect2(c + Vector2(-r * 1.3, r * 1.3), Vector2(r * 2.6, 3)), Color(0, 0, 0, 0.7))
		draw_rect(Rect2(c + Vector2(-r * 1.3, r * 1.3), Vector2(r * 2.6 * f, 3)), UI.hp_grad(i)[1])
	# units: dots, flyers ringed
	var dot := maxf(2.5, size.y * 0.022)
	for u in st.units:
		if u.dead: continue
		var p := to_map(L.wx(u.pos), L.wz(u.lat))
		var col := UI.side_col(int(u.side)).lightened(0.2)
		if u.flying: draw_arc(p, dot * 1.6, 0, TAU, 10, Color(col, 0.8), 1.0)
		var ds := dot * (2.4 if u.lord else 1.0)
		if u.lord: draw_rect(Rect2(p - Vector2(ds, ds) * 0.65, Vector2(ds, ds) * 1.3), Color("#ffb04a"))   # the last boss himself
		draw_rect(Rect2(p - Vector2(ds, ds) / 2.0, Vector2(ds, ds)), col)
		if int(u.id) == ctl.sel_unit:
			draw_arc(p, dot * 2.4 + sin(_t * 6) * 1.0, 0, TAU, 14, Color("#ffe08a"), 1.5)
	# ability flashes: a ring where one fires
	for f in st.fx:
		if f.get("k") == "ab" and f.get("pos") != null:
			var p := to_map(L.wx(float(f.pos)), L.wz(float(f.lat)))
			draw_arc(p, dot * 3.0, 0, TAU, 12, Color(1, 0.9, 0.5, clampf(float(f.t) * 3.0, 0, 0.8)), 1.0)
	# the camera's view: where the screen's corners (above the console) meet the ground
	if view and view.camera:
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
		pts.append(pts[0])
		draw_polyline(pts, Color(0, 0, 0, 0.5), 3.0)
		draw_polyline(pts, Color("#fff4d0"), 1.4)
