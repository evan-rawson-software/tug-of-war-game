# Splash and loading: the Muster screen

Status (2026-12-18): built in the browser demo (`src/boot.js`). Not a confirmed design decision: the look and the start step were chosen by Claude. Evan reviewed it on 2026-12-22: no tagline, slower tips in a box that keeps its height, and a start prompt that doesn't look like a button (all built here); a new logo and background are still to come.

## What the player sees

One screen, in three phases, over the title screen:

1. **Splash** (about 1.4 s): the logo (gold letters, a rope pulled between a blue banner and a red one) over the key art of the two armies meeting under their towers. A tap, click or key skips straight to the next phase.
2. **Loading**: a brass progress bar with the percentage and the step being loaded, and under it a tip on parchment. Each tip stays at least 12 seconds (`TIP_MS`); the clock starts when the tip can be read, not during the splash. The tip box never changes height: every tip is laid out in the same place and only one is visible, so the box is as tall as the longest one at any width and text size, and it keeps the height it first showed at when the web font arrives.
3. **Ready**: the bar gives way to "Enter the battlefield", plain gold text that slowly pulses, in the space the bar had, so nothing moves. It has no box, but it is still a real button with focus, so the keyboard, a controller and screen readers can use it. The tips keep changing while it waits. Any tap, click, key or controller button closes the screen and shows the title screen, already in 3D. In the browser this tap is also the first tap that lets music play, so the title music starts with it.

If loading finishes during the splash, the loading phase is skipped. If the 3D can't load (offline, blocked, no WebGL), the screen still finishes and the flat screens are used. Nothing can keep the player on it for more than 25 seconds.

## Progress is real

Each part counts when the browser reports it downloaded, weighted by its compressed size:

| Step text | What loads | Weight (KB) |
|---|---|---|
| Unrolling the map | the two fonts | 42 |
| Drafting the rules | the game's plain scripts (data, sim, run, access, echoes-training, echo, ui, run-ui, audio, music, the guide's two files, chronicle, gamepad) | 126 |
| Raising the banners | three.js and its two add-ons | 139 |
| Carving the armies | units3d, lane3d, screens3d | 72 |
| Lighting the camp | building the title's 3D scene and drawing it once | 40 |

The bar eases toward the real total and never runs ahead of it. When a file is added or grows a lot, update `PARTS` in `boot.js`; a file the list doesn't name simply doesn't move the bar.

## Load times (measured 2026-12-18)

Cold load, no cache, in headless Chrome with a 4× slower CPU for the phone profiles, from the start of the page to the start prompt (called "Tap to start" then):

| Profile | Fonts | three.js | 3D title drawn | Tap to start |
|---|---|---|---|---|
| Slow 4G phone (1.4 Mbps, 563 ms latency) | 2.9–3.1 s | 5.0–5.3 s | 6.7–6.9 s | 7.1–7.4 s |
| Fast 4G phone (8 Mbps, 165 ms) | 1.2–1.3 s | 2.5–2.6 s | 4.2 s | 4.6–4.7 s |
| Desktop on wifi | 0.5 s | 1.8–1.9 s | 2.6–2.8 s | 3.0–3.2 s |

The download is about 380 KB compressed (three.js is 132 KB of it). Music is not part of it: each track streams when its screen first plays. Before the Muster screen (measured earlier the same day, with fewer scripts), the flat title showed at about 2 s on slow 4G and then jumped to the 3D title at about 6 s; boot.js itself adds about 0.2 s. The test served every file from one machine, so a real first visit adds connection setup for the four servers (GitHub Pages, jsDelivr and two Google Fonts hosts), up to about a second on slow 4G.

## Calm effects and input

- Calm effects (the accessibility setting `tow.access.v1`, or the device's reduce-motion setting when it isn't set): no slide-ins, fades or pulsing, and the bar jumps instead of easing.
- Keyboard: any key except modifiers skips the splash or starts; Tab stays on the screen. Focus moves to the first title button when it closes.
- `?skipintro` in the address skips the screen (the click-through test uses it). `?loadtimes` lists when each part finished.

## In the Godot version

- **Boot splash** (Project Settings > Application > Boot Splash): the logo on `#0b0b11`, at least 1400 ms, while the engine starts.
- **Muster screen** (`godot/ui/screens/muster.gd`): the key art fades up from dark with drifting embers, then the oak panel with the bar, step text and a tip. When loading ends the bar gives way to the "Enter the battlefield" button; any key, click or controller button works too.
- The panel is its full size from the start: the button is laid out while the bar shows, and the tip box is as tall as the longest tip at the text size in use. A tip stays 14 seconds and fades to the next.
- Calm effects: no fades, drift or embers.

## The logo and the key art

Original art, made in Blender by the scripts in `tools/blender/logo/` (see its README): `logo.py` the logo and the icon's emblem, `scene.py`, `sky.py` and `comp.py` the key art, built from the game's own Warband models. Files: `godot/ui/theme/textures/logo.png`, `splash_art.jpg`, `boot_splash.png`, `icon.png`; the browser demo's copies are `src/img/logo.webp` and `src/img/splash.webp` (about 230 KB together, not counted in the bar).
