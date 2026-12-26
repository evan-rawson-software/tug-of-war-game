"""Paupers' Grave, Ink Legend: one pit for everybody. A gravedigger's cart has been tipped up at its edge and its load slides down the bed, sewn into shrouds and roped, into a black hole in the earth;
and out of the front of the same hole they climb again, coins on their eyes, hands on the rim. A crossbar with a coin for each name, the spade, a toll box, a bowl of grave fire (Bronze)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_undead import *
U = InkBuilding('c_grave', shape=['##', '##'], tier=0, element='Shadow', ground='dirt'); keep(F.new[:], 3); U.use('base')
U.palette(stone=GRAVEST, dirt=SOIL, skin=('#a9b395', '#6b765f', '#2b3029'), own=('#e2cb92', '#a07c4c', '#40291f'), wood=('#94796a', '#5a463f', '#271c20'), clothD=RU.GRAVE, hide=('#5b4748', '#3a2b33', '#1a131c'))       # skin and hemp are the Pauper's
rg = random.Random(3)
def hoop(fn, r=.018, n=10, pal='own'):
    P = [fn(2 * pi * i / n) for i in range(n)]; c = sum(P, V()) / n; rs = []
    for i, p in enumerate(P): d = (p - c).normalized(); t = (P[(i + 1) % n] - P[i - 1]).normalized(); u = d.cross(t).normalized(); rs.append([p + d * r, p + u * r * 1.1 - d * r * .4, p - u * r * 1.1 - d * r * .4])
    return T(loft(rs, closed=True, smooth=0), pal, .7)
def rope(P, r=.014, steps=None): return T(tube(P, [r] * len(P), 4, steps or (len(P) - 1) * 2 + 1, smooth=0), 'own', .6)
def coin(p, n, r=.045, mark=True):
    M = frame(p, n, (0, -1, .01)); R3 = M.to_3x3(); o = keep(T(loft([[M @ q for q in ring((0, 0, z), r * k, None, 7)] for z, k in ((-.004, 1.), (.012, .92))], smooth=0), 'metal', .6), 9)
    if mark: detail([raw([M @ q for q in ring((0, 0, z), r * k, None, 6)], [tuple(range(6))], c, 0., 0., R3 @ UP) for z, k, c in ((.0145, .64, 'ink'), (.017, .36, 'metal'))])
    return o

# ------------------------------------------------------------------ the dead: a sewn bundle, and one who has torn his open
def tuft(M, k=1., n=4, pal=('field', 'team')):
    """The sack's loose mouth beyond its knot; local z away from the head, -y up."""
    for i in range(n):
        a = 2 * pi * i / n + .5; d = V((C(a), S(a), 0)); L = (.17, .13, .19, .12, .15)[i % 5] * k; b = M.to_3x3(); keep(leaf([M @ (d * .006 * k), M @ (d * .035 * k + UP * L * .5), M @ (d * (.05 * k + L * .45) + UP * L)], [.018 * k, .040 * k, 0], .32, b @ (d + UP * .4), 0, pal[i % 2], .9), 9 if i < 3 else 1)
