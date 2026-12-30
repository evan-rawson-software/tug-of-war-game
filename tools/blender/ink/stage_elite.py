"""stage_elite.py: what the elite fights stand on the battlefield. The Outpost: `lookout`, a watchtower of rough timber whose front is open, so that a side's units leap down from it, and
its `flag`, a piece of its own that hangs from the pole's top. The Siege Cart: `cart`, a plank roof on a timber frame, `ram`, the log that swings under it with a ram's head at both ends, `wheel`
(one, round its own middle, turning about y) and `wreck`, what is left of it all. Neutral wood and iron; the flag, and the cloth over the roof, are in slot `team` and take whatever colour the game gives them.
In the battle's world units: the lookout's floor is 2.6 up, its pole ends 8.4 up; the cart is 4.8 long and 3 high. Placed by godot/ui/stage/props.gd put('elite', ...)."""
from stage_common import *
PAL_ = dict(PAL_, wood=['#8d5f45', '#573a30', '#22161d'], hide=['#b48a60', '#74523d', '#30202a'], stone=['#aaa3ad', '#6d667c', '#2a2537'], dirt=['#6b4c3e', '#45303a', '#1d141c'])
FLOOR, TOP = 2.60, 8.40; POLE = V((0, .62, 0))
def rope(P, r=.030, pal='hide', ink=.5, n=9): return T(tube([V(p) for p in P], [r] * len(P), 5, n, smooth=0), pal, ink)
def stake(a, b, w, pal='wood', ink=1., seed=0, tip=.26):
    """A log set on end, cut to a point."""
    a, b = V(a), V(b); d = (b - a).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X); L = (b - a).length; q = lambda t, r: [a + d * t + (X * C(2 * pi * i / 6 + seed) + Y * S(2 * pi * i / 6 + seed)) * r for i in range(6)]
    return T(loft([q(0, w), q(L * .5, w * 1.04), q(L - tip, w * .96), q(L, w * .08)], (True, True), 0), pal, ink)
def band(c, r, h=.12, ax=UP, n=8, studs=0):
    hoop(c, r, h, 'iron', .030, n, ax, .9)
    ax = V(ax).normalized(); X = XX if abs(ax.x) < .5 else YY; Y = ax.cross(X)
    for i in range(studs): a = 2 * pi * (i + .5) / studs; T(ball(.034, V(c) + (X * C(a) + Y * S(a)) * (r + .035), n=5, rings=3), 'iron', .5)

