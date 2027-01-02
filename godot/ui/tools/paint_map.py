#!/usr/bin/env python3
"""Paints the run map in Ink Legend into godot/ui/map/: the sheet, and the small trees, rocks, hills and the banner that godot/ui/core/war_map.gd scatters.
First render the pieces from the battlefield's own models:  godot/ui/tools/map_sprites.gd -- --out DIR
Then:                                                       python3 godot/ui/tools/paint_map.py DIR
Painted anew on 2027-01-02 (Evan: "The map looks kind of sad now that the rest of the graphics have been updated. The background is too plain"): three lands in the
battlefield's strong flat colours, each dried to a crisp edge, one ink; cliffs over a deep sea with ships in its bays, fields, bluffs, and a volcano over the last boss.
where.png tells war_map.gd where something may stand: 0 nowhere, 128 only low things (fields), 255 anywhere."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
SP = os.path.join(sys.argv[1], ''); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'map', ''); K = 2
WIDE, PASS = 2720, 1150   # war_map.gd SHEET.x and PASS
# the lands' colours: [the paper, a wash, a deep wash, a light one], the places among the trees and how tall they are on the map, what sails: [what, x, its foot, how tall, turned]
LANDS = (('#b3c27b', '#9db166', '#869f56', '#c8d092'), ('#e9b76c', '#dca152', '#c98742', '#f1cb89'), ('#8f7e89', '#7a6977', '#645565', '#a3919b'))
SITES = dict(village=80, hamlet=60, mill=98, lookout=98, ring=52, camp=66, ruin=70, columns=72, ricks=50, chapel=86, thrower=64, bones=60, burnt=90, gate=70, foe_camp=66, pyre=62)
SEA = (('ship', 590, 214, 74), ('skerry', 742, 196, 26), ('serpent', 1545, 212, 54), ('foe_ship', 2052, 196, 62, True), ('light', 352, 1002, 82), ('skerry', 1985, 1004, 24), ('foe_ship', 2148, 1012, 66, True), ('ship', 850, 1034, 50))
COMPASS = (1395, 975, 42)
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
W, H = WIDE * K, 1080 * K; W1, H1 = WIDE, 1080; rng = np.random.default_rng(3); CY = 580
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / K
# --- the land and its shore. BAYS: [where, how wide, how deep] cut into the north shore (> 0) or the south one (< 0) ---
BAYS = ((610, 170, 74), (1560, 190, 78), (2040, 130, 52), (360, 150, -64), (1395, 190, -80), (2150, 170, -66))
bay = lambda s: sum(d * s * np.exp(-((xx - x) / (w * .62)) ** 4) for x, w, d in BAYS if d * s > 0)
cx = W1 / 2; ex = np.maximum(np.abs(xx - cx) - (W1 / 2 - 960), 0)
top, bot = 176 + bay(1), 996 - bay(-1)
v = np.where(yy < CY, (CY - yy) / (CY - top), (yy - CY) / (bot - CY))
rr = ((ex / 882) ** 7 + v ** 7) ** (1 / 7)
land = rr + (noise(W, H, 240, 11, 5) - .5) * .15 + (noise(W, H, 60, 12, 3) - .5) * .05 < 1.
CL = 15; deep = np.zeros_like(land)          # the south shore falls off as a cliff
for k in range(1, CL * K + 1): deep[k:] |= land[:-k]
cliff = deep & ~land
dist = (ndi.distance_transform_edt(~land) - ndi.distance_transform_edt(land)).astype(np.float32) / K
off = ndi.distance_transform_edt(~(land | cliff)).astype(np.float32) / K
u = (xx - 60) / (W1 - 120) + (noise(W, H, 300, 21, 4) - .5) * .09; pas = (PASS + 35 - 60) / (W1 - 120)
INK = hexc('#17151d')
# --- three lands, each one colour and three flat washes with a crisp drying edge ---
grain = noise(W, H, 5, 2, 2, (6, 1)); bristle = noise(W, H, 7, 9, 3, (14, .5))
def crisp(n, at, e=.006): return ss(at - e, at + e, n)
def paper(c0, c1, c2, c3, seed):
    a, b = noise(W, H, 300, seed, 4), noise(W, H, 170, seed + 1, 4, (2.2, 1)); P = np.broadcast_to(hexc(c0), (H, W, 3)).copy()
    P = mix(P, hexc(c3), (1 - crisp(a, .42)) * .55); P = mix(P, hexc(c1), crisp(a, .53) * .8); P = mix(P, hexc(c1), crisp(b, .58) * .6); return mix(P, hexc(c2), crisp(a + .25 * b, .735) * .8)
g = crisp(u, pas + .01, .0012); ash = crisp(u, .735, .0012)
P = paper(*LANDS[0], 31); P = mix(P, paper(*LANDS[1], 41), g); P = mix(P, paper(*LANDS[2], 51), ash)
for b in (pas + .01, .735):      # where one land's wash dries against the next, a darker rim, and a few dry strokes of it over the border
    P = mix(P, INK, np.exp(-np.abs(u - b) / .0011) * .45 * (bristle > .36)); P = mix(P, INK, ss(.0, .012, u - b) * (1 - ss(.012, .034, u - b)) * crisp(bristle, .60, .02) * .28)
P *= (.97 + .06 * grain)[..., None]
# --- ink on the ground, drawn at full size on a sheet of its own: bluffs with their hatching, fields, tufts, cracks ---
pen = Image.new('L', (W, H), 0); D = ImageDraw.Draw(pen); wash = Image.new('L', (W, H), 0); DW = ImageDraw.Draw(wash)
def stroke(pts, w, a=255, d=None):      # a brush: thin where it starts and ends
    d = d or D; n = len(pts); t = np.asarray(pts, np.float32) * K; w *= K
    dx = np.gradient(t, axis=0); dx /= np.maximum(np.linalg.norm(dx, axis=1, keepdims=True), 1e-3); o = np.stack([-dx[:, 1], dx[:, 0]], 1)
    k = np.linspace(0, 1, n); hw = (w / 2 * (.12 + .88 * np.minimum(k / .3, (1 - k) / .7).clip(0, 1) ** .55))[:, None]
    d.polygon([tuple(q) for q in np.concatenate([t + o * hw, (t - o * hw)[::-1]])], fill=int(a))
at = lambda a, x, y: a[int(np.clip(y * K, 0, H - 1)), int(np.clip(x * K, 0, W - 1))]
def on(x, y, by=14): return at(dist, x, y) < -by
hill_ = noise(W, H, 210, 77, 3)
PLOTS = ((300, 330, 3, 2, -.10, 0), (770, 845, 4, 2, .08, 0), (205, 770, 2, 2, .15, 0), (1470, 815, 3, 2, -.12, 1), (1745, 330, 4, 2, .07, 1))     # ploughed fields: where, how many, turned, whose land
RANGES = ((PASS - 175, PASS + 75), (W1 - 470, W1 - 70))      # no ink where mountains come
free = lambda x, y, by=14: on(x, y, by) and not any(a < x < b and abs(y - CY) > 110 for a, b in RANGES)
for i in range(46):      # bluffs: the ground drops here, a pressed line with strokes falling from it and a wash of shade under them
    x, y = rng.uniform(150, W1 - 180), rng.uniform(235, 950); ln = rng.uniform(70, 170); a0 = rng.uniform(-.22, .22); c = rng.uniform(-.0011, .0011); pts = []
    for s_ in np.linspace(0, ln, 26): pts.append((x, y)); x += np.cos(a0) * ln / 25; y += np.sin(a0) * ln / 25 + rng.normal(0, .35); a0 += c * ln / 25 * 4
    if not all(free(*q, 26) for q in pts[::5]) or any(abs(pts[13][0] - f[0]) < f[2] * 29 + ln / 2 + 14 and abs(pts[13][1] - f[1]) < f[3] * 20 + 34 for f in PLOTS): continue
    lit = np.linspace(0, 1, 26); h_ = 15 * np.sin(lit * np.pi) ** .6
    DW.polygon([(q[0] * K, q[1] * K) for q in pts] + [(q[0] * K, (q[1] + 1.25 * b) * K) for q, b in zip(pts[::-1], h_[::-1])], fill=70)
    stroke(pts, 4.2)
    for q, b in zip(pts[2:-2], h_[2:-2]):
        if rng.random() < .8: stroke([(q[0] + rng.normal(0, 1), q[1] + b * z * rng.uniform(.6, 1.05)) for z in (0, .5, 1)], 1.9, 230)
TILL = {0: ('#dcc766', '#8fae4a', '#b9c95f', '#c19a55'), 1: ('#f3cf73', '#c9803a', '#e6b04f', '#b98a3c')}; FIELDS = np.zeros((H, W), np.uint8); FI = Image.new('RGB', (W, H)); FM = Image.new('L', (W, H), 0); DF, DM = ImageDraw.Draw(FI), ImageDraw.Draw(FM)
for fx, fy, nx, ny, turn, l in PLOTS:      # ploughed fields, hedge to hedge
    ca, sa = np.cos(turn), np.sin(turn); pw, ph = 58, 40
    for i in range(nx):
        for j in range(ny):
            if rng.random() < .12: continue
            q = lambda a, b: ((fx + (i - nx / 2 + a) * pw * ca - (j - ny / 2 + b) * ph * sa + (j - ny / 2 + b) * 14) * K, (fy + (i - nx / 2 + a) * pw * sa + (j - ny / 2 + b) * ph * ca) * K)
            box = [q(.03, .04), q(.97, .04), q(.97, .96), q(.03, .96)]; c = TILL[l][int(rng.integers(0, 4))]; DF.polygon(box, fill=c); DM.polygon(box, fill=255)
            across = rng.random() < .5
            for k in range(1, 9): z = k / 9; a_, b_ = (q(.07, z), q(.93, z)) if across else (q(z, .08), q(z, .92)); stroke([(a_[0] / K, a_[1] / K), ((a_[0] + b_[0]) / 2 / K, (a_[1] + b_[1]) / 2 / K), (b_[0] / K, b_[1] / K)], 1.5, 120)
            for e in range(4): a_, b_ = box[e], box[(e + 1) % 4]; stroke([(a_[0] / K + (b_[0] - a_[0]) / K * z, a_[1] / K + (b_[1] - a_[1]) / K * z + rng.normal(0, .5)) for z in np.linspace(-.02, 1.02, 8)], 2.6, 235)
for i in range(900):      # tufts of grass, leaves, chips of slag
    x, y = rng.uniform(80, W1 - 90), rng.uniform(200, 985)
    if not free(x, y) or at(hill_, x, y) < .47: continue
    n = 3 if at(ash, x, y) < .5 else 2
    for k in range(n): lean = (k - (n - 1) / 2) * 3.2; stroke([(x + lean * .4, y), (x + lean * .8, y - 4), (x + lean * 1.5, y - 7.5 * rng.uniform(.7, 1.1))] if n == 3 else [(x + k * 7, y + k * 2), (x + 5 + k * 7, y - 1.5), (x + 11 + k * 5, y + 1)], 1.9, 165)
fm = np.asarray(FM, np.float32) / 255; P = mix(P, np.asarray(FI, np.float32) / 255 * (.965 + .07 * grain)[..., None], fm)
P = mix(P, INK, np.asarray(wash, np.float32) / 255 * .9)
# --- the burnt land's cracks, still glowing ---
cp = rng.uniform((1940, 190), (2660, 990), (150, 2)); from scipy.spatial import cKDTree
x0 = 1900 * K; sub = (slice(None, None, 2), slice(x0, None, 2)); qx = xx[sub] + (noise(W, H, 46, 131, 3)[sub] - .5) * 46; qy = yy[sub] + (noise(W, H, 46, 132, 3)[sub] - .5) * 46
d2 = cKDTree(cp).query(np.stack([qx, qy], -1), k=2)[0]; edge_ = np.zeros((H, W), np.float32) + 99; gap = (d2[..., 1] - d2[..., 0]).astype(np.float32)
edge_[:, x0:] = np.asarray(Image.fromarray(gap).resize((W - x0, H), Image.BICUBIC)); hot = noise(W, H, 150, 133, 3)
w_ = np.clip((hot - .53) * 30, 0, 3.4) * ss(-12, -40, dist) * crisp(u, .752, .01); P = mix(P, INK, crisp(w_ + 2.2 * (w_ > .05) - edge_, 0, .5) * .85); P = mix(P, hexc('#d8481c'), crisp(w_ - edge_, 0, .5)); P = mix(P, hexc('#ffb13c'), crisp(w_ * .42 - edge_, 0, .4) * (w_ > 1.4))
P = mix(P, INK, np.asarray(pen, np.float32) / 255 * .82)
# --- the cliff and the sea: pale over the sand, deeper in flat steps, foam where it breaks ---
rock = mix(mix(np.broadcast_to(hexc('#b9ad8c'), P.shape), hexc('#c79c6a'), g), hexc('#5b4d5a'), ash); rock = mix(rock, INK, crisp(noise(W, H, 6, 95, 3, (.45, 8)), .52, .03) * .75); rock = mix(rock, INK, ss(2, 15, np.where(cliff, dist, 0)) * .35)
P = mix(P, rock, cliff.astype(np.float32))
sea = np.where(land | cliff, 0., 1.).astype(np.float32); sea = ndi.gaussian_filter(sea, .7); wob = (noise(W, H, 70, 62, 3) - .5) * 30
S = np.broadcast_to(hexc('#9fd0c4'), (H, W, 3)).copy()
for d0, c in ((13, '#6db3b4'), (30, '#4c94a3'), (54, '#3a7c92')): S = mix(S, hexc(c), crisp(off + wob * min(1, d0 / 30), d0, .8))
sw = noise(W, H, 26, 64, 3, (5, .55)); S = mix(S, hexc('#2f6b82'), crisp(sw, .60, .012) * crisp(off, 26, 5) * .75); S = mix(S, hexc('#8cc6c4'), crisp(1 - sw, .635, .012) * crisp(off, 20, 5) * .6)
S = mix(S, hexc('#f4efd8'), np.clip(2.3 - np.abs(off - 6.5 - wob * .12), 0, 1) * crisp(noise(W, H, 50, 80, 2, (2, 1)), .42, .05)); S = mix(S, hexc('#f4efd8'), np.clip(1.5 - np.abs(off - 16 - wob * .3), 0, 1) * crisp(noise(W, H, 50, 81, 2, (2, 1)), .52, .05) * .8)
P = mix(P, S, sea)
# the shore: a brush pressed hard and let go, along the land and under its cliff
pr = noise(W, H, 90, 91, 2); P = mix(P, INK, np.clip(1.5 + 2.6 * ss(.35, .72, pr) - np.abs(dist - .5), 0, 1)); both = (ndi.distance_transform_edt(land | cliff).astype(np.float32) / K) - off
P = mix(P, INK, np.clip(1.6 + 2.0 * pr - np.abs(both), 0, 1)); P = mix(P, INK, (np.clip(1.1 - np.abs(dist + 7 + 5 * pr), 0, 1)) * crisp(noise(W, H, 60, 92, 2), .50, .05) * .6)
# --- what stands on the sheet whatever the run: the mountains, the battlefield's peaks. A range that shuts the land in two with one pass at the middle, dark ones
# with a burning mountain among them round the last boss, and what sails the bays ---
PK = [foot(trim(load('peak%d' % i)), .12) for i in range(7)]; AK = []
def dark(a, keep=False):
    L = a[..., :3] @ np.array([.3, .59, .11], np.float32); q = a.copy(); q[..., :3] = mix(np.broadcast_to(INK, a[..., :3].shape), hexc('#8a7689'), np.clip(L * 1.25, 0, 1))
    if keep: sat = a[..., 0] - a[..., 2]; q[..., :3] = mix(q[..., :3], a[..., :3], ss(.16, .30, sat))
    return q
for i in range(5): AK.append(dark(foot(trim(load('ash%d' % i)), .12)))
VOL = dark(foot(trim(load('volcano')), .08), True)
items = []
def ridge(x0, x1, ys, n, kind, big):
    for i in range(n): items.append((ys[0] + (ys[1] - ys[0]) * rng.random(), x0 + (x1 - x0) * rng.random(), kind[int(rng.integers(0, 99)) % len(kind)], big * (.72 + .62 * rng.random())))
ridge(PASS - 150, PASS + 45, (262, CY - 150), 19, PK, 130); ridge(PASS - 150, PASS + 45, (CY + 230, 965), 16, PK, 130)
ridge(W1 - 440, W1 - 120, (275, CY - 185), 15, AK, 104); ridge(W1 - 440, W1 - 120, (CY + 250, 960), 18, AK, 112); items.append((CY - 128, W1 - 262, VOL, 262))
for h_, x, y, n in ((40, 150, 262, 0), (56, 205, 246, 3), (44, 2000, 262, 2)): items.append((y, x, PK[n], h_ * 2))
items = [q for q in sorted(items, key=lambda q: q[0]) if at(dist, q[1], q[0]) < -24]
shade = np.zeros((H, W), np.float32); block = np.zeros((H, W), bool)
for y, x, a, h in items:      # their shadows lie to the right, flat on the ground
    m = resize(a, int(h * K)); w = m.shape[1]; s_ = resize(m, size=(int(w * .95), int(h * K * .34)))[::-1]
    yy0, xx0 = int(y * K - h * K * .06), int(x * K - w * .22); Y1, X1 = min(H, yy0 + s_.shape[0]), min(W, xx0 + s_.shape[1]); shade[yy0:Y1, xx0:X1] = np.maximum(shade[yy0:Y1, xx0:X1], s_[:Y1 - yy0, :X1 - xx0, 3])
    block[int((y - h * .8) * K):int((y + 10) * K), int((x - h * .5) * K):int((x + h * .5) * K)] = True
P = mix(P, INK, crisp(shade, .5, .1) * .42 * (dist < 0))
SM = Image.new('L', (W, H), 0); DS = ImageDraw.Draw(SM); vx, vy = W1 - 262, CY - 128 - 262
for dx, dy, r in ((0, 6, 15), (-12, -8, 20), (-34, -20, 25), (-66, -30, 29), (-104, -34, 25), (-140, -33, 18), (-168, -30, 11)): DS.ellipse([(vx + dx - r) * K, (vy + dy - r * .8) * K, (vx + dx + r) * K, (vy + dy + r * .8) * K], fill=255)
sm = np.asarray(SM, np.float32) / 255; ins = ndi.distance_transform_edt(sm > .5).astype(np.float32) / K
P = mix(P, hexc('#6a5866'), sm); P = mix(P, hexc('#8f7a84'), crisp(np.roll(sm, (-7 * K, -5 * K), (0, 1)) * sm, .5, .2)); P = mix(P, INK, np.clip(3.2 - ins, 0, 1) * (sm > .5))
for y, x, a, h in items: put(P, resize(a, int(h * K)), x * K, y * K)
def afloat(n, x, y, h, flip=False):      # its foot in a ring of foam
    a = trim(load(n)); a = a[:, ::-1] if flip else a; m = resize(a, int(h * K)); w = m.shape[1] / K; e = np.hypot((xx - x) / (w * .56), (yy - y + 3) / 8.5)
    P[:] = mix(P, hexc('#2b6379'), crisp(1 - e, 0, .08) * .9); P[:] = mix(P, hexc('#f4efd8'), np.clip(1 - np.abs(e - 1) / .13, 0, 1) * crisp(noise(W, H, 24, int(x), 2), .40, .06)); put(P, foot(m, .05), x * K, y * K)
for q in SEA: afloat(*q)
# --- a compass in the south sea, and the sheet's scale round its edge ---
R = Image.new('RGBA', (W, H), (0, 0, 0, 0)); DR = ImageDraw.Draw(R); ox, oy, rad = COMPASS
for r, c in ((1.0, '#17151d'), (.93, '#efe0b4'), (.72, '#17151d'), (.68, '#efe0b4')): DR.ellipse([(ox - rad * r) * K, (oy - rad * r) * K, (ox + rad * r) * K, (oy + rad * r) * K], fill=c)
for k in list(range(1, 8, 2)) + [0, 2, 4, 6]:
    a = k * np.pi / 4 - np.pi / 2; ln = rad * (1.22 if k % 2 == 0 else .74); tip = (ox + np.cos(a) * ln, oy + np.sin(a) * ln)
    for sd, c in ((1, '#17151d'), (-1, '#c8402f' if k == 0 else '#f6ecce')):
        b = a + sd * np.pi / 4; side = (ox + np.cos(b) * rad * .2, oy + np.sin(b) * rad * .2); DR.polygon([(p_[0] * K, p_[1] * K) for p_ in ((ox, oy), tip, side)], fill=c); DR.line([(p_[0] * K, p_[1] * K) for p_ in (tip, side, (ox, oy), tip)], fill='#17151d', width=3)
ra = np.asarray(R, np.float32) / 255; P = mix(P, ra[..., :3], ra[..., 3])
in_ = np.minimum(np.minimum(xx - 30, W1 - 30 - xx), np.minimum(yy - 121, H1 - 29 - yy)); band = (in_ > 0) & (in_ < 7); tick = np.where(np.minimum(yy - 121, H1 - 29 - yy) < np.minimum(xx - 30, W1 - 30 - xx), xx, yy) % 76 < 38
P = mix(P, np.where(tick[..., None], INK, hexc('#efe0b4')), band * .92); P = mix(P, INK, np.clip(1.4 - np.minimum(np.abs(in_), np.abs(in_ - 7)), 0, 1) * .95)
# --- the sheet's worn edge on a dark table ---
edge = np.minimum(np.minimum(xx - 14, W1 - 14 - xx), np.minimum(yy - 102, H1 - 12 - yy)) + (noise(W, H, 50, 70, 5) - .5) * 22
out_ = in_ < -1; P = np.where(out_[..., None], mix(np.broadcast_to(hexc('#dcc795'), P.shape), hexc('#c5a873'), crisp(noise(W, H, 90, 71, 3), .5)), P)
sheet = ss(-1, 1.5, edge); P = mix(P, INK, np.exp(-np.maximum(edge, 0) / 3.) * .6); P = mix(P, hexc('#5a3f26'), np.exp(-np.maximum(edge, 0) / 14.) * .35)
SH = np.roll(ndi.gaussian_filter(sheet, 10 * K), 6 * K, 0); A = sheet + (1 - sheet) * SH * .6; P = P * (sheet / np.maximum(A, 1e-4))[..., None]
small = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((W * 3 // 4, H * 3 // 4), Image.LANCZOS))
save('sheet.webp', np.dstack([small(P[..., i]) for i in range(3)]), small(A), 90)
block = ndi.binary_closing(block[::8, ::8], iterations=9).repeat(8, 0).repeat(8, 1); may = np.where((dist < -20) & ~block, 255, 0); may[(ndi.binary_dilation(fm[::4, ::4] > .5, iterations=3).repeat(4, 0).repeat(4, 1)) & (may > 0)] = 128
Image.fromarray(may[8::16, 8::16].astype(np.uint8)).save(OUT + 'where.png', optimize=True)
# --- the small pieces, at the heights they have on the map times two, each with its shadow ---
def shaded(a, long=.9, flat=.30):      # a flat shadow to its right; the foot stays in the picture's middle
    h, w = a.shape[:2]; n = int(h * flat * .62); pad = int(w * .30) + 6; c = np.zeros((h + 6, w + 2 * pad, 4), np.float32); s_ = resize(a, size=(int(w * long), max(2, int(h * flat))))[::-1][:, :, 3]
    sh = np.zeros(c.shape[:2], np.float32); X = pad + int(w * .24); Y = h - int(h * .055); b = s_[:min(s_.shape[0], c.shape[0] - Y)]; sh[Y:Y + b.shape[0], X:X + b.shape[1]] = b
    c[..., :3] = INK; c[..., 3] = crisp(sh, .5, .2) * .40; q = a[..., 3:]; z = c[:h, pad:pad + w]; oa = q + z[..., 3:] * (1 - q)
    z[..., :3] = (a[..., :3] * q + z[..., :3] * z[..., 3:] * (1 - q)) / np.maximum(oa, 1e-4); z[..., 3:] = oa; return c
def out(n, s): save(n + '.png', s[..., :3], s[..., 3])
def lift(a, k, tint=None, t=.5):      # leaves lighter than on the battlefield: the map is small, and its stops and roads have to stand out
    b = a.copy(); L = b[..., :3].max(-1); leaf = ss(.13, .30, L); c = np.clip(b[..., :3] ** .82 * k, 0, 1)
    if tint is not None: c = mix(c, np.clip(L[..., None] ** .82 * k * hexc(tint) * 1.25, 0, 1), np.full(L.shape, t, np.float32))
    b[..., :3] = mix(b[..., :3], c, leaf); return b
for n, h, k, t in (('pine0', 108, 1.45, '#5f9a5c'), ('oak0', 98, 1.5, '#79ad4e'), ('oak1', 102, 1.5, '#6aa35a'), ('autumn0', 98, 1.35, '#f08a2a'), ('autumn1', 102, 1.35, '#f2b53a'), ('autumn2', 106, 1.35, '#dd4f2a')): out(n, lift(resize(trim(load(n)), h), k, t, .85))
for n, h in (('dead0', 100), ('dead1', 100), ('rocks0', 58), ('rocks1', 54)): out(n, resize(trim(load(n)), h))
for n, t in (('hill', '#7fa25e'), ('dune', '#e0a860'), ('crag', '#8a7689')):
    for i, h in enumerate((106, 94)): out('%s%d' % (n, i), foot(lift(resize(trim(load('%s%d' % (n, i))), h), 1.15, t, .8), .14))
def bright(a):      # its lit sides and its colours a little lighter, its ink as black as before
    b = a.copy(); L = b[..., :3].max(-1); b[..., :3] = mix(b[..., :3], np.clip(b[..., :3] ** .72 * 1.06, 0, 1), ss(.12, .26, L)); return b
for n, h in SITES.items(): out(n, shaded(bright(resize(trim(load(n)), h * 2))))
b = resize(trim(load('banner'), 2), 204); out('banner', b)