def bundle(P, up, k=1., r=.150, ink=1.4, ties=(.27, .52, .90), tail=True):
    """A shrouded body along the points P, from the knot over his head to his feet; up = the way he faces."""
    n = 13; Q = spline([V(p) for p in P], 41); L = sum((b - a).length for a, b in zip(Q, Q[1:])); up = V(up).normalized()
    pr = ((0, .20), (.035, .34), (.10, .66), (.17, .74), (.23, .62), (.27, .50), (.33, .80), (.41, 1.02), (.50, .90), (.62, .84), (.76, .66), (.90, .38), (.955, .50), (1., .56)); rs = []; X = []
    for t, w in pr:
        i = min(39, int(t * 40)); p = Q[i].lerp(Q[i + 1], t * 40 - i); d = (Q[min(40, i + 2)] - Q[max(0, i - 1)]).normalized(); u = (up - d * up.dot(d)).normalized(); s = d.cross(u); q = r * k * w; X.append((p, d, u, s, q))
        rs.append([p + s * C(a) * q * (1.12 if t < .9 else 1.25) + u * S(a) * q * (.98 if S(a) > 0 else .80) * (1 if t < .93 else .55) + u * (q * .12 if j == 2 else 0) for j, a in enumerate([2 * pi * j / 8 for j in range(8)])])
    o = keep(T(loft(rs, (True, True), 24), 'field', ink), 1.35); at = lambda t: next((tuple(mix_(x, y, clamp((t - a) / (b - a))) for x, y in zip(m, n_)) for (a, _), (b, _), m, n_ in zip(pr, pr[1:], X, X[1:]) if a <= t <= b))
    for t in ties: p, d, u, s, q = at(t); (keep if t < .8 else lambda o, k: detail(o))(hoop(lambda a: p + s * C(a) * q * 1.20 + u * S(a) * q * 1.06 + d * .010 * S(2 * a), .018 * k, 8), 9)
    for t0, t1, a in ((.27, .10, 1.0), (.27, .12, 2.1), (.28, .44, .9), (.28, .46, 2.2), (.53, .72, 1.5), (.89, .68, 1.1), (.89, .70, 2.0)):        # creases run from every knot
        S_ = []
        for v in (0, .5, 1): p, d, u, s, q = at(mix(t0, t1, v)); m = s * C(a) + u * S(a); S_.append((p + m * q * 1.09 + u * .004, m))
        detail(rib(S_, .013 * k, 'ink', ends=(1, 0)))
    if tail: p, d, u, s, q = X[0]; tuft(frame(p, -d, u), k)
    return at
mix_ = lambda a, b, t: a.lerp(b, t) if hasattr(a, 'lerp') else a + (b - a) * t
def head(M, k=.8, full=True):
    """The Pauper's head: hood, knot, slack face, two coins. Space of the unit's: mid skull at the origin, looking down -y."""
    A = M @ Matrix.Diagonal((k, k, k, 1)); R_ = lambda z, rx, yf, yb: kr((0, 0, z), rx, yf, yb, .004, 9, 0, 2.3)
    with within(A):
        T(loft([R_(-.175, .022, .088, -.02), R_(-.150, .046, .094, .02), R_(-.112, .050, .080, .03)], smooth=22), 'skin', .8); T(loft([R_(-.13, .044, .085, .03), R_(-.055, .052, .098, .04)], smooth=0), 'ink', 0)
        keep(T(loft([R_(-.076, .046, .108, .03), R_(-.036, .082, .101, .09), R_(-.008, .076, .098, .10), R_(.020, .088, .120, .11), R_(.060, .088, .104, .12), R_(.12, .04, .04, .07)], smooth=24), 'skin', .9), 1.4)
        leaf([(0, -.112, .030), (0, -.150, -.020), (0, -.108, -.054)], [.012, .020, .010], .9, (0, -1, .25), 0, 'skin', .6)
        for s in (-1, 1):
            leaf([(s * .008, -.120, .0), (s * .045, -.118, .0), (s * .088, -.080, -.004)], [.020, .046, .016], .12, (s * .45, -1, .1), 0, 'ink', 0); coin((s * .044, -.124, .004), (s * .40, -1, .28), .043); detail(leaf([(s * .058, -.030, -.130), (s * .072, .0, -.04)], [.028, .022], .45, (s, -.25, 0), 0, 'skin', .5))
        HP = [(.0, .205, .020, .082, 3.14), (.25, .145, .096, .044, 3.14), (.50, .062, .120, .020, 2.25), (.75, -.050, .120, .020, 1.72), (1., -.165, .138, .024, 1.90)]
        def hood(u, v):
            i = min(max(j for j in range(5) if HP[j][0] <= v + 1e-6), 3); w = (v - HP[i][0]) / (HP[i + 1][0] - HP[i][0]); z, r, y, a = (mix(HP[i][j], HP[i + 1][j], w) for j in (1, 2, 3, 4)); a = (u * 2 - 1) * a; fr = max(0, -C(a))
            return V((S(a) * r, y + C(a) * r * 1.2 - .030 * fr ** 3 * sm(.2, .4, v) * sm(.8, .5, v), z - (.045 if round(u * 8) % 2 else -.01) * sm(.84, 1, v)))
        keep(sheet(hood, 8, 4, .016, 'field', 'ink', 1.3, 38, ref=(0, 0, 0)), 9); H = frame((0, .085, .206), (0, .42, 1), (0, -1, .4))
        keep(hoop(lambda a: H @ V((C(a) * .036, S(a) * .036, 0)), .018, 6), 9); tuft(H @ Matrix.Translation((0, 0, .012)), 1.35, 4)