# ------------------------------------------------------------------ the Outpost
def lookout():
    LEG = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; ft = lambda i: V((LEG[i][0] * 1.36, LEG[i][1] * 1.12, 0)); hd = lambda i: V((LEG[i][0] * .98, LEG[i][1] * .80, FLOOR - .14)); at = lambda i, t: ft(i).lerp(hd(i), t)
    for i in range(4):
        T(tube([ft(i) - UP * .05, at(i, .5) + V((J(.05), J(.05), 0)), hd(i) + UP * .05], [.170, .150, .130], 6, 3, smooth=0), 'wood', 1.5); band(at(i, .13), .165, .15, hd(i) - ft(i), 7)
        for k in range(3): a = 2.1 * k + i; slab(ft(i) + V((.25 * C(a), .25 * S(a), -.06)), (C(a) * .5, S(a) * .5, 1), .34, .27, .20, (C(a), S(a), 0), 600 + 3 * i + k, 'stone', 1.1, jag=.2)
    for i in range(4):          # rails and crossed braces; the front's are higher up, so that one sees through under it
        j = (i + 1) % 4; o = V((LEG[i][0] + LEG[j][0], LEG[i][1] + LEG[j][1], 0)).normalized() * .12
        beam(at(i, .50) + o * .7 - (at(j, .5) - at(i, .5)) * .06, at(j, .47) + o * .7 + (at(j, .5) - at(i, .5)) * .06, .085, 'wood', 1.1, 5)
        a, b = (.54, .94) if i == 0 else (.08, .92); beam(at(i, a) + o, at(j, b) + o, .070, 'hide', 1.); beam(at(j, a) + o * .4, at(i, b) + o * .4, .070, 'hide', 1.)
        c = (at(i, (a + b) / 2) + at(j, (a + b) / 2)) / 2 + o * 1.3
        for s in (-1, 1): rope([c + V((-.10 * s, 0, -.12)) if abs(o.y) > .05 else c + V((0, -.10 * s, -.12)), c + o * .35, c + V((.10 * s, 0, .12)) if abs(o.y) > .05 else c + V((0, .10 * s, .12))], .030, 'bone', .5, 4)
    # the floor: joists, and boards that nobody cut to one length
    for y in (-.86, 0, .86): beam((-1.34, y, FLOOR - .17), (1.34, y, FLOOR - .15), .085, 'wood', 1.2)
    N = 8
    for i in range(N): x = -1.24 + 2.48 * (i + .5) / N; plank((x, -1.10 - rg.uniform(.02, .16), FLOOR - .045), (x + J(.02), 1.10 + rg.uniform(0, .10), FLOOR - .045), 2.48 / N * .95, .09, 'hide' if i in (2, 5) else 'wood', 1.)
    # the parapet: sharpened logs on three sides, two more at each front corner; the middle of the front is open
    PAR = [((-1.22, y, 0), (-.10, 0)) for y in (-1.06, -.74, -.42, -.10, .22, .54, .86)] + [((1.22, y, 0), (.10, 0)) for y in (-1.06, -.74, -.42, -.10, .22, .54, .86)] + [((x, 1.10, 0), (0, .10)) for x in (-.96, -.64, -.32, .32, .64, .96)] + [((s * x, -1.12, 0), (0, -.05)) for s in (-1, 1) for x in (.90, .60)]
    for k, (p, l) in enumerate(PAR): h = .74 + J(.09) - (.14 if k >= 20 and k % 2 else 0); stake(V(p) + UP * (FLOOR - .22), V(p) + UP * (FLOOR + h) + V((*l, 0)), .150, 'wood' if k % 4 else 'hide', 1.2, k)
    z = FLOOR + .30
    for a, b in (((-1.38, -1.18, z), (-1.40, 1.14, z)), ((1.38, -1.18, z), (1.40, 1.14, z)), ((-1.22, 1.29, z), (1.22, 1.29, z))): plank(a, b, .15, .06, 'iron', .9, (V(a) + V(b)).normalized() * 1. - UP * (V(a) + V(b)).normalized().z)
    for s in (-1, 1):           # an iron-bound shield of boards on each front corner, scarred
        M = place((s * .78, -1.33, FLOOR + .22), 1., (0, s * .10, 0)); q = [M @ V((.44 * C(2 * pi * i / 10), 0, .44 * S(2 * pi * i / 10))) for i in range(10)]
        T(loft([[p + YY * .06 for p in q], [p - YY * .02 for p in q], [M @ V((.40 * C(2 * pi * i / 10), -.07, .40 * S(2 * pi * i / 10))) for i in range(10)]], (True, True), 0), 'wood', 1.2); hoop(M @ V((0, -.03, 0)), .40, .09, 'iron', .06, 10, (0, 1, 0), .9, 0.)
        T(loft([[M @ V((r * C(2 * pi * i / 7), y, r * S(2 * pi * i / 7))) for i in range(7)] for y, r in ((-.05, .15), (-.13, .11), (-.17, .02))], (True, True), 0), 'iron', .9)
        for x in (-.17, .15): rib([(M @ V((x, -.075, -.32)), -YY), (M @ V((x + .02, -.075, 0)), -YY), (M @ V((x, -.075, .32)), -YY)], .012, 'ink')
        rib([(M @ V((-.24, -.08, .30)), -YY), (M @ V((-.12, -.08, .16)), -YY), (M @ V((-.10, -.08, .02)), -YY)], .022, 'ink')
    # the pole: stepped in the ground, bound to the floor, iron to its point
    P = lambda z: POLE + V((.035 * S(z * .9), 0, z)); R = lambda z: mix(.165, .085, z / TOP)
    T(tube([P(z) for z in (0, 1.4, 2.8, 4.2, 5.6, 7.0, TOP)], [R(z) for z in (0, 1.4, 2.8, 4.2, 5.6, 7.0, TOP)], 7, 7, smooth=0), 'wood', 1.6)
    for z in (1.0, 3.35, 4.9, 6.4): band(P(z), R(z), .16, UP, 7)
    T(loft([ring(P(z), r, None, 6) for z, r in ((TOP - .30, .11), (TOP - .24, .150), (TOP - .02, .150), (TOP + .04, .10), (TOP + .12, .17), (TOP + .24, .10), (TOP + .78, .004))], (True, True), 0), 'iron', 1.3)
    slab(P(0) - UP * .05, UP, .38, .40, .32, (0, -1, 0), 640, 'stone', 1.2)
    for s in (-1, 1): a, b = P(5.0), V((s * 1.26, .90 if s > 0 else 1.0, FLOOR + .42)); rope([a, a.lerp(b, .5) - UP * .10, b], .032, 'bone', .5)       # stays
    # the alarm bell on its bracket
    a = P(4.55); b = a + V((-.86, -.30, .06)); beam(a - UP * .04, b + (b - a) * .10, .060, 'wood', 1.1, 5); beam(a - UP * .62, a.lerp(b, .62), .045, 'wood', .9, 4); rope([b, b - UP * .15], .025, 'iron', .5, 3); c = b - UP * .16
    T(loft([ring(c - UP * z, r, None, 9) for z, r in ((0, .05), (.03, .13), (.18, .19), (.38, .23), (.47, .31), (.50, .30))], (True, True), 25), 'brass', 1.3); hoop(c - UP * .40, .235, .05, 'iron', .02, 9); T(ball(.07, c - UP * .55, n=6, rings=4), 'iron', .8)
    # the ladder up its right side, and what they keep at its foot
    A, B = V((1.92, .22, 0)), V((1.36, .16, FLOOR + .42)); d = YY * .24
    for s in (-1, 1): T(tube([A + d * s, B + d * s * .92], [.055, .045], 5, 2, smooth=0), 'hide', 1.1)
    for i in range(8): p = A.lerp(B, (i + .7) / 8.6); beam(p - d * 1.16, p + d * 1.16, .036, 'wood', .7)
    M = Matrix.Translation(V((-.62, -.28, 0))) @ Matrix.Rotation(.3, 4, 'Z'); n0 = len(F.new); crate(.62); [move_(o, M) for o in F.new[n0:]]
    for i, (x, y, l) in enumerate(((.95, -1.02, .22), (1.10, -.98, .05))): p = V((x + .25, y - .24, 0)); q = V((x - l * .4, y + .10, 2.05 + .1 * i)); beam(p, q, .030, 'hide', .8, 5); e = (q - p).normalized(); leaf([q - e * .02, q + e * .12, q + e * .38], [.03, .085, 0], .35, (0, -1, .1), 0, 'steel', .9)
