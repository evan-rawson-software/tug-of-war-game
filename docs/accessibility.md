# Accessibility options

The Accessibility section of the Settings menu. Five options, kept by
`godot/ui/core/game_settings.gd`.

None of these options changes the rules. A battle plays out exactly the same with any combination of them: they only
change how it is drawn and how fast real time passes.

All names below were picked by Claude (Evan's standing rule on names). The numbers are first picks, not design decisions.

## Where it lives

- Settings menu: its own **Accessibility** tab. Each option is a row of buttons (one
  pressed), so it works by touch, mouse, keyboard and gamepad alike, and every button is at least 44 px tall.
- Kept between sessions with the other settings: in the Steam cloud, with a copy on the computer.
- Takes effect at once, mid-battle included. Nothing needs a restart.

## The options

| Option | Choices (default first) | What it does |
| --- | --- | --- |
| Team colours | Standard, Colourblind-safe | Colourblind-safe: your side blue, the enemy orange, everywhere a side is shown |
| Text size | Normal, Large, Extra large | All interface text at 100%, 115% or 130% |
| Health bars | Normal, Large | Unit health bars 1.7× bigger |
| Battle speed | Normal, Slower, Slowest | Battle time runs at ×1, ×0.75 or ×0.5 of real time |
| Calm effects | Off, On | No hit flashes, flinches, pop-in bounce, pulsing or shaking |

### Team colours

Blue against orange (from the Okabe-Ito palette) stays apart for every common kind of colour blindness, and for people
with full colour vision. Standard is the look without this option, where the health bars are green against yellow, which red-green
colour blind players can't tell apart.

| | Standard (you / enemy) | Colourblind-safe (you / enemy) |
| --- | --- | --- |
| Battle interface: faces, minimap, army bar | #3d6fd6 / #cc4538 | #3A8DDE / #E69F00 |
| Tower health bars at the top and on the minimap | #6FD08C / #E8B84A | #56B4E9 / #F0A500 |
| Health bars over units and towers on the lane | #6FD08C / #E8B84A | #56B4E9 / #F0A500 |
| 3D unit cloth (main / trim) | #3d6fd6, #263f7d / #cc4538, #7c2a22 | #2f7fd8, #18467e / #e39400, #7d5200 |

Colour is never the only cue: on the minimap your units are round shields and the enemy's are spearheads, and in 3D the two armies
come from opposite towers. Element and faction colours are not changed by this option.

In co-op, the players' colours stay as they are; this option only changes the two sides.

### Players' colours

Four players share the screen with an enemy in red, or orange, and with the blue of the shared tower. Yellow, teal, violet and pink (`godot/run/player_colors.gd`)
differ in lightness as well as in hue, so they stay apart where hue is lost. The least difference (CIEDE2000; 10 and more is seen at a glance) in full colour
vision and in protan, deutan and tritan simulation:

| | Between two players | From the enemy's red | From the enemy's orange |
| --- | --- | --- | --- |
| Until 2026-12-28 (Gold, Teal, Violet, Rose) | 4.5 | 21.9 | 6.9 |
| Now | 18.2 | 21.5 | 13.4 |

They are the same with the Colourblind-safe setting, so that everyone in a team says the same name for the same player. Names and faces go with the colour in
every list, and `player_colors_test.gd` measures the four again.

### Text size

Scales every text size in the interface, the battle banner on the lane included. Layouts must still fit a 1280x800
window, the Steam Deck's, at Extra large (`godot/ui/tests/small_screen_test.gd`).

### Health bars

Unit health bars grow 1.7× in width and height, so a bar reads at a glance on a small screen. The tower health bars keep their size.

### Battle speed

Multiplies how fast battle time passes against real time. The speed buttons still work on top of it (Slowest with
×4 runs at ×2), and show the speed you picked. The 26-second round is 26 seconds of battle time at every speed,
so the result of a battle never changes. Build phases have no timer, so they are not affected.

Online co-op ignores this option: every player must see the same moment, so the battle runs at the one speed the team votes for (×1, ×2 or ×4).

### Calm effects

On: units don't flash white or flinch when hit, new units appear at full size without a bounce, nothing on the
interface pulses or animates, and any shake (screen or tower) is skipped. Spell and impact glows stay, but smaller and
fainter, so you can still see what hit. The gold for a kill rises and fades
as always, without its little bounce. A big bonus that goes off shows its icon and number without the jump, and its buildings don't glow. High-level units attack without leaps and spins, and the light round them
stays still or slows down (`docs/unit-looks.md`).

Health bars keep their painted look; Colourblind-safe swaps their gradients to blue and orange, on the lane and at the top (`hp_grad` in `godot/battle_ui/ui_skin.gd`).

Any new effect that flashes, shakes or pulses must check this option.