def hand4(M, side, k, spread, curl):
    """An open hand of a few strokes: local z along the fingers, -y its back."""
    with within(M @ Matrix.Diagonal((k, k, k, 1))):
        T(loft([kr((0, 0, z), rx, y, y, 0, 6) for z, rx, y in ((-.03, .024, .022), (.02, .042, .022), (.075, .052, .015))], smooth=25), 'skin', .8)
        for i in range(4):
            a = (i - 1.5) / 1.5 * spread; L = (.125, .155, .150, .120)[i if side > 0 else 3 - i]; d = V((S(a), 0, C(a))); b = V(((i - 1.5) * .029, 0, .062)); m = b + d * L * .54 - YY * L * .14; leaf([b, m, m + (d * C(curl) + YY * S(curl)) * L * .66], [.0125, .0150, .002], .9, (0, -1, 0), 0, 'skin', .7)
        leaf([(-side * .026, 0, .0), (-side * .082, .018, .050), (-side * .086, .060, .115)], [.019, .018, .003], .85, (0, -1, 0), 0, 'skin', .7)
def arm(a, b, c, side, k=1., open_=True, nrm=None, spread=.42, curl=.8, slv=True):
    """A thin arm: shoulder, elbow, wrist; the fingers go on along nrm[0], their back toward nrm[1]."""
    a, b, c = V(a), V(b), V(c); limb(a, b, [(-.05, .034 * k), (.15, .042 * k), (.6, .034 * k), (1.03, .034 * k)], 'skin', 6, .9, .3, (0, -.4, 1), 0); limb(b, c, [(-.10, .026 * k), (.06, .040 * k), (.5, .031 * k), (1., .026 * k)], 'skin', 6, .9, .3, (0, -.4, 1), 0)
    z, y = nrm or ((c - b), (0, -1, .4)); hand4(frame(c, z, y), side, k * 1.05, spread, curl)
    if slv:
        d = (b - a).normalized(); M = frame(a, d, (0, -1, .3)); L = (b - a).length
        detail(sheet(lambda u, v: M @ V((C(2 * pi * u) * (.055 + .030 * v) * k, S(2 * pi * u) * (.055 + .030 * v) * k, L * (-.10 + (.50 + .30 * abs(((u * 4) % 1) * 2 - 1)) * v))), 8, 1, .012, 'field', 'ink', 1., 25, True, ref=tuple(a + d * L * .3)))
def torso(top, foot, w, n=10, seed=0):
    """What shows of him under the head: the torn shawl over his bent back, down into the dark."""
    t0, t1 = V(top), V(foot); rr = random.Random(seed); J = [(.05 if i % 2 else -.03) * rr.uniform(.7, 1.3) for i in range(n)]
    detail(T(loft([[mix_(t0, t1, v) + V((C(a) * w * q * .8, S(a) * w * q * .62, 0)) for a in [2 * pi * i / 7 for i in range(7)]] for v, q in ((.1, .4), (.5, .82), (1., .8))], smooth=0), 'lining', .9))
    def fn(u, v): x = u * n; i = int(x + 1e-6) % n; f = x - int(x + 1e-6); a = 2 * pi * u; r = w * (.34 + .80 * S(pi * .5 * v) ** .8); p = t0.lerp(t1, v * .72); return p + V((S(a) * r, -C(a) * r * .74, -mix(J[i], J[(i + 1) % n], f) * v))
    g = [[fn(i / n, v) for i in range(n)] for v in (.02, .5, 1.)]; c = t0.lerp(t1, .45)
    keep(T(loft([[t0 + UP * .02] * n] + g + [[c.lerp(q, .82) + UP * .03 for q in g[-1]]], (False, True), 24), 'field', 1.3, back=('ink', lambda p: p.index >= 3 * n and p.normal.z < .3)), 9)

