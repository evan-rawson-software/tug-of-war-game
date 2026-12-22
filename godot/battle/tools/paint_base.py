#!/usr/bin/env python3
"""Paints the ground of the build area (godot/battle_ui/base_ground.gd): original art, made stroke by stroke with
paint_floor.py's brush (numpy and Pillow, no network), so it matches the lane's floor.

Writes godot/battle_ui/textures/base/<look>_open.png and <look>_wild.png: the whole board once, 8 x 8 tiles (the 7 x 7
tiles and half a tile of rim all round), so no tile repeats. "open" is every tile ready to build on, its grid painted
in; "wild" every tile not opened yet. Alpha: the paint's height; the shader (base_ground.gdshader) lets the higher paint
win where an open tile meets a wild one, so the border between them is ragged. One tile is 2 painting units.

Run: python3 -I godot/battle/tools/paint_base.py [court|yard|terrace ...]
"""
import math, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paint_floor as pf
from paint_floor import Sheet, hexc, noise, sstep, dress, LIGHT, INK

OUT = os.path.join(HERE, '..', '..', 'battle_ui', 'textures', 'base')
N, U, P = 7, 16, 96            # tiles, painting units across, pixels to a unit
W = U * P
pf.PPU = P
T0 = 1.0                       # where tile 0 starts


def save(sh, name):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name + '.png')
    img = np.dstack([np.clip(sh.rgb, 0, 1), np.clip(sh.a, 0, 1)])
    Image.fromarray((img * 255 + 0.5).astype(np.uint8), 'RGBA').save(p, optimize=True)
    print('painted', name, W, 'px', os.path.getsize(p) // 1024, 'KB', flush=True)


def tile_at():
    """for every pixel: its place in its tile (0..1 each way) and how far it is from the grid line (units)"""
    yy, xx = np.mgrid[0:W, 0:W]
    X, Y = (xx + 0.5) / P, (yy + 0.5) / P
    fx, fy = ((X - T0) / 2) % 1, ((Y - T0) / 2) % 1
    d = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) * 2
    return X, Y, fx, fy, d


def bend(rs, x, y, a, L, k=0.35, n=6):
    b = (rs.random() - 0.5) * k * L
    p0 = np.array([x, y]); p1 = p0 + [math.cos(a) * L / 2 - math.sin(a) * b, math.sin(a) * L / 2 + math.cos(a) * b]
    p2 = p0 + [math.cos(a) * L, math.sin(a) * L]
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2


def earth(rs, sh, base, pal, amount=1.0, flat=0.35):
    big = noise(rs, W, W, 300, 2)
    sh.rgb[:] = hexc(base); sh.rgb *= (0.86 + 0.28 * big)[..., None]
    pal = [hexc(c) for c in pal]
    for cnt, ln, wd, al in ((260, 2.2, 0.50, 0.40), (420, 1.2, 0.26, 0.42), (520, 0.6, 0.12, 0.45)):
        for _ in range(int(cnt * amount)):
            x, y = rs.random(2) * U
            a = (rs.random() - 0.5) * 0.9 + (math.pi if rs.random() < 0.5 else 0)
            lo = big[int(y * P) % W, int(x * P) % W]
            sh.stroke(bend(rs, x, y, a, ln * (0.5 + rs.random())), wd * (0.6 + rs.random() * 0.8), pal[rs.integers(len(pal))] * (0.86 + 0.28 * lo), al * (0.5 + rs.random() * 0.5), rs)
    sh.a = flat * (0.7 + 0.6 * noise(rs, W, W, 50, 3))


def clump(rs, sh, x, y, k, pal, hgt=0.9, n=None):
    """a clump of grass blades, the outer ones under the upright ones"""
    bl = []
    for b in range(n or rs.integers(7, 13)):
        a = -math.pi / 2 + (rs.random() - 0.5) * 3.3; lean = abs(a + math.pi / 2)
        bl.append((lean, a, k * (0.24 + rs.random() * 0.22) * (1 - 0.2 * lean)))
    sh.stroke([(x - 0.16 * k, y + 0.03), (x + 0.18 * k, y + 0.05)], 0.16 * k, INK, 0.30)
    for lean, a, L in sorted(bl, reverse=True):
        bx, by = x + (rs.random() - 0.5) * 0.24 * k, y + (rs.random() - 0.5) * 0.08 * k
        t = np.linspace(0, 1, 5)
        q = np.stack([bx + math.cos(a) * L * t, by + math.sin(a) * L * t + 0.07 * L * t * t * (1 + lean)], 1)
        c = pal[rs.integers(len(pal))]; w = 0.085 * k
        for wd, col, al, h in ((w * 1.6, c * 0.42, 1.0, hgt), (w, c, 1.0, hgt), (w * 0.45, c * 1.28, 0.7, None)):
            blade(sh, q if wd != w * 0.45 else q[1:] - 0.004, wd, col, al, h)


