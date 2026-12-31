"""Steamcaller, Ink Legend: a kettle with a priest under it. A little old one of the hot springs, bowed double beneath a conch as big as itself: a tower of knobbed whorls that leans back over it, its great lipped
mouth hanging forward over the priest's bald head, and in the mouth it boils. A copper pipe comes round the left shoulder to its lips and both its hands; when it blows, cheeks out like two moons, the whole shell
answers. Shawl, robe and the long cloth tied round the shell are the side's. Tidefolk, Fire, Bronze, a caster; it comes in pairs. Bones and clips are its own (moves/steamcaller.py).
conch() (the shell), pipe() and vent() are drawn in spaces of their own, so that Boiling Vents can be hung with them."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_tidefolk_ink import *
SD = ((-1, '_R'), (1, '_L'))
COL = dict(ownD=('#b79fb4', '#7d617f', '#372339'), skinD=('#d9cbe0', '#a48db4', '#4a3557'), hide=('#5a4380', '#33234f', '#120b20'), wood=('#b79a78', '#7a5d4c', '#33222a'), flesh=('#a86f8e', '#6a3c5f', '#2a1430'))
# ------------------------------------------------------------------ the shell. Its own space: the axis up z, the middle of the great whorl at the origin, its mouth toward -y
R0, RT, RA, HZ, TURNS = .160, .188, .690, 1.22, 3.80
def whorl(t):
    """The middle of the tube t turns above the mouth, how much smaller it is there, and which way is out."""
    q = RA ** t; a = pi - 2 * pi * t; return V((C(a) * R0 * q, S(a) * R0 * q, HZ * (1 - q))), q, V((C(a), S(a), 0))
SEC = [(1.10, .30), (1.03, -.22), (.80, -.68), (.42, -1.04), (-.50, -1.0), (-.90, .05), (-.45, .98), (.22, .92), (.74, .66)]      # out, up: a hard shoulder, a long flank under it
LIP = [((-.165, -.12, .020), 1.02), ((-.140, -.245, .060), 1.04), ((-.095, -.365, .105), 1.12), ((-.060, -.455, .130), 1.28), ((-.045, -.510, .138), 1.52)]
MC = V((-.045, -.470, .136)); MN = V((.10, -1, .02)).normalized()         # the mouth: its middle, and which way it looks
def onw(t, o=1., u=0.):
    c, q, d = whorl(t); return c + d * RT * q * o + UP * RT * q * u * 1.12
def conch(full=True):
    rs = []; n = int(TURNS * (11 if full else 8)); m = len(SEC)
    for i in range(n + 1):
        t = TURNS * (1 - i / n) ; c, q, d = whorl(t); rs.append([c + d * RT * q * o + UP * RT * q * u * 1.12 for o, u in SEC])
    pts = [V((-R0, 0, 0))] + [V(p) for p, _ in LIP]
    for j, (p, k) in enumerate(LIP):
        p = V(p); tn = (pts[min(j + 2, len(pts) - 1)] - pts[j]).normalized(); out = (-XX - tn * (-XX).dot(tn)).normalized(); up = tn.cross(out); up = up if up.z > 0 else -up; w = sm(0, 4, j)
        rs.append([p + (out * mix(o, C(math.atan2(u, o)), w) + up * mix(u * 1.12, S(math.atan2(u, o)) * 1.10, w)) * RT * k for o, u in SEC])
    L = rs[-1]; c = sum(L, V()) / m; tn = MN; nb = len(rs); rs += [[c + (p - c) * k - tn * d for p in L] for k, d in ((.90, .004), (.66, .10), (.50, .20))]
    T_ = lambda p: 'flesh' if p.index >= (nb - 0) * m else None
    o = T(loft(rs, (True, True), 22), 'own', 1.6); keep(o, 2.2); uv = o.data.uv_layers['UV'].data
    for p in o.data.polygons:
        r, s = divmod(p.index, m); pal = None
        if r >= nb - 1: pal = 'flesh' if r < nb + 1 else 'ink'
        elif r < n and s in (3, 6): pal = 'ink'            # the groove between two whorls
        elif r < n + 3 and s == 2: pal = 'ownD'            # its foot is darker
        if pal and p.index < (len(rs) - 1) * m:
            for l in p.loop_indices: uv[l].uv = ((PAL[pal] + .5) / NPAL, uv[l].uv[1])
    # the knobs on its shoulder, and the points of its lip
    for i, t in enumerate([.16, .30, .44, .58, .72, .86, 1.00, 1.16, 1.32, 1.48, 1.66, 1.86, 2.08, 2.36] if full else [.3, .5, .7, .95, 1.2, 1.5]):
        c, q, d = whorl(t); b = onw(t, .92, .34); L = .200 * q ** .66; tg = V((-d.y, d.x, 0)); dr = (d + UP * .55).normalized(); w = .076 * q ** .62
        X = tg; Y = dr.cross(X); k_ = T(loft([[b - dr * .03 + (X * C(a) + Y * S(a)) * w for a in [2 * pi * (j + .5) / 4 for j in range(4)]], [b + dr * L * .5 + UP * L * .04 + (X * C(a) + Y * S(a)) * w * .58 for a in [2 * pi * (j + .5) / 4 for j in range(4)]], [b + dr * L + UP * L * .22] * 4], (False, False), 0), 'own', 1.); keep(k_, 2.2)
    c = sum(L_ := rs[nb - 1], V()) / m
    for i, (a, ln, w) in enumerate(((1.50, .20, .075), (2.35, .17, .070), (.62, .19, .072), (3.25, .12, .062), (-.20, .13, .062), (4.05, .09, .055))):
        d = V((C(a), 0, S(a))); d = (d - tn * d.dot(tn)).normalized(); b = c + d * RT * 1.42; keep(leaf([b - d * .05 - tn * .02, b + d * ln * .45 + tn * .015, b + d * ln + tn * .055], [w, w * .72, 0], .42, tn, 0, 'own', 1.2, 0, half='flesh'), 2.4)
    if full:
        for t, w in ((.30, .008), (.72, .008), (1.16, .006), (1.66, .005)):        # growth lines, a few and sure
            detail(leaf([onw(t, 1.02, -.18), onw(t + .015, .86, -.60), onw(t + .02, .60, -.90)], [0, w, w * .4], .4, whorl(t)[2] - UP * .4, 0, 'ink', 0))
    return rs[n + 2:n + 4]          # two sections of its neck, for what is tied round it
def boil():
    """What stands in its mouth: dark water with a whirl of light in it, and bubbles."""
    c = MC - MN * .035; X = V((1, 0, 0)); X = (X - MN * X.dot(MN)).normalized(); Z = X.cross(-MN); Z = Z if Z.z > 0 else -Z; r = RT * 1.16; q = lambda a, k, h=0.: c + (X * C(a) + Z * S(a) * 1.08) * r * k + MN * h
    T(loft([[q(2 * pi * i / 10, k, h) for i in range(10)] for k, h in ((1.08, -.03), (1.0, .0), (.55, .012), (.05, .016))], (True, True), 20), 'dark', .4)
    for a0, w, pal, h in ((.4, .058, 'el', .022), (.4 + pi, .050, 'el', .022), (.75, .026, 'glow', .036), (.75 + pi, .022, 'glow', .036)):
        P = [q(a0 + 2.9 * i / 6, mix(.98, .10, (i / 6) ** .9), h) for i in range(7)]; keep(leaf(P, [w * .3, w, w * 1.05, w * .95, w * .75, w * .5, 0], .35, MN, 11, pal, 0, 60), 1.6)
def bubble(c, r): return T(loft([ring(c + UP * r * z, r * k, None, 7) for z, k in ((-.92, .3), (-.45, .88), (.25, .95), (.80, .55), (1., .05))], (True, True), 40), 'glow', .5, back=('el', lambda p: p.center.z < c.z - r * .1))
def vent(p, n, r, k=1., wisps=2, seed=0):
    """A blowhole: a crater of shell with the light in it and the hooks of steam it lets go."""
    p, n = V(p), V(n).normalized(); X = n.orthogonal().normalized(); Y = n.cross(X)
    T(loft([[p + (X * C(a) + Y * S(a)) * r * w + n * r * z for a in [2 * pi * j / 7 for j in range(7)]] for w, z in ((1.25, -.5), (.80, .85), (.52, .85), (.42, .2))], (False, True), 0), 'bone', .8, back=('glow', lambda q: q.index >= 14))
    for i in range(wisps):
        s = 1 if (i + seed) % 2 else -1; x = (X if abs(X.z) < .8 else Y) * s; L = (.17 if i == 0 else .12) * k; b = p + n * r * .6 + x * r * .25; puff(b, (n + UP * 1.1).normalized(), x, L, r * (.70 - .2 * i), (0, -1, 0) if abs(n.y) > .5 else (n.x or 1, -.6, 0))
def puff(b, d, x, L, w, nrm, pal='snow', core=True):
    """One curl of steam: it swells, leans, and rolls over at its end."""
    P = [b, b + d * L * .28 - x * L * .10, b + d * L * .60 + x * L * .10, b + d * L * .86 + x * L * .34, b + d * L * .80 + x * L * .58, b + d * L * .62 + x * L * .50]; o = keep(leaf(P, [w * .35, w * .85, w * 1.15, w * .95, w * .6, 0], .5, nrm, 11, pal, .8, 60), 1.8)
    if core: nn = V(nrm).normalized(); leaf([p + nn * w * .5 for p in P[1:5]], [0, w * .42, w * .36, 0], .4, nrm, 7, 'el', 0, 60)
    return o

# ------------------------------------------------------------------ the pipe: from under the shell round the left shoulder, down over the breast and up again to the lips
def pipe(P, R):
    Q = spline(P, 25); W = spline(R, 25); o = keep(T(tube(Q, W, 8, 25, smooth=50), 'metal', 1.1), 2.2); return Q

# ------------------------------------------------------------------ where everything is
SP = V((.015, .205, .985)); TILT = (-.40, .07, .0); SM_ = at(SP, TILT, 1.); sp = lambda *p: SM_ @ V(p if len(p) == 3 else p[0])
HC = V((0, -.330, .905)); HM = at(HC, (.10, 0, 0), 1.22); hp = lambda *p: HM @ V(p)
SH = {s: V((s * .170, -.075, .860)) for s in (-1, 1)}; GRIP_ = {-1: V((-.055, -.500, .600)), 1: V((.150, -.385, .700))}; ELB = {-1: V((-.300, -.170, .640)), 1: V((.330, -.130, .650))}
HIP, KNEE, ANK = {s: V((s * .085, .045, .420)) for s in (-1, 1)}, {s: V((s * .120, -.055, .255)) for s in (-1, 1)}, {s: V((s * .125, .035, .085)) for s in (-1, 1)}
LIPS = hp(0, -.178, -.052)
PIPE = [sp(.20, .05, -.10), V((.265, .060, .905)), V((.250, -.130, .900)), V((.205, -.300, .795)), V((.150, -.385, .700)), V((.040, -.470, .610)), V((-.055, -.500, .600)), V((-.090, -.545, .690)), V((-.045, -.560, .800)), LIPS + V((0, -.012, 0))]
PR = [.034, .036, .037, .036, .034, .033, .031, .027, .021, .015]
VENTS = {'v1': (.23, .62, 1.0), 'v2': (.79, .62, .95), 'v3': (1.25, .62, .80)}       # t on the whorl, how high, size
def wrist(s):
    i = min(range(len(PIPE)), key=lambda i: (PIPE[i] - GRIP_[s]).length); d = (PIPE[i + 1] - PIPE[i - 1]).normalized(); w = ELB[s] - GRIP_[s]; return GRIP_[s] + (w - d * w.dot(d)).normalized() * .080, d
def bones(B=None):
    P = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, .055, .460)), 'chest': ('hips', (0, .045, .640)), 'head': ('chest', (0, -.165, .880)), 'jaw': ('head', tuple(hp(0, -.03, -.05))), 'cheeks': ('head', tuple(hp(0, -.075, -.048))), 'beard': ('head', tuple(hp(0, -.10, -.09))),
         'pipe': ('head', tuple(LIPS)), 'shell': ('chest', (0, .060, .800)), 'boil': ('shell', tuple(sp(MC - MN * .035))), 'tip': ('shell', tuple(sp(MC + MN * .03))), 'jet': ('tip', tuple(sp(MC + MN * .0))), 'crown': ('shell', tuple(sp(whorl(TURNS)[0]))),
         'rF': ('hips', (0, -.085, .470)), 'rB': ('hips', (0, .185, .470)), 'tailA': ('shell', tuple(sp(whorl(3.05)[0] + V((0, .05, 0))))), 'tailA2': ('tailA', tuple(sp(whorl(3.05)[0]) + V((.04, .33, -.03)))), 'tailB': ('shell', tuple(sp(-.02, .33, -.06))), 'tailB2': ('tailB', tuple(sp(-.02, .33, -.06) + V((.08, .20, -.26)))), 'belly': ('chest', (0, -.02, .70))}
    for k, (t, u, _) in VENTS.items(): P[k] = ('shell', tuple(sp(onw(t, .80, u))))
    for s, sd in SD: P.update({'arm' + sd: ('chest', tuple(SH[s])), 'fore' + sd: ('arm' + sd, tuple(ELB[s])), 'hand' + sd: ('fore' + sd, tuple(wrist(s)[0])), 'thigh' + sd: ('hips', tuple(HIP[s])), 'shin' + sd: ('thigh' + sd, tuple(KNEE[s])), 'foot' + sd: ('shin' + sd, tuple(ANK[s]))})
    return P

def hemline(fn, us, vs, w, off=.010, pal='mark', free=None, ink=.3):
    """A pale stroke on a cloth fn(u, v), swaying as the cloth does there."""
    P, N = [], []
    for u, v in zip(us, vs): p = fn(u, v); n = (fn(min(u + .01, 1), v) - fn(max(u - .01, 0), v)).cross(fn(u, min(v + .04, 1)) - fn(u, max(v - .04, 0))).normalized(); P.append(p); N.append(n)
    rs = []; m = len(P)
    for i, (p, n) in enumerate(zip(P, N)): t = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); s = n.cross(t).normalized(); k = w * (1 if 0 < i < m - 1 else .3); rs.append([p + s * k + n * off * .6, p + n * off * 1.3, p - s * k + n * off * .6, p - n * off * .3])
    o = T(loft(rs, smooth=60), pal, ink); f = sum(vs) / m if free is None else free; o['freev'] = [clamp(f)] * len(o.data.vertices); return o
def webfoot(a, yaw=0., k=1., pal='hide', web='flesh', claw='bone'):
    """A bare webbed foot under the ankle a: three long toes with a fan of skin between them. Built toward -y, turned out by yaw."""
    a = V(a); D = V((S(yaw), -C(yaw), 0)); X = V((C(yaw), S(yaw), 0)); b = V((a.x, a.y, 0)); h = a.z
    keep(T(loft([[b + D * d * k + X * w * k * x + UP * z for x, z in ((-1, .0), (-.85, hh * .6), (0, hh), (.85, hh * .6), (1, 0))] for d, w, hh in ((-.075, .020, h * .55), (-.045, .040, h * 1.02), (.02, .044, h * 1.05), (.075, .050, h * .66), (.115, .058, h * .44))], (True, True), 35), pal, 1.), 1.6)
    tp = []
    for i, (an, L) in enumerate(((-.52, .150), (.0, .185), (.52, .150))):
        d = (D * C(an) + X * S(an)).normalized(); r = b + D * .080 * k + X * S(an) * .050 * k; e = r + d * L * k; tp.append((r, e)); keep(leaf([r - d * .03 + UP * h * .38, r + d * L * .45 * k + UP * h * .40, e + UP * .016], [.026 * k, .025 * k, .010 * k], .9, UP + d * .3, 0, pal, .8, 40), 1.6); leaf([e - d * .012 + UP * .022, e + d * .022 + UP * .018, e + d * .046 * k + UP * .004], [.011 * k, .010 * k, 0], .9, UP, 0, claw, .5, 0)
    for (r0, e0), (r1, e1) in zip(tp, tp[1:]):
        m = (e0 + e1) / 2; m = m + (r0 + r1 - e0 - e1) * .5 * .24; q = [r0, r1, r1.lerp(e1, .88), m, r0.lerp(e0, .88)]; T(loft([[p + UP * (.020 if j > 1 else h * .30) for j, p in enumerate(q)], [p + UP * .006 for p in q]], (True, True), 0), web, .6)

def head():
    """A bald old head, wide as a toad's: brow like a ledge, eyes nearly shut against the steam, two cheeks that are bellows, whiskers that feel the heat."""
    F.bone = 'head'
    sk = [(0, -.050, -.128, .045, .050, .050), (0, -.040, -.108, .082, .076, .078, .004), (0, -.024, -.066, .112, .104, .104, .004), (0, -.012, -.020, .122, .114, .122, .003), (0, -.004, .026, .118, .108, .128, .003), (0, .010, .072, .098, .084, .118), (0, .026, .106, .062, .052, .080), (0, .034, .120, .018, .018, .030)]
    hd = keep(T(loft(rings(sk, 14, 2.15), smooth=46), 'hide', 1.1, back=('skinD', lambda p: p.center.y < -.055 and p.center.z < -.050)), 1.5); on = on_parts([hd]); P = lambda x, z, l=0.: V((x, on(x, z) + .008 - l, z))
    for s in (-1, 1):
        N = (s * .55, -1, .1)
        leaf([P(s * .016, -.004, .002), P(s * .045, .000, .004), P(s * .080, .014, .004), P(s * .106, .032, .001)], [.005, .024, .022, .001], .25, N, 0, 'ink', 0)
        leaf([P(s * .028, -.006, .009), P(s * .055, -.001, .012), P(s * .088, .014, .008)], [.002, .0135, .001], .35, N, 0, 'glow', 0); leaf([P(s * .056, .010, .018), P(s * .056, -.012, .018)], [.0055, .0040], .4, N, 0, 'ink', 0)
        keep(leaf([P(s * .004, .014, .006), P(s * .036, .024, .020), P(s * .076, .040, .018), P(s * .116, .062, .002)], [.012, .018, .017, 0], .75, N, 6, 'hide', .8, 40), 1.6)           # the brow, a ledge
        leaf([P(s * .018, -.026, .003), P(s * .048, -.034, .004), P(s * .082, -.022, .003)], [0, .0052, 0], .3, N, 0, 'ink', 0)       # a bag under the eye
        for i, (z, x) in enumerate(((.074, .012), (.090, .010))): detail(leaf([P(s * x, z, .002), P(s * .040, z + .006, .003), P(s * .066, z + .002, .002)], [0, .0042, 0], .3, (0, -1, .8), 0, 'ink', 0))
        leaf([P(s * .012, -.024, .004), P(s * .018, -.034, .005), P(s * .010, -.040, .005)], [.001, .0042, .001], .4, (s * .5, -1, 0), 0, 'ink', 0)          # nostrils
        # a fin for an ear, folded back under the shell
        b = V((s * .108, .020, .000)); fin([b + V((0, 0, .046)), b + V((s * .006, 0, .012)), b + V((s * .004, 0, -.024)), b + V((0, .0, -.056))], [V((s * .190, .080, .090)), V((s * .248, .090, .014)), V((s * .232, .085, -.070)), V((s * .160, .065, -.132))], 'flesh', 'bone', (s * .35, -1, 0), .9, .35, .009)
    leaf([P(-.026, -.076, .004), P(0, -.082, .010), P(.026, -.076, .004)], [.004, .014, .004], .8, (0, -1, 0), 0, 'flesh', .5, 40)        # lips, pursed
    keep(hoop((0, .012, .052), (1, 0, 0), (0, 1, .10), .120, .125, .007, .013, 'metal', .7, 14), 1.4); pearl(V((0, -.122, .038)), .026, [(-1, .1, 0), (1, .1, 0)], (0, -1, .2), base=(0, .3, -1), n=7)
    F.bone = 'cheeks'
    for s in (-1, 1):
        ck = keep(T(ball(.062, (s * .078, -.090, -.054), (.92, .92, .92), 9, 6, 60), 'skinD', .9), 1.6); leaf([V((s * .116, -.128, -.034)), V((s * .134, -.104, -.050)), V((s * .128, -.092, -.078))], [0, .0055, 0], .4, (s, -.8, 0), 0, 'flesh', 0)
    F.bone = 'beard'
    for i, (x, L, sx) in enumerate(((-.075, .20, -.5), (-.034, .26, -.15), (.034, .25, .18), (.075, .19, .55))):
        b = V((x, -.092 + abs(x) * .25, -.108)); s = 1 if x > 0 else -1; tentacle([b + V((0, .03, .02)), b + V((sx * .02, -.012, -.05)), b + V((sx * .05, -.004, -L * .55)), b + V((sx * .08, -.02, -L * .9)), b + V((sx * .08 + s * .04, -.045, -L * 1.02)), b + V((sx * .08 + s * .055, -.045, -L * .86))], [.022, .024, .020, .015, .009, 0], (0, -1, .1), 9, 5, 'hide', 'skinD', None, ink=.8, flip=-s, k=1.8)