def move_(o, M): o.data.transform(M); o.data.update()

FL, FH = 4.1, 1.95
def flagat(u, v):
    """The flag's cloth: v along it from the pole, u down it. It flies toward +x in one long wave."""
    b = abs(u * 2 - 1); L = FL * (1 - .27 * (1 - b) ** 1.15 * 1.); t = v * L / FL; w = FH * (1 - .16 * t)
    return V((v * L * .97, -.34 * S(5.4 * t - .35) * t ** .75 - .05 * S(3 * u + 4 * t) * t, -w * u - .16 * FH * t * .4 - .42 * t ** 1.6 + .10 * S(5.4 * t + .6) * t))
def onflag(P, pal, off, ink=0.):
    """A drawn shape on both sides of it, in (along, down) of the cloth, that moves as it does."""
    P = [(x / (1 - .27 * (1 - abs(z * 2 - 1)) ** 1.15), z) for x, z in P]
    for s in (-1, 1):
        vs = []; fr = []; m = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); k = len(P); P2 = P + [(mix(m[0], x, .5), mix(m[1], z, .5)) for x, z in P] + [m]
        for x, z in P2: n = (flagat(z, x + .02) - flagat(z, x - .02)).cross(flagat(z + .02, x) - flagat(z - .02, x)).normalized(); vs.append(flagat(z, x) + n * off * s); fr.append(clamp(x))
        n = (flagat(.5, .32) - flagat(.5, .28)).cross(flagat(.52, .3) - flagat(.48, .3)) * s; o = raw(vs, [f for i in range(k) for f in ((i, (i + 1) % k, k + (i + 1) % k, k + i), (k + i, k + (i + 1) % k, 2 * k))], pal, ink, None, n); o['freev'] = fr
