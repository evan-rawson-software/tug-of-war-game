"""The Blank, Ink Legend: a soldier straight out of the mould, before anyone decided what he should be. A broad cream wedge of a body, smooth all over, with an empty keyhole
where a face would go and another in his back where nobody has put a key yet; the ragged seam of the mould runs down his middle, the stubs of the casting pins still stand on his crown
and shoulders, their cut ends hot, and his hands are two mitts nobody has cut into fingers. The team's paint is the only thing that was ever done to him. Silver.
His own clips, on the Cobblekin's rig: a drilled march, both mitts brought down like a hammer (frame 10), a clash of the mitts (frame 11), and he topples like a statue."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_automata_ink import *
P0 = {'body': (0, 0, .84), 'chest': (0, 0, 1.00), 'head': (0, -.05, 1.52), 'key': (0, .20, 1.26), 'tab': (0, -.20, .92), 'sash': (0, .24, 1.40)}
for s, sd in ((-1, '_R'), (1, '_L')):
    P0.update({'arm' + sd: (s * .42, .0, 1.42), 'fore' + sd: (s * .555, .03, 1.12), 'hand' + sd: (s * .575, -.09, .84), 'leg' + sd: (s * .17, 0, .80), 'shin' + sd: (s * .205, -.02, .46), 'foot' + sd: (s * .215, .02, .11)})
U = InkUnit('blank', P0, old='cobblekin', tier=1); U.element = 'Storm'
U.palette(own=('#5a5b78', '#33324a', '#15131f'), iron=('#62667e', '#393a50', '#17151f'))
H = {k: V(v) for k, v in U.H.items()}

# ------------------------------------------------------------------ what every casting has: pins cut short, a ragged seam, a keyhole
def pin(p, d, L, r, pal='metal', ink=1., slant=.5, n=6):
    """A casting pin snapped off: a wide root, a notch, a stub, a slanting cut that is still hot."""
    p, d = V(p), V(d).normalized(); M = frame(p, d, (0, -1, 0)); rows = [(-.03, 1.75), (.10 * L, 1.35), (.30 * L, .80), (.42 * L, .78), (.60 * L, 1.10), (L, .96)]; c = lambda x, y, z, k: M @ V((x, y, z + (slant * x * k)))
    q = lambda k: [(S(2 * pi * i / n) * r * k, -C(2 * pi * i / n) * r * k) for i in range(n)]
    o = T(loft([[c(x, y, z, 1. if j == len(rows) - 1 else 0.) for x, y in q(k)] for j, (z, k) in enumerate(rows)], smooth=0), pal, ink)
    T(loft([[c(x, y, L + z, 1.) for x, y in q(k)] for z, k in ((-.004, .74), (.010, .70), (.014, .02))], smooth=0), 'glow', 0); F.new[-1]['free'] = 1.; return keep(o, 1.5)
def seam(P, N, teeth, w=.012, h=.016, pal='metal'):
    """The mould's seam: a black groove, a thin raised line in it, and here and there a tooth of metal that ran out between the halves."""
    P = [V(p) for p in P]; N = [V(n).normalized() for n in N]; rail(P, N, w * 2.0, h * .42, 'ink', 0); rail([p + n * .003 for p, n in zip(P, N)], N, w, h, pal, .4, taper=False)
    for i, L in teeth: a, b = P[i], P[min(i + 1, len(P) - 1)]; t = (b - a).normalized(); c = a.lerp(b, .5); leaf([c, c + N[i] * L * .55 + t * L * .1, c + N[i] * L], [L * .50, L * .30, 0], .25, t.cross(N[i]), 0, pal, .5)