def blade(sh, pts, wd, col, al, hgt):
    p = pts * sh.p; x0, y0 = np.floor(p.min(0) - 8).astype(int); x1, y1 = np.ceil(p.max(0) + 8).astype(int)
    yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5; cov = np.zeros(xx.shape)
    for j in range(len(p) - 1):
        v = p[j + 1] - p[j]; t = np.clip(((xx - p[j, 0]) * v[0] + (yy - p[j, 1]) * v[1]) / max(1e-9, v @ v), 0, 1)
        d = np.hypot(xx - p[j, 0] - v[0] * t, yy - p[j, 1] - v[1] * t)
        cov = np.maximum(cov, np.clip(wd * sh.p / 2 * np.clip(1 - (j + t) / (len(p) - 0.9), 0, 1) ** 0.7 - d + 0.5, 0, 1))
    sh.dab(x0, y0, cov * al, col, hgt)


def rects(rs, boxes, wob=0.05, rnd=0.12):
    """who / distance arrays (paint_floor's dress) for a list of rounded boxes (x0, y0, x1, y1) in units"""
    who = np.zeros((W, W), int); d = np.full((W, W), -1.0)
    n1, n2 = (noise(rs, W, W, 46, 2) - 0.5) * 2 * wob, (noise(rs, W, W, 46, 2) - 0.5) * 2 * wob
    for i, (x0, y0, x1, y1) in enumerate(boxes):
        a, b = max(0, int((y0 - 0.2) * P)), min(W, int((y1 + 0.2) * P)); c, e = max(0, int((x0 - 0.2) * P)), min(W, int((x1 + 0.2) * P))
        if b <= a or e <= c: continue
        yy, xx = np.mgrid[a:b, c:e] + 0.5
        X, Y = xx / P + n1[a:b, c:e], yy / P + n2[a:b, c:e]
        qx = np.abs(X - (x0 + x1) / 2) - (x1 - x0) / 2 + rnd; qy = np.abs(Y - (y0 + y1) / 2) - (y1 - y0) / 2 + rnd
        s = -(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rnd)
        cur = d[a:b, c:e]; m = s > cur
        cur[m] = s[m]; who[a:b, c:e][m] = i
    return who, np.maximum(d, 0)


def tiles():
    for j in range(N):
        for i in range(N): yield i, j, T0 + i * 2, T0 + j * 2


def grid_pts(rs, step, spread):
    """points scattered along the grid lines"""
    for k in range(N + 1):
        for ax in (0, 1):
            t = T0
            while t < T0 + 2 * N:
                t += step * (0.4 + rs.random() * 1.2)
                q = [t, T0 + 2 * k + (rs.random() - 0.5) * spread]
                yield (q[0], q[1]) if ax == 0 else (q[1], q[0])


GRASS = [hexc(c) for c in ('#3f6a1f', '#4f7f27', '#639432', '#7aa83f')]
GREYS = [hexc(c) for c in ('#98897a', '#857a70', '#a3937c', '#7a6d62')]


