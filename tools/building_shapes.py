"""Draws docs/building-shapes.png, every building's shape, from godot/data/game_data.json. Run from the project's folder: python3 tools/building_shapes.py (needs Pillow)."""
import json
from PIL import Image, ImageDraw, ImageFont
D = json.load(open('godot/data/game_data.json', encoding='utf-8')); F = 'godot/ui/fonts/'
font = lambda n, s: ImageFont.truetype(F + n, s)
TITLE, HEAD, NAME, SMALL = font('Cinzel.ttf', 56), font('Cinzel.ttf', 32), font('AlegreyaSans-Bold.ttf', 30), font('AlegreyaSans-Medium.ttf', 25)
METAL = {'Bronze': (192, 128, 74), 'Silver': (201, 205, 214), 'Gold': (232, 184, 79), 'Unique': (214, 120, 220)}
rows = [(f, [b for b in D['BUILDINGS'] if b['faction'] == f]) for f in D['FACTIONS']] + [('Commanders', D['COMMANDER_BUILDINGS']), ('Uniques', D['UNIQUE_BUILDINGS'])]
rows = [(f if i == 0 else '', l[i:i + 6]) for f, l in rows for i in range(0, len(l), 6)]   # six in a line; the rest go under them
CW, CH, M, T = 330, 270, 40, 34
im = Image.new('RGB', (M * 2 + CW * 6, 140 + len(rows) * (CH + 52) + 20), (24, 21, 27)); d = ImageDraw.Draw(im)
d.text((M, 30), 'Building shapes', font=TITLE, fill=(240, 207, 133)); d.text((M, 98), 'The bottom edge of each shape is the front of the building.', font=SMALL, fill=(190, 182, 170))
for i, (k, c) in enumerate(METAL.items()):
    x = im.width - M - 560 + i * 145; d.ellipse([x, 54, x + 20, 74], fill=c); d.text((x + 28, 64), k, font=SMALL, fill=(214, 206, 192), anchor='lm')
y = 140
for name, list_ in rows:
    d.text((M, y), name, font=HEAD, fill=(214, 206, 192)); y += 46
    for i, b in enumerate(list_):
        x = M + i * CW; s = b['shape']; n = sum(r.count('#') for r in s); w, h = len(s[0]) * T, len(s) * T
        d.rounded_rectangle([x + 5, y, x + CW - 5, y + CH - 12], 14, fill=(38, 34, 42)); x0, y0 = x + (CW - w) / 2, y + 20 + (160 - h) / 2
        for r, row in enumerate(s):
            for c, ch in enumerate(row):
                if ch == '#': d.rounded_rectangle([x0 + c * T + 1, y0 + r * T + 1, x0 + c * T + T - 2, y0 + r * T + T - 2], 5, fill=METAL[b['rarity']])
        d.text((x + 20, y + 205), b['name'], font=NAME, fill=(243, 234, 216), anchor='lm'); d.text((x + 20, y + 235), '%d tile%s' % (n, '' if n == 1 else 's'), font=SMALL, fill=(176, 168, 158), anchor='lm')
    y += CH + 6
im.save('docs/building-shapes.png', optimize=True)