# ------------------------------------------------------------------ the pit: a wall of thrown-up earth round a black hole
PC = V((.14, -.34, 0)); NP = 18
def rim(a, r, z): return V((PC.x + S(a) * r[0], PC.y - C(a) * r[1], z))
bh = [(.195 + .085 * max(0, -C(2 * pi * i / NP)) - .075 * math.exp(-((i % NP - 0 if i < 9 else i - NP) / 1.6) ** 2)) * rg.uniform(.86, 1.16) for i in range(NP)]; jr = [rg.uniform(.94, 1.06) for _ in range(NP)]; rs = []
for (rx, ry), zf in (((.80, .60), lambda h: 0.), ((.735, .535), lambda h: h * .72), ((.665, .470), lambda h: h), ((.600, .405), lambda h: h * .86), ((.555, .365), lambda h: .012)): rs.append([rim(2 * pi * i / NP, (rx * jr[i], ry * jr[i]), zf(bh[i])) for i in range(NP)])
keep(T(loft(rs, (False, True), 0), 'hide', 1.4, back=('ink', lambda p: p.index >= 3 * NP)), 2)
G = [(S(a) * r, -C(a) * r * .60) for a, r in [(2 * pi * i / 14, (.46 if i % 2 else .27) * rg.uniform(.85, 1.1)) for i in range(14)]]
raw([V((PC.x, PC.y + .02, .022))] + [V((PC.x + x, PC.y + .02 + y, .022)) for x, y in G], [(0, i + 1, (i + 1) % 14 + 1) for i in range(14)], 'glow', 0., [1.] + [.0 if i % 2 else .35 for i in range(14)], UP)       # the cold light at the bottom
for a, r, L in ((1.0, 1.02, .10), (2.2, 1.0, .13), (3.9, 1.03, .12), (5.35, 1.0, .10), (.45, 1.05, .08), (4.6, 1.05, .10)): p = rim(a, (.70 * r, .505 * r), .07); (keep if L > .125 else detail)(slab(p, UP + V((S(a), -C(a), 0)) * .7, L, L * .8, L * .55, (S(a), -C(a), .3), int(a * 31), 'hide', .9, top=.5))      # clods

# ------------------------------------------------------------------ the cart, tipped on its tail at the edge
CX, TH = .02, .84; E = V((0, C(TH), S(TH))); N_ = V((0, -S(TH), C(TH))); B0 = V((CX, .035, .245))
def bd(x, l, h=0.): return B0 + XX * x + E * l + N_ * h
BL, BW = .92, .36
T(loft([[bd(-BW, l, h), bd(BW, l, h), bd(BW, l, h - .045), bd(-BW, l, h - .045)] for l, h in ((-.02, 0), (BL, 0))], (True, True), 0), 'wood', 1.3)
for x in (-.18, .0, .18): rib([(bd(x, .0, .004), N_), (bd(x + .012, .5, .004), N_), (bd(x, BL, .004), N_)], .011, 'ink', ends=(1, 1))
for s in (-1, 1):       # flared sides, each one long board, sprung at the tail
    f = lambda l, o, h: bd(s * (BW + o), l, h)
    for h0, h1, l0, l1, e0, e1 in ((-.03, .115, -.05, BL + .03, .0, .055), (.130, .255, .06, BL + .06, .060, .115)): keep(T(loft([[f(l, e0 - .018, h0), f(l, e0 + .018, h0), f(l, e1 + .018, h1 - (.03 if i == 0 else 0)), f(l, e1 - .018, h1 - (.03 if i == 0 else 0))] for i, l in enumerate((l0, l1))], (True, True), 0), 'wood', 1.2), 1.4)
    for l in (.16, .62): detail(T(loft([[f(l + d, .0, -.06), f(l + d, .042, -.06), f(l + d, .155, .29), f(l + d, .120, .29)] for d in (-.026, .026)], (True, True), 0), 'iron', .7))
    a = bd(s * .27, .50, -.055); P = [a, bd(s * .28, BL, -.055), bd(s * .30, BL + .25, .0), bd(s * .315, BL + .44, .085)]; keep(T(tube(P, [.036, .038, .032, .022], 6, 7, smooth=0), 'wood', 1.2), 2.)       # the shafts, up in the air
    detail(hoop(lambda q: bd(s * .303, BL + .30, .018) + XX * C(q) * .036 + N_ * S(q) * .036, .016, 7))
