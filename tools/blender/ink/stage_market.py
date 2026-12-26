"""stage_market.py: the market. Three stalls that are nobody's twins (a long one under a striped cloth, a round one under a pointed canopy, a wagon that folds open), a hand cart, a well."""
from stage_common import *
PAL_ = dict(PAL_, flesh=['#b8503f', '#7c2f33', '#381722'], skin=['#3f8a86', '#275a63', '#142a38'], skinD=['#7a5a9a', '#4c3868', '#231a38'], bone=['#efe3c8', '#ab9c92', '#4a3f4c'])

def post(x, y, h, r=.075, lean=0.): T(loft([ring(V((x + lean * t + .02 * S(t * 7), y, h * t)), r * k, None, 6, phase=x) for t, k in ((0, 1.15), (.5, .95), (1, .9))], (True, True), 0), 'wood', 1.2)
def counter(w, d, h, y=0., front='wood'):
    """A counter of boards, its front hung with planks of odd lengths."""
    n = int(w / .34)
    for i in range(n): x = -w / 2 + w * (i + .5) / n; plank((x, y - d / 2, .05 + rg.random() * .06), (x, y - d / 2, h - .05), w / n * .94, .05, front, .9, (0, -1, 0))
    for s in (-1, 1): plank((s * w / 2, y, .06), (s * w / 2, y, h - .05), d * .9, .05, 'wood', .9, (s, 0, 0))
    raw([V((x, yy, .04)) for x, yy in ((-w / 2, y - d / 2 + .03), (w / 2, y - d / 2 + .03), (w / 2, y + d / 2), (-w / 2, y + d / 2))], [(0, 1, 2, 3)], 'ink', 0., None, UP)
    for i, (a, b) in enumerate(((-.5, -.17), (-.16, .18), (.19, .5))): plank((-w / 2 - .14, y + a * d + d * .165, h), (w / 2 + .12, y + a * d + d * .165, h + J(.01)), d / 3 * .97, .08, 'wood', 1.1)
def jar(c, r, h, pal, cap='wood'): lathe(c, [(r * .6, 0), (r, h * .30), (r * .95, h * .55), (r * .5, h * .80), (r * .62, h * .92)], pal, 8, .8, smooth=20); lathe(V(c) + UP * h * .90, [(r * .5, 0), (r * .42, h * .14)], cap, 7, .5)
def bolt_of(c, r, L, pal, a=0.):
    """A roll of cloth."""
    d = V((C(a), S(a), 0)); s = d.cross(UP); n = 8; f = lambda t, k: [V(c) + d * t + (s * C(2 * pi * i / n) + UP * S(2 * pi * i / n)) * r * k for i in range(n)]; T(loft([f(-L / 2, .92), f(-L / 2 + .03, 1.), f(L / 2 - .03, 1.), f(L / 2, .92)], (True, True), 0), pal, .9)
    for e in (-1, 1): raw([V(c) + d * e * (L / 2 + .003) + (s * C(2 * pi * i / n) + UP * S(2 * pi * i / n)) * r * .35 for i in range(n)], [tuple(range(n))], 'ink', 0., None, d * e)
def basket(c, r, h, what, seed):
    lathe(c, [(r * .72, 0), (r, h), (r * .9, h), (r * .8, h * .75)], 'hide', 9, 1., back=('ink', lambda p: p.normal.z > .8)); q = random.Random(seed)
    for i in range(9): a = i * 2.4; k = sqrt((i + .5) / 9) * .72; T(prism_ball(V(c) + V((r * k * C(a), r * k * S(a), h * .82 + (1 - k) * r * .45)), r * .30 * q.uniform(.85, 1.1)), what, .6)
