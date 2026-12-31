"""Icefin Grotto, Ink Legend: a sailfish as big as a house has come up through the ground and stopped there, jaws open. The cave is its throat, with a pair of cold eyes far back in it; teeth of ice stand round the
black; the bill, bound in copper, sweeps up over everything like a mast, and the whole back is one great ribbed sail in the side's colour, which bends round with the neck until it dives into the ground again. A
breast fin hangs out over the door for an awning; in front of the jaw a black pool has frozen over, and a second, smaller fin already cuts through the rock beside it (Bronze). Head, sail, bill and the whale-tooth
blade are the Icefin's own (units/icefin.py)."""
import os, sys; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_h, '..'), os.path.join(_h, '..', 'units')]
from ink_build import *
from build_humans import lay, small, standard, weigh
from race_tidefolk_ink import *
import race_tidefolk_ink as RT, icefin as IF
from race_elves_ink import within
U = InkBuilding('t_frost', ground='dirt'); U.use('base'); keep(F.new[:], 3); PLINTH = F.new[:]
SEA = ('#163a50', '#0b1f33', '#04070f')
U.palette(**{k: v for k, v in RT.TIDE.items() if k not in ('cloth', 'clothD', 'skin', 'hair', 'ownD', 'hide')}, hide=('#5b4a80', '#30234f', '#0f0a1e'), ownD=('#8a76a4', '#4d3c6b', '#1b1230'), stone=('#8f86a3', '#544a6c', '#1f1831'), dirt=('#8b7f9c', '#5d5274', '#2a2140'), cloth=SEA, wood=('#b79a78', '#7a5d4c', '#33222a'))
rg = random.Random(6); LITE = []
TB, TL, TR = V((-.5, .5, 0)), V((-.5, -.5, 0)), V((.5, -.5, 0))          # the middles of its tiles
def recolour(o, pick):
    uv = o.data.uv_layers['UV'].data
    for p in o.data.polygons:
        k = pick(p)
        if k:
            for l in p.loop_indices: uv[l].uv = ((PAL[k] + .5) / NPAL, uv[l].uv[1])
    return o
# ------------------------------------------------------------------ the head's own space: f forward, s to its right (the side that looks at the player), z up
HO = V((-.36, .0, 0)); D = V((.80, -.60, 0)).normalized(); R_ = V((D.y, -D.x, 0)); KH = 1.0
def H(f, s, z): return HO + (D * f + R_ * s) * KH + UP * z * KH
N_ = 12
def body_(secs, pal, ink=1.5, n=N_, k=2.4, cap=(True, True)):
    """secs: (f, z, half width, up, down, crease on top): rings square to the way it runs, a hard ridge on top, flat beneath."""
    rs = []; m = len(secs)
    for i, (f, z, w, hu, hd, cr) in enumerate(secs):
        a, b = secs[max(i - 1, 0)], secs[min(i + 1, m - 1)]; tf, tz = b[0] - a[0], b[1] - a[1]; L = math.hypot(tf, tz); tf, tz = tf / L, tz / L; r = []
        for j in range(n):
            q = 2 * pi * j / n; x, y = S(q), C(q); e = (abs(x) ** 2.4 + abs(y) ** 2.4) ** (-1 / 2.4); x *= e; y *= e; h = y * (hu if y > 0 else hd) + (cr if j == 0 else 0); r.append(H(f - tz * h, x * w, z + tf * h))
        rs.append(r)
    return keep(T(loft(rs, cap, 0), pal, ink), k), rs
