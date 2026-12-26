"""stage_stops.py: standing stones and the altar of an event, the pedestals rewards stand on, the gems of the seven elements, the war table, and what a battle leaves lying."""
from stage_common import *
PAL_ = dict(PAL_, stone=['#b7b0ac', '#746d80', '#2b2638'], own=['#938c96', '#585266', '#221e2e'], ownD=['#6d6779', '#423c51', '#1b1828'], flesh=['#8a4a35', '#5a2c2a', '#2a1519'], bone=['#efe3c8', '#ab9c92', '#4a3f4c'], leaf=['#93a266', '#566a49', '#202c25'])

def menhir(k, h, w, d, seed, broken=False):
    """A standing stone: a blade of rock that leans, a rune cut in its face."""
    q = random.Random(seed); lx, ly = q.uniform(-.10, .10) * h, .05 * h; base = [(-1, -.5), (-.45, -1), (.5, -.95), (1, -.35), (.75, .8), (-.7, .9)]; rs = []
    top = .52 if broken else .38
    for z, g in ((-.05, 1.10), (.12, 1.), (.50, .96), (.80, .86), (.94, .66), (1., top)): rs.append([V((x * w * g * q.uniform(.94, 1.06) + lx * z * z, y * d * g * q.uniform(.94, 1.06) + ly * z * z, h * (z + (q.uniform(-.03, .03) if z > .1 else 0) + (.09 * x if z > .9 else 0)))) for x, y in base])
    T(loft(rs, (False, True), 0), 'stone', 1.6)
    f = lambda x, z: V((x * w + lx * z * z, -d * 1.02 * (.98 - .10 * max(0, z - .5)) + ly * z * z - .02, z * h)); n = V((0, -1, .05))
    R = [[(0, .25), (0, .72)], [(0, .72), (-.34, .56)], [(0, .56), (.34, .42)]] if seed % 3 == 0 else [[(-.26, .26), (-.26, .70)], [(-.26, .70), (.26, .52)], [(.26, .52), (-.26, .40)]] if seed % 3 == 1 else [[(0, .24), (0, .74)], [(-.32, .62), (0, .48)], [(.32, .62), (0, .48)]]
    for a, b in R:      # the rune: a groove, light at the bottom of it
        for e, p, o in ((.055, 'ink', 0.), (.026, 'glow', -.012)): A, B = f(*a) + YY * o, f(*b) + YY * o; t = (B - A).normalized() * e * .6; rib([(A - t, n), (A.lerp(B, .5), n), (B + t, n)], e, p, .3, None, (.75, .75))
    for i in range(4): a = q.uniform(-.8, .8); z = q.uniform(.1, .85); rib([(f(a, z), n), (f(a + q.uniform(-.2, .2), z + .05), n), (f(a + q.uniform(-.1, .3), z + .11), n)], .014, 'joint')
    for i in range(4): a = 2 * pi * i / 4 + .4; slab(V((w * 1.1 * C(a), d * 1.2 * S(a), -.04)), (C(a), S(a), 1), .22, .22, .16, (0, -1, 0), seed + i, 'own', .9, jag=.2)
def altar():
    """Three crooked steps of stone, a ring of runes on the top one."""
    for j, (r, z0, z1, n) in enumerate(((2.05, 0, .16, 12), (1.70, .16, .32, 11), (1.36, .32, .46, 10))):
        for i in range(n): a0, a1 = 2 * pi * (i + .3 * j) / n + .012, 2 * pi * (i + 1 + .3 * j) / n - .012; k = J(.05); P = lambda rr, a, z: V((rr * C(a), rr * S(a), z)); T(loft([[P(r * .55, a, z0), P(r + k, a, z0), P(r + k - .02, a, z1 - .02), P(r + k - .06, a, z1), P(r * .55, a, z1)] for a in (a0, a1)], (True, True), 0), ('stone', 'own', 'stone')[(i + j) % 3], 1.2)
    raw([V((.80 * C(2 * pi * i / 16), .80 * S(2 * pi * i / 16), .452)) for i in range(16)], [tuple(range(16))], 'own', 0., None, UP)
    for r in (.84, 1.16): rib([(V((r * C(a), r * S(a), .468)), UP) for a in [2 * pi * i / 28 for i in range(29)]], .016, 'ink', 0., None, (1, 1))
    for i in range(12): a = 2 * pi * i / 12; d, s = V((C(a), S(a), 0)), V((-S(a), C(a), 0)); c = d * 1.0 + UP * .470; rib([(c - d * .09, UP), (c, UP), (c + d * .09, UP)], .022, 'glow', .3, None, (.7, .7)); rib([(c + d * .02 - s * (.07 if i % 2 else 0), UP), (c + d * .02 + s * .035, UP), (c + d * .06 + s * .07, UP)], .018, 'glow', .3, None, (.7, .7))
