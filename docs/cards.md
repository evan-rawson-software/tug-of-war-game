# Building cards and the shop shelf

How buildings are shown wherever the player picks one: the starting draft, battle rewards, elite and loss rewards,
the market, the pool list and the loadout. The code is `src/cards.js`; the CSS is the "building cards and the shop
shelf" block in `src/index.html`. This page is the spec the Godot port copies.

## The shelf

Every pick screen is a **shelf**: a grid of small tiles, like a shop counter. A tile shows only what you need to
compare at a glance:

| Part | What it shows |
|---|---|
| Rarity strip | The tile's top edge in the rarity colour (Bronze, Silver, Gold) |
| Picture | The building's 3D model, so its shape and footprint show (see Pictures below) |
| Name | Cinzel, two lines at most |
| Badges | Faction, element, type, and for spawners the unit's role (icons, below) |
| Footer | Price in crowns or gold (red when you can't afford it), a Deal or Sold note, and on the loadout a `+ Add` button |

**Choosing a tile.** Tapping (or clicking, or pressing A on a controller) a tile selects it, and the **inspector**
opens right under that tile's row, with a pointer to the tile. The inspector holds the full stat sheet and the
action buttons (`Take`, `Buy`, `+ Add to loadout`). On the draft, reward and market screens the first tile (on the
market, the first one you can afford) starts selected, so the action button is always on screen. The pool list and
the loadout start with nothing selected.

**Hover.** With a mouse, hovering a tile floats the same stat sheet beside it, without selecting it. Phones and
controllers use the tap instead, since they have no hover.

**Icon tooltips.** Every icon has a tooltip: on hover with a mouse, on a tap on a phone (it stays about 2.5 seconds,
or until you scroll). Screen readers read the same words from each icon's label.

Grid sizes: tiles are at least 104 px wide (3 across on a 360 to 390 px phone), and at least 130 px from 700 px up.

## The stat sheet (inspector and hover)

1. Big picture beside the name, the badges, and the footprint (`2×1` with little tiles).
2. **Ability**: the ability's name in bold, then one short line (`Burn: Enemies hit burn for 3s.`).
3. Auras only: what touching spawners gain.
4. Spawners only: the unit as icons: `2× Footman`, damage type, armor, then health, damage per attack and interval,
   range, speed.
5. **Partner**: the element icon, the word Partner, and one short line of what a partner adds
   (`Its units gain Burn.`). In battle it also says Active (with the partners' names) or Inactive.

The long ability text and partner text in `data.js` are still the source of truth for the rules; `cards.js` keeps
a short version of each (`SHORT`). `tests/cards.js` fails if a number in a short line isn't in the full text, so a
balance change that forgets the card shows up.

## Compact card

Screens that keep one card per building (the upgrade pick in rewards, the Forge and the upgrade event) use the
compact card: a small picture beside the name and badges, then the ability line and the partner line. The battle
info panel uses the same ability and partner lines.

## Icons

Round badges, 22 px (18 px in the build menu). The glyphs are simple line drawings in `GLY` in `cards.js`; the
faction and element glyphs are the same ones the 3D banners use in `screens3d.js`.

| Badge | Look | Glyphs |
|---|---|---|
| Faction | Filled in the faction colour, white glyph | Humans, Dwarves, Elves, Orcs, Undead, Demons |
| Element | Dark disc, glyph in the element colour | Fire, Frost, Storm, Earth, Shadow, Light |
| Type | Brass disc, dark glyph | Spawner (house), Economy (coin stack), Aura (radiating ring) |
| Unit role | Brass disc | Melee, Ranged, Caster, Siege, Flying |
| Damage type | Brass disc, tooltip says strong and weak against | Slashing, Piercing, Magic, Siege |
| Armor | Brass disc, tooltip says weak to and resists | Unarmored, Light, Medium, Heavy |
| Rarity | A gem in the rarity colour | Bronze, Silver, Gold |
| Footprint | Pill with tiny tiles and `w×h` | |
| Stats | Small glyph and a number | Health, damage, range, speed, unit count |
| Partner | Element badge and the word Partner | |
| Market | Relic gem; tower walls and arrows | |

Tooltips are written like this: `Fire element`, `Spawner: sends units up the lane each round`,
`Piercing damage: strong vs Light, weak vs Heavy`, `Partner: a touching spawner of the Fire element from another
faction`.

## Pictures

`Screens3D.shot(def)` renders the same miniature the 3D scenes use (`mini()`) into a 240×200 transparent picture
with its own small renderer, one per frame, and caches it per model (kind, faction, element, footprint). Until the
3D module has loaded, and on devices without WebGL, a flat isometric drawing stands in: the footprint in stone,
walls in the faction colour, a gable roof for spawners, a red or pale top for economy and aura buildings, and a
crystal in the element colour. Either way the shape shows.

Godot: render each building's scene once into a `SubViewport` with a transparent background at the same camera
angle (34° down, 38° around) and cache the texture.

## Names picked for this

Ability names that `data.js` didn't have yet, made up for the cards: Trade (Crossroads Market), Cloak (Spymaster's
Lodge), Tithe (Tithe Chapel), Refund (Rune Forge), Arc (Lightning Rod), Deep vein (Motherlode), Bombard (Dawn
Cannon), Dive, Regrowth (Heartwood Grove), Moonrise (Moonwell), Barter (Frostfang Bazaar), Sky hunters, Snipe,
Undying (Bone Chill Obelisk), Blood price (Soul Market). The screen pieces are called the shelf, tiles, and the
inspector.
