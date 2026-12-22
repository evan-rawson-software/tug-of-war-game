# Splash and loading: the Muster screen

What shows from starting the game to the title screen. The look is Claude's work with Evan's notes of 2026-12-21 built in: no tagline, slower tips in a box that keeps its height, "Enter the battlefield" in place of "Press any button", and a new logo and background.

- **Boot splash** (Project Settings > Application > Boot Splash): the logo on `#0b0b11`, at least 1400 ms, while the engine starts.
- **Muster screen** (`godot/ui/screens/muster.gd`): the key art of the two armies meeting under their towers fades up from dark with drifting embers, then the oak panel with the bar, step text and a tip. When loading ends the bar gives way to the "Enter the battlefield" button; any key, click or controller button works too.
- The panel is its full size from the start: the button is laid out while the bar shows, and the tip box is as tall as the longest tip at the text size in use. A tip stays 14 seconds and fades to the next.
- Calm effects: no fades, drift or embers.

## The logo and the key art

Original art, made in Blender by the scripts in `tools/blender/logo/` (see its README): `logo.py` the logo and the icon's emblem, `scene.py`, `sky.py` and `comp.py` the key art, built from the game's own Warband models. Files: `godot/ui/theme/textures/logo.png`, `splash_art.jpg`, `boot_splash.png`, `icon.png`.
