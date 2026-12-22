# Accessibility options

The Accessibility section of the Settings menu. The browser demo builds it in `src/access.js`; the Godot version has the
same five options with the same names, defaults and effects (`godot/ui/core/game_settings.gd`).

None of these options changes the rules. A battle plays out exactly the same with any combination of them: they only
change how it is drawn and how fast real time passes.

All names below were picked by Claude (Evan's standing rule on names). The numbers are first picks, not design decisions.

## Where it lives

- Settings menu: its own **Accessibility** tab in Godot, a section under Sound in the demo. Each option is a row of buttons (one
  pressed), so it works by touch, mouse, keyboard and gamepad alike, and every button is at least 44 px tall.
- Saved on the device between visits (browser: `localStorage` key `tow.access.v1`; Godot: the user settings file).
- Takes effect at once, mid-battle included. Nothing needs a restart.

## The options

| Option | Choices (default first) | What it does |
| --- | --- | --- |
| Team colours | Standard, Colourblind-safe | Colourblind-safe: your side blue, the enemy orange, everywhere a side is shown |
| Text size | Normal, Large, Extra large | All interface text at 100%, 115% or 130% |
| Health bars | Normal, Large | Unit health bars 1.7× bigger, with a dark rim; tower bars at the top taller |
| Battle speed | Normal, Slower, Slowest | Battle time runs at ×1, ×0.75 or ×0.5 of real time |
| Calm effects | Off, On | No hit flashes, flinches, pop-in bounce, pulsing or shaking |

### Team colours

Blue against orange (from the Okabe-Ito palette) stays apart for every common kind of colour blindness, and for people
with full colour vision. Standard keeps today's look, where the unit health bars are green against yellow, which red-green
colour blind players can't tell apart.

| | Standard (you / enemy) | Colourblind-safe (you / enemy) |
| --- | --- | --- |
| Interface, tower life bars, 2D units | #4F7FE0 / #D9552E | #3A8DDE / #E69F00 |
| 2D unit outline | #9DBBF5 / #F5A48A | #A9D3F5 / #FFD27A |
| Unit health bars | #6FD08C / #E8B84A | #56B4E9 / #F0A500 |
| 3D unit cloth (main / trim) | #3d6fd6, #263f7d / #cc4538, #7c2a22 | #2f7fd8, #18467e / #e39400, #7d5200 |

Colour is never the only cue: in 2D your units are circles and the enemy's are triangles, and in 3D the two armies
come from opposite towers. Element and faction colours are not changed by this option.

In co-op, the player colour rings stay as they are; this option only changes the two sides.

### Text size

Scales every text size in the interface, the battle banner on the lane included. Layouts must still fit a 360 px wide
phone at Extra large (they wrap rather than cut off).

### Health bars

Unit health bars grow 1.7× in width and height and get a 1 px dark rim, so a bar reads at a glance on a phone. The
tower life bars at the top of the battle screen go from 18 px to 26 px tall.

### Battle speed

Multiplies how fast battle time passes against real time. The speed button still works on top of it (Slowest with
×4 runs at ×2), and its label shows the real rate. The 20-second round is 20 seconds of battle time at every speed,
so the result of a battle never changes. Build phases have no timer, so they are not affected.

Online co-op ignores this option: every player must see the same moment, so the battle runs at one speed for everyone.

### Calm effects

On: units don't flash white or flinch when hit, new units appear at full size without a bounce, nothing on the
interface pulses or animates, and any shake (screen or tower) is skipped. Spell and impact glows stay, but smaller and
fainter, so you can still see what hit. High-level units attack without leaps and spins, and the light round them
stays still or slows down (`docs/unit-looks.md`). Defaults to On when the device asks for reduced motion.

Health bars keep their painted look; Colourblind-safe swaps their gradient to blue and orange (`palette.hpGrad`).

Any new effect that flashes, shakes or pulses must check this option. In the browser demo: `GameAccess.calm` (true or
false) or `GameAccess.motion` (0 or 1, to multiply a shake by).

## For code in the browser demo

`window.GameAccess` (from `src/access.js`, loaded before `ui.js`):

- `palette`: the current colours (`you`, `foe`, `youEdge`, `foeEdge`, `hp[side]`, `cloth[side]`)
- `hpColor(side)`, `barScale`, `textScale`, `speed`, `calm`, `motion`
- an `access-change` event on `window` after any change (`detail.colors` is true when team colours changed)

The CSS variables `--you` and `--foe` follow Team colours, so interface code that uses them needs nothing more.