def build():
    U = InkUnit('steamcaller', bones, old='shade_imp', tier=0); U.element = 'Fire'; tide_palette(U, **COL); H = U.H; bn = lambda b: U.use('base', b)
    # ---------------- the shell
    n0 = len(F.new)
    with within(SM_):
        bn('shell'); neck = conch(); bn('boil'); boil()
        for x, z, r in ((-.10, -.13, .042), (.045, -.155, .054), (.120, -.085, .030)): c = MC + V((x, 0, z)) + MN * .015; bubble(c, r)
        for k, (t, u, q) in VENTS.items(): bn(k); c, w, d = whorl(t); vent(onw(t, .80, u + .12), d * .7 + UP * .8, .046 * q, q, 1, int(k[1]))
        bn('shell'); a = whorl(TURNS)[0]; T(loft([ring(a + UP * z, r, None, 7) for z, r in ((-.16, .062), (-.02, .058), (.03, .070), (.03, .046), (-.03, .040))], (True, True), 0), 'own', 1., back=('glow', lambda p: p.index >= 28))      # the point is broken off: a chimney
        bn('crown'); puff(a - UP * .02 - YY * .01, (UP + V((0, -.30, 0))).normalized(), YY, .27, .058, (1, -.4, 0))
        bn('jet'); jet()
    with within(SM_): bn('shell'); light(1.04, 1.52, .013); light(.30, .80, .016)
    shell = [o for o in F.new[n0:] if o['bone'] == 'shell'][:1]
    # ---------------- the cloth wound round it, from the great whorl up to the chimney; one end flies from the top, the other is knotted behind
    bn('shell'); TW = (-.10, 3.05); NW = 36
    def wound(u, v):
        t = mix(TW[0], TW[1], u); c, q, d = whorl(max(t, 0)); a = pi - 2 * pi * t; d = V((C(a), S(a), 0)); o, w = (mix(1.120, 1.075, v / .5), mix(.27, -.24, v / .5)) if v < .5 else (mix(1.075, .86, v / .5 - 1), mix(-.24, -.70, v / .5 - 1)); k = 1 + .05 * S(u * 95) * v; return SM_ @ (c + d * (RT * q * o * k + .013) + UP * RT * q * w * 1.12)
    wr = keep(sheet(wound, NW, 2, .012, 'field', 'ink', 1.1, 24, ref=tuple(SP)), 2)
    for v, w in ((0., .010), (1., .010)): loop([wound(i / NW, v) for i in range(NW + 1)], lambda u, w=w: w * (1 - .45 * u), .008, 'mark', .4, nrm=lambda i, p, v=v: p - SM_ @ (UP * (SM_.inverted() @ p).z))
    with within(SM_):          # and once round the neck of the mouth
        A, B = neck; ca, cb = (sum(q, V()) / len(q) for q in neck)
        def band(u, v): j = int(u * len(A) + .5) % len(A); a, b = ca + (A[j] - ca) * 1.055, cb + (B[j] - cb) * 1.045; return a.lerp(b, mix(-.55, .55, v))
        keep(sheet(band, len(A), 1, .010, 'field', 'ink', 1., 24, True, ref=(ca + cb) / 2), 1.6)
        for v in (0., 1.): loop([band(i / len(A), v) for i in range(len(A))], .009, .007, 'mark', .4, True, lambda i, p, v=v: p - ca.lerp(cb, v))
    K0 = wound(.268, .55); n_ = V((K0.x - SP.x, K0.y - SP.y, 0)).normalized(); K1 = wound(1., .5); m_ = V((.1, 1, .15)).normalized()
    keep(T(ball(.064, K0 + n_ * .020, (1., .8, 1.), 7, 5, 25), 'field', 1.), 1.5)
    for b, K, nn, x0, P_, w0 in (('tailA', K1, m_, 0, [(0, 0, 0), (.02, .12, .02), (.05, .27, -.02), (.02, .42, -.13), (.06, .56, -.24)], .040), ('tailB', K0, n_, .02, [(0, 0, 0), (.05, .10, -.08), (.09, .20, -.26), (.12, .25, -.46), (.18, .33, -.62)], .058)):
        bn(b); Q = spline([K + nn * .02 + V((x0, 0, 0)) + V(q) for q in P_], 31)
        def tail(u, v, Q=Q, w0=w0):
            a = u * 2 - 1; L = 1 - .16 * (1 - abs(a)); k = min(v * L, 1) * 30; j = min(29, int(k)); c = Q[j].lerp(Q[j + 1], k - j); tn = (Q[min(30, j + 1)] - Q[max(0, j - 1)]).normalized()
            x = (XX - tn * XX.dot(tn)).normalized() if b == 'tailB' else (UP * .8 + XX * .6 - tn * (UP * .8 + XX * .6).dot(tn)).normalized(); nr = tn.cross(x); return c + x * a * (w0 + .055 * v) + nr * (.022 * (1 - abs(a)) * (1 if round(v * 7) % 2 else -.4)) * v
        o = keep(sheet(tail, 4, 8, .011, 'team', 'lining', 1.3, 40, ref=tuple(K + V((0, -.2, -.4)))), 2.2); U.chain(o, b, b + '2'); h = hemline(tail, [0, .25, .5, .75, 1], [.93, .90, .93, .90, .93], .013, .010); U.chain(h, b, b + '2')
    # ---------------- the priest: a bent back in a robe
    bn('chest'); prof = [(.440, .045, .120, .105, .125), (.540, .030, .135, .140, .125), (.640, .005, .155, .160, .130), (.740, -.035, .165, .150, .130), (.830, -.080, .150, .120, .120), (.900, -.125, .100, .085, .090)]
    to = T(loft([kr((0, y, z), rx, yf, yb, .004, 12, 0, 2.1) for z, y, rx, yf, yb in prof], smooth=50), 'field', 1.1); U.soft(to, lambda c: (lambda a, b: {'hips': 1 - a, 'chest': a * (1 - b), 'belly': a * b})(sm(.46, .60, c.z), sm(.02, -.10, c.y) * sm(.84, .74, c.z) * .8))
    T(tube([(0, -.10, .86), (0, -.17, .89), tuple(hp(0, .02, -.03))], [.085, .078, .080], 8, 4), 'hide', .7)
    bn('hips'); T(loft([kr((0, .045, z), rx, yf, yb, k, 12) for z, rx, yf, yb, k in ((.448, .128, .128, .130, 0), (.460, .146, .146, .146, .004), (.505, .146, .152, .146, .004), (.515, .130, .134, .130, 0))], smooth=25), 'wood', .9)          # a rope belt
    for i in range(7): a = -1.35 + .45 * i; d = V((S(a), -C(a), 0)); detail(leaf([V((0, .045, .462)) + d * .150 - V((-d.y, d.x, 0)) * .022, V((0, .045, .503)) + d * .154 + V((-d.y, d.x, 0)) * .022], [.004, .004], .5, d, 0, 'ink', 0))
    for x, L in ((-.055, .16), (-.085, .12)): keep(leaf([(x, -.112, .47), (x - .006, -.135, .47 - L * .6), (x - .004, -.150, .47 - L)], [.013, .015, .017], .9, (0, -1, 0), 0, 'wood', .6, 30), 1.2)
    # the robe: short, cut in waves, foam on the hem
    NU = 20
    def robe(u, v):
        a = 2 * pi * u; i = round(u * NU); w = 1 if i % 2 else -1; L = 1 + (.09 if i % 2 else -.07) * (v > .9); t = v * L; r = spline([.142, .188, .232, .285], 13); k = min(11, int(min(t, 1.08) / 1.08 * 12)); q = min(t, 1.08) / 1.08 * 12 - k; rr = mix(r[k], r[k + 1], q) * (1 + .05 * w * t)
        return V((S(a) * rr, .048 + .02 * t - C(a) * rr * (1.12 if C(a) > 0 else 1.04), .490 - .335 * t))
    def RW(c):
        t = sm(.46, .20, c.z); a = math.atan2(c.x, -(c.y - .05)); b = abs(a); f = (1 - sm(.35, 1.3, b)) * t; k = sm(1.8, 2.8, b) * t; s = max(0, t - f - k) * .55; o = {'hips': 1 - f - k - s, 'rF': f, 'rB': k}
        o['thigh_L' if a > 0 else 'thigh_R'] = s; return {q: x for q, x in o.items() if x > .004}
    bn('hips'); rb = keep(sheet(robe, NU, 5, .012, 'team', 'lining', 1.4, 30, True, ref=(0, .05, .35)), 2.2); U.soft(rb, RW); U.soft(hemline(robe, [i / NU for i in range(NU + 1)], [.955 if i % 2 else .885 for i in range(NU + 1)], .013, .010, free=.9), RW)
    # the shawl
    bn('chest'); NM = 18; X_, Z_, Y_ = spline([.085, .165, .235, .262], 13), spline([.950, .900, .800, .670], 13), spline([-.150, -.110, -.070, -.045], 13)
    def shawl(u, v):
        a = 2 * pi * u; i = round(u * NM); L = 1 + (.10 if i % 2 else -.10) * (v > .8); t = min(v * L, 1.1) / 1.1 * 12; k = min(11, int(t)); q = t - k; r, z_, y = (mix(A[k], A[k + 1], q) for A in (X_, Z_, Y_)); c = C(a); return V((S(a) * r, y - c * r * (.92 if c > 0 else .80), z_ - .05 * max(0, c) ** 2 * (1 - v) + .02 * abs(S(a)) * (1 - v) - .06 * max(0, c) * v))
    WM = lambda c: (lambda t: {'chest': 1 - t, 'arm_L' if c.x > 0 else 'arm_R': t})(.55 * sm(.12, .25, abs(c.x)))
    mt = keep(sheet(shawl, NM, 4, .012, 'team', 'lining', 1.3, 34, True, ref=(0, -.05, .7)), 2); mt['freev'] = [f * .5 for f in mt['freev']]; U.soft(mt, WM); U.soft(hemline(shawl, [i / NM for i in range(NM + 1)], [.94 if i % 2 else .86 for i in range(NM + 1)], .012, .010, free=.45), WM)
    # ropes that hold the shell on, crossed over the breast
    for s in (-1, 1): P = [V((s * .16, .06, .930)), V((s * .165, -.09, .945)), V((s * .110, -.225, .840)), V((-s * .02, -.275, .700))]; o = T(tube(P, [.017] * 4, 5, 8, smooth=0), 'wood', .8); U.soft(o, lambda c: (lambda t: {'chest': t, 'shell': 1 - t})(sm(.06, -.06, c.y)))
    # ---------------- the head
    with within(HM): head()
    # ---------------- arms and pipe
    for s, sd in SD:
        sh, el = SH[s], ELB[s]; wr, d = wrist(s); g = GRIP_[s]
        bn('arm' + sd); keep(limb(sh, el, [(-.12, .050), (.08, .072), (.5, .072), (.95, .086), (1.0, .070)], 'field', 9, 1.1, .15, (s, -.3, .3), 40), 1.4); limb(sh, el, [(.90, .088), (.95, .096), (1.02, .094), (1.03, .080)], 'mark', 9, .6, .15, (s, -.3, .3), 0)
        bn('fore' + sd); keep(limb(el, wr, [(-.16, .046), (.05, .055), (.45, .050), (1.0, .034)], 'hide', 8, 1., .2, (s, .2, .5)), 1.4)
        f = (el.lerp(wr, .15) + V((s * .03, .03, .0))); fin([el.lerp(wr, .02), el.lerp(wr, .35), el.lerp(wr, .72)], [el.lerp(wr, -.10) + V((s * .085, .10, -.02)), el.lerp(wr, .22) + V((s * .10, .085, -.05)), el.lerp(wr, .66) + V((s * .05, .05, -.05))], 'flesh', 'bone', (s, 0, .6), .8, .4, .008)
        bn('hand' + sd); fist(grip_frame(g, d, el), s, 'hide', 1.14, .034, 3)
    bn('pipe'); QP = pipe(PIPE, PR); yS = lambda c: (lambda t: {'pipe': 1 - t, 'shell': t})(sm(-.33, -.02, c.y)); U.soft(F.new[-1], yS)
    for i, w in ((9, .050), (13.5, .046), (17, .042), (22, .030)):
        j = int(i); p = QP[j].lerp(QP[j + 1], i - j); M = frame(p, QP[j + 1] - QP[j], (0, -1, .3)); o = T(loft([[M @ q for q in ring((0, 0, z), r, None, 8)] for z, r in ((-.013, w * .70), (-.008, w), (.008, w), (.013, w * .70))], smooth=20), 'metal' if i != 13.5 else 'mark', .6); U.soft(o, yS)
    M = frame(QP[-1], LIPS - QP[-2], (0, 0, 1)); T(loft([[M @ q for q in ring((0, 0, z), r, None, 8)] for z, r in ((-.040, .017), (-.012, .030), (.006, .034), (.012, .020))], smooth=20), 'metal', .7)
    # ---------------- legs
    for s, sd in SD:
        bn('thigh' + sd); limb(HIP[s], KNEE[s], [(-.05, .062), (.4, .060), (1.05, .044)], 'hide', 8, .8, .1)
        bn('shin' + sd); limb(KNEE[s], ANK[s], [(-.08, .040), (.15, .048), (.6, .036), (1.08, .034)], 'hide', 8, .9, .2); limb(KNEE[s], ANK[s], [(.55, .036), (.60, .050), (.86, .048), (.90, .036)], 'mark', 8, .6, .1, smooth=0)
        bn('foot' + sd); webfoot(ANK[s], s * .28, 1.05)
    # ---------------- worn
    U.use('W_0', 'shell'); L_ = [onw(.02 + .03 * (i % 2), o, w) + whorl(.03)[2] * .008 for i, (o, w) in enumerate(((.40, .90), (.80, .62), (1.10, .30), (1.03, -.05), (1.02, -.22)))]; leaf([SM_ @ p for p in L_], [.002, .012, .010, .012, 0], .3, SM_.to_3x3() @ V((-1, 0, .3)), 0, 'ink', 0)
    p = SM_ @ onw(1.55, 1.0, .1); arrow_(p, V((-.2, .9, .4))); U.use('W_0', 'arm_L'); limb(SH[1], ELB[1], [(.30, .074), (.34, .084), (.62, .084), (.66, .074)], 'mark', 9, .6, .15, (1, -.3, .3), 0)
    # ---------------- the elements
    shd = [{'at': SM_ @ onw(t, 1.0, .50), 's': s, 'k': .74, 'bone': 'shell'} for s, t in ((-1, 1.0), (1, .5))]
    WMt = SM_ @ frame(V((-.150, -.02, .215)), (.16, -1, .20), (.2, .3, 1)) @ Matrix.Diagonal((1.7, 1.7, .52, 1))
    U.kit(crest={'at': SM_ @ (whorl(TURNS)[0] - UP * .115) , 'rot': (-.45, 0, 0), 'k': .92, 'bone': 'crown'}, shoulders=shd, weapon={'M': WMt, 'bone': 'shell', 'blade': False},
          sign={'at': (0, 0, .325), 'k': (.34, 1, .34), 'bone': 'rF', 'on': [rb]}, back={'at': (0, .30, 1.02), 'k': .74, 'bone': 'shell'}, feet={'k': .82})
    own_fire(U)
    U.finish()
