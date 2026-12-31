# The console's portrait (the RTS "who is selected" window): a live 3D picture of the selected building's model or
# the selected unit's model in a gold ring. A building turns slowly on its plinth; a unit stands in its idle loop and
# plays its ability move when the battle says it used it. One small SubViewport with its own world; nothing renders
# headless. show_building(def, level, path, calm) / show_unit(u, units) / clear(); ability() replays the unit's move.
extends Control

const BM := preload("res://godot/battle_ui/building_models.gd")
const L := preload("res://godot/battle/battle_lane.gd")
const Looks := preload("res://godot/battle/unit_looks.gd")
const Collar := preload("res://godot/battle/unit_collar.gd")
const Traits := preload("res://godot/battle/unit_traits.gd")
const UI := preload("res://godot/battle_ui/ui_skin.gd")
const UITheme := preload("res://godot/ui/theme/ui_theme.gd")

var _vp: SubViewport
var _tex: TextureRect
var _ring: NinePatchRect
var _cam: Camera3D
var _env: Environment
var _holder: Node3D
var _key := ""
var _spin := 0.0
var _ap: AnimationPlayer = null
var _model: Node3D = null
var _abil := -1.0
var _abil_len := 0.0
var _turns := true
var placeholder: Label         # headless or nothing to show: a big initial instead

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var bg := ColorRect.new(); bg.name = "Back"; bg.color = Color("#120d10"); bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	var grad := TextureRect.new(); grad.name = "Glow"; grad.set_anchors_preset(Control.PRESET_FULL_RECT); grad.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var gt := GradientTexture2D.new(); gt.fill = GradientTexture2D.FILL_RADIAL; gt.fill_from = Vector2(0.5, 0.62); gt.fill_to = Vector2(1.05, 1.05)
	var gr := Gradient.new(); gr.set_color(0, Color("#5a4030")); gr.set_color(1, Color("#120d10")); gt.gradient = gr; gt.width = 128; gt.height = 128
	grad.texture = gt; grad.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; grad.stretch_mode = TextureRect.STRETCH_SCALE
	add_child(grad)
	placeholder = UI.label("", 54, Color("#d9a441"), "display", 4)
	placeholder.set_anchors_preset(Control.PRESET_FULL_RECT)
	placeholder.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; placeholder.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	add_child(placeholder)
	if DisplayServer.get_name() != "headless":
		_vp = SubViewport.new()
		_vp.size = Vector2i(256, 256)
		_vp.transparent_bg = true
		_vp.own_world_3d = true
		_vp.msaa_3d = Viewport.MSAA_4X
		_vp.render_target_update_mode = SubViewport.UPDATE_WHEN_PARENT_VISIBLE
		add_child(_vp)
		var env := Environment.new(); _env = env
		env.background_mode = Environment.BG_CLEAR_COLOR
		env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		env.ambient_light_color = Color("#ffe2b8"); env.ambient_light_energy = 0.6
		env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
		var we := WorldEnvironment.new(); we.environment = env; _vp.add_child(we)
		var key := DirectionalLight3D.new(); key.light_energy = 1.5; key.light_color = Color("#ffe7c0")
		_vp.add_child(key); key.look_at_from_position(Vector3(-5, 8, 8), Vector3.ZERO)
		var rim := DirectionalLight3D.new(); rim.light_energy = 0.9; rim.light_color = Color("#9fc0ff")
		_vp.add_child(rim); rim.look_at_from_position(Vector3(6, 4, -7), Vector3.ZERO)
		_cam = Camera3D.new(); _cam.fov = 28; _vp.add_child(_cam); _cam.current = true
		_holder = Node3D.new(); _vp.add_child(_holder)
		_tex = TextureRect.new(); _tex.name = "Picture"; _tex.texture = _vp.get_texture()
		_tex.set_anchors_preset(Control.PRESET_FULL_RECT); _tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		_tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; _tex.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(_tex)
	_ring = NinePatchRect.new(); _ring.name = "Ring"
	_ring.texture = UITheme.tex("portrait.png")
	_ring.patch_margin_left = 22; _ring.patch_margin_right = 22; _ring.patch_margin_top = 22; _ring.patch_margin_bottom = 22
	_ring.set_anchors_preset(Control.PRESET_FULL_RECT); _ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_ring)

func clear() -> void:
	_key = ""
	_free_model()
	placeholder.text = ""

func _free_model() -> void:
	if _holder:
		for c in _holder.get_children(): c.queue_free()
	_model = null; _ap = null; _abil = -1.0