def prism_ball(c, r, n=7): return loft([ring(c + UP * r * S(t), r * C(t), None, n, phase=t) for t in (-1.2, -.5, .3, 1.0)], (True, True), 30)
def valance(P, n, drop, pals, out):
    """The teeth of an awning: points hung along the line P[0] to P[1]."""
    a, b = V(P[0]), V(P[1]); d = (b - a) / n
    for i in range(n): p, q = a + d * i, a + d * (i + 1); m = (p + q) / 2 + V(out) * .04; T(loft([[p, q, q - UP * drop * .45, m - UP * drop * (1 + J(.12)), p - UP * drop * .45], [v + V(out) * .02 for v in (p, q, q - UP * drop * .45, m - UP * drop, p - UP * drop * .45)]], (True, True), 0), pals[i % len(pals)], .9)
def stall_long(ca='flesh', cb='cloth'):
    """3.4 wide: a cloth in stripes slung from a high back rail to a low front one, sagging; rolls of cloth and jars on the shelf behind."""
    W = 1.7
    for x in (-W, W): post(x, -.75, 2.05, lean=J(.05)); post(x, .75, 2.66, lean=J(.05)); beam((x, -.75, 1.6), (x, .75, 1.7), .045, 'wood', .8)
    beam((-W - .25, -.75, 2.03), (W + .3, -.75, 2.05), .05, 'wood', .9); beam((-W - .25, .75, 2.66), (W + .25, .75, 2.67), .055, 'wood', .9)
    n = 8
    for i in range(n):
        x0, x1 = mix(-W - .22, W + .22, i / n), mix(-W - .22, W + .22, (i + 1) / n); f = lambda u, v, x0=x0, x1=x1: V((mix(x0, x1, u), mix(.86, -1.02, v), mix(2.86, 2.16, v) - .20 * S(v * pi) + .05 * S(mix(x0, x1, u) * 1.9 + 1.))); sheet(f, 2, 6, .016, ca if i % 2 else cb, 'clothD', 1.2, 35, ref=(0, 0, 0))
    valance(((-W - .22, -1.03, 2.18), (W + .22, -1.03, 2.18)), n, .40, (cb, ca), (0, -1, 0))
    counter(3.3, .95, .92, -.25)
    plank((-W, .62, 1.25), (W, .62, 1.28), .36, .05, 'wood', .9); plank((-W, .62, 1.80), (W, .62, 1.82), .30, .05, 'wood', .8)
    for i, p in enumerate(('skin', 'clothD', 'flesh', 'skinD', 'cloth')): bolt_of((-1.25 + i * .29 + (0 if i < 3 else -.72), .60, 1.41 + (.23 if i > 2 else 0)), .125, .36, p, pi / 2)
    for i, (x, r, h, p) in enumerate(((.35, .13, .34, 'skin'), (.66, .10, .27, 'bone'), (.94, .14, .36, 'clothD'), (1.27, .11, .30, 'skinD'))): jar((x, .60, 1.30), r, h, p)
    for i, (x, r, h, p) in enumerate(((-1.1, .09, .24, 'bone'), (-.6, .11, .28, 'skinD'), (.1, .10, .25, 'flesh'), (.8, .09, .26, 'skin'))): jar((x, .62, 1.84), r, h, p)
    lantern((-1.35, -.80, 2.05), .75); lantern((1.42, -.80, 2.06), .75)