# the upper jaw: out of the ground, over the gape, up into the bill
UPS = [(-.62, .20, .36, .30, .30, .02), (-.40, .52, .40, .30, .30, .03), (-.12, .74, .385, .26, .15, .035), (.12, .86, .315, .22, .08, .035), (.34, .99, .205, .15, .06, .02), (.52, 1.15, .115, .085, .05, .01)]
HD, hr = body_(UPS, 'hide', 1.6); recolour(HD, lambda p: None if p.index >= (len(UPS) - 1) * N_ else 'ink' if p.index % N_ in (4, 5, 6, 7) else 'ownD' if p.index % N_ in (3, 8) and p.index // N_ >= 1 else None)
warp(HD, lambda v: V((max(v.x, -1.0 - .14 * sm(.36, .60, v.z)), v.y, v.z)))          # its cheek stays on its tiles near the ground
BL = [(.44, 1.07, .122), (.66, 1.24, .094), (.89, 1.44, .068), (1.11, 1.68, .044), (1.27, 1.93, .002)]          # the bill
def hexr(f, z, w, t, n=6): tf, tz = t; return [H(f - tz * S(a) * w * .9, C(a) * w * 1.15, z + tf * S(a) * w * .9) for a in [2 * pi * j / n for j in range(n)]]
def bt(i): a, b = BL[max(i - 1, 0)], BL[min(i + 1, len(BL) - 1)]; L = math.hypot(b[0] - a[0], b[1] - a[1]); return (b[0] - a[0]) / L, (b[1] - a[1]) / L
keep(T(loft([hexr(f, z, w, bt(i)) for i, (f, z, w) in enumerate(BL)], smooth=0), 'own', 1.6), 3)
for a, b, t, w in ((0, 1, .55, 1.0), (1, 2, .35, 1.0)):          # copper bands on it
    f, z, r = (mix(BL[a][k], BL[b][k], t) for k in range(3)); tt = bt(a); keep(T(loft([hexr(f + tt[0] * h, z + tt[1] * h, r * k, tt) for h, k in ((-.045, .95), (-.030, 1.30), (.030, 1.24), (.045, .90))], smooth=0), 'metal', .9), 2)
# the lower jaw: a boat of rock on the ground, its rim turned up
LO = [(-.55, .10, .35, .16, .12), (-.20, .10, .39, .17, .12), (.14, .10, .34, .17, .12), (.42, .12, .235, .17, .13), (.64, .17, .125, .16, .14), (.80, .26, .010, .12, .05)]
rs = [[H(f, -w * .80, z - hd), H(f, -w * 1.02, z + hu * .35), H(f + .01, -w * .92, z + hu), H(f, -w * .66, z + hu * .55), H(f, -w * .3, z + hu * .12), H(f, w * .3, z + hu * .12), H(f, w * .66, z + hu * .55), H(f + .01, w * .92, z + hu), H(f, w * 1.02, z + hu * .35), H(f, w * .80, z - hd)] for f, z, w, hu, hd in LO]
JW = keep(T(loft(rs, (True, True), 0), 'hide', 1.5), 2.4); recolour(JW, lambda p: None if p.index >= (len(LO) - 1) * 10 else {1: 'ownD', 7: 'ownD', 2: 'flesh', 6: 'flesh', 3: 'ink', 4: 'ink', 5: 'ink'}.get(p.index % 10))
keep(leaf([H(-.05, .0, .13), H(.20, .02, .19), H(.42, -.02, .24), H(.55, .0, .34)], [.08, .13, .10, 0], .35, UP, 7, 'flesh', .9, 30), 2)          # its tongue
# the throat: black, and what lives there looks out
T(loft([[H(f, s, z) for s, z in ((-w, .12), (w, .12), (w * .96, h), (0, h * 1.08), (-w * .96, h))] for f, w, h in ((-.40, .33, .60), (-.10, .31, .62))], (True, True), 0), 'ink', 0.)
for s in (-1, 1):
    n = D + UP * .1; q = lambda f, x, z: H(f, s * x - .02, z); leaf([q(-.02, .040, .325), q(-.02, .100, .345), q(-.02, .180, .405)], [.004, .036, 0], .3, n, 6, 'glow', 0); keep(F.new[-1], 5)
    # the corner of the mouth: skin stretched between the jaws
    P = lambda u, v: H(mix(-.42, -.02 - .16 * S(v * pi), u), s * mix(.365, .33, u), mix(.18, .66, v)); keep(sheet(P, 2, 4, .016, 'flesh', 'ink', .9, 0, ref=H(-.2, 0, .4)), 1.6)
# ------------------------------------------------------------------ teeth: pearl on one side, ice on the other
def jawline(t, s, up):
    """A point on the jaw's edge, t along it from the corner to the tip."""
    if up: k = t * 3.4 + 1.55; i = min(4, int(k)); g = k - i; a, b = hr[i], hr[i + 1]; j = 4 if s > 0 else 8; return a[j].lerp(b[j], g)
    k = t * 3.6 + 1.1; i = min(4, int(k)); g = k - i; return rs[i][7 if s > 0 else 2].lerp(rs[i + 1][7 if s > 0 else 2], g)
for s in (-1, 1):
    for t, L in ((.06, .15), (.22, .25), (.38, .19), (.55, .23), (.72, .15), (.88, .13)): p = jawline(t, s, True) - R_ * s * .03; keep(leaf([p + UP * .04, p - UP * L * .35 + D * .015, p - UP * L + D * .045], [.050, .045, 0], .8, R_ * s, 0, 'own', .9, 0, half='el'), 2)
    for t, L in ((.10, .13), (.28, .17), (.46, .24), (.64, .17), (.82, .18)): p = jawline(t, s, False) - R_ * s * .035; keep(leaf([p - UP * .04, p + UP * L * .35 + D * .01, p + UP * L + D * .03], [.048, .044, 0], .8, R_ * s, 0, 'own', .9, 0, half='el'), 2)
# ------------------------------------------------------------------ eye, brow, gills
def on(f, s, z, o=.0):
    """On the head's skin, from the side."""
    if not hasattr(on, 't'): on.t = BVHTree.FromPolygons([v.co.copy() for v in HD.data.vertices], [list(p.vertices) for p in HD.data.polygons])
    p = H(f, s * 1.2, z); h = on.t.ray_cast(p, -R_ * s); q = h[0] if h[0] is not None else on.t.find_nearest(p)[0]; return q + R_ * s * o
for s in (-1, 1):
    n = R_ * s + UP * .5 + D * .1; q = lambda f, z, o=.012: on(f, s, z, o)
    keep(leaf([q(.26, .925, .01), q(.12, .930, .014), q(-.04, .885, .014), q(-.18, .80, .01)], [.01, .072, .080, .006], .20, n, 8, 'ink', 0), 2); keep(leaf([q(.19, .925, .030), q(.08, .905, .036), q(-.06, .850, .026)], [.004, .050, .006], .25, n, 7, 'glow', 0), 3); leaf([q(.075, .945, .048), q(.070, .905, .052), q(.060, .860, .046)], [.001, .012, .001], .4, n, 0, 'ink', 0)
    keep(leaf([q(.36, 1.00, .01), q(.18, 1.010, .05), q(-.02, .985, .06), q(-.24, .90, .03)], [.016, .046, .054, .004], .7, n, 8, 'ownD', 1.1, 30), 2.4)          # the brow
    for j, f in enumerate((-.27, -.35, -.43)): leaf([q(f, .74 - .05 * j, .012), q(f - .07, .56 - .05 * j, .016), q(f - .03, .36 - .03 * j, .012)], [.004, .024, .004], .3, R_ * s, 6, 'ink', 0)
leaf([H(.50, 0, 1.225), H(.30, 0, 1.13), H(.10, 0, 1.075), H(-.10, 0, 1.0)], [0, .030, .034, .01], .6, UP - D * .4, 0, 'ownD', .8)

# ------------------------------------------------------------------ the sail: from the brow over the neck, round with it and down into the ground
BP = [V((-.36, -.04, 1.00)), V((-.60, .14, .96)), V((-.76, .40, .82)), V((-.68, .68, .70)), V((-.42, .83, .56)), V((-.12, .82, .28))]          # the back it stands on: it bends round behind the head
NS = 10; SLN = [.28, .44, .52, .60, .80, 1.06, 1.22, 1.20, .98, .64]          # low on the left, where the sun comes from, so that its hollow stays lit
BB = spline(BP, NS); MID = V((-.36, .36, 0))
def tan_(i): return (BB[min(i + 1, NS - 1)] - BB[max(i - 1, 0)]).normalized()
def spd(i):
    """Which way spine i stands: up out of the back, fanned along it, leaning out of the bend."""
    f = i / (NS - 1); t = V((tan_(i).x, tan_(i).y, 0)).normalized(); o = V((BB[i].x, BB[i].y, 0)) - MID; o.normalize(); return (UP + t * mix(-.10, .16, f) + o * (.16 if BB[i].x < -.7 else .20) * sm(0, .3, f)).normalized()
def spt(i, t): d = spd(i); L = SLN[i]; tt = V((tan_(i).x, tan_(i).y, 0)).normalized(); return BB[i] - d * .06 + d * L * t + tt * L * .10 * t * t
DIP = [.22, .14, .24, .15, .20, .14, .24, .16, .20]
def sail(u, v):
    k = u * (NS - 1); i = min(NS - 2, int(k + 1e-6)); g = k - i; mid = abs(g - .5) < .01; e = .93 - (DIP[i] if mid else 0); t = v * e; p = spt(i, t).lerp(spt(i + 1, t), g)
    if mid: x = (spt(i + 1, t) - spt(i, t)).cross(spd(i)).normalized(); p += x * (.055 if i % 2 else -.045) * S(min(1, v * 1.25) * pi * .72)
    return p
SL = keep(sheet(sail, 2 * (NS - 1), 5, .020, 'field', 'field', 1.7, 24, ref=(-.36, .3, 1.2)), 3); SL['freev'] = [0.] * len(SL.data.vertices)
for i in range(NS): w = .036 if 0 < i < NS - 1 else .030; keep(leaf([spt(i, t) for t in (0, .35, .70, 1.06)], [w, w * .95, w * .7, 0], 1.35, (spt(min(i + 1, NS - 1), .5) - spt(max(i - 1, 0), .5)).cross(spd(i)), 0, 'own', 1., 0), 2.6)
for i, t0, t1 in ((1, .30, .62), (3, .46, .74), (4, .22, .46), (7, .30, .56)):          # blots like the fish's own
    for o in (.020, -.040):
        a, b = sail((i + .5) / (NS - 1), t0), sail((i + .5) / (NS - 1), t1); x = (sail((i + .7) / (NS - 1), .5) - sail((i + .3) / (NS - 1), .5)).cross(b - a).normalized(); LITE.append(leaf([a + x * o, a.lerp(b, .5) + x * o * 1.2, b + x * o], [0, .036, 0], .15, x * (1 if o > 0 else -1), 5, 'ink', 0))

# ------------------------------------------------------------------ the neck, where it breaks out of the ground, and the back that dives under again
NK = [(V((-.60, .13, .54)), .33), (V((-.68, .30, .46)), .345), (V((-.66, .58, .34)), .32), (V((-.46, .72, .20)), .27), (V((-.22, .72, .04)), .20), (V((-.12, .70, -.06)), .14)]
rs2 = []
for i, (p, r) in enumerate(NK):
    a, b = NK[max(i - 1, 0)][0], NK[min(i + 1, len(NK) - 1)][0]; t = (b - a).normalized(); x = t.cross(UP).normalized(); y = x.cross(t); rs2.append([p + x * S(q) * r * .95 + y * C(q) * r * (1.12 if j == 0 else 1.) for j, q in enumerate([2 * pi * j / 9 for j in range(9)])])
NB = keep(T(loft(rs2, (True, True), 0), 'hide', 1.4, back=('ink', lambda p: len(p.vertices) > 4)), 2)
for i in range(1, 5):          # great scales down its sides
    for s, k in ((1, 1.15), (-1, 1.15), (1, 2.05), (-1, 2.05)):
        a = lambda t, q: (lambda f, g: rs2[f][0] * 0 + (NK[f][0].lerp(NK[min(f + 1, 5)][0], g) + (lambda T_: (lambda X_: (X_ * S(q) * s + X_.cross(T_) * C(q)) * mix(NK[f][1], NK[min(f + 1, 5)][1], g))((T_.cross(UP)).normalized()))((NK[min(f + 1, 5)][0] - NK[max(f - 1, 0)][0]).normalized())))(int(t), t - int(t))
        o = (i - .42 + (.40 if k > 2 else 0)); P = [a(o + .52, k - .42), a(o, k), a(o + .52, k + .42)]; n = (P[1] - NK[i][0]); lay([NB], P, .028, 'ownD', .016, 7, (.2, .2)); (LITE.append(F.new[-1]) if k > 2 else keep(F.new[-1], 2))
for i, (x, y, dx, dy, L, w, t) in enumerate(((-.86, -.10, -.5, -.2, .40, .13, .09), (-.80, .26, -.35, .1, .28, .14, .08), (-.90, .84, -.6, .6, .42, .15, .10), (-.52, .95, .0, .5, .26, .15, .08), (-.10, .92, .6, .4, .34, .14, .10), (-.08, .50, .7, .1, .46, .15, .11), (-.12, .28, .6, .1, .26, .12, .09), (-.62, -.34, -.3, -.7, .24, .15, .10))):          # the ground it broke
    keep(slab((x, y, -.03), V((dx * .38, dy * .38, 1)), L, w, t, V((dx, dy, 0)).normalized(), 20 + i, 'stone', 1.2, .22, .16), 2)
# ------------------------------------------------------------------ breast fins: the near one an awning over the door
def bfin(root, dirs, L, lean, th=.018, sag=.05, wd=.026):
    """A fan of webbed spines from one root; dirs: which way each runs."""
    m = len(dirs); root = [V(r) for r in root]; E = [root[i] + V(d).normalized() * l for i, (d, l) in enumerate(zip(dirs, L))]
    def fn(u, v):
        k = u * (m - 1); i = min(m - 2, int(k + 1e-6)); g = k - i; mid = abs(g - .5) < .01; t = v * (.96 - (.15 if mid else 0)); q = lambda j: root[j].lerp(E[j], t) - UP * sag * t * t * L[j]; p = q(i).lerp(q(i + 1), g); return p + UP * (-.030 if mid else 0) * S(v * pi * .8)
    o = keep(sheet(fn, 2 * (m - 1), 3, th, 'field', 'field', 1.5, 24, ref=root[0] - UP * 3), 2.6); o['freev'] = [0.] * len(o.data.vertices)
    for j in range(m): P = [root[j].lerp(E[j], t) - UP * (sag * t * t * L[j] - .012) for t in (0, .4, .75, 1.06)]; keep(leaf(P, [wd, wd * .9, wd * .65, 0], .9, UP, 0, 'own', .9, 0), 2.2)
    return fn
r0 = H(-.34, .34, .62); bfin([r0 + D * .30 * (i / 4 - .5) + UP * .04 * (i / 4) for i in range(5)], [(-.70, -.40, .30), (-.62, -.66, .34), (-.28, -.86, .36), (.12, -.92, .36), (.46, -.80, .34)], [.20, .37, .56, .56, .44], 0)
r1 = H(-.34, -.36, .60); bfin([r1 + D * .20 * (i / 3 - .5) for i in range(4)], [(-.05, .75, .75), (.25, .62, .75), (.45, .45, .80), (.62, .22, .85)], [.36, .38, .34, .28], 0)

# ------------------------------------------------------------------ the second tile: the frozen pool, and the fin that is coming
PC = V((.52, -.60, 0)); PO = [(-.62, -.10), (-.42, -.29), (-.14, -.24), (.06, -.31), (.20, -.20), (.38, -.02), (.33, .18), (.12, .26), (-.10, .17), (-.36, .14)]; NP = len(PO); PO = [PC + V((x, y, 0)) for x, y in PO]
raw([q + UP * .010 for q in PO], [tuple(range(NP))], 'cloth', .8, None, UP); keep(F.new[-1], 9)
for i in range(NP):          # its rim: broken plates of ice, pushed up on one another
    a, b = PO[i], PO[(i + 1) % NP]; o = V(((b - a).y, -(b - a).x, 0)).normalized(); e = (b - a).normalized(); L = (b - a).length; w = (.045, .085, .030, .065)[i % 4]; h = (.035, .070, .045)[i % 3]
    q = [a - e * .02 - o * .03, a - e * .03 + o * w * .7, a.lerp(b, .5) + o * w, b + e * .02 + o * w * .5, b + e * .02 - o * .02, a.lerp(b, .45) - o * .045]; keep(T(loft([[p + UP * .004 for p in q], [p + UP * h * (1.25 if j in (0, 1) else .7) for j, p in enumerate(q)]], (False, True), 0), 'snow', .9), 1.6)
for P, w in (([(-.40, -.08), (-.16, -.02), (.02, .10), (.22, .06)], .012), ([(-.16, -.02), (-.06, -.12), (.10, -.20)], .010), ([(-.16, -.02), (-.24, .08)], .008)): detail(rib([(PC + V((x, y, .016)), UP) for x, y in P], w, 'mark'))
for x, y, r, a in ((-.38, .04, .10, .4), (.24, .10, .075, 1.9)): c = PC + V((x, y, .012)); keep(T(loft([[c + V((C(a + 2 * pi * j / 5) * r * (1.25 if j % 2 else .85), S(a + 2 * pi * j / 5) * r, z + .03 * C(2 * pi * j / 5) * (z > .01))) for j in range(5)] for z in (0, .035)], (False, True), 0), 'snow', .8), 1.5)          # floes
FO = V((.70, -.17, 0)); fr = [FO + V((.30, .04, 0)) * (i / 4 - .5) * 1.7 for i in range(5)]; FL = [.36, .62, .74, .62, .38]; FDD = [V((-.42, .22, 1)), V((-.20, .24, 1)), V((.02, .24, 1)), V((.18, .20, 1)), V((.24, .16, 1))]
def lf(u, v):
    k = u * 4; i = min(3, int(k + 1e-6)); g = k - i; mid = abs(g - .5) < .01; q = lambda j, t: fr[j] + FDD[j].normalized() * FL[j] * t + V((-.10, 0, 0)) * t * t * FL[j]; t = v * (.95 - (.18 if mid else 0)); return q(i, t).lerp(q(i + 1, t), g) + V((0, -.035 if mid else 0, 0)) * S(v * 2.4)
o = keep(sheet(lf, 8, 3, .018, 'field', 'field', 1.5, 24, ref=(.7, 3, .3)), 2.6); o['freev'] = [0.] * len(o.data.vertices)
for i in range(5): keep(leaf([lf(i / 4, v) for v in (0, .5)] + [lf(i / 4, 1) + (lf(i / 4, 1) - lf(i / 4, .5)) * .20], [.026, .022, 0], 1., (0, -1, .2), 0, 'own', .9, 0), 2)
for i, (x, y, dx, dy, L, w, t) in enumerate(((.44, -.16, -.7, .0, .26, .12, .10), (.62, -.08, -.1, .6, .20, .16, .08), (.95, -.18, .7, .1, .28, .12, .10), (.84, -.30, .3, -.8, .13, .12, .08), (.56, -.30, -.2, -.8, .11, .14, .07))): slab((x, y, -.03), V((dx * .4, dy * .4, 1)), L, w, t, V((dx, dy, 0)).normalized(), 50 + i, 'stone', 1.1, .25, .16)
# the Icefin's own blade, run into the ground at the way in, and shells on a rope
M_ = Matrix.Translation((-.36, -.74, .57)) @ Matrix.Rotation(1.25, 4, 'Z') @ Matrix.Rotation(1.95, 4, 'X') @ Matrix.Scale(1.25, 4)
with within(M_): IF.tooth()
keep(tube_ := T(tube([M_ @ V((0, .02, .02)), M_ @ V((.03, .0, .03)), V((-.30, -.70, .30)), V((-.27, -.67, .24))], [.014] * 4, 5, 6, smooth=0), 'wood', .6), 1.); scallop(frame(V((-.27, -.70, .245)), (.15, 0, -1), (.1, -1, .1)), .13, 4, 2.4, .12, .02, 'own', 'flesh', None, 2, r0=.2, th=.012, ink=.8)
for f, s, z, r in ((.02, 1, .16, .040), (.10, 1, .12, .030), (-.05, 1, .10, .028), (.30, 1, .15, .030), (.02, -1, .15, .036), (.12, -1, .12, .028)):          # barnacles along its jaw
    w = mix(.40, .30, clamp(f * 2)); barnacle(H(f, s * w, z), R_ * s + UP * .1, r, ink=.7)
for f, s, z, r in ((-.44, 1, .80, .040), (-.50, 1, .72, .030), (-.40, -1, .80, .036)): p = on(f, s, z); barnacle(p, R_ * s + UP * .4, r, ink=.7)
for s in (-1, 1):          # and two or three pen strokes
    lay([HD], [on(.40, s, 1.0), on(.24, s, .92), on(.05, s, .80)], .008, 'ink', .008, 7); lay([JW], [H(-.10, s * .42, .20), H(.25, s * .36, .20), H(.52, s * .22, .24)], .009, 'ink', .008, 7)
n1 = len(F.new); coral((-.94, -.36, 0), (-.2, -.1, 1), .34, .034, (0, -1, .1), 'flesh', .9); coral((-.07, .72, 0), (.02, .1, 1), .34, .036, (.4, .8, .1), 'flesh', .9); LITE.extend(F.new[n1:])

U.use('worn'); arrow(H(-.10, .36, .66), R_ + UP * .3, (0, 0, .1)); arrow(spt(3, .5), (0, -1, .3), (.3, 0, .1))
U.use('base')
sg = sail(6.0 / (NS - 1), .56); sn = (sail(7 / (NS - 1), .5) - sail(5 / (NS - 1), .5)).cross(spd(6)).normalized(); sn = sn if sn.y < 0 else -sn
SGN = {'M': frame(sg + sn * .02, spd(6), sn) @ Matrix.Diagonal((.74, .74, .74, 1)), 'on': [SL]}
U.kit(beacons={'at': (PC.x + .10, PC.y - .02, .05), 'k': .50}, embers=[{'at': H(.36, 0, .24), 'k': .8}], spires={'at': tuple(BB[5] - UP * .10), 'r': .20, 'k': .62}, crowns=[{'at': (.72, -.14, .20), 'r': .16, 'k': .45}], ridges=[{'pts': [tuple(spt(i, .84)) for i in (1, 3, 4, 6, 7, 8)], 'k': .50}],
      horns=[{'at': H(.02, s * .30, .98), 's': -s, 'k': .5, 'rot': (0, 0, math.atan2(D.x, -D.y))} for s in (-1, 1)], sign=SGN, arcs=[(tuple(H(1.27, 0, 1.93)), tuple(spt(5, 1.)))], no_feet=[(-.75, -.95), (-.2, -.9)])
detail(LITE); small(.17); standard(U)          # the light copy: head, sails, teeth and rim stay whole
base = [o for o in F.groups['base'] if not o.get('detail')]; nt = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
for o in base: o['keep'] = 9. if o in PLINTH else 1.7 if nt(o) > 100 or nt(o) < 26 else 1.15
for g in ('base', 'W_0'):          # near the ground nothing leaves the tiles
    for o in F.groups.get(g, []):
        if o not in PLINTH: warp(o, lambda v: U.home(v.copy(), mix(.040, .155, sm(.43, .56, v.z))))
print('INK light parts', len(base), sum(map(nt, base)), sorted(map(nt, base))[::-1][:30])
U.finish(light=2050)
