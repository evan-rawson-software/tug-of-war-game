"""Draws the game's logo, NOT ANOTHER STEP, in the Ink Legend look: flat colours in hard steps under a heavy pen line (docs/ink-legend.md).
  python3 title.py <textures folder> [1: a quick rough one]        needs: pip install pillow numpy; writes logo.png and boot_splash.png there
Original art: the letters are Cinzel Black (SIL Open Font License, the interface's title font), all else is drawn here."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
W, H, Q = 1400, 966, int(sys.argv[2]) if len(sys.argv) > 2 else 3   # the logo's size, and how many times bigger it is drawn
INK, CREAM = '#181126', '#fff4cc'
def rgb(s): return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
im = np.zeros((H * Q, W * Q, 3), np.float32); al = np.zeros((H * Q, W * Q), bool)
YY, XX = np.mgrid[0:H * Q, 0:W * Q].astype(np.float32) / Q
def put(m, c): im[m] = rgb(c); al[m] = True
def poly(*rings):
    m = Image.new('L', (W * Q, H * Q)); d = ImageDraw.Draw(m)
    for r in rings: d.polygon([(x * Q, y * Q) for x, y in r], fill=255)
    return np.asarray(m) > 127
def grow(m, r):
    """the mask, r wider all round"""
    r = int(r * Q); out = m.copy(); ys = range(-r, r + 1)
    run = np.cumsum(np.pad(m, ((0, 0), (r + 1, r))).astype(np.int32), 1)
    for dy in ys:
        k = int(math.sqrt(r * r - dy * dy)); w = m.shape[1]
        row = (run[:, r + k + 1:r + k + 1 + w] - run[:, r - k:r - k + w]) > 0
        if dy >= 0: out[dy:] |= row[:row.shape[0] - dy]
        else: out[:dy] |= row[-dy:]
    return out
def move(m, x, y):
    o = np.zeros_like(m); x, y = int(x * Q), int(y * Q); h, w = m.shape
    o[max(0, y):h + min(0, y), max(0, x):w + min(0, x)] = m[max(0, -y):h + min(0, -y), max(0, -x):w + min(0, -x)]; return o

# ---------- the three words, each letter fattened, each word stretched to its width and arched ----------
F = ImageFont.truetype(os.path.join(HERE, '../../../godot/ui/fonts/Cinzel.ttf'), 400); F.set_variation_by_axes([900])
def word(s, wide, base, tall, gap, bend, fat=7):
    """wide, tall: its size; base: its foot's y in the middle; bend: how much taller (+) or deeper (-) its ends are"""
    x = 60; pic = Image.new('L', (3600, 700)); d = ImageDraw.Draw(pic)
    for ch in s:
        d.text((x, 560), ch, font=F, fill=255, anchor='ls', stroke_width=fat); x += F.getlength(ch) + gap.get(ch, gap['']) 
    b = pic.getbbox(); a = np.asarray(pic.crop(b)).astype(np.float32); h, w = a.shape
    u = (XX - (W - wide) / 2) / wide * (w - 1); e = ((XX - W / 2) / (wide / 2)) ** 2
    top, foot = base - tall * (1 + max(0, bend) * e), base + tall * max(0, -bend) * e
    v = (YY - top) / (foot - top) * (h - 1); ins = (u >= 0) & (u <= w - 1) & (v >= 0) & (v <= h - 1)
    u, v = np.clip(u, 0, w - 1.001), np.clip(v, 0, h - 1.001); i, j = u.astype(int), v.astype(int); p, q = u - i, v - j; n, k = np.minimum(i + 1, w - 1), np.minimum(j + 1, h - 1)
    return ins & ((a[j, i] * (1 - p) + a[j, n] * p) * (1 - q) + (a[k, i] * (1 - p) + a[k, n] * p) * q > 127), top, foot
WORDS = [word('NOT', 700, 352, 206, {'': 22}, .16), word('ANOTHER', 1196, 564, 168, {'': 16, 'A': 6}, 0), word('STEP', 780, 818, 212, {'': 22}, -.16)]
LET = WORDS[0][0] | WORDS[1][0] | WORDS[2][0]

# ---------- the sword behind it all, driven into the ground ----------
C = W / 2
blade = [(C - 40, 90), (C + 40, 90), (C + 36, 872), (C, 944), (C - 36, 872)]
guard = [(C - 172, 78), (C - 150, 112), (C - 60, 100), (C, 116), (C + 60, 100), (C + 150, 112), (C + 172, 78), (C + 128, 70), (C + 60, 76), (C, 66), (C - 60, 76), (C - 128, 70)]
grip = [(C - 15, 38), (C + 15, 38), (C + 18, 78), (C - 18, 78)]
gem = [(C, 16), (C + 26, 34), (C, 52), (C - 26, 34)]
sword = poly(blade, guard, grip, gem)
# ---------- torn war cloth on both sides, blue against red ----------
def cloth(y0, y1, reach, seed):
    r = random.Random(seed); n = 6; p = [(C, y0)]
    p += [(C + reach * .55, y0 + 10), (C + reach, y0 - 12)]
    for i in range(1, n): p.append((C + reach - (r.uniform(46, 92) if i % 2 else r.uniform(-6, 14)), y0 - 12 + (y1 - y0 + 24) * i / n))
    return p + [(C + reach, y1 + 12), (C + reach * .55, y1 - 10), (C, y1)]
