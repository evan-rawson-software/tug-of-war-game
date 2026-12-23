#!/usr/bin/env python3
"""Paints the marks big attacks leave on the lane (battle_scars.gd): original art, made here (numpy and Pillow, no network).

Writes godot/battle/textures/scars/, each a sheet of 4 x 3 cells of 512 pixels, in battle_scars.gd's order:
  0-1 scorch, 2-3 crater, 4-5 pit, 6-7 ice, 8-9 lightning burn, 10 gash (runs along x), 11 the Warlord's cleave
  scars.png  the paint. Alpha: how much it covers
  relief.png R and G: which way the ground leans there (0.5 is flat; x right, y down the picture), B: where it glows
             while it is fresh, A: how long a spot lasts as the mark fades (the crumbs go first, the deep parts last)

Run: python3 -I godot/battle/tools/paint_scars.py
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures', 'scars')
N = 512
Y, X = np.mgrid[0:N, 0:N]
X = (X + .5) / N * 2 - 1
Y = (Y + .5) / N * 2 - 1
R = np.hypot(X, Y)
T = np.arctan2(Y, X)


def hexc(s):
    n = int(s[1:], 16)
    return np.array([n >> 16 & 255, n >> 8 & 255, n & 255]) / 255


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def grid(rs, gx, gy, wrapx=False):
    g = rs.random((gy + 2, gx + 2))
    if wrapx: g[:, gx:] = g[:, :2]
    return g


def sample(g, u, v):
    i = np.floor(u).astype(int); j = np.floor(v).astype(int)
    fu = u - i; fv = v - j
    fu = fu * fu * (3 - 2 * fu); fv = fv * fv * (3 - 2 * fv)
    i = np.clip(i, 0, g.shape[1] - 2); j = np.clip(j, 0, g.shape[0] - 2)
    return (g[j, i] * (1 - fu) + g[j, i + 1] * fu) * (1 - fv) + (g[j + 1, i] * (1 - fu) + g[j + 1, i + 1] * fu) * fv


def fbm(rs, cells, octaves=4):
    out = 0; amp = 1; tot = 0
    for o in range(octaves):
        c = cells * 2 ** o
        out = out + amp * sample(grid(rs, c, c), (X + 1) / 2 * c, (Y + 1) / 2 * c)
        tot += amp; amp *= .55
    return out / tot


def rays(rs, n, along=2):
    """noise that streaks outward from the middle: n streaks round, `along` changes from middle to rim"""
    return sample(grid(rs, n, along, True), (T / math.tau % 1) * n, np.clip(R, 0, .999) * along)


def voronoi(rs, pts):
    d = np.stack([np.hypot(X - p[0], Y - p[1]) for p in pts])
    o = np.sort(d, 0)
    return np.argmin(d, 0), o[1] - o[0]


def lines(segs, soft=.6):
    """segs: [(x0, y0, x1, y1, width in pixels)] -> 0..1"""
    k = 3
    im = Image.new('L', (N * k, N * k), 0); d = ImageDraw.Draw(im)
    f = lambda a: (a + 1) / 2 * N * k
    for x0, y0, x1, y1, w in segs:
        d.line([f(x0), f(y0), f(x1), f(y1)], fill=255, width=max(1, round(w * k)))
        r = w * k / 2
        d.ellipse([f(x1) - r, f(y1) - r, f(x1) + r, f(y1) + r], fill=255)
    im = im.resize((N, N), Image.LANCZOS).filter(ImageFilter.GaussianBlur(soft))
    return np.asarray(im) / 255.


def blur(a, r):
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))) / 255.


def crack(rs, x, y, ang, ln, w, segs, wob=.35, fork=.16, step=.045):
    """a jagged crack that thins as it runs, forking now and then"""
    at = 0.; a = ang
    while at < ln:
        a += rs.normal(0, wob) * .7 + (ang - a) * .35
        s = step * rs.uniform(.6, 1.4)
        x1 = x + math.cos(a) * s; y1 = y + math.sin(a) * s
        ww = w * (1 - at / ln) ** .7
        if max(abs(x1), abs(y1)) > .97: return
        segs.append((x, y, x1, y1, max(.8, ww)))
        if rs.random() < fork and ln - at > .15:
            crack(rs, x1, y1, a + rs.choice([-1, 1]) * rs.uniform(.45, 1.0), (ln - at) * rs.uniform(.35, .65), ww * .7, segs, wob, fork * .7, step)
        x, y = x1, y1; at += s


def over(c, a, col, k):
    """paint colour col with strength k over (c, a)"""
    k = np.clip(k, 0, 1)[..., None]
    a0 = a[..., None]
    na = k + a0 * (1 - k)
    c = np.where(na > 1e-5, (np.asarray(col) * k + c * a0 * (1 - k)) / np.maximum(na, 1e-5), c)
    return c, na[..., 0]


def lean(h, k):
    gy, gx = np.gradient(h)
    return np.clip(-gx * k, -1, 1), np.clip(-gy * k, -1, 1)


def new(base):
    return np.ones((N, N, 3)) * hexc(base), np.zeros((N, N))


RIM = ss(1.0, .9, np.maximum(R, 0))      # nothing reaches the cell's edge


def scorch(rs):
    n = fbm(rs, 5); f = fbm(rs, 18, 3)
    edge = .50 + .20 * (rays(rs, 11) - .5) + .30 * (n - .5)
    c, a = new('#2a201b')
    # the soot thrown outward, then the burnt ground, black in a ring round a floor of grey ash
    st = ss(.42, .85, rays(rs, 38, 3)) * ss(.98, .45, R + .25 * (f - .5))
    c, a = over(c, a, hexc('#3a2c22'), .62 * st)
    c, a = over(c, a, hexc('#3d2f26'), .80 * ss(edge + .24, edge - .05, R + .18 * (f - .5)))
    c, a = over(c, a, hexc('#231b17'), .86 * ss(edge + .06, edge - .14, R + .22 * (f - .5)))
    ash = ss(edge - .16, edge - .40, R + .45 * (n - .5)) * ss(.36, .62, f)
    c, a = over(c, a, hexc('#7c7168'), .70 * ash)
    pts = rs.uniform(-.7, .7, (46, 2)); _, e = voronoi(rs, pts)
    ck = ss(.030, .006, e + .02 * (f - .5)) * ss(edge + .02, edge - .16, R)
    c, a = over(c, a, hexc('#0b0807'), .8 * ck)
    heat = np.clip(ck * 1.0 + ss(.70, .80, f) * ss(edge + .05, edge - .1, R) * .8, 0, 1)
    h = blur(1 - ck, 1.6) * .5 + f * .25 - .35 * ss(edge, 0, R)
    return c, a * RIM, lean(h, 7), heat, ss(1.0, .1, R) * .6 + .4 * n


def crater(rs):
    # paving smashed into tilted plates round a punched-in middle, cracks running out between them
    n = fbm(rs, 5); f = fbm(rs, 22, 3)
    pts = []
    for ring, k in ((.13, 4), (.30, 9), (.50, 13), (.74, 17), (1.0, 20)):
        o = rs.uniform(0, 6)
        for i in range(k):
            t = o + (i + rs.uniform(-.28, .28)) / k * math.tau; r = ring * rs.uniform(.86, 1.14)
            pts.append((math.cos(t) * r, math.sin(t) * r))
    who, e = voronoi(rs, pts)
    e = e + .016 * (f - .5)
    reach = .66 + .22 * (rays(rs, 9) - .5)
    broken = ss(reach + .12, reach - .16, R + .25 * (f - .5))
    keep = np.array([rs.random() for _ in pts])[who]                        # how whole each plate is
    pr = np.hypot(*np.array(pts).T)[who]
    plate = (pr < reach - .04 + .16 * keep).astype(float)
    segs = []
    k = 9
    for i in range(k):
        t = (i + rs.uniform(-.3, .3)) / k * math.tau
        crack(rs, math.cos(t) * .22, math.sin(t) * .22, t, rs.uniform(.5, .76), rs.uniform(5, 9), segs, .3)
    cr = lines(segs)
    gap = ss(.018 + .050 * fbm(rs, 7, 2), .004, e) * plate * (.25 + .75 * broken)
    # some plates near the middle are gone, a dark hole in their place
    gone = np.array([rs.random() < .55 * ss(.62, .2, np.hypot(*p)) for p in pts])[who] * ss(.012, .03, e) * plate
    c, a = new('#4b3b2e')
    c, a = over(c, a, hexc('#6a5441'), .42 * ss(1.0, .5, R + .3 * (n - .5)) * ss(.40, .60, f))      # dust
    tone = np.array([rs.uniform(-.13, .13) for _ in pts])[who]
    col = hexc('#7c6d5c') * (1 + tone[..., None] * 1.6) * (.86 + .28 * f[..., None])
    c, a = over(c, a, col, .80 * plate * broken * ss(.02, .05, e))
    c, a = over(c, a, hexc('#3a2c23') * (.8 + .4 * f[..., None]), .9 * gone)
    c, a = over(c, a, hexc('#2a1f19'), .92 * gap)
    c, a = over(c, a, hexc('#241a15'), .90 * cr)
    c, a = over(c, a, hexc('#33271f'), .88 * ss(.40, .16, R + .30 * (n - .5)))                       # the punched-in middle
    c, a = over(c, a, hexc('#5a4635'), .55 * ss(.24, .05, R + .2 * (f - .5)))
    tx = np.array([rs.uniform(-.55, .55) for _ in pts])[who]; ty = np.array([rs.uniform(-.55, .55) for _ in pts])[who]
    # the plates lean in toward the middle, each its own way
    lx = (-np.cos(T) * .45 + tx * .8) * plate * broken; ly = (-np.sin(T) * .45 + ty * .8) * plate * broken
    h = blur(1 - np.maximum(gap, cr), 1.2)
    gx, gy = lean(h, 5); bowl = ss(.34, .20, R) * ss(.0, .12, R)
    lx = np.clip(lx + gx + np.cos(T) * -.5 * bowl, -1, 1); ly = np.clip(ly + gy + np.sin(T) * -.5 * bowl, -1, 1)
    return c, a * RIM, (lx, ly), np.zeros((N, N)), np.clip(.95 - .75 * R + .35 * (keep - .5) + .3 * cr, 0, 1)


def pit(rs):
    # a shell's hole: a bowl, a lip of fresh earth, clods and streaks thrown out
    n = fbm(rs, 5); f = fbm(rs, 20, 3)
    r = R * (1 + .30 * (n - .5) + .16 * (rays(rs, 13) - .5))
    c, a = new('#5b4633')
    st = ss(.45, .80, rays(rs, 30, 3)) * ss(1.0, .5, R + .2 * (f - .5)) * ss(.3, .5, R)
    c, a = over(c, a, hexc('#54463a'), .75 * st)
    c, a = over(c, a, hexc('#74604a') * (.8 + .4 * f[..., None]), .92 * ss(.70, .54, r + .22 * (f - .5)))
    c, a = over(c, a, hexc('#33251b') * (.8 + .4 * f[..., None]), .95 * ss(.46, .32, r))
    c, a = over(c, a, hexc('#1f1713'), .7 * ss(.30, .08, r))
    h = -1.0 * ss(.46, .10, r) + .42 * np.exp(-((r - .52) / .10) ** 2) + .10 * (f - .5) * ss(.8, .5, r)
    for _ in range(26):
        t = rs.uniform(0, math.tau); q = rs.uniform(.55, .92); s = rs.uniform(.012, .038) * (1.25 - q * .5)
        d = np.hypot(X - math.cos(t) * q, Y - math.sin(t) * q) * (1 + .5 * (f - .5))
        b = ss(s, s * .55, d)
        c, a = over(c, a, hexc('#65533f') * rs.uniform(.75, 1.2), .95 * b)
        h = h + .25 * ss(s, 0, d)
    return c, a * RIM, lean(h, 11), np.zeros((N, N)), np.clip(1.0 - .8 * R + .4 * (n - .5), 0, 1)


def ice(rs):
    # frozen ground: shards of pale ice, white where they split, a rim of frost needles
    n = fbm(rs, 5); f = fbm(rs, 24, 3)
    edge = .58 + .26 * (n - .5) + .14 * (rays(rs, 15) - .5)
    need = ss(.40, .72, rays(rs, 74, 2)) * ss(edge + .34, edge - .04, R)
    pts = rs.uniform(-.95, .95, (38, 2)); who, e = voronoi(rs, pts)
    body = ss(edge + .03, edge - .06, R + .10 * (f - .5))
    c, a = new('#cfe6f2')
    c, a = over(c, a, hexc('#dcecf4'), .60 * need)
    tone = np.array([rs.random() for _ in pts])[who][..., None]
    col = hexc('#6f9fc8') * (1 - tone) + hexc('#a6cdea') * tone
    c, a = over(c, a, col * (.92 + .16 * f[..., None]), .74 * body)
    c, a = over(c, a, hexc('#5c86a6'), .35 * body * ss(edge - .1, edge - .5, R + .3 * (n - .5)))
    segs = []
    for i in range(6):
        t = (i + rs.uniform(-.3, .3)) / 6 * math.tau
        crack(rs, 0, 0, t, rs.uniform(.35, .6), 4.0, segs, .25, .2)
    v = np.maximum(ss(.020, .004, e) * .8, lines(segs)) * body
    c, a = over(c, a, hexc('#f4fbff'), .85 * v)
    c, a = over(c, a, hexc('#eef7fc'), .55 * body * ss(.54, .70, f) * ss(edge - .3, edge, R))
    tx = np.array([rs.uniform(-.35, .35) for _ in pts])[who]; ty = np.array([rs.uniform(-.35, .35) for _ in pts])[who]
    return c, a * RIM, (tx * body, ty * body), np.zeros((N, N)), np.clip(1.0 - .75 * R + .3 * (tone[..., 0] - .5), 0, 1)


def bolt(rs):
    # a lightning strike: burns forking outward like roots from a small burnt middle
    n = fbm(rs, 6); f = fbm(rs, 22, 3)
    segs = []
    for i in range(7):
        t = (i + rs.uniform(-.32, .32)) / 7 * math.tau
        crack(rs, math.cos(t) * .05, math.sin(t) * .05, t, rs.uniform(.62, .92), rs.uniform(7, 11), segs, .55, .34, .04)
    fine = lines(segs, .7); wide = blur(fine, 7); halo = blur(fine, 18)
    c, a = new('#241b1a')
    c, a = over(c, a, hexc('#4a3b33'), np.clip(halo * 1.5, 0, .55))
    c, a = over(c, a, hexc('#2b2020'), np.clip(wide * 1.6, 0, .85))
    c, a = over(c, a, hexc('#161011'), .92 * ss(.26, .10, R + .22 * (f - .5)))
    c, a = over(c, a, hexc('#120d0f'), .95 * fine)
    core = lines([(p[0], p[1], p[2], p[3], p[4] * .26) for p in segs if p[4] > 4], .5)
    c, a = over(c, a, hexc('#a79db4'), .55 * core)      # the ground melted to glass
    heat = np.clip(fine * .9 + ss(.20, .05, R), 0, 1)
    return c, a * RIM, lean(1 - blur(fine, 1.5), 5), heat, np.clip(1.0 - .8 * R + .3 * (n - .5), 0, 1)


def gash(rs):
    # a lance's furrow along x: it bites in on the left, digs deepest at the right, earth thrown up on both sides
    n = fbm(rs, 5); f = fbm(rs, 20, 3)
    mid = .10 * (sample(grid(rs, 5, 1), (X + 1) / 2 * 5, X * 0) - .5) + .03 * (sample(grid(rs, 16, 1), (X + 1) / 2 * 16, X * 0) - .5)
    w = .015 + .135 * ss(-.92, .45, X) * ss(.80, .50, X) * (.85 + .5 * (f - .5))
    d = np.abs(Y - mid) / np.maximum(w, 1e-3)
    on = ss(-.93, -.75, X) * ss(.86, .72, X)
    c, a = new('#3a2f38')
    stain = ss(.42, .0, np.abs(Y - mid) + .30 * (n - .5)) * ss(-.9, .1, X) * ss(.98, .6, X + .2 * (n - .5))
    c, a = over(c, a, hexc('#2c2433'), .62 * stain)
    c, a = over(c, a, hexc('#685848') * (.8 + .4 * f[..., None]), .9 * ss(2.4, 1.5, d + 1.1 * (f - .5)) * on)
    c, a = over(c, a, hexc('#1a1319'), .96 * ss(1.15, .75, d) * on)
    segs = []
    for i in range(5):
        x = rs.uniform(.05, .6); s = rs.choice([-1, 1])
        crack(rs, x, s * .08, s * rs.uniform(.5, 1.0), rs.uniform(.2, .42), 5, segs, .35)
    for i in range(4): crack(rs, .66, 0, rs.uniform(-.7, .7), rs.uniform(.15, .28), 6, segs, .35)
    cr = lines(segs); c, a = over(c, a, hexc('#1a1319'), .9 * cr)
    h = -.9 * ss(1.3, .2, d) * on + .4 * np.exp(-((d - 1.6) / .5) ** 2) * on - .4 * blur(cr, 1)
    heat = np.clip(ss(.55, .1, d) * on * .7 + cr * .35, 0, 1)
    return c, a * RIM, lean(h, 9), heat, np.clip(.45 + .5 * ss(-1, .5, X) - .5 * np.abs(Y) + .25 * (n - .5), 0, 1)


def cleave(rs):
    # the Ashen Warlord's blow: a burning crescent hacked through broken paving
    c, a, (lx, ly), _, last = crater(rs)
    n = fbm(rs, 5); f = fbm(rs, 20, 3)
    cx = -.62; q = np.hypot(X - cx, Y); t = np.arctan2(Y, X - cx)
    arc = ss(.84, .60, np.abs(t))
    w = .012 + .060 * arc * (.8 + .6 * (f - .5))
    d = np.abs(q - .74 - .05 * (n - .5)) / w
    soot = ss(.40, .02, np.abs(q - .72) + .34 * (n - .5)) * ss(1.05, .55, np.abs(t))
    c, a = over(c, a, hexc('#1c1512'), .84 * soot)
    c, a = over(c, a, hexc('#0b0706'), .97 * ss(1.2, .8, d) * arc)
    segs = []
    for i in range(9):
        tt = rs.uniform(-.62, .62); s = rs.choice([-1, 1])
        crack(rs, cx + math.cos(tt) * .74, math.sin(tt) * .74, tt + (0 if s > 0 else math.pi) + rs.uniform(-.4, .4), rs.uniform(.18, .40), 6, segs, .35)
    cr = lines(segs); c, a = over(c, a, hexc('#0d0807'), .92 * cr)
    heat = np.clip(ss(1.0, .3, d) * arc + cr * .8 + ss(.68, .78, f) * soot * .5, 0, 1)
    gx, gy = lean(-ss(1.6, .3, d) * arc, 7)
    return c, a * RIM, (np.clip(lx * .7 + gx, -1, 1), np.clip(ly * .7 + gy, -1, 1)), heat, np.clip(last * .6 + .5 * soot, 0, 1)


CELLS = [(scorch, 1), (scorch, 2), (crater, 3), (crater, 14), (pit, 5), (pit, 6), (ice, 7), (ice, 8), (bolt, 9), (bolt, 10), (gash, 11), (cleave, 12)]


def main():
    os.makedirs(OUT, exist_ok=True)
    paint = np.zeros((N * 3, N * 4, 4)); relief = np.zeros((N * 3, N * 4, 4))
    for i, (fn, seed) in enumerate(CELLS):
        c, a, (lx, ly), heat, last = fn(np.random.default_rng(seed))
        s = np.s_[i // 4 * N:(i // 4 + 1) * N, i % 4 * N:(i % 4 + 1) * N]
        paint[s] = np.dstack([c, a]); relief[s] = np.dstack([lx * .5 + .5, ly * .5 + .5, heat, np.clip(last, 0, 1)])
    for name, im in (('scars', paint), ('relief', relief)):
        Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(os.path.join(OUT, name + '.png'), optimize=True)


if __name__ == '__main__':
    main()
