# The logo, the icon and the splash screen's key art

All of it is modelled and lit here in Blender's Python module; nothing is downloaded. The letters are Cinzel Black (SIL Open
Font License, the interface's title font), reshaped and carved.

    python3 -m pip install bpy fonttools shapely scipy pillow
    python3 cloth.py                                # the two banner cloths logo.py hangs
    python3 logo.py logo.png 2000 72                # the logo, clear background (crop it to its box)
    python3 logo.py icon.png 512 40 icon            # the emblem for the window icon
    python3 scene.py scene.png 3360 20              # the battle and its depth picture (long: about half an hour on 4 cores)
    python3 sky.py sky.png 3360 1440
    python3 comp.py scene.png sky.png splash_art.jpg

Textures go to `godot/ui/theme/textures/`; `logo.png` is imported with mipmaps.
