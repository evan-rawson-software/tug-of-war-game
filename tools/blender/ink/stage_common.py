"""stage_common.py: what the scenes of the stops share: boards, hoops, turned wood, coal; and the props that stand at more than one of them."""
from ink_build import *
from math import sqrt
rg = random.Random(5); J = lambda k: rg.uniform(-k, k)
PAL_ = {'flesh': ['#c8443a', '#86252f', '#3a1220'], 'stone': ['#a9a2b2', '#6d667e', '#2c273a'], 'own': ['#8c8799', '#565169', '#231f31'], 'iron': ['#6f7488', '#41435a', '#1c1a29'], 'wood': ['#a06a40', '#64402a', '#271820'], 'hide': ['#b98a5a', '#75503a', '#33221f'],
        'brass': ['#f0bd4e', '#a3692b', '#452522'], 'cloth': ['#efe3c8', '#ab9c92', '#4a3f4c'], 'clothD': ['#c99a4e', '#8a5f30', '#3a2620'], 'dirt': ['#4a4458', '#2c2838', '#14111c'], 'leaf': ['#8f9a5c', '#56653f', '#232c24'], 'hair': ['#dcb35e', '#9a7237', '#43301f']}
def plank(a, b, w, t, pal='wood', ink=1., up=UP):
    """A board from a to b: w wide, t thick, its ends a little out of square."""
    a, b = V(a), V(b); d = (b - a).normalized(); s = d.cross(V(up)).normalized(); u = s.cross(d); rs = []
    for p in (a, b): k = J(.025); rs.append([p + s * x * w / 2 + u * z * t / 2 + d * k * x for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    o = T(loft(rs, (True, True), 0), pal, ink); rib([(a.lerp(b, .08) + u * (t / 2 + .004) + s * w * .12, u), (a.lerp(b, .5) + u * (t / 2 + .004) + s * w * .05, u), (a.lerp(b, .8) + u * (t / 2 + .004) + s * w * .16, u)], .008, 'ink'); return o
def hoop(c, r, h, pal='iron', d=.022, n=9, ax=UP, ink=.6, ph=.2):
    ax = V(ax).normalized(); X = ax.orthogonal().normalized() if abs(ax.z) < .9 else XX; Y = ax.cross(X); q = lambda rr, z: [V(c) + (X * C(ph + 2 * pi * i / n) + Y * S(ph + 2 * pi * i / n)) * rr + ax * z for i in range(n)]
    return T(loft([q(r, -h / 2), q(r + d, -h / 2), q(r + d, h / 2), q(r, h / 2)], (False, False), 0), pal, ink)
def lathe(c, prof, pal, n=9, ink=1., cap=(True, True), ph=.2, back=None, smooth=0): return T(loft([ring(V(c) + UP * z, r, None, n, phase=ph) for r, z in prof], cap, smooth), pal, ink, back=back)
def coals(c, rx, ry, n, seed, r=.11):
    """A bed of coal: black lumps, embers between them."""
    q = random.Random(seed)
    raw([V(c) + V((rx * C(2 * pi * i / 14), ry * S(2 * pi * i / 14), .01)) for i in range(14)], [tuple(range(14))], 'glow', 0., .9, UP)
    for i in range(n):
        a = i * 2.4; k = sqrt((i + .5) / n); s = r * q.uniform(.7, 1.3); p = V(c) + V((rx * .96 * k * C(a), ry * .96 * k * S(a), -.02)); slab(p, UP + V((q.uniform(-.5, .5), q.uniform(-.5, .5), 0)), s, s * .8, s * .7, (q.uniform(-1, 1), -1, 0), seed + i, 'dark' if i % 3 else 'dirt', .5, jag=.25)

def barrel():
    lathe((0, 0, 0), [(.33, 0), (.40, .22), (.42, .42), (.39, .66), (.33, .86)], 'wood', 10, 1.4, back=('ink', lambda p: p.normal.z > .9))
    raw([V((.29 * C(2 * pi * i / 10 + .2), .29 * S(2 * pi * i / 10 + .2), .868)) for i in range(10)], [tuple(range(10))], 'hide', 0., None, UP)
    for z, r in ((.13, .372), (.36, .418), (.70, .375)): hoop((0, 0, z), r, .07, 'iron', .016, 10)
    for i in range(10): a = 2 * pi * i / 10 + .2 + .31; n = V((C(a), S(a), 0)); rib([(n * .372 + UP * .20, n), (n * .404 + UP * .44, n), (n * .372 + UP * .64, n)], .007, 'ink', 0., None, (1, 1))
def crate(s=.9):
    a = [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)]; T(loft([[V((x * s * k, y * s * k, z * s)) for x, y in a] for z, k in ((.02, .95), (.86, .95))], (True, True), 0), 'wood', 1.2)
    for z in (.05, .82):
        for i in range(4): p, q = V((*a[i], 0)) * s, V((*a[(i + 1) % 4], 0)) * s; plank(p + UP * z * s, q + UP * z * s, .10, .08, 'hide', .9, (0, 0, 1))
    for i in range(4):
        p, q = V((*a[i], 0)) * s * .985, V((*a[(i + 1) % 4], 0)) * s * .985; n = (q - p).normalized().cross(UP); plank(p.lerp(q, .08) + UP * .12 * s + n * .01, p.lerp(q, .92) + UP * .76 * s + n * .01, .10, .05, 'hide', .8, -n)
        for t in (.33, .66): rib([(p.lerp(q, t) * .97 + UP * .12 * s + n * .005, n), (p.lerp(q, t) * .97 + UP * .78 * s + n * .005, n)], .009, 'ink', 0., None, (1, 1))
    for t in (-.2, .12): plank((-.46 * s, t * s, .875 * s), (.46 * s, (t + .02) * s, .875 * s), .27 * s, .05, 'wood', .8)

def heap(c, r, h, pal, seed, n=9):
    """A low heap with broken steps."""
    q = random.Random(seed); T(loft([[V(c) + V((r * k * C(2 * pi * i / n) * q.uniform(.86, 1.14), r * .8 * k * S(2 * pi * i / n) * q.uniform(.86, 1.14), h * z)) for i in range(n)] for z, k in ((0, 1.), (.35, .86), (.72, .52), (1., .12))], (True, True), 0), pal, 1.)
def coin(c, d=UP, r=.115, pal='brass'):
    d = V(d).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X); T(loft([[V(c) + (X * C(2 * pi * i / 8) + Y * S(2 * pi * i / 8)) * r * k + d * z for i in range(8)] for z, k in ((0, 1.), (.028, 1.), (.030, .7), (.020, .66))], (True, True), 0), pal, .6)
