# Grim Steel (battlefield "steel")
An old paved road sinking into the mud after days of rain: a pale, calm band of wet stone through dark mud, straw and standing water, a burnt farm and the enemy's
hide camp, under broken cloud and a low cold sun. The last boss is always fought here, so the stones round the enemy's tower are sooty.

## Parts
- `field.gd`: light, the ground's grid (even steps where things stand, wider beyond), water and mist sheets, and the layout, dealt from the seed. x is given as on solo's lane and
  stretched by `_k`; `W` is how much wider the lane is; a road over 15% longer gets more (a barn, stakes, trees, tents, a cart).
- `pieces.res`: every wall, wagon, tree, tent and banner, baked. To make it again: `godot --headless --path . -s godot/battle/lands/steel/bake.gd` (`bake.gd` has the pieces, `forge.gd` the bench they
  are modelled on; the game runs neither). A name can have parts: `+cloth`, `+cards` (boughs, twigs), `+shade` (a plain cone that only throws the pine's shadow).
- `land.gdshader`: the whole ground in one opaque surface. `water`, `mist`, `smoke`, `grass`, `cloth`, `cards`, `flame`, `props`, `char` (Scorched Ground), `sky` (seen only in what is wet).
  `surface` is the pieces' skin, `clouds` the drifting light, `seen` the way out to both renderers.
- Side colours: a vertex says "dyed" (UV2.x 8 to 10), INSTANCE_CUSTOM.x whose; `dye0`, `dye1` are uniforms, so set_teams lays nothing again. `still` = 1 is Calm effects.
- `paint.py`: every texture from scratch (numpy, scipy, PIL; `python3 paint.py [name]` in this folder). `layers.png` is eight squares that `layers.png.import` makes a texture array.

## Numbers (seed 7, `lane` shot; as it was in the first pictures in brackets)
- 342 draw calls (243), 400 thousand triangles (630); 4 players 392 and 509 thousand.
- Texture reads a pixel: 5 on the dry road, 8 in its puddles, 9 at worst; the water 5, over at most 4 of the ground's; the scorched strip 3, over 6.
- Textures 14 MB on the card, BC7 (52, uncompressed).
- Laid in about 310 ms the first time, 40 to 60 ms after that, 4 players the same (1120 and 600).
- Frame time in software 710 ms with the bare pictures (941; the meadow 517).
- contrast.py: dE 41.2 (41.3), dL 26.5 (26.6), blue 69.0 (69.1), red 61.7 (61.8), colourblind 36.9 (37.1), weak 11.5% (11.5).

## Weak spots
- The software renderer unpacks BC7 very slowly (4.7 s a frame): use LAND_RAW=1 for pictures there. A graphics card does it for free. Not measured on a Deck.
- The ruined barn on co-op's lanes is the farmhouse again, turned and smaller. The flooded hollow is a painted reflection, not a mirror.
- Compatibility: the road is paler and there is no contact shade.
