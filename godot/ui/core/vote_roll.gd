# The roll for the co-op team's next stop, played on the run map: a light goes from vote to vote (the colour rings under the
# stops), slows down and stays on the one that was drawn. The host has drawn it already (coop.gd roll); every player sees the
# same one win. With Calm effects the light doesn't move: it shows the drawn vote at once.
extends Control

const GOLD := Color("#ffd76a")
const TURN := 1.25       # seconds the light moves for
const REST := 0.55       # and rests on the drawn vote
const HOPS := 9          # at least this many

var _way: Array = []     # the rings the light goes to, in order; the drawn one last
var _at := 0             # where in _way it is
var _t := 0.0
var _landed := 0.0       # seconds since it came to rest
var _spot: Callable      # a ring -> [the middle of its stop, the stop's radius]

# rings: every vote's ring, in the order they lie on the map; drawn: the one that won; spot: see above
func setup(rings: Array, drawn: Control, spot: Callable, calm: bool) -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_spot = spot
	if calm: _way = [drawn]
	else:
		var n: int = rings.find(drawn) + 1
		while n < HOPS: n += rings.size()
		for i in n: _way.append(rings[i % rings.size()])
	if calm: _land(rings)
	else: set_meta("rings", rings)

func seconds() -> float: return REST + (TURN if _way.size() > 1 else 0.35)

func _process(dt: float) -> void:
	_t += dt
	queue_redraw()
	if _at == _way.size() - 1:
		_landed += dt
		return
	# hop i comes at TURN * (i / n)^1.8: quick at first, slower and slower
	var to := mini(_way.size() - 1, int(pow(_t / TURN, 1 / 1.8) * (_way.size() - 1)))
	if to == _at: return
	_at = to
	if _at == _way.size() - 1: _land(get_meta("rings"))
	else: GameAudio.ui("click")

func _land(rings: Array) -> void:
	GameAudio.ui("confirm")
	for r in rings:
		if r != _way[-1]: r.modulate.a = 0.3

func _draw() -> void:
	var r: Control = _way[_at]
	if not is_instance_valid(r): return
	var on: bool = _at == _way.size() - 1
	var p: Vector2 = get_global_transform().affine_inverse() * r.get_global_rect().get_center()
	var s: Array = _spot.call(r)
	var grow := 1.0 - exp(-9 * _landed) if on else 0.0
	draw_arc(s[0], s[1] + 11, 0, TAU, 64, Color("#fffbe8"), 6 + 4 * grow, true)
	if on and _way.size() > 1: draw_arc(s[0], s[1] + 14 + 46 * grow, 0, TAU, 64, Color(GOLD, 1 - grow), 8, true)
	draw_arc(p, 31 + 4 * grow, 0, TAU, 48, Color(GOLD, 0.55), 10, true)   # round the ring, so its colour stays plain
	draw_arc(p, 25 + 4 * grow, 0, TAU, 48, Color("#fffbe8"), 6, true)
