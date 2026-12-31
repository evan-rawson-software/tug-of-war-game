"""Nereza Deepcaller, Ink Legend: a wave that stood up and looked at you. A witch from the floor of the sea: tall, narrow to the knee, and there her robe (the side's colour) breaks into arms that feel their way
over the ground; a hard, beautiful, grey-violet face under a crown of coral, webbed fins for ears, the hollow of a great shell behind her head, and hair that streams up and to one side as if she had never left the
water. Her one great thing: the crook, a whale's rib bent like a breaking wave round a black pearl. One sleeve, one bare arm in gold; the arms of what serves her stand up out of the ground behind her.
Tidefolk, Shadow, Gold, a caster. Bones and clips are Morthen's for now (he glides too), with bones of her own for the hair (h1 to h3) and the great arms (a1.., b1.., c1..), which move() keys on top of his clips.
crook() and the great arms are drawn by functions, so that the Drowned Gate (buildings/n_nereza.py) wears the same."""
import os, sys; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_h, '..'), _h]
from race_tidefolk_ink import *
import morthen_coldgrave as MC
SLUG = 'nereza_deepcaller'; SD = MC.SD; SH, ELB, GR, HND, LM, SM_ = MC.SH, MC.ELB, MC.GR, MC.HND, MC.LM, None
HC = V((0, -.045, 2.030)); K_ = 1.08; HM = at(HC, (.02, 0, 0), K_); hp = lambda *p: HM @ V(p); YAW = -.62; Z0 = 1.245
PC = V((-.115, 0, 1.110)); PR_ = .116          # the pearl, in the crook's space

# ------------------------------------------------------------------ the crook: the grip at the origin, z up, its face to -y
def crook(foot=1.17, full=True):
    N = V((0, -1, 0)); P = [(.012, 0, -foot), (-.020, 0, -foot * .66), (.022, 0, -foot * .30), (-.004, 0, 0), (.018, 0, .30), (-.030, 0, .56), (-.185, 0, .74), (-.330, 0, .92), (-.362, 0, 1.14), (-.250, 0, 1.335), (-.040, 0, 1.365), (.105, 0, 1.240), (.110, 0, 1.060), (.010, 0, .945), (-.065, 0, .950)]
    R = [.004, .024, .027, .025, .028, .036, .046, .054, .054, .050, .043, .035, .027, .016, 0]; Q = tentacle(P, R, N, 32 if full else 22, 7, 'own', 'ownD', None, ink=1.4, flip=-1, k=2.6)
    for i, (t, L) in enumerate(((.535, .10), (.60, .15), (.665, .19), (.73, .17), (.79, .11))):          # what is left of a fin runs over its back: the wave's foam
        j = int(t * (len(Q) - 1)); d = (Q[j + 1] - Q[j - 1]).normalized(); o = (Q[j] - PC).normalized(); keep(leaf([Q[j] - d * .03 + o * .02, Q[j] + o * (.045 + L * .35) + d * L * .30, Q[j] + o * (.045 + L * .62) + d * L * 1.0], [.040, .032, 0], .5, N, 5, 'own', .9, 40, half='ownD'), 2)
    for z, w in ((-.62, .034), (-.105, .033), (.105, .034), (.50, .042), (.66, .048)):
        j = min(range(len(Q)), key=lambda i: abs(Q[i].z - z) + (9 if i > len(Q) * .6 else 0)); M = frame(Q[j], Q[j + 1] - Q[j - 1], (0, -1, 0)); h = .5 if abs(z) < .2 else 1.; keep(T(loft([[M @ q for q in ring((0, 0, dz * h), w * k, None, 7)] for dz, k in ((-.034, .70), (-.018, 1.04), (.018, 1.04), (.034, .70))], smooth=20), 'metal', .7), 1.6)
    pearl(PC, PR_, [(1, .10, 0), (-1, .25, 0), (.0, 1, 0)], (.80, -.60, .30), base=(-.35, .1, -1), claw=1.15, n=11); b = V((-.215, 0, .785)); keep(leaf([b, PC - UP * PR_ * 1.35 - XX * .045, PC - UP * PR_ * .9 - XX * .02], [.046, .038, .014], .9, N, 5, 'metal', .8, 40), 2)
    if full:
        for p, n, r in (((.002, -.030, .20), (-.3, -1, .1), .015), ((.030, -.024, .27), (.4, -1, 0), .011)): barnacle(p, n, r)
def wisps(k=1.):
    """The light that comes off the pearl: hooks of it, round the crook."""
    for a, L, w, s in ((1.25, .34, .040, -1), (.60, .26, .034, 1), (2.2, .26, .032, -1), (-.5, .18, .026, -1)):
        d = V((C(a), 0, S(a))); x = V((-S(a), 0, C(a))) * s; b = PC + d * PR_ * .95; leaf([b, b + d * L * .30 + x * .035, b + d * L * .62 - x * .030, b + d * L * .95 + x * .05], [w * .7, w, w * .62, 0], .32, (0, -1, 0), 9, 'glow', .8, 60)

# ------------------------------------------------------------------ the great arms behind her: (points, radii, which side the suckers are)
ARMS = {'a': ([(.36, .50, -.06), (.52, .56, .34), (.70, .50, .80), (.66, .42, 1.26), (.74, .36, 1.62), (.95, .32, 1.76), (1.07, .32, 1.62), (1.00, .32, 1.49), (.92, .32, 1.55)], [.135, .125, .108, .088, .070, .052, .037, .022, 0], 1),
        'b': ([(-.30, .54, -.06), (-.50, .62, .26), (-.74, .58, .62), (-.78, .48, 1.00), (-.94, .42, 1.26), (-1.12, .40, 1.22), (-1.12, .40, 1.08), (-1.03, .40, 1.09)], [.115, .106, .090, .072, .053, .036, .021, 0], -1),
        'c': ([(.12, .84, -.06), (.10, .98, .26), (.18, .96, .62), (.36, .88, .82), (.50, .84, .72), (.44, .84, .60)], [.100, .090, .070, .048, .027, 0], 1)}
