# The ink battlefield
A mountain path along a ridge. Both sides fall away in black, stepped wedges of rock into cream mist; peaks and pines rise from it.
Three flat tones (paper, wash, ink), ink outlines, few colours: parchment, ink, dusty teal, faded ochre. Units are the only full colour.
How it is dealt from sections: `docs/battlefields.md`.

## Parts
- `deal.gd`: which sections lie where. `far`, `near`, `path`, `back`, `marks`, `camps`: the sections. `kit.gd`: `Ink` models flat faces that know
  their own edges, `Brush` lays strokes on the path, `Site` is a section's place and dice, and shapes many use. `plants.gd`: what grows.
- `field.gd`: draws it. `brink()` is the rock's edge, `rim()` the path's, both from the sections' `edge` points (`_shape`) and the slow `_sway`; `_cliffs`
  hangs the wall under the brink; the paving, the edge's ink line, the rings round the towers and the raked ground by the base are laid over all
  sections as one. `_tell()` gives every shader the lane's place and size, fog and calm.
- `ink_inc.gdshaderinc`: the gorge's mist (four washes by height, no transparent layers), far things pale, the darker mist of the minimap.
- `ink.gdshader` (tones, dry brush, facet lines, its own light(); tone 12 is falling water and runs), `hull.gdshader` (outlines: inverted hulls,
  even at any zoom). `road.gdshader` (y 0), `stroke.gdshader` (all ink on the path; y 0.012, priority -10), `scorch.gdshader` (the twist, -7).
- `floor`, `grass`, `leaf` shaders: the gorge's floor, swaying grass, falling leaves and birds.
- A plant is two meshes: what is seen from above, and trunk plus undersides for outline and shadow. Made once, kept in a static var.
- `ink.png` (1024, 5.3 MB on the card, uncompressed because its channels are thresholds), painted by `python3 paint_ink.py`.
- While it is in a window it turns on 2x MSAA (outlines need it) and puts it back when it leaves.

## Rules for a section
- Nothing solid over 0.15 m on the walking ground, and on the near side nothing between it and the camera (about a metre over the path, more further out).
- Triangles: far, near and back 250 to 700, a landmark up to 2500, path 500, about five plants. All of it is made in GDScript as a battle loads.
- It must look right mirrored (else `"mirror": false`) and stretched by a third: place by share of the length. `"often"` under 1 for a showpiece.
- In the path's middle only thin, pale marks: `path.gd` `line()` and `area()` see to it.
- No bright colours: red and blue are the teams'.

## Numbers (before the sections)
Same fight, software renderer, 1280x800: 260 draw calls (240), 574 thousand triangles (577), 305 to 315 ms a frame (341 to 344).
Laid headless: 127 ms solo (93), 170 for four players (119).
Contrast of the units with the lane (1600x900): dE 60.1 (60.7), weak% 5.7 to 8.5 over four battlefields (5.7).

## Weak spots
- White and bone units sit closest to the pale path. It sits at L 74 to 79, about 20 dE from the units' cream.
- Tall landmarks near the enemy's end reach the top of the picture, under the HUD.
- Never measured on a real Steam Deck; 2x MSAA is its largest cost there (SSAO is off in exchange).
