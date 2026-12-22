#!/usr/bin/env python3
"""Paints the battle lane's floor: original art, made here stroke by stroke (numpy and Pillow, no network).

Writes godot/battle/textures/floor/:
  flagstone.png  worn flagstones, tiling (20.48 x 10.24 world units). Alpha: height, 0 in the joints, low at a stone's
                 rim, high in its middle
  dirt.png       packed earth, tiling (10.24 units): brush strokes, boot and hoof prints, set pebbles. Alpha: height
  plaza.png      the ring of set stones round a tower (9.6 units across). Alpha: one height for each whole stone
  tufts.png      grass clumps, tiling (10.24 units). Alpha: one height for each clump
  mask.png       what goes where, laid over the world once (80 x 36 units, wide enough for the 4 player lane):
                 R which flagstones are left (1 whole, about half sunk, 0 gone), G painted light (ruts, craters, big cracks; 0.5 is flat),
                 B scorch, A puddles (under 0.5) and moss (over 0.5)
godot/battle/shaders/road.gdshader puts them together. In every picture x runs along the lane, y toward the camera,
and the painted light comes from the top left.

Run: python3 -I godot/battle/tools/paint_floor.py [flagstone|dirt|plaza|tufts|mask ...]
"""
import math, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'textures', 'floor')
PPU = 100                      # pixels to a world unit in the tiles
LIGHT = np.array([-0.45, -0.89])

INK = np.array([52, 40, 38]) / 255


def hexc(s):
    n = int(s[1:], 16)
    return np.array([(n >> 16 & 255), (n >> 8 & 255), (n & 255)]) / 255


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(rs, h, w, cell, octaves=3, aspect=1.0):
    """smooth noise that wraps, 0..1; cell in pixels, aspect > 1 stretches it along x"""
    fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.rfftfreq(w)[None, :] * aspect
    f = np.hypot(fy, fx)
    amp = np.zeros_like(f)
    for o in range(octaves):
        f0 = 2 ** o / cell
        amp += np.exp(-((f - f0) / (0.5 * f0)) ** 2) * 0.5 ** o / f0
    amp[0, 0] = 0
    ph = np.fft.rfft2(rs.standard_normal((h, w)))
    a = np.fft.irfft2(ph * amp, s=(h, w))
    a = a / a.std()
    return np.clip(0.5 + a * 0.2, 0, 1)


def blur(a, r):
    h, w = a.shape[:2]
    fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.rfftfreq(w)[None, :]
    k = np.exp(-2 * (math.pi * r) ** 2 * (fx * fx + fy * fy))
    if a.ndim == 3:
        return np.dstack([np.fft.irfft2(np.fft.rfft2(a[..., i]) * k, s=(h, w)) for i in range(a.shape[2])])
    return np.fft.irfft2(np.fft.rfft2(a) * k, s=(h, w))


def grad(a):
    return (np.roll(a, -1, 1) - np.roll(a, 1, 1)) / 2, (np.roll(a, -1, 0) - np.roll(a, 1, 0)) / 2


