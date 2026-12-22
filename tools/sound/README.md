# Sound kit

Makes the game's sound effects from noise, sine waves and simple physics (struck metal, wood and stone, moving air, falling weight). No recording goes in, so nothing needs a licence or a credit.

Not in the game yet: Evan is comparing the first 14 with today's sounds (`godot/ui/core/game_audio.gd`) by ear.

    python3 -m pip install numpy scipy soundfile
    python3 tools/sound/make.py OUT_FOLDER [name ...]

- `syn.py`: the building blocks.
- `make.py`: one maker per sound, and how many takes each gets. The same take always comes out the same.
- `tuned.json`: settings for the makers that were tuned.

Sounds from other games were studied for length, attack, pitch and tone only. They are not in this repository and are not read by this kit.
