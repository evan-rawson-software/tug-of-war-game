# Marks big attacks leave on the lane

Evan, 2026-12-22: "I want some big attacks to leave temporary scars on the battlefield".

The heaviest blows burn, smash or freeze the ground, and the mark fades away. It only changes how the lane looks: no rule,
number or battle result knows about it. Which attacks count, the looks and the times are Claude's picks.

| Mark | Left by | Lasts |
|---|---|---|
| Scorch | the Greater Demon's stomp, a Cinder Ghoul (or a Volatile unit) bursting as it dies, the fire when the last boss's gate bursts, Kaelith as he lands from his leap | 20 s |
| Crater, paving smashed round a hole | the Earthshaker's quake, the Bone Colossus, a Stone Titan as it wakes, strikes and falls with Last tremor, the Dawnfire Battery's breach shot at a tower, a tower falling | 20 s |
| Shell hole | a siege engine's shot | 12 s |
| Ice | the Rimehorn trampling, a ground unit freezing solid, Morthen's Blizzard | 20 s |
| Lightning burn | the Thunder Rider's first hit, the Storm bonus's thunderbolt | 20 s |
| Gash | whoever a Fallen Lancer's Chain hook drags in | 20 s |
| Burning cleave | every blow of the Ashen Warlord | 20 s |

Every other attack leaves nothing.

## How they behave

- The seconds are battle seconds, and a round is 26 (`roundTime`): marks wait while you build, and go by faster when the fight does.
- They are whole for the first 60% of that time, then crumble away, thin parts first.
- A second blow on the same spot deepens the mark there and starts its time again. Shells leave no hole in ground that is wrecked already.
- At most 26 lie on the lane. Past that the oldest go within 1.5 seconds.

## Keeping a fight readable

- They lie under everything: units, shadows, rings, ability markers, burning ground, and the Scorched Ground twist's strip.
- Fire, lightning and the Warlord's cleave glow for 1.6 seconds after the blow, then are cold. Ground that glows for longer is ground that hurts.
- Calm effects: that glow is less than half as strong. Nothing flashes or moves at any setting.
- None is in a team's colour, standard or colourblind-safe.

## Code

`godot/battle/battle_scars.gd` decides which attacks leave one and keeps the list; `battle_fx.gd` and `battle_view.gd` tell it
what happened. `shaders/scar.gdshader` draws them all in one draw call. `godot/battle/tools/paint_scars.py` paints the two sheets in
`textures/scars/`. A new ability that should leave a mark needs a line in `ability()`. `godot/tests/scars_test.gd` checks it all.

`godot --path . res://godot/battle/tools/scars_demo.tscn -- --out <dir> --mode sheet` draws every mark; other modes: `fight`, `duels`, `boss`,
`strip` and `bench`, with `--calm`, `--safe`, `--none` and `--clip <seconds>`.