def flag():
    sheet(flagat, 10, 16, .022, 'team', 'team', 1.7, 60, ref=(1.5, 6, -1))
    # the lookout's eye: a wide almond with a slit
    eye = lambda k: [(.33 + .235 * k * t, .50 + s * .36 * k * (1 - t * t)) for s, q in ((-1, 1), (1, -1)) for t in [q * (-1 + 2 * i / 10) for i in range(10)]]
    onflag(eye(1.), 'ink', .020); onflag(eye(.78), 'mark', .026); onflag([(.33 + .085 * C(2 * pi * i / 12), .50 + .20 * S(2 * pi * i / 12)) for i in range(12)], 'ink', .040); onflag([(.302 + .024 * C(2 * pi * i / 8), .43 + .055 * S(2 * pi * i / 8)) for i in range(8)], 'mark', .052)
    for u in (.035, .5, .965): hoop(V((-.01, 0, -FH * u)), .125, .10, 'iron', .03, 8, UP, .8)          # the rings it runs on
    beam((-.0, -.0, .05), (.0, 0, -FH - .05), .036, 'iron', .7, 5)

# ------------------------------------------------------------------ the Siege Cart
WHEEL, WX_, WY_ = .60, 1.12, .98         # the wheel's radius, and where the four of them stand (siege_cart.gd has the same numbers)
RZ, RE, RY, X0 = 2.84, 1.62, 1.16, 1.56   # the roof's ridge, its eaves, how far out they are, half its length: short enough that the beasts at both ends look out from under it
def wheel():
    r = WHEEL; n = 14; w = .20; q = lambda rr, y: [V((rr * C(2 * pi * i / n), y, rr * S(2 * pi * i / n))) for i in range(n)]
    T(loft([q(r - .05, -w / 2 + .01), q(r, -w / 2), q(r, w / 2), q(r - .05, w / 2 - .01)], (False, False), 0), 'iron', 1.4); T(loft([q(r - .05, -w / 2 + .02), q(r - .05, w / 2 - .02)], (False, False), 0), 'iron', 0.)
    for s in (-1, 1):       # three boards a side, and the two that hold them
        for x0, x1 in ((-.99, -.36), (-.34, .34), (.36, .99)):
            P = [(x0, z) for z in (-1, 1)] + [(x1, z) for z in (1, -1)]; R_ = r - .06; f = lambda x, z: V((x * R_, s * .07, z * R_ * sqrt(max(0., 1 - min(1., x * x)))))
            ed = [f(mix(x0, x1, t), 1) for t in (0, .33, .66, 1)] + [f(mix(x0, x1, t), -1) for t in (1, .66, .33, 0)]; raw(ed, [tuple(range(len(ed)))], 'wood', .8, None, V((0, s, 0)))
        for z in (-.27, .27): T(loft([[V((x, s * .065, z + k * .06)) for k in (-1, 1)] + [V((x, s * .115, z + k * .05)) for k in (1, -1)] for x in (-.45, .45)], (True, True), 0), 'hide', .8)
        T(loft([[V((k * C(2 * pi * i / 8), s * y, k * S(2 * pi * i / 8))) for i in range(8)] for y, k in ((.06, .19), (.14, .17), (.19, .10), (.21, .02))], (True, True), 0), 'iron', 1.)
        for i in range(7): a = 2 * pi * i / 7; T(ball(.034, V(((r - .10) * C(a), s * .09, (r - .10) * S(a))), n=5, rings=3), 'iron', .5)
