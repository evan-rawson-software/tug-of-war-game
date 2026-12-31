"""Shellback, Ink Legend: a hill that hides behind its own door. A crab the size of a bull, low and very wide: a dome of pearl shell with a cluster of giant barnacles on its top, under a saddle cloth
in the side's colour, roped and ringed in copper; four pointed legs whose knees stand up beside it; two eyes on stalks that look over things under a brow like a cliff. Its left claw is as tall as itself,
painted, and it holds it before it like a door; the right one is a small quick hammer. Tidefolk, Earth, Bronze, a tank that comes in pairs. Bones and clips are its own (moves/shellback.py).
great_claw(), hammer_claw(), big_barnacle() and carapace() draw what its building may be hung with, each in a space of its own."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_tidefolk_ink import *
from race_beastkin_ink import paint, arrow
SLUG = 'shellback'; SD = ((-1, '_R'), (1, '_L'))
COL = dict(own=('#f3e8dc', '#b5a1b1', '#4b3958'), ownD=('#a99a9c', '#6f6077', '#2c2138'), hide=('#5a4682', '#33245a', '#110a20'), skinD=('#cdbcc6', '#8c7596', '#3b2b4c'), bone=('#f6ead2', '#c3a792', '#59414f'), wood=('#dcc191', '#9d7a58', '#432d30'), hair=('#7d8a6c', '#4d5a4b', '#1d2524'))

# ------------------------------------------------------------------ the carapace: a (0 in front, + to its left, pi behind), q (0 the top, 1 the rim)
C0, TILT, RX, RF, RB, HT = V((0, .06, .93)), .17, 1.10, .86, .98, .80
def carapace(a, q, off=0.):
    s, c = S(a), C(a); p = 2.35; k = (abs(s) ** p + abs(c) ** p) ** (-1 / p); f = q * pi / 2; r = S(min(f, pi / 2)) + max(0, q - 1) * .9; h = C(min(f, pi / 2)) ** .82 - max(0, q - 1) * 1.1
    v = V((s * k * r * (RX + off), -c * k * r * ((RF if c > 0 else RB) + off), h * (HT + off))); return C0 + Matrix.Rotation(-TILT, 3, 'X') @ v
def out_(a, q): e = .02; u = carapace(a + e, q) - carapace(a - e, q); w = carapace(a, min(q + e, 1)) - carapace(a, max(q - e, .01)); n = u.cross(w).normalized(); return n if n.dot(carapace(a, q) - C0) > 0 else -n
def on_cap(a, q, l=.01): return carapace(a, q) + out_(a, q) * l
def shellplate(a0, a1, q0, q1, bulge=.05, teeth=(), pal='own', nu=6, nv=3, lift=.03, ink=1.3, low='ownD', ribs=()):
    """One plate of the dome: raised in the middle, a black gap round it, its outer edge drawn out into points (u, how far)."""
    def fn(u, v):
        a = mix(a0, a1, u); q = mix(q0, q1, v); p = carapace(a, q) + out_(a, min(q, .97)) * (lift + bulge * S(pi * u) ** .8 * (.35 + .65 * S(pi * min(1, v * .62 + .2)))); t = max([0.] + [L * max(0, 1 - abs(u - x) * nu * .95) for x, L in teeth]) * v ** 3
        return p + V((S(a), -C(a), .30)).normalized() * t
    o = keep(sheet(fn, nu, nv, .035, pal, 'ink', ink, 30, ref=tuple(C0)), 1.6); mid = {(i, j): fn((i + .5) / nu, (j + .5) / nv) for i in range(nu) for j in range(nv)}
    def tone(c, n_):
        i, j = min(mid, key=lambda k: (mid[k] - c).length_squared)
        return low if n_.dot(c - C0) > 0 and (mid[i, j] - c).length < .02 and j < nv - 1 and i not in ribs else None
    paint(o, tone); return o, fn
def big_barnacle(p, n, r, h=1.1, seed=0, pal='own', k=6):
    """A volcano of a barnacle: k ribbed plates round a black mouth, two small beaks in it."""
    g = random.Random(seed); M = frame(p, n, (0, -1, .1)); rs = []; m = 2 * k; ph = g.uniform(0, 1)
    for z, w, z1 in ((-.25, 1.12, 0), (.12, 1.0, 0), (.70, .72, 0), (1., .52, .16)): rs.append([M @ V((C(2 * pi * (i + ph) / m) * r * w * (1.10 if i % 2 else .90), S(2 * pi * (i + ph) / m) * r * w * (1.10 if i % 2 else .90), r * h * (z + (z1 if i % 4 == 1 else 0)))) for i in range(m)])
    rs.append([M @ V((C(2 * pi * (i + ph) / m) * r * .36, S(2 * pi * (i + ph) / m) * r * .36, r * h * .62)) for i in range(m)]); keep(T(loft(rs, (False, True), 20), pal, 1.1, back=('ink', lambda q: q.index >= 3 * m)), 1.6)
    for s in (-1, 1): leaf([M @ V((s * r * .16, 0, r * h * .55)), M @ V((s * r * .15, 0, r * h * .85)), M @ V((s * r * .03, 0, r * h * 1.02))], [r * .20, r * .17, 0], .5, M.to_3x3() @ V((0, -1, 0)), 0, 'bone', .4)

# ------------------------------------------------------------------ the great claw: the wrist at the origin, z to its points (1.55 long), its painted face to -y, the finger that moves on the -x side
HINGE = V((-.235, 0, .735))
PALM = [(-.06, .02, .120, .110), (.04, .03, .215, .165), (.20, .03, .345, .225), (.42, .02, .445, .262), (.62, .01, .450, .250), (.78, .03, .385, .205), (.88, .08, .270, .150)]
def palm_at(x, z, s=1, l=0.):
    """The palm's surface at (x, z), on its front (s = 1) or its back."""
    i = next((j for j in range(len(PALM) - 1) if PALM[j + 1][0] >= z), len(PALM) - 2); t = clamp((z - PALM[i][0]) / (PALM[i + 1][0] - PALM[i][0])); cx, w, d = (mix(PALM[i][j], PALM[i + 1][j], t) for j in (1, 2, 3)); u = clamp(abs(x - cx) / w); return V((x, -s * (d * (1 - u ** 2.1) ** .62 + l), z))