def keyhole(M, k, back=.06, trim='metal'):
    """An empty lock in the plane of M (x across, z up, -y out): a plate with a keyhole cut in it, black, and light behind. k: half its height."""
    from mathutils.geometry import tessellate_polygon
    def shape(g):
        r = .43 * k + g; c = .46 * k; w0, w1 = .15 * k + g * .9, .40 * k + g; e = math.asin(min(.95, w0 / r)); pts = [(S(a) * r, c + C(a) * r) for a in [mix(-pi + e, pi - e, i / 9) for i in range(10)]]; return pts + [(w1, -1.0 * k - g), (-w1, -1.0 * k - g)]
    def slab_(P, y0, y1, pal, ink=0., free=0., y2=0.):
        n = len(P); vs = [M @ V((x, y0, z)) for x, z in P] + [M @ V((x, y1, z)) for x, z in P]; fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(f) for f in tessellate_polygon([[V((x, 0, z)) for x, z in P]])]
        o = forge._add(vs, fs, 0, free); return T(o, pal, ink)
    if trim: keep(slab_(shape(.36 * k), -.010, back, trim, .8), 1.5)
    keep(slab_(shape(.13 * k if trim else .20 * k), -.018, back, 'ink', 0. if trim else .8), 2); keep(slab_(shape(0), -.024, back, 'glow', 0., 1.), 3)

# ------------------------------------------------------------------ the trunk: one wedge, wide at the top, black at the waist
U.use('base', 'chest')
B = Hull([(.965, .135, .115, .12, 0, 0), (1.02, .175, .150, .15, .01, 0), (1.14, .235, .190, .175, .03, 0), (1.30, .315, .225, .205, .045, 0), (1.41, .335, .215, .205, .035, 0), (1.48, .27, .165, .17, .015, .005), (1.525, .15, .11, .12, 0, .01)], p=2.5, n=18, soft=.22)
tk = B.body('plate', 1.4)
T(loft([kr((0, 0, z), r, r * .88, r * .9, 0, 10) for z, r in ((.80, .13), (.90, .115), (1.00, .15))]), 'ink', .6)
for s in (-1, 1):       # two big painted plates in front and two behind, the seam left bare between them
    zt = lambda q, s=s: 1.468 - .030 * ((q * s + 1) / 2) ** 2; zb = lambda q, s=s: 1.045 + .175 * ((q * s + 1) / 2) ** 1.5
    keep(B.plate(s * .115, s * 1.42, zt, zb, .012, ENAMEL, 'ink', 1.2, 5, 3, .02, .006), 1.4)
    zt2 = lambda q, s=s: 1.468 - .02 * ((q * s + 1) / 2); keep(B.plate(s * (pi - .115), s * 1.72, zt2, zb, .012, ENAMEL, 'ink', 1.1, 5, 3, .02, .006), 1.4)
    B.edge(s * .115, s * 1.42, zb, .030, .017, .020, 'metal', .7, 6)
zs = (1.50, 1.44, 1.36, 1.27, 1.18, 1.09, 1.00); seam([B.at(0, z, .006) for z in zs], [B.nrm(0, z) for z in zs], [(1, .050), (4, .034)])
zs = (1.50, 1.44, 1.38); seam([B.at(pi, z, .006) for z in zs], [B.nrm(pi, z) for z in zs], []); zs = (1.12, 1.05, .99); seam([B.at(pi, z, .006) for z in zs], [B.nrm(pi, z) for z in zs], [(0, .040)])
keyhole(frame(B.at(pi, 1.245, .022), (0, .06, 1), (0, 1, 0)), .085, .06)

# ------------------------------------------------------------------ the head: a smooth thorn-chinned egg sunk between the shoulders
U.use('base', 'head')
T(loft([kr((0, -.01, z), r, r * .95, r, 0, 10) for z, r in ((1.44, .13), (1.53, .115), (1.60, .10))]), 'ink', .5)
HD = Hull([(1.500, .045, .05, .045, .02, -.075), (1.545, .118, .112, .095, .03, -.050), (1.62, .168, .158, .150, .030, -.030), (1.70, .172, .155, .168, .022, -.018), (1.79, .150, .130, .155, .014, -.005), (1.88, .108, .094, .118, .008, .008), (1.955, .068, .062, .074, .004, .018), (2.00, .046, .046, .050, 0, .022)], p=2.5, n=14, soft=.25)
hd = HD.body('plate', 1.5, smooth=28)
FM = frame((0, -.184, 1.690), (0, .06, 1), (0, -1, .05)); keyhole(FM, .125, .10, None)
zs = (1.985, 1.925, 1.865); seam([HD.at(0, z, .004) for z in zs], [HD.nrm(0, z) for z in zs], []); zs = (1.555, 1.53, 1.505); seam([HD.at(0, z, .004) for z in zs], [HD.nrm(0, z) for z in zs], [])
zs = (1.98, 1.92, 1.84, 1.75, 1.66, 1.58); seam([HD.at(pi, z, .004) for z in zs], [HD.nrm(pi, z) for z in zs], [(1, .075), (2, .055), (3, .070)])
for s in (-1, 1):       # the line where the halves of the core met
    P = [(s * 1.62, 1.715), (s * 1.15, 1.665), (s * .66, 1.555)]; detail(rail([HD.at(a, z, .002) for a, z in P], [HD.nrm(a, z) for a, z in P], .008, .004, 'ink', 0, taper=True))
