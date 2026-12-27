"""stage_stops.py: standing stones and the altar of an event, the pedestals rewards stand on, the gems of the seven elements, the war table, and what a battle leaves lying."""
from stage_common import *
PAL_ = dict(PAL_, stone=['#b7b0ac', '#746d80', '#2b2638'], own=['#938c96', '#585266', '#221e2e'], ownD=['#6d6779', '#423c51', '#1b1828'], flesh=['#8a4a35', '#5a2c2a', '#2a1519'], bone=['#efe3c8', '#ab9c92', '#4a3f4c'], leaf=['#93a266', '#566a49', '#202c25'], hair=['#93f07c', '#35b862', '#0e5545'])      # hair: the Alchemist's brew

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
def bubble(c=(0, 0, 0), r=.17):
    """A bubble of the brew, or one that floats off by itself: a round of green, its light a stroke from the upper left."""
    c = V(c); T(ball(r, c, n=12, rings=8, smooth=60), 'hair', 1.); q = [c + V((-.55 + .30 * t, -.80 + .10 * t, .10 + .52 * t)).normalized() * r * 1.02 for t in (0, .35, .7, 1)]
    leaf(q, [0, r * .16, r * .15, 0], .3, (q[1] - c).normalized(), 6, 'bone', 0.); T(ball(r * .10, c + V((-.30, -.86, -.16)).normalized() * r, n=6, rings=4), 'bone', 0.)
