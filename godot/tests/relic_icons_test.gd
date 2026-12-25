# Every relic and every boon has its two pictures (docs/relic-icons.md), and no two relics look alike.
#   godot --headless --path . -s godot/tests/relic_icons_test.gd
extends SceneTree

const GD := preload("res://godot/sim/game_data.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
var bad := 0

func ok(yes: bool, what: String) -> void:
	if not yes: bad += 1; print("FAILED: ", what)

func _init() -> void:
	GD.ensure()
	var seen := {}
	for r in GD.RUN.RELICS + GD.RUN.BOONS.map(func(b): return {"id": "boon_" + b.id, "name": b.name}):
		for px in [96, 192]:
			var t := Icons.relic(r.id, px); var side := 128 if px == 96 else 256
			ok(t.resource_path.begins_with(Icons.RELICS) and t.resource_path.ends_with("/%s.png" % r.id), "%s has a picture of its own for %d" % [r.name, px])
			var im := t.get_image()
			ok(im.get_size() == Vector2i(side, side) and im.has_mipmaps(), "%s: %d a side, with mipmaps" % [r.name, side])
			if im.get_size() != Vector2i(side, side): continue
			# it fills its square, and stands clear of its corners
			var u := im.get_used_rect(); ok(maxi(u.size.x, u.size.y) >= side * 0.93, "%s fills its picture" % r.name)
			# as small as a Steam Deck shows it: how far each is from every other
			if px == 96:
				im.clear_mipmaps(); im.convert(Image.FORMAT_RGBA8); im.resize(24, 24, Image.INTERPOLATE_LANCZOS); seen[r.name] = im
	var names := seen.keys(); var least := 9.0; var pair := ""
	for a in names.size():
		for b in range(a + 1, names.size()):
			var d := 0.0
			for y in 24:
				for x in 24:
					var p: Color = seen[names[a]].get_pixel(x, y); var q: Color = seen[names[b]].get_pixel(x, y)
					p = Color("#1c1820").blend(p); q = Color("#1c1820").blend(q); d += absf(p.r - q.r) + absf(p.g - q.g) + absf(p.b - q.b)
			d /= 24 * 24 * 3
			if d < least: least = d; pair = "%s and %s" % [names[a], names[b]]
	ok(least > 0.12, "too alike: %s (%.3f)" % [pair, least])
	print("%d relics and boons, the closest two: %s (%.3f). %s" % [names.size(), pair, least, "all good" if bad == 0 else "%d wrong" % bad])
	quit(1 if bad else 0)
