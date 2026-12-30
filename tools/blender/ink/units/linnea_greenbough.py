"""Linnea Greenbough, Ink Legend: a tulip stood on its head, and a young tree walking in it. The heart of an old forest: tall and slim in bark, a crown of living twigs in bud, a cloak of great
petals in the side's colour that closes round her like a flower, a willow-pale braid as long as she is; and a sapling for a staff, roots at its foot, a seed of light between its leaves.
Her own bones and clips (moves/linnea_greenbough.py). The staff, the bark and the twigs are drawn by functions, so that the Elder Oak (buildings/n_linnea.py) wears the same."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_elves_ink import *
SLUG = 'linnea_greenbough'
SKINS = dict(skin=('#e9b48a', '#ad6d52', '#4b272c'), skinD=('#c08362', '#7c4638', '#381c22'), hair=('#e6e5a0', '#a3ac58', '#3f4a2a'), own=('#efe4cc', '#b29d8b', '#3b2a2d'), ownD=('#74503a', '#48302b', '#1c1114'), flesh=('#c4705e', '#8a4240', '#43202a'), bone=('#f1dfb2', '#c09a68', '#5a3a2c'),
             leaf=('#8cc544', '#468a3c', '#1b4030'), cloth=('#4b5f3e', '#2f4231', '#141f1d'), clothD=('#4b5f3e', '#2f4231', '#141f1d'))

# ------------------------------------------------------------------ what she is made of. Each in the space it is given
def bark(fn, nu=8, nv=5, th=.014, pal='own', ink=1.1, jag=(.10, .16), seed=1, cracks=3, edge=True, ref=None, full=True):
    """A plate of bark over a surface fn(u, v): both ends broken off jagged, pale where the wood shows, with black cracks along it."""
    rg = random.Random(seed); j0 = [rg.uniform(0, 1) if i % 2 else 0. for i in range(nu + 1)]; j1 = [rg.uniform(.55, 1) if i % 2 == 0 else 0. for i in range(nu + 1)]; rl = [1. if i % 2 else .55 for i in range(nu + 1)]
    f = lambda u, v: fn(u, mix(jag[0] * j0[min(nu, round(u * nu))], 1 - jag[1] * j1[min(nu, round(u * nu))], v))
    o = sheet(f, nu, nv, th, pal, 'ink', ink, 24, ref=ref); o['freev'] = [0.] * len(o.data.vertices)
    c0 = V(ref) if ref else V((0, 0, 0)); out = lambda u, v: (lambda n: n if n.dot(fn(u, v) - c0) > 0 else -n)((fn(min(u + .04, 1), v) - fn(max(u - .04, 0), v)).cross(fn(u, min(v + .04, 1)) - fn(u, max(v - .04, 0))).normalized())
    if edge: loop([f(i / nu, 1.) + out(i / nu, .95) * .001 for i in range(nu + 1)], .0065, .005, 'wood', .4, nrm=lambda i, p: out(i / nu, .95))
    for k in range(cracks if full else 0):          # birch marks: short black strokes across the grain, and one long crack
        v0 = mix(.24, .76, (k + rg.uniform(.2, .8)) / cracks); u0 = clamp(.5 + (rg.uniform(.05, .26) if k % 2 else -rg.uniform(.05, .26))); du = rg.uniform(.10, .17); n_ = out(u0, v0); leaf([fn(clamp(u0 + e * du), v0 + .03 * e) + out(clamp(u0 + e * du), v0) * .004 for e in (-1, 0, 1)], [0, .0095, 0], .3, n_, 0, 'ink', 0)
    return o
def round_limb(a, b, r, span, up, flare=.0, bow=.0):
    """fn(u, v) of a plate that lies round a..b over `span` radians, its middle toward up. r: radii along it."""
    a, b = V(a), V(b); M = frame(a, b - a, up); L = (b - a).length; r_ = spline(r, 21)
    def fn(u, v): t = clamp(v) * 20; i = min(19, int(t)); q = mix(r_[i], r_[i + 1], t - i); th = (u - .5) * span; k = 1 + .10 * max(0, 1 - abs(th) / .5); return M @ V((S(th) * q, -C(th) * q * k - bow * S(v * pi) - flare * v * v, v * L))
    return fn
def twig(P, r, pal='ownD', n=5, steps=None, ink=.9): return keep(T(tube(P, r, n, steps or max(3, 2 * len(P) - 1), smooth=0), pal, ink), 2)
def bud(p, d, L=.055, w=.017, pal='metal'):
    p, d = V(p), V(d).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X); return T(loft([[p] * 5, ring(p + d * L * .38, w, None, 5, 2, X, Y), [p + d * L + X * 1e-5 * i for i in range(5)]], (False, False), 0), pal, .6)
def greenleaf(p, d, L, w, nrm, pal='leaf', curl=(0, 0, 0), ink=.7, th=.22, half='cloth'):
    """A leaf off a twig, one half in shade."""
    p, d, c = V(p), V(d).normalized(), V(curl); return leaf([p, p + d * L * .38, p + d * L * .72 + c * L * .12, p + d * L + c * L * .34], [w * .22, w, w * .72, 0], th, nrm, 0, pal, ink, 0, half=half)
def sapling(top=1.30, foot=1.12, k=1., full=True):
    """Her staff, upright, the grip at the origin, its face to -y; foot below, the seed at SEED."""
    z = lambda q: q * top / 1.30
    keep(T(tube([(0, 0, -foot + .05), (.016, 0, -foot * .62), (-.016, .006, -foot * .22), (.0, 0, 0), (.018, -.004, z(.34)), (-.010, 0, z(.66)), (0, 0, z(.80))], [.017, .024, .023, .0215, .024, .024, .030], 7, 10, smooth=0), 'wood', 1.2), 2.2)
    for i, a in enumerate((.4, 1.75, 3.3, 4.9)):          # the roots: they grip like a bird's foot
        d = V((C(a), S(a), 0)); L = (.105, .085, .110, .080)[i]; keep(leaf([d * .006 + UP * (-foot + .27), d * .030 + UP * (-foot + .16), d * L * .75 + UP * (-foot + .065), d * L * 1.15 + UP * (-foot + .004)], [.006, .017, .016, .002], .9, d.cross(UP), 6 if full else 0, 'wood', .8, 0), 2)
    if full:          # a vine up the shaft
        P = [V((S(a) * .026, C(a) * .026, mix(-foot + .30, z(.62), i / 14))) for i, a in enumerate([.6 + i * .95 for i in range(15)])]; T(tube(P, [.0085] * 15, 4, 12, smooth=0), 'leaf', .4)
        for t, sd in ((3, 1), (6, -1), (9, 1), (12, -1)): p = P[t]; greenleaf(p, (p.x * 20 + .2 * sd, p.y * 10, .55), .085, .024, (0, -1, .3), ink=.5)
    # the crown: two arms of wood that open and close round the seed, one curling over it
    c = V((0, 0, z(1.02)))
    A = [V((-.004, 0, z(.76))), V((-.070, 0, z(.84))), V((-.115, 0, z(.98))), V((-.090, 0, z(1.12))), V((-.030, 0, z(1.20))), V((.036, 0, z(1.19))), V((.058, 0, z(1.14)))]; B = [V((.004, 0, z(.76))), V((.062, 0, z(.83))), V((.105, 0, z(.94))), V((.110, 0, z(1.05)))]
    keep(leaf(A, [.024, .025, .023, .019, .015, .010, 0], .8, (0, -1, 0), 10, 'wood', 1.1, 0), 2.4); keep(leaf(B, [.024, .023, .018, 0], .8, (0, -1, 0), 6, 'wood', 1.1, 0), 2.4)
    for p, d, L, w in ((A[1], (-1, 0, -.22), .15, .042), (A[2], (-1, 0, .30), .205, .056), (A[3], (-.72, 0, .85), .22, .060), (A[4], (-.12, 0, 1), .235, .060), (A[5], (.55, 0, .90), .20, .054), (B[1], (1, 0, -.18), .15, .042), (B[2], (1, 0, .22), .195, .054), (B[3], (.80, 0, .75), .20, .054)): keep(greenleaf(p, d, L, w, (0, -1, .12), curl=(-.2 * d[0], 0, .5 if d[2] < .5 else -.1), ink=1., th=.26), 2)
    return c
SEED = V((0, 0, 1.02))
def seed(c, r=.052):
    c = V(c); T(loft([[c - UP * r * 1.35] * 6, [c + V((C(a) * r, S(a) * r, -r * .1)) for a in [i * pi / 3 for i in range(6)]], [c + UP * r * 1.9 + V((C(a), S(a), 0)) * 1e-5 for a in [i * pi / 3 for i in range(6)]]], (False, False), 0), 'mark', .8)
    for a in (.3, 2.4, 4.5): d = V((C(a), S(a), 0)); leaf([c - UP * r * 1.6, c + d * r * 1.25 - UP * r * .2, c + d * r * 1.05 + UP * r * 1.2], [.004, r * .42, 0], .5, d, 5, 'el', .5, 40)

# ------------------------------------------------------------------ her head: skull's middle at the origin, face to -y
def face():
    sk = [(0, -.078, -.146, .015, .012, .012), (0, -.069, -.139, .031, .026, .030, .002), (0, -.050, -.114, .053, .047, .055, .004), (0, -.030, -.080, .070, .066, .085, .005), (0, -.012, -.040, .082, .083, .110, .003), (0, .0, .006, .085, .085, .118, .002),
          (0, .0, .045, .087, .096, .122, .002), (0, .004, .085, .080, .090, .115), (0, .010, .118, .056, .062, .085), (0, .014, .134, .018, .02, .03)]
    hd = T(loft(rings(sk, 14, 1.95), smooth=50), 'skin', .9, back=('hair', lambda p: p.center.y > .030 and p.center.z > -.06 or p.center.z > .092)); on = on_parts([hd]); P = lambda x, z, l=0.: V((x, on(x, z) + .008 - l, z))
    for s in (-1, 1):
        N = (s * .5, -1, 0)
        leaf([P(s * .015, -.006, .001), P(s * .032, .005, .003), P(s * .056, .009, .003), P(s * .084, .013, .001)], [.003, .0150, .0140, .001], .22, N, 0, 'ink', 0)                     # a wide, calm eye: black, the iris lit, a heavy upper lid
        leaf([P(s * .023, -.004, .006), P(s * .043, .0025, .0075), P(s * .068, .0085, .005)], [.002, .0095, .001], .30, N, 0, 'mark', 0)
        leaf([P(s * .031, .002, .010), P(s * .0435, .0045, .011), P(s * .056, .006, .010)], [.0030, .0100, .0030], .30, N, 0, 'leaf', 0); leaf([P(s * .0435, .0110, .0135), P(s * .0435, -.002, .0135)], [.0048, .0040], .4, N, 0, 'ink', 0)
        leaf([P(s * .014, .004, .006), P(s * .040, .0170, .015), P(s * .068, .0175, .009), P(s * .090, .020, .001)], [.002, .0052, .0050, 0], .5, N, 0, 'ink', 0)
        leaf([P(s * .013, .038, .006), P(s * .036, .050, .010), P(s * .064, .054, .008), P(s * .094, .044, .002)], [.0070, .0100, .0070, 0], .5, N, 0, 'ownD', .3, 50)                      # strong dark brows, level over the nose
        leaf([P(s * .070, -.050, .000), P(s * .058, -.068, .002), P(s * .038, -.092, .001)], [0, .0060, .0], .3, (s, -1, 0), 0, 'skinD', 0)
        leaf([P(s * .040, -.022, .002), P(s * .058, -.036, .003), P(s * .072, -.060, .002)], [0, .0060, 0], .3, (s * .6, -1, 0), 0, 'leaf', 0); leaf([P(s * .058, -.016, .002), P(s * .074, -.028, .003), P(s * .082, -.048, .001)], [0, .0050, 0], .3, (s * .8, -1, 0), 0, 'leaf', 0)      # two strokes of green on the cheek
    leaf([P(0, .034, .002), P(0, -.010, .013), P(0, -.040, .026), P(0, -.054, .005)], [.007, .0075, .0115, .005], .9, (0, -1, 0), 0, 'skin', .3, 40)
    leaf([P(.010, .004, .003), P(.013, -.030, .009), P(.012, -.048, .008), P(.002, -.057, .006)], [.001, .0045, .0050, .001], .4, (.5, -1, 0), 0, 'skinD', 0); leaf([P(-.010, -.053, .008), P(0, -.057, .010), P(.010, -.053, .008)], [0, .0035, 0], .5, (0, -1, -.4), 0, 'ink', 0)
    leaf([P(-.029, -.082, .002), P(-.010, -.079, .006), P(0, -.081, .007), P(.010, -.079, .006), P(.029, -.082, .002)], [0, .0062, .0052, .0062, 0], .6, (0, -1, .3), 0, 'flesh', 0); leaf([P(-.017, -.092, .003), P(0, -.095, .008), P(.017, -.092, .003)], [0, .0078, 0], .6, (0, -1, -.2), 0, 'flesh', 0)
    leaf([P(-.030, -.0835, .003), P(-.010, -.0868, .007), P(0, -.0858, .008), P(.010, -.0868, .007), P(.030, -.0825, .003)], [0, .0028, .0030, .0028, 0], .5, (0, -1, 0), 0, 'ink', 0)
    return on
def crown(full=True):
    """The living crown: a twisted twig round the brow, two boughs that rise and fork over the temples, leaves at the tips and gold buds."""
    if full:
        T(tube([V((S(a) * (.100 + .006 * C(5 * a)), -C(a) * (.106 if C(a) > 0 else .134) + .004, .088 - .014 * C(a) + .010 * S(5 * a))) for a in [2 * pi * i / 15 for i in range(16)]], [.0125] * 16, 4, 16, smooth=0), 'ownD', .6)
        leaf([(0, -.112, .042), (0, -.126, .078), (0, -.110, .130)], [0, .0165, 0], .6, (0, -1, .1), 0, 'metal', .6); detail(leaf([(0, -.128, .060), (0, -.137, .078), (0, -.126, .102)], [0, .007, 0], .6, (0, -1, .1), 0, 'glow', .2))
    for s in (-1, 1):
        q = lambda x, y, z: V((s * x, y, z)); M = [q(.070, -.035, .078), q(.125, .010, .165), q(.160, .090, .250), q(.215, .185, .330), q(.205, .270, .450)]
        twig(M, [.020, .0185, .0160, .0130, .006], steps=6)
        E = [(M[1], q(.175, -.055, .245), q(.165, -.065, .350), .013), (M[2], q(.110, .090, .350), q(.095, .100, .455), .012), (M[3], q(.300, .190, .375), q(.330, .235, .460), .011)]
        for a, b, c, r in E: twig([a, b, c], [r, r * .85, r * .4], n=4, steps=4, ink=.7)
        n = V((s * .3, -1, .15))
        for p, d, L, w in ((M[4], (s * -.05, .45, 1), .125, .034), (E[1][2], (s * -.20, .1, 1), .115, .032), (E[2][2], (s * .60, .4, .9), .115, .033), (M[2], (s * .85, .35, .10), .105, .031), (M[3], (s * .45, .9, .0), .110, .031)): keep(greenleaf(p, d, L, w, n, curl=(s * .2, 0, .2), ink=.8, th=.28), 1.6)
        for p, d, L in ((E[0][2], (s * -.05, -.1, 1), .085), (M[2], (s * -.7, -.6, .4), .060), (E[2][1], (s * .4, -.8, .6), .060), (E[1][1], (s * -.5, -.8, .4), .055)): bud(p, d, L, L * .32)

# ------------------------------------------------------------------ the cloak, seen from her back: angle a from the back's middle, t from the shoulders down
PR = spline([.120, .185, .270, .328, .345, .325, .300], 31); PZ = spline([1.500, 1.405, 1.190, .930, .670, .440, .260], 31)
def clk(a, t, k=0.):
    i = min(29, int(clamp(t) * 30)); f = clamp(t) * 30 - i; r = mix(PR[i], PR[i + 1], f) + k; z = mix(PZ[i], PZ[i + 1], f); sd = abs(S(a)); return V((S(a) * r * (1 - .06 * sd), .015 + C(a) * r * mix(.70, .98, t) + .05 * t * t, z))
def cwt(c):
    """Which of the cloak's three parts a point swings with, and which half of it."""
    a = math.atan2(c.x, c.y - .015); t = sm(1.12, .78, c.z); top = sm(1.40, 1.24, c.z); side = clamp(abs(a) / 1.15); side = side * side * (3 - 2 * side); w = {}
    for b, q in (('cape_B', 1 - side), ('cape_L' if a > 0 else 'cape_R', side)): w[b] = w.get(b, 0) + top * q * (1 - t); w[b + '2'] = top * q * t
    w['chest'] = 1 - top; return w