def finger(P, W, D, inner, pal='own', teeth=(), n=11):
    """One jaw of a claw along P: half width W, half depth D (0: a point); a keel outside, a blade inside (`inner`: which side that is), teeth of bone on it."""
    Q = spline(P, n); w = spline(W, n); d = spline(D, n); rs = []; fr = []
    for i, p in enumerate(Q):
        t = (Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)]).normalized(); x = YY.cross(t).normalized() * inner; a, b = max(w[i], .0005), max(d[i], .0005); fr.append((p, t, x, a)); rs.append([p + x * a, p + x * a * .35 - YY * b * .80, p - x * a * .55 - YY * b, p - x * a * 1.05, p - x * a * .55 + YY * b, p + x * a * .35 + YY * b * .80])
    o = keep(T(loft(rs, smooth=24), pal, 1.5, back=('ownD', lambda q: len(q.vertices) == 4 and q.index % 6 in (0, 5))), 2.2)
    for t, L in teeth: k = t * (n - 1); i = min(n - 2, int(k)); f = k - i; p, tt, x, a = (fr[i][j].lerp(fr[i + 1][j], f) if j < 3 else mix(fr[i][j], fr[i + 1][j], f) for j in range(4)); b = p + x * a * .80; leaf([b - tt * L * .1, b + x * L * .55, b + x * L + tt * L * .15], [L * .52, L * .42, 0], .85, YY, 0, 'bone', .6)
    return fr
def great_claw(bn=lambda b: None, field='field', open_=.0):
    bn('hand_L'); keep(T(loft([kr((cx, 0, z), w, d, d, .012, 14, 0, 2.1) for z, cx, w, d in PALM], smooth=34), 'own', 1.7), 2)
    fr = finger([(.225, 0, .66), (.375, 0, .92), (.395, 0, 1.20), (.270, 0, 1.44), (.075, 0, 1.575)], [.215, .190, .150, .085, 0], [.165, .150, .110, .065, 0], -1, 'own', ((.30, .10), (.48, .13), (.66, .085)))
    for s in (1, -1):          # its paint, on both faces: a plate like a shield, cut in scallops above, copper round it
        def pl(u, v):
            a = u * 2 - 1; z = mix(.115 + .05 * abs(a) ** 2, .755 + .055 * abs(S(a * 1.5 * pi)) - .16 * abs(a) ** 2.2, v); w = (.215 + .175 * S(pi * clamp((z - .02) / .95)) ** .9); return palm_at(.015 + a * w, z, s, .034 + .016 * abs(a) + .006 * (1 - abs(a)))
        o = keep(sheet(pl, 8, 5, .022, field, 'ink', 1.1, 34, ref=(0, 0, .4)), 2); o['freev'] = [0.] * len(o.data.vertices)
        E = [pl(i / 8, 0) for i in range(8)] + [pl(1, j / 5) for j in range(5)] + [pl(1 - i / 8, 1) for i in range(8)] + [pl(0, 1 - j / 5) for j in range(5)]; keep(loop(E, .017, .022, 'metal', .7, True, lambda i, p: V((0, -s, 0)), 20), 1.4)
        if s > 0: great_claw.plate = o
    for x, z, r in ((.335, .47, .045), (.375, .62, .034), (-.34, .30, .038)): q = palm_at(x * .98, z); barnacle(q, (x * .9, -1, 0), r, h=1.1)
    for i, z in enumerate((.36, .52, .68)): b = palm_at(.03 + .455, z) ; keep(leaf([V((.42, 0, z - .06)), V((.52 + .02 * i, 0, z + .01)), V((.60 + .03 * i, 0, z + .10))], [.065, .055, 0], .7, YY, 0, 'own', .9, 0, half='ownD'), 1.8)          # knuckle points down its outer edge
    T(loft([kr((.02, 0, z), w, d, d, 0, 12) for z, w, d in ((-.045, .13, .12), (-.03, .185, .165), (.03, .235, .195), (.045, .19, .16))], smooth=20), 'metal', .9)
    bn('pinch_L'); T(ball(.135, HINGE + V((.03, 0, .0)), (1.0, 1.05, 1), 9, 6), 'ink', .6)
    fm = finger([(-.250, 0, .70), (-.435, 0, .95), (-.445, 0, 1.24), (-.300, 0, 1.47), (-.070, 0, 1.600)], [.150, .185, .165, .100, 0], [.150, .165, .130, .075, 0], 1, 'own', ((.24, .085), (.42, .12), (.60, .10), (.76, .06)))
    for s in (1, -1):          # painted too, a blade of the side's colour along it
        P = [fm[i][0] - fm[i][2] * fm[i][3] * .16 - YY * s * d for i, d in ((1, .150), (3, .170), (5, .150), (7, .115), (8, .085))]; keep(leaf(P, [.030, .098, .092, .054, 0], .22, (0, -s, 0), 7, field, .8, 40), 1.6)
    for s in (1, -1): keep(T(loft([[HINGE + V((C(b) * r, -s * y, S(b) * r)) for b in [2 * pi * i / 8 for i in range(8)]] for r, y in ((.095, .12), (.095, .170), (.050, .190))], smooth=20), 'metal', .7), 1.3)
    return fr, fm
