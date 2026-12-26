# Sound kit

Makes the game's sound effects from noise, sine waves and simple physics (struck metal, wood and stone, moving air, falling weight). No recording goes in, so nothing needs a licence or a credit.

    python3 -m pip install numpy scipy            # and ffmpeg
    python3 tools/sound/make.py --game godot/ui/sfx [name ...]   # the game's own files, then open or import the project once
    python3 tools/sound/make.py OUT_FOLDER [name ...]            # plain .wav files to listen to (needs soundfile)

The game picks a battle sound in `godot/ui/core/sound_map.gd` (by unit, element, ability or effect; `ui_` sounds are asked for by name) and plays it in `godot/ui/core/game_audio.gd`. Most have several takes, so that a sound isn't heard the same way twice in a row. `LEVEL` in `make.py` says how loud each one is next to a sword hit; `BASE` moves them all.

- `syn.py`: the building blocks.
- `make.py`: one maker per sound (49), and how many takes each gets. The same take always comes out the same.
- `alt.py`: other versions of the sounds Evan had made again. `PICK` in `make.py` is what he picked.
- `tuned.json`: settings for the makers that were tuned.

Sounds from other games were studied for length, attack, pitch and tone only. They are not in this repository and are not read by this kit.
