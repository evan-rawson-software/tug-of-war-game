#!/usr/bin/env python3
"""Paints the run map in Ink Legend into godot/ui/map/: the sheet, and the small trees, rocks, hills and the banner that godot/ui/core/war_map.gd scatters.
First render the pieces from the battlefield's own models:  godot/ui/tools/map_sprites.gd -- --out DIR
Then:                                                       python3 godot/ui/tools/paint_map.py DIR
The land, its shores, the pass and every size are the painted map's of 2026-12-21, which this replaced (Evan, 2026-12-26), so war_map.gd places everything as
before: warm paper with a few flat washes that dry to a crisp edge, one ink, the battlefield's stone for the mountains and its pines."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
SP = os.path.join(sys.argv[1], ''); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'map', ''); K = 2
WIDE, PASS = 2720, 1150   # war_map.gd SHEET.x and PASS
def hexc(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
def noise(w, h, scale, seed, octv=5, stretch=(1, 1)):
    scale *= K; r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for o in range(octv):
        cw = max(2, int(w / scale * 2 ** o / stretch[0]) + 3); ch = max(2, int(h / scale * 2 ** o / stretch[1]) + 3); g = r.random((ch, cw)).astype(np.float32)
        out += np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC)) * amp; tot += amp; amp *= .52
    return out / tot
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t[..., None]
def save(n, rgb, a=None, q=0):
    im = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
    if a is not None: im = np.dstack([im, (np.clip(a, 0, 1) * 255).astype(np.uint8)])
    Image.fromarray(im).save(OUT + n, **(dict(quality=q, alpha_quality=95, method=6) if q else {})); print(n, im.shape)
def load(n): return np.asarray(Image.open(SP + n + '.png').convert('RGBA'), np.float32) / 255
def trim(a, pad=4):
    ys, xs = np.where(a[..., 3] > .03); b = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; return np.pad(b, ((pad, pad), (pad, pad), (0, 0)))
def resize(a, h=None, size=None):
    p = a.copy(); p[..., :3] *= p[..., 3:]; w, h = size or (int(round(a.shape[1] * h / a.shape[0])), h)
    o = np.clip(np.dstack([np.asarray(Image.fromarray(p[..., i]).resize((w, h), Image.LANCZOS)) for i in range(4)]), 0, 1); o[..., :3] /= np.maximum(o[..., 3:], 1e-4); return np.clip(o, 0, 1)
def foot(a, part): n = a.shape[0]; b = a.copy(); b[..., 3] *= (1 - ss(1 - part, 1 - part * .15, np.arange(n) / n))[:, None]; return b       # it stands in the paper: its foot runs out
def put(dst, spr, cx, by):
    h, w = spr.shape[:2]; x = int(round(cx - w / 2)); y = int(round(by - h)); H, W = dst.shape[:2]; x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x]; a = s[..., 3:]; dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - a) + s[..., :3] * a
W, H = WIDE * K, 1080 * K; W1, H1 = WIDE, 1080; rng = np.random.default_rng(3)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / K
# --- the land and its shore ---
cx, cy = W1 / 2, (104 + H1) / 2 + 4; ex = np.maximum(np.abs(xx - cx) - (W1 / 2 - 960), 0)
rr = ((ex / 890) ** 7 + (np.abs(yy - cy) / ((H1 - 104) / 2 - 58)) ** 7) ** (1 / 7)
land = rr + (noise(W, H, 260, 11, 5) - .5) * .13 + (noise(W, H, 60, 12, 3) - .5) * .045 < 1.
dist = (ndi.distance_transform_edt(~land) - ndi.distance_transform_edt(land)).astype(np.float32) / K
u = (xx - 60) / (W1 - 120) + (noise(W, H, 300, 21, 4) - .5) * .08; pas = (PASS + 35 - 60) / (W1 - 120)
INK = hexc('#17151d')
# --- three lands, each one paper and two flat washes with a crisp drying edge ---
grain = noise(W, H, 5, 2, 2, (6, 1)); bristle = noise(W, H, 7, 9, 3, (14, .5))
def crisp(n, at, e=.006): return ss(at - e, at + e, n)
def paper(c0, c1, c2, seed):
    a, b = noise(W, H, 300, seed, 4), noise(W, H, 170, seed + 1, 4, (2.2, 1)); P = np.broadcast_to(hexc(c0), (H, W, 3)).copy()
    P = mix(P, hexc(c1), crisp(a, .54) * .55); P = mix(P, hexc(c1), crisp(b, .60) * .5); return mix(P, hexc(c2), crisp(a + .25 * b, .76) * .5)
g = crisp(u, pas + .01, .0012); ash = crisp(u, .75, .0012)
P = paper('#c3c79c', '#b1b98a', '#9fab7d', 31); P = mix(P, paper('#e0c08a', '#d2ab72', '#c0945c', 41), g); P = mix(P, paper('#a89a92', '#978880', '#83736e', 51), ash)
for b in (pas + .01, .75):      # where one land's wash dries against the next, a darker rim, and a few dry strokes of it over the border
    P = mix(P, INK, np.exp(-np.abs(u - b) / .0011) * .30 * (bristle > .40)); P = mix(P, INK, ss(.0, .012, u - b) * (1 - ss(.012, .030, u - b)) * crisp(bristle, .62, .02) * .16)
P *= (.975 + .05 * grain)[..., None]
# --- the sea: a darker wash close in, long brushed swells further out ---
sea = ss(-.6, .6, dist); S = np.broadcast_to(hexc('#b9c7bd'), (H, W, 3)).copy(); sn = noise(W, H, 200, 61, 4, (3, 1))
S = mix(S, hexc('#a2b7b1'), crisp(sn, .5) * .6); S = mix(S, hexc('#86a19f'), (1 - crisp(dist + (noise(W, H, 60, 62, 3) - .5) * 26, 17, .7)) * .75); P = mix(P, S, sea)
for k, (d0, w, al) in enumerate(((8, 1.7, .85), (19, 1.3, .6), (32, 1.0, .45), (46, .8, .32))):
    ln = np.clip(w + .5 - np.abs(dist - d0 - (noise(W, H, 40, 70 + k, 2) - .5) * 6) * 1.5, 0, 1) * crisp(noise(W, H, 80, 80 + k, 2, (2, 1)), .50, .05); P = mix(P, hexc('#27454a'), ln * al)
# the shore: a brush pressed hard and let go
pr = noise(W, H, 90, 91, 2); P = mix(P, INK, np.clip(1.1 + 3.4 * ss(.35, .72, pr) - np.abs(dist - .8), 0, 1) * (1 - .8 * crisp(bristle, .66, .03) * ss(.35, .5, pr)))
P = mix(P, INK, (np.clip(1.0 - np.abs(dist + 7 + 5 * pr), 0, 1)) * crisp(noise(W, H, 60, 92, 2), .55, .05) * .55)
# --- the mountains: the battlefield's peaks. A range that shuts the land in two with one pass at the middle, and dark ones round the boss ---
PK = [foot(trim(load('peak%d' % i)), .20) for i in range(7)]; AK = []
for i in range(5):
    a = foot(trim(load('ash%d' % i)), .20); L = a[..., :3] @ np.array([.3, .59, .11], np.float32); a[..., :3] = mix(np.broadcast_to(INK, a[..., :3].shape), hexc('#8d7c7a'), np.clip(L * 1.25, 0, 1)); AK.append(a)
items = []
def ridge(x0, x1, ys, n, kind, big):
    for i in range(n): items.append((ys[0] + (ys[1] - ys[0]) * rng.random(), x0 + (x1 - x0) * rng.random(), kind, big * (.75 + .6 * rng.random()), int(rng.integers(0, 99))))
CY = 580
ridge(PASS - 150, PASS + 45, (250, CY - 150), 21, PK, 128); ridge(PASS - 150, PASS + 45, (CY + 225, 1000), 18, PK, 128)
ridge(W1 - 440, W1 - 110, (262, CY - 165), 21, AK, 112); ridge(W1 - 440, W1 - 110, (CY + 245, 985), 19, AK, 112)
for y, x, kind, h, i in sorted(items, key=lambda q: q[0]):
    if dist[int(min(H - 1, y * K)), int(min(W - 1, x * K))] > -26: continue
    m = resize(kind[i % len(kind)], int(h * K)); put(P, m, x * K, y * K)
# --- the sheet's worn edge on a dark table ---
edge = np.minimum(np.minimum(xx - 14, W1 - 14 - xx), np.minimum(yy - 102, H1 - 12 - yy)) + (noise(W, H, 50, 70, 5) - .5) * 22
sheet = ss(-1, 1.5, edge); P = mix(P, INK, np.exp(-np.maximum(edge, 0) / 5.) * .55); P = mix(P, hexc('#4a3a2b'), np.exp(-np.maximum(edge, 0) / 30.) * .30)
vg = (ex / 1920) ** 2 * 1.1 + (yy / H1 - .55) ** 2 * 1.2; P *= (1 - .22 * ss(.25, .62, vg))[..., None]
SH = np.roll(ndi.gaussian_filter(sheet, 10 * K), 6 * K, 0); A = sheet + (1 - sheet) * SH * .6; P = P * (sheet / np.maximum(A, 1e-4))[..., None]
small = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((W * 3 // 4, H * 3 // 4), Image.LANCZOS))
save('sheet.webp', np.dstack([small(P[..., i]) for i in range(3)]), small(A), 92)
# --- the small pieces, at the heights the painted ones had ---
def out(n, s): save(n + '.png', s[..., :3], s[..., 3])
def lift(a, k, tint=None):      # leaves lighter than on the battlefield: the map is small, and its stops and roads have to stand out
    b = a.copy(); L = b[..., :3].max(-1); leaf = ss(.13, .30, L); c = np.clip(b[..., :3] ** .82 * k, 0, 1)
    if tint is not None: c = mix(c, np.clip(L[..., None] ** .82 * k * hexc(tint) * 1.25, 0, 1), np.full(L.shape, .5, np.float32))
    b[..., :3] = mix(b[..., :3], c, leaf); return b
for n, h, k, t in (('pine0', 108, 1.35, '#6f9a86'), ('oak0', 98, 1.35, '#7fa48c'), ('oak1', 102, 1.35, '#7fa48c'), ('autumn0', 98, 1.2, '#e0953c'), ('autumn1', 102, 1.2, None), ('autumn2', 106, 1.2, '#d9753a')): out(n, lift(resize(trim(load(n)), h), k, t))
for n, h in (('dead0', 100), ('dead1', 100), ('rocks0', 58), ('rocks1', 54)): out(n, resize(trim(load(n)), h))
for n in ('hill', 'dune', 'crag'):
    for i, h in enumerate((106, 94)): out('%s%d' % (n, i), foot(resize(trim(load('%s%d' % (n, i))), h), .16))
b = resize(trim(load('banner'), 2), 204); out('banner', b)