# ---------- Mason's Court: dressed slabs with moss in the joints; wild: broken ground under weeds ----------
def court():
    rs = np.random.default_rng(611)
    sh = Sheet(W, W, P)
    boxes = []
    lay = [[(0, 0, 1, 1)], [(0, 0, .56, 1), (.56, 0, 1, 1)], [(0, 0, 1, .5), (0, .5, 1, 1)], [(0, 0, .6, .55), (.6, 0, 1, .55), (0, .55, .42, 1), (.42, .55, 1, 1)],
           [(0, 0, .5, 1), (.5, 0, 1, .52), (.5, .52, 1, 1)], [(0, 0, 1, .42), (0, .42, .5, 1), (.5, .42, 1, 1)]]
    last = -1
    g = 0.055
    for i, j, x, y in tiles():
        k = rs.integers(len(lay))
        while k == last: k = rs.integers(len(lay))
        last = k
        fx, fy = rs.random() < 0.5, rs.random() < 0.5
        for a, b, c, e in lay[k]:
            if fx: a, c = 1 - c, 1 - a
            if fy: b, e = 1 - e, 1 - b
            s = 2 - 2 * g
            boxes.append((x + g + a * s, y + g + b * s, x + g + c * s, y + g + e * s))
    # the rim round the tiles: a course of long kerb stones
    for side in range(4):
        t = 0.0
        while t < U:
            L = 1.0 + rs.random() * 1.1
            b = [(t, 0.05, t + L, 0.93), (t, 15.07, t + L, 15.95), (0.05, t, 0.93, t + L), (15.07, t, 15.95, t + L)][side]
            boxes.append(b); t += L
    who, d = rects(rs, boxes, 0.035, 0.13)
    dress(rs, sh, who, d, len(boxes), 0.022, ['#a39b8c', '#aea38f', '#968f86', '#a0937e', '#a9a298'], 0.07, 0.20)
    X, Y, fx, fy, dg = tile_at()
    # the grid line itself: a deep joint, dark and mossy, wider than the joints inside a tile
    n = noise(rs, W, W, 26, 3)
    j = sstep(0.105, 0.05, dg + (n - 0.5) * 0.05)[..., None]
    moss = hexc('#4c5f2c') * (0.62 + 0.75 * n)[..., None]
    sh.rgb = sh.rgb * (1 - j) + moss * j
    # moss creeping out of the joints over the stones
    for x, y in grid_pts(rs, 0.55, 0.10):
        r = 0.05 + rs.random() * 0.13
        x0, y0, dd, dx, dy = sh.blob(x, y, r * 1.5, r, rs.random() * 3, rs, 0.3)
        sh.dab(x0 + 1, y0 + 3, sstep(-0.01, 0.03, dd) * 0.35, INK)
        c = GRASS[rs.integers(3)] * (0.8 + 0.25 * rs.random())
        sh.dab(x0, y0, sstep(-0.012, 0.012, dd) * 0.92, c)
        sh.dab(x0, y0, sstep(0.0, 0.02, dd - r * 0.35 + 0.02 * dx / r) * 0.35, c * 1.35)
    for x, y in grid_pts(rs, 1.7, 0.05): clump(rs, sh, x, y, 0.42 + rs.random() * 0.25, GRASS, None)
    sh.a = np.clip(sh.a, 0.15, 1)
    save(sh, 'court_open')

    sh = Sheet(W, W, P)
    earth(rs, sh, '#5d5040', ['#4b4034', '#564a3b', '#665844', '#6f614b', '#4f4a3a', '#59603a'])
    rubble(rs, sh, 330, 1.0)
    weeds(rs, sh, 300, 0.8)
    save(sh, 'court_wild')


def rubble(rs, sh, cnt, k):
    for _ in range(cnt):
        x, y = rs.random(2) * U; s = (0.05 + rs.random() ** 2 * 0.24) * k
        sh.pebble(x, y, s * (1 + rs.random() * 0.6), s, rs.random() * 3, GREYS[rs.integers(4)] * (0.72 + rs.random() * 0.25), rs, 0.7)


def weeds(rs, sh, cnt, k, pal=GRASS, hgt=0.95):
    for x, y in sorted(((rs.random() * U, rs.random() * U) for _ in range(cnt)), key=lambda p: p[1]):
        clump(rs, sh, x, y, k * (0.7 + rs.random() * 0.7), pal, hgt)