# path: the upgrade path picked ("" for none); calm: Calm effects, the level trim stands still; open: it has hatched
func show_building(def: Dictionary, level: int, path := "", calm := false, open := false) -> void:
	var k := "b|%s|%d|%d|%d|%s|%s|%s" % [def.get("base", def.id), int(def.w), int(def.h), level, BM.art(), path, calm] + str(def.get("roll")) + str(def.element) + str(open)
	if k == _key: return
	_key = k
	placeholder.text = str(def.name).substr(0, 1) if _holder == null else ""
	if _holder == null: return
	_free_model()
	# a close-up: the full Warband model rather than its light copy
	var m := BM.model(def, {"lv": level, "full": true, "path": path, "roll": 0.0, "open": open})
	BM.Trim.set_calm(m, calm)
	_holder.add_child(m)
	_model = m
	_turns = true
	# it turns slowly, so the picture holds the whole circle its tiles sweep
	var w: float = Vector2(float(def.w), float(def.h)).length() * 0.8
	var top: float = m.get_meta("top", 1.0) + m.get_meta("trim_h", 0.0)
	if m.get_meta("art") == "ink": top = maxf(top, BM.tops_seen(m, def).values().max())      # (its fire stands over its roofs)
	var crowned: bool = m.get_meta("trim_h", 0.0) > 0.0
	var tgt := Vector3(0, top * (0.51 if crowned else 0.45), 0)
	var d := maxf(w * 1.6, top * (2.15 if crowned else 1.9)) + 0.8
	_frame(tgt, d, deg_to_rad(26.0))

func show_unit(u, units) -> void:
	var special: String = Traits.of(u)
	if special == "shielded" and u.shield <= 0: special = ""
	var slug: String = units.model_of(u) if units != null else ""      # (a Dragon's, once it is one)
	var k := "u|%d|%s|%s" % [int(u.id), special, slug]
	if k == _key: return
	_key = k
	placeholder.text = str(u.name).substr(0, 1) if _holder == null else ""
	if _holder == null or units == null: return
	_free_model()
	var kd = units.kind(slug)
	var n := unit_model(units, kd, units.whose(u), Color(L.ECOL.get(u.se, L.FCOL.get(u.sf, "#b8b2a8"))))
	_holder.add_child(n)
	_model = n
	_turns = false
	var mi: MeshInstance3D = units._mesh_of(n)
	var r = units.recs.get(int(u.id))
	if r != null:
		Looks.show(mi, mi.get_parent().get_node_or_null("Look"), r.look)
		if r.look.made >= Looks.MASTER and kd.ink == null:
			var cr := Looks.crown(r.look.made, 0.55, 0.0); cr.position.y = kd.crown + 0.05
			n.add_child(cr)
	if special != "": Traits.wear(n.find_child("Skeleton3D", true, false), units.seat(kd), special)
	if u.tamed: Collar.wear(n.find_child("Skeleton3D", true, false), units.neck(kd), units.whose(u))
	_ap = n.find_child("AnimationPlayer", true, false)
	if _ap:
		_ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_IDLE
		_ap.play("idle")
	_abil_len = kd.ability_len if kd.ability_len > 0 else kd.attack_len
	n.rotation.y = deg_to_rad(28.0)
	var f := unit_frame(n, kd, u.kind == "flying")
	_frame(f[0], f[1], deg_to_rad(8.0))

# a unit's model in its side's colours (battle_units.gd whose()), for a picture (here, and model_shots.gd's for the damage list)
static func unit_model(units, kd, side: int, ec: Color) -> Node3D:
	var n: Node3D = units._make(kd)
	n.scale = Vector3.ONE
	var mi: MeshInstance3D = units._mesh_of(n)
	var tc: Color = units.team_col(side)
	mi.set_instance_shader_parameter("team_col", Vector3(tc.r, tc.g, tc.b))
	mi.set_instance_shader_parameter("elem_col", Vector3(ec.r, ec.g, ec.b))
	if kd.ink: Looks.Ink.dress(mi, kd.ink, Looks.Ink.team_no(side, units.safe_teams))
	return n

# where the camera looks at a unit that stands turned already, and from how far
static func unit_frame(n: Node3D, kd, flying: bool) -> Array:
	var top: float = kd.top
	# a head-and-shoulders framing, as RTS portraits do; flyers and brutes a little wider
	var tgt := Vector3(0, top * 0.68, 0); var d := top * 1.2 + 0.5
	if kd.ink and not flying:
		# a beast's head is far in front of its feet: the camera goes to it, and back as far as it is nearer
		var sk: Skeleton3D = n.find_child("Skeleton3D", true, false); var h := sk.find_bone("head")
		if h >= 0:
			var ahead := sk.get_bone_global_rest(h).origin.z
			if ahead > 0.45: tgt += n.basis * Vector3(0, 0, ahead * 0.75); d += ahead * 0.5
	return [tgt, d]

func _frame(tgt: Vector3, d: float, el: float) -> void:
	Looks.Ink.grade(_env, _cam, BM.art() == "ink")
	var az := deg_to_rad(20.0)
	_cam.position = tgt + Vector3(sin(az) * cos(el), sin(el), cos(az) * cos(el)) * d
	_cam.look_at(tgt, Vector3.UP)
	_spin = 0.0

# the unit used its ability: play its move once in the portrait too
func ability() -> void:
	if _ap == null: return
	var clip := "ability" if _ap.has_animation("ability") else "attack"
	_ap.play(clip, 0.1)
	_abil = 0.0

func _process(dt: float) -> void:
	if _model == null or not is_visible_in_tree(): return
	if _turns:
		_spin += dt * 0.45
		_model.rotation.y = _spin
	if _abil >= 0.0 and _ap:
		_abil += dt
		if _abil >= _abil_len:
			_abil = -1.0
			_ap.play("idle", 0.2)