def chest():
    """Your crowns: an iron-bound chest that no longer shuts, and what has run out of it."""
    a = [(-.62, -.40), (.62, -.40), (.62, .40), (-.62, .40)]; T(loft([[V((x * k, y * k, z)) for x, y in a] for z, k in ((0, .94), (.52, 1.02))], (True, True), 0), 'wood', 1.4)
    for x in (-.40, .40): T(loft([[V((x + e, y, z)) for e in (-.055, .055)] + [V((x + e, y - .03, z)) for e in (.055, -.055)] for y, z in ((-.385, .0), (-.415, .53))], (True, True), 0), 'brass', .8)
    for z in (.04, .47): T(loft([[V((x * 1.06, y * 1.06, z + d)) for x, y in a] for d in (0, .08)], (True, True), 0), 'iron', .9)
    rs = []       # the lid, thrown back
    for x in (-.66, .66): rs.append([V((x, .42 + .40 * C(q) * .55 + .10, .60 + .40 * S(q))) for q in [pi * i / 7 - .5 for i in range(8)]])
    T(loft(rs, (True, True), 0), 'wood', 1.3)
    for x in (-.40, .40): T(loft([[V((x + e, .52 + .43 * C(q) * .56, .60 + .43 * S(q))) for q in [pi * i / 7 - .5 for i in range(8)]] for e in (-.055, .055)], (True, True), 0), 'brass', .8)
    leaf([V((0, -.44, .30)), V((0, -.44, .56))], [.11, .13], .4, (0, -1, 0), 0, 'brass', .9); dec(place((0, -.475, .36), 1.), [(-.025, 0), (.025, 0), (.015, .10), (-.015, .10)], 'ink', .01)
    heap((0, 0, .50), .56, .26, 'brass', 3, 11); q = random.Random(4)
    for i in range(20): r = q.uniform(.0, .46); g = q.uniform(0, 6.3); coin((r * C(g) * 1.05, r * S(g) * .7, .56 + .20 * (1 - r / .5) + q.uniform(0, .04)), (q.uniform(-.8, .8), q.uniform(-.9, .3), 1), .10)
    heap((.62, -.72, 0), .36, .16, 'brass', 5)
    for i in range(22): r = q.uniform(.1, .62); g = q.uniform(0, 6.3); coin((.45 + r * C(g) * 1.3, -.72 + r * S(g) * .7, .01 + (.15 if r < .3 else 0)), (q.uniform(-.3, .3), q.uniform(-.4, .2), 1), .10)
    for x, y, h, k in ((-.5, -.66, .26, 5), (-.26, -.80, .16, 3)):
        for i in range(k): coin((x + q.uniform(-.015, .015), y, i * h / k), UP, .105)