# ---------- Palisade Yard: raked earth between half-sunk timbers; wild: grass nobody has cleared ----------
def yard():
    rs = np.random.default_rng(733)
    sh = Sheet(W, W, P)
    earth(rs, sh, '#a5845c', ['#8f7050', '#9b7a55', '#b39168', '#bd9c71', '#a58765', '#96785a'], 1.0, 0.3)
    X, Y, fx, fy, dg = tile_at()
    # each tile a trodden pad: paler in the middle, damp and dark along the timbers
    n = noise(rs, W, W, 70, 3)
    v = 0.80 + 0.30 * sstep(0.02, 0.55, dg + (n - 0.5) * 0.35)
    tone = rs.random((N + 2, N + 2)) * 0.10 - 0.05
    ti, tj = np.clip(((X - T0) / 2).astype(int) + 1, 0, N + 1), np.clip(((Y - T0) / 2).astype(int) + 1, 0, N + 1)
    sh.rgb *= (v + tone[tj, ti])[..., None]
    dk, pale = hexc('#6d5038'), hexc('#d2b283')
    for i, j, x, y in tiles():      # rake marks, straw, a print or two, a pebble
        a = rs.choice([0.0, math.pi / 2]) + (rs.random() - 0.5) * 0.5
        cx, cy = x + 1 + (rs.random() - 0.5) * 0.4, y + 1 + (rs.random() - 0.5) * 0.4
        for k in range(rs.integers(4, 8)):
            o = (k - 3) * 0.13
            q = bend(rs, cx - math.sin(a) * o - math.cos(a) * 0.5, cy + math.cos(a) * o - math.sin(a) * 0.5, a, 0.9 + rs.random() * 0.3, 0.18)
            sh.stroke(q + [0.008, 0.022], 0.035, pale, 0.30); sh.stroke(q, 0.035, dk, 0.32)
        for k in range(rs.integers(3, 9)):
            sx, sy = x + 0.2 + rs.random() * 1.6, y + 0.2 + rs.random() * 1.6
            q = bend(rs, sx, sy, rs.random() * 6.3, 0.14 + rs.random() * 0.16, 0.5, 4)
            sh.stroke(q + [0.01, 0.02], 0.03, INK, 0.35); sh.stroke(q, 0.028, hexc('#e2c46f') * (0.85 + rs.random() * 0.2), 0.95)
        for k in range(rs.integers(0, 4)):
            s = 0.03 + rs.random() * 0.06
            sh.pebble(x + 0.25 + rs.random() * 1.5, y + 0.25 + rs.random() * 1.5, s * 1.3, s, rs.random() * 3, GREYS[rs.integers(4)], rs, 0.4)
    # the timbers on the grid lines
    wood = [hexc(c) for c in ('#7d5a3c', '#8a6746', '#6d4d33', '#957353')]
    hw = 0.105
    for ax in (1, 0):
        for k in range(N + 1):
            t = 0.0 if ax == 0 else 0.3
            while t < U:
                L = min((2.0 if rs.random() < 0.6 else 4.0) - 0.05, U - t)
                c0 = T0 + 2 * k + (rs.random() - 0.5) * 0.04; sl = (rs.random() - 0.5) * 0.015
                c = wood[rs.integers(4)] * (0.9 + rs.random() * 0.2)
                def ln(o, a=0.03, b=None):
                    b = L - 0.03 if b is None else b
                    q = np.array([[t + a, c0 + o + sl * a], [t + (a + b) / 2, c0 + o + (rs.random() - 0.5) * 0.012], [t + b, c0 + o + sl * b]])
                    return q if ax == 0 else q[:, ::-1]
                sh.stroke(ln(0.05), hw * 2 + 0.10, INK, 0.45, taper=False)
                sh.stroke(ln(0.0), hw * 2 + 0.035, INK * 0.8, 1.0, taper=False)
                sh.stroke(ln(0.0, 0.05, L - 0.05), hw * 2, c, 1.0, taper=False)
                sh.stroke(ln(-hw * 0.62, 0.05, L - 0.05), hw * 0.55, c * 1.32, 0.75, rs, taper=False)
                sh.stroke(ln(hw * 0.66, 0.05, L - 0.05), hw * 0.5, c * 0.62, 0.7, rs, taper=False)
                for g in range(int(3 * L)):
                    a = 0.08 + rs.random() * (L - 0.5); sh.stroke(ln((rs.random() - 0.5) * hw * 1.3, a, min(L - 0.06, a + 0.2 + rs.random() * 0.5)), 0.018, INK, 0.5)
                for e in (0.12, L - 0.12):
                    q = ln(0, e - 0.005, e + 0.005)[1]
                    sh.stroke([q - 0.012, q + 0.012], 0.065, INK, 0.9); sh.stroke([q - 0.016, q], 0.03, hexc('#b9b3a6'), 0.9)
                t += L + 0.05
    sh.a = np.clip(0.35 + 0.35 * n, 0, 1)
    save(sh, 'yard_open')

    sh = Sheet(W, W, P)
    earth(rs, sh, '#4f5a2b', ['#434d25', '#55602c', '#5f6c31', '#4a4a2a', '#66743a'])
    pal = [hexc(c) for c in ('#48702a', '#587f2e', '#6c9438', '#7ea344')]
    weeds(rs, sh, 1150, 0.95, pal)
    rubble(rs, sh, 26, 0.9)
    for _ in range(70): flower(rs, sh, *(rs.random(2) * U))
    save(sh, 'yard_wild')


def flower(rs, sh, x, y, k=1.0):
    c = hexc(['#f3dd6f', '#f6f1e4', '#e58fb1', '#b9c8f2'][rs.integers(4)]); r = 0.045 * k * (0.8 + rs.random() * 0.5)
    sh.stroke([(x, y + 0.05), (x + 0.01, y + 0.06)], r * 3.0, INK, 0.35)
    for a in np.arange(5) / 5 * 2 * math.pi + rs.random():
        q = (x + math.cos(a) * r, y + math.sin(a) * r); sh.stroke([q, (q[0] + 0.004, q[1])], r * 1.5, c, 1.0)
    sh.stroke([(x, y), (x + 0.004, y)], r * 1.1, hexc('#d98a2b'), 1.0)


