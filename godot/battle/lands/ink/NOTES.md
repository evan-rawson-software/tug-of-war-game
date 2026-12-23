# Ink Legend
A mountain path along a ridge. Both sides fall away in black, stepped wedges of rock into cream mist; peaks and pines rise from it.
Three flat tones (paper, wash, ink), ink outlines, few colours: parchment, ink, dusty teal, faded ochre. Units are the only full colour.

## Parts
- `field.gd`: everything, laid out from the seed; sizes from half_len, half_wide, edge and base_box, so co-op's lanes come out right.
  `path_edge` is the walkable path's rim, `cliff_edge` the ridge's; `_at(x)` puts a place on solo's lane onto this one; `Ink` models flat
  faces that know their own edges, `Brush` lays strokes on the path. `_tell()` gives every shader the lane's place and size, fog and calm.
- `ink_inc.gdshaderinc`: the gorge's mist (four washes by height, no transparent layers), far things pale, the darker mist of the minimap.
- `ink.gdshader` (tones, dry brush, facet lines, its own light()), `hull.gdshader` (outlines: inverted hulls, even at any zoom).
- `road.gdshader` (y 0), `stroke.gdshader` (slabs, cracks, rings, edges; y 0.012, priority -10), `scorch.gdshader` (the twist, priority -7).
- `floor`, `grass`, `leaf` shaders: the gorge's floor, swaying grass, falling leaves and birds.
- A pine is two meshes: what is seen from above, and trunk plus undersides for outline and shadow. Made once, kept in a static var.
- Landmark: two crossed trunks with a rope ring and a broken rope bridge to a lone pillar.
- `ink.png` (1024, 5.3 MB on the card, uncompressed because its channels are thresholds), painted by `python3 paint_ink.py`.
- While it is in a window it turns on 2x MSAA (outlines need it) and a lighter vignette, and puts both back when it leaves.

## Numbers (before)
`lane`: 260 draw calls (271), 304 thousand triangles (404); the land alone 163 (263). Ground: at most 10 texture reads a pixel (11).
Built headless on a quiet machine: 0.3 s the first time, 75 ms after that; co-op for four 0.13 s.
Contrast of the units with the lane (contrast.py): dE 50.8 (50.1), dL 37.6 (40.0), blue 84.7 (79.1), red 61.5 (64.5), cb 47.9 (47.2), weak% 7.1 (8.1), busy 3.1 (6.5).

## Weak spots
- Two things trade off: a darker path helps cream units, a paler one dark units. It sits at L 79, about 20 dE from the units' cream.
- The base's border and weeds have no ink yet.
- Never measured on a real Steam Deck; 2x MSAA is its largest cost there (SSAO is off in exchange).
