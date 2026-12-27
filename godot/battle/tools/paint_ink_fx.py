#!/usr/bin/env python3
"""Paints the smoke and dust puff of the Ink Legend style: godot/battle/textures/puff_ink.png. Two flat tones with a dry-brushed border between them and a hard,
lumpy rim, drawn four times as big and scaled down. battle_fx.gd tints it and fades it.   python3 godot/battle/tools/paint_ink_fx.py"""
import os
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures', 'puff_ink.png'); N = 512
y, x = np.mgrid[0:N, 0:N] / (N / 2) - 1.
LUMPS = [(-.02, .02, .52), (-.44, .12, .34), (-.24, -.36, .36), (.22, -.38, .34), (.46, .02, .35), (.26, .36, .32), (-.20, .40, .32)]
body = np.max([1 - np.hypot(x - a, y - b) / r for a, b, r in LUMPS], axis=0); shade = np.zeros((N, N))
for a, b, r in LUMPS:       # every lump has its own shaded side, down to the right, away from the sun
    i = np.hypot(x - a, y - b) < r; streak = .10 * np.sin((x - y) * 46 + 3 * np.sin(y * 9)) * np.sin((x - y) * 17 + 1)
    s = np.hypot(x - a + r * .34, y - b + r * .40) > r * (.98 + streak); shade = np.where(i, s, shade)
g = np.where(shade > .5, .70, 1.); line = (body < .055) & (x + y > -.15); g = np.where(line, .30, g); a = (body > 0) * 1.
im = Image.fromarray((np.dstack([g, g, np.minimum(1, g * 1.02), a]) * 255).astype(np.uint8)); im.resize((128, 128), Image.LANCZOS).save(OUT); print(OUT)