CUTS = (.0, .27, .50, .70)
def armpts(k): P = spline(ARMS[k][0], 41); return [P[int(c * 40)] for c in CUTS]
def splash(c, r, n=5, seed=0, h=.16):
    """Where an arm comes up: black water, and foam thrown out of it."""
    c = V(c); g = random.Random(seed)
    for i in range(n): a = 2 * pi * (i + g.uniform(-.2, .2)) / n + seed; d = V((C(a), S(a), 0)); t = V((-S(a), C(a), 0)); L = h * g.uniform(.75, 1.25); keep(leaf([c + d * r * .85 - t * .05, c + d * r * 1.10 + UP * L * .55, c + d * r * 1.38 + UP * L * .95 + t * .05, c + d * r * 1.62 + UP * L * .72 + t * .09], [.050, .046, .026, 0], .4, d + UP * .4, 0, 'leaf', .8, 40), 1.4)

HB = [hp(.0, .07, .10), hp(.16, .20, .28), hp(.40, .26, .42)]
def bones(B=None):
    P = dict(MC.bones()); P['head'] = ('chest', (0, -.010, 1.865)); P['jaw'] = ('head', tuple(hp(0, -.02, -.06))); P['crown'] = ('head', tuple(hp(0, 0, .08))); P['key'] = ('chestB', (0, -.135, 1.60)); P['collar'] = ('chestB', (0, .085, 1.72))
    W = at(GR, (0, 0, YAW)); P['tip'] = ('staff', tuple(W @ PC)); P['load'] = ('root', tuple(W @ (PC + UP * .02))); P['h1'] = ('head', tuple(HB[0])); P['h2'] = ('h1', tuple(HB[1])); P['h3'] = ('h2', tuple(HB[2]))
    for k in ARMS:
        for i, p in enumerate(armpts(k)): P[f'{k}t{i}'] = ('root' if i == 0 else f'{k}t{i - 1}', tuple(p))
    return P
def armw(k):
    def w(t): i = max(j for j in range(4) if t >= CUTS[j] - 1e-6); q = sm(CUTS[i] + .06, (CUTS[i + 1] if i < 3 else 2.) + .02, t) if i < 3 else 0; return {f'{k}t{i}': 1 - q, f'{k}t{i + 1}': q} if q > 0 else {f'{k}t{i}': 1.}
    return w
def hairw(t): a, b = sm(.10, .42, t), sm(.45, .80, t); return {'h1': 1 - a, 'h2': a * (1 - b), 'h3': a * b}

def face():
    sk = [(0, -.076, -.150, .012, .011, .012), (0, -.068, -.142, .028, .024, .030, .003), (0, -.050, -.116, .048, .045, .055, .005), (0, -.030, -.080, .067, .064, .085, .007), (0, -.011, -.038, .083, .083, .110, .005), (0, .0, .006, .085, .086, .118, .003),
          (0, .0, .045, .087, .096, .122, .003), (0, .004, .085, .080, .090, .115), (0, .010, .118, .056, .062, .085), (0, .014, .134, .018, .02, .03)]
    hd = T(loft(rings(sk, 14, 1.92), smooth=50), 'skin', .9, back=('hair', lambda p: p.center.y > .030 and p.center.z > -.06 or p.center.z > .096)); on = on_parts([hd]); P = lambda x, z, l=0.: V((x, on(x, z) + .008 - l, z))
    for s in (-1, 1):
        N = (s * .5, -1, 0)
        leaf([P(s * .012, -.012, .001), P(s * .030, .000, .003), P(s * .058, .010, .003), P(s * .087, .025, .001)], [.004, .0215, .0205, .001], .22, N, 0, 'ink', 0)                    # a great dark eye, drawn out to the temple
        leaf([P(s * .022, -.010, .006), P(s * .046, .0005, .0080), P(s * .071, .010, .0055)], [.002, .0155, .001], .30, N, 0, 'glow', 0); leaf([P(s * .0445, .0120, .0125), P(s * .0435, -.011, .0125)], [.0050, .0036], .4, N, 0, 'ink', 0); leaf([P(s * .032, .0045, .0135), P(s * .037, .0080, .0135)], [.0026, .0036], .5, N, 0, 'mark', 0)
        leaf([P(s * .010, .002, .008), P(s * .034, .0185, .015), P(s * .062, .0260, .010), P(s * .086, .034, .003)], [.003, .0055, .0055, 0], .5, N, 0, 'ink', 0)
        leaf([P(s * .012, .037, .007), P(s * .034, .054, .010), P(s * .060, .067, .007), P(s * .084, .062, .002)], [.0050, .0070, .0052, 0], .5, N, 0, 'ink', 0)                         # brows that never came down from being obeyed
        leaf([P(s * .080, -.034, .001), P(s * .062, -.060, .002), P(s * .036, -.100, .001)], [0, .0092, .0], .3, (s, -1, 0), 0, 'skinD', 0)
        for j, (x, z) in enumerate(((.060, -.020), (.072, -.012), (.050, -.031))): leaf([P(s * (x - .006), z - .004, .002), P(s * x, z, .004), P(s * (x + .006), z + .004, .002)], [0, .0042 - .0006 * j, 0], .5, N, 0, 'leaf', 0)     # three scales that shine under the eye
    leaf([P(0, .030, .002), P(0, -.012, .013), P(0, -.044, .027), P(0, -.057, .005)], [.0065, .0070, .0110, .005], .9, (0, -1, 0), 0, 'skin', .3, 40)
    leaf([P(.010, -.002, .003), P(.013, -.034, .009), P(.012, -.052, .008), P(.002, -.061, .006)], [.001, .0048, .0052, .001], .4, (.5, -1, 0), 0, 'skinD', 0); leaf([P(-.010, -.057, .008), P(0, -.061, .010), P(.010, -.057, .008)], [0, .0035, 0], .5, (0, -1, -.4), 0, 'ink', 0)
    leaf([P(-.029, -.088, .002), P(-.010, -.081, .007), P(0, -.084, .007), P(.010, -.081, .007), P(.029, -.088, .002)], [0, .0085, .0066, .0085, 0], .6, (0, -1, .3), 0, 'ownD', 0); leaf([P(-.018, -.097, .004), P(0, -.101, .009), P(.018, -.097, .004)], [0, .0105, 0], .6, (0, -1, -.2), 0, 'ownD', 0)
    leaf([P(-.033, -.0915, .003), P(-.010, -.0905, .008), P(0, -.0898, .009), P(.010, -.0905, .008), P(.033, -.0915, .003)], [0, .0028, .0032, .0028, 0], .5, (0, -1, 0), 0, 'ink', 0); leaf([P(-.005, -.086, .0145), P(.006, -.0995, .0155)], [.0010, .0035], .5, (0, -1, 0), 0, 'skin', 0)
    return on

