# Toy Box

The battle is a table-top playset in a bright studio: a lacquered jigsaw lane with a kerb of rounded blocks, flocked turf plates on
birch plywood stacked like landscape layers, wooden toys, and the oak table it all stands on.

## Parts
- `field.gd`: layout, in the lane's own frame. `edge()` and `road_outline()` are one smooth shape for lane, tower yards and base court; `outside()`
  measures from it (`_measure()` keeps it in a table). `M(x, z)` moves scenery out for a wider or longer lane, `_big()` makes trees and toys a little
  larger there; a longer lane also gets more trees, bushes and table toys and a second castle. `fits()` / `take()` keep things on level, empty ground.
  Per seed: pond and bridge, windmill and castle on either side, two castle builds, tree stands, which toys lie where.
- `toy.gd`: the modelling kit (rounded boxes, turned pieces, cut-outs, swept rails). Pieces are made once and kept; `commit()` merges them on worker
  threads into one mesh per 26-unit strip, and a far plainer one per two strips that only throws the shadows (`cast` off: none).
- `toy.gdshader`: one material for everything, chosen per vertex. `road.gdshader`: jigsaw, bevels and tower dais worked out in the shader, so any lane size works.
- `table.gdshader`, `water.gdshader` (resin pond with the studio window in it), `studio.gdshader` (sky, for reflections only).
- `paint.py` paints `table.png` (2048) and `detail.png` (512: grain, felt, blotches, speckle): run it in this folder. The `.import` files ask for
  compressed textures with mipmaps; import again after painting.
- Moves: sails, a train that goes into one tunnel and comes out of the other, boat, flame, ripples. Calm effects: all but the ripples stand still.
- Thick Fog: haze from the lane's middle outward, and cotton wool along the far steps.

## Numbers (seed 7, lane shot with units; before in brackets)
252 to 259 draw calls (263), 319k triangles (665k); four players 308 and 432k. Ground: 3 texture reads a pixel at most (3). Textures 3.0 MB compressed.
Laid in 280 to 400 ms the first time, 90 to 150 ms after (450 to 700); four players 210 to 260 ms, on a busy machine.
dE 48.1, dL 36.3, blue 76.2, red 63.0, cb 44.7, weak 7.0% (48.0, 36.1, 76.2, 62.7, 44.6, 7.0%).

## Weak spots
- White feathers, steel and bone are the units closest to the pale lane.
- No depth of field: it costs a full-screen pass and the lane hardly showed it.
