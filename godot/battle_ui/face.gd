# A unit's face in a frame of its team's colour, and the round mark of a verdict (matchups.gd): an arrow up, an arrow down or a cross,
# so that shape says it as well as colour. The enemy list, the tags over the hand (hud_lists.gd, battle_hud.gd) and the damage list
# (damage_list.gd, which draws its faces itself) all use these.
extends Control

const UI := preload("res://godot/battle_ui/ui_skin.gd")

var def = null            # the building whose unit it is; null: icon instead
var side := 1
var shots                 # model_shots.gd: the picture comes when it is ready
var icon: Texture2D

static func make(d, team: int, sh, px: float, other: Texture2D = null) -> Control:
	var f = load("res://godot/battle_ui/face.gd").new()
	f.def = d; f.side = team; f.shots = sh; f.icon = other
	f.custom_minimum_size = Vector2.ONE * px
	f.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	f.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	return f

func _ready() -> void:
	if shots != null: shots.ready_one.connect(func(_id): queue_redraw())

func _draw() -> void:
	paint(self, Rect2(Vector2.ZERO, size), picture(shots, def, side) if def != null else icon, UI.side_col(side), false, def == null)

# a building's unit, or the building itself when it sends none (an aura). team: whose colours it wears (player_colors.gd)
static func picture(sh, d, team: int) -> Texture2D:
	if sh == null or d == null: return null
	return sh.get_unit(d, team) if d.get("unit") != null else sh.get_tex(d, maxi(team, 0) if team != 1 else 0)

# whole: all of the picture shows, not only its middle
static func paint(c: CanvasItem, r: Rect2, tex: Texture2D, col: Color, gone := false, whole := false) -> void:
	var e := maxf(2.0, r.size.x * 0.05)
	c.draw_rect(r, Color("#0d0a10"))
	c.draw_rect(r.grow(-1), col.lightened(0.1) if not gone else Color("#5a545c"))
	var room := r.grow(-e - 1)
	c.draw_rect(room, Color("#8c8496") if not gone else Color("#3b3640"))
	if tex != null:
		var src := Rect2(tex.get_meta("used", Rect2(Vector2.ZERO, tex.get_size())))
		var kx := room.size.x / src.size.x; var ky := room.size.y / src.size.y
		var tint := Color(1.25, 1.25, 1.25) if not gone else Color(0.72, 0.68, 0.74)
		if whole:
			var sz := src.size * minf(kx, ky)
			c.draw_texture_rect_region(tex, Rect2(room.position + (room.size - sz) / 2.0, sz), src, tint)
		else:
			var want := room.size / maxf(kx, ky)
			c.draw_texture_rect_region(tex, room, Rect2(src.position + (src.size - want) / 2.0, want), tint)
	if gone: _cross(c, r.get_center(), r.size.x * 0.27, Color("#ff6a55"), r.size.x * 0.065)

static func _cross(c: CanvasItem, at: Vector2, r: float, col: Color, w: float) -> void:
	for q in [w + 4.0, w]:
		for way in [-1.0, 1.0]: c.draw_line(at + Vector2(-r, -r * way), at + Vector2(r, r * way), Color("#0d0a10") if q > w else col, q, true)

# how: a verdict of matchups.gd
static func mark(c: CanvasItem, at: Vector2, r: float, how: String) -> void:
	if how == "": return
	var good := how == "strong"
	var bg := (Color("#2473a8") if good else Color("#a86400")) if UI.colorblind else (Color("#2f9a3a") if good else Color("#c23a2c"))
	c.draw_circle(at, r, Color("#0d0a10"), true, -1.0, true)
	c.draw_circle(at, r * 0.88, bg, true, -1.0, true)
	if how == "cant":
		for way in [-1.0, 1.0]: c.draw_line(at + Vector2(-1, -way) * r * 0.38, at + Vector2(1, way) * r * 0.38, Color.WHITE, r * 0.24, true)
		return
	var h := r * 0.5 * (-1.0 if good else 1.0)
	c.draw_colored_polygon(PackedVector2Array([at + Vector2(0, h * 1.1), at + Vector2(absf(h) * 1.1, -h * 0.7), at + Vector2(-absf(h) * 1.1, -h * 0.7)]), Color.WHITE)

# that mark as a node
class Mark extends Control:
	var how := ""
	func _init(k: String, px: float) -> void:
		how = k; custom_minimum_size = Vector2.ONE * px
		size_flags_vertical = Control.SIZE_SHRINK_CENTER; mouse_filter = Control.MOUSE_FILTER_IGNORE
	func _draw() -> void:
		load("res://godot/battle_ui/face.gd").mark(self, size / 2.0, size.x / 2.0, how)