def crown_():
    """Coral on a gold band; fins for ears."""
    keep(hoop((0, .006, .078), (1, 0, 0), (0, 1, -.10), .099, .116, .008, .021, 'metal', .8, 16), 1.6)
    keep(leaf([(0, -.104, .020), (0, -.128, .074), (0, -.120, .150)], [0, .030, 0], .5, (0, -1, .1), 0, 'metal', .8), 1.5); leaf([(0, -.126, .048), (0, -.143, .074), (0, -.132, .104)], [0, .0125, 0], .7, (0, -1, .1), 0, 'glow', .3)
    for a, L, w, f in ((.0, .23, .019, ((.40, 1, .50), (.58, -1, .42))), (.62, .30, .021, ((.36, 1, .52), (.60, -1, .40))), (-.62, .22, .019, ((.38, -1, .55), (.62, 1, .36))), (1.25, .24, .020, ((.42, 1, .50),)), (-1.25, .19, .018, ((.45, -1, .55),))):
        b = V((S(a) * .094, -C(a) * .104, .092)); d = V((S(a) * .62, -C(a) * .10 + .10, 1)); coral(b, d, L, w, (S(a) * .5, -1, .1), 'own', .8, f, .10 if a >= 0 else -.10)
    for s, k in ((-1, .92), (1, 1.05)):
        b = V((s * .084, .012, -.020)); A = [b + V((0, .004, .046)), b + V((s * .004, 0, .018)), b + V((s * .004, 0, -.012)), b + V((0, .004, -.040))]; T_ = [V((s * .125, .115, .175)), V((s * .200, .115, .075)), V((s * .190, .095, -.040)), V((s * .120, .070, -.110))]; fin(A, [b + t * k for t in T_], 'leaf', 'own', (s * .35, -1, 0), .9, .30, .0095)
        ball_ = T(ball(.020, b + V((s * .006, -.012, .002)), (1, 1, 1.5), 7, 5), 'metal', .5); detail(leaf([b + V((s * .012, -.022, -.03)), b + V((s * .016, -.024, -.066)), b + V((s * .014, -.022, -.100))], [.004, .012, 0], .7, (s * .4, -1, 0), 0, 'metal', .5))