def vat():
    """The Alchemist's Vat: an oak tub hooped in gold on a ring of hot stones, the brew boiling over its lip, a copper still beside it and a spigot in front."""
    n = 14; P = [(.90, .36), (1.02, .74), (1.075, 1.12), (1.04, 1.50), (.97, 1.80)]; R = lambda z: next((mix(a[0], b[0], (z - a[1]) / (b[1] - a[1])) for a, b in zip(P, P[1:]) if z <= b[1]), P[-1][0])
    at = lambda a, z, o=0.: V(((R(z) + o) * C(a), (R(z) + o) * S(a), z)); nr = lambda a: V((C(a), S(a), .05)); f = lambda x: -pi / 2 + x      # f: an angle counted from the front
    # the fire it stands on: stones in a ring, embers between them, four stout feet
    raw([V((1.02 * C(2 * pi * i / 16), 1.02 * S(2 * pi * i / 16), .02)) for i in range(16)], [tuple(range(16))], 'ink', 0., None, UP)
    for i in range(11): a = 2 * pi * (i + .5) / 11 + .1; slab(V((1.10 * C(a), 1.10 * S(a), -.05)), (C(a) * .35 + J(.2), S(a) * .35 + J(.2), 1), .30 + J(.05), .38, .30, (C(a), S(a), .2), 400 + i, 'stone' if i % 3 else 'own', 1., jag=.14)
    for i in range(9): a = f((i - 4) * .33); r = .86; flame(V((r * C(a), r * S(a), .10)), V((C(a) * .25, S(a) * .25, 1)), V((-S(a), C(a), 0)), .34 + .10 * (i % 3), .11, V((C(a), S(a), .1)), 'el', 6)
    for i in range(4): a = f(pi / 4 + i * pi / 2 + .12); beam(at(a, .34, -.14) - UP * .30, at(a, .50, -.02), .085, 'iron', .9, 5)
    # the tub: staves with a pen line between each two, no two the same height at the lip
    for i in range(n):
        a0, a1 = 2 * pi * i / n + .010, 2 * pi * (i + 1) / n - .010; am = (a0 + a1) / 2; top = 1.88 + J(.035); rs = [[at(a0, z), at(am, z, .018), at(a1, z), at(a1, z, -.13), at(a0, z, -.13)] for _, z in P]
        rs.append([V((q.x, q.y, top)) for q in rs[-1]]); T(loft(rs, (True, True), 0), 'wood', 1.5)
        rib([(at(am + J(.05), .52, .022), nr(am)), (at(am + J(.05), .82, .024), nr(am)), (at(am + J(.05), 1.02 + J(.2), .022), nr(am))], .010, 'ink')
    raw([V((.95 * C(2 * pi * i / n), .95 * S(2 * pi * i / n), .40)) for i in range(n)], [tuple(range(n))], 'ink', 0., None, -UP)
    for z, h in ((.52, .11), (1.12, .13), (1.70, .11)):
        hoop((0, 0, z), R(z) + .012, h, 'brass', .040, 28, UP, 1.1, 0.)
        for i in range(14): a = 2 * pi * (i + .5) / 14; box(at(a, z, .060), (.05, .05, .05), 'brass', .7, a)
    # the brew: heaped up in the middle, over the lip in front and to the left, in long drops
    q = random.Random(8); rows = [(.90, 1.80), (.80, 1.885), (.55, 1.94), (.25, 1.97)]
    T(loft([[V((r * C(2 * pi * i / 20), r * S(2 * pi * i / 20), z + q.uniform(-.018, .018))) for i in range(20)] for r, z in rows], (False, True), 0), 'hair', .5)
    for k, r in ((.66, .035), (.38, .028)): rib([(V((k * C(t) * (1 + .05 * S(3 * t)), k * S(t) * (1 + .05 * S(3 * t)), 1.985 if k < .5 else 1.955)), UP) for t in [-2.6 + 4.1 * i / 16 for i in range(17)]], r, 'bone', 0., None)
    for x, L, w in ((-.92, .52, .10), (-.62, .86, .14), (-.36, .40, .10), (.40, .30, .09), (.66, .62, .12), (2.3, .5, .12)):
        a = f(x); t = V((-S(a), C(a), 0)); rs = []
        for v, k in ((-.10, 1.5), (0, 1.35), (.10, 1.), (.45, .62), (.78, .66), (.93, .85), (1., .35)):
            z = 1.90 - max(v, 0) * L; o = .055 if v > 0 else -.02; c = V(((R(min(z, 1.8)) + o) * C(a), (R(min(z, 1.8)) + o) * S(a), z + (.02 if v <= 0 else 0))) if v >= 0 else V((.84 * C(a), .84 * S(a), 1.90)); d = V((C(a), S(a), 0))
            if v <= 0: rs.append([c - t * w * k, c + d * .02 + UP * .045 - t * w * k * .4, c + d * .02 + UP * .045 + t * w * k * .4, c + t * w * k])
            else: rs.append([c - t * w * k - d * .06, c + d * .045 - t * w * k * .45, c + d * .045 + t * w * k * .45, c + t * w * k - d * .06])
        T(loft(rs, (True, True), 0), 'hair', 1.2); g = f(x) - .035; rib([(at(g, 1.80 - L * .20, .115), nr(a)), (at(g, 1.80 - L * .45, .112), nr(a)), (at(g, 1.80 - L * .62, .110), nr(a))], .018, 'bone', 0., None)
    for c, r in (((-.36, -.30, 2.02), .25), ((.30, -.42, 1.98), .19), ((.10, .16, 2.05), .30), ((-.62, .10, 1.95), .15), ((.60, .02, 1.96), .20), ((.02, -.66, 1.93), .12)): bubble(c, r)
    # the still: a copper onion on the right, its neck bent over the lip, a coil round the neck
    lathe((1.42, .22, 0), [(.30, 0), (.27, .10), (.16, .16)], 'stone', 8, 1.); lathe((1.42, .22, .14), [(.12, 0), (.31, .16), (.36, .36), (.28, .60), (.13, .80), (.09, .92)], 'clothD', 12, 1.3)
    hoop((1.42, .22, .50), .352, .07, 'brass', .022, 14); hoop((1.42, .22, .96), .125, .06, 'brass', .022, 10)
    T(tube([(1.42, .22, 1.02), (1.43, .20, 1.55), (1.36, .16, 2.02), (1.14, .10, 2.24), (.88, .04, 2.20), (.74, .0, 2.02)], [.080, .072, .070, .070, .066, .058], 7, 3, smooth=0), 'clothD', 1.2)
    for z in (1.24, 1.42, 1.60): hoop((1.43, .20, z), .082, .055, 'brass', .020, 8)
    leaf([V((1.30, -.07, .36)), V((1.235, -.085, .52)), V((1.27, -.03, .70))], [0, .035, 0], .3, (-.5, -1, .1), 5, 'bone', 0.)
    # the spigot in front, a drop at its mouth, and a round flask under it
    c = at(f(.08), .80); d = nr(f(.08)); beam(c - d * .03, c + d * .24, .060, 'brass', 1., 7); beam(c + d * .22 + UP * .03, c + d * .24 - UP * .13, .050, 'brass', .9, 6); beam(c + d * .13, c + d * .13 + UP * .17, .026, 'brass', .7, 5); beam(c + d * .13 + UP * .17 - XX * .11, c + d * .13 + UP * .17 + XX * .11, .030, 'brass', .8, 5)
    e = c + d * .24 - UP * .22; T(loft([ring(e + UP * z, r, None, 7) for z, r in ((.08, .006), (.02, .034), (-.03, .040), (-.065, .018))], (True, True), 0), 'hair', .6)
    g = V((e.x, e.y - .02, 0)); lathe(g, [(.13, .0), (.21, .09), (.20, .20), (.09, .30), (.065, .40), (.09, .43)], 'hair', 9, 1.2); hoop(g + UP * .395, .066, .04, 'brass', .016, 9); leaf([g + V((-.13, -.15, .08)), g + V((-.145, -.155, .15)), g + V((-.09, -.13, .235))], [0, .024, 0], .3, (-.6, -1, .1), 5, 'bone', 0.)
    # the paddle he stirs with, leaning out at the back left
    beam((-.28, .20, 1.7), (-1.02, .52, 2.52), .042, 'hide', 1., 6); beam((-.98, .50, 2.47), (-1.09, .55, 2.60), .062, 'brass', .9, 6)
PROPS = {'stone_a': lambda: menhir(0, 2.75, .52, .34, 30), 'stone_b': lambda: menhir(1, 2.25, .60, .36, 31), 'stone_c': lambda: menhir(2, 1.55, .56, .38, 32, True), 'altar': altar, 'pedestal': pedestal, 'gem': gem, 'cradle': cradle, 'table': table, 'candle': candle, 'litter': litter, 'wreck': wreck, 'vat': vat, 'bubble': bubble}
