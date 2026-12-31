"""Icefin, Ink Legend: a sailfish that learned to run and kill. Bent forward like a sprinter who never stood up: the whole back is one torn sail in the side's colour on pale spines, which folds and snaps up;
the head runs out into a sword of a bill. Two short blades of whale tooth, long webbed feet, a whip of a tail with a sickle at its end, a rope belt with shells, one shoulder in a scallop.
Tidefolk, Frost, Bronze, an assassin. Its own bones: the seven spines of the sail (sl0 to sl6), each turned by itself, the tail, the sash; the clips are in moves/icefin.py (helpers of the Shade Imp's rig).
tooth(), sail_of() and bill() are drawn by functions, so that Icefin Grotto can be hung with the same things."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_tidefolk_ink import *
from race_beastkin_ink import sweep, paint, joints, leg, arrow, flank
SDS = ((-1, '_R'), (1, '_L'))
def put(M, o):
    for q in aslist(o): q.data.transform(M); q.data.update()
    return o

# ------------------------------------------------------------------ the lie of its body
HC = V((0, -.455, 1.500)); K_ = 1.20; HM = at(HC, (.16, 0, 0), K_); hp = lambda *p: HM @ V(p)
SH = {s: V((s * .185, -.175, 1.300)) for s in (-1, 1)}; ELB = {-1: V((-.400, .060, 1.090)), 1: V((.400, .060, 1.110))}; GR = {-1: V((-.330, -.330, .930)), 1: V((.350, -.330, 1.020))}          # shoulders, elbows, fists (the joint of the hand is the middle of the fist)
HIP = {s: V((s * .100, .180, .850)) for s in (-1, 1)}; KNE = {s: V((s * .160, -.085, .560)) for s in (-1, 1)}; HOK = {s: V((s * .165, .185, .270)) for s in (-1, 1)}
# the sail: where each spine stands on the back, which way it points (degrees back from upright), how long it is
SB = [V((0, -.300, 1.450)), V((0, -.215, 1.405)), V((0, -.120, 1.325)), V((0, -.030, 1.225)), V((0, .055, 1.120)), V((0, .140, 1.030)), V((0, .225, .960))]
SA = [-10., 6., 22., 38., 55., 74., 96.]; SL = [.50, .82, .96, .98, .90, .72, .46]
NS = 7; TL = [V((0, .270, .900)), V((0, .50, .80)), V((0, .74, .84)), V((0, .95, 1.02))]       # the tail's joints
def spine_pt(i, t, off=0.):
    """A point of the sail's spine i (0 to 6, or between two), t along it: it bends back toward its end."""
    j = min(NS - 2, int(i)); g = i - j
    def one(j):
        a = math.radians(SA[j]); d = V((0, S(a), C(a))); n = V((0, C(a), -S(a))); return SB[j] - d * .05 + (d * t + n * .16 * t * t) * SL[j]
    return one(j) if g < 1e-6 else one(j).lerp(one(j + 1), g)
def bones(B=None):
    P = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, .175, .900)), 'spine': ('hips', (0, .090, 1.000)), 'chest': ('spine', (0, -.050, 1.155)), 'head': ('chest', (0, -.300, 1.405)), 'jaw': ('head', hp(0, -.030, -.050)), 'bill': ('head', hp(0, -.20, -.03)),
         'sash': ('hips', (0, .055, .880)), 'sash2': ('sash', (0, -.020, .620)), 'tie': ('chest', (.03, .02, 1.36)), 'tie2': ('tie', (.10, .24, 1.33))}
    for s, sd in SDS: P.update({'arm' + sd: ('chest', SH[s]), 'fore' + sd: ('arm' + sd, ELB[s]), 'hand' + sd: ('fore' + sd, GR[s]), 'thigh' + sd: ('hips', HIP[s]), 'shin' + sd: ('thigh' + sd, KNE[s]), 'foot' + sd: ('shin' + sd, HOK[s]), 'gill' + sd: ('head', hp(s * .085, .020, -.01)), 'toe' + sd: ('foot' + sd, (s * .171, .030, .030))})
    for i in range(NS): P[f'sl{i}'] = ('chest' if i < 4 else 'spine' if i == 4 else 'hips', SB[i])
    for i, p in enumerate(TL): P['tail' + (str(i + 1) if i else '')] = ('hips' if i == 0 else 'tail' + (str(i) if i > 1 else ''), p)
    return {k: (p, tuple(h)) for k, (p, h) in P.items()}