def pedestal():
    """What a prize stands on: a broad foot, a waist, a gold lip."""
    n = 10; lathe((0, 0, 0), [(1.42, 0), (1.38, .15), (1.18, .20)], 'own', n, 1.3); lathe((0, 0, .20), [(1.12, 0), (.92, .16), (.92, .30), (1.14, .46), (1.18, .60), (1.12, .64)], 'stone', n, 1.4)
    for i in range(n): a = 2 * pi * (i + .5) / n + .2; d = V((C(a), S(a), 0)); w = place(d * 1.10 + UP * .72, 1., (0, 0, a + pi / 2)); rib([(d * .935 + UP * .37, d), (d * .94 + UP * .44, d), (d * .95 + UP * .50, d)], .015, 'joint')
    T(loft([[V((r * C(2 * pi * i / n + .2), r * S(2 * pi * i / n + .2), z)) for i in range(n)] for r, z in ((1.15, .655), (1.235, .67), (1.235, .745), (1.15, .76))], (False, False), 0), 'brass', .9)
    raw([V((1.15 * C(2 * pi * i / n + .2), 1.15 * S(2 * pi * i / n + .2), .845)) * 1. - UP * .003 for i in range(n)], [tuple(range(n))], 'stone', 0., None, UP); lathe((0, 0, .74), [(1.155, 0), (1.10, .10)], 'stone', n, .8)
    for i, (a, s) in enumerate(((.7, .2), (2.9, .17), (4.4, .22))): slab(V((1.42 * C(a), 1.42 * S(a), -.03)), (C(a), S(a), 1), s, s, s * .8, (0, -1, 0), 90 + i, 'own', .8, jag=.2)
def gem():
    """A stone of an element, floating: its middle at the origin."""
    n = 6; rows = [(-.66, .0), (-.10, .36), (.10, .42), (.36, .30), (.46, .20)]; P = [[V((r * C(2 * pi * i / n + .3), r * S(2 * pi * i / n + .3), z)) for i in range(n)] for z, r in rows]
    for k in range(4):
        for i in range(n):
            j = (i + 1) % n; f = [P[k][i], P[k][j], P[k + 1][j], P[k + 1][i]] if k else [P[0][0], P[1][j], P[1][i]]; c = sum(f, V()) / len(f); a = 2 * pi * (i + .5) / n + .3; l = -.62 * C(a) - .35 * S(a) + (.0, -.35, .25, .55)[k] + (.10 if i % 2 else -.10)
            raw(f, [tuple(range(len(f)))], 'el', 1.2, .92 if l > .62 else .55 if l > .15 else .28 if l > -.42 else .04, lambda q: q - V((0, 0, .1)))
    raw(P[4], [tuple(range(n))], 'el', 1., .92, UP)
def cradle():
    """A claw of gold for a gem to float over."""
    for i in range(4): a = 2 * pi * i / 4 + .4; d = V((C(a), S(a), 0)); leaf([d * .10, d * .34 + UP * .14, d * .42 + UP * .40, d * .30 + UP * .62], [.07, .07, .05, 0], .7, d, 8, 'brass', .8)
    lathe((0, 0, 0), [(.26, 0), (.20, .08), (.08, .14)], 'brass', 8, .9)
