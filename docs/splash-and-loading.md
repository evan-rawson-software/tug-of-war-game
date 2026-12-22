# Splash and loading: the Muster screen

Status (2026-12-18): built in the browser demo (`src/boot.js`). Not a confirmed design decision: the look and the start step were chosen by Claude. Evan reviewed it on 2026-12-22: no tagline, slower tips in a box that keeps its height, and a start prompt that doesn't look like a button (all built here); a new logo and background are still to come.

## What the player sees

One screen, in three phases, over the title screen:

1. **Splash** (about 1.4 s): the Rope Crest (your blue banner and the enemy's red one pulling one gold rope, with a knot in a brass ring) and the title "Tug of War". A tap, click or key skips straight to the next phase.
2. **Loading**: a brass progress bar with the percentage and the step being loaded, and under it a tip on parchment. Each tip stays at least 12 seconds (`TIP_MS`); the clock starts when the tip can be read, not during the splash. The tip box never changes height: every tip is laid out in the same place and only one is visible, so the box is as tall as the longest one at any width and text size, and it keeps the height it first showed at when the web font arrives.
3. **Ready**: the bar gives way to "Tap to enter the battlefield", plain gold text that slowly pulses, in the space the bar had, so nothing moves. It has no box, but it is still a real button with focus, so the keyboard, a controller and screen readers can use it. The tips keep changing while it waits. Any tap, click, key or controller button closes the screen and shows the title screen, already in 3D. In the browser this tap is also the first tap that lets music play, so the title music starts with it.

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

## In the Godot 4.7 port

- **Splash** becomes Godot's boot splash: Project Settings > Application > Boot Splash, image = the Rope Crest and title on `#201a17`, Background Color `#201a17`, Fullsize off, Minimum Display Time 1400 ms. It shows while the engine starts and can't be skipped there, so keep the time short.
- **Loading** becomes the first scene, `Muster.tscn`: the same oak panel, bar, step text and tips. Start `ResourceLoader.load_threaded_request()` for the title scene and the shared unit and building scenes, and read `load_threaded_get_status(path, progress)` each frame to drive the bar. Use the same step names in order.
- **Ready**: on Steam there is no browser rule for sound, so music can start during loading. Keep "Press any button" (any key, click or controller button, on Steam Deck too) as the moment the title screen takes over, or go straight on when loading ends; that choice is open.
- Tips live in one list (`TIPS` in `boot.js` today). Each tip states a confirmed rule from `design-decisions.md`, with no placeholder numbers, so update a tip when its rule changes.