def petal(U, a, t0, t1, w, pal, k=.0, flick=.10, rib='metal', sw=1., ink=1.3, half=None, zl=0., spl=7):
    n = V((S(a), C(a), .10)); ts = (0, .16, .36, .58, .78, .92, 1.); P = [clk(a, mix(t0, t1, q), k + .018 * S(q * pi) + flick * max(0, q - .62) ** 1.5 * 4.2) + UP * (.13 * max(0, q - .72) * flick * 6 + zl * q) for q in ts]
    o = leaf(P, [w * .40, w * .72, w * .97, w, w * .74, w * .36, 0], .13, n, spl, pal, ink, 55, sway=sw, half=half); U.soft(keep(o, 1.6), cwt)
    if rib: q = [p + n.normalized() * w * .135 for p in P[1:6]]; r = leaf([q[0], q[1], q[3], q[4]], [.004, .0095, .0095, 0], .6, n, 0, rib, .4, 50); U.soft(r, cwt)
    return o

# ------------------------------------------------------------------ the hero
S0 = V((-.340, -.170, 1.120)); HC = V((0, -.028, 1.792)); SDS = ((-1, '_R'), (1, '_L')); FOOT = S0.z; WO = .098; YAW = -.78
SH = {s: V((s * .172, .005, 1.482)) for s in (-1, 1)}; EL = {-1: V((-.272, .085, 1.235)), 1: V((.268, .050, 1.215))}
def wrist(g, bar, e): bar = V(bar).normalized(); w = V(e) - V(g); return V(g) + (w - bar * w.dot(bar)).normalized() * WO
WR = {-1: wrist(S0, UP, EL[-1]), 1: V((.315, -.045, .985))}
HIP, KNEE, ANK = {s: V((s * .078, 0, 1.0)) for s in (-1, 1)}, {s: V((s * .086, -.020, .555)) for s in (-1, 1)}, {s: V((s * .090, .015, .100)) for s in (-1, 1)}
BR = [V((.0, .125, 1.735)), V((.015, .245, 1.500)), V((.020, .400, 1.190)), V((.010, .505, .880)), V((.0, .560, .640))]          # the braid
def bones(B):
    P = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, 0, 1.03)), 'spine': ('hips', (0, 0, 1.13)), 'chest': ('spine', (0, 0, 1.32)), 'head': ('chest', (0, -.005, 1.61)), 'braid': ('head', BR[0]), 'braid2': ('braid', BR[1]), 'braid3': ('braid2', BR[2]), 'braid4': ('braid3', BR[3]),
         'cape_B': ('chest', (0, .10, 1.42)), 'cape_B2': ('cape_B', clk(0, .50)), 'tab': ('hips', (0, -.105, 1.03)), 'tab2': ('tab', (0, -.205, .78)), 'staff': ('chest', S0), 'tip': ('staff', S0 + SEED), 'load': ('staff', S0 + SEED), 'roots': ('root', (0, 0, .02)), 'pods': ('chest', (0, 0, 1.25))}
    for s, sd in SDS: P.update({'arm' + sd: ('chest', SH[s]), 'fore' + sd: ('arm' + sd, EL[s]), 'hand' + sd: ('fore' + sd, WR[s]), 'thigh' + sd: ('hips', HIP[s]), 'shin' + sd: ('thigh' + sd, KNEE[s]), 'foot' + sd: ('shin' + sd, ANK[s]), 'cape' + sd: ('chest', (s * .145, .05, 1.43)), 'cape' + sd + '2': ('cape' + sd, clk(s * 1.45, .50))})
    P['fist_L'] = ('fore_L', WR[1]); return {k: (p, tuple(h)) for k, (p, h) in P.items()}