def hammer_claw(bn=lambda b: None):
    """The small one: the wrist at the origin, z to its end; a fist of shell with a blunt block of a striking face, and one short thumb."""
    bn('hand_R'); keep(T(loft([kr((0, 0, z), w, d, d, .01, 10, 0, 2.6) for z, w, d in ((-.03, .070, .070), (.05, .120, .115), (.17, .165, .150), (.27, .155, .145))], smooth=34), 'own', 1.2), 1.8)
    keep(T(loft([kr((0, 0, z), w, d, d, 0, 10, .3, 3.2) for z, w, d in ((.245, .150, .140), (.265, .195, .180), (.40, .205, .190), (.455, .160, .150), (.46, .02, .02))], smooth=30), 'ownD', 1.4), 2)
    T(loft([kr((0, 0, z), w, d, d, 0, 10, .3, 3.0) for z, w, d in ((.225, .15, .14), (.232, .195, .182), (.272, .212, .198), (.280, .18, .17))], smooth=20), 'metal', .8)
    keep(leaf([(-.02, -.135, .02), (-.03, -.172, .12), (-.02, -.158, .215)], [.070, .118, .09], .22, (0, -1, 0), 5, 'field', .7, 40), 1.5)
    for a in (.2, 1.5, 2.9, 4.5): d = V((S(a), -C(a), 0)); leaf([d * .150 + UP * .31, d * .222 + UP * .365, d * .175 + UP * .44], [.012, .040, .012], .6, d, 0, 'bone', .5)
    bn('pinch_R'); finger([(.13, 0, .13), (.245, 0, .25), (.255, 0, .40), (.165, 0, .52)], [.060, .062, .045, 0], [.058, .058, .040, 0], -1, 'own', (), 7)