def jet():
    """The blast, out of the mouth: three great curls and a hard core. The clips let it out."""
    c = MC + MN * .02; X = V((1, 0, 0)); Z = UP
    for a, L, w in ((.5, .55, .085), (2.4, .50, .080), (4.3, .52, .085)): x = X * C(a) + Z * S(a); puff(c + x * .06, (MN + x * .22).normalized(), x, L, w, (x.x, 0, x.z) if abs(x.z) > .3 else (0, 0, 1))
    for a in (0, pi / 2): n = X * C(a) + Z * S(a); leaf([c, c + MN * .22, c + MN * .46, c + MN * .78], [.05, .085, .050, 0], .25, n, 0, 'glow', .6, 0)
def arrow_(p, n):
    """An arrow stuck in it."""
    p, d = V(p), V(n).normalized(); T(tube([p - d * .03, p + d * .24], [.0085, .0085], 5, 2), 'wood', .5)
    for a in (0, 1): leaf([p + d * .14, p + d * .18, p + d * .26], [.004, .028, .020], .12, Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(), 0, 'fur', .5)
def light(t0, t1, w):
    """The boiling shows between two whorls."""
    P = [onw(t0 + (t1 - t0) * i / 8, 1.0, -.80) + whorl(t0 + (t1 - t0) * i / 8)[2] * .012 for i in range(9)]; return keep(leaf(P, [0] + [w] * 7 + [0], .8, whorl((t0 + t1) / 2)[2], 0, 'glow', .5, 40), 2)
def own_fire(U):
    """Its own element: embers in the seam between the whorls, more of them each time it grows, and at last the lip itself burns."""
    with within(SM_):
        U.use('E_Fire_0', 'shell'); light(1.60, 2.0, .013); light(.85, 1.02, .015)
        U.use('E_Fire_1', 'shell'); light(2.05, 2.5, .011); light(2.6, 3.0, .009)
        for t in (.62, 1.15): d = whorl(t)[2]; flame(onw(t, .95, .2), d * .6 + UP, d, .26, .046, V((-d.y, d.x, 0)))
        U.use('E_Fire_2', 'shell'); c = MC + MN * .03
        for a, L in ((1.1, .34), (1.95, .38), (2.8, .26), (.35, .28)): d = V((C(a), 0, S(a))); flame(c + d * RT * 1.40, d * .8 + UP * .6 + MN * .1, V((S(a), 0, 0)) * -1 + UP * .2, L, .062, MN)

if __name__ == '__main__': build()