pin((0, .022, 2.000), (.10, .12, 1), .150, .046, slant=.7)

# ------------------------------------------------------------------ the runner: a piece of the frame he was cast on, still fast to his back
U.use('base', 'chest')
def bar(P, r, cuts=(True, True)):
    P = [V(p) for p in P]; o = keep(T(tube(P, [r] * len(P), 5, 2 * len(P) - 1 if len(P) > 2 else 2, smooth=0), 'metal', 1.1), 1.6)
    for on, p, q in ((cuts[0], P[0], P[1]), (cuts[1], P[-1], P[-2])):
        if on: d = (p - q).normalized(); M = frame(p, d, (0, -1, 0)); T(loft([[M @ V((x, y, z + x * .8 * j)) for x, y, _ in ring((0, 0, 0), r * k, r * k, 5)] for j, (z, k) in enumerate(((-.03, 1.25), (.035, 1.15)))], smooth=0), 'metal', .8); T(loft([[M @ V((x, y, z + x * .8)) for x, y, _ in ring((0, 0, 0), r * k, r * k, 5)] for z, k in ((.034, .85), (.046, .80))], smooth=0), 'glow', 0); F.new[-1]['free'] = 1.
YB, ZB = .30, 1.66
bar([(-.40, YB, ZB - .02), (.36, YB, ZB)], .036, (True, False)); bar([(.36, YB, ZB - .03), (.36, YB + .02, 2.02)], .036, (False, True)); T(ball(.052, (.36, YB, ZB), 1, 6, 4, 0), 'metal', .8)
for x in (-.22, .24): p = V((x, .150, 1.43)); q = V((x, YB, ZB - .02)); limb(p, q, [(-.05, .058), (.22, .040), (.55, .026), (.66, .026), (.86, .040), (1.0, .046)], 'metal', 5, .9, 0, smooth=0)

# ------------------------------------------------------------------ arms: a painted wedge on the shoulder with its pin, a black elbow, a heavy forearm, a mitt
def shoulder_(A, s):
    """One block, broad and plain: a ridge that climbs outward and is cut off in a slant."""
    X = V((s, 0, 0)); sec = [(-.14, .040, .105, .015, .02), (-.02, .125, .175, .085, -.050), (.12, .150, .190, .105, -.115), (.215, .110, .150, .060, -.150), (.262, .045, .070, -.030, -.130)]; rs = []
    for x, top, dp, sh, lo in sec: c = A + X * x; rs.append([c + V((0, y, z)) for y, z in ((0, top), (-dp * .62, sh + .006), (-dp, (sh + lo) * .5), (-dp * .86, lo), (0, lo + .02), (dp * .86, lo), (dp, (sh + lo) * .5), (dp * .62, sh + .006))])
    o = keep(T(loft(rs, smooth=20), ENAMEL, 1.5), 1.5); lo = [r[3] for r in rs[1:]] + [r[5] for r in rs[1:]][::-1]; c = A + X * .1
    rail([p + UP * .006 for p in lo], [V((p.x - c.x, p.y - c.y, 0)).normalized() for p in lo], .017, .018, 'metal', .7); return o