# ---------- Green Terrace: mown turf in stone kerbs; wild: rocky soil and roots ----------
def terrace():
    rs = np.random.default_rng(859)
    sh = Sheet(W, W, P)
    big = noise(rs, W, W, 240, 2)
    X, Y, fx, fy, dg = tile_at()
    ti, tj = np.floor((X - T0) / 2).astype(int), np.floor((Y - T0) / 2).astype(int)
    lightT = ((ti + tj) % 2 == 0)
    sh.rgb[:] = hexc('#5f8a35'); sh.rgb *= (0.88 + 0.24 * big)[..., None]
    pal = [hexc(c) for c in ('#557f2f', '#648f38', '#739f41', '#82ad4b')]
    for _ in range(5200):       # short brush strokes of turf, combed one way in each tile
        x, y = rs.random(2) * U
        a = -math.pi / 2 + (rs.random() - 0.5) * 1.1; L = 0.16 + rs.random() * 0.22
        sh.stroke(bend(rs, x, y, a, L, 0.4, 4), 0.05 + rs.random() * 0.05, pal[rs.integers(4)] * (0.86 + 0.28 * big[int(y * P) % W, int(x * P) % W]), 0.55)
    sh.rgb *= np.where(lightT, 1.09, 0.93)[..., None] * (0.80 + 0.20 * sstep(0.05, 0.42, dg))[..., None]
    for i, j, x, y in tiles():
        for k in range(rs.integers(1, 4)): clump(rs, sh, x + 0.3 + rs.random() * 1.4, y + 0.4 + rs.random() * 1.3, 0.45 + rs.random() * 0.3, pal, None)
        if rs.random() < 0.45:
            fx0, fy0 = x + 0.4 + rs.random() * 1.2, y + 0.4 + rs.random() * 1.2
            for k in range(rs.integers(2, 5)): flower(rs, sh, fx0 + (rs.random() - 0.5) * 0.5, fy0 + (rs.random() - 0.5) * 0.4, 0.8)
    # the kerbs: a row of small set stones on each grid line
    boxes = []
    for k in range(N + 1):
        for ax in (0, 1):
            t = T0 - 0.1
            while t < T0 + 2 * N + 0.1:
                L = 0.30 + rs.random() * 0.34; c = T0 + 2 * k + (rs.random() - 0.5) * 0.02; w = 0.105 + rs.random() * 0.02
                boxes.append((t, c - w, t + L, c + w) if ax == 0 else (c - w, t, c + w, t + L)); t += L
    who, d = rects(rs, boxes, 0.02, 0.07)
    st = Sheet(W, W, P)
    dress(rs, st, who, d, len(boxes), 0.012, ['#b3a88f', '#c0b498', '#a39a88', '#aca08a'], 0.09, 0.0)
    on = sstep(0.004, 0.018, d)
    sha = sstep(0.0, 0.03, np.roll(np.roll(d, 5, 0), 2, 1)) * (1 - on)
    sh.rgb *= (1 - 0.55 * sha)[..., None]
    sh.rgb = sh.rgb * (1 - on[..., None]) + st.rgb * on[..., None]
    for x, y in grid_pts(rs, 0.9, 0.22): clump(rs, sh, x, y + 0.06, 0.32 + rs.random() * 0.2, pal, None, 6)
    sh.a = np.clip(0.45 + 0.3 * (noise(rs, W, W, 40, 3) - 0.5), 0, 1)
    save(sh, 'terrace_open')

    sh = Sheet(W, W, P)
    earth(rs, sh, '#5a4636', ['#493a2e', '#544233', '#66503d', '#705843', '#4c4238'])
    for _ in range(60):         # roots
        x, y = rs.random(2) * U; a = rs.random() * 6.3
        q = bend(rs, x, y, a, 0.7 + rs.random() * 0.9, 0.9, 8)
        sh.stroke(q + [0.02, 0.05], 0.09, INK, 0.4); sh.stroke(q, 0.075, hexc('#7d6248'), 1.0); sh.stroke(q - [0.005, 0.015], 0.025, hexc('#a98a66'), 0.8)
    rubble(rs, sh, 420, 1.25)
    weeds(rs, sh, 110, 0.6, [hexc(c) for c in ('#5c6630', '#6d7538', '#7d8040', '#4e5c2a')])
    save(sh, 'terrace_wild')


if __name__ == '__main__':
    for t in sys.argv[1:] or ['court', 'yard', 'terrace']: {'court': court, 'yard': yard, 'terrace': terrace}[t]()