# ------------------------------------------------------------------ the skeleton
HIP = {('f', s): V((s * .66, -.34, .74)) for s in (-1, 1)} | {('h', s): V((s * .60, .46, .70)) for s in (-1, 1)}
KNE = {('f', s): V((s * 1.20, -.56, 1.15)) for s in (-1, 1)} | {('h', s): V((s * 1.15, .80, 1.06)) for s in (-1, 1)}
ANK = {('f', s): V((s * 1.375, -.70, .37)) for s in (-1, 1)} | {('h', s): V((s * 1.310, 1.03, .35)) for s in (-1, 1)}
TIP = {('f', s): V((s * 1.33, -.76, .0)) for s in (-1, 1)} | {('h', s): V((s * 1.27, 1.11, .0)) for s in (-1, 1)}
SHL, ELL, WRL = V((.66, -.62, .80)), V((1.14, -.96, .60)), V((1.00, -1.37, .54)); GM = frame(WRL, (-.10, -.06, 1), (-.44, -1, .02))
SHR, ELR, WRR = V((-.62, -.66, .80)), V((-1.00, -.98, .64)), V((-.88, -1.28, .80)); HMR = frame(WRR, (.20, -.62, .80), (-.55, -.75, -.4))
EYE = {-1: V((-.290, -1.27, 1.52)), 1: V((.265, -1.24, 1.60))}; STK = {s: V((s * .215, -.88, 1.08)) for s in (-1, 1)}; EK = 1.22
def bones(B=None):
    P = {'root': (None, (0, 0, 0)), 'body': ('root', (0, .05, .85)), 'chest': ('body', (0, .10, .90)), 'head': ('chest', (0, -.70, .98)), 'arm_L': ('chest', SHL), 'fore_L': ('arm_L', ELL), 'hand_L': ('fore_L', WRL), 'pinch_L': ('hand_L', GM @ HINGE),
         'arm_R': ('chest', SHR), 'fore_R': ('arm_R', ELR), 'hand_R': ('fore_R', WRR), 'pinch_R': ('hand_R', HMR @ V((.12, 0, .14))), 'rug_R': ('chest', carapace(-1.6, .55)), 'rug_L': ('chest', carapace(1.6, .55)), 'rug_B': ('chest', carapace(pi, .55)), 'jaw': ('head', (0, -.86, .92))}
    for s, sd in SD:
        P.update({'stalk' + sd: ('head', STK[s]), 'eye' + sd: ('stalk' + sd, EYE[s]), 'mouth' + sd: ('head', (s * .15, -.90, .97)), 'feel' + sd: ('head', (s * .09, -.98, 1.02))})
        for k, (a, b, c) in (('f', ('fleg', 'fshin', 'foot')), ('h', ('hleg', 'hshin', 'hfoot'))): P.update({a + sd: ('body', HIP[k, s]), b + sd: (a + sd, KNE[k, s]), c + sd: (b + sd, ANK[k, s])})
    return {k: (p, tuple(h)) for k, (p, h) in P.items()}