# ------------------------------------------------------------------ what it is made of
def tooth(worn=False):
    """A blade cut from a whale's tooth: the grip at the origin along -y, its edge down, the point curling up."""
    B = lambda y, z: V((0, -y, z)); N = (1, 0, 0)
    T(tube([B(-.080, .006), B(0, 0), B(.070, 0)], [.018, .0205, .019], 7, 4), 'leather', .6); T(ball(.029, B(-.105, .010), 1, 6, 4, 0), 'metal', .6)
    leaf([B(.070, -.075), B(.078, -.02), B(.075, .040), B(.040, .082)], [0, .024, .024, 0], .9, N, 7, 'metal', .8, 40)
    if not worn: P, W = [(.085, .002), (.18, -.018), (.29, -.022), (.40, .012), (.495, .095), (.54, .185)], [.036, .056, .062, .054, .034, 0]; keep(leaf([B(*q) for q in P], W, .26, N, 12, 'bone', 1.3, 40, half='own'), 2.4)
    else: keep(leaf([B(*q) for q in [(.085, .002), (.18, -.018), (.235, -.030), (.25, -.010), (.29, -.022), (.38, .004), (.405, .040), (.43, .035), (.47, .080)]], [.036, .056, .060, .040, .061, .054, .034, .040, .008], .26, N, 0, 'bone', 1.3), 2.4)
def bill(L=.52):
    """The sword of the snout, from the face forward (-y), two copper bands on it. Head's space."""
    P = [(0, -.150, -.022), (0, -.26, -.030), (0, -.42, -.036), (0, -.60, -.030), (0, -.72, -.018)]; W = [.050, .035, .024, .0145, .001]
    rs = [[V(p) + V((C(a) * w * (1.25 if abs(C(a)) > .6 else 1), 0, S(a) * w * (.95 if S(a) > 0 else .60))) for a in [2 * pi * j / 6 for j in range(6)]] for p, w in zip(P, W)]; keep(T(loft(rs, smooth=25), 'own', 1.2, back=('ownD', lambda p: p.normal.z < -.55)), 2.6)
    for y, w, h in ((-.285, .036, .014), (-.345, .032, .009)): T(loft([[V((C(a) * w * k * (1.25 if abs(C(a)) > .6 else 1), y + dy, -.031 + S(a) * w * k * .95)) for a in [2 * pi * j / 6 for j in range(6)]] for dy, k in ((h, .8), (h * .6, 1.18), (-h * .6, 1.18), (-h, .8))], smooth=20), 'metal', .7)
