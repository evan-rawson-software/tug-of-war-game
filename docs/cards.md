# Building cards and the shop shelf

How buildings are shown wherever the player picks one: the starting draft, battle rewards, elite and loss rewards,
the market, the deck list and the loadout. The code is `src/cards.js`; the CSS is the "building cards and the shop
shelf" block in `src/index.html`. This page is the spec the Godot port copies.

## The shelf

Every pick screen is a **shelf**: a grid of small tiles, like a shop counter. A tile shows only what you need to
compare at a glance:

| Part | What it shows |
|---|---|
| Rarity strip | The tile's top edge in the rarity colour (Bronze, Silver, Gold) |
| Picture | The building's 3D model, so its shape and footprint show (see Pictures below) |
| Name | Cinzel, two lines at most |
| Badges | Faction and element, and the aura mark on aura buildings (icons, below) |
| Footer | Price in crowns or gold (red when you can't afford it), a Deal or Sold note, and on the loadout a `+ Add` button |

**Choosing a tile.** Tapping (or clicking, or pressing A on a controller) a tile selects it, and the **inspector**
opens right under that tile's row, with a pointer to the tile. The inspector holds the full stat sheet and the
action buttons (`Take`, `Buy`, `+ Add to loadout`). On the draft, reward and market screens the first tile (on the
market, the first one you can afford) starts selected, so the action button is always on screen. The deck list and
the loadout start with nothing selected.

**Hover.** With a mouse, hovering a tile floats the same stat sheet beside it, without selecting it. Phones and
controllers use the tap instead, since they have no hover.

**Icon tooltips.** Every icon has a tooltip: on hover with a mouse, on a tap on a phone (it stays about 2.5 seconds,
or until you scroll). Screen readers read the same words from each icon's label.

Grid sizes: tiles are at least 104 px wide (3 across on a 360 to 390 px phone), and at least 130 px from 700 px up.

## The stat sheet (inspector and hover)

1. Big picture beside the name, the badges, and the footprint, drawn.
2. Spawners only, the unit before what it does: its name and count (`2× Pikeman`), with "flying" in words when it flies,
   damage type and armor; then health, damage per attack and interval, range, speed.
3. **Ability**: the ability's name in bold, then one short line (`Burn: Enemies hit burn for 3s.`).
4. Auras only: what touching spawners gain.
5. The two upgrade paths (below).

The long ability text in `data.js` is still the source of truth for the rules; `cards.js` keeps a short version of each
(`SHORT`). `tests/cards.js` fails if a number in a short line isn't in the full text, so a balance change that forgets the
card shows up. The partner mechanic is being removed (Evan, 2026-12-22), so the cards say nothing about it, whether or not
the data still has its fields.

The footprint is an outline around the tiles the building takes, never "2×2" in words. It is drawn from the building's cell
list when it has one (`cells` or `shape` in `data.js`: `[[x, y], ...]`, `['x,y', ...]` or rows of text like `['X.', 'XX']`),
and otherwise fills its `w` by `h` rectangle. In battle it turns with the building.

## Compact card

Screens that keep one card per building (the upgrade pick in rewards, the Forge and the upgrade event) use the
compact card: a small picture beside the name and badges, then one line with the unit's name and the ability.
The battle info panel uses the same parts.

## Icons

Round badges, 22 px (18 px in the build menu). The glyphs are simple line drawings in `GLY` in `cards.js`; the
faction and element glyphs are the same ones the 3D banners use in `screens3d.js`.

| Badge | Look | Glyphs |
|---|---|---|
| Faction | Filled in the faction colour, white glyph | Humans, Dwarves, Elves, Orcs, Undead, Demons |
| Element | Dark disc, glyph in the element colour | Fire, Frost, Storm, Earth, Shadow, Light |
| Aura | Brass disc, dark glyph; spawners and unit types have no icon (Evan, 2026-12-22) | Radiating ring |
| Damage type | Brass disc, tooltip says strong and weak against | Slashing, Piercing, Magic, Siege |
| Armor | Brass disc, tooltip says weak to and resists | Unarmored, Light, Medium, Heavy |
| Rarity | A gem in the rarity colour | Bronze, Silver, Gold |
| Footprint | An outline around faint tiles | |
| Health | A filled red heart | |
| Damage | A plain sword | |
| Range | An archery target, red and cream rings | |
| Speed | A gust of wind | |
| Market | Relic gem; tower walls and arrows | |

Tooltips are written like this: `Fire element`, `Aura: boosts the spawners it touches`,
`Piercing damage: strong vs Light, weak vs Heavy`, `Takes 4 tiles`.

## Pictures

`Screens3D.shot(def)` renders the same miniature the 3D scenes use (`mini()`) into a 240×200 transparent picture
with its own small renderer, one per frame, and caches it per model (kind, faction, element, footprint). Until the
3D module has loaded, and on devices without WebGL, a flat isometric drawing stands in: the footprint in stone,
walls in the faction colour, a gable roof for spawners, a pale top for aura buildings, and a
crystal in the element colour. Either way the shape shows.

Godot: render each building's scene once into a `SubViewport` with a transparent background at the same camera
angle (34° down, 38° around) and cache the texture.

## Names picked for this

Ability names that `data.js` didn't have yet, made up for the cards: Cloak (Spymaster's Lodge), Arc (Lightning Rod),
Dive, Regrowth (Heartwood Grove), Moonrise (Moonwell), Snipe, Undying (Bone Chill
Obelisk). The six spawners that replaced the economy buildings (2026-12-19) use their ability names from the approved
draft: Thunder charge, Flame spray, Quake, Hex. Since the unit abilities (approved 2026-12-19) seven units carry the
reworked abilities from that draft: Set spears (Pikeman), Challenge (Winterguard Knight), Consecrate (Paladin), Howl
(Frost Wolf), Bristle (Ironhide), Harpoon (Wyvern Rider) and Breach shot (Dawn Cannon). The screen pieces are called the shelf, tiles, and the
inspector.

## Upgrade paths on the cards

Every full stat sheet (hover, inspector, deck, head-start cards) ends with "Pick one at level 4" and the building's two
upgrade paths side by side, each in its own box with "or" between them, so it's clear only one can be picked (Evan,
2026-12-22). A box has a gold letter disc (A or B), the path's name in bold and its one line, plus "Grows each level." where
the path has a number to grow. In battle the building details show only the picked path (or both until one is picked), and the
battle strip offers the pick as two big buttons, one per path, each with the name and its line (side by side on a wide
screen, one under the other on a phone). The picked path shows as a chip ("B: Skyguard") on the strip, the battle report
and the scouted list, as "Lv 5 B" on the build grid, and on the 3D model as a small standard on the plinth's left edge:
a gold spearhead for A, a round gold shield for B.