def crownring(c, r, h, pal='brass', n=5, tilt=0.):
    """A crown."""
    M = Matrix.Translation(V(c)) @ Matrix.Rotation(tilt, 4, 'X'); hi = [M @ V((r * 1.05 * C(pi * i / n), r * 1.05 * S(pi * i / n), h if i % 2 == 0 else h * .45)) for i in range(2 * n)]; lo = [M @ V((r * C(pi * i / n), r * S(pi * i / n), 0)) for i in range(2 * n)]
    raw(lo + hi, [(i, (i + 1) % (2 * n), 2 * n + (i + 1) % (2 * n), 2 * n + i) for i in range(2 * n)], pal, 1., None, lambda q: q - M @ V((0, 0, h * .4)))
def campfire():
    """Stones, crossed logs, a good fire."""
    q = random.Random(2)
    for i in range(10): a = 2 * pi * i / 10 + q.uniform(-.1, .1); s = q.uniform(.24, .33); slab(V((.92 * C(a), .92 * S(a), -.04)), (C(a) * .3, S(a) * .3, 1), s, s * 1.0, s * .8, (C(a), S(a), 0), 20 + i, 'stone' if i % 3 else 'own', 1., jag=.2)
    raw([V((.74 * C(2 * pi * i / 12), .74 * S(2 * pi * i / 12), .02)) for i in range(12)], [tuple(range(12))], 'dirt', 0., None, UP); coals((0, 0, .03), .55, .55, 12, 31, .13)
    for i in range(5): a = 2 * pi * i / 5 + .3; b = V((.70 * C(a), .70 * S(a), .06)); beam(b, V((-.14 * C(a), -.14 * S(a), .66)), .085, 'dirt' if i % 2 else 'wood', 1., 6, .06)
    for a, r, L, w in ((.2, .02, 1.45, .27), (1.4, .20, .95, .19), (2.7, .20, 1.05, .19), (4.1, .22, .85, .17), (5.4, .20, .98, .19)): d = polar(a); flame(V((0, 0, .18)) + d * r, UP + d * .14, d.cross(UP) * (1 if a < 3 else -1), L, w, d if r > .05 else V((.3, -1, 0)), spl=9)
def brazier():
    """A bowl of fire on three legs, breast high."""
    for i in range(3): a = 2 * pi * i / 3 + .5; d = V((C(a), S(a), 0)); leaf([d * .42, d * .16 + UP * .55, d * .30 + UP * 1.05], [.045, .035, .05], .8, d, 6, 'iron', .9)
    bowl((0, 0, .92), .42, .30, 'iron', 9, 1.2); hoop((0, 0, 1.20), .42, .06, 'brass', .03, 9); coals((0, 0, 1.12), .30, .30, 7, 5, .10)
    for a, r, L, w in ((.3, .0, .80, .17), (2.2, .12, .52, .12), (4.0, .12, .60, .12)): d = polar(a); flame(V((0, 0, 1.10)) + d * r, UP + d * .15, d.cross(UP), L, w, d if r else V((.2, -1, 0)), spl=8)
def flame_():
    """Fire by itself, for whatever burns."""
    for a, r, L, w in ((.2, .02, 1.10, .22), (1.5, .16, .72, .15), (2.9, .16, .82, .16), (4.3, .17, .66, .14), (5.5, .15, .74, .15)): d = polar(a); flame(d * r, UP + d * .15, d.cross(UP) * (1 if a < 3 else -1), L, w, d if r > .05 else V((.3, -1, 0)), spl=9)
def smoke():
    """A cloud of ink smoke: three lumps grown together."""
    q = random.Random(6)
    for x, y, z, r in ((0, 0, 0, .62), (.52, .1, .12, .46), (-.46, .06, .06, .42), (.12, -.1, .44, .48)): T(loft([[V((x + r * C(t) * k * C(2 * pi * i / 9 + z * 5), y + r * C(t) * k * .8 * S(2 * pi * i / 9 + z * 5), z + r * .85 * S(t))) for i in range(9) for k in [q.uniform(.92, 1.08)]] for t in (-1.25, -.7, -.1, .5, 1.05)], (True, True), 60), 'dirt', 1.1)