def sail_of(pal='team', spine='bone', dark='lining', wear=.62):
    """The sail: one skin between seven spines, cut in between them, darker where it leaves the back, with blots like the fish's own. Returns the skin and at(i, t)."""
    M = 2; NC = (NS - 1) * M; NR = 6; ex = .92          # columns: each spine and the skin half way
    DIP = [.20, .13, .30, .15, .17, .24]                 # how deep the edge is cut between two spines
    def pt(c, r):
        i = c / M; mid = c % M; t = r / NR * (ex - (DIP[c // M] if mid else 0)); p = spine_pt(i, t); p.x = (.050 if (c // M) % 2 else -.050) * S(min(1, t * 1.3) * pi * .75) if mid else 0.; return p
    vs, fs, fr = [], [], []; th = .0065; idx = lambda c, r, s: ((c * (NR + 1)) + r) * 2 + s
    for c in range(NC + 1):
        for r in range(NR + 1): p = pt(c, r); vs += [p + V((th, 0, 0)), p - V((th, 0, 0))]
    from forge import _add
    for c in range(NC):
        for r in range(NR): fs += [(idx(c, r, 0), idx(c + 1, r, 0), idx(c + 1, r + 1, 0), idx(c, r + 1, 0)), (idx(c, r, 1), idx(c, r + 1, 1), idx(c + 1, r + 1, 1), idx(c + 1, r, 1))]
        for r in (0, NR): q = [idx(c, r, 0), idx(c, r, 1), idx(c + 1, r, 1), idx(c + 1, r, 0)]; fs.append(q if r == 0 else q[::-1])
    for c in (0, NC):
        for r in range(NR): q = [idx(c, r, 0), idx(c, r + 1, 0), idx(c, r + 1, 1), idx(c, r, 1)]; fs.append(q if c == 0 else q[::-1])
    o = _add(vs, fs, 26); from mathutils.kdtree import KDTree; kd = KDTree(len(vs)); [kd.insert(p, k) for k, p in enumerate(vs)]; kd.balance()
    o['freev'] = [((kd.find(v.co)[1] // 2) % (NR + 1)) / NR * wear for v in o.data.vertices]; T(o, pal, 1.5); keep(o, 2.6)
    uv = o.data.uv_layers['UV'].data
    for p in o.data.polygons:
        r = sum((kd.find(o.data.vertices[k].co)[1] // 2) % (NR + 1) for k in p.vertices) / len(p.vertices)
        if r < 1.01:
            for l in p.loop_indices: uv[l].uv = ((PAL[dark] + .5) / NPAL, uv[l].uv[1])
    for i in range(NS): P = [spine_pt(i, t) for t in (0, .30, .62, .88, 1.03)]; w = .0165 if 0 < i < 6 else .0145; keep(leaf(P, [w, w * 1.0, w * .85, w * .60, 0], 1.0, (1, 0, 0), 0, spine, .8, 30), 2.4)
    return o
def sail_w(co):
    """Whose spine a point of the sail follows: by its place in the fan."""
    best = (9., 0.)
    for k in range(0, (NS - 1) * 4 + 1):
        i = k / 4
        for t in (0, .15, .3, .45, .6, .75, .9, 1.03):
            p = spine_pt(i, t); d = math.hypot(p.y - co.y, p.z - co.z)
            if d < best[0]: best = (d, i)
    i = best[1]; j = min(NS - 2, int(i)); g = i - j; return {f'sl{j}': 1 - g, f'sl{j + 1}': g} if g > .01 else {f'sl{j}': 1.}

def head_(bn):
    """Skull's middle at the origin, looking down -y: a wedge that runs into the bill, a wide black mouth with needles, an eye like a coal under a hard brow."""
    bn('head'); hd = keep(sweep([(0, .150, .005, .070, .070, .085), (0, .060, .022, .102, .088, .105), (0, -.030, .018, .104, .078, .070, .008), (0, -.110, -.004, .078, .052, .036, .006), (0, -.175, -.020, .050, .032, .018, .004)], 'hide', 1.3, 12, 2.3, 34), 1.8)
    paint(hd, lambda c, n: 'skinD' if c.z < -.030 and n.z < .1 else None); on = flank(hd, 1, 0); on2 = flank(hd, -1, 0); bill()
    leaf([(0, .115, .092), (0, .0, .112), (0, -.09, .066), (0, -.19, .012), (0, -.27, -.004)], [.018, .030, .030, .020, 0], .5, (0, -.35, 1), 0, 'ownD', .7, 40)          # a ridge from the crown down the bill
    for s in (-1, 1):
        q = lambda y, z, o=.003: (on if s > 0 else on2)(y, z) + V((s * o, 0, 0)); n = V((s, -.35, .12))
        leaf([q(-.128, .002), q(-.085, .022, .004), q(-.040, .040, .004), q(.012, .056)], [.004, .031, .034, .002], .25, n, 7, 'ink', 0)                 # the eye's socket, drawn back to the temple
        leaf([q(-.108, .006, .010), q(-.072, .020, .014), q(-.034, .034, .010)], [.003, .0235, .003], .30, n, 6, 'glow', 0); F.new[-1]['free'] = 1.; leaf([q(-.070, .040, .020), q(-.073, .020, .023), q(-.076, .000, .019)], [.001, .0050, .001], .4, n, 0, 'ink', 0)
        keep(leaf([q(-.150, .016, .006), q(-.092, .046, .020), q(-.030, .072, .022), q(.052, .094, .006)], [.006, .017, .018, .001], .65, n, 7, 'ownD', .8, 40), 1.6)      # the brow
        leaf([q(-.190, -.036, .004), q(-.110, -.043, .006), q(-.030, -.040, .005), q(.045, -.006, .003)], [.004, .011, .013, .001], .35, (s, -.2, -.3), 7, 'ink', 0)                     # the mouth, turned up at its corner
        for y in (-.165, -.130, -.095, -.060): detail(leaf([q(y, -.036, .004), q(y - .006, -.064, .002)], [.0085, 0], .8, (s, 0, 0), 0, 'own', .3))
        for j, y in enumerate((.052, .080, .106)): leaf([q(y, .035 - .012 * j, .004), q(y + .018, -.010, .006), q(y + .008, -.062 + .006 * j, .004)], [.002, .0085, .001], .4, (s, 0, 0), 5, 'ink', 0)             # gills
        leaf([q(.036, .028, .003), q(.050, -.016, .004), q(.036, -.070, .003)], [.001, .007, .001], .4, (s, 0, 0), 5, 'flesh', 0)
        bn('gill' + ('_R' if s < 0 else '_L')); A = [V((s * .092, .040, .050)), V((s * .098, .050, .012)), V((s * .094, .045, -.032))]; fin(A, [V((s * .165, .205, .125)), V((s * .205, .205, .010)), V((s * .165, .165, -.095))], 'leaf', 'own', (s * .55, -1, .1), .9, .30, .0105, .006); bn('head')
    bn('jaw'); jw = sweep([(0, .035, -.062, .080, .025, .034), (0, -.060, -.068, .066, .016, .034), (0, -.150, -.062, .036, .010, .022), (0, -.235, -.050, .010, .005, .008)], 'skinD', .9, 8, 2.1, 30); paint(jw, lambda c, n: 'ink' if n.z > .5 else None); keep(jw, 1.5)
    for s in (-1, 1):
        for y, x in ((-.10, .050), (-.155, .034), (-.20, .020)): detail(leaf([(s * x, y, -.056), (s * x * .95, y - .004, -.026)], [.0075, 0], .8, (s, 0, 0), 0, 'own', .3))
    bn('head'); return hd

def build():
    U = InkUnit('icefin', bones, old='shade_imp', tier=0); U.element = 'Frost'; tide_palette(U, bone=('#efe3d2', '#b79a90', '#4d3440')); H = U.H; bn = lambda b: U.use('base', b)

    # ---------------- the body: a keeled trunk, bent forward, narrow at the loins, pale beneath
    bn('chest'); tr = keep(sweep([(0, .285, .850, .060, .060, .060), (0, .220, .895, .118, .090, .100), (0, .110, .985, .098, .080, .092), (0, .010, 1.090, .122, .092, .115, .006), (0, -.090, 1.200, .162, .115, .150, .010), (0, -.185, 1.300, .170, .110, .150, .010), (0, -.265, 1.380, .118, .092, .120), (0, -.345, 1.440, .088, .082, .100), (0, -.400, 1.475, .080, .075, .090)], 'hide', 1.4, 12, 2.2, 40), 1.5)
    dn = V((0, -.62, -.70)).normalized(); paint(tr, lambda c, n: 'skinD' if n.dot(dn) > .50 else None)
    def TW(c):
        t = (c - V((0, .175, .900))).dot(V((0, -.70, .714))); a, b, d = sm(.04, .17, t), sm(.22, .38, t), sm(.60, .74, t); return {k: v for k, v in {'hips': 1 - a, 'spine': a * (1 - b), 'chest': a * b * (1 - d), 'head': a * b * d}.items() if v > .001}
    U.soft(tr, TW); fl = {s: flank(tr, s, .004) for s in (-1, 1)}
    for s in (-1, 1):
        for y, z, L in ((-.150, 1.225, .13), (-.085, 1.155, .125), (-.020, 1.085, .10)): U.soft(leaf([fl[s](y + .055, z + .055), fl[s](y, z), fl[s](y - L * .55, z - L * .55)], [.002, .011, .001], .4, (s, -.3, -.2), 5, 'ink', 0), TW)            # ribs, in three pen strokes
    for x, z, r in ((.055, 1.17, .015), (.080, 1.215, .011), (-.07, 1.12, .013)): p = V((x, -.30, z)); on = on_parts([tr]); p.y = on(x, z) + .012; U.soft(barnacle(p, (x * 3, -1, -.5), r), TW)

    # ---------------- the sail
    bn('sl3'); sl = sail_of(); n0 = len(F.new) - NS - 1
    for o in F.new[n0:]: F.wts[o.name] = sail_w
    for i in range(NS): F.wts.pop(F.new[n0 + 1 + i].name); F.new[n0 + 1 + i]['bone'] = f'sl{i}'
    for i, t, L in ((1.5, .42, .085), (2.45, .52, .11), (3.4, .40, .095), (4.45, .50, .085), (2.6, .28, .06)):
        a, b = spine_pt(i, t - L), spine_pt(i, t + L)
        for s in (-1, 1): o = leaf([a + V((s * .050, 0, 0)), a.lerp(b, .5) + V((s * .056, 0, 0)), b + V((s * .052, 0, 0))], [.001, L * .36, .001], .10, (s, 0, 0), 5, 'lining', 0); o['freev'] = [.3] * len(o.data.vertices); F.wts[o.name] = sail_w

    # ---------------- the head
    with within(HM): head_(bn)
    # ---------------- the cloth: a wrap round the neck with one long end, a rope belt over a sash that falls between the knees in two points
    bn('chest')
    def wrap(u, v): a = 2 * pi * u; M_ = frame(V((0, -.255, 1.360)), (0, -.62, .78), (0, -.78, -.62)); r = mix(.118, .200, v ** .8); z = .070 - (.120 + .115 * max(0, C(a)) ** 2) * v - .060 * (1 - tri(u * 7)) * (v > .9) + .03 * abs(S(a)) * (1 - v); return M_ @ V((S(a) * r * 1.10, -C(a) * r * (1.0 if C(a) > 0 else .80), z))
    wr = keep(sheet(wrap, 14, 4, .012, 'team', 'lining', 1.3, 40, True, ref=(0, -.255, 1.36)), 2); wr['freev'] = [f * .5 for f in wr['freev']]
    U.soft(wr, lambda c: (lambda q: {'chest': 1 - q, ('arm_L' if c.x > 0 else 'arm_R'): q})(.35 * sm(.14, .21, abs(c.x))))
    bn('tie'); tw = lambda c: (lambda t: {'chest': 1 - sm(.0, .06, c.y), 'tie': sm(.0, .06, c.y) * (1 - t), 'tie2': t})(sm(.17, .33, c.y))
    for dx, L, dz in ((.0, 1., 0), (.05, .74, -.05)): U.soft(leaf([(.115 + dx * .3, -.10, 1.405), (.165 + dx, .06, 1.425 + dz * .5), (.215 + dx, .06 + .22 * L, 1.385 + dz), (.235 + dx, .06 + .42 * L, 1.42 + dz), (.29 + dx, .06 + .62 * L, 1.36 + dz)], [.030, .046, .055, .048, 0], .16, (1, .15, .55), 9, 'team', 1., 50, sway=.6), tw)
    bn('hips')
    MB = frame(V((0, .125, .945)), (0, -.42, .90), (0, -.90, -.42))
    def belt(a, r, z): return MB @ V((S(a) * .120 * r, -C(a) * .118 * r, z))
    for z, w, pal, r in ((-.030, .040, 'field', 1.03), (.030, .015, 'wood', 1.05), (-.075, .013, 'wood', 1.08)): T(loft([[belt(a, r, z - w), belt(a, r * 1.10, z - w * .5), belt(a, r * 1.10, z + w * .5), belt(a, r, z + w), belt(a, r * .9, z)] for a in [2 * pi * i / 12 for i in range(12)]], closed=True, smooth=30), pal, .8)
    q = belt(.0, 1.12, -.02); scallop(frame(q + V((0, -.012, .052)), (0, .02, -1), (0, 1, .02)), .125, 3, 2.3, -.12, .035, 'own', 'ink', 'metal', 2, r0=.14, ink=.9, rimw=.009)
    bn('sash'); SP = spline([V((0, .010, .900)), V((0, -.075, .770)), V((0, -.080, .600)), V((0, -.055, .400))], 41)
    def sash(u, v):
        a = u * 2 - 1; i = round(u * 8); L = [.80, 1.0, .78, .62, .50, .60, .72, .90, .70][i]; k = min(39.999, v * L * 40); j = int(k); c = SP[j].lerp(SP[j + 1], k - j); t = k / 40; w = .100 + .095 * t; return c + V((a * w + .02 * t * a, .050 * a * a * (1 - .4 * t) + .016 * (1 if i % 2 else -1) * t, 0))
    sa = keep(sheet(sash, 8, 5, .012, 'team', 'lining', 1.4, 45, ref=(0, .4, .7)), 2.2); SW = lambda c: (lambda a, b: {'hips': 1 - a, 'sash': a * (1 - b), 'sash2': a * b})(sm(.92, .84, c.z), sm(.74, .54, c.z)); U.soft(sa, SW)

    bn('hips')
    for s, sd in SDS:          # two torn flaps over the haunches
        for a, L, w in ((1.30, .30, .080), (2.15, .24, .070)):
            d = V((s * S(a), -C(a), 0)); b = belt(s * a, 1.08, -.02); o = keep(leaf([b, b + d * .060 - UP * L * .45, b + d * .085 - UP * L * .80 + V((0, .02, 0)), b + d * .110 - UP * L * 1.15 + V((0, .05, 0))], [w * .8, w, w * .7, 0], .16, d, 0, 'team', 1., 40, sway=.6), 1.6); U.soft(o, lambda c, sd=sd: (lambda t: {'hips': 1 - t, 'thigh' + sd: t})(.8 * sm(.88, .66, c.z)))
    # ---------------- arms: thin, long, a fin along each forearm; a scallop on the left shoulder only
    for s, sd in SDS:
        sh, el, g = SH[s], ELB[s], GR[s]; f = (g - el).normalized(); wr_ = g - f * .070
        bn('arm' + sd); keep(limb(sh - (el - sh) * .10, el, [(0, .050), (.16, .072), (.45, .055), (.80, .044), (1.04, .042)], 'hide', 8, 1.1, .2, (s, .1, .5), 38), 1.5)
        bn('fore' + sd); keep(limb(el - f * .02, wr_, [(0, .040), (.12, .050), (.34, .052), (.75, .038), (1.04, .033)], 'hide', 8, 1.1, .2, (s, .1, .5), 38), 1.5); limb(el.lerp(wr_, .72), wr_, [(0, .036), (.10, .046), (.90, .042), (1., .034)], 'wood', 8, .7, .1, (s, 0, .4), 0)
        o_ = V((s * .85, .55, .35)).normalized(); A = [el.lerp(wr_, t) + o_ * .036 for t in (.0, .32, .64)]; fin(A, [el + V((s * .150, .300, .165)), el.lerp(wr_, .32) + V((s * .200, .220, .145)), el.lerp(wr_, .64) + V((s * .150, .100, .090))], 'field', 'bone', V((s * .3, -.55, .9)), 1.1, .30, .0125, .007)
        bn('hand' + sd); GM = grip_frame(g, (0, -1, .10), el); fist(GM, s, 'hide', 1.12, .028, 3)
        for z in (-.034, .0, .034): a = -4.0 * s; detail(put(GM, leaf([(C(a) * .030, S(a) * .030, z), (C(a) * .052 + .01, S(a) * .050, z), (C(a) * .036 + .062, S(a) * .028, z)], [.010, .010, 0], .9, (0, 0, 1), 0, 'bone', .4)))
        BM_ = Matrix.Translation(g) @ Euler((0, -s * .50, 0)).to_matrix().to_4x4()
        with within(BM_): tooth_grip = tooth()
        F.new[-1]['bone'] = 'hand' + sd; b_ = F.new[-1]; F.groups['base'].remove(b_); F.groups.setdefault('blade_good', []).append(b_)
        U.use('blade_worn', 'hand' + sd); n1 = len(F.new)
        with within(BM_): tooth(True)
        for o in F.new[n1:-1]: F.groups['blade_worn'].remove(o)
        del F.new[n1:-1]
    bn('arm_L'); scallop(frame(SH[1] + V((-.060, -.020, .105)), (.86, -.10, -.50), (-.46, .52, -.74)), .285, 4, 2.7, .26, .032, 'own', 'ink', 'metal', 3, r0=.18, rimw=.012, ink=1.2)
    bn('chest'); st = [(-.105, -.245, 1.395), (-.075, -.325, 1.265), (.015, -.300, 1.135), (.105, -.170, 1.060), (.128, .030, 1.055)]; ro = keep(T(tube(st, [.0150] * 5, 5, 9), 'wood', .7), 1.4); U.soft(ro, TW)        # a rope across the breast, a black pearl on it
    pearl((.020, -.335, 1.150), .040, 3, (.1, -1, -.1), base=(0, .2, 1), n=8, claw=1.1)

    # ---------------- legs: haunch, hock, a long webbed foot
    for s, sd in SDS:
        h, k, a = HIP[s], KNE[s], HOK[s]
        lg = keep(leg(U, ('thigh' + sd, 'shin' + sd, 'foot' + sd), [(s * .080, .200, .915, .058, .075, .085), (s * .115, .140, .815, .086, .112, .112, .010), (s * .142, .040, .690, .074, .094, .088, .014), (s * .160, -.070, .572, .052, .056, .058, .016), (s * .162, -.030, .480, .050, .046, .066, .010), (s * .164, .090, .360, .037, .035, .046, .008), (s * .165, .180, .275, .034, .034, .044), (s * .167, .130, .170, .032, .034, .036), (s * .170, .055, .070, .036, .042, .036), (s * .171, .030, .012, .040, .050, .030)], 'hide', .05, 9, 1.3, 38), 1.7)
        fk = flank(lg, s, .004); LW = F.wts[lg.name]
        for y, z, L in ((.140, .820, .10), (.075, .745, .11), (.010, .670, .10)): o = leaf([fk(y + .035, z + L * .5), fk(y, z), fk(y - .055, z - L * .30)], [.001, .016, .001], .22, (s, 0, 0), 5, 'ownD', 0); F.wts[o.name] = LW           # bars on the haunch, as the fish has them
        bn('shin' + sd); A = [k.lerp(a, t) + V((0, .050 - .02 * t, .02)) for t in (.28, .62, .92)]; fin(A, [A[0] + V((s * .03, .185, .125)), A[1] + V((s * .03, .165, .060)), A[2] + V((s * .015, .100, .0))], 'field', 'bone', (1, 0, 0), .9, .32, .011, .006)
        bn('foot' + sd); limb(a + V((0, -.02, -.05)), a + V((0, -.060, -.105)), [(0, .036), (.1, .046), (.9, .045), (1, .036)], 'metal', 8, .7, .1, (0, -1, .4), 0); bn('toe' + sd)
        yw = s * .16; X, D = V((C(yw), S(yw), 0)), V((S(yw), -C(yw), 0)); b = V((s * .171, .030, .030)); tips = []
        for j, (sp, L) in enumerate(((-.42, .30), (-.10, .37), (.18, .36), (.50, .27))):
            d = (D * C(sp) + X * s * S(sp)); t_ = b + d * L; t_.z = .012; tips.append(t_); keep(leaf([b - d * .02 + X * s * (j - 1.5) * .018, b + d * L * .45 + UP * .030, b + d * L * .85 + UP * .004, t_], [.021, .019, .015, 0], .9, UP, 0, 'hide', .8, 40), 1.8)
        for j in range(3): m = (tips[j] + tips[j + 1]) / 2; keep(T(loft([[p + UP * h_ for p in (b + D * .06, b.lerp(tips[j], .86), b.lerp(m, .62), b.lerp(tips[j + 1], .86))] for h_ in (.004, -.006)], smooth=0), 'skinD', .6), 1.5)
        leaf([b + V((0, .01, .0)), b - D * .085 + UP * .010, b - D * .14 + UP * .0], [.024, .018, 0], .8, UP, 0, 'hide', .7)

    # ---------------- the tail: a whip with a sickle at its end
    CH = ('tail', 'tail2', 'tail3', 'tail4'); TP = [V((0, .20, .93))] + TL + [V((0, 1.04, 1.16))]; C_ = spline(TP, 15); bn('tail')
    tl = keep(sweep([(p.x, p.y, p.z, *(mix(.066, .013, (i / 14) ** .75),) * 3) for i, p in enumerate(C_)], 'hide', 1.3, 7, 2.1, 40), 1.9); U.chain(tl, *CH)
    for i in (3, 5, 7, 9): p = C_[i]; d = (C_[i + 1] - p).normalized(); u_ = V((0, -d.z, d.y)); r = mix(.066, .013, (i / 14) ** .75); U.chain(leaf([p + u_ * r * .6, p + u_ * (r + .045) + d * .02, p + u_ * (r + .070) + d * .075], [.030, .022, 0], .5, XX, 0, 'own', .7), *CH)
    bn('tail4'); e = V((0, 1.02, 1.12)); keep(leaf([e + V((0, -.03, -.05)), e + V((0, .030, .10)), e + V((0, .045, .24)), e + V((0, .16, .40))], [.030, .060, .046, 0], .16, XX, 8, 'field', 1.2, 40), 2.4); keep(leaf([e + V((0, -.02, .02)), e + V((0, .10, -.03)), e + V((0, .22, -.075)), e + V((0, .40, -.030))], [.030, .054, .042, 0], .16, XX, 8, 'field', 1.2, 40), 2.4)
    leaf([e + V((0, -.09, -.12)), e, e + V((0, .055, .055))], [.012, .022, 0], 1.1, XX, 0, 'own', .8)

    # ---------------- worn: an arrow through the sail, a dressed thigh, a crack in the shell
    U.use('W_0', 'sl2'); arrow(spine_pt(2.0, .55) + V((.02, 0, 0)), (.75, .5, .4), .9); arrow(spine_pt(2.0, .55) - V((.02, 0, 0)), (-.9, -.2, -.2), .3)
    U.use('W_0', 'thigh_R'); limb(HIP[-1], KNE[-1], [(.34, .098), (.38, .110), (.76, .098), (.80, .085)], 'mark', 9, .7, .12, (0, -1, .2), 0)

    # ---------------- the elements. Its own: rime on the spines of the sail, on the bill and the sickle
    bl = [{'M': Matrix.Translation(GR[s]) @ Euler((0, -s * .50, 0)).to_matrix().to_4x4() @ frame((0, -.05, 0), (0, -1, .10), (1, 0, 0)) @ Matrix.Diagonal((1.25, 1.2, .44, 1)), 'bone': 'hand' + sd} for s, sd in SDS]
    sg = [{'M': frame(spine_pt(2.75, .62) + V((s * .05, 0, 0)), (0, .20, 1), (s, 0, 0)) @ Matrix.Diagonal((.72, 1, .72, 1)), 'bone': 'sl3', 'on': [sl]} for s in (-1, 1)]
    U.kit(crest={'at': hp(0, .050, .000), 'k': (1.0, 1.0, .92)}, shoulders=[{'at': SH[s] + V((s * .035, .01, .075)), 's': s, 'k': .72, 'bone': 'arm' + sd, 'first': s < 0} for s, sd in SDS], weapon=bl, sign=sg, back={'at': (0, -.02, 1.25), 'k': .62, 'rot': (.5, 0, 0)}, feet={'k': .95})
    def on_sail(i, t, L, w, k=0.):
        U.use(None, f'sl{int(i)}'); p = spine_pt(i, t); d = (spine_pt(i, t) - spine_pt(i, t - .12)).normalized(); shard(p - d * .05, d + V((0, k, 0)), L, w, XX, ink=.8)
    U.use('E_Frost_0'); [on_sail(i, .96, L, w) for i, L, w in ((1, .19, .027), (2, .22, .030), (3, .20, .028), (4, .16, .025))]
    U.use('E_Frost_1', 'tail4'); shard(e + V((0, .12, .33)), (0, .5, 1), .20, .028, XX); shard(e + V((0, .33, -.05)), (0, 1, .1), .20, .028, XX)
    U.use('E_Frost_1'); [on_sail(i, .74, L, w, k) for i, L, w, k in ((1, .24, .030, -.35), (2, .30, .036, -.25), (3, .30, .036, .20), (4, .26, .032, .25), (5, .24, .030, .3))]
    U.use('E_Frost_2'); [on_sail(i, .97, L, w) for i, L, w in ((0, .30, .040), (1, .44, .050), (2, .52, .056), (3, .50, .054), (4, .42, .048), (5, .34, .042), (6, .26, .034))]
    U.finish(light=4300)
    return U

if __name__ == '__main__': build()