def slope(s, x, t, o=0.):
    """A point of the roof: s its side, x along it, t from the ridge (0) to the eaves (1)."""
    return V((x * (1 + .05 * (1 - t)), s * (RY * t ** .92 + o * .72), mix(RZ + .10 * (abs(x) / 2) ** 3, RE, t) - .10 * S(t * pi) + o * .70))
def drape(s, x0, x1, t1, n=10, broken=None):
    """The cloth over the roof, its hem in points."""
    g = broken or (lambda p: p)
    def fn(u, v): i = round(u * n); k = v * (t1 - (.13 if i % 2 else 0) - .06 * abs(u * 2 - 1)); x = mix(x0, x1, u); return g(slope(s, x * (1 + .03 * v), k, .150 + .022 * (1 if i % 2 else -1) * v + .02 * S(u * 9) * v))
    o = sheet(fn, n, 5, .020, 'team', 'lining', 1.5, 28, ref=(0, 0, 0)); o['freev'] = [f ** 2 * .35 for f in o['freev']]; return fn
def emblem(s, g=lambda p: p, x0=0., k=1.):
    """The ram's mark on the cloth: a wedge of a face between two wound horns."""
    n = V((0, s * .74, .67)); q = lambda x, t: g(slope(s, x0 + x * k, .40 + t * k, .185))
    for y in (-1, 1): P = [q(y * (.36 + mix(.29, .05, t) * C(a)), -.02 + mix(.25, .045, t) * S(a)) for t in [i / 24 for i in range(25)] for a in (pi * 1.12 + t * 2.95 * pi,)]; rib([(p, n) for p in P], .052, 'mark', 0., None, (1.25, .2))
    raw([q(x, t) for x, t in ((-.13, -.13), (0, -.20), (.13, -.13), (.10, .10), (.045, .27), (-.045, .27), (-.10, .10))], [tuple(range(7))], 'mark', 0., None, n)
    for y in (-1, 1): raw([q(x * y, t) + n * .022 for x, t in ((.035, .035), (.095, -.015), (.075, .055))], [(0, 1, 2)], 'ink', 0., None, n)