beam(bd(-.42, BL + .28, .015), bd(.40, BL + .33, .02), .024, 'wood', .9, 5, .020)
T(loft([[bd(-BW - .05, l, h), bd(BW + .05, l, h), bd(BW + .10, l, .20 + h * .1), bd(-BW - .10, l, .23 + h * .1)] for l, h in ((BL - .02, 0), (BL + .022, 0))], (True, True), 0), 'wood', 1.)
AX = bd(0, .40, -.10); beam(AX - XX * .52, AX + XX * .52, .034, 'iron', .9, 6)
def wheel(c, ax, r, w=.036, n=8, skip=()):
    M = frame(c, ax, (0, 0, 1)); R3 = M.to_3x3(); keep(T(loft([[M @ V((C(2 * pi * i / 14) * q, S(2 * pi * i / 14) * q, z)) for q, z in ((r, -w), (r * 1.05, 0), (r, w), (r * .84, w * .9), (r * .84, -w * .9))] for i in range(14)], closed=True, smooth=0), 'wood', 1.2), 1.5)
    for i in range(n):
        if i in skip: continue
        d = R3 @ V((C(2 * pi * i / n + .2), S(2 * pi * i / n + .2), 0)); limb(c + d * .03, c + d * r * .90, [(0, .026), (.5, .020), (1, .030)], 'wood', 4, .8, .1, ax, 0) if c.x > 0 else detail(beam(c + d * .03, c + d * r * .90, .024, 'wood', .8, 4))
    T(loft([[M @ q for q in ring((0, 0, z), k, None, 7)] for z, k in ((-w * 1.7, .04), (-w * 1.5, .075), (w * 1.5, .075), (w * 2.4, .035))], (True, True), 0), 'metal', .8)
    for i in range(4): d = R3 @ V((C(pi * i / 2 + .5), S(pi * i / 2 + .5), 0)); e = R3 @ V((-S(pi * i / 2 + .5), C(pi * i / 2 + .5), 0)); detail(leaf([c + d * r * 1.045 - e * .07, c + d * r * 1.065, c + d * r * 1.045 + e * .07], [w * 1.1] * 3, .4, d, 0, 'iron', .5))
WR_ = AX.z - .012
wheel(V((CX - .535, AX.y, WR_)), (1, .06, .07), WR_ / 1.05); wheel(V((CX + .545, AX.y + .01, WR_)), (1, -.10, -.09), WR_ / 1.05, skip=(2,))
# its load: sewn, roped, sliding head first
bundle([bd(-.10, -.20, .06) , bd(-.13, .10, .13), bd(-.17, .42, .13), bd(-.20, .84, .10)], N_, 1.02)
bundle([bd(.26, .03, .10), bd(.22, .30, .13), bd(.17, .58, .13), bd(.13, .98, .12)], N_ + XX * .2, .98)
bundle([bd(-.33, .42, .22), bd(-.12, .56, .29), bd(.10, .74, .27), bd(.36, .98, .24)], N_, .96)
# the cover, thrown back over its head and hanging down behind
def cover(u, v):
    x = mix(-.47, .47, u); P = cover.P; i = min(23, int(v * 24)); p = P[i].lerp(P[i + 1], v * 24 - i); w = (1 if round(u * 10) % 2 else -1); f = .022 * w * (.3 + v); t = max(0, v - .55) / .45
    return V((CX + x * (1 + .10 * v) + .05 * t, p.y + f, p.z + f * .4 - (.10 if w > 0 else -.04) * t ** 2 - .10 * abs(x / .47) ** 2.5 * (1 - v) + .02 * S(x * 14) * (1 - v)))
