"""Boiling Vents, Ink Legend: the sea floor's own chimneys, and the Steamcallers' shell put on the tallest of them like a hat. A crooked black smoker, all ledges and crust, blows a great knobbed whelk in the side's
colour off its own mouth: it leans back, steam pours out from under it, and in its lip it boils. On the left a smaller vent holds up a scallop for an awning over the door, on the right another whelk has just been
tipped the other way; copper pipes run down from all three into a crater pool that cooks in front (Bronze). Shell, boil, bubbles, vents and steam are the Steamcaller's own (units/steamcaller.py): build both after a change."""
import os, sys; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_h, '..'), os.path.join(_h, '..', 'units')]
from ink_build import *
from build_humans import lay, small, standard, weigh
from race_tidefolk_ink import *
import race_tidefolk_ink as RT, steamcaller as SC
from race_elves_ink import within
U = InkBuilding('t_fire', ground='dirt'); U.use('base'); keep(F.new[:], 3); PLINTH = F.new[:]
U.palette(**{k: v for k, v in RT.TIDE.items() if k not in ('cloth', 'clothD', 'skin', 'hair', 'ownD')}, stone=('#564b72', '#2c2446', '#0e0919'), skin=('#fffaf0', '#cfc3d4', '#6c5c7c'), ownD=('#d3c3d2', '#8f7c9e', '#43345c'), dirt=('#8b7f9c', '#5d5274', '#2a2140'), wood=('#b79a78', '#7a5d4c', '#33222a'))
rg = random.Random(4); LITE = []
TL, TM, TR, TB = V((-1, -.5, 0)), V((0, -.5, 0)), V((1, -.5, 0)), V((0, .5, 0))          # the middles of its tiles
def recolour(o, pick):
    uv = o.data.uv_layers['UV'].data
    for p in o.data.polygons:
        k = pick(p)
        if k:
            for l in p.loop_indices: uv[l].uv = ((PAL[k] + .5) / NPAL, uv[l].uv[1])
    return o
# ------------------------------------------------------------------ a black smoker: a crooked stack, a ledge of crust wherever it once stood still
def smoker(P, R, ledges, n=9, seed=0, crust='ownD', k=2.2, ink=1.4, foot=1.35, crown=.10):
    """P, R: its path and radii; ledges = [(t, out, a)]: a shelf that juts out by `out` radii, most of all toward the angle a, pale on top, black beneath, its edge hanging down in teeth.
    Its foot runs out in roots, its mouth stands up in points. Returns the part and at(t) -> (point, radius)."""
    g = random.Random(seed); Q = spline([V(p) for p in P], 41); W = spline(R, 41); J = [g.uniform(-.10, .10) for _ in range(n)]; A = [2 * pi * (j + .5) / n for j in range(n)]; h = Q[-1].z - Q[0].z
    def c(t): f = clamp(t) * 40; i = min(39, int(f)); return Q[i].lerp(Q[i + 1], f - i), mix(W[i], W[i + 1], f - i)
    def rg_(t, m, dz=0., wob=1.): p, r = c(t); f = lambda q, j: q(j) if callable(q) else q; return [p + V((C(a), S(a), 0)) * r * f(m, j) * (1 + wob * (J[j] + g.uniform(-.04, .04))) + UP * f(dz, j) for j, a in enumerate(A)]
    rs = [rg_(0, lambda j: foot if j % 2 else 1.06), rg_(.07 / h, lambda j: foot * .86 if j % 2 else .98)]; f0 = 2
    for t, o, a0 in sorted(ledges):
        w = lambda j, k=1.: 1 + o * k * (.35 + .65 * max(0, C(A[j] - a0)) ** .7); d = .012 / h
        rs += [rg_(t - .07 / h, .92), rg_(t, w, lambda j: -.035 - .055 * (w(j) - 1) / o if j % 2 else -.012), rg_(t + d, lambda j: w(j, .96), wob=1.), rg_(t + 2.4 * d, .93)]
    rs += [rg_(1, 1.12, lambda j: crown if j % 3 == 1 else crown * .25 if j % 3 else 0), rg_(1, .74, lambda j: crown * .7 if j % 3 == 1 else 0, .6), rg_(1 - .10 / h, .58, wob=.5)]; m = len(rs); e = f0 + 4 * len(ledges)
    def pick(p):
        r = p.index // n
        if p.index >= (m - 1) * n: return 'ink'
        if r >= m - 3: return crust if r == m - 3 else 'ink'
        if f0 <= r < e: return {2: crust, 0: 'ink'}.get((r - f0) % 4)
    o = keep(recolour(T(loft(rs, (False, True), 0), 'stone', ink), pick), k); return o, c