def ramhead(s, at=(0, 0, 0)):
    """The beast at one end of the log: a ram's head of black iron, its horns wound round like wheels."""
    M = Matrix.Translation(V(at)) @ (Matrix.Identity(4) if s > 0 else Matrix.Rotation(pi, 4, 'Z')) @ Matrix.Translation(V((2.405, 0, 0))) @ Matrix.Diagonal((1.18, 1.28, 1.28, 1)) @ Matrix.Translation(V((-2.405, 0, 0))); q = lambda x, rx, up, dn, z, n=10, p=2.6: [M @ V((x, (abs(C(a)) ** (2 / p)) * rx * (1 if C(a) > 0 else -1), z + (abs(S(a)) ** (2 / p)) * (up if S(a) > 0 else -dn))) for a in [2 * pi * i / n + pi / n for i in range(n)]]
    T(loft([q(1.60, .31, .31, .31, 0), q(1.76, .35, .35, .34, 0), q(1.90, .34, .37, .30, .01), q(2.10, .27, .28, .27, -.03), q(2.27, .215, .19, .22, -.08), q(2.37, .19, .14, .18, -.10), q(2.405, .11, .08, .11, -.10)], (True, True), 22), 'iron', 1.5)
    for y in (-1, 1):
        N = lambda *v: M.to_3x3() @ V(v); m = lambda x, y_, z: M @ V((x, y * y_, z))
        c = V((1.80, .40, .10)); w = []; W = []          # a horn: out of the brow, back, down and forward again, one turn and a quarter
        for i in range(12): t = i / 11; a = .55 * pi + t * 2.25 * pi * .92; r = mix(.30, .085, t ** .85); w.append(m(c.x + r * C(a) * 1.08, mix(.17, .30, min(1, t * 5)) + .22 * t, c.z + r * S(a))); W.append(mix(.105, .020, t ** .9))
        T(tube(w, W, 6, 22, smooth=0), 'bone', 1.3)
        for i in range(2, 10, 2): d = (w[i + 1] - w[i - 1]).normalized(); hoop(w[i], W[i] * .98, .035, 'hide', .012, 6, d, .3)
        leaf([m(2.00, .285, .15), m(2.09, .272, .125), m(2.17, .235, .075)], [.004, .040, .002], .3, N(.25, y, .3), 5, 'ink', 0); leaf([m(2.035, .295, .143), m(2.09, .284, .125), m(2.13, .264, .100)], [.002, .019, .001], .3, N(.25, y, .3), 4, 'mark', 0)
        leaf([m(1.94, .27, .26), m(2.08, .268, .205), m(2.20, .20, .115)], [.02, .034, .004], .6, N(.25, y, .5), 5, 'iron', .8)
        leaf([m(2.375, .11, -.05), m(2.36, .16, -.10), m(2.32, .19, -.13)], [.003, .028, .002], .3, N(.8, y, 0), 4, 'ink', 0); rib([(m(2.40, .02, -.20), N(1, 0, 0)), (m(2.33, .195, -.19), N(.4, y, 0)), (m(2.14, .255, -.16), N(0, y, 0))], .020, 'ink')
def ram(at=(0, 0, 1.22)):
    c = V(at); n = 9; q = lambda x, r: [c + V((x, r * C(2 * pi * i / n), r * S(2 * pi * i / n))) for i in range(n)]
    T(loft([q(-1.6, .26), q(-.9, .285), q(0, .275), q(.8, .29), q(1.6, .26)], (True, True), 0), 'wood', 1.6)
    for x in (-1.16, -.38, .38, 1.16): band(c + XX * x, .278, .15, XX, 9, 6)
    for a, x in ((.5, -.9), (1.1, .1), (1.9, .85), (-.4, -.1), (2.6, -.8), (.2, .9)): N = V((0, C(a), S(a))); rib([(c + XX * (x - .22) + N * .292, N), (c + XX * x + N * .294, N), (c + XX * (x + .25) + N * .292, N)], .013, 'ink')
    for s in (-1, 1): ramhead(s, c)