def table():
    """The war table: a slab of oak on carved legs, the lane inked on a hide, a dagger through its corner, rolled maps."""
    W, D = 6.6, 3.5
    for i in range(7): y = -D + 2 * D * (i + .5) / 7; e = J(.10); plank((-W + e, y, 0), (W + J(.1), y, 0), 2 * D / 7 * .985, .26, 'wood', 1.3)
    for y in (-D * .62, D * .62): plank((-W * .92, y, -.24), (W * .92, y, -.24), .5, .22, 'wood', 1.)
    for sx in (-1, 1):
        for sy in (-1, 1): lathe((sx * W * .80, sy * D * .72, -2.0), [(.34, 0), (.36, .2), (.20, .5), (.30, .95), (.20, 1.35), (.34, 1.75)], 'wood', 8, 1.2)
    q = random.Random(12); P = []; N = 40
    for i in range(N): t = 2 * pi * i / N; c, s = C(t), S(t); k = 1 / max(abs(c), abs(s)); P.append((5.1 * c * k * q.uniform(.965, 1.02), 2.75 * s * k * q.uniform(.95, 1.03)))
    raw([V((x, y, .150)) for x, y in P], [tuple(range(N))], 'clothD', 1., None, UP); raw([V((x * .965, y * .95, .158)) for x, y in P], [tuple(range(N))], 'cloth', 0., None, UP)
    st = lambda pts, w, pal='ink': rib([(V((x, y, .168)), UP) for x, y in pts], w, pal)
    st([(-4.0, -.55), (-2.4, -.35), (-.6, -.6), (1.2, -.35), (2.9, -.55), (4.0, -.4)], .035); st([(-4.0, .75), (-2.2, 1.0), (-.4, .72), (1.4, .98), (3.0, .75), (4.0, .9)], .035)
    for x, w in ((-4.25, 'clothD'), (4.25, 'flesh')):
        for r in (.62, .48): st([(x + r * C(a), .2 + r * S(a)) for a in [2 * pi * i / 18 for i in range(19)]], .028 if r > .5 else .016)
        raw([V((x + .36 * C(a), .2 + .36 * S(a), .164)) for a in [2 * pi * i / 12 for i in range(12)]], [tuple(range(12))], w, 0., None, UP)
    for i, (x, y) in enumerate(((-3.2, 1.8), (-2.6, 2.05), (-1.9, 1.75), (1.9, 2.0), (2.6, 1.75), (3.3, 2.05), (-.4, 2.05), (.3, 1.8))): st([(x - .22, y - .18), (x - .02, y + .24)], .025); st([(x - .02, y + .24), (x + .24, y - .16)], .040)
    for i, (x, y) in enumerate(((-2.9, -1.7), (-2.4, -1.85), (2.2, -1.75), (2.8, -1.6))): st([(x, y - .12), (x, y + .10)], .018); st([(x - .10, y + .04), (x, y + .30), (x + .10, y + .04)], .030)
    for k in range(9): x = -3.2 + k * .8; st([(x, .16 + .10 * S(k * 1.3)), (x + .42, .18 + .10 * S(k * 1.3 + .7))], .034, 'flesh')
    p = V((4.55, 2.25, .15)); d = V((.25, .10, 1)).normalized(); leaf([p, p + d * .42], [.02, .075], .35, (0, -1, 0), 0, 'metal', .8, 0); leaf([p + d * .42 - XX * .19, p + d * .42 + XX * .19], [.035, .035], .9, (0, -1, 0), 0, 'brass', .8); beam(p + d * .42, p + d * .80, .045, 'flesh', .8); lathe(p + d * .80, [(.04, 0), (.075, .05), (.03, .12)], 'brass', 6, .7)
    for (x, y, a, L) in ((-5.6, 1.6, 1.2, 1.5), (-5.3, 2.2, .9, 1.2), (5.75, -.6, 1.5, 1.4)):
        d = V((C(a), S(a), 0)); s = d.cross(UP); f = lambda t, r: [V((x, y, .30)) + d * t + (s * C(2 * pi * i / 8) + UP * S(2 * pi * i / 8)) * r for i in range(8)]; T(loft([f(-L / 2, .15), f(L / 2, .15)], (True, True), 0), 'cloth', .9); T(loft([f(-.08, .162), f(.08, .162)], (True, True), 0), 'flesh', .5)
def candle():
    """Three candles run together on an iron dish."""
    lathe((0, 0, 0), [(.42, 0), (.46, .06), (.40, .07)], 'iron', 9, .9)
    for x, y, h, r in ((0, .02, .72, .15), (-.20, -.10, .44, .12), (.17, -.14, .30, .13)):
        lathe((x, y, .05), [(r * 1.35, 0), (r * 1.05, .06), (r, h * .7), (r * 1.08, h * .94), (r * .8, h)], 'cloth', 8, .9); beam((x, y, h + .04), (x + .01, y, h + .12), .012, 'ink', 0., 3); flame(V((x, y, h + .06)), UP, XX, .30, .06, (0, -1, 0), spl=6, ink=.7)
def helm(M, pal='metal'):
    G = lambda o: (o.data.transform(M), o.data.update(), o)[2]; n = 8
    G(T(loft([[V((r * C(2 * pi * i / n + .39), r * 1.12 * S(2 * pi * i / n + .39), z)) for i in range(n)] for r, z in ((.24, 0), (.27, .12), (.25, .26), (.15, .38), (.02, .43))], (True, True), 0), pal, 1.1, back=('ink', lambda p: p.normal.z < -.9)))
    G(raw([V((x, -.30, z)) for x, z in ((-.17, .16), (.17, .16), (.15, .10), (.035, .10), (.02, -.0), (-.02, -.0), (-.035, .10), (-.15, .10))], [tuple(range(8))], 'ink', 0., None, -YY)); G(leaf([V((0, -.05, .42)), V((0, .16, .56)), V((0, .40, .34))], [.05, .07, .02], .5, (1, 0, 0), 5, 'team', .8))
