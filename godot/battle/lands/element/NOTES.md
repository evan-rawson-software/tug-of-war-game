# Living Element
Dusk in a broken world held together by magic. The lane is a colossal bridge of cut slabs over an abyss of slow cloud; a river of pale
light runs far below, behind the middle of the lane. Your side is cool (moonstone, blue dusk), the enemy's warm (rose gold, rose dusk).

## Parts
- `field.gd`: all of it is built in code, in the battlefield's own frame. `Facets` makes flat-shaded meshes that know each edge (plain, chipped, seam of light).
  - `_deck` lays the bridge once, at the start of `build_scenery`, for whatever lane and base came before: paving cells over the lane, yards, base and
	camp, the bright ring round each tower, and `_body`, the rock under them. It is the same for every seed; the last four sizes are kept (`_laid`).
  - `build_scenery`: broken ring, islands (`_island` + `_dress`), the foreground (`_hero`, `_trail`), chips, chains (`_tie` hangs each where the
	bridge's edge hides none of it), banners, camp. Places are given as the player sees them (`at_far`, `at_near`, `_lean` from the camera's own
	angle), spread by the lane's length, with more islands on co-op's. The islands on chains lie in a bay of the edge, so they stay in the picture.
- `living.gdshaderinc`: what the shaders share (bob, calm, their own fog, thin near the player). `facet` stone and paving, `crystal`, `abyss` (a bowl of
  cloud and river that fades into the background's colour when seen from low down), `cloth` (team colours are uniforms), `fall`, `mote`.
- `paint.py` paints `noise.png` (1024) and `cloud.png` (2048).

## Numbers (first version in brackets)
- `lane`: 233 draw calls, 222k triangles (240, 221k); four players 294 and 290k. Texture reads a pixel: paving 5, other stone 5, abyss 5 (8, 8, 5).
- Textures: 28 MB uncompressed, about 7 MB with VRAM compression.
- Laid in about 200 ms solo and 300 to 400 with four players (220, 310); the first time in a sitting some more. New team colours: under 2 ms.
- `lane,empty`: dE 43.4 (42.4), dL 24.3 (22.9), blue 72.8 (69.7), red 68.3 (68.4), cb 35.7 (34.6), weak 7.6% (7.8), lane brightness 59.8 (56.8).
  Ink Legend's blue on the lane: dE 81, red 82, cream 35, its black outline 57.

## Weak spots
- The slabs are sage and lichen: greyer or bluer ones cost the blue team contrast, yellower ones look like khaki.
- Fine bright edges on the bobbing islands crawl a little with no anti-aliasing.
- The Compatibility renderer shows it paler, with thicker fog on the islands than on the clouds.
- With four players the bridge is a wide plain; its chains look short from that far off.