def cart():
    for s in (-1, 1):
        T(loft([[V((x, s * .70 + y, .74 + z)) for y, z in ((-.10, -.11), (.10, -.11), (.10, .11), (-.10, .11))] for x in (-1.70, 0, 1.70)], (True, True), 0), 'wood', 1.5)
        for x in (-1.70, 1.70): T(loft([[V((x + e, s * .70 + y, .74 + z)) for y, z in ((-.125, -.135), (.125, -.135), (.125, .135), (-.125, .135))] for e in (-.10, .06)], (True, True), 0), 'iron', 1.)
        for x in (-1.38, -.02, 1.38):       # the posts, and a knee to each
            stakeless((x, s * .70, .78), (x * .985, s * .84, RE + .34), .105, 'wood', 1.3); beam((x - (.55 if x > 0 else -.55), s * .72, .84), (x * .99, s * .80, 1.42), .060, 'hide', .9)
        beam((-1.50, s * .90, RE + .16), (1.50, s * .90, RE + .16), .085, 'wood', 1.2)          # the plate the roof lies on
    for x in (-WX_, WX_): beam((x, -WY_ - .02, WHEEL), (x, WY_ + .02, WHEEL), .085, 'iron', 1.); T(loft([[V((x + a, y, z)) for a, z in ((-.13, .60), (.13, .60), (.13, .74), (-.13, .74))] for y in (-.80, .80)], (True, True), 0), 'wood', 1.)
    for x in (-1.38, -.02, 1.38):
        for s in (-1, 1): beam((x, s * 1.02, RE + .06), (x, 0, RZ - .10), .080, 'wood', 1.1)
        beam((x, -.80, RE + .34), (x, .80, RE + .34), .070, 'wood', 1.)
    for x in (-.85, .85):       # what the ram hangs from
        for s in (-1, 1): rope([(x, s * .05, RZ - .10), (x, s * .30, 1.75), (x, s * .32, 1.24), (x, s * .20, .95), (x, 0, .915)], .036, 'bone', .7, 10)
    # the roof: boards down each side, lapped, no two ended alike
    N = 8
    for s in (-1, 1):
        for i in range(N):
            a, b = -X0 + 2 * X0 * i / N, -X0 + 2 * X0 * (i + 1) / N; e = 1.02 + rg.uniform(-.02, .10); o = .030 * (i % 2); rs = []
            for t in (0, .35, .7, e): p, q = slope(s, a - .015, t, o), slope(s, b + .015, t, o); n = V((0, s * .74, .67)); rs.append([p, q, q + n * .055, p + n * .055])
            T(loft(rs, (True, True), 0), 'hide' if i in (0, 3, 5) else 'wood', 1.2)
        for t in (.93,): P = [slope(s, x, t, .085) for x in (-1.50, 0, 1.50)]; [T(loft([[p + V((0, s * .00, -.075)), p + V((0, s * .05, -.05)), p + V((0, s * .05 - s * .03, .06)), p + V((0, -s * .04, .05))] for p in P], (True, True), 0), 'iron', .9)]
        for i in range(8): p = slope(s, -1.4 + 2.8 * i / 7, .93, .125); T(ball(.036, p, n=5, rings=3), 'iron', .5)
        fn = drape(s, -1.18, 1.18, .86, 10); P = [fn(i / 10, .86 if i % 2 == 0 else .845) for i in range(11)]
        o = T(loft([[p + V((0, s * .012, .012)) + V((0, s * .67, -.74)) * k * .034 for k in (-1, 1)] + [p + V((0, s * .030, .030)) + V((0, s * .67, -.74)) * k * .030 for k in (1, -1)] for p in P], (True, True), 0), 'mark', .5); o['freev'] = [.27] * len(o.data.vertices)
    T(tube([(x, 0, RZ + .10 + .10 * (abs(x) / 2) ** 3) for x in (-1.80, -.9, 0, .9, 1.80)], [.105, .125, .13, .125, .105], 7, 5, smooth=0), 'wood', 1.5)          # the ridge: a log, bound on
    for x in (-1.66, 1.66): band((x, 0, RZ + .15), .108, .15, XX, 7)
    for x in (-1.30, 1.30): band((x, 0, RZ + .13), .118, .09, XX, 7)
    for s in (-1, 1):           # the gables: boards that cross over the ridge, sharpened
        for y in (-1, 1): stake(slope(y, s * X0 * .98, .98, .06), V((s * (X0 + .08), -y * .30, RZ + .52)), .085, 'hide' if y > 0 else 'wood', 1.2, 0, .26)
    for s in (-1, 1): emblem(s)
    # what the last wall did to it
    for s, x, t, k in ((-1, -1.34, .34, 1), (-1, 1.36, .60, 2), (1, 1.30, .4, 3), (1, -1.35, .5, 5)): war_arrow(slope(s, x, t, .10), V((J(.5), s * .9, 1.2)))
def stakeless(a, b, w, pal, ink): return T(tube([V(a), V(b)], [w, w * .92], 6, 2, smooth=0), pal, ink)
def war_arrow(p, d):
    p, d = V(p), V(d).normalized(); beam(p - d * .05, p + d * .46, .016, 'hide', .5, 4)
    for a in (0, 1): m = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .28, p + d * .36, p + d * .50], [.006, .062, .044], .14, m, 0, 'bone', .5)