def stall_round(ca='skin', cb='cloth'):
    """A round one: a pointed canopy on one mast, a ring of counter, baskets of fruit at its foot."""
    n = 10; R = 1.75; top = V((.10, .05, 3.45)); q = lambda i, r, z: V((r * S(2 * pi * i / n), -r * C(2 * pi * i / n), z))
    post(0, 0, 3.4, .10); finial(top + UP * .02, .34, .05, 1)
    for i in range(n):
        def f(u, v, i=i): a = q(i + u, R * v ** 1.25, 0); return V((a.x + top.x * (1 - v), a.y + top.y * (1 - v), mix(3.42, 2.12, v ** .62) - .07 * S(u * pi) * v))
        sheet(f, 3, 6, .016, ca if i % 2 else cb, 'clothD', 1.2, 30, ref=(0, 0, 1)); valance((q(i, R * 1.0, 2.13), q(i + 1, R * 1.0, 2.13)), 2, .32, (cb if i % 2 else ca,), q(i + .5, 1, 0))
        if i % 2 == 0: p = q(i + .5, R * .93, 0); post(p.x, p.y, 2.12, .055)
    m = 7      # the counter: seven sides, open at the back
    for i in range(m):
        a0, a1 = -2.05 + 4.1 * i / m, -2.05 + 4.1 * (i + 1) / m; P = lambda r, a, z: V((r * S(a), -r * C(a), z)); T(loft([[P(.72, a, .84), P(1.32, a, .84), P(1.32, a, .93), P(.72, a, .93)] for a in (a0 + .01, a1 - .01)], (True, True), 0), 'wood', 1.1); T(loft([[P(1.12, a, .04), P(1.22, a, .04), P(1.24, a, .84), P(1.14, a, .84)] for a in (a0 + .015, a1 - .015)], (True, True), 0), 'clothD' if i % 2 else 'hide', 1.)
    for i, (x, y, r, h, w) in enumerate(((-.95, -1.72, .30, .30, 'flesh'), (.62, -1.86, .33, .28, 'brass'), (1.32, -1.42, .26, .34, 'leaf'))): basket((x, y, 0), r, h, w, 5 + i)
    lantern((.72, -1.30, 2.10), .75)
def wheel(c, r, ax=(0, 1, 0), w=.12, spokes=7):
    c = V(c); ax = V(ax).normalized(); X = XX if abs(ax.x) < .5 else YY; Y = ax.cross(X); n = 14; q = lambda rr, z: [c + (X * C(2 * pi * i / n) + Y * S(2 * pi * i / n)) * rr + ax * z for i in range(n)]
    T(loft([q(r * .82, -w / 2), q(r, -w / 2), q(r, w / 2), q(r * .82, w / 2), q(r * .82, -w / 2)], (False, False), 0), 'wood', 1.2); hoop(c, r, w * .7, 'iron', .02, n, ax, .5, 0.)
    for i in range(spokes): a = 2 * pi * i / spokes; d = X * C(a) + Y * S(a); beam(c + d * r * .12, c + d * r * .86, .034, 'wood', .7)
    T(loft([[c + (X * C(2 * pi * i / 7) + Y * S(2 * pi * i / 7)) * rr + ax * z for i in range(7)] for z, rr in ((-w * .9, r * .10), (-w * .7, r * .20), (w * .7, r * .20), (w * .9, r * .10))], (True, True), 0), 'iron', .8)
