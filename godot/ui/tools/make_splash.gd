# Makes the boot splash (the Rope Crest on the splash colour, docs/splash-and-loading.md) and the window icon from the
# crest's SVG. Run: godot --headless --path . -s godot/ui/tools/make_splash.gd
extends SceneTree

const Icons := preload("res://godot/ui/core/icons.gd")

func _init() -> void:
	var img := Image.new()
	img.load_svg_from_string(Icons.CREST, 640.0 / 260.0)
	var out := Image.create(900, 520, false, Image.FORMAT_RGBA8)
	out.fill(Color("#201a17"))
	out.blend_rect(img, Rect2i(Vector2i.ZERO, img.get_size()), Vector2i((900 - img.get_width()) / 2, (520 - img.get_height()) / 2))
	out.save_png("res://godot/ui/theme/textures/boot_splash.png")
	var ic := Image.new()
	ic.load_svg_from_string("<svg viewBox=\"60 10 140 120\">" + Icons.CREST.substr(Icons.CREST.find(">") + 1), 256.0 / 140.0)
	var sq := Image.create(256, 256, false, Image.FORMAT_RGBA8)
	sq.blend_rect(ic, Rect2i(Vector2i.ZERO, ic.get_size()), Vector2i((256 - ic.get_width()) / 2, (256 - ic.get_height()) / 2))
	sq.save_png("res://godot/ui/theme/textures/icon.png")
	print("splash and icon written")
	quit()
