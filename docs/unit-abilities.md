# Unit abilities: battle events and statuses

Every unit has one ability (Evan, 2026-12-19; the first list was the approved draft [Unit abilities (draft)](https://claude.ai/artifact/X4bPUdBVEkMZDp8P2eteLB), today's is each building's `card` in `godot/data/game_data.json`). This is what the battle rules (`godot/sim/sim.gd`) show to whatever draws them (`godot/battle/battle_abilities.gd` and `battle_fx.gd`). Models have a fifth action, `ability`: it plays when one of the seven reworked abilities or an event marked * fires, and in a strong unit's flourish (`docs/unit-looks.md`).

The names here are the code's. Cards use the plain words of `docs/word-list.md`: Taunt (challenge), Thorns (bristle), Trap (snare), Vulnerable (Sunder), Weaken (Rune of Weakness), Execute (Finisher), Lifesteal (drain), Decoy (lure).

## Ability events: entries pushed into st.fx
Every ability event is `{ k: 'ab', a: <name>, id: <acting unit id>, s: <acting side 0|1>, pos, lat, t: <seconds the entry lives>, ... }`.
`pos`/`lat` are lane coordinates (same as units); for an event at a target they are the target's. `b: {pos, lat}` is a second point where given. `r` is a radius in lane units.

Reworked abilities (these seven also have a body move; play it on unit `id` when the event appears):
- 'spears'     Pikeman Set spears hit. pos/lat = Pikeman, b = target after a 1.5 m knockback. t 0.35
- 'challenge'  Winterguard Knight shield bang. pos/lat = Knight, r = taunt radius, ids = [taunted unit ids]. t 0.5
- 'consecrate' Paladin strikes the ground. pos/lat = Paladin (centre), r = radius. t 3 (circle fades over it)
- 'howl'       Frost Wolf howl. pos/lat = wolf, r = radius. t 0.6
- 'bristle'    Ironhide spikes up. pos/lat = Ironhide. t 2
- 'harpoon'    Wyvern Rider harpoon (3rd javelin at a flyer). pos/lat = rider, b = target, fly: true. t 0.25
- 'breach'     Dawn Cannon breach shot at the tower. pos/lat = cannon, b = point at the enemy tower. t 0.45
Kept abilities (effect only, the unit plays its normal attack; but the Lancer, marked *, throws):
- 'charge'   Thunder Rider first hit (stun). pos/lat = rider, b = target. t 0.3
- 'hook'*    Fallen Lancer throws his chain (Chain hook). pos/lat = lancer, b = target, to = the target's id, air = seconds until the hook
  bites. t = the throw and the pull (CFG.hookAir + hookTime) and a moment more. The chain is drawn from him to the target as they are now
  (battle_abilities.gd `_chain`): pale steel links with a dark edge, no team's colour, in both colour sets
- 'hooked'   the one he dragged in lands in front of him. pos/lat = it, b = where the chain caught it. t 0.4
- 'spray'    Firebrand flame burst. pos/lat = Firebrand, b = main target, r = its range. t 0.3
- 'quake'    Earthshaker hit. pos/lat = target, r = quake radius. t 0.5
- 'pierce'   Stormbow/any piercing shot passing through. pos/lat = first target, b = enemy behind. t 0.2
- 'execute'  Nightblade (path Execute) hit on a target below 30%. pos/lat = target. t 0.3
- 'blink'    Nightblade teleports to the back line once the lines meet, or dodges a hit (Shadowstep). pos/lat = where it stood, b = where it stands now (the same place when no enemy is near). t 0.35.
  Dark smoke where it stood, a cut of violet light where it comes out
- 'drain'    Wight life drain. pos/lat = target, b = Wight. t 0.4
- 'mend'     Pale Priest heal. pos/lat = Priest, b = healed ally. t 0.35
- 'grave'    Bonehurler kill rising as a skeleton. pos/lat = where it rises, up = the Skeleton's id. t 0.9
- 'rise'     any other fallen unit rising as a Skeleton (Undying, Reanimation, Restless Dead). pos/lat = the Skeleton, up = its id. t 0.9.
  Both: it climbs out of the ground in a green light, a skull floats up over it (battle_overlay.gd) and a green ring stays at its feet
  (Evan, 2026-12-26: "I dont see any skeletons being created")
- 'relight'  a fallen unit coming back as itself (the Widow's Lantern). pos/lat = it. t 0.6
- 'harvest'  Wraith kill feeding the harvest. pos/lat = victim. t 0.6
- 'snipe'    Headhunter shot at a back-line target (aim line just before). pos/lat = shooter, b = target. t 0.25
- 'dive'     Frostwing goes for somebody in the back line for the first time. pos/lat = Frostwing. t 0.5
- 'gdive'    Gargoyle's Crushing dive: its first hit on an enemy, or on the tower. pos/lat = Gargoyle. t 0.5
- 'fling'    Doomflinger drops a goblin. pos/lat = landing point. t 0.5
- 'cinder'   Cinder Ghoul (or anything with deathBurst or the Volatile trait) explodes on death. pos/lat = it, r. t 0.5
- 'blaze'    an enemy that dies burning explodes (the Flame Adept's Wildfire). pos/lat = it, r. t 0.6
- 'split'    a unit with Splitting fell and left two small copies. id = the one that fell, pos/lat = it, ids = the two (`Unit.piece`). t 0.5. The
  fallen one swells and bursts, and the two hop out of it (battle_units.gd `SWELL`, `HOP`; docs/unit-looks.md)
Summons (Evan, 2026-12-19: "Build both"; bodies marked * play their `ability` move):
- 'feast'*   Bone Colossus Bone feast: a unit died within CFG.feastR and it healed. pos/lat = the fallen unit, b = the Colossus. t 0.5
- 'stomp'*   Greater Demon Brimstone stomp. pos/lat = the Demon, r = CFG.stompR. t 0.5
Dragonkin and Tidefolk (Evan, 2026-12-31: "Dragonkin and tide folk"; sent by `godot/sim/dragon_tide.gd`, drawn by `godot/battle/dragon_tide_fx.gd`; a hero's body plays the clip named like the event once
his model has one; bodies marked * play their `ability` move):
- 'kindle' / 'dread' the first hit each round of a unit beside the Hearth of Cinders or the Abyssal Shrine. pos/lat = target; r = its reach / on = the target's id. t 0.5 / 0.6
- 'down'      a Thunderdrake strikes a flyer out of the air. pos/lat = the flyer, on = its id. t 0.5. While `Unit.downT` runs, battle_units.gd has it on the ground (`FALLS`, `CLIMBS`)
- 'boil'      a Steamcaller's 4th hit. pos/lat = target, r. t 0.6
- 'sunthrow'  a Sunspear's first throw at an enemy. pos/lat = Sunspear, b = target, air = how long the spear flies. t 0.35
- 'hoard'*    the Hoardguard's shield. pos/lat = it, ids = whoever it shares with, r = 0 without them. t 0.7
- 'fury'      a Kobold fell. pos/lat = it, ids = those it drives on. t 0.5
- 'moonmend'* a Moonray heals. pos/lat = it, ids = whom. t 0.6
- 'surge'     Oren's wave carries a Wavebreaker. pos/lat = it. t 0.6
- 'dragon'    Dragon form (6 Dragonkin): this unit is a Dragon from now on (`Unit.dragon`). t 1.2. It is drawn with the model `dragon` in its side's cloth; Kaelith with his own, `kaelith_dragon` (`battle_units.gd` `DRAGON_OF`)
- 'breath'    Kaelith's 3rd hit. pos/lat = he, b = target, r. t 0.7
- 'scales'    a melee attacker burns itself on him. pos/lat = the attacker, on = its id, id = Kaelith. t 0.4
- 'wings'     he leaps to the back line. pos/lat = where he stood, b = where he stands now, r. t 0.6. He is seen flying over (battle_units.gd `leap`)
- 'dragonform'* his Dragon form, until the round ends (`Unit.formRound`). t 1.0
- 'tentacle'  each hit of Nereza's. pos/lat = target, r. t 0.4
- 'grasp'*    her arms drag enemies in. pos/lat = she, ids = whom. t 0.9; they reach out for CFG.hookAir seconds, then `dragOn` as on a Chain hook
- 'kraken'*   pos/lat = she, ids = whom it strikes. t 1.0
- 'abyss'*    Crushing Depths at 6: this enemy reached the maximum and is stunned. pos/lat = it. t 1.0
One wave is no unit's, and has a kind of its own in st.fx (s = the side, o = the player whose it is, strip = the lane, -1 for all):
- { k: 'wave' } Oren's. t 1.6. Whom it throws back is there at once in the rules; on the screen each goes as the water reaches it (battle_units.gd `sweep`)
What lasts: Dragon's Wrath glows on hurt units of a side that has it, hotter the more health is gone; whoever is hastened (`quickT`) has strokes running behind it; a crushed enemy (`depth`) stands in dark water, wider the more damage it takes, with a blue light over its head.
Pictures: `godot/battle/tools/dragon_tide_shots.gd`; the test is `godot/tests/dragon_tide_fx_test.gd`.
Beastkin and Automata (Evan, 2026-12-22: "Both now"; bodies marked * play their `ability` move):
- 'embertrail' a Cinderfox's burning ground (or a dead one's Last spark). pos/lat = the fire, r = its reach, t = how long it burns
- 'dig'* / 'surface'* a Burrowback goes under and comes up. pos/lat = it. t 0.4 / 0.5
- 'pounce'*    Duskpanther's first hit on an enemy; nobody can aim at it for the `slip` seconds after. pos/lat = panther, b = target. t 0.35
- 'mob'        a Stormcrow hit with others on the same target. pos/lat = target, n = how many others. t 0.25
- 'trample'*   Rimehorn walking over small enemies. pos/lat = it, r. t 0.5
- 'lockon'     a Coldsteel Sentry's shot at the same enemy again. pos/lat = target, n = shots in a row (0 to 10). t 0.25
- 'relay'      a Spark Drone's hit jumping on. pos/lat = first target, b = the next. t 0.2
- 'reassemble'* a Cobblekin rising out of two. pos/lat = it. t 0.6
- 'mirror'* a fallen Decoy's copy (Mirror image). pos/lat = it. t 0.6
- 'lure'*      a Decoy drawing a ranged enemy's fire (at most every 3 s each). pos/lat = it. t 0.5
- 'meltdown'*  a Furnace Golem going below 30% health. pos/lat = it. t 0.6
- 'charged'    a unit leaving with a Beacon Relay's shield. pos/lat = it. t 0.5
The commanders' own (Evan, 2026-12-23: "Build all 4"; bodies marked * play their `ability` move):
- 'song'*     a Spiresinger's every 6th hit (Chorus: 4th) calls the tower. pos/lat = the singer, b = the enemy. t 0.7. The tower's shot
  itself is a 'tshot' like any other; one that flies more than FAR_SHOT (battle_fx.gd) goes in an arc with a long streak of its element
- 'wake'*     a Stone Titan steps out of the Cradle. pos/lat = it, n = which Titan this is, from 1 (u.nth too: each is drawn 5% bigger, up
  to 20%). Dust, flying stone, a crater, and the picture shakes a little (never with Calm effects). t 0.9
- 'tremor'    Last tremor: a Titan fell and stuns the enemies round it. pos/lat = it, r. t 0.7
The Clansman, the Pauper, the Blank, the Chimera and the White Stag have no event: what they do shows in how many come out, or in their numbers.
The Shade Imp's (Evan, 2026-12-23: "The hook and imp snares"; bodies marked * play their `ability` move):
- 'snare'*    an Imp lays a snare where it stands. pos/lat = the Imp. t 0.35
- 'snap'      a snare shuts on an enemy, one entry for each it catches. pos/lat = the enemy, on = its id, b = where the snare lay, id = the Imp
  that laid it (it may be dead). t = how long it holds (0.35 for one it hurts but can't hold)
A hero's (the one unit of a hero building, u.hero; Evan, 2026-12-29: "that unit has abilities that unlock each level"). Every hero is drawn 25% bigger
(battle_units.gd `HERO`), on a gold ring with four points. Bodies marked * play their `ability` move:
- 'clap4'*    Brunna's Thunderclap. pos/lat = her, r = its reach, big = Thunderstorm: bolts come down on her too. t 0.6
- 'hammer'*   Brunna's Hammer throw. pos/lat = her, b = target, fly, air = seconds until it lands. t 0.5. The hammer is drawn from its Shot (the one with a
  `stun`), leaves her hand (battle_units.gd `arm`) and flies back to it
- 'renew'     a hero who still stands is healed as the round begins. pos/lat = it, up = it is stronger than before. t 0.6
- 'riposte'   Corvin strikes back after a dodge. pos/lat = him, b = target. t 0.3. Two violet crescents cut through the enemy
- 'vanish'    Corvin melts into shadow after a kill. pos/lat = him, t = how long nobody can aim at him: he is see-through (u.vanishT) and trails dark smoke.
  Kill chain has no event of its own: it is a 'blink'
- 'bark'*     Linnea's Living armor. pos/lat = the ally that gets it, on = its id, b = her. t 0.6. Leaves fly from her and close round it
- 'rebirth'*  Linnea raises an ally that fell. pos/lat = the ally, on = its id, b = her. t 0.8. Leaves and green light; it gets up off the ground (entrances.gd `again`)
- 'undying'*  Drogath is Too angry to die. pos/lat = him, t = for how long: a red burst, then red light, tongues of red and steam until it is over
- 'trophy'    Drogath's Collector gains by a kill. pos/lat = him. t 0.6. A tooth drops onto him: quiet, as it comes often
- 'blizzard'* Morthen's storm. pos/lat = its middle, r, t = how long it lasts, ids = the enemies Deep freeze holds as it starts: they stand in crystals
  while u.frozenT > 0. It is a st.zones entry with `slow` too
- 'inferno'*  Ixara throws a glaive at each of the nearest. pos/lat = her, ids = the targets (their 'shot's come with it). t 0.6. Two burning crescents run round her.
  Her Combustion is a 'blaze'
- 'lance'*    Saela's every 4th attack at an enemy. pos/lat = her, b = target, fly, air = seconds until it lands. t 0.3. A golden lance, then a shaft of light and a star where it struck
- 'sunburst'* Saela's sun. pos/lat = her, ids = enemies hit and blinded, heals = allies healed. t 0.7. Rays strike the enemies, green strokes rise round the allies
- 'field'*    Aurum's Guardian field. pos/lat = him, r. t 0.8. An open dome of gold ribs
- 'rebuild'   Aurum gets up again. pos/lat = him, on = his own id. t 0.8. Wheels and plates fly together (entrances.gd `again`)
The Dragonkin's and the Tidefolk's (Evan, 2026-12-31: "Dragonkin and tide folk"), all from `godot/sim/dragon_tide.gd`:
- 'dragon'     Dragon form, the bonus at 6: a unit becomes a Dragon for good (u.dragon). pos/lat = it. t 1.2
- 'dragonform' Kaelith's Dragon form, until the round ends (u.formRound = the round). pos/lat = him. t 1
- 'hoard'      Golden scales: a Hoardguard below half health gains its shield. pos/lat = it, ids = the allies Shared hoard shields, r = its reach (0 without). t 0.7
- 'fury'       Pack fury: a Kobold fell and drives on those near it. pos/lat = the fallen one, ids = those that attack faster. t 0.5
- 'down'       a Thunderdrake's hit forces a flyer to land. pos/lat = the flyer, on = its id. t 0.5
- 'kindle'     Hearth of Cinders: a unit's first hit of the round burns. pos/lat = the target, r. t 0.5
- 'breath'     Fire breath (Kaelith's, and the Golden Egg's Molten breath). pos/lat = who breathes, b = the target, r. t 0.7
- 'dread'      Abyssal Shrine: a unit's first hit of the round stuns. pos/lat = the target, on = its id. t 0.6
- 'boil'       a Steamcaller's Scald. pos/lat = the target, r. t 0.6
- 'moonmend'   a Moonray heals. pos/lat = it, ids = the allies healed. t 0.6
- 'tentacle'   Nereza's attack hits those beside the target. pos/lat = the target, r. t 0.4
- 'grasp'      Nereza pulls enemies out of their back line. pos/lat = her, ids = the enemies (each has u.dragT, and u.dragTo = where it ends). t 0.9
- 'kraken'     Nereza's Kraken. pos/lat = her, ids = the enemies struck. t 1
- 'surge'      a Wavebreaker as Oren's wave passes. pos/lat = it. t 0.6
- 'abyss'      an enemy at Crushing Depths' maximum, with 6 Tidefolk. pos/lat = it. t 1
One is no 'ab' but a kind of its own, for a whole side: `{k: 'wave', s, o, t: 1.6, strip}`, Oren's. s = the team, o = the player, strip = the half of a split lane it runs on (-1: all of it).
Rage and Fire dance (u.trPace) change how long a unit waits between attacks: its swing is timed by the wait the rules last gave it (battle_units.gd `beat`), not by u.ivl.
Pictures of all of these: `godot/battle/tools/hero_fx_shots.gd`.
A hero's 'zap' has hero = true: it leaps over the heads between them, in a stronger bolt.
'harpoon' and 'breach' also have air = how long that shot flies.
The other fx kinds: 'shot', 'tshot', 'zap', 'bolt', 'burst', 'horn' (the relic Last Horn).

## Snares
st.snares, oldest first, each `{by: the Imp, owner, foe: the team that can step in, pos, lat, dmg, wide}`. They stay from round to round and
while you build, until one is sprung or its owner lays one over `CFG.snareMax`. `godot/battle/battle_snares.gd` draws them: iron jaws lying open
round a plate in the side's colour (yours round, the enemy's a cross), shut round whoever is caught. They are not on the minimap.

## Shots
Since 2026-12-23 a shot does nothing until it strikes, and events that come with the hit ('pierce', 'grave', 'zap', 'fling' and so on) come then.
- 'shot' (a unit's) and 'tshot' (a tower's) start one: b = where the target is, s = whose, shot = the Shot itself. A unit's also has a = where from and id = who shoots; a tower's
  leaves from the crystal of the player whose shot it is (`shot.gun`; `docs/tower.md`, "Where shots start").
- A Shot (st.shots, `Sim.Shot`): tgt = the unit it flies at (null: the enemy tower), dur and t = seconds in the air and those left, landed, and then at = where. It follows its target; when that falls first it comes down where it fell.
- u.struck = where a unit's last attack went: (pos, lat, 0 on the ground, 1 a flyer, 2 the tower). Use it for the moment of an attack: u.tg may already be dead or the next target.

## Status on units (read from the unit object; seconds left unless noted)
- u.markT > 0     Ember Archer Mark: an amber light over its head
- u.vulnT > 0     Frostbreaker Sunder: a pale ice glow on the unit
- u.weakT > 0     Runecaster Rune of Weakness: a purple light over its head
- u.vanishT > 0   can't be targeted (after a Shadowstep or a Pounce): drawn see-through
- u.wait          whom a unit stays with that can't be targeted for a moment, when it has nobody else to fight (tg is null then)
- u.blinkCd       seconds until a Nightblade can dodge again: nothing shows it
- u.sneakOn       whether its step to the back line is still to come this round: nothing shows it
- u.slowT > 0     slowed (Rimefiend Ice spikes, Quake, etc.): frost crust / pale blue tint
- u.dragT > 0    a Fallen Lancer's chain (u.dragBy) is after it; u.dragOn: it is on the hook and being dragged, and can do nothing
- u.dugT > 0      a Burrowback underground: no body, only moving earth; nothing can hit or aim at it
- u.melt          a Furnace Golem in Meltdown: glowing and smoking until it dies
- u.lockN         a Coldsteel Sentry's lock, 0 .. 10: teal glow growing
- u.reborn        a Cobblekin that rose: drawn 15% bigger
- u.stunT > 0     stunned: circling stars
- u.frozenT > 0   frozen: the unit holds its pose under an icy tint
- u.tauntT > 0    challenged by a Winterguard Knight: a light blue light over its head (u.tauntBy = the Knight)
- u.howlT > 0     boosted by a Howl: blue glow
- u.bristleT > 0  Ironhide spikes up: metallic glint / spikes shown
- u.consT > 0     protected by a Paladin's Consecrate: a faint gold glow and ring
- u.growth        Grunt Bloodlust, 0 .. 1.5 (or 3): red glow growing
- u.ramp          Storm Tyrant Tempest build-up count (attacks so far): sparks around it growing with ramp (cap the look at ~10)
- u.burnT > 0     burning: flames rise from it (damage over time never makes a unit flash white)
- u.dotT > 0      Bleed (red) or Poison darts (green, u.dotBy.traits.poison): it drips
- u.blindT > 0    misses some attacks: a grey light over its head
- u.invT > 0      takes no damage (Divine Shield, Phoenix, Last light): a pale gold ring
- u.cloaked       can't be targeted until it attacks (Spymaster's Lodge): see-through
- u.downT > 0     a flyer forced to land: it walks and fights on the ground (u.flying is false meanwhile)
- u.quickT > 0    attacks faster by the share u.quickP (Pack fury, Oren's wave, Moonrise)
- u.dragon        a Dragon since the bonus Dragon form, for good
- u.formRound     the round in which Kaelith took Dragon form: it holds while that is st.round
- Wraith harvest: the building's own count (Building.harvest, by u.src): a brighter glow