def wagon():
    """A pedlar's wagon, its side let down for a counter, a bowed roof of shingles, a stovepipe."""
    W, D = 1.55, .75; f = [(-W, -D), (W, -D), (W, D), (-W, D)]
    T(loft([[V((x, y, z)) for x, y in ((-W * k, -D * k), (W * k, -D * k), (W * k, D * k), (-W * k, D * k))] for z, k in ((.55, .94), (.70, 1.), (.78, 1.))], (True, True), 0), 'wood', 1.3)
    T(loft([[V((s * 1.0, y, z)) for y, z in ((D, .78), (D + .05, 2.05), (0, 2.55), (-D - .05, 2.05), (-D, 1.95), (D - .12, 1.95), (D - .12, .78))] for s in (-W, W)], (True, True), 0), 'skin', 1.3)
    for s in (-1, 1): T(loft([[V((s * W, y, z)) for y, z in ((-D, .78), (D, .78), (D + .05, 2.05), (0, 2.52), (-D - .05, 2.05))], [V((s * (W + .06), y, z)) for y, z in ((-D, .78), (D, .78), (D + .05, 2.05), (0, 2.52), (-D - .05, 2.05))]], (True, True), 0), 'skin', 1.3)
    raw([V((x, .55, z)) for x, z in ((-W, .8), (W, .8), (W, 2.0), (-W, 2.0))], [(0, 1, 2, 3)], 'ink', 0., None, -YY)
    P = lambda v: V((0, mix(-D - .38, D + .38, v), 2.02 + .74 * S(v * pi) ** .8)); N = 7; k = 6        # the roof: boards lapped along it
    for j in range(k): a, b = P(j / k), P((j + 1) / k); T(loft([[V((x + J(.03), q.y, q.z + o)) for q, o in ((a, 0), (b, 0), (b, .07), (a, .07))] for x in (-W - .30, -.5, .55, W + .30)], (True, True), 0), 'clothD' if j % 2 else 'hide', 1.2)
    beam((-W - .34, 0, 2.80), (W + .36, 0, 2.80), .06, 'wood', 1.); lathe((.95, .25, 2.45), [(.10, 0), (.09, .75), (.17, .78), (.02, 1.0)], 'iron', 7, 1.)
    for j, (x0, x1) in enumerate(((-W, -.5), (-.48, .52), (.54, W))): plank(((x0 + x1) / 2, -D - .02, .92), ((x0 + x1) / 2, -D - .66, .92), (x1 - x0) * .98, .06, 'wood', 1.1)
    for x in (-W + .1, W - .1): beam((x, -D - .60, .90), (x, -D - .04, .58), .035, 'iron', .6); beam((x, -D - .62, .95), (x, -D - .05, 1.75), .012, 'hide', .4, 3)
    for x, y in ((-1.05, -.92), (1.05, -.92), (-1.05, .92), (1.05, .92)): wheel((x, y, .48), .48)
    sheet(lambda u, v: V((mix(-W - .1, W + .1, u), -D - .06 - .75 * v, 2.02 - .12 * v - .12 * S(v * pi) + .02 * S(u * 9))), 8, 4, .015, 'flesh', 'clothD', 1.2, 30, ref=(0, 0, 0)); valance(((-W - .1, -D - .82, 1.90), (W + .1, -D - .82, 1.90)), 7, .28, ('cloth', 'flesh'), (0, -1, 0))
    for x in (-W - .02, W + .02): beam((x, -D - .05, 1.55), (x, -D - .80, 1.89), .025, 'wood', .6)
    plank((-W + .05, .32, 1.38), (W - .05, .32, 1.38), .30, .05, 'wood', .8)
    for x, r, h, p in ((-1.2, .11, .30, 'bone'), (-.85, .13, .34, 'skinD'), (-.45, .10, .26, 'leaf'), (.0, .13, .33, 'flesh'), (.42, .10, .28, 'bone'), (.80, .12, .32, 'skinD'), (1.18, .10, .25, 'leaf')): jar((x, .30, 1.41), r, h, p)
    lantern((W + .22, -D - .35, 2.10), .8); beam((-W - .05, 0, .62), (-W - 1.35, 0, .16), .05, 'wood', .9)
def cart():
    """A hand cart, tipped on its shafts, still half full."""
    M = lambda x, y, z: V((x, y, z + .10 * x)); a = ((-1.0, -.52), (.95, -.52), (.95, .52), (-1.0, .52))
    T(loft([[M(x, y, z) for x, y in a] for z in (.62, .72)], (True, True), 0), 'wood', 1.2)
    for s in (-1, 1):
        for j in (0, 1): plank(M(-1.0, s * .54, .84 + .19 * j), M(.95, s * .56, .84 + .19 * j), .17, .05, 'wood', 1., (0, s, 0))
        for x in (-.85, 0, .82): beam(M(x, s * .57, .60), M(x, s * .60, 1.18), .035, 'wood', .7)
        beam(M(.9, s * .42, .64), M(2.05, s * .34, .10), .045, 'wood', .9)
    plank(M(-1.02, -.5, .86), M(-1.02, .5, .86), .30, .05, 'wood', 1., (-1, 0, 0)); beam(M(1.98, -.36, .13), M(1.98, .36, .13), .035, 'hide', .7)
    for s in (-1, 1): wheel((-.15, s * .74, .60), .60)
    beam((-.15, -.80, .60), (-.15, .80, .60), .05, 'iron', .6); sack(M(-.55, -.1, .72), .95); sack(M(.05, .12, .72), .9, 'cloth', .8); sack(M(.55, -.12, .72), .8, 'clothD', .4, 'brass')