cover.P = spline([bd(0, .83, .28), bd(0, .93, .345), bd(0, BL + .10, .24), V((0, .93, .90)), V((0, .985, .58)), V((0, .955, .25))], 25)
for u in (.1, .3, .5, .7, .9):       # folds, and the rope that held it down
    P = [cover(u, v) for v in (.30, .55, .80, .985)]; detail(leaf([p + V((0, .016, 0)) for p in P], [0, .014, .020, .026], .3, (0, 1, .1), 0, 'ink', 0))
rope([cover(u, v) + V((0, .024, .01)) for u, v in ((.02, .22), (.25, .42), (.52, .56), (.78, .68), (.99, .80))], .017, 9); rope([cover(u, v) + V((0, .030, .01)) for u, v in ((.98, .22), (.75, .40), (.50, .55), (.24, .70), (.01, .84))], .017, 9)
CV = keep(sheet(cover, 10, 7, .016, 'lining', 'lining', 1.5, 28, ref=(CX, .45, .45)), 1.4)

# ------------------------------------------------------------------ and out again
torso((.10, -.70, .36), (.12, -.56, .02), .200, seed=2); head(frame((.09, -.775, .465), (-.04, .22, 1), (-.16, -1, .30)), .86)
arm((-.06, -.68, .30), (-.20, -.82, .27), (-.235, -.835, .125), -1, 1.05, nrm=((-.10, -.75, -.60), (0, -.5, 1))); arm((.27, -.68, .30), (.40, -.80, .30), (.36, -.835, .135), 1, 1.05, nrm=((-.05, -.75, -.60), (0, -.5, 1)))
torso((.52, -.38, .36), (.46, -.36, .02), .170, seed=5); head(frame((.545, -.435, .465), (.12, .35, 1), (.42, -1, .55)), .78)
arm((.63, -.36, .32), (.78, -.40, .50), (.755, -.47, .72), 1, 1.05, nrm=((-.10, -.15, 1), (.1, -1, .1)), curl=.55); arm((.38, -.38, .30), (.30, -.50, .20), (.36, -.58, .16), -1, .9, nrm=((.2, -1, .1), (0, -.3, 1)))
head(frame((-.27, -.375, .275), (-.16, .30, 1), (-.45, -1, .55)), .76); torso((-.24, -.32, .19), (-.20, -.28, .0), .150, 8, 7)
arm((-.36, -.34, .10), (-.45, -.43, .22), (-.455, -.515, .235), -1, .95, nrm=((-.18, -.9, -.45), (-.1, -.5, 1)), slv=False)
for p, q, w, s, d in (((.16, -.26, .0), (.20, -.27, .22), (.17, -.31, .43), 1, (-.15, -.2, 1)), ((-.02, -.14, .0), (-.05, -.18, .20), (.01, -.22, .37), -1, (.25, -.25, 1))): N0 = len(F.new); arm(p, q, w, s, 1.0, nrm=(d, (0, -1, .15)), curl=.5, slv=False)       # hands out of the dark
detail(F.new[N0:])        # the farther one