class Sheet:
    """a wrapping canvas of colour and height, painted with a bristly brush (units are world units)"""
    def __init__(self, w, h, ppu=PPU):
        self.w, self.h, self.p = w, h, ppu
        self.rgb = np.zeros((h, w, 3)); self.a = np.zeros((h, w))

    def idx(self, x0, x1, y0, y1):
        return np.ix_(np.arange(y0, y1) % self.h, np.arange(x0, x1) % self.w)

    def dab(self, x0, y0, cov, col, hgt=None):
        i = self.idx(x0, x0 + cov.shape[1], y0, y0 + cov.shape[0])
        k = cov[..., None]
        if col is not None: self.rgb[i] = self.rgb[i] * (1 - k) + col * k
        if hgt is not None: self.a[i] = self.a[i] * (1 - cov) + hgt * cov

    def stroke(self, pts, width, col, alpha, rs=None, bristle=0.45, taper=True):
        p = np.asarray(pts, float) * self.p
        hw = max(0.5, width * self.p / 2)
        x0, y0 = np.floor(p.min(0) - hw - 2).astype(int); x1, y1 = np.ceil(p.max(0) + hw + 2).astype(int)
        yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5
        best = np.full(xx.shape, 1e9); along = np.zeros(xx.shape); side = np.zeros(xx.shape)
        seg = np.hypot(*(p[1:] - p[:-1]).T); tot = max(1e-6, seg.sum()); acc = 0.0
        for i in range(len(p) - 1):
            vx, vy = p[i + 1] - p[i]; L2 = max(1e-9, vx * vx + vy * vy)
            t = np.clip(((xx - p[i, 0]) * vx + (yy - p[i, 1]) * vy) / L2, 0, 1)
            dx, dy = xx - p[i, 0] - vx * t, yy - p[i, 1] - vy * t
            d = np.hypot(dx, dy); m = d < best
            best = np.where(m, d, best)
            along = np.where(m, (acc + t * seg[i]) / tot, along)
            side = np.where(m, (vx * dy - vy * dx) / math.sqrt(L2), side)
            acc += seg[i]
        w = hw * (np.sqrt(np.clip(np.sin(np.pi * np.clip(along * 0.9 + 0.06, 0, 1)), 0, 1)) if taper else 1.0)
        cov = np.clip(w - best + 0.5, 0, 1)
        if rs is not None and hw > 3:
            n = max(3, int(hw / 1.6)); br = rs.random(n + 2)
            b = np.interp((side / hw + 1) / 2 * n, np.arange(n + 2), br)
            dry = np.clip(1.15 - along * 0.8, 0, 1)
            cov = cov * (1 - bristle * b * (1.25 - dry * 0.6))
        self.dab(x0, y0, np.clip(cov, 0, 1) * alpha, col)

    def blob(self, cx, cy, rx, ry, rot, rs, wob=0.12):
        """a lumpy pebble: returns (x0, y0, d) with d in units inside the rim"""
        R = max(rx, ry) * 1.35
        x0, y0 = int((cx - R) * self.p), int((cy - R) * self.p); n = int(2 * R * self.p) + 2
        yy, xx = np.mgrid[y0:y0 + n, x0:x0 + n] + 0.5
        dx, dy = xx / self.p - cx, yy / self.p - cy
        u = (dx * math.cos(rot) + dy * math.sin(rot)) / rx; v = (-dx * math.sin(rot) + dy * math.cos(rot)) / ry
        an = np.arctan2(v, u); q = np.zeros_like(u)
        for k in (2, 3, 5):
            q += wob * (rs.random() - 0.5) * 2 / k ** 0.5 * np.cos(k * an + rs.random() * 7)
        rr = (np.abs(u) ** 2.4 + np.abs(v) ** 2.4) ** (1 / 2.4)
        return x0, y0, (1 + q - rr) * min(rx, ry), dx, dy

    def pebble(self, cx, cy, rx, ry, rot, col, rs, hgt=0.95):
        x0, y0, d, dx, dy = self.blob(cx, cy, rx, ry, rot, rs)
        s = min(rx, ry); px = 1.0 / self.p
        # its shadow on the earth, down and to the right, then ink, body, a lit crown and a dark foot
        sx0, sy0 = x0 + int(0.22 * s * self.p), y0 + int(0.36 * s * self.p)
        self.dab(sx0, sy0, sstep(-0.35 * s, 0.35 * s, d) * 0.5, INK)
        self.dab(x0, y0, sstep(-px, px, d + 0.004), col * 0.5, hgt)
        lit = (dx * LIGHT[0] + dy * LIGHT[1]) / s
        c = col[None, None] * (1 + 0.16 * np.clip(lit, -1.3, 1.3) + 0.10 * (lit > 0.32) - 0.12 * (lit < -0.45))[..., None]
        self.dab(x0, y0, sstep(-px, px, d - 0.014), c)

    def save(self, name):
        img = np.dstack([np.clip(self.rgb, 0, 1), np.clip(self.a, 0, 1)])
        put(name, img)