SH = {}
for s, sd in ((-1, '_R'), (1, '_L')):
    A, E, W = H['arm' + sd], H['fore' + sd], H['hand' + sd]; d = (W - E).normalized(); out = V((s, -.35, .1))
    U.use('base', 'arm' + sd); T(ball(.105, A + V((-s * .02, 0, -.01)), 1, 8, 6), 'ink', .5); SH[s] = shoulder_(A, s); pin(A + V((s * .11, .010, .135)), (s * .42, .0, 1), (.21, .15)[s > 0], .046, slant=-s * .7)
    limb(A, E, [(.10, .060), (.30, .086), (.62, .080), (.92, .058)], 'plate', 8, 1., .15, out, 40)
    U.use('base', 'fore' + sd); T(ball(.068, E, 1, 7, 5), 'ink', .5)
    FA = Hull([(.015, .062, .062, .062, .0), (.07, .092, .092, .090, .012), (.19, .120, .118, .112, .022), (.275, .118, .114, .108, .018), (.300, .080, .08, .08, 0)], frame(E, d, out), 2.5, 12, .4); FA.body(ENAMEL, 1.2); FA.band(.262, .026, .020, .004, 'metal', .7, 12)
    U.use('base', 'hand' + sd); M = frame(W, d + V((0, -.12, 0)), (s * .55, -1, .1)); G = lambda x, y, z: M @ V((x, y, z)); N3 = M.to_3x3()
    T(loft([[M @ q for q in kr((0, 0, z), r, r, r, 0, 8)] for z, r in ((-.06, .062), (.03, .070))]), 'ink', .4)
    MT = Hull([(-.005, .085, .080, .080, .0), (.040, .125, .118, .112, .010), (.150, .162, .152, .138, .018, -.008), (.235, .158, .152, .132, .018, -.012), (.285, .122, .116, .104, .010, -.010)], M, 4., 12, .35); keep(MT.body('plate', 1.6, smooth=22), 1.6)
    # the mitt closed: a black fold, the thumb across it, the mould's seam over the knuckles
    leaf([MT.at(a, z, .004) for a, z in ((-1.15, .150), (-.55, .168), (0, .172), (.55, .168), (1.15, .150))], [.002, .010, .012, .010, .002], .35, N3 @ V((0, -1, 0)), 0, 'ink', 0)
    keep(leaf([MT.at(-s * 1.75, .045, .012), MT.at(-s * 1.15, .100, .034), MT.at(-s * .55, .150, .040), MT.at(-s * .08, .180, .026)], [.040, .056, .050, .012], .75, MT.nrm(-s * .9, .12), 0, 'plate', .9), 1.4)
    zs = (.05, .10, .16, .22, .268); P = [(s * 1.57, z) for z in zs]; seam([MT.at(a, z, .003) for a, z in P], [MT.nrm(a, z) for a, z in P], [(1, .055), (2, .042)])
    zs = (.05, .12, .20, .27); seam([FA.at(s * 1.57, z, .003) for z in zs], [FA.nrm(s * 1.57, z) for z in zs], [(0, .045), (1, .055)])

    # ---------------- legs: a short thigh, a black knee, a shin that widens to the ground like a bell cut into a wedge
    L_, K, FT = H['leg' + sd], H['shin' + sd], H['foot' + sd]; y = s * .20; f = V((S(y), -C(y), 0)); lp = K.lerp
    U.use('base', 'leg' + sd); T(loft([kr(L_ + V((0, 0, .03)), .095, .100, .105, 0, 12, y), kr(L_.lerp(K, .22), .116, .120, .120, .018, 12, y), kr(L_.lerp(K, .62), .096, .104, .100, .018, 12, y), kr(L_.lerp(K, .90), .068, .072, .070, 0, 12, y)], smooth=45), 'plate', 1.1)
    U.use('base', 'shin' + sd); T(ball(.068, K, 1, 7, 5), 'ink', .4)
    T(loft([kr(lp(FT, .10), .064, .066, .066, 0, 12, y, 2.4), kr(lp(FT, .24), .086, .090, .088, .016, 12, y, 2.4), kr(lp(FT, .62), .100, .102, .108, .020, 12, y, 2.4), kr(lp(FT, .95), .124, .128, .128, .026, 12, y, 2.4), kr(lp(FT, 1.02), .100, .105, .105, 0, 12, y, 2.4)], smooth=45), 'plate', 1.3)
    leaf([lp(FT, .20) + f * .100, lp(FT, .42) + f * .122, lp(FT, .98) + f * .150], [.012, .044, .062], .28, f, 0, ENAMEL, .7)
    o_ = V((s * .96, .12, 0)); leaf([lp(FT, .16) + o_ * .080, lp(FT, .45) + o_ * .104, lp(FT, .97) + o_ * .134], [.020, .066, .092], .20, o_, 0, ENAMEL, .8)
    U.use('base', 'foot' + sd); X = V((C(y), S(y), 0)); b = V((FT.x, FT.y, 0)); rs = []
    for q, w, hh in ((-.125, .050, .055), (-.105, .082, .095), (.0, .098, .125), (.10, .092, .100), (.20, .070, .062), (.285, .030, .022)): c = b + f * q; rs.append([c - X * w, c - X * w * .88 + UP * hh * .62, c + UP * hh, c + X * w * .88 + UP * hh * .62, c + X * w])
    keep(T(loft(rs, smooth=20), 'plate', 1.2), 1.3)