# ------------------------------------------------------------------ the crossbar they share, with a coin for every name
HX, HY = -.745, .40; q = lambda z: V((HX + .06 * z - .03, HY + .05 * z, z)); drift(HX, HY - .02, .20, .15, .12, 0, seed=4)
keep(T(loft([[q(z) + V((x * w, y * .032, 0)) for x, y in ((-1, -.6), (0, -1), (1, -.6), (1, .8), (-1, .8))] for z, w in ((0, .062), (.55, .056), (1.36, .050), (1.46, .012))], (True, True), 0), 'wood', 1.2), 2)
A, B = q(1.18) + V((-.235, -.045, .045)), q(1.18) + V((.36, -.045, -.055)); keep(T(loft([[p + V((0, y, z)) for y, z in ((-.022, -h), (-.022, h), (.022, h), (.022, -h))] for p, h in ((A, .030), (A.lerp(B, .1), .052), (A.lerp(B, .9), .046), (B, .022))], (True, True), 0), 'wood', 1.2), 2)
for t in (0, 1): a = q(1.18) + V((-.075 if t else .075, -.070, -.075)); b = q(1.18) + V((.075 if t else -.075, -.070, .075)); detail(beam(a, b, .017, 'own', .6, 4))
for t, L in ((.10, .13), (.68, .16), (.84, .11), (.98, .15)): p = A.lerp(B, t) + V((0, -.030, -.03)); keep(beam(p, p - UP * L, .0095, 'own', .4, 3), 9); coin(p - UP * (L + .035), (.1, -1, .25), .044)
BM = frame(q(.60) + V((0, -.052, 0)), (.05, .10, 1), (.12, -1, .10)); LID = [(-.105, -.27), (.105, -.27), (.190, .10), (.110, .27), (-.110, .27), (-.190, .10)]       # a coffin's lid nailed to the post
lid = keep(T(loft([[BM @ V((x * k, y, z * k)) for x, z in LID] for y, k in ((.03, 1.), (-.008, 1.), (-.026, .90))], (True, True), 0), 'field', 1.2), 2); rs = []
for i, (x, z) in enumerate(LID): d = V((x, 0, z)).normalized(); p = V((x, 0, z)); rs.append([BM @ (p + d * .020), BM @ (p - YY * .034), BM @ (p - d * .030 - YY * .020), BM @ (p + YY * .02)])
T(loft(rs, closed=True, smooth=0), 'wood', .8)

# ------------------------------------------------------------------ the bowl of grave fire on three lashed poles
FC = V((.735, .60, .80))
for a in (.5, 2.6, 4.6): d = V((S(a), -C(a), 0)); b = FC + d * (.20 if a != 2.6 else .23); keep(T(tube([V((b.x, b.y, 0)), FC + d * .12 - UP * .34, FC + d * .235 + UP * .10], [.034, .030, .016], 5, 4, smooth=0), 'wood', 1.), 2)
keep(hoop(lambda a: FC - UP * .345 + V((C(a) * .112, S(a) * .112, .014 * S(2 * a))), .026, 8), 9); keep(bowl(FC - UP * .13, .195, .14, 'iron', 8, 1.2), 2)
for i in range(8): a = 2 * pi * i / 8; d = V((C(a), S(a), 0)); detail(leaf([FC + d * .185 - UP * .03, FC + d * .240 + UP * .035, FC + d * .235 + UP * .12], [.026, .022, 0], .7, d, 0, 'iron', .7))
rs = [[FC + V((C(a) * r, S(a) * r, z)) for a in [2 * pi * i / 8 for i in range(8)]] for r, z in ((.185, -.022), (.212, -.012), (.205, .012), (.180, .012))]; T(loft(rs, (False, False), 0), 'metal', .7)

# ------------------------------------------------------------------ the spade, left standing in the heap
drift(-.74, -.08, .20, .17, .15, .3, seed=9); SP = frame((-.735, -.095, .06), (-.13, .20, 1), (.42, -1, .25)); K2 = .86
with within(SP @ Matrix.Diagonal((K2, K2, K2, 1))):
    keep(T(loft([[V((x * w, .010 * abs(x), z)) if x else V((0, y, z)) for x, y in ((1, 0), (0, -.022), (-1, 0), (0, .014))] for z, w in ((-.04, .10), (.08, .165), (.30, .172), (.335, .150))], smooth=0), 'steel', 1.3, back=('iron', lambda p: p.index % 4 in (1, 2))), 2)
    detail(leaf([(-.160, -.004, .325), (0, -.012, .330), (.160, -.004, .325)], [.014, .019, .014], .9, (0, -1, 0), 0, 'iron', .7)); T(tube([(0, -.008, .24), (0, -.004, .40), (0, 0, .50)], [.020, .034, .030], 6, 3, smooth=0), 'iron', .8)
    keep(T(tube([(0, 0, .40), (.012, 0, .75), (0, 0, 1.10)], [.027, .025, .025], 6, 4, smooth=0), 'wood', 1.), 2); beam((-.10, 0, 1.115), (.10, 0, 1.10), .027, 'wood', .9, 5); detail(hoop(lambda a: V((C(a) * .031, S(a) * .031, 1.05)), .013, 6))