def wreck():
    """The cart after its last wall: down on one side, its roof broken over the log, a wheel lying by."""
    K = Matrix.Translation(V((0, .10, -.62))) @ Matrix.Rotation(.10, 4, 'Y') @ Matrix.Rotation(-.13, 4, 'X'); n0 = len(F.new)
    for s in (-1, 1): T(loft([[V((x, s * .70 + y, .76 + z)) for y, z in ((-.10, -.11), (.10, -.11), (.10, .11), (-.10, .11))] for x in ((-1.70, 0, 1.70) if s > 0 else (-1.70, -.2, .55))], (True, True), 0), 'dirt' if s < 0 else 'wood', 1.4)
    for x, h in ((-1.38, .95), (-.02, .55), (1.38, .8)):
        for s in (-1, 1): stake((x, s * .70, .78), (x + J(.12), s * .80, .80 + h * (1 if s > 0 else .8)), .10, 'wood', 1.2, 0, .18)
    for o in F.new[n0:]: move_(o, K)
    def half(S_, T_, x0, x1, N, cl):
        """A piece of the roof, laid where it fell."""
        for s in (-1, 1):
            for i in range(N):
                if (i * 7 + (s > 0) * 3) % 9 == 4: continue
                a, b = mix(x0, x1, i / N), mix(x0, x1, (i + 1) / N); e = 1.0 - (rg.uniform(.10, .45) if i % 3 == 1 else 0); rs = []
                for t in (0, .5 * e, e): p, q = slope(s, a - .01, t, .03 * (i % 2)), slope(s, b + .01, t, .03 * (i % 2)) - V((0, s * .10, 0)) * (t == e) * .7; n = V((0, s * .74, .67)); rs.append([T_ @ v for v in (p, q, q + n * .055, p + n * .055)])
                T(loft(rs, (True, True), 0), 'dirt' if i % 4 == 2 else 'wood' if i % 4 else 'hide', 1.2)
            drape(s, *cl, .80, 6, lambda p: T_ @ p)
            emblem(s, lambda p: T_ @ p, sum(cl) / 2, .62)
        T(loft([[T_ @ V((x, y, RZ + z)) for y, z in ((-.14, -.05), (0, .12), (.14, -.05), (0, 0))] for x in (x0 - .1, x1 + .1)], (True, True), 0), 'dirt', 1.3)
    half(-1, Matrix.Translation(V((-.12, .05, -1.18))) @ Matrix.Rotation(.30, 4, 'Y') @ Matrix.Rotation(.10, 4, 'X'), -X0, .0, 4, (-1.16, -.25))
    half(1, Matrix.Translation(V((.42, -.10, -1.42))) @ Matrix.Rotation(-.20, 4, 'Y') @ Matrix.Rotation(-.26, 4, 'X'), .10, X0, 4, (.30, 1.16))
    n0 = len(F.new); ram((0, 0, 0)); [move_(o, Matrix.Translation(V((.20, -.55, .36))) @ Matrix.Rotation(-.16, 4, 'Z') @ Matrix.Rotation(.04, 4, 'Y') @ Matrix.Rotation(.35, 4, 'X')) for o in F.new[n0:]]
    for c, r in (((-1.55, -1.05, .16), (pi / 2 - .16, .05, .4)), ((1.30, 1.02, .55), (.32, .2, 0)), ((-1.35, 1.0, .52), (.10, 0, .1))): n0 = len(F.new); wheel(); [move_(o, place(c, 1., r)) for o in F.new[n0:]]
    for i, (x, y, a, L) in enumerate(((1.75, -.95, .5, .9), (.75, -1.25, -.3, .7), (-.55, 1.25, .2, .9), (-2.15, -.5, 1.2, .7), (2.15, .55, -1., .8))): plank((x - C(a) * L / 2, y - S(a) * L / 2, .05), (x + C(a) * L / 2, y + S(a) * L / 2, .09 + .05 * (i % 2)), .24, .06, 'wood' if i % 2 else 'hide', 1.)
PROPS = {'lookout': lookout, 'flag': flag, 'cart': cart, 'ram': ram, 'wheel': wheel, 'wreck': wreck}