def well():
    """A round well with a crooked roof and a bucket on its rope."""
    n = 11; q = random.Random(8)
    for j in range(4):
        for i in range(n): a0, a1 = 2 * pi * (i + .5 * (j % 2)) / n + .015, 2 * pi * (i + 1 + .5 * (j % 2)) / n - .015; k = q.uniform(-.03, .03); P = lambda r, a, z: V((r * C(a), r * S(a), z)); T(loft([[P(.66, a, .22 * j), P(.92 + k - .02 * j, a, .22 * j), P(.92 + k - .02 * j, a, .22 * j + .205), P(.66, a, .22 * j + .205)] for a in (a0, a1)], (True, True), 0), ('stone', 'own', 'stone')[int(q.random() * 3)], .9)
    raw([V((.70 * C(2 * pi * i / 12), .70 * S(2 * pi * i / 12), .62)) for i in range(12)], [tuple(range(12))], 'ink', 0., None, UP)
    for s in (-1, 1): post(s * .82, 0, 2.15, .08, lean=s * .03); beam((s * .82, 0, 1.45), (s * .42, 0, 2.02), .045, 'wood', .7)
    beam((-1.0, 0, 1.62), (1.05, 0, 1.62), .07, 'wood', 1., 6); beam((1.05, 0, 1.62), (1.05, -.25, 1.42), .03, 'iron', .6)
    f = hroof(0, -.85, .85, 1.98, 2.95, .95, .10, (.10, .10), (.10, .16), 'x', 1.4, 'clothD')
    for sd in (-1, 1): tiles(f(sd), [(q.uniform(.04, .96), v + q.uniform(0, .05)) for v in (.08, .30, .52, .74) for _ in range(5)], .011, .17)
    beam((.05, 0, 1.58), (.05, 0, .98), .016, 'cloth', .4, 3); lathe((.05, 0, .66), [(.15, 0), (.20, .30), (.17, .30), (.15, .2)], 'wood', 8, .9, back=('ink', lambda p: p.normal.z > .8)); hoop((.05, 0, .84), .18, .05, 'iron', .012, 8)
def goods():
    """A mat with the pedlar's best: bottles, a book, a horn."""
    raw([V((x, y, .02)) for x, y in ((-.95, -.5), (.9, -.55), (.98, .5), (-.88, .56))], [(0, 1, 2, 3)], 'flesh', 1., None, UP); raw([V((x, y, .026)) for x, y in ((-.80, -.38), (.76, -.42), (.83, .38), (-.74, .43))], [(0, 1, 2, 3)], 'cloth', 0., None, UP); raw([V((x, y, .031)) for x, y in ((-.72, -.31), (.69, -.35), (.75, .31), (-.67, .36))], [(0, 1, 2, 3)], 'flesh', 0., None, UP)
    jar((-.5, .12, .03), .17, .46, 'skin'); jar((-.16, .22, .03), .13, .36, 'skinD'); jar((-.30, -.18, .03), .11, .30, 'brass'); M = place((.25, -.10, .03), 1., (0, 0, .4)); a = [(-.24, -.17), (.24, -.17), (.24, .17), (-.24, .17)]
    T(loft([[M @ V((x, y, z)) for x, y in a] for z in (0, .05)], (True, True), 0), 'skinD', .9); T(loft([[M @ V((x * .92, y * .92, z)) for x, y in a] for z in (.05, .12)], (True, True), 0), 'bone', .7); T(loft([[M @ V((x, y, z)) for x, y in a] for z in (.12, .16)], (True, True), 0), 'skinD', .9)
    crownring((.60, .20, .03), .15, .17, 'brass', 5)
PROPS = {'stall_long': stall_long, 'stall_round': stall_round, 'wagon': wagon, 'cart': cart, 'well': well, 'goods': goods}