# ------------------------------------------------------------------ the toll box
TB = place((.60, -.835, .03), 1, (0, .05, -.24))
with within(TB):
    keep(T(loft([[V((x * .135 * k, y * .085 * k, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, k in ((-.03, .92), (.115, 1.06), (.115, .90), (.075, .86))], (True, True), 0), 'wood', 1.1, back=('ink', lambda p: p.index >= 8)), 9)
    for x in (-.075, .075): detail(T(loft([[V((x + d, y, z)) for y, z in ((-.100, -.03), (-.086, -.03), (-.088, .128), (-.105, .128))] for d in (-.018, .018)], (True, True), 0), 'metal', .5))
    T(loft([[V((x * .145, y, z)) for x in (-1, 1)] + [V((x * .145, y + .020, z + .02)) for x in (1, -1)] for y, z in ((.085, .115), (.155, .25))], (True, True), 0), 'wood', 1.)
    for i in range(7): a = i * 2.4; coin((C(a) * .075, S(a) * .040, .105 + .012 * (i % 3) + .02 * (i == 6)), (C(a) * .5, S(a) * .5 - .3, 1), .046, i % 2 == 0) if i in (0, 3, 6) else detail(coin((C(a) * .075, S(a) * .040, .105 + .012 * (i % 3)), (C(a) * .5, S(a) * .5 - .3, 1), .046, False))
for x, y, z in ((.40, -.93, .012), (.335, -.90, .02), (-.02, -.945, .012), (.76, -.71, .03), (-.38, -.86, .012), (-.52, -.60, .012)): o = coin((x, y, z), (.1 * S(x * 40), -.15, 1), .046); detail(o)

# ------------------------------------------------------------------ wear, dust
U.use('worn'); arrow(bd(.05, .72, .36), (0, -.6, 1), (.2, 0, .3)); arrow(BM @ V((.06, -.03, .10)), (.1, -1, .1), (.2, 0, .3)); arrow(cover(.7, .55), (0, 1, .4), (.2, 0, .2))
for u, v in ((.32, .62), (.72, .72)): p = cover(u, v) + V((0, .024, 0)); leaf([p + V((-.07, 0, .05)), p, p + V((.06, 0, -.07))], [0, .040, 0], .2, (0, 1, .2), 0, 'ink', 0)
rib([(BM @ V((x, -.034, z)), BM.to_3x3() @ V((0, -1, 0))) for x, z in ((-.10, .24), (-.03, .10), (-.08, .0), (.02, -.14))], .016, 'ink')
U.use('base')
for a in ((-.55, .82, .22, .12, .08, .2), (.30, .90, .20, .08, .06, 0), (.90, .20, .08, .16, .06, 0), (-.90, .72, .08, .16, .06, 0)): detail(drift(*a, seed=int(abs(a[0] * 77))))
# ------------------------------------------------------------------ the seven kits
U.kit(sign={'M': BM @ Matrix.Diagonal((.56, 1, .56, 1)), 'on': [lid]}, beacons={'at': FC, 'k': .82}, embers=[{'at': A + V((.03, 0, .05)), 'k': .75}], spires={'at': bd(0, BL + .10, .05), 'r': .34, 'k': .60}, crowns=[{'at': q(1.38), 'r': .10, 'k': .5}],
      ridges=[{'pts': [bd(-BW - .10, l, .24) for l in (.20, .50, .85)], 'k': .42}, {'pts': [bd(BW + .10, l, .24) for l in (.20, .50, .85)], 'k': .42}], horns=[{'at': bd(s * (BW + .05), -.02, .06), 's': s, 'k': .6} for s in (-1, 1)], arcs=[(q(1.45), bd(-.3, BL + .4, .1)), (bd(.3, BL + .4, .1), FC + UP * .3)])
U.finish(light=2200)