# ------------------------------------------------------------------ hips, the cloth
U.use('base', 'body'); PB = Hull([(.735, .10, .10, .10), (.80, .185, .155, .155, .01), (.89, .200, .165, .165, .015), (.925, .165, .14, .14)], p=2.5, n=14); PB.body('plate', 1.); PB.band(.892, .030, .026, .008, 'own', .9, 14)
T(loft([[V((x, PB.at(0, .892).y - y, .892 + z)) for x, z in ((0, .062), (.075, .030), (.075, -.035), (0, -.070), (-.075, -.035), (-.075, .030))] for y in (.0, .040)], smooth=0), 'metal', .8)
U.use('base', 'tab'); TB = keep(flag(('tab',), [(0, -.190, .885), (0, -.260, .74), (0, -.285, .56), (0, -.315, .36)], lambda t: .135 + .070 * t, 8, 5, .022, back=-1, point=.20, ink=1.4), 3)
U.use('base', 'sash'); keep(flag(('sash',), [(0, .172, .905), (0, .275, .76), (0, .330, .54), (0, .420, .24)], lambda t: .175 + .135 * t, 11, 5, .050, back=1, split=True, point=.22, ink=1.5), 5)

# ------------------------------------------------------------------ worn: a crack across the plate, a mitt mended with a band, a chip out of the head
U.use('W_0', 'chest'); leaf([B.at(a, z, .040) for a, z in ((.35, 1.42), (.62, 1.34), (.48, 1.28), (.80, 1.17))], [.020, .014, .013, 0], .4, B.nrm(.6, 1.3), 0, 'ink', 0); leaf([B.at(a, z, .040) for a, z in ((-2.5, 1.40), (-2.3, 1.31), (-2.5, 1.26), (-2.2, 1.18))], [.018, .013, .012, 0], .4, B.nrm(-2.4, 1.3), 0, 'ink', 0)
U.use('W_0', 'head'); leaf([HD.at(a, z, .014) for a, z in ((-.62, 1.87), (-.82, 1.80), (-.62, 1.76), (-.85, 1.68))], [.015, .012, .011, 0], .4, HD.nrm(-.75, 1.78), 0, 'ink', 0)
U.use('W_0', 'arm_L'); A = H['arm_L']; p = A + V((.10, -.09, .10)); q = V((.45, -.55, .75)).normalized(); T(tube([p - q * .05, p + q * .30], [.010, .010], 5, 2), 'wood', .6)
for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, q) @ q.orthogonal().normalized(); leaf([p + q * .18, p + q * .24, p + q * .34], [.004, .032, .024], .12, n, 0, 'fur', .5)
U.use('W_0', 'fore_R'); E, W = H['fore_R'], H['hand_R']; limb(E, W, [(.30, .098), (.36, .128), (.70, .134), (.76, .11)], 'mark', 10, .8, .1, (-1, -.35, .1), 0)

