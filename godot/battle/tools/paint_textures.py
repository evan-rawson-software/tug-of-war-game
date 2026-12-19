#!/usr/bin/env python3
"""Paints the battle view's surface textures: a port of paint() in src/lane3d.js (the art style page's painter) to
numpy, so the Godot port gets the same hand-painted look without a browser.

Writes godot/battle/textures/paint/<hex>_<kind>.png for every line "<hex> <kind>" in paints.txt (next to the
textures), plus the sprites the view needs (soft glow, smoke puff, blob shadow, ring).

Run: python3 -I godot/battle/tools/paint_textures.py   (numpy and Pillow; no network)
"""
import colorsys, math, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'textures')
N = 256          # texture size (the demo uses 128; twice as sharp here)


def rng(seed):
    """mulberry32, as in lane3d.js, so the same hex and kind give the same strokes"""
    s = [seed & 0xFFFFFFFF]
    def imul(a, b):
        return ((a & 0xFFFFFFFF) * (b & 0xFFFFFFFF)) & 0xFFFFFFFF
    def r():
        s[0] = (s[0] + 0x6D2B79F5) & 0xFFFFFFFF
        t = s[0]
        t = imul(t ^ (t >> 15), 1 | t)
        t = ((t + imul(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0
    return r


def hex_hsl(hexs):
    n = int(hexs[1:], 16)
    r, g, b = (n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s * 100, l * 100


def hsla(h, s, l, a):
    s = max(0, min(100, s)); l = max(0, min(100, l))
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360, l / 100, s / 100)
    return np.array([r, g, b]), a


def parse_rgba(c):
    if isinstance(c, tuple):
        return c
    if c.startswith('#'):
        n = int(c[1:], 16)
        return np.array([(n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255]), 1.0
    # rgba(r,g,b,a)
    v = [float(x) for x in c[c.index('(') + 1:-1].split(',')]
    return np.array(v[:3]) / 255, v[3] if len(v) > 3 else 1.0


class Canvas:
    def __init__(self, n, wrap=True):
        self.n = n
        self.px = np.zeros((n, n, 3))
        self.wrap = wrap
        yy, xx = np.mgrid[0:n, 0:n]
        self.xx = xx + 0.5
        self.yy = yy + 0.5

    def fill(self, c):
        col, a = parse_rgba(c)
        self.px = self.px * (1 - a) + col * a

    def _blend(self, x0, y0, cov, c):
        col, a = parse_rgba(c)
        h, w = cov.shape
        n = self.n
        offs = [(0, 0)]
        if self.wrap:
            offs = [(dx, dy) for dx in (-n, 0, n) for dy in (-n, 0, n)]
        for dx, dy in offs:
            ax, ay = x0 + dx, y0 + dy
            sx0, sy0 = max(0, ax), max(0, ay)
            sx1, sy1 = min(n, ax + w), min(n, ay + h)
            if sx1 <= sx0 or sy1 <= sy0:
                continue
            k = cov[sy0 - ay:sy1 - ay, sx0 - ax:sx1 - ax, None] * a
            reg = self.px[sy0:sy1, sx0:sx1]
            self.px[sy0:sy1, sx0:sx1] = reg * (1 - k) + col * k

    def polyline(self, pts, width, c):
        pts = np.asarray(pts, float)
        hw = max(0.35, width / 2)
        x0 = int(math.floor(pts[:, 0].min() - hw - 1)); x1 = int(math.ceil(pts[:, 0].max() + hw + 1))
        y0 = int(math.floor(pts[:, 1].min() - hw - 1)); y1 = int(math.ceil(pts[:, 1].max() + hw + 1))
        yy, xx = np.mgrid[y0:y1, x0:x1]
        px, py = xx + 0.5, yy + 0.5
        d = np.full(px.shape, 1e9)
        for i in range(len(pts) - 1):
            ax, ay = pts[i]; bx, by = pts[i + 1]
            vx, vy = bx - ax, by - ay
            L2 = vx * vx + vy * vy
            t = np.clip(((px - ax) * vx + (py - ay) * vy) / L2, 0, 1) if L2 > 1e-9 else 0
            dd = np.hypot(px - (ax + vx * t), py - (ay + vy * t))
            d = np.minimum(d, dd)
        cov = np.clip(hw - d + 0.5, 0, 1)
        if width < 1:
            cov *= width
        self._blend(x0, y0, cov, c)

    def quad(self, p0, p1, p2, width, c, n=10):
        ts = np.linspace(0, 1, n)
        pts = [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in ts]
        self.polyline(pts, width, c)

    def disc(self, cx, cy, rad, c, sx=1.0, sy=1.0, rot=0.0):
        R = rad * max(sx, sy) + 2
        x0, x1 = int(cx - R), int(cx + R) + 1
        y0, y1 = int(cy - R), int(cy + R) + 1
        yy, xx = np.mgrid[y0:y1, x0:x1]
        dx, dy = xx + 0.5 - cx, yy + 0.5 - cy
        cr, sr = math.cos(rot), math.sin(rot)
        u, v = (dx * cr + dy * sr) / sx, (-dx * sr + dy * cr) / sy
        d = np.hypot(u, v)
        cov = np.clip(rad - d + 0.5, 0, 1)
        self._blend(x0, y0, cov, c)

    def ellipse_stroke(self, cx, cy, rx, ry, rot, a0, a1, width, c, n=28):
        cr, sr = math.cos(rot), math.sin(rot)
        pts = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            x, y = math.cos(a) * rx, math.sin(a) * ry
            pts.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
        self.polyline(pts, width, c)

    def rect_stroke(self, w, c):
        n = self.n
        col, a = parse_rgba(c)
        t = w / 2
        d = np.minimum(np.minimum(self.xx, n - self.xx), np.minimum(self.yy, n - self.yy))
        cov = np.clip(t - d + 0.5, 0, 1)[..., None] * a
        self.px = self.px * (1 - cov) + col * cov

    def vgrad(self, stops):
        n = self.n
        y = self.yy[:, :1] / n
        for k in range(len(stops) - 1):
            pass
        # piecewise linear in y of rgba
        out_c = np.zeros((n, 1, 3)); out_a = np.zeros((n, 1, 1))
        ys = [s[0] for s in stops]
        for i in range(n):
            t = (i + 0.5) / n
            j = 0
            while j < len(ys) - 2 and t > ys[j + 1]:
                j += 1
            k = min(1, max(0, (t - ys[j]) / max(1e-9, ys[j + 1] - ys[j])))
            c0, a0 = parse_rgba(stops[j][1]); c1, a1 = parse_rgba(stops[j + 1][1])
            out_c[i, 0] = c0 + (c1 - c0) * k
            out_a[i, 0, 0] = a0 + (a1 - a0) * k
        self.px = self.px * (1 - out_a) + out_c * out_a

    def save(self, path, alpha=None):
        a = np.clip(self.px, 0, 1)
        img = (a * 255 + 0.5).astype(np.uint8)
        if alpha is not None:
            img = np.dstack([img, (np.clip(alpha, 0, 1) * 255 + 0.5).astype(np.uint8)])
            Image.fromarray(img, 'RGBA').save(path)
        else:
            Image.fromarray(img, 'RGB').save(path)


def paint(hexs, k):
    seed = (int(hexs[1:], 16) ^ (ord(k[0]) * 7919 + len(k))) & 0xFFFFFFFF
    r = rng(seed)
    h, s, l = hex_hsl(hexs)
    col = lambda dh, ds, dl, a: hsla(h + dh, s + ds, l + dl, a)
    x = Canvas(N)
    x.fill(col(0, 0, 0, 1))
    f = N / 128

    def strokes(n, ln, w, jit, ang, spread=0.9):
        for _ in range(n):
            px, py = r() * N, r() * N
            a = ang + (r() - 0.5) * spread
            L = ln * f * (0.5 + r())
            ex, ey = px + math.cos(a) * L, py + math.sin(a) * L
            c = col((r() - 0.5) * jit, (r() - 0.5) * 12, (r() - 0.5) * 2 * jit, 0.16 + r() * 0.3)
            lw = w * f * (0.5 + r())
            cx = (px + ex) / 2 + (r() - 0.5) * 10 * f
            cy = (py + ey) / 2 + (r() - 0.5) * 10 * f
            x.quad((px, py), (cx, cy), (ex, ey), lw, c)

    def line(x1, y1, x2, y2, c, w):
        x.polyline([(x1 * f, y1 * f), (x2 * f, y2 * f)], w * f, c)

    def dot(px, py, rad, c):
        x.disc(px, py, rad * f, c)

    ink, shine = 'rgba(45,28,30,.5)', 'rgba(255,246,222,.3)'
    if k == 'grass':
        strokes(300, 9, 2.6, 16, -math.pi / 2, 0.7)
        for _ in range(10):
            dot(r() * N, r() * N, 1.6, '#f3dd6f' if r() < 0.5 else '#f6f1e4')
        return x
    if k == 'water':
        strokes(160, 22, 4, 8, 0, 0.25)
        for _ in range(18):
            px, py = r() * N, r() * N
            x.ellipse_stroke(px, py, (6 + r() * 8) * f, (2 + r() * 2) * f, 0, 0, math.pi, 1.6 * f, 'rgba(255,255,255,.35)')
        return x
    if k == 'dirt':
        strokes(170, 18, 6, 10, 0, 0.5)
        for _ in range(26):
            px, py, rr = r() * N, r() * N, 1 + r() * 2.4
            dot(px, py, rr, col(0, -12, 16 if r() < 0.5 else -16, 0.75))
        return x
    if k == 'rings':
        x.wrap = False
        for i in range(9):
            jx = (r() - 0.5) * 3 * f
            x.ellipse_stroke(N / 2 + jx, N / 2, (6 + i * 7) * f, (6 + i * 7) * f, 0, 0, 2 * math.pi, 2.2 * f, col(0, 0, -14 if i % 2 else 6, 0.55), 40)
        x.ellipse_stroke(N / 2, N / 2, 62 * f, 62 * f, 0, 0, 2 * math.pi, 10 * f, 'rgba(70,40,25,.8)', 48)
        return x
    strokes(80, 26, 7, 13, math.pi / 2 if k in ('wood', 'cloth', 'bark', 'thatch') else -0.5)
    if k == 'stone':
        y, row = 0, 0
        while y < 128:
            line(0, y, 128, y, ink, 2.5); line(0, y + 3, 128, y + 3, shine, 2)
            bx = row % 2 * 16
            while bx < 128:
                line(bx, y, bx, y + 21, ink, 2.5); bx += 32
            y += 21; row += 1
    elif k == 'wood':
        for px in range(0, 128, 32):
            line(px, 0, px, 128, ink, 2.5)
        for i in range(10):
            px = r() * N
            pts = []
            yv = 0.0
            while yv <= N + 0.01:
                pts.append((px + math.sin(yv / f * 0.08 + i) * 3 * f, yv)); yv += 16 * f
            x.polyline(pts, 1.2 * f, col(0, 0, -14, 0.45))
    elif k == 'roof':
        y, row = 8, 0
        while y < 128:
            line(0, y, 128, y, ink, 2)
            px = row % 2 * 8
            while px < 136:
                x.ellipse_stroke(px * f, (y - 8) * f, 7 * f, 7 * f, 0, 0.2, math.pi - 0.2, 2 * f, shine, 12)
                px += 16
            y += 16; row += 1
    elif k == 'metal':
        x.wrap = False
        line(-10, 110, 120, -10, 'rgba(255,255,255,.55)', 10); line(30, 135, 140, 30, 'rgba(255,255,255,.3)', 5)
        dot(40 * f, 40 * f, 7, 'rgba(255,255,255,.5)')
        x.wrap = True
    elif k == 'cloth':
        for _ in range(5):
            px = r() * 128
            line(px, 0, px + (r() - 0.5) * 20, 128, col(0, 0, -16, 0.35), 5 + r() * 5)
    elif k == 'leaf':
        for _ in range(26):
            px, py, rr = r() * N, r() * N, 5 + r() * 9
            dot(px, py, rr, col((r() - 0.5) * 16, 0, (r() - 0.4) * 24, 0.5))
    elif k == 'thatch':
        strokes(160, 16, 2.2, 22, math.pi / 2, 0.35)
        for y in range(30, 128, 42):
            line(0, y, 128, y + (r() - 0.5) * 6, ink, 3)
    elif k == 'bark':
        for i in range(14):
            px = r() * N
            c = col(0, -10, -26, 0.55)
            lw = (1.5 + r() * 2.5) * f
            pts = []
            yv = 0.0
            while yv <= N + 0.01:
                pts.append((px + math.sin(yv / f * 0.1 + i * 2) * 4 * f, yv)); yv += 12 * f
            x.polyline(pts, lw, c)
        for _ in range(12):
            px, py = r() * 128, r() * 128
            line(px, py, px + 6 + r() * 10, py + (r() - 0.5) * 3, 'rgba(40,26,24,.55)', 2.2)
    elif k == 'cobble':
        for i in range(26):
            px = (i % 5) * 26 + (i // 5 % 2) * 13 + (r() - 0.5) * 6
            py = (i // 5) * 26 + 6 + (r() - 0.5) * 6
            rw, rh = 10 + r() * 3, 8 + r() * 3
            fc = col((r() - 0.5) * 10, (r() - 0.5) * 10, (r() - 0.5) * 18, 1)
            rot = r() * 0.5
            x.disc(px * f, py * f, 1.0, ink, rw * f + 1.2 * f, rh * f + 1.2 * f, rot)
            x.disc(px * f, py * f, 1.0, fc, rw * f, rh * f, rot)
            x.ellipse_stroke(px * f, py * f, rw * 0.7 * f, rh * 0.6 * f, 0, math.pi * 1.1, math.pi * 1.7, 2 * f, shine, 10)
    elif k == 'skin':
        dot(64 * f, 70 * f, 30, col(-8, 8, -6, 0.25))
    x.vgrad([(0, 'rgba(255,236,196,.45)'), (0.4, 'rgba(255,236,196,0)'), (0.6, 'rgba(48,22,44,0)'), (1, 'rgba(48,22,44,.5)')])
    if k not in ('leaf', 'skin', 'bark', 'thatch', 'cobble'):
        x.rect_stroke(8 * f, 'rgba(40,22,28,.32)')
    return x


def sprites():
    n = 128
    yy, xx = np.mgrid[0:n, 0:n]
    d = np.hypot(xx + 0.5 - n / 2, yy + 0.5 - n / 2) / (n / 2)
    # soft glow: a bright core fading out
    a = np.clip(1 - d, 0, 1) ** 2.2
    c = Canvas(n); c.px[:] = 1
    c.save(os.path.join(OUT, 'glow.png'), a)
    # blob shadow (lane3d: radial gradient .62 -> .32 -> 0)
    a = np.interp(d, [0, 0.5, 1], [0.62, 0.32, 0])
    c = Canvas(n); c.px[:] = np.array([30, 20, 25]) / 255
    c.save(os.path.join(OUT, 'blob.png'), a)
    # smoke puff: lumpy painted cloud, lighter on top
    r = rng(4242)
    acc = np.zeros((n, n))
    for _ in range(9):
        cx, cy, rr = n / 2 + (r() - 0.5) * n * 0.36, n / 2 + (r() - 0.5) * n * 0.3, n * (0.16 + r() * 0.12)
        dd = np.hypot(xx + 0.5 - cx, yy + 0.5 - cy) / rr
        acc = np.maximum(acc, np.clip(1 - dd, 0, 1) ** 0.6)
    shade = 0.75 + 0.35 * (1 - (yy / n))
    c = Canvas(n); c.px[:] = 1; c.px *= shade[..., None]
    c.save(os.path.join(OUT, 'puff.png'), np.clip(acc * 1.15, 0, 1) * np.clip(1.1 - d, 0, 1))
    # a painted ring (selection, shields, bursts): soft inner edge, crisp outer edge
    a = np.clip((d - 0.82) / 0.1, 0, 1) * np.clip((1 - d) * 40, 0, 1)
    c = Canvas(n); c.px[:] = 1
    c.save(os.path.join(OUT, 'ring.png'), a)
    # a scorched / poisoned ground patch for fire zones: ragged disc
    r = rng(777)
    acc = np.zeros((n, n))
    for _ in range(14):
        cx, cy, rr = n / 2 + (r() - 0.5) * n * 0.4, n / 2 + (r() - 0.5) * n * 0.4, n * (0.12 + r() * 0.14)
        dd = np.hypot(xx + 0.5 - cx, yy + 0.5 - cy) / rr
        acc = np.maximum(acc, np.clip(1 - dd, 0, 1) ** 0.5)
    c = Canvas(n); c.px[:] = 1
    c.save(os.path.join(OUT, 'patch.png'), acc * np.clip(1.05 - d, 0, 1))


def main():
    os.makedirs(os.path.join(OUT, 'paint'), exist_ok=True)
    lst = os.path.join(OUT, 'paints.txt')
    jobs = []
    for ln in open(lst):
        parts = ln.split()
        if len(parts) >= 2 and parts[0].startswith('#') and len(parts[0]) == 7:
            jobs.append((parts[0].lower(), parts[1]))
    only = set(sys.argv[1:])
    for hx, kd in sorted(set(jobs)):
        name = '%s_%s.png' % (hx[1:], kd)
        path = os.path.join(OUT, 'paint', name)
        if only and name not in only and hx not in only:
            continue
        if os.path.exists(path) and not only:
            continue
        paint(hx, kd).save(path)
        print('painted', name)
    sprites()


if __name__ == '__main__':
    main()
