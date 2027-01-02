# Building cards and the shop shelf

How buildings are shown wherever the player picks one: the starting shop, battle rewards, elite and loss rewards,
the market and the deck list. The Godot game is the one this page describes (`godot/ui/core/kit.gd`
`sheet()` and `badges()`, `card_text.gd`, `icons.gd`, `tile.gd`, `shelf.gd`, `unit_stage.gd`), after Evan's notes of
2026-12-22.

## The shelf

Every pick screen is a **shelf**: a grid of small tiles, like a shop counter. A tile shows only what you need to
compare at a glance:

| Part | What it shows |
|---|---|
| Rarity strip | The tile's top edge in the rarity colour (Bronze, Silver, Gold) |
| Picture | The building's 3D model (see Pictures below) |
| Shape | The tiles it takes on the base, in the picture's top right corner (`Tile._plan`), on every card of a building: shops, rewards, events, the Forge, the deck (Evan, 2026-12-28: "You should see a buildings shape in the card in the shop / draft so you dont have to click on it to see the shape") |
| Role | What its unit is good for, in the picture's top left corner (`Tile._role`; `docs/roles.md`); beside a trait's badge, or under it where the shape is wide. None on an aura |
| Name | Cinzel, two lines at most |
| Badges | Faction, element and rarity, and the aura mark on auras (icons, below) |
| Footer | Price in crowns (red when you can't afford it); a Deal, Full price or Sold note stands over the card |

**One price on a card.** Crowns are the only price a card shows. What a building costs in battle is a small line in the
inspector, "Costs 500 gold in battle", for a building on offer (Evan, 2026-12-23: "In the shop, showing the gold cost of a building so
much prevalence is confusing to the player who may think that is the crown cost"). In battle the gold cost stays on the cards.

**What it brings.** A building you are offered (rewards, the market, the starting shop) shows what it takes your faction and element
counts to: `3 → 4` beside the badge on the tile, `Shadow 3 → 4` under the badges on the sheet (Evan, 2026-12-22: "Yes, show the count").
It is on gold when it reaches or passes 2, 4 or 6 (Aether's 1, 2 or 3). A copy that adds nothing shows just `3`, and a tag you own none of shows no number (unless this one switches a bonus on, as the first Aether does: `0 → 1`). To make
room the tile leaves rarity to its top edge, and the aura mark to the sheet when both counts show. `TagCounts.brings(run, def)` counts as
the battle does, relics and copies included.

**A building's sheet never says what a bonus does** (Evan, 2027-01-02: "only the buildings effects should be mentioned in the description. There
should be a way to see what all the faction bonuses are somewhere else"). Until then a line said it where the card switched a bonus on ("Add the
bonus line", 2026-12-24). Now the count's tooltip, the faction icon's and the chips' under your deck hold the whole bonus, all three steps
(`godot/ui/core/bonus_tip.gd`), and the **Bonuses** window has every one (below). Relics for a faction or element keep their line, and so does The Turncoat's
Oath, where the faction or element is what you pick. `godot/ui/tests/bonus_card_test.gd` checks every building.

**The Bonuses window** (`godot/ui/core/bonus_window.gd`). A button in the top bar of every run screen, before Deck so it never moves; in a battle it is in the menu. All
ten factions, six elements and Aether stand in it with your count and the steps it has reached; the one you point at, press or reach with a controller shows
its bonus beside them. It opens on the one you have most of. On the run's screens the counts are your whole deck's, in a battle what stands in your
base, with the words as Widow's Lantern, The Whirlpool or The Parley Stone change them. Test: `bonus_window_test.gd`. Pictures: `godot/ui/tools/bonus_shots.gd`.

A relic for a faction or element shows the same count: `3 → 4` under its name on the tile, `Storm 3 → 4` under its rule on the sheet
(Evan, 2026-12-22: "Yes, show it there too"). Relics with a rule of their own show none. What a relic's card looks like: `docs/relic-icons.md`, Round the picture. Where an event changes a building's faction or
element, each choice shows what that building would bring it to, and the tag it has now shows its count, then what it falls to (`4 → 3`)
once another is chosen. `TagCounts.relic_brings` and `retag_brings` work them out.

**Choosing a tile.** Clicking a tile (or pressing A on a controller) selects it, and the **inspector** shows its full
stat sheet and its action button (`Take`, `Buy`, `Sell`, `Upgrade`, or `Swap one out` while the deck is full). The inspector is a parchment panel in a fixed place,
usually on the right, so nothing moves when you choose. A tile starts selected (on the market, the first one you can
afford), so the action button is always on screen. With a controller or the keyboard, pressing the chosen tile again
takes it.

Where a relic, a boon or a ware is picked, pointing is choosing (`hover` in `shelf.gd`; Evan, 2026-12-26: "Yes, move it", when their rules moved to
the inspector): the card under the mouse, or the one the arrow keys or the controller reach, is the chosen one at once, with its own button, and
stays it when the mouse goes on. The way to the button leads over other cards: they show as they are crossed, and at the inspector the last card
the mouse stopped on (0.15 s) or clicked is back. Elsewhere a hovered card only shows while the mouse is on it. A tap chooses, as everywhere.

Your deck is a shelf too, with an empty place for each one it could still
hold (`docs/deck.md`).

**Painted cards** (`godot/ui/core/card_paint.gd`; Evan, 2027-01-02: "better indicate faction at a glance", "Maybe also indicate the element", then his
pick of three looks: "Painted cards"). Every card of a building says both by its looks:

- **Faction:** the card is the faction's colour (`Pal.FCOL`, as dark as light writing needs) with its crest large behind the name, so colour is never the only sign.
- **Element:** the picture stands on a ground in the element's colour (`CardPaint.GROUND`) with its glyph on both sides. Aether's is its night sky.
- **What stays:** the top edge is the rarity, the frame round the picture the roll, the badges carry the counts and the tooltips. Relics have their shrine (`docs/relic-icons.md`), land and wares stay parchment.
- **Writing** is light with a dark edge (`CardPaint.ink`). What was red or green on parchment stands on the tags' dark: a price you can't pay, the numbers of an
  upgrade (`UpgradeView.bright`), a count that falls.
- **Battle:** the cards of your hand are painted the same way (`CardPaint.hand`): the ground behind the picture, the faction round it and behind the name and the price,
  as they are in that battle (`as_here`).
- **Sheets** and the run's end show the building on its element's ground (`Kit.deck_pic`).

A new faction needs its colour and glyph (`Pal.FCOL`, `Icons.GLY`), a new element its `GROUND` too. Test: `godot/ui/tests/card_paint_test.gd`. Pictures: `godot/ui/tools/paint_shots.gd`.

**The roll mark** (`godot/ui/core/roll_mark.gd`; Evan, 2026-12-22: "a rarity indicator that tells you at a glance how close to the
maximum rolls each building is"). Every copy you own or are offered wears a frame in its roll's colour round its picture, and seven
pips, one lit for the worst rank up to all seven for the best, so colour is never the only sign. Enemy buildings show none. Each of the two
rolls, health and damage, goes up to 25% up or down (`RUN_CFG.rollMax`; 40% until 2026-12-25).

| Rank | Colour | Share of the way from worst to best roll | How often |
|---|---|---|---|
| Bad | red | under 25% | 13% |
| Poor | grey | 25% | 24% |
| Average | white | 42% | 27% |
| Good | green | 58% | 21% |
| Great | blue | 75% | 12% |
| Superb | orange | 90% | 3% |
| Perfect | holographic (drifts slowly, still with Calm effects) | 99% | 1 in 289 |

The starting shop always opens with at least one Superb or Perfect building.

The names and cut-offs are `RUN_CFG.rollRanks`; `Run.rollRank(roll)` gives the rank. On the stat sheet each rolled number takes the
colour of its own roll, at most orange. The tile's top edge stays the rarity colour.

**The roll's word.** The rank's name stands under the building's name, in the frame's own colour on a dark tag, so white and grey read on
parchment (Evan, 2026-12-24: "Yes, show the word"). `RollMark.tag(rank)` is the tag, `word_bb` the bare word for the battle's dark panels.
It is on every sheet (first in the row under the name), on cards from 138 wide (150 in a small window, `Tile.has_word`), in the upgrade
shelf ("Good → Superb"), and in battle in the details panel and the build cards' tooltips. The small cards of your deck in a market and
the battle's build buttons have no room for it: their sheet or tooltip says it. `godot/ui/tests/roll_word_test.gd` checks every name.

**The trait mark** (`godot/ui/core/trait_mark.gd`). A building found with a trait (`RUN.TRAITS`) wears a six-sided badge in the top left
corner of its picture: a dark glyph on the trait's own colour. Factions and elements are round, damage types square and armor a shield, so the
shape says "trait", and the glyph tells them apart without colour. The colours keep clear of the roll's.

| Trait | Badge |
|---|---|
| Thorns | a thorny stem on yellow-green |
| Shielded | a half-dark shield on violet |
| Volatile | a blast on yellow |
| Freezing | a snowflake with branched arms on ice blue |
| Vampiric | two fangs on rose |
| Splitting | a ball in two halves on sea green |

- **Cards:** the badge always, and the trait's word on a dark tag beside the roll's word. In a small window the tags close in, and a card with
  no room for both words keeps the badge alone.
- **Sheets:** the word beside the roll's, and one line, "Thorns: Melee attackers take 50% of their damage back.".
- **Upgrades** keep the trait, so the upgrade shelf and the run's end show it too.
- **Battle:** the badge on the right of the picture on your card, under the faction and element; the line in the tooltip, the details and the unit's
  panel. A unit's trait is never a chip as well.
- **Tooltip and screen readers:** the badge says the whole line and is named by its word.

A new trait needs a colour and a glyph in `trait_mark.gd`, a word in `battle_controller.gd` `TRAIT` and its numbers in `cards_test.gd`; the tests
fail without them. Pictures: `godot/ui/tools/trait_shots.gd`, and `screen_shots.gd --traits` for the battle.

**Unique buildings** (`"unique": true`, `GD.UNIQUE_BUILDINGS`; `godot/ui/core/uniques.gd`). Its card has a gold frame, a crown on its corner and
the word "Unique" where the roll's word goes; no pips, no rarity gem. On the sheet one more line says what it depends on as your deck is now
("Empty places in your deck: 3 (+60%)"), and the numbers under it, and on its card in battle, already count it. A new unique adds its case to `line()`, and
to `grow()` if its unit's numbers move. The first time one is on a shelf it is shown for about 2 seconds (`unique_reveal.gd`; any press skips it, shorter and
still with Calm effects), and a co-op team reads who found it. Until it has a model of its own, `look` in `game_data.json` names the building whose model it is
drawn with (`godot/battle/lent.gd`): one of the same shape, since each model stands on a plinth made for its shape. Its own files go before that, so once they are in, remove `look`.
Test: `godot/ui/tests/uniques_ui_test.gd`. Pictures: `godot/ui/tools/unique_shots.gd`.

**Hero buildings** (`"hero": true`, `GD.HERO_BUILDINGS`; `godot/ui/core/heroes.gd`). One unit, and an ability at each level up to 5 in place of the
two paths (Evan, 2026-12-29). The card has a star in a laurel on its corner; the word "Hero" stands beside the roll's on the sheet and in battle.

- **Sheet:** the unit's name without a number, its stats beside the stage, and a list of the five abilities, `Lv 1` to `Lv 5`: those learnt in full
  ink, the others paler with their level in an empty frame.
- **Battle:** the details and the unit's panel have the ability's line while there is one, and a chip for each from level 2 on. What the next
  level teaches stands by its numbers ("+ Hammer throw"), with its text in the Upgrade button's tooltip, and all still to come in the chip
  "Lv 4–5 abilities".

Test: `godot/ui/tests/hero_card_test.gd`. Pictures: `godot/ui/tools/hero_shots.gd`.

**Hover.** Where buildings are picked, a hovered tile shows its sheet in the inspector without being chosen; leaving brings the chosen
one back. Relics, boons and wares: see Choosing a tile. With a controller each tile shows as it is reached.

**Icon tooltips.** Every icon has a tooltip, on hover with a mouse.

**Element icons** say what the element is strong and weak against, with the other two elements' icons (Evan, 2026-12-22). The text
and the drawing are in one place, `element_tip.gd`: `Kit.element(e, px)` for an icon in a screen, `ElementTip.put(control, e)` for
any control, `ElementTip.bb(e)` in the battle HUD's own tooltips. A controller can't hover, so while one is in use the sheet has
a line under the badges ("Strong against, weak to") and the battle console a chip that takes the focus.

## The stat sheet (inspector and deck list)

1. The building's picture beside its name, its badges, and its **footprint**: the tiles it covers drawn as a little
   plan (`Kit.footprint(def)`), never as `2×2`. The tooltip says how many tiles.
2. Spawners: the **unit stage** (below) beside `2× Pikeman` in bold, then the ability on its own line
   (`Reach: Pikemen hit flyers.`). The tooltip on the unit's name says what its kind does (flying, siege and so on).
   Beside the name, in one word, is what the unit is good for (`Tank`, `Glass cannon`), with a line of tooltip: `docs/roles.md`. In battle
   the details panel and the build cards' tooltips have the word too.
3. Spawners, in two rows of three (with what your relics give it, or would once it's yours: `docs/deck.md`): health, armor and range over damage per attack and interval, damage type and speed. Armor and damage
   type are an icon with its name (Evan, 2026-12-23: "it is hard to tell what the damage and armor types of the units spawned by the
   building are"). In battle the details panel names them the same way, the build cards wear both icons in their lower corners, and a
   card's tooltip names them. What they are good and bad against shows beside the enemies met (`godot/battle_ui/matchups.gd`).
4. Auras: the ability and what units from adjacent buildings gain, with no stage and no stats.
5. The two **upgrade paths** (a hero's five abilities stand here instead: Hero buildings, above), side by side in two boxes with "or" between them, under "Pick one at Lv 4". A path
   gets stronger with every later level (a loading tip says so); only one that stops doing so says when.

There is no icon for the building's kind or the unit's type. The ability line (`card`) and the two paths' lines are written once, beside
the building's numbers in `godot/data/game_data.json`, in the words of `docs/word-list.md`. `godot/tests/cards_test.gd` checks every
number on a card against the rules, and that no old word comes back.

**The footprint.** `card_text.gd` `cells_of(x, turned)` gives the tiles of a building definition or a placed building
as `[Vector2i]` from (0, 0): the cell list it carries (`cells`, a list of `[x, y]`, made from `shape` in the data), else its whole `w` by
`h`. `icons.gd` draws them: `footprint(cells)` a texture, `footprint_bb(cells)` the same picture for a rich text line.
Everything that shows a size uses these, so any shape (L, T, S) shows as it is.

**The unit stage** (`unit_stage.gd`, its world in `unit_stage_rig.gd`, what it plays in `stage_scenes.gd`). The unit as you see it
in battle (Evan, 2026-12-23: "from the same perspective as the game"): a close cut of the lane from the battle camera's own angle
(`battle_camera.gd` `lane_look`, so the two stay the same), in the battle's light (`battle_view.gd` `world`) and on its road, with
your unit going left to right. The camera only stands closer than a battle's can.

- **A real battle.** Every scene is a tiny battle fought by the game's rules (`sim.gd`) and drawn by the battle's own code: units,
  shots, hits and health bars. The target is a practice dummy (`stage_dummy.gd`), drawn as one more kind of unit.
- **Moving, then striking** (Evan, 2026-12-23: "a second or 2 of the unit moving toward the enemy so you can get a sense of its
  movement speed"). The unit walks or flies in for 1 to 1.7 seconds at its real speed while the camera stands still, then the picture
  moves up to the fight and it strikes a few times. A path that changes its speed changes it here too.
- **Then its abilities, one by one** (Evan, 2026-12-23: "a looping animation of it moving, attacking and using its abilities one by
  one"). A short scene of 2 to 4.5 seconds for the unit's own ability, then one for its path once it has one, with the ability's name
  at the foot of the picture, and it starts over. While the player points at a path's box on the sheet, the stage shows that path,
  starting with its scene. The scenes are in `stage_plays/`, one file for each faction, one for the commanders' buildings, one for the uniques and one for the heroes, and `stage_scenes.gd` says how to write one. A hero's stage plays every ability it knows at the level shown.
  A scene may set a unit up (its health, when an ability is ready), but the rules do the rest. **A new spawner or path needs a
  scene:** `godot/tests/stage_test.gd` fails without one, and plays each to see that its ability really happens.
- **One thing isn't true to size:** units that shoot stand 6 to 9 m from the dummy, not at their full range (up to 24 m), or they
  would be too small to see. The range on the sheet is the true one.
- **Cheap.** One stage moves at a time, in one small SubViewport drawn at the size it shows at; it stops while hidden and frees
  itself 30 seconds after the last one goes. The ground and the models load off the main thread. It uses the full models, since the
  light copies lose shafts, poles and chains up close.
- **Auras** send no unit, so their sheet has no stage.
- **Stills.** With `sheet(def, {"still": true})`, for a list of many sheets, every unit is a still picture of its first blow, and only the
  sheet under the pointer or with the controller's focus moves. No screen uses it now: the deck shows one sheet at a time. With Calm effects on, everything holds that moment. Headless:
  nothing is drawn.

## Aether

The rare seventh element (1% of the buildings you are offered; the rules are in `sim.gd` `matchup` and `tagCounts`). Pictures:
`godot/ui/tools/aether_shots.gd`; tests: `godot/tests/aether_ui_test.gd`.

- **The find** (`godot/ui/core/aether_sky.gd`). A night sky with slow stars behind the building's picture and a soft sea-green light round
  the card. The roll's frame stays over it, holographic too. In the battle's build menu the sky is behind the picture. Nothing flashes, and with Calm effects it stands still.
- **What it does.** The tooltip (`element_tip.gd`, the one place) says `Strong against all elements +10% damage`; the sheet says it in one line.
- **Its count** is one like any other (`TagCounts.brings`): `1 → 2`. Its bonus switches on at 1, 2 and 3 (`GD.steps`), so the first one says `0 → 1` on gold.
- **Turncoat's Oath.** Aether stands greyed out at the end of the list as what the building is now, with its count. Only the Hollow Star makes it.
- **The Hollow Star.** The chosen building's sheet opens with it before and after: two pictures, an arrow, and the element icon beside each. Under them
  stand the price and the gain side by side, as big as each other: "Health 73 → 40" in red, "+10% damage against all" in green (Evan,
  2026-12-24: "Yes, show the gain"; an aura hits nobody, so it has no gain there). Then comes the sheet of what it becomes, with every count that moves. With a controller A on a card goes to the Transform button,
  since it can't be taken back.
- **The Alchemist's Vat.** Your deck as at the Oath of Three, the two you press get a green tick. Every card and the sheet show the health it would lose, "96 → 81" in red
  (`UpgradeView.dipped`). Then the two stand side by side with the trait's badge and its line, until Continue.
- **Run history** shows the sky behind the Aether buildings in its deck list.

## Refreshing in place

A reroll, a pick, a buy, a sale or a new co-op view of the step already on screen redraws the same screen at once: no
curtain, no slide-in, and the scroll, the chosen card and the controller's focus stay (`main.gd` `show_screen`,
`screen.gd` `place` and `put_back`). For a quarter of a second after it, a second press is ignored, so a double click
can't take two. The curtain is only for moving to another screen.

## Upgrades and the battle's box

Where a building is upgraded (the Forge, the Camp's Upgrade, the upgrade events) your deck is a shelf too: each card and its sheet show what the
building would become, its new roll, and health and damage old → new, green when they go up, red when Rough Diamond's bonus goes (`godot/ui/core/upgrade_view.gd`; `change` in
`tile.gd` and `Kit.sheet`). An aura has one such number, and in an Endless run a Perfect building shows its starting level. Only the Oath of
Three's shelf shows the least roll (`→ Great +`, "Rerolls to Great or better"), since its upgrades come with the win. In battle the box over
your cards has the building's stats, its ability, small chips that say more on hover, and what the next level gives.

## Icons

Round badges, 22 px (18 px in the build menu). The glyphs are simple line drawings, in `godot/ui/core/icons.gd` and, as files, in
`godot/battle_ui/icons/` (edit those by hand; a changed glyph changes in both places).

| Badge | Look | Glyphs |
|---|---|---|
| Faction | Filled in the faction colour, white glyph; the tooltip says its bonus (`godot/ui/core/bonus_tip.gd`) | Humans, Dwarves, Elves, Orcs, Undead, Demons, Beastkin (a paw), Automata (a hex nut), Dragonkin (a horned dragon's head), Tidefolk (two waves) |
| Element | Dark disc, glyph in the element colour; the tooltip says what it is strong against and weak to (`godot/ui/core/element_tip.gd`) | Fire, Frost, Storm, Earth, Shadow, Light |
| Aether | Night-sky disc, a filled star | A four-point star with an orbit ring |
| Aura | Brass disc, a radiating ring; only on buildings that send no units | |
| Damage type | A colored **square** (the colors of the battle report), tooltip says strong and weak against | Slashing: three cuts on steel. Piercing: an arrow on green. Magic: a spark on purple. Siege: a boulder over a wall on orange |
| Armor | A **shield** with a bar for each step, so it reads without color, tooltip says weak to and resists | Unarmored: hollow, struck through. Light: one bar, tan. Medium: two, teal. Heavy: three, blue with a gold rim |
| Rarity | A gem in the rarity colour | Bronze, Silver, Gold |
| Footprint | Gold tiles in one dark outline, in the building's real shape | |
| Stats | Painted pictures with a dark edge, the same on parchment and dark panels: `Icons.heart()`, `sword()`, `stopwatch()`, `target()`, `gust()` | Health: a filled red heart. Damage: one sword. Attack speed: a stopwatch, with the seconds between attacks. Range: an archery target with an arrow. Speed: a gust of wind |
| Trait | A six-sided badge (The trait mark, above) | |
| Market | A relic's own picture (`docs/relic-icons.md`); a deck of cards for Bigger deck; the element ring for New element; each on its stall (`ware_frame.gd`) | |

The stat pictures are the files `godot/battle_ui/icons/s_hp.svg`, `s_dmg.svg`, `s_haste.svg`, `s_range.svg` and `s_speed.svg`; the
battle's rich text names the same files (`ui_skin.gd` `img("s_hp")`).

The damage and armor icons are the files `godot/battle_ui/icons/k_*.svg`, drawn by `godot/battle_ui/tools/type_icons.py`, on every screen
(`Icons.type("Heavy")`, `UI.img("k_Heavy")`). Factions, elements and the aura mark are the round ones. A unit's role is a white mark on a
dark banner with a gold edge (`role_*.svg`, `Icons.role("Tank")`, `docs/roles.md`).

Tooltips are written like this: `Aura: affects units from adjacent buildings`,
`Piercing damage: strong vs Light, weak vs Medium`, `Takes 3 tiles`.

## Pictures

`godot/ui/core/pictures.gd` renders each building once (and once more in the enemy's colour for the battle report's enemy list), in a `SubViewport` with a transparent background, from 34° down
and 38° around, cached by its look.

## Names picked for this

As picked in December 2026. Since the text pass of 2026-12-24 a card uses the plain word where there is one (`docs/word-list.md`): Cloak is
Stealth, Arc Chain, Regrowth Regeneration, Challenge Taunt and Bristle Thorns.

Ability names the rules didn't have yet, made up for the cards: Cloak (Spymaster's Lodge), Arc (Lightning Rod),
Dive, Regrowth (Heartwood Grove), Moonrise (Moonwell), Snipe, Undying (Bone Chill
Obelisk). The six spawners that replaced the economy buildings (2026-12-19) use their ability names from the approved
draft: Thunder charge, Flame spray, Quake, Hex (replaced by Snare, 2026-12-23). Since the unit abilities (approved 2026-12-19) seven units carry the
reworked abilities from that draft: Set spears (Pikeman), Challenge (Winterguard Knight), Consecrate (Paladin), Howl
(Frost Wolf), Bristle (Ironhide), Harpoon (Wyvern Rider) and Breach shot (Dawn Cannon). The screen pieces are called the shelf, tiles, and the
inspector.

## Upgrade paths on the cards

Every full stat sheet ends with the building's two upgrade paths as two boxes with "or" between them, each with the
path's name and its one line. In battle the box shows them as a chip ("Lv 4 paths") until the next upgrade picks one; then the two boxes
come up, each with its button. After that only the picked path shows, as a chip ("B: Skyguard"), and by name in the row's tooltip in the
battle report. On the 3D model it is a standard at a front corner: a spearhead for A, a round shield for B.