# ------------------------------------------------------------------ the elements
U.kit(crest={'at': (0, .085, 1.87), 'k': (1.2, 1.2, 1.2)}, shoulders=[{'at': H['arm' + sd] + V((s * .20, .02, .10)), 's': s, 'bone': 'arm' + sd, 'first': True, 'k': .92} for s, sd in ((-1, '_R'), (1, '_L'))],
      weapon=[{'M': frame(H['hand' + sd] + V((s * .150, -.03, .06)), (s * .05, -.35, -1), (s, -.1, 0)) @ Matrix.Diagonal((1.5, 2.2, .28, 1)), 'bone': 'hand' + sd, 'blade': False} for s, sd in ((-1, '_R'), (1, '_L'))],
      sign={'M': frame((0, -.30, .60), (0, -.12, 1), (0, -1, 0)) @ Matrix.Diagonal((.46, .5, .46, 1)), 'bone': 'tab', 'on': [TB]}, back={'at': (0, .20, 1.36), 'k': .95}, feet={'k': .92})

def spark(a, b, w, k=5, amp=.10, nrm=(0, -1, .3)):
    """A bolt that joins two places."""
    a, b = V(a), V(b); d = b - a; sd = d.normalized().cross(V(nrm)).normalized(); P = [a] + [a.lerp(b, i / k) + sd * amp * (1 if i % 2 else -1) + d * .06 * (1 if i % 2 else -1) for i in range(1, k)] + [b]; return leaf(P, [w * .4] + [w * (1 if i % 2 else .75) for i in range(1, k)] + [0], .4, nrm, 0, 'el', .8)
U.use('E_Storm_1', 'chest'); spark((.36, YB, 1.98), (-.38, YB, ZB + .02), .034, 6, .055, (0, 1, .5))       # his own element: it still runs through the frame
U.use('E_Storm_2', 'chest'); spark((.37, YB + .02, 2.10), (.80, YB + .10, 2.34), .036, 3, .06); spark((-.42, YB, ZB), (-.86, YB + .12, 1.80), .040, 4, .06)

# ------------------------------------------------------------------ his clips
g = U.old; R, Lo, merge, limbs, timeline, gait, S_ = g['R'], g['Lo'], g['merge'], g['limbs'], g['timeline'], g['gait'], g['S']; RIG = g['RIG']
SEC = [S_('tab', 0, [('body', 'r', 0, 1.0), ('body', 'l', 2, 2.0)], gain=.6, hz=2.3, zeta=.35, lim=.5), S_('sash', 0, [('chest', 'r', 0, 1.0), ('body', 'l', 2, -2.0)], gain=.6, hz=2.0, zeta=.35, lim=.4)]
STAND = merge(g['ra'].ZERO, limbs(aR=(-.01, -.04, .03, -.12), aL=(.01, -.04, .03, -.12), fR=(-.03, .05, 0), fL=(.03, -.05, 0)))
def play(u, pose, n, loop=False, step=1): g['play'](u, RIG, pose, n, loop=loop, sec=SEC, step=step)
def idle(u):
    """At attention: he breathes like a bellows, then the head turns in one hard notch, and back."""
    n = 72
    def pose(f):
        t = 2 * pi * f / n; b = S(2 * t); turn = .42 * (sm(16, 20, f) - sm(32, 36, f)) - .42 * (sm(44, 48, f) - sm(60, 64, f)); sq = max(0., S(t - .6)) ** 6
        return merge(STAND, {'body': {'l': (.012 * S(t), 0, -.012 + .008 * b)}, 'chest': {'r': (.016 * b, 0, .03 * S(t))}, 'head': R(.03 * b, 0, turn)}, limbs(aR=(0, -.10 * sq, .12 * sq + .008 * b, -.5 * sq), aL=(0, 0, .008 * b)))
    play(u, pose, n, True, 2)
def walk(u):
    """A drilled march: straight arms, a hard step, the head still."""
    n = 24
    def pose(f):
        t = f / n; w = 2 * pi * t; sg = C(w)
        P = merge(STAND, {'body': {'l': (.03 * S(w + .3), 0, -.035 + .028 * S(2 * w + 1)), 'r': (.07, .05 * S(w + .3), .14 * sg)}, 'chest': R(.03, -.03 * S(w), -.32 * sg), 'head': R(-.06, 0, .18 * sg)}, limbs(aR=(0, .27 * sg, .06 * abs(sg), .45 * sg), aL=(0, -.27 * sg, .06 * abs(sg), -.45 * sg)))
        for k, ph in (('fR', 0.), ('fL', .5)): P['ik:' + k] = gait(t + ph, .62, .17, duty=.53, pitch=.45)
        return P
    play(u, pose, n, True)
