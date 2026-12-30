# Splash and loading: the Muster screen

What shows from starting the game to the title screen. The look is Claude's work with Evan's notes of 2026-12-21 built in: no tagline, slower tips in a box that keeps its height, and a new logo and background. Since 2026-12-26 no button waits at the end (Evan: "Automatically progress to the main menu when the splash screen finishes loading").

- **Boot splash** (Project Settings > Application > Boot Splash): the logo on `#0b0b11`, at least 1400 ms, while the engine starts.
- **Muster screen** (`godot/ui/screens/muster.gd`): the key art of the two armies meeting under their towers fades up from dark with drifting embers, then the oak panel with the bar, step text and a tip. When the bar is full the main menu opens by itself, with the usual short fade.
- It stays at least 3 seconds (`MIN_S`), so a fast load doesn't flash by: the bar's last step takes that long to fill. A slow load gives up waiting after 25 seconds (`MAX_S`).
- The title music starts here and plays on in the menu.
- A press only skips the 1.4 seconds before the panel shows. The main menu never gets it: it drops presses for its first 0.6 seconds (`LATE_S` in `title.gd`), since a press to hurry the splash along could land on Continue run or New run. `godot/ui/tests/splash_test.gd` checks this with keyboard, mouse and controller.
- The panel is its full size from the start: the tip box is as tall as the longest tip at the text size in use. A tip stays 14 seconds and fades to the next.
- Calm effects: no fades, drift or embers.

## The battle behind the main menu

Evan, 2026-12-23: "On the main menu, the animated 3d background is out of date. Can you use the real game engine to render it so any updates get reflected there automatically? I like its current moving camera perspective". So the title, Commander and Online Co-op screens show a real battle (`godot/ui/stage/menu_battle.gd`): the battle view, the rules and the enemy's own building brain, on both sides, with armies off a made-up run. No list of units or models is kept for it.

- The camera is the first menu's: the same angle, height and slow sway, set back for the longer lane.
- Both sides start rich and with tougher towers, and the losing side gets gold each round, so the fight sways. When a tower falls it stays in view 5 seconds, then the picture fades into another battle.
- It plays at normal speed whatever speed you picked, follows Calm effects, Battle speed and Team colours, makes no sound and saves nothing.
- The splash loads it a piece a frame. Run history keeps it waiting; a run's map or battle lets it go.
- `godot/ui/tests/menu_battle_test.gd` checks all of this.

## The logo and the key art

Original art. The logo, NOT ANOTHER STEP over blue and red war cloth with a sword driven down behind it, is drawn in the Ink Legend look by `title.py` in `tools/blender/logo/`, and the icon's emblem is made in Blender by `logo.py` there (see its README). The key art shows the game's own Ink Legend models since 2026-12-23, taken by `godot/ink/tools/ink_art.tscn` with the sky and land of `tools/blender/ink/splash.py` (`docs/ink-legend.md`). Files: `godot/ui/theme/textures/logo.png`, `splash_art.jpg`, `boot_splash.png`, `icon.png`.