flags = [cloth(196, 336, 556, 3), cloth(640, 800, 580, 8)]
flags += [[(W - x, y) for x, y in f] for f in flags]
back = grow(LET, 30) | poly(*flags); back |= ~grow(~grow(back, 26), 26) & (abs(XX - C) < 452)      # no holes between the words
allof = ~grow(~grow(sword | back, 24), 24) & (abs(XX - C) < 180) | sword | back
put(grow(allof, 13), CREAM); put(grow(allof, 8), INK)      # a light edge, so it stands out on a dark screen too
put(poly(blade), '#8fb1e2'); put(poly(blade) & (XX < C), '#eef4ff'); put(poly(blade) & (abs(XX - C) < 4), INK)
put(poly(guard), '#e98a2a'); put(poly(guard) & (YY < 90), '#ffd45e'); put(poly(grip), '#7d1a26'); put(poly(grip) & (XX < C), '#b7332a'); put(poly(gem), '#2c5cc4'); put(poly(gem) & (XX < C), '#9cc0f2')
for y in (54, 66): put(poly([(C - 18, y), (C + 18, y - 5), (C + 18, y), (C - 18, y + 5)]), INK)
put(poly(guard) & ~move(poly(guard), 0, -5) & (YY > 90), '#a34f16')
# the cloth: two colours that meet on a torn line, rays in hard steps
tear = C + 14 * (np.abs((YY / 84) % 1 - .5) * 4 - 1)
left = XX < tear; ang = np.arctan2(YY - 500, XX - C); ray = np.sin(ang * 22) > .25
for side, c in ((left, ('#1d3a92', '#2c5cc4')), (~left, ('#7d1a26', '#b7332a'))): put(back & side, c[0]); put(back & side & ray, c[1])
for f in flags:                                                              # gold hems, folds
    m = poly(f); hem = m & ~(move(m, 0, 9) & move(m, 0, -9)); put(hem & ~grow(LET, 24) & (abs(XX - C) > 340), '#ffc246')
    s = 1 if f[1][0] > C else -1; x = f[1][0] + s * 118; y0, y1 = f[0][1], f[-1][1]
    for k in (0, 62): put(poly([(x + s * k - 5, y0 + 20), (x + s * k + 5, y0 + 20), (x + s * (k + 12), y1 - 38)]) & m, INK)
put(back & (abs(XX - tear) < 5), INK)

# ---------- the letters: a pen line, a dark side below, a face in three steps, lit from the top left ----------
side = LET | move(LET, 0, 5) | move(LET, 0, 10) | move(LET, 0, 14)
put(grow(side, 11), INK); put(side, '#8a3d14')
for k, (m, top, foot) in enumerate(WORDS):
    v = (YY - top) / (foot - top); cut = .06 * (np.abs((XX / 74) % 1 - .5) * 2 - .5)         # a crooked line between the steps
    tones = ('#ffe08a', '#ffc246', '#ee9430') if k != 1 else ('#ffffff', '#ffeec2', '#f3cf8a')
    put(m, tones[1]); put(m & (v + cut < .40), tones[0]); put(m & (v + cut > .76), tones[2])
    put(m & ~move(m, -4, -5), '#c4661f' if k != 1 else '#d09a4e'); put(m & ~move(m, 4, 5), CREAM if k != 1 else '#ffffff')

def pen(x, y, x2, y2, w):
    """a pen stroke, thick where it starts and sharp at its end"""
    dx, dy = x2 - x, y2 - y; l = math.hypot(dx, dy); nx, ny = -dy / l * w / 2, dx / l * w / 2
    return poly([(x + nx, y + ny), (x + dx * .5 + nx * .8, y + dy * .5 + ny * .8), (x2, y2), (x + dx * .5 - nx * .8, y + dy * .5 - ny * .8), (x - nx, y - ny)])
R = random.Random(5)
for m, top, foot in WORDS:                                                   # nicks from the fight: ink cuts in from the letters' edges
    f, t = foot[-1, W * Q // 2], top[-1, W * Q // 2]; xs = [x for x in range(120, W - 120, 8)]
    edge = m & ~move(m, -2, 0)                                               # the right-hand edges
    pts = [(x, y) for y in np.arange(t + 24, f - 24, 7) for x in xs if edge[int(y * Q), int(x * Q):int((x + 8) * Q)].any()]
    R.shuffle(pts); kept = []
    for x, y in pts:
        if len(kept) < 6 and all(math.hypot(x - a, y - b) > 95 for a, b in kept): kept.append((x, y))
    for x, y in kept:
        l = R.uniform(22, 34); put(pen(x + 10, y - 4, x - l, y + l * .55, 9) & m, INK); put(pen(x + 10, y + 11, x - l * .5, y + 11 + l * .35, 5) & m, INK)

def pic():
    """as a picture: each pixel's colour is that of its inked part"""
    a = al.reshape(H, Q, W, Q).mean((1, 3)); c = (im * al[..., None]).reshape(H, Q, W, Q, 3).sum((1, 3)) / np.maximum(al.reshape(H, Q, W, Q).sum((1, 3)), 1)[..., None]
    return Image.fromarray(np.dstack([c, a * 255]).round().astype(np.uint8), 'RGBA')
logo = pic(); logo.save(os.path.join(OUT, 'logo.png'), optimize=True)
boot = Image.new('RGB', (960, 660), '#0b0b11'); small = logo.resize((900, round(900 * H / W)), Image.LANCZOS); boot.paste(small, (30, (660 - small.height) // 2), small)
boot.save(os.path.join(OUT, 'boot_splash.png'), optimize=True)