def build():
    U = InkUnit(SLUG, lambda B: bones(), old='storm_tyrant', tier=2); U.element = 'Shadow'; tide_palette(U); H = U.H; bn = lambda b: U.use('base', b)
    TW = lambda c: (lambda a, b: {'hipsB': 1 - a, 'spineB': a * (1 - b), 'chestB': a * b})(sm(1.24, 1.33, c.z), sm(1.36, 1.50, c.z))
    # ---------------- the body: dark scales up to the throat, over it one wrap of the side's colour from the right shoulder to the left hip
    prof = [(1.19, .118, .098, .108), (1.25, .096, .080, .090), (1.33, .076, .068, .076), (1.42, .092, .088, .084), (1.51, .118, .122, .098), (1.575, .134, .134, .104), (1.65, .148, .112, .104), (1.72, .150, .082, .092), (1.775, .098, .062, .070), (1.80, .050, .046, .052)]
    bn('chestB'); to = T(loft([kr((0, .010, z), rx, yf, yb, .003, 14, 0, 2.1) for z, rx, yf, yb in prof], smooth=50), 'cloth', 1.1); U.soft(to, TW)
    def on_b(a, z, k=1.06):
        i = next((j for j in range(len(prof) - 1) if prof[j + 1][0] >= z), len(prof) - 2); t = clamp((z - prof[i][0]) / (prof[i + 1][0] - prof[i][0])); rx, yf, yb = (mix(prof[i][j], prof[i + 1][j], t) * k for j in (1, 2, 3)); return V((S(a) * rx, .010 - C(a) * (yf if C(a) > 0 else yb), z))
    wr = [(-1.45, 1.765, 1.60), (-1.0, 1.755, 1.56), (-.55, 1.715, 1.50), (-.1, 1.660, 1.43), (.35, 1.590, 1.36), (.80, 1.490, 1.29), (1.25, 1.390, 1.235)]          # angle, upper edge, lower edge
    def wrap(u, v): x = u * 6; i = min(5, int(x)); t = x - i; a, z1, z0 = (mix(wr[i][j], wr[i + 1][j], t) for j in range(3)); return on_b(a, mix(z1, z0, v), 1.10)
    o = keep(sheet(wrap, 9, 4, .010, 'field', 'ink', 1.1, 50, ref=(0, .01, 1.5)), 1.6); U.soft(o, TW); E = [wrap(i / 8, 0) for i in range(9)]; U.soft(loop(E, .012, .010, 'metal', .7, nrm=lambda i, p: p - V((0, .01, p.z - .03))), TW); E = [wrap(i / 8, 1) for i in range(9)]; U.soft(loop(E, .008, .007, 'metal', .6, nrm=lambda i, p: p - V((0, .01, p.z))), TW)
    for v in (.38, .68): U.soft(detail(leaf([wrap(u, v + .10 * S(u * pi)) + V((0, -.006, 0)) for u in (.12, .4, .7, .92)], [0, .006, .006, 0], .4, (0, -1, 0), 0, 'lining', 0)), TW)
    for a0, z0 in ((.55, 1.655), (.95, 1.61), (.95, 1.69), (.30, 1.71), (-.62, 1.40), (-.95, 1.46), (-.95, 1.37), (-.30, 1.355)): p, q, r = on_b(a0, z0 + .026, 1.01), on_b(a0, z0, 1.045), on_b(a0, z0 - .034, 1.02); U.soft(detail(leaf([p, q, r], [.018, .026, 0], .25, q - V((0, .01, z0)), 0, 'hide', .5)), TW)
    bn('chestB'); T(tube([(0, .010, 1.76), (0, -.008, 1.84), hp(0, .015, -.075)], [.052, .040, .039], 9, 4), 'skin', .7)
    for z, r in ((1.800, .056), (1.828, .049), (1.854, .044)): M_ = frame((0, .004 - (z - 1.8) * .3, z), (0, -.18, 1), (0, -1, 0)); T(loft([[M_ @ q for q in kr((0, 0, h), r * k, r * k, r * k, .004, 9)] for h, k in ((-.011, .92), (-.005, 1.08), (.005, 1.08), (.011, .92))], smooth=20), 'metal', .5)
    bn('key'); k_ = H['key']; keep(leaf([k_ + V((0, -.006, .155)), k_ + V((0, -.030, .10)), k_ + V((0, -.030, .035))], [.030, .046, 0], .4, (0, -1, .2), 0, 'metal', .7), 1.4); leaf([k_ + V((0, -.030, .135)), k_ + V((0, -.047, .102)), k_ + V((0, -.046, .070))], [0, .017, 0], .6, (0, -1, .2), 0, 'glow', .4)
    # the belt: gold, and a small shell for its clasp
    bn('hipsB'); T(loft([kr((0, .010, z), rx, yf, yb, k, 14) for z, rx, yf, yb, k in ((1.196, .118, .100, .110, 0), (1.204, .134, .114, .124, .006), (1.244, .110, .096, .104, .006), (1.252, .094, .080, .088, 0))], smooth=25), 'metal', .9)
    scallop(frame((0, -.118, 1.165), (0, -.10, 1), (0, 1, .1)) @ Matrix.Rotation(pi, 4, 'Z') if False else frame((0, -.122, 1.165), (0, .05, 1), (0, -1, 0)), .125, 4, 2.3, -.12, .030, 'own', 'ink', 'metal', 2, r0=.12, ink=.8, rimw=.007); leaf([(0, -.128, 1.180), (0, -.146, 1.150), (0, -.140, 1.075)], [.018, .026, 0], .6, (0, -1, 0), 0, 'metal', .7)

    # ---------------- the robe: close down to the knee, then it breaks like a wave, and each fold goes on as an arm
    NF = 8; NU = 2 * NF; A0 = .20; RT = [(0, .112), (.12, .158), (.34, .172), (.60, .160), (.80, .196), (1.0, .285), (1.2, .40)]
    def rr(t): i = next((j for j in range(len(RT) - 1) if RT[j + 1][0] >= t), len(RT) - 2); q = clamp((t - RT[i][0]) / (RT[i + 1][0] - RT[i][0])); return mix(RT[i][1], RT[i + 1][1], q * q * (3 - 2 * q) if i > 2 else q)
    yc = lambda z: .012 + .045 * clamp((Z0 - z) / 1.2) ** 1.5
    LEN = [1.00, 1.03, .98, 1.05, 1.04, 1.0, 1.02, .98]; VAL = [.70, .74, .70, .76, .78, .76, .71, .74, .70]
    def robe(u, v):
        x = u * NU; i = min(NU - 1, int(x + 1e-6)); lt = lambda j: LEN[j // 2] if j % 2 else VAL[j // 2]; L = mix(lt(i), lt(i + 1), x - i); t = v * L; a = mix(A0, 2 * pi - A0, u); w = 1 if round(x) % 2 else -1; k = 1 + w * (.020 + .14 * sm(.35, 1., t)); r = rr(t) * k; z = Z0 - t
        return V((S(a) * r * 1.02, yc(z) - C(a) * r * .90 + .10 * max(0, -C(a)) * t * t, z))
    def RW(c):
        a = math.atan2(c.x, -(c.y - yc(c.z))); b = abs(a); sd = 'L' if a > 0 else 'R'; s1, s2 = sm(1.19, .98, c.z), sm(.86, .42, c.z); side = sm(.45, 1.35, b) * (1 - sm(1.75, 2.75, b)); bk = sm(1.75, 2.75, b); fr = 1 - sm(.45, 1.35, b); o = {'hipsB': 1 - s1}
        for n_, k in (('rF', fr), ('r' + sd, side), ('rB', bk)):
            if k > .001: o[n_ + '1'] = k * s1 * (1 - s2); o[n_ + '2'] = k * s1 * s2
        return dict(sorted(o.items(), key=lambda q: -q[1])[:4])
    bn('hipsB'); rb = keep(sheet(robe, NU, 7, .013, 'team', 'lining', 1.5, 26, ref=None), 2.2); U.soft(rb, RW)
    T(loft([kr((0, yc(z), z), r, r * .88, r * .88, 0, 10) for z, r in ((1.21, .085), (1.05, .135), (.75, .135), (.48, .140), (.36, .15), (.34, .02))], smooth=50), 'cloth', .8); U.soft(F.new[-1], RW)        # what is under it: black
    for j in range(2, NU, 2):       # the shadow in the valleys
        P = [robe(j / NU, v) for v in (.22, .60, .98)]; o = leaf([p + (p - V((0, yc(p.z), p.z))).normalized() * .006 for p in P], [0, .011, .017], .4, P[1] - V((0, yc(P[1].z), P[1].z)), 0, 'lining', 0); o['freev'] = [clamp((Z0 - v.co.z) / 1.1) for v in o.data.vertices]; U.soft(o, RW); detail(o)
    TIP = [(.30, .10, 1), (.24, -.05, -1), (.34, .08, 1), (.26, .10, 1), (.30, -.10, -1), (.24, -.08, -1), (.36, -.06, -1), (.28, .06, 1)]
    for i in range(NF):
        u = (2 * i + 1) / NU; p0, p1, p2 = robe(u, .74), robe(u, .90), robe(u, 1.); o_ = V((p2.x, p2.y - yc(p2.z), 0)).normalized(); t_ = V((-o_.y, o_.x, 0)); L, sw, s = TIP[i]; g = p2 + o_ * .115 + t_ * sw * .4; g.z = .060; e = p2 + o_ * (.115 + L * .55) + t_ * sw; e.z = .048; up1 = e + o_ * L * .36 + UP * .070; up2 = e + o_ * L * .28 + UP * .150; up3 = e + o_ * L * .08 + UP * .135
        n1 = len(F.new); w_ = lambda t: {}; tentacle([p0 + o_ * -.018, p1 + o_ * .004, p2 + o_ * .006, g, e, up1, up2, up3], [.030, .052, .060, .056, .043, .029, .017, 0], t_, 11, 6, 'team', 'lining', 'bone', 1.9, 1.2, .46, .88, -1, 2., two=False, sk=.55); [U.soft(o, RW) for o in F.new[n1:]]
        for o in F.new[n1:n1 + 1]: o['freev'] = [0.] * len(o.data.vertices)
    for s in (0, 1): E = [robe(s, v) + V((0, -.006, 0)) for v in (.0, .25, .5, .75, 1.)]; U.soft(loop(E, [.012] * 5 and .013, .010, 'metal', .6, nrm=lambda i, p: (0, -1, 0)), RW)

    # ---------------- the cloak: from under the shell down her back, cut into four long tongues
    PTH = spline([V((0, .115, 1.735)), V((0, .200, 1.42)), V((0, .275, 1.00)), V((0, .400, .56)), V((0, .640, .215)), V((0, .93, .075))], 61); NC = 8; TL = [.74, .96, .66, 1., .64, .92, .68, .98, .74]
    def train(u, v):
        a = u * 2 - 1; i = round(u * NC); w = 1 if i % 2 else -1; k = min(v * TL[i], 1) * 60; j = min(59, int(k)); c = PTH[j].lerp(PTH[j + 1], k - j); t = k / 60; tn = (PTH[min(60, j + 1)] - PTH[max(0, j - 1)]).normalized(); nr = tn.cross(XX); nr = nr if nr.y > 0 or nr.z > 0 else -nr
        hw = .150 + .16 * t + .12 * t ** 3; q = c + XX * a * hw + nr * (w * (.012 + .034 * t)) - nr * abs(a) ** 2.4 * (.075 * (1 - t)); q.z = max(q.z + .05 * abs(a) ** 3 * t, .040); return q
    CW = lambda c: (lambda a, b, d, e: dict(sorted({'chest': 1 - a, 'c1': a * (1 - b), 'c2': a * b * (1 - d), 'c3': a * b * d * (1 - e), 'c4': a * b * d * e}.items(), key=lambda q: -q[1])[:4]))(sm(1.75, 1.60, c.z), sm(1.42, 1.02, c.z), sm(.92, .46, c.z), sm(.42, .90, c.y) * (c.z < .5))
    bn('c1'); tr = keep(sheet(train, NC, 9, .012, 'team', 'lining', 1.6, 26, ref=(0, -.3, 1.1)), 2.4); U.soft(tr, CW)
    for i in range(1, NC, 2):
        p, q = train(i / NC, 1.), train(i / NC, .86); d = (p - q).normalized(); s = 1 if i > 4 else -1; f = V((d.x, d.y, 0)).normalized(); x = V((f.y, -f.x, 0)) * s; g = p + f * .10; g.z = .045; n1 = len(F.new)
        tentacle([q - d * .02, p - d * .01, g, g + f * .11 + x * .05 + UP * .005, g + f * .14 + x * .15 + UP * .03, g + f * .06 + x * .19 + UP * .045], [.030, .050, .044, .032, .018, 0], (0, .15, 1), 9, 5, 'team', 'lining', None, ink=1.2, k=2.); [U.soft(o, CW) for o in F.new[n1:]]

    # ---------------- the shell behind her head
    bn('collar'); scallop(frame((.012, .125, 1.665), (.06, .26, 1), (.05, -1, .22)), .490, 6, 2.60, .24, .034, 'own', 'flesh', 'metal', 4, lop=.16, r0=.16, rimw=.0135, ink=1.4)
    bn('chestB'); T(loft([kr((0, .025, z), rx, y, y * 1.15, 0, 14) for z, rx, y in ((1.715, .162, .092), (1.745, .172, .100), (1.778, .120, .080), (1.790, .088, .064))], smooth=25), 'cloth', .9)

    # ---------------- arms: the right in a wide sleeve, with a shell on the shoulder; the left bare, in gold
    for s, sd in SD:
        sh_, e, w = SH[s] + V((s * -.022, 0, 0)), ELB[s], HND[s]; d = (e - sh_).normalized(); fd = (w - e).normalized(); up = (UP - fd * fd.z).normalized(); X = fd.cross(up); bare = s > 0; sk = 'skin' if bare else 'field'
        bn('arm' + sd); keep(limb(sh_ - d * .035, e, [(0, .040), (.10, .056), (.34, .052), (.75, .040), (1.03, .038)] if bare else [(0, .046), (.10, .064), (.4, .062), (.8, .060), (1.03, .062)], sk, 9, 1.), 1.4)
        if bare:
            for t, r in ((.42, .054), (.52, .051)): limb(sh_.lerp(e, t - .030), sh_.lerp(e, t + .030), [(0, r * .86), (.2, r * 1.10), (.8, r * 1.08), (1, r * .84)], 'metal', 9, .7, .1, up, 20)
            leaf([sh_.lerp(e, .36) + V((.045, -.030, .02)), sh_.lerp(e, .26) + V((.052, -.034, .02)), sh_.lerp(e, .12) + V((.040, -.03, .02))], [.020, .022, 0], .4, (.8, -.5, .3), 0, 'metal', .6)
            for a, L in ((-.5, .13), (.35, .16), (1.2, .12)): b = sh_ + V((.0, .0, .040)); dd = V((.9 * C(a * .6), S(a), -.75)); keep(leaf([b, b + V((dd.x, dd.y, .15)) * L * .5, b + dd * L], [.034, .036, 0], .3, V((dd.x, dd.y, .9)), 5, 'own', .8, 40, half='ownD'), 1.6)       # three plates of shell for a shoulder strap
        else:
            for k_, dz, R_ in ((0, .0, .215), (1, -.055, .185)): scallop(frame(sh_ + V((.050 - .040 * k_, .010, .078 + dz)), (-.86, -.04, -.12 - .42 * k_), (.10 + .1 * k_, -.10, -1)), R_, 4 - k_, 2.5 - .3 * k_, .30, .030, 'own', 'ink', 'metal', 3, r0=.20, rimw=.0105, ink=1.2 - .3 * k_)          # a scallop lies on it, a smaller one under that
        bn('fore' + sd); keep(limb(e - fd * .015, w, [(0, .036), (.10, .042), (.38, .039), (.80, .028), (1.02, .025)], 'skin' if bare else 'skin', 9, .9), 1.4)
        if bare:
            T(loft([[p for p in kr((0, 0, 0), 0, 0)]][:0] or [[e.lerp(w, t) + (X * C(a) + up * S(a)) * r for a in [2 * pi * i / 9 for i in range(9)]] for t, r in ((.44, .032), (.47, .043), (.78, .037), (.90, .040), (.93, .029))], smooth=25), 'metal', .9); leaf([e.lerp(w, .46) + up * .036, e.lerp(w, .30) + up * .050, e.lerp(w, .02) + up * .064], [.030, .034, 0], .4, up, 5, 'metal', .8, 40); leaf([e.lerp(w, .52) + up * .045, e.lerp(w, .66) + up * .047, e.lerp(w, .82) + up * .045], [0, .013, 0], .6, up, 0, 'glow', .3)
        else:
            T(ball(.060, e, 1, 8, 6), 'field', .8)
            def slv(u, v):
                i = round(u * 12) % 12; k = 1 if i % 2 else -1; q = 2 * pi * u; c = C(q); r = mix(.060, .108, v ** .8); lo = max(0, -c) ** 1.3; p = e.lerp(w, mix(-.16, .84, v)); return p + X * S(q) * r * (1 - .45 * lo) + up * c * r + V((s * .03 * lo * v, .05 * lo * v, -lo * mix(.0, .54, v ** 1.1) * (1 + .10 * k * v)))
            SW = lambda c, e=e, w=w, fd=fd, sd=sd: (lambda k: {'fore' + sd: 1 - k, 'slv' + sd: k})(sm(.07, .24, e.lerp(w, clamp((c - e).dot(fd) / (w - e).length)).z - c.z))
            o = keep(sheet(slv, 12, 5, .012, 'team', 'ink', 1.4, 26, True, ref=e.lerp(w, .4)), 2.4); U.soft(o, SW); U.soft(loop([slv(i / 12, 1.) for i in range(12)], .012, .009, 'metal', .7, True, lambda i, p: (X * S(2 * pi * i / 12) + up * C(2 * pi * i / 12))), SW)
            for i, L, c_ in ((5, .15, 1), (7, .19, -1)): p = slv(i / 12, .97); n1 = len(F.new); tentacle([p + UP * .06, p - UP * .02, p + V((-.01, .03, -L * .6)), p + V((-.02, .05 + .03 * c_, -L)), p + V((-.03, .06 + .08 * c_, -L * .95))], [.012, .026, .022, .013, 0], (1, 0, 0), 8, 6, 'team', 'lining', None, ink=.9, k=1.6); [U.soft(o, SW) for o in F.new[n1:]]
    bn('hand_R'); GM = grip_frame(GR, (0, 0, 1), HND[-1] + V((.02, .12, .03))); fist(GM, -1, 'skin', 1.10, .027, 3)
    L_ = lambda o: MC.put(LM, o); bn('hand_L'); L_(T(loft([kr((0, 0, z), rx, y, y, .004, 9) for z, rx, y in ((-.04, .020, .019), (.0, .025, .021), (.045, .038, .020), (.086, .037, .014), (.094, .028, .008))], smooth=40), 'skin', .8)); L_(leaf([(-.022, .0, .004), (-.062, .022, .044), (-.074, .048, .090), (-.066, .072, .128)], [.013, .0145, .012, 0], .85, (0, -1, 0), 0, 'skin', .7, 40))
    for i, (x, sp, L) in enumerate(((-.030, -.15, .92), (-.010, -.04, 1.0), (.011, .08, .92), (.030, .22, .76))):
        d = V((S(sp), 0, C(sp))); c = lambda q: d * C(q) + YY * S(q); p0 = V((x, 0, .080)); p1 = p0 + c(-.10) * .092 * L + V((0, 0, .006)); p2 = p1 + c(.30) * .062 * L; p3 = p2 + c(.62) * .090 * L; sX = V((C(sp), 0, -S(sp)))
        bn('idx' if i == 0 else 'fin'); L_(leaf([p0 - d * .012, p0.lerp(p1, .5) - YY * .002, p1 + d * .003], [.0120, .0118, .0112], .9, -YY, 0, 'skin', .6, 45)); bn('idx2' if i == 0 else 'fin2'); L_(leaf([p1 - d * .004, p1.lerp(p2, .5), p2 + c(.6) * .004], [.0112, .0106, .0098], .9, sX, 0, 'skin', .6, 45)); L_(leaf([p2 - d * .004, p2.lerp(p3, .45), p3], [.0098, .0088, 0], .85, sX, 0, 'hide', .6, 45))
        if i in (1, 3): bn('fin'); q = p0.lerp(p1, .45); L_(limb(q - d * .009, q + d * .009, [(0, .010), (.2, .0165), (.8, .0165), (1, .010)], 'metal', 6, .4, .1, up=(0, -1, 0), smooth=0))
    bn('wisp'); wc = H['wisp']        # what the clips let come and go over her palm: a small whirl
    for a, L, w in ((0, .17, .034), (2.1, .13, .028), (4.2, .13, .028)): d = V((C(a), S(a), 0)); leaf([wc + d * .02 - UP * .05, wc + d * .045 + UP * L * .25, wc - d.cross(UP) * .045 + UP * L * .6, wc + d * .015 + UP * L], [0, w, w * .7, 0], .4, d, 7, 'glow', .7, 60)

    # ---------------- the head
    bn('head')
    with within(HM):
        face(); elf_cap(k=1.12, nu=16, nv=4, line=lambda a: mix(mix(.100, .040, sm(.15, .95, abs(a))), -.120, sm(1.35, 2.5, abs(a))) - .030 * max(0, 1 - abs(a) / .20) - .030 * max(0, 1 - abs(abs(a) - 1.10) / .22)); crown_()
        for s in (-1, 1): lock([(s * .080, -.060, .045), (s * .101, -.066, -.030), (s * .092, -.074, -.115), (s * .104, -.070, -.215), (s * .086, -.070, -.275)], [.010, .018, .015, .010, 0], (s, -.8, 0), spl=7)
    STR = [((-.045, .060, .100), (-.060, .17, .32), (.060, .24, .54), (.26, .25, .62), (.40, .22, .80), (.58, .20, .82), .056), ((.010, .085, .105), (.110, .21, .30), (.30, .28, .42), (.52, .30, .42), (.70, .27, .57), (.88, .25, .55), .060), ((.050, .075, .080), (.20, .18, .17), (.40, .24, .19), (.58, .25, .07), (.76, .23, .12), (.90, .22, .03), .052),
           ((.040, .100, .030), (.15, .24, .04), (.30, .31, -.05), (.42, .32, -.24), (.56, .30, -.30), (.62, .29, -.44), .046), ((-.050, .095, .060), (-.13, .25, .22), (-.06, .37, .46), (.06, .39, .72), (.03, .36, .92), (.16, .33, 1.05), .048)]
    for i, (a, b, c, d, e, f, r) in enumerate(STR):
        bn('h1'); Q = [hp(*q) for q in (a, b, c, d, e, f)]; tentacle(Q, [r * .8, r * 1.05, r * .95, r * .76, r * .48, 0], lambda t, i=i: (S(i * 1.3) * .25, -1, .15), 13, 5, 'hair', 'skinD', None, ink=1.1, flip=-1 if i in (1, 4) else 1, k=2.2, wt=hairw)
    # ---------------- the crook and its pearl
    bn('staff')
    with within(at(GR, (0, 0, YAW))): crook()
    bn('tip'); CP_ = H['tip']
    with within(at(GR, (0, 0, YAW))): wisps()
    # ---------------- the great arms
    for k, (P, R, fl) in ARMS.items(): bn(k + 't0'); tentacle(P, R, (0, -1, .10), 18 if k != 'c' else 12, 7, ink=1.7, flip=fl, wt=armw(k), first=.10, every=1.42); bn('root'); splash((P[0][0], P[0][1], 0), R[0], 3, 1 + ord(k) % 7, .17)
    # ---------------- worn
    U.use('W_0', 'c1'); p = train(.34, .30); MC.arrow_(p, V((-.35, 1, .35))); [U.soft(o, CW) for o in F.new[-3:]]
    U.use('W_0', 'at1'); q = spline(ARMS['a'][0], 41)[14]; MC.arrow_(q + V((0, -.06, 0)), V((-.3, -1, .4))); U.use('W_0', 'staff')
    with within(at(GR, (0, 0, YAW))): leaf([(-.355, -.050, 1.00), (-.335, -.054, 1.07), (-.365, -.054, 1.13), (-.345, -.050, 1.20)], [.002, .010, .009, 0], .4, (0, -1, 0), 0, 'ink', 0)
    # ---------------- the elements
    sc = lambda *k: Matrix.Diagonal((*k, 1)); PM = at(GR, (0, 0, YAW)); shd = [{'at': SH[s] + V((s * .035, .035, .070)), 's': s, 'k': .78, 'bone': 'arm' + sd} for s, sd in SD]; cr = {'at': hp(0, .045, .100), 'k': (.92, .86, .98), 'bone': 'crown'}
    rest = dict(weapon={'M': PM @ Matrix.Translation((0, 0, .02)) @ sc(1.9, 1.9, .60), 'bone': 'staff', 'blade': False}, sign={'at': (0, 0, .78), 'k': (.24, 1, .30), 'bone': 'rF1', 'on': [rb]}, back={'at': (0, .16, 1.60), 'k': .80}, feet={'k': .95})
    only = [U.element] if QUICK else ELEMENTS; U.kit(only=[e for e in only if e != 'Shadow'], crest=cr, shoulders=shd, **rest)
    if 'Shadow' in only: rest.pop('sign'); U.kit(only=['Shadow'], shoulders=[{**q, 'first': False} for q in shd], **rest)
    return U

# ------------------------------------------------------------------ the clips: Morthen's, with the hair and the great arms moving over them
def clips(U):
    import moves; g = U.old; acts = [(n, g['act_' + n], n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die') if 'act_' + n in g]; sl = U.slug; U.slug = 'morthen_coldgrave'
    try: acts, say = moves.own(U, acts, None, None)
    finally: U.slug = sl
    G = next(f for n, f, _ in acts if n == 'attack').__globals__; acts = [a for a in acts if a[0] in ('idle', 'walk', 'attack', 'attack2', 'ability', 'die')]
    pose, go, merge, Lo_, R_, sw = G['pose'], G['go'], G['merge'], G['Lo'], G['R'], G['smooth']
    def die(u):
        # the sea lets go of her: one jolt, then she goes down in her own robe as in a pool, folds over, and lies; the crook topples; what stood behind her sinks back
        n = 52; jolt = pose(.14, .14, lean=-.70, tw=.30, head=-.25, R_=(-.60, .02, 1.60), st=(-.30, .3, 0), L_=(.66, -.05, 1.86), lz=(.6, .2, .8), ly=(.3, .9, -.1), curl=(-.2, -.2), flame=1.6, fan=.30, tr=(.2, .1, .1, 0))
        lies = {'rF1': R_(-1.35), 'rB1': R_(1.35), 'rR1': R_(0, 1.35), 'rL1': R_(0, -1.35)}
        kneel = pose(-.92, .06, lean=.30, tw=.20, head=.20, R_=(-.46, -.34, 1.36), L_=(.42, -.40, 1.34), lz=(.3, -.7, -.3), curl=(.3, .3), flame=.3, tr=(.30, .10, -.10, -.20), **lies)
        down = pose(-1.04, .06, lean=.10, tw=.34, head=.30, look=.3, spine=R_(.75), chest=R_(.62), R_=(-.40, -.72, 1.13), L_=(.40, -.76, 1.13), lz=(.4, -.7, .06), ly=(.1, .2, 1), curl=(.3, .3), flame=.02, tr=(-.30, -.12, -.62, -.62), **lies)
        def after(f, P):
            k = sw(7, 18, f); P = dict(P)
            for b, s in (('rF1', (1, .22, .62)), ('rB1', (1, .20, .74)), ('rR1', (.22, 1, .66)), ('rL1', (.22, 1, .66)), ('slv_R', (1, 1, .40))): P[b] = {**P.get(b, {}), 's': tuple(mix(1, q, k) for q in s)}
            return P
        go(u, n, [(0, G['S0'], 'snap'), (4, jolt), (8, merge(jolt, {'hips': Lo_(0, .03, .02)}), 'in'), (17, kneel), (28, down), (31, merge(down, {'hips': Lo_(0, 0, .02)})), (35, down), (n, down)], after=after); G['toss'](u, n, [('staff', 9, 28, (-.62, -.42, .12), (PI_ / 2, 0, -1.15), .06, ((1, 0, 0), 0), .06)], hop=7)
    acts = [(n, die if n == 'die' else f, l) for n, f, l in acts]
    def live(name, fn, loop):
        def run(u):
            fn(u); scn = u.scn; end = int(u.ao.animation_data.action.frame_range[1]); pb = u.ao.pose.bones; hit = say['hit'] or 14
            for b in [k + 't' + str(i) for k in ARMS for i in range(4)] + ['h1', 'h2', 'h3']: pb[b].rotation_mode = 'XYZ'
            for f in range(end + 1):
                ph = TAU_ * f / end if loop else f / 24. * 2.2; m = 2 if name == 'idle' and end > 60 else 1
                for j, k in enumerate(ARMS):
                    for i in range(4):
                        a = (.045, .075, .10, .15)[i] * S(ph * m - .8 * i + 2.1 * j); x = (.03, .05, .06, .08)[i] * S(ph * m - .7 * i + 1.3 * j + 1); z = 0.; s = 1 if k != 'b' else -1
                        if name in ('attack', 'attack2', 'ability'):          # they draw back with her, and come over
                            back = sm(2, 10, f) * (1 - sm(hit - 3, hit, f)); go_ = sm(hit - 3, hit + 1, f) * (1 - sm(hit + 8, end, f)); x += (-.16 * back + (.24, .30, .34, .40)[i] * go_); a += .10 * s * back
                        q = pb[f'{k}t{i}']; q.rotation_euler = (x, a, z); q.keyframe_insert('rotation_euler', frame=f)
                    q = pb[f'{k}t0']; d = sm(5, 26, f) if name == 'die' else 0.; q.scale = (1 - .55 * d, 1 - .55 * d, 1 - .97 * d); q.location = V((0, 0, 0)); q.keyframe_insert('scale', frame=f)
                w = {'walk': -.30, 'attack': .0}.get(name, 0.)
                for i, b in enumerate(('h1', 'h2', 'h3')):
                    e = S(ph * m - .9 * i); d = sm(10, 24, f) if name == 'die' else 0.; q = pb[b]; q.rotation_euler = (.04 * S(ph * m + i) + w * (.6 if i else .3) * -1 * .5 + d * .25, (.05, .09, .13)[i] * e + d * (.55, .30, .20)[i], .04 * S(ph * m - i)); q.keyframe_insert('rotation_euler', frame=f)
        return run
    return [(n, live(n, f, l), l) for n, f, l in acts], say
PI_, TAU_ = pi, 2 * pi

if __name__ == '__main__': U = build(); A, say = clips(U); U.finish(actions=A, hit=say['hit'], ability_hit=say['abilityHit'], light=5200)