def attack(u):
    """Both mitts up over the head, held a beat, and down together."""
    wind = merge(STAND, {'body': {'l': (0, .07, .0), 'r': (-.08, 0, 0)}, 'chest': R(-.26, 0, .06), 'head': R(-.02)}, limbs(aR=(.27, -.30, .98, -2.5), aL=(-.27, -.30, .98, -2.5), fR=(-.03, .14, 0), fL=(.03, -.12, 0)))
    hit = merge(STAND, {'body': {'l': (0, -.20, -.12), 'r': (.22, 0, 0)}, 'chest': R(.40, 0, -.05), 'head': R(-.42)}, limbs(aR=(.36, -.52, -.02, -.95), aL=(-.36, -.52, -.02, -.95), fR=(-.03, .14, .02, .35), fL=(.03, -.26, 0)))
    back = merge(STAND, {'body': {'l': (0, -.05, -.02), 'r': (.05, 0, 0)}, 'chest': R(.10), 'head': R(-.08)}, limbs(aR=(.10, -.22, .12, -.4), aL=(-.10, -.22, .12, -.4), fR=(-.03, .08, 0), fL=(.03, -.12, 0)))
    at = timeline([(0, STAND), (6, wind), (8, wind), (10, hit), (14, hit), (20, back), (26, STAND)], linear=(8,)); play(u, at, 26)
def ability(u):
    """The mitts clash before the breast and the hot metal in him shows; then a salute with both."""
    wide = merge(STAND, {'body': {'l': (0, .03, -.05)}, 'chest': R(-.16), 'head': R(.05)}, limbs(aR=(-.26, -.12, .42, -1.2), aL=(.26, -.12, .42, -1.2)))
    clash = merge(STAND, {'body': {'l': (0, -.05, -.02), 'r': (.05, 0, 0)}, 'chest': R(.08), 'head': R(-.12)}, limbs(aR=(.40, -.42, .40, -1.5), aL=(-.40, -.42, .40, -1.5)))
    up = merge(STAND, {'body': {'l': (0, .02, .02)}, 'chest': R(-.14), 'head': R(-.2)}, limbs(aR=(-.12, -.24, .78, -2.0), aL=(.12, -.24, .78, -2.0)))
    at = timeline([(0, STAND), (7, wide), (9, wide), (11, clash), (15, clash), (20, up), (25, up), (34, STAND)], linear=(9,)); play(u, at, 34)
def die(u):
    """He was never taught to fall: he stiffens, tips over backwards in one piece, bounces, and an arm rolls loose."""
    jolt = merge(STAND, {'body': {'l': (0, .05, .01), 'r': (-.10, 0, .06)}, 'chest': R(-.08, 0, .10), 'head': R(-.25, 0, .25)}, limbs(aR=(-.05, -.05, .10, -.3), aL=(.05, -.05, .10, -.3)))
    def pose(f):
        P = RIG.resolve(merge(timeline([(0, STAND), (4, jolt), (50, jolt)])(f)))
        k = clamp((f - 5) / 13); a = -1.44 * k ** 2.2 + (.13 * S(pi * clamp((f - 18) / 7)) if f > 18 else 0) + (.04 * S(pi * clamp((f - 25) / 4)) if f > 25 else 0)
        P['root'] = {'l': (0, .10 * k, .13 * k ** 2.2), 'r': (a, 0, .05 * k)}; q = sm(18, 30, f); P['head'] = merge({'h': P.get('head', {})}, {'h': {'r': (.10 * q, 0, .55 * q)}})['h']
        return P
    g['animate'](u, pose, 50)
U.finish([('idle', idle, True), ('walk', walk, True), ('attack', attack, False), ('ability', ability, False), ('die', die, False)], hit=10, ability_hit=11, light=3700)
