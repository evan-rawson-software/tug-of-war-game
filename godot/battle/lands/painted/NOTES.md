# Painted Heroes

An old raised causeway through a hand-painted valley: bulging flagstones worn into warm earth where units fight, fat kerb stones, a broken stone bank,
and land with real height round it. A stream falls over the far cliffs, pools, passes under the road through an arch and drops over a ledge in the foreground.
Late-morning sun from the upper left, violet shadows, cloud shade beside the lane only, warm haze far off. The enemy's end turns to autumn, thorns and a camp.

## Parts
- `field.gd`: light, the ground plan (`edge`, `gone`, `steps`, `_rise`), the terrain grid, the layout from the seed. Every size comes from half_len() / half_wide(); a longer or wider lane gets more of everything.
- The terrain is one mesh, floor and land (`road`): 0.8 m steps round the road, ever wider to the horizon; its rows are worked out on several threads. The floor is flat at y 0. `high`, `off` and `dry` read the same grid when things are placed.
- `shapes.res`: every rock, tree, banner and tent, copied about with `put()`. Sculpted by `shapes.gd`; after a change there: `godot --headless --path . -s godot/battle/lands/painted/bake.gd` (2 s).
- `common.gdshaderinc`, `light.gdshaderinc`: each surface gives a colour in light and one in shade, the sun only picks between them. Slow things (autumn, cloud shade) are read at the corners (`lie`), not at every pixel.
- Flagstones are there or gone as a whole: stone_id.png holds the middle and the luck of each pixel's stone, stone_id2.png of the one across the nearest seam. Nothing is baked per lane size.
- `paint.py` paints all textures from nothing (`python3 paint.py [stone earth grass brush leaves yard]`, 35 s; needs numpy, scipy, PIL). Import them VRAM compressed, high quality, with mipmaps; the two stone_id lossless and without mipmaps.
- Moves: water, trees, grass, banners, flames, leaves and motes, cloud shade. Calm effects: `lane.z` and `wind` go to next to nothing, only the water runs.
- set_teams only repaints the banners and tents (`_wear`); nothing is built again.

## Numbers (seed 7, `lane` shot; in brackets: before)
- 300 draw calls (280), 422 thousand triangles (691 to 755), co-op for four 579 (811). One picture of the shadows; rocks and crowns throw them with plain shapes.
- Texture reads a pixel on the ground: 8 at the worst, at the road's lip; 6 on the floor (about 25). Textures 14 MB compressed (43).
- The scenery is laid in 0.1 s, the first time 0.3 s with its files (2.3 s). Frame time in software about 30% less than before.
- contrast.py: dE 44.4 (44.2), dL 28.6, blue 78.5, red 56.5 (57.2), cb 40.7 (40.3), weak% 8.7 (9.3); it moves by a point with the water and the leaves.

## Weak spots
- White and bone-coloured units come closest to the pale lane.
- Not measured on a Steam Deck. In Compatibility there is no ambient occlusion, else it looks the same.
- MultiMesh numbers always carry colour and custom colour: with only one of them, Compatibility reads the copies' colours wrong.