def litter():
    """What a battle leaves: spears in the ground, a split shield, a helm, a sword, arrows."""
    for i, (x, y, dx, dy, h) in enumerate(((-1.3, .5, .35, .1, 1.9), (-.8, .9, -.22, .25, 1.6), (1.5, .7, .5, -.1, 1.5))):
        d = V((dx, dy, 1)).normalized(); p = V((x, y, -.1)); beam(p, p + d * h, .035, 'wood', .9)
        if i < 2: t = p + d * h; leaf([t - d * .08, t + d * .10, t + d * .44], [.03, .10, 0], .3, (0, -1, 0), 0, 'metal', .9, 0)
        else: t = p + d * h; leaf([t - XX * .02, t + d * .16 + XX * .04], [.035, 0], .8, (0, -1, 0), 0, 'wood', .6)
    shield(place((-.55, -.25, .62), (1.25, 1., .95), (-1.05, .3, .35)), 1); helm(place((.55, -.35, .02), 1.15, (.15, -.35, .6)))
    leaf([V((.7, .5, .03)), V((1.1, .15, .06)), V((1.75, -.42, .10))], [0, .075, .075], .3, (0, 0, 1), 0, 'metal', .9, 0); a, b = V((1.75, -.42, .10)), V((2.05, -.68, .12)); d = (b - a).normalized(); s = d.cross(UP); leaf([a - s * .22, a + s * .22], [.035, .035], .9, (0, 0, 1), 0, 'brass', .8); beam(a, b, .034, 'flesh', .7)
    for i in range(6): a = i * 1.9; p = V((1.7 * C(a) * .9, .9 * S(a), -.03)); arrow(p + UP * .05, V((J(.3), J(.3), 1)), V((J(.3), J(.3), 0)))
    for i in range(7): a = i * 2.3; r = 1.0 + .16 * i; slab(V((r * C(a), .7 * r * S(a), -.04)), (J(1), J(1), 1), .16 + .03 * (i % 3), .16, .13, (0, -1, 0), 140 + i, 'own' if i % 2 else 'stone', .8, jag=.25)
def wreck():
    """A cart that did not get away: one wheel off, a side stove in."""
    from stage_market import wheel
    M = place((0, 0, .30), 1., (.0, .30, .1)); G = lambda x, y, z: M @ V((x, y, z)); a = ((-1.1, -.55), (1.0, -.55), (1.0, .55), (-1.1, .55)); T(loft([[G(x, y, z) for x, y in a] for z in (.25, .36)], (True, True), 0), 'wood', 1.2)
    for s in (-1, 1):
        for j in (0, 1): plank(G(-1.1, s * .56, .48 + .2 * j), G((1.0, .15)[s > 0] - .3 * j, s * .58, .48 + .2 * j), .18, .05, 'wood', 1., M.to_3x3() @ V((0, s, 0)))
        for x in (-.95, .0, .9): beam(G(x, s * .58, .22), G(x, s * .60, .80 if x < .5 else .55), .038, 'wood', .7)
    wheel(G(-.55, -.80, .22), .62, M.to_3x3() @ YY); wheel((1.65, -.75, .10), .62, (.25, .2, 1)); beam(G(.95, .3, .28), G(2.2, .55, .30), .05, 'wood', .9); beam(G(-.55, -.85, .22), G(-.55, .85, .22), .055, 'iron', .7)
    for i, (x, y, s) in enumerate(((1.2, .2, .2), (.7, -1.0, .16), (2.1, .1, .13))): slab(V((x, y, -.02)), (J(1), J(1), .6), .5, .07, .05, (0, -1, 0), 170 + i, 'wood', .8)
PROPS = {'stone_a': lambda: menhir(0, 2.75, .52, .34, 30), 'stone_b': lambda: menhir(1, 2.25, .60, .36, 31), 'stone_c': lambda: menhir(2, 1.55, .56, .38, 32, True), 'altar': altar, 'pedestal': pedestal, 'gem': gem, 'cradle': cradle, 'table': table, 'candle': candle, 'litter': litter, 'wreck': wreck}