def build():
    U = InkUnit(SLUG, bones, old='rimehorn', tier=0); U.element = 'Earth'; tide_palette(U, **COL); H = U.H; bn = lambda b: U.use('base', b)
    # ---------------- the dome: black under everything, plates round its rim
    bn('chest'); n = 22; T(loft([[carapace(2 * pi * i / n, q, -.012) for i in range(n)] for q in (.10, .45, .75, .97, 1.05)] + [[carapace(2 * pi * i / n, 1.0) * .9 + C0 * .1 - UP * .13 for i in range(n)]], smooth=50), 'ink', .8)
    shellplate(-.585, .585, .40, .86, .05, (), nu=8, nv=3, ribs=(3, 4))
    def brow(u, v):          # the brow: a cliff that stands out over the eyes, its edge drawn down to a beak between them
        a = u * 2 - 1; b = carapace(a * .66, .66) + out_(a * .66, .66) * .07; j = [0, .4, 1, 0, .8, 1.15, .8, 0, 1, .4, 0][int(round(u * 10))]; w = abs(a); t = V((a * .66, -1.02 + .20 * w ** 2.2 - .075 * j, 1.355 - .10 * w ** 2 - .10 * max(0, 1 - w * 3.2) + .035 * j * (w > .3))); m = b.lerp(t, v); m.z += .075 * S(pi * v) * (1 - .4 * w); return m
    keep(sheet(brow, 10, 3, .055, 'own', 'ink', 1.5, 26, ref=(0, -.5, .9)), 2.2)
    for s, sd in SD:
        for a0, a1, q0, L in ((.635, 1.20, .50, ((.34, .16), (.84, .24))), (1.25, 1.86, .62, ((.5, .22),)), (1.91, 2.50, .62, ((.5, .15),)), (2.55, 3.10, .62, ((.45, .09),))): shellplate(*((a0, a1) if s > 0 else (-a1, -a0)), q0, 1.045, .055, L if s > 0 else [(1 - u, l) for u, l in L], nu=6, ribs=(2, 3))
    for a, q, r in ((.34, .66, .050), (.22, .60, .034), (-.42, .78, .040), (-.95, .84, .046), (1.02, .80, .040), (-1.62, .90, .046), (1.55, .93, .040), (2.2, .92, .044), (-2.75, .90, .046), (-2.2, .95, .034)): barnacle(on_cap(a, q, .07), out_(a, q), r, h=1.1)
    for a, q, L in ((-.12, .90, .22), (.30, .92, .17)): p = [on_cap(a + .05 * i * (-1) ** i, q - L * i, .088 + .004 * i) for i in range(4)]; detail(leaf(p, [.004, .013, .010, 0], .4, out_(a, q), 0, 'ink', 0))
    # ---------------- the belly: a breastplate in bands, a pointed apron; it is seen when it lies on its back
    bl = keep(T(loft([[carapace(2 * pi * i / 18, 1.) * k + V((0, .05, .60)) * (1 - k) + UP * dz for i in range(18)] for k, dz in ((.97, -.05), (.84, -.16), (.62, -.24), (.30, -.27))], smooth=40), 'skinD', 1.), 1.4)
    bt = BVHTree.FromPolygons([v.co.copy() for v in bl.data.vertices], [list(q.vertices) for q in bl.data.polygons])
    def under(x, y, l=.004): h = bt.ray_cast(V((x, y, -1)), UP); h = h if h[0] is not None else bt.find_nearest(V((x, y, 0))); return h[0] - UP * l
    for y in (-.50, -.25, .0, .25): detail(leaf([under(x, y - .05 * C(x * 3)) for x in (-.56, -.28, 0, .28, .56)], [.003, .013, .015, .013, .003], .5, (0, 0, -1), 0, 'ink', 0))
    leaf([under(0, y, .012) for y in (.78, .50, .18, -.06)], [.17, .18, .12, 0], .16, (0, 0, -1), 0, 'own', .8, 30)
    # ---------------- the cloth: over most of the dome, its hem in scallops, a pale line along it; ropes over it, copper where they are tied
    NS = 11; NU = NS * 3; hem = lambda a: .735 + .065 * sm(.8, 2.2, abs(a)) - .20 * sm(.75, .15, abs(a))
    def cloth_(u, v):
        a = (u - .5) * 2 * pi; w = abs(S(u * NS * pi)); q = (hem(a) + .085 * (w ** .6 - .5)) * mix(.12, 1, v); d = out_(a, min(q, .95)); f = v ** 1.5; return carapace(a, q) + d * (.045 + .050 * f + .030 * (w - .6) * f) + V((S(a), -C(a), -.5)) * .030 * f
    def RW(c):
        a = math.atan2(c.x, -(c.y - C0.y)); k = .85 * sm(.50, .16, (c - C0).z / HT); l, b = abs(S(a)) ** 2, max(0, -C(a)) ** 2; m = {'chest': 1 - k * (l + b), ('rug_L' if a > 0 else 'rug_R'): k * l, 'rug_B': k * b}; return {x: y for x, y in m.items() if y > .001}
    bn('chest'); cl = keep(sheet(cloth_, NU, 5, .016, 'team', 'lining', 1.5, 40, True, ref=tuple(C0)), 2); U.soft(cl, RW); T(loft([[carapace(2 * pi * i / 12, q, l) for i in range(12)] for q, l in ((.10, .044), (.05, .052), (.01, .052))], smooth=60), 'field', 0)
    E = [cloth_(i / NU, .87) + out_((i / NU - .5) * 2 * pi, .6) * .008 for i in range(NU)]; U.soft(loop(E, .021, .010, 'mark', .3, True, lambda i, p: out_((i / NU - .5) * 2 * pi, .6), 50), RW)
    ROPES = ((-.78, 2.32), (.78, -2.32)); QT = .80; tie = []
    for a0, a1 in ROPES:          # two ropes, corner to corner over the top
        for a in (a0, a1): P = [carapace(a, q) + out_(a, max(q, .05)) * l for q, l in ((.14, .075), (.34, .085), (.56, .108), (.76, .135), (.90, .105), (1.02, .055))]; o = keep(T(tube(P, [.026] * 6, 6, 9, smooth=35), 'wood', .9), 1.8); tie.append(a)
    for a in tie: p = carapace(a, .905) + out_(a, .905) * .10; M = frame(p, out_(a, .905), (0, 0, 1)); keep(T(loft([[M @ q for q in ring((0, 0, z), r, None, 9)] for r, z in ((.085, -.05), (.085, .015), (.055, .035), (.02, .05))], smooth=20), 'metal', .9), 1.6)
    for q0, l in ((.40, .092),): P = [carapace(2 * pi * i / 20, q0) + out_(2 * pi * i / 20, q0) * l for i in range(20)]; loop(P, .023, .024, 'wood', .8, True, lambda i, p: out_(2 * pi * i / 20, q0), 60)
    for a in (-1.57, 1.57, pi): cut_shell(U, a, .60, .19, RW)          # a scallop in cream on each flank, one behind
    bn('chest')
    for (x, y, r, h, sd_) in ((.02, .10, .235, 1.15, 1), (-.25, .27, .165, 1.05, 2), (.27, .30, .185, 1.0, 3), (.05, .47, .135, 1.0, 4), (-.17, -.10, .120, .95, 5)):          # what has grown on it since it was last clean
        a = math.atan2(x, -(y - C0.y)); q = min(.6, V((x / RX, (y - C0.y) / RB)).length * .72); big_barnacle(carapace(a, q) + out_(a, max(q, .06)) * .045, out_(a, max(q, .06)) + V((x * .4, y * .3, .3)), r, h, sd_)
    # ---------------- weed that hangs from the rim behind
    for a, L in ((2.15, .34), (2.75, .42), (-2.30, .42), (-2.95, .32)): b = carapace(a, 1.02); d = V((S(a), -C(a), 0)); bn('rug_B' if abs(a) > 2.3 else 'rug_L' if a > 0 else 'rug_R'); leaf([b - UP * .02, b + d * .07 - UP * L * .45, b + d * .02 - UP * L], [.050, .070, 0], .3, d, 5, 'hair', .7)

    # ---------------- the face: a black hollow under the brow, two plates that work before the mouth, feelers, eyes on stalks
    bn('head'); T(loft([kr((0, y, z), rx, .10, .10, 0, 10, 0, 2.4) for y, z, rx in ()] or [[V((x * k, y, zc + zz * h)) for x, zz in ((-1, -.3), (-.75, .8), (0, 1), (.75, .8), (1, -.3), (.55, -1), (-.55, -1))] for y, k, zc, h in ((-.55, .52, .95, .26), (-.82, .47, .95, .23), (-.97, .38, .94, .19), (-1.02, .22, .93, .11))], smooth=30), 'ink', 1.1)
    leaf([(-.30, -.945, 1.035), (0, -1.005, 1.075), (.30, -.945, 1.035)], [.018, .046, .018], .6, (0, -1, .4), 5, 'ownD', .8, 30)
    for s, sd in SD:
        bn('mouth' + sd); keep(leaf([(s * .120, -.965, 1.055), (s * .175, -1.075, .945), (s * .145, -1.080, .785), (s * .055, -1.010, .640)], [.060, .125, .100, .004], .42, (s * .45, -1, -.1), 0, 'own', 1., 30, half='ownD'), 1.6)
        leaf([(s * .290, -.910, 1.03), (s * .360, -.990, .92), (s * .310, -1.0, .76), (s * .190, -.98, .66)], [.040, .058, .046, 0], .5, (s * .7, -1, 0), 0, 'hide', .8, 30)
        for i in (0, 1): leaf([(s * (.045 + .05 * i), -1.075, .90 - .07 * i), (s * (.018 + .04 * i), -1.135, .84 - .07 * i)], [.024, 0], .8, (0, -1, 0), 0, 'bone', .3)
        bn('feel' + sd); b = V((s * .085, -.985, 1.045)); keep(leaf([b, b + V((s * .05, -.15, .06)), b + V((s * .16, -.27, .02)), b + V((s * .30, -.33, -.12))], [.024, .020, .014, 0], .9, (0, -.3, 1), 7, 'hide', .7), 1.6)
        bn('stalk' + sd); a, b = STK[s], EYE[s]; d = (b - a).normalized(); keep(limb(a, b - d * .08, [(0, .100), (.5, .072), (.80, .074), (1, .095)], 'hide', 8, 1., .15), 2); limb(a, b, [(.46, .070), (.50, .094), (.61, .092), (.65, .068)], 'metal', 8, .5, .1)
        bn('eye' + sd); EM = frame(b, (0, .12, 1), (s * .30, -1, .10)) @ Matrix.Diagonal((EK, EK, EK, 1)); W = lambda o: (o.data.transform(EM), o.data.update(), o)[2]
        keep(W(T(ball(.122, (0, 0, 0), (1, .95, 1.06), 10, 7), 'ink', .9)), 2); q = lambda x, z, l=1.0: V((x, -math.sqrt(max(0, 1 - (x * x + z * z) / .0156)) * .118 * l - .003, z))
        W(keep(leaf([q(-.080 * s, .0, 1.), q(-.030 * s, -.004, 1.02), q(.035 * s, .002, 1.02), q(.086 * s, .024, 1.)], [.004, .056, .062, .004], .16, (0, -1, 0), 7, 'glow', 0, 60), 2)); W(leaf([q(.010 * s, .048, 1.06), q(.004 * s, .0, 1.09), q(.008 * s, -.050, 1.06)], [.004, .020, .004], .3, (0, -1, 0), 0, 'ink', 0)); W(leaf([q(-.034 * s, .012, 1.09), q(-.022 * s, .024, 1.10)], [.004, .011], .5, (0, -1, 0), 0, 'mark', 0))
        # the lid: a hood of shell cut low toward the nose, so that it scowls
        def lid(u, v, s=s): al = mix(-2.2, 2.2, u); r = .150 * C(v * 1.25) + .004; lo = .018 + .105 * S(al) * s * C(al) ** .4 if C(al) > 0 else -.03; return V((S(al) * r, -C(al) * r * (1.16 if C(al) > 0 else .95), mix(lo + .010, .150, S(v * pi / 2))))
        W(keep(sheet(lid, 8, 3, .012, 'own', 'ink', 1., 40, ref=(0, 0, 0)), 2)); W(keep(leaf([(s * -.02, -.05, .125), (s * .03, .02, .205), (s * .10, .11, .285)], [.050, .042, 0], .6, XX, 0, 'own', .8), 1.6))

    # ---------------- legs: thigh of shell with a sharp crest, a dark shin, a long pale point
    for (k, s), h in HIP.items():
        sd = '_L' if s > 0 else '_R'; b = [q + sd for q in (('fleg', 'fshin', 'foot') if k == 'f' else ('hleg', 'hshin', 'hfoot'))]; kn, an, tp = KNE[k, s], ANK[k, s], TIP[k, s]; up = (UP - (kn - h).normalized() * (kn - h).normalized().z).normalized(); ou = V((s, -.35 if k == 'f' else .45, 0)).normalized()
        bn(b[0]); T(ball(.155, h, 1, 8, 6), 'ink', .6); keep(limb(h, kn, [(-.05, .115), (.10, .150), (.42, .165), (.80, .135), (.98, .105), (1.04, .07)], 'hide', 9, 1.4, .10, up, 34), 1.8)
        d = (kn - h).normalized(); keep(leaf([h.lerp(kn, .02) + up * .10, h.lerp(kn, .38) + up * .165, h.lerp(kn, .78) + up * .150, kn + up * .10 + d * .13], [.055, .125, .110, 0], .55, up, 0, 'own', 1.1, 25), 2)
        for t, L in ((.30, .10), (.60, .12)): p = h.lerp(kn, t) + up * .19; leaf([p - d * .04, p + up * .02 + d * .03, p + up * L * .75 + d * L * .8], [.040, .034, 0], .7, d.cross(up), 0, 'own', .7)
        bn(b[1]); T(ball(.110, kn, 1, 8, 6), 'ink', .5); keep(limb(kn, an, [(-.06, .070), (.06, .118), (.35, .112), (.80, .080), (1.0, .086), (1.06, .055)], 'hide', 9, 1.3, .20, ou, 34), 1.8)
        keep(leaf([kn + ou * .06 + UP * .13, kn + ou * .135 - UP * .02, kn.lerp(an, .42) + ou * .135, kn.lerp(an, .84) + ou * .085], [.030, .098, .072, 0], .45, ou, 0, 'own', 1., 25), 2)
        limb(kn, an, [(.84, .075), (.87, .104), (.97, .104), (1.0, .075)], 'metal', 9, .7, .1, ou, 20)
        bn(b[2]); keep(limb(an, tp, [(-.10, .050), (.06, .088), (.34, .086), (.70, .050), (1.0, .004)], 'ownD', 7, 1.2, .35, ou, 24), 2)

    # ---------------- the arms and their claws
    bn('arm_L'); T(ball(.20, SHL, 1, 8, 6), 'ink', .6); keep(limb(SHL, ELL, [(-.05, .13), (.15, .185), (.6, .205), (.95, .165), (1.06, .10)], 'hide', 9, 1.4, .15, (.5, -.3, 1), 34), 1.8); keep(leaf([SHL + V((.05, -.02, .17)), SHL.lerp(ELL, .5) + V((.05, -.02, .235)), ELL + V((.06, -.05, .20)), ELL + V((.17, -.10, .10))], [.08, .165, .14, 0], .35, (.35, -.3, 1), 0, 'own', 1.1, 25), 1.8)
    bn('fore_L'); T(ball(.165, ELL, 1, 8, 6), 'ink', .5); keep(limb(ELL, WRL, [(-.10, .13), (.12, .200), (.6, .200), (1.0, .14)], 'own', 9, 1.3, .20, (.8, -.6, .1), 34), 1.8)
    with within(GM):
        fr, fm = great_claw(bn)
        for q, b, inn in ((fr, 'hand_L', -1), (fm, 'pinch_L', 1)):          # its element, along the outside of both jaws
            bn(b); P = [q[i][0] - q[i][2] * q[i][3] * 1.06 for i in range(1, len(q) - 2)]; keep(leaf(P, [0] + [.036] * (len(P) - 3) + [.026, 0], .7, YY, 0, 'el', .5, 50), 1.6)
    bn('arm_R'); T(ball(.155, SHR, 1, 8, 6), 'ink', .6); keep(limb(SHR, ELR, [(-.05, .10), (.15, .135), (.6, .145), (.95, .12), (1.06, .07)], 'hide', 8, 1.3, .15, (-.5, -.3, 1), 34), 1.6); leaf([SHR + V((-.03, 0, .12)), SHR.lerp(ELR, .5) + V((-.04, -.02, .165)), ELR + V((-.10, -.06, .11))], [.06, .115, 0], .4, (-.35, -.3, 1), 0, 'own', 1., 25)
    bn('fore_R'); T(ball(.115, ELR, 1, 8, 6), 'ink', .5); keep(limb(ELR, WRR, [(-.10, .085), (.12, .125), (.6, .115), (1.0, .08)], 'own', 8, 1.1, .2, (-.8, -.4, .3), 34), 1.5)
    with within(HMR): hammer_claw(bn)

    # ---------------- worn: arrows in the cloth, a crack across the claw, a patch
    U.use('W_0', 'chest')
    for a, q, d in ((-1.35, .45, (-.8, .3, .7)), (2.4, .50, (.5, .8, .6))): n0 = len(F.new); arrow(carapace(a, q) + out_(a, q) * .06, d, 1.5)
    U.use('W_0', 'hand_L')
    with within(GM): leaf([palm_at(-.30, .60, 1, .055), palm_at(-.16, .52, 1, .06), palm_at(-.20, .44, 1, .06), palm_at(-.02, .30, 1, .06)], [.004, .020, .016, 0], .4, (0, -1, 0), 0, 'ink', 0)
    # ---------------- the elements
    apx = carapace(pi, .06); sh = [{'at': carapace(s * .92, .86) + out_(s * .92, .8) * .06, 's': s, 'k': 1.35, 'bone': 'chest'} for s, sd in SD]
    U.kit(crest={'at': carapace(0, .34) - UP * .16, 'k': 1.75, 'rot': (-.10, 0, 0), 'bone': 'chest'}, shoulders=sh,  sign={'M': GM @ Matrix.Translation((.015, 0, .455)) @ Matrix.Diagonal((.72, 1, .72, 1)), 'bone': 'hand_L', 'on': [great_claw.plate]}, back={'at': V((0, .42, 1.42)), 'k': 1.25, 'bone': 'chest'}, feet={'k': 2.05})
    for e in [U.element] if QUICK else ELEMENTS:
        U.use(f'E_{e}_1', 'hand_L')
        with within(GM @ Matrix.Translation((.44, 0, .02)) @ Matrix.Rotation(-.06, 4, 'Y') @ Matrix.Diagonal((2.7, 2.7, 1.35, 1))): weapon(e, 1)
    U.hull = [carapace(2 * pi * i / 14, q, .06) for q in (.3, .6, .85, 1.0) for i in range(14)] + [carapace(math.atan2(x, -(y - C0.y)), .3) + UP * (r * h * .9) for x, y, r, h in ((.02, .10, .235, 1.15), (-.25, .27, .165, 1.05), (.27, .30, .185, 1.0), (.05, .47, .135, 1.0))]          # what it lies on when it is on its back (moves/shellback.py)
    shrink(U, SIZE_)
    U.rest = dict(TIP=TIP, GM=GM, HMR=HMR, HINGE=HINGE)
    return U
