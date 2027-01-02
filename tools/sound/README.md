# Sound kit

Makes the game's sound effects from noise, sine waves and simple physics (struck metal, wood and stone, moving air, falling weight). No recording goes in, so nothing needs a licence or a credit.

    python3 -m pip install numpy scipy            # and ffmpeg
    python3 tools/sound/make.py --game godot/ui/sfx [name ...]   # the game's own files, then open or import the project once
    python3 tools/sound/make.py OUT_FOLDER [name ...]            # plain .wav files to listen to (needs soundfile)

The game picks a battle sound in `godot/ui/core/sound_map.gd` (by unit, element, ability or effect; `ui_` sounds are asked for by name) and plays it in `godot/ui/core/game_audio.gd`. Most have several takes, so that a sound isn't heard the same way twice in a row. `LEVEL` in `make.py` says how loud each one is next to a sword hit; `BASE` moves them all.

A sound can have several clips, each with its own takes: the game draws a clip, then a take of it. Files are numbered through (`sword_0` to `sword_5` are its first clip, `sword_6` to `sword_9` its second), and `clips` in `bank.json` has `[takes, loudness]` for each. `--game sword` makes the whole set again. It only writes files, so delete the last ones yourself if a sound gets fewer.

- `syn.py`: the building blocks.
- `make.py`: one maker per sound of the first pass, and how many takes each gets. The same take always comes out the same.
- `picked/`: the clips Evan picked from the second pass (2027-01-01), which came in sets. `PICKED` in `picked/__init__.py` says what each of those sounds is made of: today's sound (`TODAY`, from `make.py`), new clips, or both, with the settings found for each. The makers are in `a.py` to `f.py` (first set) and in `h.py` and `i.py` (second set, clips 6 to 10), `k.py` and `l.py` (third set, clips 11 to 15) and `m.py` and `n.py` (fourth set, clips 16 to 20), which are made full from the start and take no settings. A sound that isn't in `PICKED` is one clip from `make.py`.
- `crisp.py`: what the second pass is built from and finished with: dry, a hard front, little between 200 and 500 Hz.
- `alt.py`: other versions of the sounds Evan had made again. `PICK` in `make.py` is what he picked.
- `tuned.json`: settings for the makers that were tuned.

Sounds from other games were studied for length, attack, pitch and tone only. They are not in this repository and are not read by this kit.
