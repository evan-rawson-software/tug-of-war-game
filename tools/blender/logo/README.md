# The logo, the icon and the first key art

Since 2026-12-23 the title picture (`splash_art.jpg`) is made of the Ink Legend models instead: `godot/ink/tools/ink_art.tscn` and `tools/blender/ink/splash.py`
(`docs/ink-legend.md`). `scene.py`, `sky.py` and `comp.py` made the one before it. The logo and the icon still come from here.

Since 2026-12-30, when Evan named the game Not Another Step, `title.py` draws the logo and the boot splash, flat and inked like the models, without Blender:

    python3 -m pip install pillow numpy
    python3 title.py ../../../godot/ui/theme/textures        # about a minute; add 1 for a quick rough one

`logo.py` still makes the icon. What follows is about it and the first key art.

All of it is modelled and lit here in Blender's Python module; nothing is downloaded. The letters are Cinzel Black (SIL Open
Font License, the interface's title font), reshaped and carved.

    python3 -m pip install bpy fonttools shapely scipy pillow
    python3 cloth.py                                # the two banner cloths logo.py hangs
    python3 logo.py logo.png 2000 72                # the old Tug Of War logo, clear background (crop it to its box)
    python3 logo.py icon.png 512 40 icon            # the emblem for the window icon
    python3 scene.py scene.png 3360 20              # the battle and its depth picture (long: about half an hour on 4 cores)
    python3 sky.py sky.png 3360 1440
    python3 comp.py scene.png sky.png splash_art.jpg

Textures go to `godot/ui/theme/textures/`; `logo.png` is imported with mipmaps.