def build():
    U = InkUnit(SLUG, bones, old='cobblekin', tier=2); U.element = 'Earth'; elf_palette(U, **SKINS); bn = lambda b: U.use('base', b)
    # ---------------- the cloak: five great petals over four in shade, gold down their middles, their points turned out
    bn('chest')
    for a in (-1.62, -.58, .58, 1.62): petal(U, a, .10, .93, .150, 'lining', -.030, .08, None, .9, 1.2, spl=7)
    for a, t1, w in ((0, 1.0, .168), (-1.08, .99, .162), (1.08, .99, .162), (-2.00, .86, .118), (2.00, .86, .118)): petal(U, a, .02, t1, w, 'team', .012, .17)
    # ---------------- the mantle: a ring of shorter leaves over the shoulders
    WM = lambda c: (lambda t: {'chest': 1 - t, 'arm_L' if c.x > 0 else 'arm_R': t})(.55 * sm(.13, .28, abs(c.x)))
    for i in range(9):
        a = 2 * pi * (i + .5) / 9 + pi; sd = abs(S(a)); d = V((S(a), C(a), 0)); L = 1. + .12 * (sd < .5); n = d + UP * .9
        P = [V((0, .004, 1.575)) + V((d.x * r * (1.02 + .16 * sd), d.y * r * (.86 if d.y > 0 else .80), z)) for r, z in ((.045, .010), (.120, -.030), (.200 * L, -.105), (.262 * L, -.215), (.325 * L, -.262))]
        U.soft(keep(leaf(P, [.030, .060, .080, .058, 0], .16, n, 6, 'team', 1.1, 50, sway=.35), 1.5), WM)
        if i % 2 == 0: U.soft(leaf([p + n.normalized() * .013 for p in P[:4]], [.003, .008, .009, 0], .6, n, 0, 'metal', .4, 50), WM)
    # ---------------- the body: moss-green cloth, a bodice of three strips of bark, a gold bud for a clasp
    to = elf_torso([(.965, .100, .086, .096, 0, 0), (1.03, .112, .094, .104, 0, 0), (1.10, .104, .088, .094, 0, 0), (1.17, .088, .078, .084, .004, 0), (1.25, .100, .094, .090, .010, 0), (1.34, .126, .130, .102, .012, 0), (1.41, .140, .130, .106, .008, 0), (1.48, .150, .098, .100, .004, 0), (1.525, .115, .072, .080, 0, .005), (1.56, .060, .052, .060, 0, .01)], 'cloth', 1.1, 12)
    WB = lambda c: {'hips': 1 - sm(1.06, 1.16, c.z), 'spine': sm(1.06, 1.16, c.z) * (1 - sm(1.18, 1.34, c.z)), 'chest': sm(1.18, 1.34, c.z)}; U.soft(to, WB)
    T(loft([kr((0, y, z), r, r, r, 0, 10) for z, r, y in ((1.54, .046, .004), (1.60, .038, -.004), (1.68, .037, -.012), (1.72, .040, -.015))]), 'skin', .7)
    prof = [(1.075, .110, .098), (1.17, .097, .092), (1.25, .108, .110), (1.34, .133, .148), (1.415, .130, .142)]
    def girdle(a0, a1, z0, z1):
        def fn(u, v): z = mix(z0, z1, v); a = mix(a0, a1, u); i = max(0, min(3, next((k for k in range(4) if prof[k + 1][0] >= z), 3))); t = (z - prof[i][0]) / (prof[i + 1][0] - prof[i][0]); return V((S(a) * mix(prof[i][1], prof[i + 1][1], t) * 1.08, -C(a) * mix(prof[i][2], prof[i + 1][2], t) * 1.05, z))
        return fn
    for i, (a0, a1, z0, z1) in enumerate(((-1.45, -.42, 1.09, 1.36), (.42, 1.45, 1.09, 1.36), (-.50, .50, 1.075, 1.415))): U.soft(bark(girdle(a0, a1, z0, z1), 4, 3, .012, seed=3 + i, jag=(.10, .16), cracks=2, ref=(0, .02, 1.22)), WB); [U.soft(o, WB) for o in F.new[-2:]]
    bn('hips'); hoop((0, .0, 1.045), (1, 0, 0), (0, 1, 0), .118, .108, .010, .024, 'metal', .7, 10)
    leaf([(0, -.112, 1.095), (0, -.138, 1.045), (0, -.120, .985)], [0, .034, 0], .5, (0, -1, 0), 0, 'metal', .7); detail(leaf([(0, -.138, 1.070), (0, -.152, 1.045), (0, -.140, 1.012)], [0, .014, 0], .6, (0, -1, 0), 0, 'glow', .3))
    # ---------------- the front: one long petal between two short ones; bark on the hips
    def TW(c): return (lambda t, q: {'hips': 1 - t, 'tab': t * (1 - q), 'tab2': t * q})(sm(1.02, .96, c.z), sm(.86, .66, c.z))
    P = [V((0, -.110, 1.035)), V((0, -.160, .930)), V((0, -.215, .770)), V((0, -.232, .600)), V((0, -.225, .470)), V((0, -.270, .350))]; tb = U.soft(keep(leaf(P, [.050, .092, .112, .094, .050, 0], .14, (0, -1, .1), 10, 'team', 1.3, 55, sway=.9), 2), TW); U.soft(leaf([p + V((0, -.017, 0)) for p in P[:5]], [.004, .011, .011, .008, 0], .6, (0, -1, .1), 7, 'metal', .4, 50), TW)
    for s, sd in SDS:
        q = lambda c, sd=sd: (lambda t: {'hips': 1 - t, 'thigh' + sd: t})(.8 * sm(1.0, .80, c.z)); d = V((s * .85, -.55, 0)).normalized(); b = V((s * .088, -.062, 1.030)); U.soft(keep(leaf([b, b + d * .045 - UP * .10, b + d * .070 - UP * .215, b + d * .115 - UP * .315], [.040, .070, .058, 0], .16, d, 7, 'team', 1., 50, sway=.4), 1.5), q)
        b_ = V((s * .070, .0, 1.045)); f = round_limb(b_ + V((s * .010, .0, .0)), b_ + V((s * .070, -.005, -.235)), [.075, .098, .104, .100], 1.9, (s, -.25, .2)); n = len(F.new); bark(f, 6, 3, .012, seed=11 + s, cracks=3, ref=tuple(b_ - V((s * .05, 0, .12)))); [U.soft(o, q) for o in F.new[n:]]
    # ---------------- legs: slim, moss-green hose, shins of bark, feet bare in wrappings of root
    for s, sd in SDS:
        h, k, a = HIP[s], KNEE[s], ANK[s]; yw = s * .12; fd = V((S(yw), -C(yw), 0))
        bn('thigh' + sd); keep(T(loft([kr(h.lerp(k, t), r, r * 1.06, r * 1.12, .006, 9, yw) for t, r in ((-.06, .070), (.12, .080), (.42, .068), (.75, .053), (1.0, .047), (1.06, .036))], smooth=50), 'cloth', 1.), 1.4)
        bn('shin' + sd); keep(T(loft([kr(k.lerp(a, t), r, rf, rb, .006, 9, yw) for t, r, rf, rb in ((-.05, .044, .046, .044), (.06, .046, .046, .052), (.30, .046, .042, .062), (.65, .034, .036, .042), (1.0, .030, .033, .034))], smooth=50), 'cloth', .9), 1.4)
        bark(round_limb(k + fd * .004 + UP * .095, a.lerp(k, .16), [.050, .064, .067, .056, .050], 3.5, fd, .012, .006), 6, 3, .013, seed=21 + s, jag=(.20, .10), cracks=3, ref=tuple(k.lerp(a, .5)))
        bn('foot' + sd); shoe(a, yw, .78, .92, 'ownD'); leaf([a + fd * -.035 + UP * -.01, a + fd * -.085 + UP * .045, a + fd * -.15 + UP * .12], [.020, .026, 0], .4, (s, 0, .2), 5, 'leaf', .6, 40)
        limb(a + UP * .030, a - UP * .025 + fd * .02, [(0, .036), (.1, .045), (.9, .050), (1, .040)], 'bone', 6, .6, .1, fd, 20)
    # ---------------- arms: moss-green sleeves, bark on shoulder and forearm; her right hand on the staff, her left open
    for s, sd in SDS:
        sh, el, wr = SH[s], EL[s], WR[s]
        bn('arm' + sd); keep(limb(sh + V((0, 0, .01)), el, [(-.08, .040), (.06, .056), (.40, .046), (.80, .039), (1.06, .038), (1.12, .028)], 'cloth', 9, .9), 1.4)
        o_ = V((s * .86, .06, .50)).normalized(); b0 = sh + V((-s * .050, .005, .060)); b1 = sh + V((s * .155, .010, -.035))
        for j, (dz, rr, sp, k_) in enumerate(((0, [.070, .096, .104, .092], 3.0, 1.), (-.052, [.062, .082, .088, .078], 2.7, .82))): n = len(F.new); bark(round_limb(b0 + V((s * .03 * j, 0, dz)), b1 + V((s * .012 * j, .0, dz * 1.35)), rr, sp, V((s * .25, 0, 1)), -.020), 7, 3 - j, .013, 'own', 1.2 - .3 * j, (.12, .30), 31 + s + 5 * j, 3, ref=tuple(sh - UP * .06), full=j == 0); keep(F.new[n:], 1.5)
        greenleaf(b0 + V((s * .03, -.03, .078)), (s * .55, -.35, 1), .115, .032, (s * .4, -1, .2), ink=.7); greenleaf(b0 + V((s * .05, .03, .078)), (s * .85, .45, .75), .130, .034, (s * .4, -1, .4), ink=.7)
        bn('fore' + sd); d = (wr - el).normalized(); keep(limb(el - d * .02, wr, [(0, .036), (.10, .042), (.40, .038), (.80, .029), (1.02, .026)], 'skin', 9, .8), 1.4)
        bark(round_limb(el - d * .055, el.lerp(wr, .92), [.060, .062, .056, .046, .047], 4.0, (s * .9, .5, .3), .0, .0), 6, 3, .012, 'own', 1.1, (.26, .12), 41 + s, 3, ref=tuple(el.lerp(wr, .5)))
        bn('hand' + sd)
        if s < 0: fist_(grip_frame(S0, UP, el), s)
        else:
            elf_hand(at(wr), s, spread=.20, curl=.42, k=.95); bn('fist_L'); x_ = V(((el - wr).x, (el - wr).y, 0)).normalized(); fist_(grip_frame(wr - x_ * WO, UP, el), s, m=3)
    # ---------------- the head
    HM = at(HC); bn('head')
    with within(HM):
        face(); [elf_ear(s, .315, .80, .42, .50, .038, ring_='metal') for s in (-1, 1)]
        elf_cap(k=1.13, nu=14, nv=3, line=lambda a: mix(mix(.088, .030, sm(.15, .95, abs(a))), -.110, sm(1.35, 2.5, abs(a))) - .010 * max(0, 1 - abs(a) / .22) - .030 * max(0, 1 - abs(abs(a) - 1.15) / .22))
        for s in (-1, 1):
            lock([(s * .006, -.094, .095), (s * .062, -.082, .104), (s * .099, -.020, .066), (s * .088, .070, .012), (s * .030, .135, -.040)], [.010, .030, .034, .032, .016], (s, -.5, .5), spl=5)
            lock([(s * .018, -.060, .130), (s * .066, .010, .118), (s * .074, .090, .050), (s * .025, .140, -.030)], [.012, .034, .038, .020], (s, -.1, .6), spl=5)
            lock([(s * .080, -.062, .040), (s * .100, -.064, -.040), (s * .090, -.072, -.130), (s * .108, -.074, -.225)], [.010, .017, .013, 0], (s, -.8, 0), spl=5)       # a loose lock before each ear
        crown()
    # ---------------- the braid: crossing strands, leaves woven in, gold at its end
    BW = lambda c: (lambda i, t: {n[i]: 1 - t, n[i + 1]: t} if i < 3 else {'braid4': 1.})(*kz(c)); n = ['braid', 'braid2', 'braid3', 'braid4']; zz = [q.z for q in BR]
    def kz(c):
        z = clamp(c.z, zz[4], zz[0]); i = next(i for i in range(4) if z >= zz[i + 1] - 1e-9); t = (zz[i] - z) / (zz[i] - zz[i + 1]); return i, sm(.45, 1., t)
    bn('braid'); C_ = spline(BR, 101); NB_ = 11; wd = lambda t: mix(.058, .034, t) * (.80 + .20 * S(clamp(t * 6) * pi / 2)); U.soft(T(tube([C_[i] for i in range(0, 90, 9)], [.034, .036, .035, .034, .032, .030, .028, .026, .024, .020], 4, 10, smooth=0), 'hair', .8), BW)
    for i in range(NB_ * 2):
        s = 1 if i % 2 else -1; t = i / (NB_ * 2) * .86; j = int(t * 100); c = C_[j]; d = (C_[min(100, j + 3)] - c).normalized(); w = wd(t); bk = V((0, d.z * -1, d.y)).normalized(); L = .118 * mix(1.05, .85, t)
        U.soft(keep(leaf([c + XX * s * w * .95 - d * L * .28 + bk * .004, c + XX * s * w * .62 + d * L * .18 + bk * w * .55, c - XX * s * w * .30 + d * L * .74 + bk * w * .40], [w * .30, w * .62, w * .12], .75, bk + XX * s * .5, 0, 'hair', .8, 40), 1.3), BW)
    j = 87; c, d = C_[j], (C_[90] - C_[84]).normalized(); U.soft(limb(c - d * .012, c + d * .040, [(0, .026), (.1, .038), (.9, .036), (1, .026)], 'metal', 7, .7), BW); U.soft(keep(lock([c + d * .03, c + d * .10 + YY * .012, c + d * .20 + YY * .05], [.018, .036, 0], (1, -.3, 0), spl=5), 2), BW); U.soft(lock([c + d * .03, c + d * .09 + YY * -.012, c + d * .16 + YY * -.012], [.016, .028, 0], (1, .3, 0), spl=5), BW)
    for t, s in ((.16, 1), (.36, -1), (.56, 1), (.74, -1)): c = C_[int(t * 100)]; U.soft(greenleaf(c + V((s * .035, .025, 0)), (s * .9, .45, -.35), .115, .032, (0, 1, .5), ink=.7), BW)
    # ---------------- the staff and its seed
    bn('staff')
    with within(at(S0, (0, 0, YAW))): sapling(foot=FOOT); [T(loft([kr((0, 0, z + d), r, r, r, 0, 7) for d, r in ((-.016, .020), (-.009, .031), (.009, .031), (.016, .020))], smooth=20), 'metal', .5) for z in (-.105, .105)]
    bn('tip'); seed(S0 + SEED)
    # ---------------- what only the clips show: roots that break from the ground, a handful of seeds
    bn('roots')
    for i in range(6):
        a = 2 * pi * i / 6 + .2; d = V((S(a), -C(a), 0)); f = d.cross(UP) * (1 if i % 2 else -1); L = (.30, .24, .33)[i % 3]; leaf([d * .03, d * L * .45 + UP * L * .50 + f * .03, d * L * .95 + UP * L * .42 + f * .09, d * L * 1.15 + UP * L * (.10 if i % 2 else .75) + f * .12], [.036, .038, .026, 0], .8, f, 0, 'wood', .9, 0)
        if i % 3 == 0: greenleaf(d * L * .9 + UP * L * .45 + f * .08, d * .4 + UP, .13, .036, f, ink=.6)
    bn('pods')
    for i, (x, y, z) in enumerate(((0, 0, 0), (.045, .03, .035), (-.03, .045, .045), (.02, -.02, .07))): c = V(U.H['pods']) + V((x, y, z)); T(loft([[c - UP * .03] * 5, ring(c, .024, None, 5), [c + UP * .042 + V((1e-5 * i, 0, 0)) for i in range(5)]], (False, False), 0), 'glow' if i % 2 == 0 else 'dark', .6)
    # ---------------- worn
    U.use('W_0', 'cape_B2'); p = clk(.35, .62, .03); U.soft(arrow_(p, (.25, 1, .35)), cwt); [U.soft(o, cwt) for o in F.new[-3:]]
    U.use('W_0', 'fore_L'); limb(EL[1].lerp(WR[1], .25), EL[1].lerp(WR[1], .75), [(0, .058), (.1, .066), (.9, .058), (1, .05)], 'mark', 8, .6)
    U.use('W_0', 'staff'); W = at(S0, (0, 0, YAW)); leaf([W @ V(q) for q in ((.014, -.026, .30), (-.010, -.027, .38), (.012, -.027, .45), (-.006, -.026, .54))], [.002, .009, .008, 0], .4, (0, -1, 0), 0, 'ink', 0)
    # ---------------- elements
    sh = [{'at': SH[s] + V((s * .060, .02, .085)), 's': s, 'k': .80, 'bone': 'arm' + sd} for s, sd in SDS]; cr = {'at': HC + V((0, .012, .014)), 'k': 1.0}; wp = {'at': S0 + V((0, 0, -.20)), 'k': (2.1, 2.1, .78), 'rot': (0, 0, YAW), 'bone': 'staff', 'blade': False}
    only = [U.element] if QUICK else ELEMENTS; sign_ = {'at': (0, -.30, .70), 'k': .36, 'bone': 'tab', 'on': [tb]}; rest = dict(weapon=wp, sign=sign_, back={'at': (0, .16, 1.44), 'k': .86}, feet={'k': 1.05})
    U.kit(only=[e for e in only if e != 'Earth'], crest=cr, shoulders=sh, **rest)
    if 'Earth' in only:          # her own: mossy stones that the bark has grown round, and pebbles that hang about the seed
        U.kit(only=['Earth'], shoulders=[{**q, 'first': False} for q in sh], **rest)
        for s, sd in SDS:
            U.use('E_Earth_0', 'arm' + sd); b0 = SH[s] + V((s * .035, .045, .070)); slab(b0, (s * .30, .35, 1), .135, .062, .050, (s * .4, -1, 0), 5 + s, ink=.8); slab(b0 + V((s * .070, .010, -.020)), (s * .85, .30, .75), .115, .052, .044, (s * .4, -1, 0), 9 + s, ink=.8)
            U.use('E_Earth_1', 'head'); q = lambda x, y, z: HC + V((s * x, y, z)); slab(q(.120, .010, .150), (s * .8, -.2, .9), .085, .040, .034, (s * .4, -1, 0), 21 + s, ink=.7); slab(q(.158, .090, .250), (s * -.5, .1, 1), .080, .034, .030, (s * .4, -1, 0), 25 + s, ink=.7)
        W = at(S0, (0, 0, YAW)); U.use('E_Earth_0', 'staff')
        for i, a in enumerate((.9, 2.6, 4.3)): d = V((C(a), S(a), 0)); slab(W @ (d * .030 + UP * (-FOOT + .10 + .05 * i)), W.to_3x3() @ (d + UP * .3), .070, .038, .030, UP, 40 + i, ink=.6)
        for lv, R_ in ((2, ((.30, YAW - 1.5, -.05), (.30, YAW + 1.5, .18), (.40, 5.3, -.14))),):
            U.use('E_Earth_%d' % lv, 'tip')
            for i, (r, a, z) in enumerate(R_): d = V((C(a), S(a), 0)); slab(S0 + SEED + d * r * .9 + UP * z, d * .3 + UP, .075 + .02 * lv, .036 + .008 * lv, .032, d, 60 + i + lv, 'fly', .7)
    U.G = dict(S0=S0, SEED=SEED, SH=SH, EL=EL, WR=WR, WO=WO, FOOT=FOOT, N0=(S(YAW), -C(YAW), 0))
    U.finish(actions=[], light=5200)
