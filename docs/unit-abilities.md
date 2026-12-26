# Unit abilities: battle events and statuses

Every unit has one ability (Evan, 2026-12-19; the list is the approved draft [Unit abilities (draft)](https://claude.ai/artifact/X4bPUdBVEkMZDp8P2eteLB) and `godot/data/game_data.json`). This is what the battle rules (`godot/sim/sim.gd`) show to whatever draws them (`godot/battle/battle_abilities.gd` and `battle_fx.gd`). Seven reworked abilities' units carry a fifth model action, `ability`, played when their event fires.

## Ability events: entries pushed into st.fx
Every ability event is `{ k: 'ab', a: <name>, id: <acting unit id>, s: <acting side 0|1>, pos, lat, t: <seconds the entry lives>, ... }`.
`pos`/`lat` are lane coordinates (same as units). `b: {pos, lat}` is a second point where given. `r` is a radius in lane units.

Reworked abilities (these seven also get a body move in Blender; play it on unit `id` when the event appears):
- 'spears'     Pikeman Set spears hit. pos/lat = Pikeman, b = target after a 1.5 m knockback. t 0.35
- 'challenge'  Winterguard Knight shield bang. pos/lat = Knight, r = taunt radius, ids = [taunted unit ids]. t 0.5
- 'consecrate' Paladin strikes the ground. pos/lat = Paladin (centre), r = radius. t 3 (circle fades over it)
- 'howl'       Frost Wolf howl. pos/lat = wolf, r = radius. t 0.6
- 'bristle'    Ironhide spikes up. pos/lat = Ironhide. t 2
- 'harpoon'    Wyvern Rider harpoon (3rd javelin at a flyer). pos/lat = rider, b = target, fly: true. t 0.25
- 'breach'     Dawn Cannon breach shot at the tower. pos/lat = cannon, b = point at the enemy tower. t 0.45
Kept abilities (effect only, the unit plays its normal attack):
- 'charge'   Thunder Rider first hit (stun). pos/lat = rider, b = target. t 0.3
- 'hook'     Fallen Lancer throws his chain (Chain hook). pos/lat = lancer, b = target, to = the target's id, air = seconds until the hook
  bites. t = the throw and the pull (CFG.hookAir + hookTime) and a moment more. The chain is drawn from him to the target as they are now
  (battle_abilities.gd `_chain`): pale steel links with a dark edge, no team's colour, in both colour sets
- 'hooked'   the one he dragged in lands in front of him. pos/lat = it, b = where the chain caught it. t 0.4
- 'spray'    Firebrand flame burst. pos/lat = Firebrand, b = main target, r = its range. t 0.3
- 'quake'    Earthshaker hit. pos/lat = target, r = quake radius. t 0.5
- 'pierce'   Stormbow/any piercing shot passing through. pos/lat = first target, b = enemy behind. t 0.2
- 'execute'  Nightblade Finisher hit on a target below 30%. pos/lat = target. t 0.3
- 'drain'    Wight life drain. pos/lat = target, b = Wight. t 0.4
- 'mend'     Pale Priest heal. pos/lat = Priest, b = healed ally. t 0.35
- 'grave'    Bonehurler kill rising as a skeleton. pos/lat = where it rises, up = the Skeleton's id. t 0.9
- 'rise'     any other fallen unit rising as a Skeleton (Undying, Reanimation, Restless Dead). pos/lat = the Skeleton, up = its id. t 0.9.
  Both: it climbs out of the ground in a green light, a skull floats up over it (battle_overlay.gd) and a green ring stays at its feet
  (Evan, 2026-12-26: "I dont see any skeletons being created")
- 'harvest'  Wraith kill feeding the harvest. pos/lat = victim. t 0.6
- 'snipe'    Headhunter shot at a back-line target (aim line just before). pos/lat = shooter, b = target. t 0.25
- 'dive'     Frostwing starts its dive (holding ends). pos/lat = Frostwing. t 0.5
- 'gdive'    Gargoyle starts its tower dive. pos/lat = Gargoyle. t 0.5
- 'fling'    Doomflinger drops a goblin. pos/lat = landing point. t 0.5
- 'cinder'   Cinder Ghoul (or anything with deathBurst) explodes on death. pos/lat = it, r. t 0.5
Summons (Evan, 2026-12-19: "Build both"; Warband models play their `ability` move):
- 'feast'    Bone Colossus Bone feast: a unit died within CFG.feastR and it healed. pos/lat = the fallen unit, b = the Colossus. t 0.5
- 'stomp'    Greater Demon Brimstone stomp. pos/lat = the Demon, r = CFG.stompR. t 0.5
Beastkin and Automata (Evan, 2026-12-22: "Both now"; bodies marked * play their `ability` move):
- 'embertrail' a Cinderfox's burning ground (or a dead one's Last spark). pos/lat = the fire, r = its reach, t = how long it burns
- 'dig'* / 'surface'* a Burrowback goes under and comes up. pos/lat = it. t 0.4 / 0.5
- 'pounce'*    Duskpanther's first hit on an enemy. pos/lat = panther, b = target. t 0.35
- 'mob'        a Stormcrow hit with others on the same target. pos/lat = target, n = how many others. t 0.25
- 'trample'*   Rimehorn walking over small enemies. pos/lat = it, r. t 0.5
- 'lockon'     a Coldsteel Sentry's shot at the same enemy again. pos/lat = target, n = shots in a row (0 to 10). t 0.25
- 'relay'      a Spark Drone's hit jumping on. pos/lat = first target, b = the next. t 0.2
- 'reassemble'* a Cobblekin rising out of two. pos/lat = it. t 0.6
- 'lure'*      a Decoy drawing a ranged enemy's fire (at most every 3 s each). pos/lat = it. t 0.5
- 'meltdown'*  a Furnace Golem going below 30% health. pos/lat = it. t 0.6
- 'charged'    a unit leaving with a Beacon Relay's shield. pos/lat = it. t 0.5
The commanders' own (Evan, 2026-12-23: "Build all 4"; bodies marked * play their `ability` move):
- 'song'*     a Spiresinger's every 8th hit (Chorus: 5th) calls the tower. pos/lat = the singer, b = the enemy. t 0.7. The tower's shot
  itself is a 'tshot' like any other; one that flies more than FAR_SHOT (battle_fx.gd) goes in an arc with a long streak of its element
- 'wake'*     a Stone Titan steps out of the Cradle. pos/lat = it, n = which Titan this is, from 1 (u.nth too: each is drawn 5% bigger, up
  to 20%). Dust, flying stone, a crater, and the picture shakes a little (never with Calm effects). t 0.9
- 'tremor'    Last tremor: a Titan fell and stuns the enemies round it. pos/lat = it, r. t 0.7
The Shade Imp's (Evan, 2026-12-23: "The hook and imp snares"; bodies marked * play their `ability` move):
- 'snare'*    an Imp lays a snare where it stands. pos/lat = the Imp. t 0.35
- 'snap'      a snare shuts on an enemy, one entry for each it catches. pos/lat = the enemy, on = its id, b = where the snare lay, id = the Imp
  that laid it (it may be dead). t = how long it holds (0.35 for one it hurts but can't hold)
'harpoon' and 'breach' also have air = how long that shot flies.
The other fx kinds: 'shot', 'tshot', 'zap', 'bolt', 'burst'.

## Snares
st.snares, oldest first, each `{by: the Imp, owner, foe: the team that can step in, pos, lat, dmg, wide}`. They stay from round to round and
while you build, until one is sprung or its owner lays one over `CFG.snareMax`. `godot/battle/battle_snares.gd` draws them: iron jaws lying open
round a plate in the side's colour (yours round, the enemy's a cross), shut round whoever is caught. They are not on the minimap.

## Shots
Since 2026-12-23 a shot does nothing until it strikes, and events that come with the hit ('pierce', 'grave', 'zap', 'fling' and so on) come then.
- 'shot' (a unit's) and 'tshot' (a tower's) start one: a = where from, b = where the target is, id = who shoots, shot = the Shot itself.
- A Shot (st.shots, `Sim.Shot`): tgt = the unit it flies at (null: the enemy tower), dur and t = seconds in the air and those left, landed, and then at = where. It follows its target; when that falls first it comes down where it fell.
- u.struck = where a unit's last attack went: (pos, lat, 0 on the ground, 1 a flyer, 2 the tower). Use it for the moment of an attack: u.tg may already be dead or the next target.

## Status on units (read from the unit object; seconds left unless noted)
- u.markT > 0     Ember Archer Mark: ember sigil over the unit
- u.vulnT > 0     Frostbreaker Sunder: cracked ice on the unit
- u.weakT > 0     Runecaster Rune of Weakness: purple rune glyph over it
- u.burnT > 0     Burn: small flames on it
- u.slowT > 0     slowed (Rimefiend Ice spikes, Quake, etc.): frost crust / pale blue tint
- u.dragT > 0    a Fallen Lancer's chain (u.dragBy) is after it; u.dragOn: it is on the hook and being dragged, and can do nothing
- u.dugT > 0      a Burrowback underground: no body, only moving earth; nothing can hit or aim at it
- u.melt          a Furnace Golem in Meltdown: glowing and smoking until it dies
- u.lockN         a Coldsteel Sentry's lock, 0 .. 10: teal glow growing
- u.reborn        a Cobblekin that rose: drawn 15% bigger
- u.stunT > 0     stunned: circling stars
- u.frozenT > 0   frozen: the unit holds its pose under an icy tint
- u.tauntT > 0    challenged by a Winterguard Knight: small shield icon over it (u.tauntBy = the Knight)
- u.howlT > 0     boosted by a Howl: blue glow
- u.bristleT > 0  Ironhide spikes up: metallic glint / spikes shown
- u.consT > 0     standing on consecrated ground (protected): faint gold rim
- u.growth        Grunt Bloodlust, 0 .. 1.5 (or 3): red glow growing, and up to ~12% bigger at max
- u.ramp          Storm Tyrant Tempest build-up count (attacks so far): sparks around it growing with ramp (cap the look at ~10)
- u.burnT > 0     burning: flames rise from it (damage over time never makes a unit flash white)
- u.dotT > 0      Bleed (red) or Poison darts (green, u.dotBy.traits.poison): it drips
- u.blindT > 0    misses some attacks: a grey mark over its head
- Wraith harvest: the building's own count (Building.harvest, by u.src): a brighter glow
