# Building cards and the shop shelf

How buildings are shown wherever the player picks one: the starting shop, battle rewards, elite and loss rewards,
the market and the deck list. The Godot game is the one this page describes (`godot/ui/core/kit.gd`
`sheet()` and `badges()`, `card_text.gd`, `icons.gd`, `tile.gd`, `shelf.gd`, `unit_stage.gd`), after Evan's notes of
2026-12-22. The browser demo (`src/cards.js`) has the same sheet without the unit stage, and places its inspector differently (below).

## The shelf

Every pick screen is a **shelf**: a grid of small tiles, like a shop counter. A tile shows only what you need to
compare at a glance:

| Part | What it shows |
|---|---|
| Rarity strip | The tile's top edge in the rarity colour (Bronze, Silver, Gold) |
| Picture | The building's 3D model, so its shape and footprint show (see Pictures below) |
| Name | Cinzel, two lines at most |
| Badges | Faction, element and rarity, and the aura mark on auras (icons, below) |
| Footer | Price in crowns or gold (red when you can't afford it) and a Deal or Sold note |

**Choosing a tile.** Clicking a tile (or pressing A on a controller) selects it, and the **inspector** shows its full
stat sheet and action buttons (`Take`, `Buy`, `Add` or `Remove`). The inspector is a parchment panel in a fixed place,
usually on the right, so nothing moves when you choose. A tile starts selected (on the market, the first one you can
afford), so the action button is always on screen. With a controller or the keyboard, pressing the chosen tile again
takes it. In the browser demo the inspector opens under the chosen tile's row instead, and the deck
list starts with nothing selected.

**The roll mark** (`godot/ui/core/roll_mark.gd`; Evan, 2026-12-22: "a rarity indicator that tells you at a glance how close to the
maximum rolls each building is"). Every copy you own or are offered wears a frame in its roll's colour round its picture, and seven
pips, one lit for the worst rank up to all seven for the best, so colour is never the only sign. Enemy buildings show none.

| Rank | Colour | Share of the way from worst to best roll | How often |
|---|---|---|---|
| Cracked | red | under 25% | 12% |
| Dull | grey | 25% | 24% |
| Fair | white | 42% | 27% |
| Fine | green | 58% | 21% |
| Choice | blue | 75% | 12% |
| Masterful | orange | 90% | 3% |
| Flawless | holographic (drifts slowly, still with Calm effects) | 99% | 1 in 289 |

The names and cut-offs are `RUN_CFG.rollRanks`; `Run.rollRank(roll)` gives the rank. On the stat sheet each rolled number takes the
colour of its own roll, at most orange. The tile's top edge stays the rarity colour.

**Hover.** With a mouse, hovering a tile shows its sheet in the inspector without selecting it; leaving brings the chosen
one back. In the demo a hovered tile's sheet floats beside it. Controllers and phones have no hover.

**Icon tooltips.** Every icon has a tooltip: on hover with a mouse, on a tap on a phone (it stays about 2.5 seconds,
or until you scroll). Screen readers read the same words from each icon's label.

Grid sizes in the demo: tiles are at least 104 px wide (3 across on a 360 to 390 px phone), and at least 130 px from 700 px up.

## The stat sheet (inspector and deck list)

1. The building's picture beside its name, its badges, and its **footprint**: the tiles it covers drawn as a little
   plan (`Kit.footprint(def)`), never as `2×2`. The tooltip says how many tiles.
2. Spawners: the **unit stage** (below) beside `2× Pikeman` in bold, then the ability on its own line
   (`Reach: Pikemen hit flyers.`). The tooltip on the unit's name says what its kind does (flying, siege and so on).
3. Spawners: health, damage per attack and interval, range, speed, damage type and armor, as icons with numbers.
4. Auras: the ability and what touching spawners gain, with no stage and no stats.
5. The two **upgrade paths**, side by side in two boxes with "or" between them, under "Pick one at level 4". When both
   grow with later levels that line says so; when one does, its box says so.

There is no icon for the building's kind or the unit's type. The long
ability text in `data.js` is still the source of truth for the rules; the short version is written
once, in `src/cards.js` (`SHORT`), and `tools/export-godot-data.js` copies it into `game_data.json` for the Godot cards and
the battle. `tests/cards.js` checks every number on a card against the rules.

**The footprint.** `card_text.gd` `cells_of(x, turned)` gives the tiles of a building definition or a placed building
as `[Vector2i]` from (0, 0): the cell list it carries (`cells` or `shape`, a list of `[x, y]`), else its whole `w` by
`h`. `icons.gd` draws them: `footprint(cells)` a texture, `footprint_bb(cells)` the same picture for a rich text line.
Everything that shows a size uses these, so any shape (L, T, S) shows as it is.

**The unit stage** (`unit_stage.gd`, its world in `unit_stage_rig.gd`). The unit's battle model, in the art set in use,
stands on grass and strikes a practice dummy over and over: the blow lands on the clip's hit frame and the dummy rocks;
archers' arrows, siege shots and casters' orbs fly to it. One stage moves at a time, in one small SubViewport drawn at
the size it shows at, with no shadows; it stops while hidden and frees itself 30 seconds after the last one goes. Models
load off the main thread. It uses the full models, since the light copies lose shafts, poles and chains up close. In
a list (`sheet(def, {"still": true})`, the deck list) every unit is a still picture, and only the sheet under the pointer
or with the controller's focus moves. With Calm effects on, everything holds the moment of the blow. Headless: nothing
is drawn.

## Refreshing in place

A reroll, a pick, a buy, a sale or a new co-op view of the step already on screen redraws the same screen at once: no
curtain, no slide-in, and the scroll, the chosen card and the controller's focus stay (`main.gd` `show_screen`,
`screen.gd` `place` and `put_back`). For a quarter of a second after it, a second press is ignored, so a double click
can't take two. The curtain is only for moving to another screen.

## Compact card

Screens that keep one card per building (the upgrade pick in rewards, the Forge and the upgrade event) use the
compact card: a small picture beside the name and badges, then the ability line (the browser demo; Godot shows the
full sheet there). The battle's details panel leads with the unit and its ability, then the stat icons, the next level
and the two path boxes.

## Icons

Round badges, 22 px (18 px in the build menu). The glyphs are simple line drawings in `GLY` in `cards.js`; the
faction and element glyphs are the same ones the 3D banners use in `screens3d.js`.

| Badge | Look | Glyphs |
|---|---|---|
| Faction | Filled in the faction colour, white glyph | Humans, Dwarves, Elves, Orcs, Undead, Demons, Beastkin (a paw), Automata (a hex nut) |
| Element | Dark disc, glyph in the element colour | Fire, Frost, Storm, Earth, Shadow, Light |
| Aura | Brass disc, a radiating ring; only on buildings that send no units | |
| Damage type | Brass disc, tooltip says strong and weak against | Slashing, Piercing, Magic, Siege |
| Armor | Brass disc, tooltip says weak to and resists | Unarmored, Light, Medium, Heavy |
| Rarity | A gem in the rarity colour | Bronze, Silver, Gold |
| Footprint | Gold tiles in one dark outline, in the building's real shape | |
| Stats | Painted pictures with a dark edge, the same on parchment and dark panels: `Icons.heart()`, `sword()`, `target()`, `gust()` | Health: a filled red heart. Damage: one sword. Range: an archery target with an arrow. Speed: a gust of wind |
| Market | Relic gem; tower walls and arrows | |

The stat pictures are the files `godot/battle_ui/icons/s_hp.svg`, `s_dmg.svg`, `s_range.svg` and `s_speed.svg`; the
battle's rich text names the same files (`ui_skin.gd` `img("s_hp")`).

Tooltips are written like this: `Fire element`, `Aura: boosts the spawners it touches`,
`Piercing damage: strong vs Light, weak vs Heavy`, `Takes 3 tiles`.

## Pictures

`Screens3D.shot(def)` renders the same miniature the 3D scenes use (`mini()`) into a 240×200 transparent picture
with its own small renderer, one per frame, and caches it per model (kind, faction, element, footprint). Until the
3D module has loaded, and on devices without WebGL, a flat isometric drawing stands in: the footprint in stone,
walls in the faction colour, a gable roof for spawners, a pale top for aura buildings, and a
crystal in the element colour. Either way the shape shows.

Godot does the same in `godot/ui/core/pictures.gd`: each building once, in a `SubViewport` with a transparent background, from
34° down and 38° around, cached by its look.

## Names picked for this

Ability names that `data.js` didn't have yet, made up for the cards: Cloak (Spymaster's Lodge), Arc (Lightning Rod),
Dive, Regrowth (Heartwood Grove), Moonrise (Moonwell), Snipe, Undying (Bone Chill
Obelisk). The six spawners that replaced the economy buildings (2026-12-19) use their ability names from the approved
draft: Thunder charge, Flame spray, Quake, Hex. Since the unit abilities (approved 2026-12-19) seven units carry the
reworked abilities from that draft: Set spears (Pikeman), Challenge (Winterguard Knight), Consecrate (Paladin), Howl
(Frost Wolf), Bristle (Ironhide), Harpoon (Wyvern Rider) and Breach shot (Dawn Cannon). The screen pieces are called the shelf, tiles, and the
inspector.

## Upgrade paths on the cards

Every full stat sheet ends with the building's two upgrade paths as two boxes with "or" between them, each with the
path's name and its one line. In battle the building's details show the same two boxes, with the letters of the command
card's two buttons (A and B), until one is picked; they come first when the next upgrade picks one, and after that only
the picked path shows. It also shows as a chip ("B: Skyguard") on the battle report and the scouted list, and on the 3D
model as a small standard on the plinth's left edge: a gold spearhead for A, a round gold shield for B.
