#!/usr/bin/env python3
"""Paints the ground of the build area (godot/battle_ui/base_ground.gd): original art, made stroke by stroke with
paint_floor.py's brush (numpy and Pillow, no network), so it matches the lane's floor.

Writes godot/battle_ui/textures/base/court_open.png and court_wild.png (the look is called Mason's Court): the whole board
once, 8 x 8 tiles (the 7 x 7 tiles and half a tile of rim all round), so no tile repeats. "open" is every tile ready to
build on, pale slabs with the grid as deep mossy joints; "wild" every tile not opened yet, dark and overgrown. Alpha: the paint's height; the shader (base_ground.gdshader) lets the higher paint
win where an open tile meets a wild one, so the border between them is ragged. One tile is 2 painting units.

Run: python3 godot/battle/tools/paint_base.py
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
    # mostly one great slab to a tile, some of two or three, so a tile reads as one thing
    one = [(0, 0, 1, 1)]
    lay = [one, one, one, [(0, 0, .56, 1), (.56, 0, 1, 1)], [(0, 0, 1, .5), (0, .5, 1, 1)], [(0, 0, .5, 1), (.5, 0, 1, .52), (.5, .52, 1, 1)], [(0, 0, 1, .42), (0, .42, .5, 1), (.5, .42, 1, 1)]]
    last = -1; single = []
    g = 0.075
    for i, j, x, y in tiles():
        k = rs.integers(len(lay))
        while k == last and k > 2: k = rs.integers(len(lay))
        if k < 3: single.append((x, y))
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
    dress(rs, sh, who, d, len(boxes), 0.018, ['#b9c0c6', '#c3c8ca', '#adb6c0', '#bcc2c0', '#b3bbc6'], 0.05, 0.14)
    for x, y in single:          # a line carved round a whole slab, a little in from its edge
        a, b = 0.27, 1.73; j = lambda: (rs.random() - 0.5) * 0.03
        for p, q in (((a, a), (b, a)), ((b, a), (b, b)), ((b, b), (a, b)), ((a, b), (a, a))):
            m = ((p[0] + q[0]) / 2 + j(), (p[1] + q[1]) / 2 + j())
            L = np.array([p, m, q]) + [x, y]
            sh.stroke(L + [0.012, 0.026], 0.045, np.array([0.95, 0.97, 1.0]), 0.55, taper=False); sh.stroke(L, 0.042, hexc('#4a525e'), 0.75, taper=False)
    X, Y, fx, fy, dg = tile_at()
    # the grid line itself: a deep joint, dark and mossy, wider than the joints inside a tile
    n = noise(rs, W, W, 26, 3)
    j = sstep(0.125, 0.07, dg + (n - 0.5) * 0.05)[..., None]
    moss = hexc('#3d5427') * (0.55 + 0.75 * n)[..., None]
    sh.rgb = sh.rgb * (1 - j) + moss * j
    # moss creeping out of the joints over the stones
    for x, y in grid_pts(rs, 0.62, 0.08):
        r = 0.05 + rs.random() * 0.10
        x0, y0, dd, dx, dy = sh.blob(x, y, r * 1.5, r, rs.random() * 3, rs, 0.3)
        sh.dab(x0 + 1, y0 + 3, sstep(-0.01, 0.03, dd) * 0.35, INK)
        c = GRASS[rs.integers(3)] * (0.70 + 0.22 * rs.random())
        sh.dab(x0, y0, sstep(-0.012, 0.012, dd) * 0.92, c)
        sh.dab(x0, y0, sstep(0.0, 0.02, dd - r * 0.35 + 0.02 * dx / r) * 0.35, c * 1.35)
    for x, y in grid_pts(rs, 1.7, 0.05): clump(rs, sh, x, y, 0.42 + rs.random() * 0.25, GRASS, None)
    sh.a = np.clip(sh.a, 0.15, 1)
    save(sh, 'court_open')

    sh = Sheet(W, W, P)
    earth(rs, sh, '#453f2c', ['#383524', '#40402a', '#4d4731', '#544c36', '#3b4226', '#46502b'])
    rubble(rs, sh, 150, 0.9)
    weeds(rs, sh, 820, 0.9, [hexc(c) for c in ('#3c5f22', '#4a7429', '#5b8730', '#6d973a')])
    save(sh, 'court_wild')


def rubble(rs, sh, cnt, k):
    for _ in range(cnt):
        x, y = rs.random(2) * U; s = (0.05 + rs.random() ** 2 * 0.24) * k
        sh.pebble(x, y, s * (1 + rs.random() * 0.6), s, rs.random() * 3, GREYS[rs.integers(4)] * (0.72 + rs.random() * 0.25), rs, 0.7)


def weeds(rs, sh, cnt, k, pal=GRASS, hgt=0.95):
    for x, y in sorted(((rs.random() * U, rs.random() * U) for _ in range(cnt)), key=lambda p: p[1]):
        clump(rs, sh, x, y, k * (0.7 + rs.random() * 0.7), pal, hgt)


if __name__ == '__main__':
    court()