def dummy():
    """The practice dummy (godot/ui/core/stage_dummy.gd): a straw man on a post, a target on his chest and his back, a dented pot for a helm. 2.1 tall."""
    q = random.Random(3)
    for a, b in (((-.50, 0), (.50, 0)), ((0, -.50), (0, .50))): plank((*a, .05), (*b, .05), .15, .09, 'wood', 1.)
    for s in (-1, 1): beam((s * .36, 0, .08), (0, 0, .42), .035, 'wood', .8, 4); beam((0, s * .36, .08), (0, 0, .42), .035, 'wood', .8, 4)
    beam((0, 0, .05), (.02, 0, .85), .075, 'wood', 1.1, 6); beam((-.66, 0, 1.40), (.66, .02, 1.36), .052, 'wood', 1., 6)
    lathe((0, 0, 0), [(.16, .70), (.30, .80), (.34, 1.02), (.29, 1.18), (.35, 1.36), (.27, 1.52), (.12, 1.58)], 'hair', 9, 1.4, smooth=0)
    for z, r in ((.80, .305), (1.18, .295), (1.53, .235)): hoop((0, 0, z), r, .055, 'wood', .020, 9)
    def tuft(p, d, n, L, w):       # straw sticking out
        d = V(d).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X)
        for i in range(n): a = 2 * pi * i / n + q.uniform(-.2, .2); o = X * C(a) + Y * S(a); leaf([V(p) + o * w * .7, V(p) + o * w * 1.5 + d * L * .55, V(p) + o * w * q.uniform(1.9, 2.6) + d * L * q.uniform(.85, 1.15)], [.045, .045, 0], .4, o, 0, 'hair', .7, 0)
    tuft((0, 0, .78), (0, 0, -1), 8, .26, .11); tuft((-.60, 0, 1.40), (-1, 0, 0), 6, .20, .05); tuft((.60, 0, 1.36), (1, 0, 0), 6, .20, .05); tuft((0, 0, 1.60), (0, 0, -1), 7, .15, .10)
    for s in (-1, 1): T(loft([[V((x, r * C(2 * pi * i / 7), 1.38 + r * S(2 * pi * i / 7))) for i in range(7)] for x, r in ((s * .22, .13), (s * .42, .115), (s * .60, .085))], (True, True), 0), 'hide', 1.); hoop((s * .585, 0, 1.38), .085, .05, 'wood', .015, 7, XX)
    lathe((0, 0, 0), [(.09, 1.56), (.20, 1.64), (.225, 1.78), (.19, 1.92), (.10, 2.0)], 'cloth', 9, 1.2, smooth=0)
    for s in (-1, 1):       # stitched eyes, a stitched mouth
        for x, z in ((-.035, -.035), (-.035, .035)): rib([(V((s * .085 + x, -.225, 1.80 + z)), -YY), (V((s * .085, -.230, 1.80)), -YY), (V((s * .085 - x, -.225, 1.80 - z)), -YY)], .012, 'ink', 0., None, (1, 1))
    rib([(V((-.09, -.215, 1.70)), -YY), (V((0, -.232, 1.685)), -YY), (V((.09, -.215, 1.705)), -YY)], .010, 'ink', 0., None, (1, 1))
    M = place((.01, 0, 1.88), 1., (0, .16, .3)); o = [lathe((0, 0, 0), [(.33, 0), (.24, .035), (.225, .10), (.15, .20), (.03, .235)], 'iron', 9, 1.2)]
    for e in o: e.data.transform(M); e.data.update()
    for s in (-1, 1):       # a target on both sides
        for r, z, p in ((.215, .02, 'flesh'), (.155, .035, 'cloth'), (.085, .05, 'flesh')): T(loft([[V((k * C(2 * pi * i / 12), s * (.315 + y), 1.13 + k * S(2 * pi * i / 12))) for i in range(12)] for k, y in ((r, 0), (r, z), (r * .97, z + .005))], (True, True), 0), p, .8 if r > .2 else .4)
