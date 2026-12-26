"""Pauper, Ink Legend: a hunched question mark with a spade. A beggar buried in a sack: the shroud is still knotted over his head and roped at his waist, torn open for a slack
grey face with a copper coin tied over each eye, the toll nobody paid. Thin bare arms, big bare feet, and the broken spade he was buried with. Bronze, and never alone.
His own clips on the skeleton's bones: he lurches, he topples after his own blow, and when he falls the coins roll off his eyes."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
import race_undead_ink as RU
SD = ((-1, '_R'), (1, '_L'))
HIP, KNEE, ANK = {s: V((s * .085, .05, .78)) for s in (-1, 1)}, {s: V((s * .135, -.045, .435)) for s in (-1, 1)}, {s: V((s * .135, .045, .085)) for s in (-1, 1)}
SH, ELB, WR = {s: V((s * .205, -.045, 1.235)) for s in (-1, 1)}, {s: V((s * .290, .025, .950)) for s in (-1, 1)}, {s: V((s * .285, -.025, .690)) for s in (-1, 1)}
GR = V((-.285, -.050, .615)); SK = V((0, -.300, 1.335)); K_ = 1.24
HM = frame(SK, (.10, .10, 1), (.05, -1, 0)); KM = HM @ Matrix.Diagonal((K_, K_, K_, 1)); hp = lambda *p: KM @ V(p)
CO = {s: hp(s * .044, -.116, .004) for s in (-1, 1)}; KN = hp(0, .085, .200)
def bones(B):
    P = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, .045, .82)), 'spine': ('hips', (0, .075, .90)), 'chest': ('spine', (0, .085, 1.06)), 'head': ('chest', (0, -.165, 1.29)), 'jaw': ('head', hp(0, .0, -.070)), 'knot': ('head', KN),
         'coin_R': ('head', CO[-1]), 'coin_L': ('head', CO[1]), 'arm_R': ('chest', SH[-1]), 'fore_R': ('arm_R', ELB[-1]), 'hand_R': ('fore_R', WR[-1]), 'sword': ('hand_R', GR), 'arm_L': ('chest', SH[1]), 'fore_L': ('arm_L', ELB[1]), 'hand_L': ('fore_L', WR[1]),
         'thigh_R': ('hips', HIP[-1]), 'shin_R': ('thigh_R', KNEE[-1]), 'foot_R': ('shin_R', ANK[-1]), 'thigh_L': ('hips', HIP[1]), 'shin_L': ('thigh_L', KNEE[1]), 'foot_L': ('shin_L', ANK[1]), 'tabard': ('hips', (.10, -.09, .87)), 'rag': ('hips', (0, .16, .84))}
    return {k: (p, tuple(h)) for k, (p, h) in P.items()}
U = InkUnit('pauper', bones, old='skeleton', tier=0); U.element = 'Shadow'
U.palette(skin=('#a9b395', '#6b765f', '#2b3029'), skinD=('#6b765f', '#4a5344', '#23271f'), own=('#e2cb92', '#a07c4c', '#40291f'), clothD=RU.GRAVE)       # ash and grave green; own: hemp rope
def put(M, o):
    for q in (o if isinstance(o, (list, tuple)) else [o]): q.data.transform(M); q.data.update()
    return o
def rope(P, r=.017, steps=None, closed=False, n=5):
    """A hemp rope: a lumpy tube, a black stroke over each turn left to the pen line."""
    return T(tube(P, [r] * len(P), n, steps or (len(P) - 1) * 2 + 1, smooth=30), 'own', .7)
def hoop(fn, r=.018, n=14, z=None):
    """A rope round a body: fn(angle) -> point."""
    P = [fn(2 * pi * i / n) for i in range(n)]; c = sum(P, V()) / n; rs = []
    for i, p in enumerate(P): d = (p - c).normalized(); t = (P[(i + 1) % n] - P[i - 1]).normalized(); u = d.cross(t).normalized(); rs.append([p + d * r, p + u * r * 1.1, p - d * r * .6, p - u * r * 1.1])
    return T(loft(rs, closed=True, smooth=0), 'own', .7)

# ------------------------------------------------------------------ the sack: from the waist over the hump to the neck, one bent back
U.use('base', 'chest')
S_ = [(.775, .045, .120, .095, .100, 0.), (.850, .055, .132, .098, .108, 0.), (.900, .065, .108, .082, .092, -.05), (.960, .078, .148, .108, .122, -.10), (1.07, .088, .184, .124, .150, -.25), (1.19, .070, .206, .118, .168, -.50), (1.290, .020, .190, .100, .168, -.80), (1.345, -.060, .135, .080, .130, -1.0), (1.350, -.130, .080, .060, .080, -1.1)]
back = T(loft([kr((0, y, z), rx, yf, yb, .008, 12, 0, 2.2, 0, p) for z, y, rx, yf, yb, p in S_], smooth=28), 'lining', 1.4); keep(back, 1.6); U.chain(back, 'hips', 'spine', 'chest')
U.use('base', 'chest'); neck = T(tube([(0, -.06, 1.27), (0, -.17, 1.30), hp(0, -.01, -.06)], [.062, .046, .046], 7, 4), 'ink', 0)
for s, x0, z0, x1, z1 in ((1, .02, 1.33, .10, .97), (-1, .05, 1.30, .12, 1.02)):      # two long folds down the back
    P = [(mix(s * x0, s * x1, t), mix(z0, z1, t)) for t in (0, .4, .75, 1)]; t_ = BVHTree.FromPolygons([v.co.copy() for v in back.data.vertices], [list(p.vertices) for p in back.data.polygons]); Q, N = [], []
    for x, z in P: h = t_.ray_cast(V((x, 1.5, z)), V((0, -1, 0))); Q.append(h[0] + h[1] * .004); N.append(h[1])
    U.chain(detail(RU.nstroke(Q, [0, .013, .011, 0], N, .3, 0, 'ink', 0)), 'spine', 'chest')
# rope: twice round the waist, once over the shoulder
U.use('base', 'hips'); hoop(lambda a: V((S(a) * .120, .064 - C(a) * (.096 if C(a) > 0 else .106), .893 + .012 * S(a))), .019); 
kn = V((.085, -.030, .885)); U.use('base', 'tabard'); T(ball(.030, kn + V((.01, -.030, 0)), (1, .9, 1.1), 6, 4, 0), 'own', .7)
for dx, L in ((.012, .34), (.055, .24)): p = kn + V((dx * .4, -.040, -.01)); rope([p, p + V((dx, -.030, -L * .45)), p + V((dx * 1.4, -.012, -L))], .0125, 4); q = p + V((dx * 1.4, -.012, -L)); leaf([q + UP * .012, q - UP * .020, q - UP * .055 + V((.012, 0, 0))], [.011, .021, 0], .6, (0, -1, 0), 0, 'own', .5)

# ------------------------------------------------------------------ the skirt of it, torn into tongues
U.use('base', 'hips'); NU = 18; rg = random.Random(4); HEM = [(.33 if i % 2 else .20) * rg.uniform(.86, 1.12) + .13 * max(0, -C(2 * pi * i / NU)) for i in range(NU)]
def skirt(u, v, o=0.):
    a = 2 * pi * u; x = u * NU; i = int(x + 1e-6) % NU; w = x - int(x + 1e-6); L = mix(HEM[i], HEM[(i + 1) % NU], w); f = (1 if i % 2 else -1) * (1 - 2 * w); r = 1 + .62 * v ** .9 + .07 * f * v
    return V((S(a) * (.118 * r + .012 + o), .060 - C(a) * (.098 * r + .012 + o), .878 - (.10 + L) * v))
def skw(c):
    t = sm(.80, .46, c.z) * .78; q = clamp(c.x / .10, -1, 1); return {'hips': 1 - t, 'thigh_L': t * (1 + q) / 2, 'thigh_R': t * (1 - q) / 2}
sk = keep(sheet(skirt, NU, 3, .011, 'team', 'lining', 1.3, 25, True, ref=(0, .06, .7)), 2.4); U.soft(sk, skw)
for i in range(0, NU, 2):       # a black dart runs up from each tear
    P = [skirt(i / NU, v, .006) for v in (.30, .68, .97)]; d = V((S(2 * pi * i / NU), -C(2 * pi * i / NU), .2)); o = detail(leaf(P, [0, .012, .022], .25, d, 0, 'lining', 0)); U.soft(o, skw)
U.use('base', 'rag'); keep(RU.ragsheet(lambda u: V((mix(-.085, .085, u), .168, .868)), lambda u: V((u - .5, 1, 0)), .62, 2, 4, .34, .10, 1.3, .014, 3, lens=[.78, 1.], ref=(0, -.3, .7), ink=1.2, pleat=.014), 2)

# ------------------------------------------------------------------ a torn shawl of the same sacking over the hump
U.use('base', 'chest'); NS = 16; HS = [(1. if i % 2 else .70) * rg.uniform(.92, 1.08) for i in range(NS)]
SHF, SHS, SHB = (spline([V(q) for q in P], 25) for P in (((0, -.225, 1.335), (0, -.222, 1.27), (0, -.190, 1.17), (0, -.155, 1.07)), ((.090, -.145, 1.385), (.175, -.085, 1.400), (.245, -.045, 1.305), (.278, -.015, 1.190), (.282, .015, 1.045)),
    ((0, -.075, 1.420), (0, .070, 1.478), (0, .205, 1.450), (0, .285, 1.305), (0, .292, 1.140), (0, .275, .965))))      # down his front, his side, over the hump
def shawl(u, v):
    a = 2 * pi * u; x = u * NS; i = int(x + 1e-6) % NS; w = x - int(x + 1e-6); t = v * mix(HS[i], HS[(i + 1) % NS], w); c = C(a); f = (1 if i % 2 else -1) * (1 - 2 * w)
    k = clamp(t) * 24; j = min(23, int(k)); g = lambda P: P[j].lerp(P[j + 1], k - j); X, Y = g(SHS), g(SHF if c > 0 else SHB); r = 1 + .05 * f * v ** 2
    return V((S(a) * X.x * r, X.y + abs(c) * (Y.y - X.y) * r, X.z + c * c * (Y.z - X.z)))
sh_ = keep(sheet(shawl, NS, 4, .012, 'field', 'ink', 1.5, 28, True, ref=(0, 0, 1.12)), 2)
for i in range(0, NS, 2):
    P = [shawl(i / NS, v) for v in (.35, .70, .98)]; a = 2 * pi * i / NS; d = V((S(a), -C(a), .5)).normalized(); detail(leaf([p + d * .007 for p in P], [0, .012, .024], .25, d, 0, 'ink', 0))
# the rope that was tied across him, broken now
DP = []
for u, v in ((.10, .97), (.15, .62), (.235, .36), (.34, .36), (.44, .52), (.54, .74), (.60, .98)):
    p = shawl(u, v); n = (shawl(u + .02, v) - shawl(u - .02, v)).cross(shawl(u, min(1, v + .03)) - shawl(u, v - .03)).normalized(); n = n if n.dot(p - V((0, .02, 1.12))) > 0 else -n; DP.append(p + n * .016)
rope(DP, .0165, 13); q = DP[-1]; rope([q, q + V((-.012, .022, -.09)), q + V((.010, .010, -.19))], .013, 4)

# ------------------------------------------------------------------ the head: a slack hungry face, not a skull
U.use('base', 'head'); R_ = lambda z, rx, yf, yb, y=0., kl=0., p=2.3: kr((0, y, z), rx, yf, yb, kl, 12, 0, p)
cr = put(KM, T(loft([R_(-.086, .036, .104, .02), R_(-.064, .052, .110, .05, 0, .002), R_(-.036, .082, .101, .095, 0, .003), R_(-.008, .074, .097, .11, 0, .004), R_(.020, .088, .120, .118, 0, .006), R_(.058, .090, .108, .122), R_(.098, .075, .072, .108), R_(.128, .03, .03, .06)], smooth=24), 'skin', 1.1))
put(KM, leaf([(0, -.112, .030), (0, -.150, -.016), (0, -.156, -.040), (0, -.108, -.054)], [.011, .015, .021, .010], .9, (0, -1, .25), 0, 'skin', .7))        # a hooked nose
put(KM, T(loft([R_(-.066, .046, .094, .03), R_(-.115, .040, .094, .01), R_(-.150, .024, .070, .01)], smooth=0), 'ink', 0))
for s in (-1, 1):
    D = KM @ frame((0, 0, 0), UP, (s * .50, -1, .10)); RU.paint([cr], D, [(s * -.036, .020), (s * .004, .036), (s * .046, .022), (s * .050, -.010), (s * .030, -.040), (s * -.008, -.046), (s * -.034, -.024)], 'ink', .005)
    put(KM, leaf([(s * .066, -.094, -.040), (s * .056, -.098, -.062), (s * .036, -.104, -.090)], [.001, .009, .001], .4, (s * .7, -1, 0), 0, 'skinD', 0))      # a hollow cheek
    put(KM, leaf([(s * .012, -.128, .050), (s * .046, -.126, .046), (s * .092, -.078, .020)], [.012, .013, .002], .7, (s * .4, -1, .5), 0, 'skin', .6))       # a pleading brow
    put(KM, leaf([(s * .018, -.120, -.024), (s * .044, -.124, -.036), (s * .076, -.098, -.022)], [.002, .0085, .001], .5, (s * .4, -1, 0), 0, 'glow', 0))         # cold light under the coin
for x, h in ((-.020, .020), (.012, .026)): detail(put(KM, leaf([(x, -.104, -.078), (x, -.106, -.078 - h * .6), (x, -.102, -.080 - h)], [.007, .0065, .001], .7, (x * 6, -1, 0), 0, 'bone', .4)))
U.use('base', 'jaw'); put(KM, T(loft([R_(-.112, .048, .078, .02, 0, 0), R_(-.120, .050, .094, .03, 0, .004), R_(-.150, .040, .094, .02, 0, .006), R_(-.178, .018, .088, -.02, 0, .006)], smooth=22), 'skin', .9))
for s in (-1, 1): put(KM, leaf([(s * .042, -.062, -.140), (s * .058, -.030, -.112), (s * .070, .0, -.060), (s * .070, .015, -.020)], [.022, .030, .026, .010], .45, (s, -.25, 0), 0, 'skin', .6))      # the hinge of it
detail(put(KM, leaf([(-.006, -.088, -.112), (-.006, -.090, -.100), (-.006, -.086, -.088)], [.007, .006, .001], .7, (0, -1, 0), 0, 'bone', .4)))
for s, sd in SD:            # the coins
    U.use('base', 'coin' + sd); M = frame(CO[s], (s * .40, -1, .22), (0, 0, 1)); r = .0385 * K_
    T(loft([[M @ q for q in ring((0, 0, z), r * k, None, 10)] for z, k in ((-.006, .92), (.004, 1.), (.012, .90))], smooth=0), 'metal', .8)
    detail(T(loft([[M @ q for q in ring((0, 0, z), r * k, None, 8)] for z, k in ((.011, .66), (.0145, .62))], smooth=0), 'ink', 0)); detail(T(loft([[M @ q for q in ring((0, 0, z), r * k, None, 8)] for z, k in ((.012, .48), (.019, .40))], smooth=0), 'metal', 0))

# ------------------------------------------------------------------ the hood, still tied in its knot over the crown
U.use('base', 'head'); HP = [(.0, .205, .020, .082, 3.14), (.16, .172, .068, .060, 3.14), (.34, .118, .110, .024, 3.00), (.50, .058, .120, .016, 2.10), (.68, -.030, .120, .022, 1.62), (.84, -.105, .114, .026, 1.62), (1., -.150, .130, .026, 1.95)]
def hood(u, v):
    q = [e for e in zip(*HP)]; i = max(j for j in range(len(HP)) if HP[j][0] <= v + 1e-6); i = min(i, len(HP) - 2); w = (v - HP[i][0]) / (HP[i + 1][0] - HP[i][0]); z, r, y, A = (mix(HP[i][k], HP[i + 1][k], w) for k in (1, 2, 3, 4))
    a = (u * 2 - 1) * A; fr = max(0, -C(a)); p = V((S(a) * r, y + C(a) * r * 1.20, z)); p.y -= .030 * fr ** 3 * sm(.16, .34, v) * sm(.66, .45, v); p.z += .010 * fr * sm(.2, .4, v) - (.045 if int(round(u * 14)) % 2 else -.012) * sm(.86, 1, v); return KM @ p
o = keep(sheet(hood, 14, 6, .013, 'field', 'ink', 1.4, 34, ref=tuple(hp(0, 0, 0))), 2); HB = lambda c: (lambda t: {'head': t, 'chest': 1 - t})(sm(-.23, -.10, (KM.inverted() @ c).z)); U.soft(o, HB)
for s in (-1, 1):           # the torn edge of the hole, and creases that run up into the knot
    P = [hood(.5 + s * .5, v) for v in (.40, .52, .68, .84, .96)]; e = [hood(.5 + s * .44, v) for v in (.40, .52, .68, .84, .96)]; U.soft(leaf([p + (p - q) * .15 for p, q in zip(P, e)], [.004, .013, .014, .013, .004], .8, (s * .6, -1, 0), 0, 'lining', .7), HB)
    for u in (.24, .40): P = [hood(.5 + s * u, v) for v in (.05, .20, .40, .58)]; c = hp(0, .02, .0); detail(leaf([p + (p - c).normalized() * .006 for p in P], [.010, .013, .009, 0], .25, (P[1] - c), 0, 'ink', 0))
U.use('base', 'knot'); KF = KM @ frame((0, .085, .206), (0, .42, 1), (0, -1, .4))
put(KF, T(loft([[V((q * .036 * C(2 * pi * i / 8), q * .036 * S(2 * pi * i / 8), z)) for i in range(8)] for z, q in ((-.018, .7), (-.010, 1.1), (.010, 1.15), (.020, .7))], smooth=0), 'own', .8))
for i, (a, L, dr) in enumerate(((1.35, .315, .13), (2.35, .235, .05), (.35, .250, .08), (3.7, .175, .0), (-.95, .170, .0))):       # the sack's loose mouth, wilted backwards
    d = V((C(a), S(a), 0)); keep(put(KF, leaf([d * .004, d * .045 + UP * L * .42, d * (.075 + L * .30) + UP * L * .74, d * (.10 + L * .52) + UP * (L * .80 - dr)], [.016, .046, .040, 0], .28, d + UP * .5, 0, 'field' if i % 2 == 0 else 'team', 1.)), 2)

# ------------------------------------------------------------------ arms: skin on sticks
for s, sd in SD:
    sh, el, w = SH[s], ELB[s], WR[s]
    U.use('base', 'arm' + sd); keep(limb(sh, el, [(-.05, .036), (.10, .046), (.42, .037), (.80, .031), (1.0, .037), (1.05, .024)], 'skin', 7, 1., .30, (s * .5, -1, 0), 30), 1.5)
    def slv(u, v, s=s, sh=sh, el=el):
        a = 2 * pi * u; f = abs(((u * 5) % 1) * 2 - 1); z = (el - sh).normalized(); M = frame(sh, z, (0, -1, 0)); r = .052 + .036 * v; return M @ V((C(a) * r, S(a) * r * 1.1, -.03 + (.13 + .085 * f) * v))
    keep(sheet(slv, 10, 2, .010, 'team', 'ink', 1.1, 30, True, ref=tuple(sh.lerp(el, .3))), 2)
    U.use('base', 'fore' + sd); keep(limb(el, w, [(-.08, .026), (.02, .038), (.14, .040), (.5, .030), (.90, .024), (1.0, .028)], 'skin', 7, 1., .30, (s * .4, -1, 0), 30), 1.5)
    leaf([el + V((0, .012, -.035)), el + V((s * .006, .046, .004)), el + V((0, .022, .045))], [.018, .021, 0], .8, (s * .4, 1, 0), 0, 'skin', .6)
U.use('base', 'fore_L')
for t in (.62, .74, .86): p = ELB[1].lerp(WR[1], t); M = frame(p, WR[1] - ELB[1] + V((0, .06 * (-1) ** int(t * 50), 0)), (0, -1, 0)); hoop(lambda a, M=M: M @ V((S(a) * .034, C(a) * .036, 0)), .0125, 7)      # the rope that held his wrists
p = ELB[1].lerp(WR[1], .80) + V((.03, .02, 0)); rope([p, p + V((.030, .010, -.10)), p + V((.012, .016, -.21))], .0115, 4)
U.use('base', 'hand_R'); fist(grip_frame(GR, (0, -1, 0), ELB[-1]), -1, 'skin', 1.05, .025)
U.use('base', 'hand_L'); RU.claws(frame(WR[1] + V((0, 0, .012)), (0, -.12, -1), (.75, -.65, 0)), 1, 1.05, 4, .155, .0165, .30, .75, 'skin')

# ------------------------------------------------------------------ bare legs, big bare feet
def sole(a, yaw, k=1.):
    D = V((S(yaw), -C(yaw), 0)); X = V((C(yaw), S(yaw), 0)); g = V((a.x, a.y, 0)); rs = []
    for d, w, h in ((-.080, .018, .030), (-.062, .036, .062), (.0, .038, a.z * 1.10), (.055, .043, .070), (.120, .054, .042), (.150, .052, .034)): c = g + D * d * k; rs.append([c - X * w * k + UP * .003, c - X * w * .75 * k + UP * h * .7, c + UP * h, c + X * w * .75 * k + UP * h * .7, c + X * w * k + UP * .003])
    T(loft(rs, smooth=25), 'skin', 1.)
    for i in range(4): q = i - 1.5; b = g + X * q * .027 * k + D * .135 * k; L = (.085, .080, .074, .062)[i if a.x > 0 else i]; d = D + X * q * .13; leaf([b + UP * .022, b + d * L * .55 + UP * .026, b + d * L + UP * .006], [.0135, .0155, .003], .85, UP + D * .3, 0, 'skin', .6)
for s, sd in SD:
    h, k, a = HIP[s], KNEE[s], ANK[s]
    U.use('base', 'thigh' + sd); keep(limb(h, k, [(-.05, .050), (.15, .058), (.6, .044), (.95, .040), (1.04, .028)], 'skin', 8, 1., .25, (0, -1, 0), 30), 1.4)
    U.use('base', 'shin' + sd); keep(limb(k, a, [(-.08, .028), (.0, .046), (.09, .043), (.30, .038), (.65, .027), (.92, .030), (1.0, .030)], 'skin', 8, 1., .35, (s * .1, -1, 0), 30), 1.4)
    leaf([k + V((0, -.036, .046)), k + V((0, -.060, .006)), k + V((0, -.040, -.040))], [.016, .034, .004], .55, (0, -1, .1), 0, 'skin', .6)
    U.use('base', 'foot' + sd); sole(a, s * .24)
U.use('base', 'shin_L')      # a strip of the shroud still wound round one shin
for j, t in enumerate((.50, .66, .82)): p = KNEE[1].lerp(ANK[1], t); M = frame(p, ANK[1] - KNEE[1] + V((0, .10 * (-1) ** j, 0)), (0, -1, 0)); T(loft([[M @ V((S(a) * r, C(a) * r, z)) for a in [2 * pi * i / 7 for i in range(7)]] for z, r in ((-.032, .030), (-.026, .042), (.020, .039), (.028, .028))], smooth=20), 'field', .8)
U.use('base', 'shin_R'); p = KNEE[-1].lerp(ANK[-1], .86); hoop(lambda a: p + V((S(a) * .036, C(a) * .038, .012 * S(a))), .0135, 7)

# ------------------------------------------------------------------ the spade: a snapped shaft, a blade with a corner gone
SM = frame(GR, (0, -1, 0), (-.80, 0, .60)); W = lambda o: put(SM, o); U.use('base', 'sword')
W(T(tube([(0, 0, -.30), (0, 0, .0), (0, 0, .47)], [.0195, .0215, .0205], 6, 3, smooth=0), 'wood', .9))
for x, y, L in ((-.008, 0, .10), (.009, .006, .065)): W(leaf([(x, y, -.28), (x * 1.2, y, -.31), (x * 2.2, y, -.30 - L)], [.013, .014, 0], .9, (0, -1, 0), 0, 'wood', .6))      # where it snapped
W(T(loft([[V((C(2 * pi * i / 7) * r, S(2 * pi * i / 7) * r, z)) for i in range(7)] for z, r in ((.37, .022), (.38, .031), (.49, .029), (.56, .020))], smooth=20), 'iron', .8))
W(hoop(lambda a: V((S(a) * .026, C(a) * .026, .115)), .010, 6))
def spade(R, L):
    """R, L: the right and left edge [(x, z)] from the tread to the point, same heights."""
    n = len(R); rs = [[V((r[0], .010 * abs(r[0]) / .13, r[1])), V(((r[0] + l[0]) / 2, -.016, (r[1] + l[1]) / 2)), V((l[0], .010 * abs(l[0]) / .13, l[1])), V(((r[0] + l[0]) / 2, .012, (r[1] + l[1]) / 2))] for r, l in zip(R, L)]
    o = W(T(loft(rs, smooth=0), 'steel', 1.3, back=('iron', lambda p: p.index % 4 in (1, 2)))); return keep(o, 2.4)
U.use('blade_good', 'sword'); spade([(.118, .500), (.140, .515), (.142, .70), (.136, .80), (.092, .90), (.0, 1.0)], [(-.118, .500), (-.140, .515), (-.142, .70), (-.100, .735), (-.112, .82), (-.004, 1.0)])
U.use('blade_worn', 'sword'); spade([(.118, .500), (.140, .515), (.142, .66), (.080, .70), (.092, .83), (.012, .93)], [(-.118, .500), (-.140, .515), (-.142, .64), (-.060, .70), (-.084, .78), (-.010, .93)])
U.use('base', 'sword'); W(leaf([(-.135, .002, .512), (0, -.006, .508), (.135, .002, .512)], [.012, .017, .012], .9, (0, -1, 0), 0, 'iron', .7)); W(leaf([(0, -.014, .52), (0, -.022, .62), (0, -.018, .74)], [.022, .016, 0], .8, (0, -1, 0), 0, 'iron', .4))
detail(W(leaf([(.050, -.012, .985 - .06), (.022, -.016, .90), (.058, -.012, .845)], [0, .028, 0], .4, (0, -1, 0), 0, 'dirt', .5)))

# ------------------------------------------------------------------ worn: darned holes, an arrow in the hump
U.use('W_0', 'chest')
def arrow(p, d, L=.28):
    p, d = V(p), V(d).normalized(); T(tube([p - d * .06, p + d * L], [.0095, .0095], 5, 2), 'leather', .6)
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * L * .62, p + d * L * .76, p + d * L * 1.08], [.004, .032, .024], .12, n, 0, 'fur', .5)
arrow(shawl(.60, .45), (-.35, .55, 1)); arrow(shawl(.36, .72), (.9, .4, .5), .24)
for u, v in ((.44, .45), (.68, .70)): p = shawl(u, v); a = 2 * pi * u; d = V((S(a), -C(a), .7)).normalized(); X = d.cross(UP).normalized(); Y = X.cross(d); leaf([p + d * .010 - Y * .055, p + d * .012 + X * .008, p + d * .010 + Y * .05], [0, .026, 0], .25, d, 0, 'ink', 0)

# ------------------------------------------------------------------ element kits
U.kit(crest={'at': hp(0, -.005, .065), 'k': 1.18, 'rot': (.0, 0, 0)}, shoulders=[{'at': shawl(.73, .42) + V((.01, .03, -.02)), 's': -1, 'k': .85, 'bone': 'chest', 'first': False}, {'at': shawl(.27, .42) + V((-.01, .03, -.02)), 's': 1, 'k': .85, 'bone': 'chest'}],
      weapon={'M': SM @ Matrix.Diagonal((2.0, 1.4, .92, 1)), 'bone': 'sword', 'blade': False}, sign={'M': frame((0, .30, 1.20), (0, -.62, 1), (0, 1, .62)) @ Matrix.Diagonal((.50, 1, .42, 1)), 'bone': 'chest', 'on': [sh_, back]},
      back={'at': (0, .10, 1.27), 'k': .66}, feet={'k': .85})

# ------------------------------------------------------------------ his moves
O = U.old; R, Lo, Sc, merge, fwd, over, jerk, legs, stride, settle, place = (O[k] for k in ('R', 'Lo', 'Sc', 'merge', 'fwd', 'over', 'jerk', 'legs', 'stride', 'settle', 'place')); sin, cos = math.sin, math.cos
CLOTH = ['tabard', ('rag', {'length': .5}), ('knot', {'k': 220., 'damp': 6., 'length': .16, 'hang': (0, .42, 1), 'gain': .8, 'limit': .8})]
ST = {'spine': R(.02), 'arm_R': R(-.42, .06, 0), 'fore_R': R(-.62), 'arm_L': R(-.52, -.05, 0), 'fore_L': R(-.52), 'hand_L': R(.55), 'jaw': R(.10), 'aims': {'sword': fwd(.86, -.42, -.06)}}
def stand(u, drop=.03, hy=.0, fr=(.05, 0, 0), fl=(-.09, 0, 0), hx=0.): return merge({'hips': Lo(hx, hy, -drop)}, legs(u, (hy, -drop), fr, fl, hx))
def act_idle(u):        # asleep on his feet: he sags, the head sinks, he catches himself; the empty hand swings
    n = 60
    for f in range(0, n + 1, 3):
        t = 2 * pi * f / n; sag = sm(0, .62, f / n) - sm(.66, .78, f / n); jolt = math.exp(-((f - 45) / 3.) ** 2)
        u.key(f, merge(ST, stand(u, .03 + .045 * sag, .015 * sin(t), hx=.030 * sin(t)), {'spine': R(.07 * sag - .05 * jolt, .04 * sin(t), 0), 'chest': R(.06 * sag - .06 * jolt, .03 * sin(t + .4)), 'head': R(.26 * sag - .16 * jolt, .10 * sin(t + .6), .10 * sin(t)), 'jaw': R(.16 * sag),
            'arm_L': R(.10 * sin(t - .6) + .12 * sag, .03 * sin(t)), 'fore_L': R(.10 * sin(t - 1.1)), 'hand_L': R(.16 * sin(t - 1.6)), 'arm_R': R(.10 * sag), 'aims': {'sword': fwd(.86 + .26 * sag - .10 * jolt, -.42, -.06)}}))
    settle(u, CLOTH, n, loop=True)
def act_walk(u):        # tired: he falls forward onto the right foot and hauls the left one after it
    n = 28
    for f in range(0, n + 1, 2):
        ph = f / n; t = 2 * pi * ph; fr = stride(ph, S=.24, duty=.56, lift=.13, toe=.2); fl = stride(ph + .5, S=.19, duty=.62, lift=.035, toe=.2, drag=True)
        dip = max(0., sin(t + .5)); haul = max(0., sin(t + .5 + pi)); hx = -.055 * sin(t + .2); drop = .045 + .065 * dip ** 2 + .02 * abs(cos(t))
        u.key(f, merge(ST, {'hips': {'l': (hx, .0, -drop), 'r': (0, .09 * sin(t + .3), .12 * sin(t))}}, legs(u, (.0, -drop), fr, fl, hx), {
            'spine': R(.10 + .13 * dip - .05 * haul, -.13 * sin(t + .3), -.10 * sin(t)), 'chest': R(.05 + .06 * dip, -.09 * sin(t + .1), -.08 * sin(t)), 'head': R(-.12 + .20 * sin(t - .9), .16 * sin(t - .5), .10 * sin(t - .4)), 'jaw': R(.12 * max(0, sin(t - .6))),
            'arm_L': R(.34 * sin(t - .5), -.05), 'fore_L': R(.16 * sin(t - 1.1)), 'hand_L': R(.25 * sin(t - 1.7)), 'arm_R': R(-.16 * sin(t)), 'aims': {'sword': fwd(.90 + .22 * sin(t + .2), -.40, -.06)}}))
    settle(u, CLOTH, n, loop=True, bias=(0, .45, 0))
def act_attack(u):      # hauls the spade up over his back, and falls after it
    ready = merge(ST, stand(u))
    wind = merge(ST, stand(u, .0, .10, (.10, 0, 0), (-.10, 0, 0)), {'hips': {'r': (0, 0, -.22)}, 'spine': R(-.30, .05, -.18), 'chest': R(-.24, 0, -.16), 'arm_R': R(-1.95, -.42, .10), 'fore_R': R(-.55), 'aims': {'sword': fwd(-.85, -.30, .10)}, 'arm_L': R(-.75, -.30, 0), 'fore_L': R(-.4), 'head': R(-.10, 0, .16), 'jaw': R(.30)})
    hit = merge(ST, stand(u, .15, -.17, (.20, .06, .55), (-.32, 0, 0)), {'hips': {'r': (0, 0, .28)}, 'spine': R(.34, 0, .16), 'chest': R(.22, 0, .12), 'arm_R': R(-.80, -.05, -.22), 'fore_R': R(.42), 'aims': {'sword': fwd(1.76, .16, .26)}, 'arm_L': R(.55, -.35, 0), 'fore_L': R(.1), 'head': R(-.38, 0, -.10), 'jaw': R(.35)})
    low = over(hit, {'hips': {'l': (0, -.20, -.20), 'r': (0, 0, .34)}, 'spine': R(.44, 0, .22), 'chest': R(.30, 0, .16), 'arm_R': R(-.30, -.10, -.34), 'fore_R': R(.36), 'aims': {'sword': fwd(2.06, .30, .50)}, 'head': R(-.16, 0, -.25)}); low = over(low, legs(u, (-.20, -.20), (.20, .06, .6), (-.32, 0, 0)))
    for f, p in ((0, ready), (7, wind), (10, hit), (14, low), (18, low), (26, ready)): u.key(f, p)
    u.linear_at(7); settle(u, CLOTH, 26)
def act_ability(u):     # calls up the others: crouches over his spade, then rears up with it and his begging hand to the sky
    ready = merge(ST, stand(u))
    low = merge(ST, stand(u, .16, -.03, (.12, 0, 0), (-.12, 0, 0)), {'spine': R(.26), 'chest': R(.20), 'head': R(.18), 'arm_R': R(.05), 'fore_R': R(-.35), 'aims': {'sword': fwd(1.25, -.35, -.02)}, 'arm_L': R(.10, -.10, 0), 'fore_L': R(-.35)})
    up = merge(ST, stand(u, .0, .04, (.10, 0, 0), (-.12, 0, 0)), {'spine': R(-.26, .06, 0), 'chest': R(-.26, 0, .06), 'head': R(-.42, 0, -.08), 'jaw': R(.50), 'arm_R': R(-1.75, -.30, .10), 'fore_R': R(-.35), 'aims': {'sword': fwd(-.10, -.45, .10)}, 'arm_L': R(-1.75, .25, 0), 'fore_L': R(-.30), 'hand_L': R(-.30)})
    for f, p in ((0, ready), (7, low), (12, up), (15, over(up, {'head': R(-.36, 0, .16), 'arm_L': R(-1.85, .30, 0)})), (18, over(up, {'head': R(-.42, 0, -.16)})), (21, up), (32, ready)): u.key(f, p)
    settle(u, CLOTH, 32)
def act_die(u):         # his knees go, he pitches onto his face; the coins jump off his eyes and lie down beside him
    ready = merge(ST, stand(u))
    jolt = merge(ST, stand(u, .0, .09, (.12, 0, 0), (.02, 0, 0)), {'spine': R(-.30), 'chest': R(-.24, 0, .12), 'head': R(-.45, 0, -.3), 'jaw': R(.45), 'arm_R': R(.2, .5, 0), 'arm_L': R(-.3, -.7, 0), 'aims': {'sword': fwd(.05, -.7, .2)}})
    kn_ = legs(u, (-.02, -.40), (.40, .095, 1.15), (.34, .095, 1.15)); knee = merge(ST, {'hips': Lo(0, -.02, -.40)}, kn_, {'spine': R(.16), 'chest': R(.10, 0, -.1), 'head': R(.40, .2, .1), 'jaw': R(.25), 'arm_R': R(.35, .15, 0), 'fore_R': R(.2), 'arm_L': R(.40, -.15, 0), 'fore_L': R(.25), 'aims': {'sword': fwd(1.5, -.9, .3)}, 'rag': R(1.0), 'tabard': R(.5)})
    fall = merge(ST, {'hips': {'l': (.03, -.20, -.620), 'r': (.80, .06, .10)}, 'thigh_R': R(.66, 0, -.10), 'shin_R': R(.18), 'foot_R': R(1.0), 'thigh_L': R(.58, 0, .12), 'shin_L': R(.42), 'foot_L': R(.9), 'spine': R(.37), 'chest': R(.12, .10, .05), 'head': R(-.78, .55, .5), 'jaw': R(.30),
        'arm_R': R(-1.55, .55, .0), 'fore_R': R(-.25), 'arm_L': R(-1.9, -.55, 0), 'fore_L': R(-.35), 'hand_L': R(-.2), 'aims': {'sword': fwd(1.60, -.45, .55)}, 'tabard': R(.70), 'rag': R(.52)})
    bounce = merge(fall, {'hips': Lo(0, 0, .035), 'head': R(-.12), 'arm_L': R(-.1)})
    for f, p in ((0, ready), (4, jolt), (13, knee), (16, merge(knee, {'hips': Lo(0, 0, .015)})), (23, fall), (26, bounce), (29, fall), (48, fall)): u.key(f, p)
    u.linear_at(4, 16)
    for sd, land, z0 in (('_R', (-.30, -.95, .010), .55), ('_L', (.16, -1.12, .010), .62)):
        bpy.context.scene.frame_set(20); a = u.ao.pose.bones['coin' + sd].matrix.translation.copy(); b = V(land); n = V((.40 * (1 if sd == '_L' else -1), -1, .22)).normalized(); flat = n.rotation_difference(UP).to_matrix()
        for f in (21, 23, 25, 26, 27, 29, 31, 33, 36, 40, 48):
            bpy.context.scene.frame_set(f); t = clamp((f - 20) / 9); p = a.lerp(b, t); p.z = mix(a.z, b.z, t * t) + .16 * 4 * t * (1 - t) if t < 1 else b.z + (.05 if f == 31 else 0); q = Matrix.Rotation((36 - min(f, 36)) * .42, 3, 'X') @ flat; place(u, f, 'coin' + sd, p, q.to_euler())
    for f in (23, 26, 29, 40, 48):      # the spade falls flat out of his hand
        bpy.context.scene.frame_set(f); h = u.ao.pose.bones['hand_R'].matrix.translation; place(u, f, 'sword', (h.x - .02, h.y - .07, .035 + .03 * (f == 26)), (0, .927, .42))
    settle(u, ['knot'], 48)
U.finish(actions=[('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)], hit=10, ability_hit=12, light=3300)