def seam(o, c, a, t0, t1, w=.018, seed=0, pal='glow'):
    """A crack in its side with the heat in it."""
    g = random.Random(seed); P = []
    for i in range(5): t = mix(t0, t1, i / 4); p, r = c(t); b = a + g.uniform(-.22, .22) * (1 if i % 2 else -1); P.append(p + V((C(b), S(b), 0)) * r * 1.3)
    lay([o], P, w * 1.9, 'ink', .006, 9); q = lay([o], P, w, pal, .014, 9); LITE.extend(F.new[-2:]); return q
def shell(M, full=True, spk='own'):
    """The Steamcaller's shell, dyed: the whorls in the side's colour, knobs, lip and grooves as they grew."""
    with within(M):
        n0 = len(F.new); SC.conch(full); b = F.new[n0]; m = len(SC.SEC); n = int(SC.TURNS * (11 if full else 8))
        recolour(b, lambda p: None if p.index // m >= n + 2 or p.index % m in (3, 6) else 'own' if p.index % m == 4 else 'field'); n1 = len(F.new); SC.boil(); keep(F.new[n1:], 1.5)
        L = [(SC.onw(t, 1.12, .30), SC.whorl(t)[2]) for t in [SC.TURNS * .86 * i / 40 for i in range(41)]]
    LITE.extend([o for o in F.new[n0 + 1:n1] if len(o.data.vertices) < 14 and (not full or max(v.co.z for v in o.data.vertices) > 0) and F.new.index(o) % (3 if full else 2) == 0]); return b
def steam(b, d, x, L, w, nrm=(0, -1, .6), turn=1.05, th=.62):
    """Steam as this people draw everything: it swells out of a point, leans, and rolls itself up; one side pale, one in shade."""
    b, d, x = V(b), V(d).normalized(), V(x); x = (x - d * x.dot(d)).normalized(); r = L * .30; c = b + d * L * .66 + x * r * .95
    P = [b - d * L * .04, b + d * L * .22 - x * L * .07, b + d * L * .50 - x * L * .02] + [c + (-x * C(a) + d * S(a)) * r * q for a, q in ((.55, 1.), (1.55, .98), (2.6, .90), (3.7, .74), (4.7, .52), (5.6, .30))[:int(round(3 + 5.7 * (turn - .5)))]]
    m = len(P); W = [w * .45, w * .95, w * 1.30, w * 1.35, w * 1.2] + [w * mix(1.0, .5, i / max(1, m - 6)) for i in range(m - 6)] + [0]; return keep(leaf(P, W, th, nrm, 11, 'skin', 1.1, 40, half='own'), 2.4)
def pipe(P, r, bands=(), flare=None, n=7, k=2.4):
    """A copper pipe with collars on it."""
    Q = spline([V(p) for p in P], 21); o = keep(T(tube(Q[::2], [r] * 11, n, 11, smooth=50), 'metal', 1.2), k); X = lambda i: (Q[min(i + 1, 20)] - Q[max(i - 1, 0)]).normalized()
    for i in bands: M = frame(Q[i], X(i), (0, -1, .3)); T(loft([[M @ q for q in ring((0, 0, z * r), r * w, None, n)] for z, w in ((-.55, .9), (-.40, 1.42), (.40, 1.42), (.55, .9))], smooth=0), 'metal', .8)
    if flare: M = frame(Q[-1], X(20), (0, -1, .3)); T(loft([[M @ q for q in ring((0, 0, z * r), r * w, None, n)] for z, w in ((-.8, .9), (.2, 1.3), (1.1, 2.0), (1.1, 1.6), (.2, .9))], (True, True), 0), 'metal', 1., back=('ink', lambda p: p.index >= 3 * n))
    return Q
def worms(c, n, h, r=.10, seed=0, lean=(0, 0)):
    """Tube worms: pale crooked pipes with a mauve plume."""
    g = random.Random(seed); c = V(c)
    for i in range(n):
        a = 2 * pi * i / n + g.uniform(-.3, .3); b = c + V((C(a), S(a), 0)) * r * (.35 + .65 * (i % 2)); H = h * g.uniform(.6, 1.1); d = V((C(a) * .22 + lean[0], S(a) * .22 + lean[1], 1)).normalized(); t = b + d * H + V((C(a + 1), S(a + 1), 0)) * .03; w = .030
        n1 = len(F.new); keep(T(tube([b - UP * .02, b + d * H * .5 - V((C(a + 1), S(a + 1), 0)) * .015, t], [w * .85, w * .9, w * 1.15], 5, 4, smooth=0), 'bone', .8), 1.5)
        keep(leaf([t - d * .01, t + d * .07 + V((C(a), S(a), 0)) * .02, t + d * .15 + V((C(a), S(a), 0)) * .07], [w * .8, w * 1.25, 0], .7, (C(a) * .3, -1, .3), 0, 'flesh', .8), 1.5); LITE.extend(F.new[n1:] if i % 2 else F.new[n1:n1])

# ------------------------------------------------------------------ the tall one at the back, and its hat
ST, cT = smoker([TB + V(p) for p in ((.0, -.06, 0), (.05, -.05, .22), (-.05, -.10, .52), (.04, -.13, .86))], [.385, .33, .285, .32], [(.24, .42, -2.3), (.50, .50, -.5), (.76, .42, 2.6)], 11, 1, k=3)
SP = TB + V((.03, -.17, 1.03)); SM_ = Matrix.Translation(SP) @ Euler((-.40, .10, .16)).to_matrix().to_4x4() @ Matrix.Diagonal((1.38, 1.30, 1.00, 1)); SH = shell(SM_); sp = lambda p: SM_ @ V(p)
with within(SM_):
    for x, z, r in ((-.10, -.13, .042), (.045, -.155, .054), (.120, -.085, .030)): SC.bubble(SC.MC + V((x, 0, z)) + SC.MN * .015, r)
    a = SC.whorl(SC.TURNS)[0]; T(loft([ring(a + UP * z, r, None, 7) for z, r in ((-.16, .062), (-.02, .058), (.03, .070), (.03, .046), (-.03, .040))], (True, True), 0), 'own', 1., back=('ink', lambda p: p.index >= 28))
TOP = sp(SC.whorl(SC.TURNS)[0]); steam(TOP - UP * .04, (.10, .05, 1), (1, .2, 0), .40, .068)
for a, L, w in ((-2.55, .56, .085), (-.55, .60, .090), (.75, .46, .080), (2.35, .46, .080)): d = V((C(a), S(a), 0)); p, r = cT(.96); steam(p + d * r * .55, d * 1.2 + UP * .02, UP, L, w, d.cross(UP) + V((0, -.4, .3)))
seam(ST, cT, -1.95, .28, .50, seed=1); seam(ST, cT, -.45, .55, .77, seed=2); seam(ST, cT, 1.2, .28, .50, seed=3); seam(ST, cT, 2.9, .55, .77, seed=4)

# ------------------------------------------------------------------ left: the door, under a scallop
SA, cA = smoker([TL + V(p) for p in ((.10, .10, 0), (.08, .17, .20), (.14, .22, .50), (.08, .20, .78))], [.31, .235, .20, .20], [(.36, .5, .4), (.72, .42, 2.4)], 9, 5)
AM = frame(cA(1)[0] + V((0, .10, .04)), (-.24, -1, .40), (0, -.36, -1)); sf = scallop(AM, .74, 6, 2.35, .20, .024, 'field', 'field', 'own', 4, r0=.14, th=.026, ink=1.6, rimw=.026, tip=.10, edge=.16)
for i in range(1, 12, 2): keep(leaf([sf(i / 12, v) + AM.to_3x3() @ V((0, .032, 0)) for v in (.12, .55, .98)], [.012, .020, .016], .7, AM.to_3x3() @ YY, 0, 'own', .5, 0), 1.8)
DR = [(-.115, 0), (.115, 0), (.13, .20), (.085, .36), (0, .43), (-.085, .36), (-.13, .20)]; DM = frame(cA(.0)[0] + V((-.02, -.26, .02)), (0, .10, 1), (-.10, -1, 0)); dec(DM, [(x * 1.35, z * 1.14 - .01) for x, z in DR], 'own', .015); dec(DM, DR, 'ink', .022)
steam(cA(.95)[0], (.1, .1, 1), (-1, .1, 0), .52, .080)
seam(SA, cA, 2.6, .38, .66, seed=5); seam(SA, cA, .9, .38, .66, seed=6)

# ------------------------------------------------------------------ right: a smaller whelk, tipped the other way
SB_, cB = smoker([TR + V(p) for p in ((-.02, .12, 0), (-.06, .11, .26), (.02, .12, .48), (-.04, .11, .72))], [.36, .27, .23, .245], [(.36, .5, -1.9), (.74, .42, .5)], 9, 9)
BM = Matrix.Translation(TR + V((-.05, .10, .88))) @ Euler((-.42, -.10, .62)).to_matrix().to_4x4() @ Matrix.Diagonal((.92, .88, .66, 1)); SB2 = shell(BM, False)
p, r = cB(.97)
for a, L, w in ((-2.9, .40, .062), (.9, .36, .060)): d = V((C(a), S(a), 0)); steam(p + d * r * .5, d * 1.2 + UP * .02, UP, L, w, d.cross(UP) + V((0, -.4, .3)))
seam(SB_, cB, -1.9, .38, .68, seed=7); seam(SB_, cB, 1.3, .38, .68, seed=8)
SC_, cC = smoker([TM + V(p) for p in ((-.57, -.27, 0), (-.56, -.26, .12), (-.59, -.25, .25))], [.13, .10, .105], [(.55, .55, -1.2)], 7, 12, crown=.06)

# ------------------------------------------------------------------ in front, the crater that cooks
PC = TM + V((-.02, -.06, 0)); n = 12; J = [rg.uniform(.92, 1.10) for _ in range(n)]
rr = lambda r, z, w=1.: [PC + V((C(2 * pi * i / n) * r * mix(1, J[i], w), S(2 * pi * i / n) * r * mix(1, J[i], w), z)) for i in range(n)]
T_ = lambda j, a, b: a if j % 2 else b          # its lip stands up in points, a lower basin runs over in front
def rz(r, z0, z1, w=1.): return [V((p.x, p.y, T_(i, z0, z1))) for i, p in enumerate(rr(r, 0, w))]
CR = keep(recolour(T(loft([rr(.50, 0), rr(.47, .06), rz(.405, .08, .07), rz(.375, .19, .16), rz(.43, .33, .20), rz(.375, .345, .22), rz(.295, .25, .24, .6), rr(.27, .16, .4)], (False, False), 0), 'stone', 1.4), lambda p: {1: 'ownD', 4: 'bone', 5: 'ink', 6: 'ink'}.get(p.index // n)), 3)
W0 = PC + UP * .200; q = lambda a, k, h=0.: W0 + V((C(a), S(a), 0)) * .285 * k + UP * h
T(loft([[q(2 * pi * i / 10, k, h) for i in range(10)] for k, h in ((1.0, .0), (.55, .012), (.05, .016))], (False, True), 20), 'dark', .4)
for i in range(3): a0 = 2 * pi * i / 3; keep(leaf([q(a0 + 2.6 * j / 6, mix(.98, .10, (j / 6) ** .9), .022) for j in range(7)], [.012, .034, .040, .036, .028, .018, 0], .3, UP, 11, 'glow' if i else 'el', 0, 60), 1.8)
for x, y, r in ((-.17, -.10, .050), (.14, -.15, .062), (.19, .05, .038)): SC.bubble(W0 + V((x, y, .03)), r)
BB = TM + V((.36, -.33, 0)); T(loft([ring(BB + UP * z, r, None, 7, phase=.3) for r, z in ((.155, 0), (.150, .07), (.165, .11), (.125, .115), (.115, .07))], (False, True), 0), 'stone', 1., back=('ownD', lambda p: 14 <= p.index < 21)); T(loft([ring(BB + UP * .085, .118, None, 7, phase=.3)] * 1 + [ring(BB + UP * .092, .02, None, 7)], (False, True), 0), 'dark', 0); leaf([BB + V((-.08, .03, .10)), BB + V((0, .05, .102)), BB + V((.06, 0, .10)), BB + V((.02, -.05, .10))], [0, .022, .024, 0], .3, UP, 7, 'glow', 0)

# ------------------------------------------------------------------ copper
pipe([sp((.26, -.10, -.24)), sp((.30, -.24, -.34)), (.50, -.02, .60), (.50, -.20, .50), (.38, -.36, .46), (.27, -.45, .34), (.24, -.48, .22)], .058, (5, 12, 17))
pipe([cA(.62)[0], cA(.55)[0] + V((.22, -.06, .06)), (-.62, -.32, .54), (-.48, -.40, .50), (-.34, -.48, .38), (-.29, -.51, .20)], .048, (8, 15))
pipe([cB(.42)[0], cB(.42)[0] + V((-.26, -.10, .02)), (.60, -.62, .34), (.48, -.66, .40), (.33, -.64, .38), (.24, -.62, .22)], .044, (8, 14))

# ------------------------------------------------------------------ what lives here
worms(TB + V((.32, .28, 0)), 5, .42, .10, 3, (0, .05)); worms(TB + V((-.36, .24, 0)), 4, .34, .08, 5, (.05, .1)); worms(TL + V((.43, .30, 0)), 4, .30, .09, 7); worms(TR + V((.29, .28, 0)), 4, .34, .08, 9, (0, .05)); n1 = len(F.new); worms(TL + V((-.36, .34, 0)), 3, .26, .07, 11); LITE.extend(F.new[n1:])
SG_ = frame(TR + V((-.16, -.33, .13)), (-.03, .16, 1), (-.10, -1, .16)); n0 = len(F.new); fs = scallop(SG_, .46, 6, 2.05, .10, .010, 'field', 'field', 'own', 2, r0=.12, th=.024, rimw=.020, ink=1.3, tip=.12, edge=.24); on = [F.new[n0]]          # the sign: a scallop stood against the smoker, on a paw of rock
for i in (1, 3, 9, 11): keep(leaf([fs(i / 12, v) - SG_.to_3x3() @ V((0, .008, 0)) for v in (.10, .55, .96)], [.008, .014, .011], .5, SG_.to_3x3() @ -YY, 0, 'own', .4, 0), 1.5)
for x, w, h in ((-.10, .10, .16), (.11, .11, .20), (.0, .12, .12)): slab(TR + V((-.16 + x, -.34, -.01)), (x * .8, -.05, 1), h, w, .09, (0, -1, 0), int(x * 100) + 40, 'stone')
SGN = {'M': SG_ @ Matrix.Translation((0, 0, .27)) @ Matrix.Diagonal((.50, .50, .50, 1)), 'on': on}
U.use('worn'); arrow(sp(SC.onw(.12, 1.0, .1)), (-.6, -.6, .3), (0, 0, .2)); arrow(cT(.4)[0] + V((.26, -.18, 0)), (.4, -1, .2), (0, 0, .2)); lay([SH], [sp(SC.onw(.02 + .04 * (i % 2), 1.3, w)) for i, w in enumerate((.5, .2, -.1, -.4))], .022, 'ink', .010, 7)
U.use('base')
U.kit(beacons={'at': (PC.x, PC.y, .27), 'k': .62}, embers=[{'at': cC(1)[0], 'k': .75}], spires={'at': tuple(sp(SC.whorl(1.5)[0])), 'r': .26, 'k': .62, 'rot': (-.40, .1, 0)}, crowns=[{'at': tuple(BM @ SC.whorl(1.2)[0]), 'r': .17, 'k': .5}], ridges=[{'pts': [tuple(sf(u, .9)) for u in (.2, .5, .8)], 'k': .45}],
      horns=[{'at': tuple(cA(.72)[0] + V((s * .22, -.12, 0))), 's': s, 'k': .5} for s in (-1, 1)], sign=SGN, arcs=[(tuple(TOP), tuple(BM @ SC.whorl(3)[0]))], no_feet=[(-1.25, -.95)])
detail(LITE); small(.17); standard(U)          # the light copy: shells, steam, ledges and edges stay whole, what lies on them goes
base = [o for o in F.groups['base'] if not o.get('detail')]; nt = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
for o in base: o['keep'] = 9. if o in PLINTH else 1.9 if nt(o) > 600 else 1.7 if nt(o) > 200 else 2.4 if o.get('keep') == 2.4 and nt(o) == 84 else min(o.get('keep', 1.), 1.5)
for g in ('base', 'W_0'):          # near the ground nothing leaves the tiles
    for o in F.groups.get(g, []):
        if o not in PLINTH: warp(o, lambda v: U.home(v.copy(), mix(.040, .155, sm(.43, .56, v.z))))
print('INK light parts', len(base), sum(map(nt, base)), sorted(map(nt, base))[::-1][:40]); weigh()
U.finish(light=2050)