SIZE_ = .88
def shrink(U, k):
    """The whole beast at k of the size it is drawn at (its moves are made at the size it is drawn at: U.raw)."""
    U.raw = (dict(U.BONES), dict(U.H), k); S_ = Matrix.Scale(k, 4)
    for g in F.groups.values():
        for o in g:
            o.data.transform(S_); o.data.update()
            if o.name in F.wts: F.wts[o.name] = lambda c, w=F.wts[o.name]: w(c / k)
    U.BONES = {b: (p, tuple(V(h) * k)) for b, (p, h) in U.BONES.items()}; U.H = {b: h * k for b, h in U.H.items()}
def cut_shell(U, a0, q0, r, wt, pal='mark'):
    """The Tidefolk's scallop, flat, laid on the cloth round (a0, q0)."""
    def at_(x, z, l=0.): q = q0 - z / 1.25; a = a0 - x / (1.0 * S(min(1, q) * pi / 2)); return carapace(a, q) + out_(a, q) * (.078 + .040 * q + l)
    n = out_(a0, q0); k = 5
    for i in range(k): g = (i - (k - 1) / 2) * .42; L = r * (1.25 - .06 * abs(i - 2) ** 1.6); P = [(S(g) * L * t, C(g) * L * t - r * .45) for t in (.02, .45, .86, 1.04)]; U.soft(leaf([at_(x, z, .006 * (0 < m < 3) + .003 * (i % 2)) for m, (x, z) in enumerate(P)], [r * .06, r * .165, r * .285, r * .13], .10, n, 0, pal, .45, 60), wt)
    U.soft(leaf([at_(-r * .32, -r * .44), at_(0, -r * .50, .006), at_(r * .32, -r * .44)], [r * .06, r * .13, r * .06], .3, n, 0, pal, .3), wt)

if __name__ == '__main__':
    U = build()
    if os.environ.get('PARTS'):
        c = {}
        for g, os_ in F.groups.items():
            if g == 'base':
                for o in os_: c.setdefault(o['bone'], []).append(sum(len(p.vertices) - 2 for p in o.data.polygons))
        for b, l in sorted(c.items(), key=lambda q: -sum(q[1])): print('PARTS', b, sum(l), sorted(l)[::-1][:12])
    U.finish(actions=[(n, U.old['act_' + n], n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die')], light=3900)