def lantern(c, k=1., hang=True):
    """An iron lantern with a light in it, hanging from c."""
    c = V(c); M = lambda x, y, z: c + V((x, y, z)) * k
    if hang: beam(c, M(0, 0, -.10), .012 * k, 'iron', .4, 3)
    T(loft([[M(r * C(pi / 2 * i + pi / 4), r * S(pi / 2 * i + pi / 4), z) for i in range(4)] for z, r in ((-.10, .02), (-.18, .17), (-.21, .16))], (True, True), 0), 'iron', .9)
    T(loft([[M(r * C(pi / 2 * i + pi / 4), r * S(pi / 2 * i + pi / 4), z) for i in range(4)] for z, r in ((-.21, .125), (-.47, .10))], (False, False), 0), 'glow', .3); T(loft([[M(r * C(pi / 2 * i + pi / 4), r * S(pi / 2 * i + pi / 4), z) for i in range(4)] for z, r in ((-.47, .13), (-.52, .13), (-.57, .04))], (True, True), 0), 'iron', .8)
    for i in range(4): a = pi / 2 * i + pi / 4; beam(M(.135 * C(a), .135 * S(a), -.20), M(.112 * C(a), .112 * S(a), -.48), .014 * k, 'iron', .4, 3)
def lamppost():
    T(loft([ring(V((x, 0, z)), r, None, 6, phase=.2) for x, z, r in ((0, 0, .13), (.02, .9, .095), (-.03, 1.9, .085), (.02, 2.75, .075))], (True, True), 0), 'wood', 1.3); lathe((0, 0, 0), [(.26, 0), (.23, .14), (.14, .22)], 'stone', 7, .9)
    leaf([V((-.05, 0, 2.55)), V((.30, 0, 2.74)), V((.66, 0, 2.62))], [.05, .045, .03], .9, (0, -1, 0), 6, 'wood', .9); lantern((.60, 0, 2.62), 1.05)
def sack(c=(0, 0, 0), k=1., pal='hide', a=0., open_=None):
    """A full sack; open_: what shows at its mouth."""
    c = V(c); q = lambda r, z, t: [c + V((r * k * C(2 * pi * i / 9 + a) * (1 + .08 * S(3 * i)), r * .86 * k * S(2 * pi * i / 9 + a), z * k + t * C(2 * pi * i / 9))) for i in range(9)]
    if open_: T(loft([q(.26, 0, 0), q(.35, .14, 0), q(.33, .38, .01), q(.27, .50, .02), q(.31, .58, .02), q(.29, .60, .02), q(.24, .52, .02)], (True, True), 25), pal, 1.2); heap(c + V((0, 0, .50 * k)), .25 * k, .14 * k, open_, 7)
    else: T(loft([q(.26, 0, 0), q(.37, .16, 0), q(.33, .40, .01), q(.12, .56, .02), q(.08, .60, .02), q(.15, .72, .03), q(.10, .74, .03)], (True, True), 25), pal, 1.2); hoop(c + V((0, 0, .60 * k)), .085 * k, .05 * k, 'clothD', .015, 7)
def sacks(): sack((0, 0, 0), 1.15); sack((.70, -.10, 0), 1., 'cloth', .7); sack((.36, .42, 0), 1.1, 'clothD', 1.); sack((.34, .06, .52), .85, 'hide', 2.)
def logseat(): 
    T(loft([[V((x + .04 * S(i * 3), .24 * k * C(2 * pi * i / 7), .23 + .24 * k * S(2 * pi * i / 7))) for i in range(7)] for x, k in ((-.95, .9), (-.85, 1.), (.85, .95), (.95, .86))], (True, True), 0), 'wood', 1.4); raw([V((-.956, .16 * C(2 * pi * i / 7), .23 + .16 * S(2 * pi * i / 7))) for i in range(7)], [tuple(range(7))], 'hide', 0., None, -XX)
    for i in range(5): a = -1.9 + i * .62; n = V((0, C(a), S(a))); x = -.7 + .28 * (i % 3); rib([(V((x, 0, .23)) + n * .245, n), (V((x + .35, 0, .23)) + n * .250, n), (V((x + .75, 0, .23)) + n * .242, n)], .010, 'ink')
    for x in (-.6, .6): slab(V((x, -.24, -.03)), (0, -.2, 1), .15, .2, .12, (0, -1, 0), 41 + int(x), 'stone', .8)