def fist_(M, s, k=.96, bar=.0235, m=4):
    """strokes.fist() with fewer corners."""
    n0 = len(F.new)
    for i in range(m):
        z = (-.036 + .0235 * i) if m == 4 else -.034 + .034 * i; w = 1. if m == 4 else 1.35; T(tube([(C(a) * bar, S(a) * bar, z) for a in [(-.2 - 4.0 * q / 4) * s for q in range(5)]], [.0135 * w, .015 * w, .015 * w, .013 * w, .009 * w], 5, 5, smooth=50), 'skin', .55)
    T(tube([(.045, .018 * s, -.045), (.012, .036 * s, -.035), (-.022, .03 * s, -.02)], [.014, .014, .009], 5, 4), 'skin', .55)
    T(loft([[V((x, y * w + .004, z * h)) for y, z in ((-1, -.8), (-1, .8), (-.3, 1), (.6, .8), (.6, -.8), (-.3, -1))] for x, w, h in ((.012, .03, .046), (.03, .036, .05), (.075, .032, .04), (.10, .026, .03))], smooth=40), 'skin', .8)
    for o in F.new[n0:]: o.data.transform(M @ Matrix.Diagonal((k, k, k, 1))); o.data.update()
def arrow_(p, d, L=.42):
    p, d = V(p), V(d).normalized(); o = T(tube([p - d * .05, p + d * L], [.010, .010], 5, 2, smooth=0), 'wood', .6)
    for s in (0, 1): n = d.orthogonal() if s else d.cross(d.orthogonal()); leaf([p + d * L * .68, p + d * L * .85, p + d * L * 1.05], [0, .035, .02], .15, n, 0, 'mark', .4)
    return o
if __name__ == '__main__': build()