def put(name, img):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + '.png')
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(path, optimize=True)
    print('painted', name, img.shape[1], 'x', img.shape[0], os.path.getsize(path) // 1024, 'KB')


# ---------- flagstones ----------
def cells(rs, w, h, seeds, asp, pw, warp):
    """nearest stone (index) for every pixel and the distance in units to its joint, corners rounded; it wraps"""
    W, H = w / PPU, h / PPU
    yy, xx = np.mgrid[0:h, 0:w]
    X = (xx + 0.5) / PPU + warp * (noise(rs, h, w, 120, 2) - 0.5) * 4
    Y = (yy + 0.5) / PPU + warp * (noise(rs, h, w, 120, 2) - 0.5) * 4
    f = np.full((3, h, w), 1e9); who = np.zeros((h, w), int)
    for i, (sx, sy, k) in enumerate(seeds):
        dx = np.abs(X - sx); dx = np.minimum(dx, W - dx) / asp
        dy = np.abs(Y - sy); dy = np.minimum(dy, H - dy)
        d = (dx ** pw + dy ** pw) ** (1 / pw) - k
        m0 = d < f[0]; m1 = ~m0 & (d < f[1]); m2 = ~m0 & ~m1 & (d < f[2])
        f[2] = np.where(m0 | m1, f[1], np.where(m2, d, f[2]))
        f[1] = np.where(m0, f[0], np.where(m1, d, f[1]))
        f[0] = np.where(m0, d, f[0]); who[m0] = i
    a, b = (f[1] - f[0]) / 2, (f[2] - f[0]) / 2
    k = 9.0
    return who, a - np.exp(-k * np.maximum(b - a, 0)) * 0.04


def dress(rs, sh, who, d, n, gap, palette, val=0.13, crack=0.3, lifted=False):
    """paints every stone: its own colour and tilt, brush strokes, a lit and a shaded edge, cracks and chips"""
    h, w = who.shape
    pick = rs.integers(0, len(palette), n)
    base = np.array([hexc(palette[i]) for i in pick]) * (1 + (rs.random((n, 1)) - 0.5) * 2 * val)
    ang = rs.random(n) * 2 * math.pi; tilt = 0.05 + rs.random(n) * 0.10
    lift = np.argsort(np.argsort(rs.random(n))) / max(1, n - 1)
    shrink = gap * (0.7 + rs.random(n) * 0.9)
    e = d - shrink[who]
    inside = sstep(-0.012, 0.012, e)
    yy, xx = np.mgrid[0:h, 0:w] / PPU
    W, H = w / PPU, h / PPU
    # each stone's middle, on the wrapping sheet
    cnt = np.bincount(who.ravel(), minlength=n).astype(float) + 1e-9
    def mean(v, per):
        t = v / per * 2 * math.pi
        return np.arctan2(np.bincount(who.ravel(), np.sin(t).ravel(), n) / cnt, np.bincount(who.ravel(), np.cos(t).ravel(), n) / cnt) / 2 / math.pi * per % per
    cx, cy = mean(xx, W), mean(yy, H)
    ox = (xx - cx[who] + W / 2) % W - W / 2; oy = (yy - cy[who] + H / 2) % H - H / 2
    col = base[who]
    # chiselled: each stone is a few flat planes meeting in soft creases, with broad dry strokes over them
    P = 4
    pa = (rs.random(n)[:, None] + (np.arange(P) + rs.random((n, P)) * 0.7) / P) * 2 * math.pi
    pb = (rs.random((n, P)) - 0.5) * 0.35; pt = (rs.random((n, P)) - 0.5) * 0.20
    wx = ox + (noise(rs, h, w, 40, 2) - 0.5) * 0.18; wy = oy + (noise(rs, h, w, 40, 2) - 0.5) * 0.18
    pl = np.stack([np.cos(pa[who, k]) * wx + np.sin(pa[who, k]) * wy + pb[who, k] for k in range(P)])
    k0 = pl.argmax(0); top = np.sort(pl, 0); crease = top[-1] - top[-2]
    st = noise(rs, h, w, 60, 2, 2.6)
    v = 1 + pt[who, k0] + (np.round(st * 7) / 7 - 0.5) * 0.16 + (np.cos(ang)[who] * ox + np.sin(ang)[who] * oy) * tilt[who]
    v += 0.10 * sstep(0.05, 0.0, crease) * (noise(rs, h, w, 50, 1) > 0.45)
    v += (noise(rs, h, w, 260, 2) - 0.5) * 0.16
    gx, gy = grad(blur(d, 2.5)); gl = np.hypot(gx, gy) + 1e-6
    lit = -(gx * LIGHT[0] + gy * LIGHT[1]) / gl            # +1 on the edge that faces the light
    wob = 0.6 + noise(rs, h, w, 22, 2) * 0.8
    band = sstep(0.15, 0.05, e / wob)
    v += band * np.where(lit > 0, lit * 0.24, lit * 0.30)
    v = v * (0.55 + 0.45 * sstep(0.0, 0.035, e))
    warm = np.dstack([1 + band * np.clip(lit, 0, 1) * 0.04, np.ones_like(v), 1 - band * np.clip(lit, 0, 1) * 0.10])
    sh.rgb = col * v[..., None] * warm
    # what is left of the joint: dark earth
    earth = hexc('#5b4636') * (0.85 + 0.3 * noise(rs, h, w, 12, 2))[..., None]
    sh.rgb = earth * (1 - inside[..., None]) + sh.rgb * inside[..., None]
    keep = sh.rgb.copy()
    # cracks across some stones, chips and pits
    for i in range(n):
        if rs.random() < crack:
            r = 0.75; a = rs.random() * 6.3; x, y = cx[i] + math.cos(a) * r, cy[i] + math.sin(a) * r
            pts = [(x, y)]; b = a + math.pi + (rs.random() - 0.5) * 0.6
            for k in range(14):
                b2 = b + (rs.random() - 0.5) * 1.9
                x += math.cos(b2) * 0.115; y += math.sin(b2) * 0.115; pts.append((x, y))
            q = np.array(pts)
            sh.stroke(q + [0.010, 0.024], 0.045, np.array([0.93, 0.88, 0.78]), 0.30)
            sh.stroke(q, 0.045, INK, 0.75)
        for k in range(rs.integers(0, 4)):
            x, y = cx[i] + (rs.random() - 0.5) * 1.0, cy[i] + (rs.random() - 0.5) * 0.8
            s = 0.02 + rs.random() * 0.035
            sh.stroke([(x, y + 0.02), (x + s * 2, y + 0.025)], s * 1.6, np.array([0.95, 0.9, 0.8]), 0.3)
            sh.stroke([(x, y), (x + s * 2, y)], s * 1.6, INK, 0.5)
    m = sstep(0.0, 0.05, e)[..., None]
    sh.rgb = keep * (1 - m) + sh.rgb * m
    if lifted:       # one height for the whole stone, so the shader can drop it whole
        sh.a = sstep(-0.02, 0.035, e) * (0.2 + 0.8 * lift[who])
    else:            # low at the rim and high in the middle, so a sunken stone has earth creeping in over its edges
        sh.a = sstep(-0.02, 0.03, e) * np.clip(0.22 + 0.75 * sstep(0.0, 0.45, e + (noise(rs, h, w, 90, 2) - 0.5) * 0.40), 0, 1)


STONES = ['#9c9385', '#a89c88', '#8d877f', '#978a76', '#a39a90', '#867e76']


def paving():
    """the flagstones' layout, the same every time: the mask picks which of them are left"""
    rs = np.random.default_rng(20261)
    w, h = 2048, 1024
    seeds = []
    rows, cols = 8, 12
    for r in range(rows):
        off = (r % 2) * 0.5 + (rs.random() - 0.5) * 0.3
        for c in range(cols):
            if rs.random() < 0.13: continue
            seeds.append((((c + off + (rs.random() - 0.5) * 0.42) * 20.48 / cols) % 20.48, ((r + 0.5 + (rs.random() - 0.5) * 0.34) * 10.24 / rows) % 10.24, rs.random() * 0.16))
    who, d = cells(rs, w, h, seeds, 1.22, 3.2, 0.05)
    return rs, who, d, len(seeds)


def flagstone():
    rs, who, d, n = paving()
    sh = Sheet(who.shape[1], who.shape[0])
    dress(rs, sh, who, d, n, 0.035, STONES)
    sh.save('flagstone')


def plaza():
    """rings of set stones round a tower, their joints square to it, the outer ring broken"""
    rs = np.random.default_rng(777)
    n = 960
    yy, xx = np.mgrid[0:n, 0:n]
    X = (xx + 0.5 - n / 2) / PPU + (noise(rs, n, n, 110, 2) - 0.5) * 0.12
    Y = (yy + 0.5 - n / 2) / PPU + (noise(rs, n, n, 110, 2) - 0.5) * 0.12
    R = np.hypot(X, Y); A = (np.arctan2(Y, X) / 2 / math.pi) % 1.0
    who = np.zeros((n, n), int); d = np.full((n, n), -1.0); base = 0
    drop = []
    for r0, r1, cnt in [(0.0, 1.45, 6), (1.45, 2.3, 9), (2.3, 3.05, 13), (3.05, 3.8, 15), (3.8, 4.5, 18)]:
        cuts = (np.arange(cnt) + (rs.random(cnt) - 0.5) * 0.35) / cnt + rs.random() / cnt
        k = np.searchsorted(cuts, A.ravel()).reshape(A.shape) % cnt
        lo = cuts[(k - 1) % cnt]; hi = cuts[k]
        rj = r0 + (rs.random(cnt) * 0.05)[k] * (r0 > 0); rk = r1 - (rs.random(cnt) * (0.24 if r1 > 4 else 0.05))[k]
        da = np.minimum((A - lo) % 1.0, (hi - A) % 1.0) * 2 * math.pi * R
        dr = np.minimum(R - rj, rk - R)
        dd = np.minimum(da, dr) - np.exp(-9 * np.abs(da - dr)) * 0.035
        m = (R >= r0) & (R < r1)
        who = np.where(m, base + k, who); d = np.where(m, dd, d); base += cnt
    sh = Sheet(n, n)
    dress(rs, sh, who, d, base, 0.03, STONES[:5] + ['#b0a48e'], 0.10, 0.22, True)
    # the inner rings hold; the outer ones are the first to go
    keep = np.interp(R, [2.9, 3.4, 4.4], [0.55, 0.25, 0.0])
    sh.a = np.where(sh.a > 0.12, np.clip(sh.a * 0.75 + keep, 0, 1), sh.a)
    sh.a[R > 4.6] = 0
    sh.save('plaza')


# ---------- packed earth ----------
def dirt():
    rs = np.random.default_rng(4117)
    w = h = 1024; U = 10.24
    sh = Sheet(w, h)
    sh.rgb[:] = hexc('#8a6f55')
    big = noise(rs, h, w, 420, 2)
    sh.rgb *= (0.86 + 0.28 * big)[..., None]
    pal = [hexc(c) for c in ('#6f5643', '#7d6450', '#94785b', '#a48a6a', '#86705c', '#77695c', '#9a7a56')]
    # broad strokes, mostly along the lane: big first, then smaller ones over them
    for cnt, ln, wd, al in ((150, 2.6, 0.55, 0.42), (230, 1.5, 0.30, 0.42), (260, 0.8, 0.14, 0.45)):
        for _ in range(cnt):
            x, y = rs.random() * U, rs.random() * U
            a = (rs.random() - 0.5) * 0.7 + (math.pi if rs.random() < 0.5 else 0); L = ln * (0.5 + rs.random())
            bend = (rs.random() - 0.5) * 0.35 * L
            p1 = (x + math.cos(a) * L / 2 - math.sin(a) * bend, y + math.sin(a) * L / 2 + math.cos(a) * bend)
            p2 = (x + math.cos(a) * L, y + math.sin(a) * L)
            t = np.linspace(0, 1, 6)[:, None]
            q = (1 - t) ** 2 * np.array([x, y]) + 2 * t * (1 - t) * np.array(p1) + t * t * np.array(p2)
            lo = big[int(y * PPU) % h, int(x * PPU) % w]
            c = pal[min(len(pal) - 1, int(rs.random() * len(pal)))] * (0.86 + 0.28 * lo)
            sh.stroke(q, wd * (0.6 + rs.random() * 0.8), c, al * (0.5 + rs.random() * 0.5), rs)
    # hard-trodden plates: flat paler dabs with a dark lower lip
    for _ in range(16):
        x, y = rs.random() * U, rs.random() * U; rx, ry = 0.45 + rs.random() * 0.6, 0.22 + rs.random() * 0.22
        x0, y0, d, _, _ = sh.blob(x, y, rx, ry, (rs.random() - 0.5) * 0.6, rs, 0.3)
        sh.dab(x0 + 2, y0 + 5, sstep(-0.02, 0.03, d) * 0.42, pal[0] * 0.72)
        sh.dab(x0, y0, sstep(-0.01, 0.02, d) * 0.55, pal[3] * (0.92 + rs.random() * 0.1))
    sh.a = 0.30 + 0.35 * noise(rs, h, w, 60, 3)
    # tracks: boots (sole and heel) and hooves, walking both ways
    def hollow(x, y, rx, ry, rot, k=1.0):
        x0, y0, d, dx, dy = sh.blob(x, y, rx, ry, rot, rs, 0.06)
        px = 0.012
        sh.dab(x0 + 2, y0 + 5, sstep(-px, px, d) * 0.40 * k, pal[3] * 1.12)
        sh.dab(x0, y0, sstep(-px, px, d) * 0.62 * k, pal[0] * 0.66, 0.1)
    for walk in range(7):
        x, y = rs.random() * U, rs.random() * U; a = (rs.random() - 0.5) * 0.4 + (math.pi if walk % 2 else 0)
        hoof = walk in (2, 5)
        for s in range(rs.integers(4, 8)):
            sd = (1 if s % 2 else -1) * (0.17 if not hoof else 0.2)
            fx, fy = x - math.sin(a) * sd, y + math.cos(a) * sd; k = 0.6 + rs.random() * 0.4
            if hoof:
                hollow(fx - math.sin(a) * 0.065, fy + math.cos(a) * 0.065, 0.13, 0.05, a, k); hollow(fx + math.sin(a) * 0.065, fy - math.cos(a) * 0.065, 0.13, 0.05, a, k)
            else:
                hollow(fx, fy, 0.17, 0.09, a, k); hollow(fx - math.cos(a) * 0.27, fy - math.sin(a) * 0.27, 0.075, 0.075, a, k)
            x += math.cos(a) * 0.62; y += math.sin(a) * 0.62; a += (rs.random() - 0.5) * 0.18
    # stones sunk in the earth, in drifts of a few with one big one
    greys = [hexc(c) for c in ('#98897a', '#857a70', '#a3937c', '#7a6d62')]
    for _ in range(17):
        x, y = rs.random() * U, rs.random() * U
        big_s = 0.17 + rs.random() * 0.14
        for k in range(rs.integers(2, 7)):
            sz = big_s if k == 0 else 0.045 + rs.random() * 0.075
            an, far = rs.random() * 6.3, (k > 0) * (big_s * 1.6 + 0.12 + rs.random() * 0.45)
            sh.pebble(x + math.cos(an) * far, y + math.sin(an) * far * 0.8, sz * (1 + rs.random() * 0.5), sz, rs.random() * 3, greys[rs.integers(0, 4)] * (0.9 + rs.random() * 0.2), rs)
    # a few dry cracks
    for _ in range(9):
        x, y = rs.random() * U, rs.random() * U; a = rs.random() * 6.3; pts = [(x, y)]
        for k in range(12):
            a += (rs.random() - 0.5) * 1.6; x += math.cos(a) * 0.1; y += math.sin(a) * 0.1; pts.append((x, y))
        sh.stroke(np.array(pts) + [0.01, 0.025], 0.04, pal[3] * 1.1, 0.4); sh.stroke(pts, 0.045, pal[0] * 0.55, 0.7)
    sh.save('dirt')


# ---------- grass and weeds ----------
def tufts():
    """clumps of grass blades lying over the floor. Alpha: each clump's own height, so they thin out away from the edge
    one by one"""
    rs = np.random.default_rng(5150)
    U = 10.24
    sh = Sheet(1024, 1024)
    sh.rgb[:] = hexc('#4f7a26')
    pal = [hexc(c) for c in ('#3f6a1f', '#4f7f27', '#639432', '#7aa83f')]
    spots = []
    while len(spots) < 125:
        x, y = rs.random(2) * U
        if all(((x - a + U / 2) % U - U / 2) ** 2 + ((y - b + U / 2) % U - U / 2) ** 2 > 0.45 for a, b in spots): spots.append((x, y))

    def blade(pts, wd, col, al, hgt):
        p = pts * sh.p; x0, y0 = np.floor(p.min(0) - 9).astype(int); x1, y1 = np.ceil(p.max(0) + 9).astype(int)
        yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5; cov = np.zeros(xx.shape)
        for j in range(len(p) - 1):
            v = p[j + 1] - p[j]; t = np.clip(((xx - p[j, 0]) * v[0] + (yy - p[j, 1]) * v[1]) / max(1e-9, v @ v), 0, 1)
            d = np.hypot(xx - p[j, 0] - v[0] * t, yy - p[j, 1] - v[1] * t)
            cov = np.maximum(cov, np.clip(wd * sh.p / 2 * np.clip(1 - (j + t) / (len(p) - 0.9), 0, 1) ** 0.7 - d + 0.5, 0, 1))
        sh.dab(x0, y0, cov * al, col, hgt)

    for x, y in sorted(spots, key=lambda p: p[1]):
        lvl = 0.2 + 0.8 * rs.random(); k = 0.7 + rs.random() * 0.75
        blades = []
        for b in range(rs.integers(9, 17)):
            a = -math.pi / 2 + (rs.random() - 0.5) * 3.6; lean = abs(a + math.pi / 2)
            blades.append((lean, a, k * (0.24 + rs.random() * 0.22) * (1 - 0.22 * lean)))
        for lean, a, L in sorted(blades, reverse=True):       # the outer ones under the upright ones
            bx = x + (rs.random() - 0.5) * 0.22 * k; by = y + (rs.random() - 0.5) * 0.08 * k
            t = np.linspace(0, 1, 6)
            q = np.stack([bx + math.cos(a) * L * t + math.cos(a) * 0.05 * t * t, by + math.sin(a) * L * t + 0.07 * L * t * t * (1 + lean)], 1)
            W = 0.085 * k; c = pal[rs.integers(0, 4)]
            blade(q, W * 1.5, pal[0] * 0.45, 1.0, lvl)
            blade(q, W, c, 1.0, lvl)
            blade(q[2:] + [-0.006, -0.004], W * 0.5, c * 1.28, 0.7, None)
    sh.save('tufts')


# ---------- what goes where ----------
MX, MZ, MW, MH, MP = -44.0, -18.0, 80.0, 36.0, 20


def mask():
    rs = np.random.default_rng(91)
    w, h = int(MW * MP), int(MH * MP)
    yy, xx = np.mgrid[0:h, 0:w]
    X = (xx + 0.5) / MP + MX; Z = (yy + 0.5) / MP + MZ
    n1 = noise(rs, h, w, 7.5 * MP, 3, 1.5); n2 = noise(rs, h, w, 3.0 * MP, 2, 1.6); n3 = noise(rs, h, w, 11 * MP, 2)
    # paving: whole at your tower, worn away toward the middle, back again (broken) at the enemy's
    own = np.interp(X, [-44, -36, -31, -24, -17, -9, -3, 4, 11, 18, 24, 36], [0.15, 0.40, 0.90, 0.98, 0.78, 0.52, 0.36, 0.32, 0.44, 0.62, 0.84, 0.8])
    stone = np.clip(own + (n1 - 0.5) * 1.35 * sstep(-31, -20, X) + (n2 - 0.5) * 0.5, 0, 1)
    # painted light: ruts, craters, cracks
    lite = np.zeros((h, w))
    def groove(cz, half, depth):
        d = Z - cz
        k = np.exp(-(d / half) ** 2)
        return -depth * k - depth * 0.55 * np.exp(-((d + half * 0.9) / (half * 0.6)) ** 2) + depth * 0.95 * np.exp(-((d - half * 1.35) / (half * 0.55)) ** 2)
    for i, z0 in enumerate([-0.6, 3.5, -4.3, 8.0, -9.4, 12.5, -13.6]):
        ph = rs.random(4) * 7
        c = z0 + 0.9 * np.sin(X * 0.085 + ph[0]) + 0.4 * np.sin(X * 0.21 + ph[1]) + 0.12 * np.sin(X * 0.7 + ph[2])
        for sgn in (-1, 1):
            fade = sstep(0.36, 0.6, noise(rs, h, w, 9 * MP, 2, 2.5)) * sstep(-32, -26, X)
            lite += groove(c + sgn * 0.62, 0.15, 0.27) * fade
        # churned earth between the wheels, and less paving where they roll
        stone -= 0.16 * np.exp(-((Z - c) / 1.0) ** 2)
    # the middle: craters where shells and spells fell
    scorch = np.zeros((h, w))
    spots = [(-1.5, 1.2, 2.5), (3.4, -3.2, 1.9), (-6.5, -3.0, 1.5), (7.8, 2.6, 1.7), (13.5, -1.2, 1.4), (-3.5, 8.5, 2.2), (4.5, -9.5, 2.3), (1.0, 13.5, 2.0), (-7.0, -13.0, 1.8), (12.0, 9.0, 1.8), (11.0, -12.5, 1.6)]
    for cx, cz, r in spots:
        dx, dz = X - cx, (Z - cz) * 1.12; d = np.hypot(dx, dz) / r; an = np.arctan2(dz, dx)
        ray = sum(np.cos(k * an + rs.random() * 7) / (1 + k * 0.12) for k in (3, 5, 8, 13)) * 0.11
        scorch = np.maximum(scorch, sstep(1.25, 0.25, d + ray + (n2 - 0.5) * 0.5) * 0.72)
        up = -(dx * LIGHT[0] + dz * LIGHT[1]) / (np.hypot(dx, dz) + 1e-6)      # +1 on the wall away from the light
        q = d + (n2 - 0.5) * 0.25
        lite += up * (0.15 * np.exp(-((q - 0.40) / 0.12) ** 2) - 0.17 * np.exp(-((q - 0.66) / 0.10) ** 2)) * sstep(0.3, 0.6, n1 + 0.25)
        stone -= 0.75 * sstep(1.0, 0.45, d)
    # war's end of the lane: burnt more and more toward the enemy's tower
    scorch = np.maximum(scorch, np.clip(np.interp(X, [2, 14, 25, 36], [0, 0.30, 0.62, 0.7]) + (n1 - 0.5) * 0.9 + (n2 - 0.5) * 0.4, 0, 1) * sstep(2, 12, X))
    # long cracks at the enemy's end, a few at yours
    sh = Sheet(w, h, MP)
    sh.a[:] = 0
    crk = np.zeros((h, w))
    def crack(x, z, a, ln, wd, depth=0):
        nonlocal crk
        for k in range(int(ln / 0.45)):
            a2 = a + (rs.random() - 0.5) * 1.5
            x2, z2 = x + math.cos(a2) * 0.45, z + math.sin(a2) * 0.45
            t = np.clip(((X - x) * (x2 - x) + (Z - z) * (z2 - z)) / 0.2025, 0, 1)
            d = np.hypot(X - x - (x2 - x) * t, Z - z - (z2 - z) * t)
            wk = wd * (1 - 0.75 * k * 0.45 / ln)
            crk = np.maximum(crk, sstep(wk + 0.05, wk * 0.4, d))
            x, z = x2, z2
            if depth < 2 and rs.random() < 0.16: crack(x, z, a + rs.choice([-1, 1]) * (0.6 + rs.random() * 0.6), ln * 0.45, wd * 0.75, depth + 1)
    for x, z, a, ln in [(23.5, 1.8, 2.9, 9), (23.8, -2.4, 3.5, 7), (16, 4.4, 2.7, 5), (12, -4.6, 0.3, 5), (24, 7, 2.4, 9), (24, -8, 3.9, 9), (17, 12, 3.3, 6), (17, -13, 2.9, 6), (-18, -4.2, 0.5, 4)]:
        crack(x, z, a, ln, 0.05)
    lite -= crk * 0.8
    lite += np.roll(crk, 2, 0) * (1 - crk) * 0.3
    # puddles low in the ruts and hollows, mostly at the green end; moss there too
    pud = np.zeros((h, w))
    for cx, cz, rx, rz in [(-13.5, 3.7, 1.5, 0.62), (-5.2, 4.6, 0.9, 0.42), (-19.5, -4.6, 1.0, 0.45), (9.2, -4.9, 1.1, 0.5), (-12, -9.8, 1.7, 0.75), (-15, 11.5, 1.8, 0.8), (6, 8.6, 1.3, 0.6), (2, -13.6, 1.5, 0.7)]:
        d = np.hypot((X - cx) / rx, (Z - cz) / rz) + (noise(rs, h, w, 1.3 * MP, 2) - 0.5) * 0.9 + 0.2 * np.sin((X - cx) * 2.1 + cx)
        pud = np.maximum(pud, sstep(1.25, 0.65, d))
    moss = np.clip((n3 - 0.5) * 1.5 + (noise(rs, h, w, 2.2 * MP, 2) - 0.5) * 1.1 + np.interp(X, [-44, -28, -8, 6, 36], [0.30, 0.34, 0.26, 0.0, -0.2]), 0, 1)
    moss *= 1 - scorch
    # the plazas (their own picture) lie on bare earth
    for tx in (-26.75, 26.75):
        stone = stone * sstep(4.15, 4.75, np.hypot(X - tx, Z) + (n2 - 0.5) * 0.4)
    stone = np.clip(stone, 0, 1) * (1 - pud)
    # then stone by stone: each one stays, sinks or is gone, by how worn its spot is and its own luck (worked out at
    # three times the size, so the borders between stones come out smooth)
    _, tile, _, cnt = paving()
    q = 3
    X3 = (np.arange(w * q) + 0.5) / MP / q + MX; Z3 = (np.arange(h * q) + 0.5) / MP / q + MZ
    sid = tile[np.ix_(((Z3 % 10.24) * PPU).astype(int) % 1024, ((X3 % 20.48) * PPU).astype(int) % 2048)]
    # a stone that crosses the tile's border is one stone, not two halves
    yt, xt = np.mgrid[0:1024, 0:2048]
    def middle(v, per):
        t = v / per * 2 * math.pi
        return np.arctan2(np.bincount(tile.ravel(), np.sin(t).ravel(), cnt), np.bincount(tile.ravel(), np.cos(t).ravel(), cnt)) / 2 / math.pi % 1 * per / PPU
    def which(v, per, mid):
        off = v % per - mid[sid]
        return np.floor(v / per).astype(int) + (off > per / 2) - (off < -per / 2) + 8
    key = (which(X3[None, :], 20.48, middle(xt, 2048)) * 32 + which(Z3[:, None], 10.24, middle(yt, 1024))) * cnt + sid
    uq, inv = np.unique(key, return_inverse=True); inv = inv.reshape(-1)
    big3 = np.repeat(np.repeat(stone, q, 0), q, 1)
    luck = np.bincount(inv, big3.ravel()) / np.bincount(inv) + (rs.random(len(uq)) - 0.5) * 0.55
    kept = np.where(luck > 0.60, 1.0, np.where(luck > 0.47, 0.42 + (luck - 0.47) * 1.6, 0.0))
    stone = kept[inv].reshape(h, q, w, q).mean((1, 3))
    lite *= 1 - 0.8 * pud
    img = np.dstack([stone, 0.5 + 0.5 * np.clip(lite, -1, 1), scorch, 0.5 + 0.5 * np.where(pud > 0.05, -pud, moss)])
    put('mask', img)


if __name__ == '__main__':
    todo = sys.argv[1:] or ['flagstone', 'dirt', 'plaza', 'tufts', 'mask']
    for t in todo: {'flagstone': flagstone, 'dirt': dirt, 'plaza': plaza, 'tufts': tufts, 'mask': mask}[t]()