def banner():
    """A war banner in the side's colour, planted in a heap of stones."""
    T(loft([ring(V((x, 0, z)), r, None, 6) for x, z, r in ((0, 0, .075), (.03, 1.7, .065), (-.02, 3.5, .05))], (True, True), 0), 'wood', 1.2)
    for i in range(5): a = 2 * pi * i / 5 + .4; slab(V((.18 * C(a), .18 * S(a), -.03)), (C(a) * .5, S(a) * .5, 1), .24, .20, .15, (C(a), S(a), 0), 50 + i, 'stone', .9, jag=.2)
    beam((-.62, -.05, 3.22), (.66, -.05, 3.28), .040, 'wood', .9); finial((-.02, 0, 3.55), .42, .05, 2)
    for s in (-1, 1): lathe((.66 * s if s > 0 else -.64, -.05, 3.22 if s < 0 else 3.25), [(.03, -.05), (.065, .0), (.03, .05)], 'brass', 6, .6)
    W = lambda t: .54 * (1 - .10 * t)
    def fn(u, v): q = u * 2 - 1; t = v * (1 - .22 * abs(abs(q) - .5) * 2 * (1 if v > .75 else 0)); return V((q * W(t) + .22 * t ** 2, -.08 - .07 * S(q * 3 + 4.5 * t) - .16 * t * t, 3.20 - 2.25 * t * (1 - .16 * (1 - abs(q)))))
    sheet(fn, 7, 9, .012, 'team', 'lining', 1.4, 45, ref=(0, 5, 2))
    leaf([V((-.56, -.10, 3.20)), V((.58, -.10, 3.22))], [.030, .030], .9, (0, -1, 0), 0, 'metal', .7)
def tent():
    """A ridge tent on crooked poles, its cloth the side's colour over cream, open at the front."""
    W, L, H = 1.75, 2.1, 2.65; Zr = lambda y: H - .34 * (1 - (y / L) ** 2) + (.22 if y < 0 else 0) * (y / L) ** 2
    def slope(s, a, b, pal, inn, o=0.):
        f = lambda u, v: (lambda y, k: V((s * (W * k + .12 * k * k * abs(y / L) ** 2), y * (1 + .10 * (1 - k)), Zr(y) * (1 - k) ** 1. - .34 * S(k * pi) * (1 - .3 * k) + o + .03)))(mix(-L, L, u), mix(a, b, v)); sheet(f, 8, 5, .02, pal, inn, 1.4, 30, ref=(0, 0, -3))
    for s in (-1, 1):
        slope(s, 0, .40, 'team', 'lining', .012); slope(s, .40, .46, 'clothD', 'clothD', .012); slope(s, .46, .92, 'cloth', 'cloth'); slope(s, .92, 1.04, 'clothD', 'clothD', .01)
        for y in (-L, -.7, .7, L): p = V((s * (W + .10), y, .10)); q = V((s * (W + .62), y * 1.12, 0)); beam(p, q, .014, 'hide', .5, 3); beam(q + V((-s * .05, 0, .16)), q + V((s * .04, 0, -.02)), .035, 'wood', .7)
    dec(place((0, -L * .72, 0), 1.), [(-1.55, 0), (1.55, 0), (.0, 2.35)], 'ink', 0.); dec(place((0, L * .98, 0), 1., (0, 0, pi)), [(-1.7, 0), (1.7, 0), (.0, 2.5)], 'cloth', 0.)
    for s in (-1, 1): sheet(lambda u, v: V((s * mix(W * .98 * (1 - v) + .02, W * .50 * (1 - v) + .02, u), -L * .97 - .22 * S(u * 3) * (1 - v) - .10 * (1 - v), Zr(-L) * v * .97 + .02)), 4, 6, .012, 'cloth', 'cloth', 1.2, 30, ref=(0, 3, 1))
    beam((0, -L - .16, 0), (0, -L - .22, H + .62), .055, 'wood', 1.1, 6); finial((0, -L - .22, H + .62), .24, .035, 1); beam((0, -L * 1.12, Zr(-L) + .03), (0, L * 1.1, Zr(L) + .03), .05, 'wood', .9); pennant((0, -L - .22, H + .58), .8, .16)
    lantern((.34, -L - .12, 2.05), .8)
PROPS = {'barrel': barrel, 'crate': crate, 'chest': chest, 'campfire': campfire, 'brazier': brazier, 'lamppost': lamppost, 'sacks': sacks, 'logseat': logseat, 'banner': banner, 'tent': tent, 'flame': flame_, 'smoke': smoke, 'dummy': dummy}
