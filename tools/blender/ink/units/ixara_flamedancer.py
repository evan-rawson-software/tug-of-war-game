"""Ixara Flamedancer, Ink Legend: a dancer with two burning ring blades. The star of the Pyre Stage: always on the balls of her feet, in one long S from the pointed toe to the whip of black hair bound high on her head;
a ring blade as wide as her body in each hand, held out like wings, long ribbons from both arms and a skirt of pointed petals in her side's colour that stand out like a wheel when she turns. Gold, a hero.
Dusky violet skin, neat horns with gold rings, kohl round hard bright eyes and a smile that dares you. The rings, a horn's mask and the flames' shapes are drawn by functions, so that the Pyre Stage (buildings/n_ixara.py) is hung with the same things.
Her clips are moves/ixara_flamedancer.py; the ring in her right hand is the bone `loop`, where her shots leave from."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
SKINS = dict(skin=('#b07a9e', '#774870', '#361c40'), skinD=('#5c3458', '#3a2040', '#1a0f22'), hair=('#46304e', '#2a1a33', '#110a17'), own=('#4a3557', '#2e2039', '#130c1a'), ownD=('#33243f', '#20162a', '#0e0914'),
             bone=('#f1e2c8', '#b99f92', '#54404f'), hide=('#3f2c4c', '#281b33', '#110b18'))
nz = lambda *v: V(v).normalized()

# ------------------------------------------------------------------ small tools
def put(M, o):
    for q in aslist(o): q.data.transform(M); q.data.update()
    return o
class within:
    """with within(M): what is made inside is drawn in M's own space, then set in place."""
    def __init__(self, M): self.M = M
    def __enter__(self): self.n = len(F.new); return self
    def __exit__(self, *a):
        for o in F.new[self.n:]: o.data.transform(self.M); o.data.update()
def paint(o, fn):
    """Another palette slot for some faces: fn(centre, normal) -> slot or None."""
    uv = o.data.uv_layers['UV'].data
    for p in o.data.polygons:
        k = fn(p.center, p.normal)
        if k:
            for l in p.loop_indices: uv[l].uv = ((PAL[k] + .5) / NPAL, uv[l].uv[1])
    return o
def joints(U, o, bones, r):
    """One skin over a chain of bones, bending only near the joints (within r of each)."""
    H = [U.H[b] for b in bones]; J = []
    for i in range(1, len(bones)): a = (H[i] - H[i - 1]).normalized(); b = (H[i + 1] - H[i]).normalized() if i + 1 < len(H) else a; J.append((H[i], (a + b).normalized(), r[i - 1]))
    def w(co):
        out = {bones[0]: 1.}
        for i, (p, d, q) in enumerate(J): t = sm(-q, q, (co - p).dot(d)); out[bones[i + 1]] = out[bones[i]] * t; out[bones[i]] *= 1 - t
        return out
    for q in aslist(o): F.wts[q.name] = w
    return o
def sweep(P, rs, pal='skin', up=(0, -1, 0), keel=.12, n=10, ink=1., smooth=48, spl=0, back=None, p=2.0):
    """A limb, a horn or a tail along points P: keeled sections, the keel toward `up`. rs: radius or (side, front, back)."""
    rs = [r if hasattr(r, '__len__') else (r, r, r) for r in rs]
    if spl: P = spline(P, spl); rs = list(zip(*[spline([r[i] for r in rs], spl) for i in range(3)]))
    P = [V(q) for q in P]; out = []; m = len(P)
    for i, c in enumerate(P):
        t = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); u = V(up(c) if callable(up) else up); u = u if abs(u.normalized().dot(t)) < .97 else V((.02, .05, 1))
        M = frame(c, t, u); a, b, d = [max(q, 2e-4) for q in rs[i]]; out.append([M @ q for q in kr((0, 0, 0), a, b, d, keel * b, n, p=p)])
    return T(loft(out, smooth=smooth), pal, ink, back)
def band(P, w, d, pal='metal', ink=.6, closed=False, nrm=None, smooth=30):
    """A strip with a ridge along the points P (a hem, a rim): w half width, d height; nrm(i, p) -> which way it faces."""
    P = [V(p) for p in P]; n = len(P); rs = []
    for i, p in enumerate(P):
        t = (P[(i + 1) % n if closed else min(i + 1, n - 1)] - P[i - 1 if closed or i else 0]).normalized(); m = V(nrm(i, p)); m = (m - t * m.dot(t)).normalized(); x = t.cross(m); W_ = w(i / max(1, n - 1)) if callable(w) else w
        rs.append([p + x * W_, p + m * d, p - x * W_, p - m * d * .5])
    return T(loft(rs, closed=closed, smooth=smooth), pal, ink)
def cuff(a, b, t, r, h, pal='metal', n=10, up=(0, -1, 0), ink=.7, keel=.1):
    """A flat gold ring round the bone a..b at t along it: radius r, half height h (metres)."""
    a, b = V(a), V(b); L = (b - a).length; e = h / L; return limb(a, b, [(t - e, r * .92), (t, r * 1.14), (t + e, r * .92)], pal, min(n, 7), ink, keel, up, 0)

# ------------------------------------------------------------------ the ring blade. Space: its middle at the origin, its face toward -y, the grip at the bottom (-z)
RO, RI, ECC, GRIP_R = .245, .186, .022, .205
def ring_pt(a, r, y=0., ez=0.): return V((S(a) * r, y, -C(a) * r + ez))          # a = 0: the grip
def ring_blade(M, s=1, k=1., full=True, teeth=6, pal='steel'):
    """s: which way its teeth sweep. A crescent closed to a ring: thin at the wrapped grip, a hand broad across from it; six teeth like licks of flame, a gold rim inside, light in the groove between."""
    n0 = len(F.new); n = 18 if full else 12; A0 = .40; A = [A0 + (2 * pi - 2 * A0) * i / (n - 1) for i in range(n)]
    rs = []
    for a in A: i_ = RI + ECC * -C(a) * -1; w = RO - i_; rs.append([ring_pt(a, RO), ring_pt(a, RO - w * .42, -.013), ring_pt(a, i_ + w * .16, -.010), ring_pt(a, i_ + w * .16, .010), ring_pt(a, RO - w * .42, .013)])
    keep(T(loft(rs, smooth=20), pal, 1.2), 2.6)
    rg = []
    for a in A: i_ = RI + ECC * C(a); rg.append([ring_pt(a, i_ + .020), ring_pt(a, i_ + .006, -.018), ring_pt(a, i_ - .008), ring_pt(a, i_ + .006, .018)])
    keep(T(loft(rg, smooth=25), 'metal', .8), 2.2)
    for sd in (-1, 1):          # light in the groove
        o = leaf([ring_pt(a, mix(RI + ECC * C(a) + .026, RO, .22), sd * .0115) for a in [1.05 + (2 * pi - 2.1) * i / 7 for i in range(8)]], [0] + [.0080] * 6 + [0], .35, (0, sd, 0), 0, 'glow', 0); (detail(o) if sd > 0 else None)
    keep(T(tube([ring_pt(a, GRIP_R) for a in (-.52, 0, .52)], [.017, .0215, .017], 5, 5, smooth=0), 'leather', .8), 1.8)
    for g in (-1, 1): a = g * .46; d = ring_pt(a, 1.); t = V((C(a) * g, 0, S(a) * g)); T(loft([[ring_pt(a, GRIP_R) + t * h + d * x + YY * y for x, y in ((.030 * q, 0), (0, .026 * q), (-.030 * q, 0), (0, -.026 * q))] for h, q in ((-.020, .8), (0, 1.15), (.028, .8))], smooth=0), 'metal', .7)
    for i in range(teeth):
        a = .92 + (2 * pi - 1.84) * (i + .5) / teeth; c = ring_pt(a, RO - .020); d = ring_pt(a, 1.); t = V((C(a), 0, S(a))) * s; L = .118 * (1.16 - .22 * abs((i + .5) / teeth * 2 - 1))
        keep(leaf([c - t * .060, c + d * L * .30 - t * .010, c + d * L * .72 + t * L * .30, c + d * L * .92 + t * L * 1.05], [.016, .034, .020, 0], .30, (0, -1, 0), 5, pal, .9, 0), 2.2)
    if M is not None: put(M @ Matrix.Scale(k, 4), F.new[n0:])
    return F.new[n0:]
def ring_growth(M, e, lv, s=1, k=1.):
    """What an element grows out of the rim: from level 1 (lv 0), 4 and 9. All of it swept back along the turn, like flames in the wind."""
    n0 = len(F.new); N = V((0, -1, 0))
    n, L, w = {0: (5, .155, .033), 1: (5, .200, .040), 2: (6, .290, .050)}[lv]
    for i in range(n):
        a = (1.02, .82, .70)[lv] + (2 * pi - 2 * (1.02, .82, .70)[lv]) * (i + (.5, .10, .62)[lv]) / (n if lv != 1 else n - .8); d = ring_pt(a, 1.); t = V((C(a), 0, S(a))) * s; c = ring_pt(a, RO - .025, (.0, .008, -.008)[lv]); f = 1.1 - .25 * (i % 2)
        if e == 'Fire': leaf([c - t * .03, c + d * L * .42 * f - t * L * .05, c + d * L * .62 * f + t * L * .55, c + d * L * .95 * f + t * L * 1.15 * f], [w * .6, w, w * .62, 0], .34, N, 5, 'el', .8, 60)
        if e == 'Frost': shard(c - d * .01, d + t * .75, L * 1.05 * f, w * .80, N)
        if e == 'Storm': bolt(c - d * .01, d * .75 + t * .9, d * .8 - t * .6, L * 1.30 * f, w * .85, N, 2, .22)
        if e == 'Earth': slab(c - d * .035, d + t * .3, L * .62 * f, w * 1.6, w * .95, N, 30 + i + 9 * lv, ink=.8)
        if e == 'Shadow': hook([c - t * .02, c + d * L * .60, c + d * L * .95 + t * L * .55, c + d * L * .55 + t * L * 1.15], w * .95, N, 7)
        if e == 'Light': wedge(c - d * .02, d + t * .25, L * 1.05 * f, w * .82, N)
        if e == 'Aether': prismo(c + d * (.075 + .045 * lv), d * .6 + t, L * .82, w * .95)
    if M is not None: put(M @ Matrix.Scale(k, 4), F.new[n0:])
    return F.new[n0:]

# ------------------------------------------------------------------ the head. Space: the middle of the skull at the origin, the face toward -y
def face(k=1.):
    """Long eyes in kohl, high cheekbones, a sharp chin, a crooked smile with a fang in it. Returns on(x, z): the y of the face there."""
    sk = [(0, -.080, -.150, .012, .010, .014, .002), (0, -.074, -.143, .025, .022, .030, .004), (0, -.057, -.122, .044, .041, .058, .007), (0, -.036, -.084, .064, .061, .088, .008), (0, -.014, -.040, .083, .080, .112, .006),
          (0, -.004, -.004, .0895, .087, .120, .004), (0, .0, .042, .088, .094, .124, .004), (0, .004, .084, .081, .089, .117), (0, .010, .118, .058, .063, .088), (0, .014, .134, .018, .02, .03)]
    hd = T(loft([kr((q[0], q[1], q[2]), q[3], q[4], q[5], q[6] if len(q) > 6 else 0, 16, 0, 1.92) for q in sk], smooth=48), 'skin', .9); on = on_parts([hd]); P = lambda x, z, l=0.: V((x, on(x, z) + .008 - l, z))
    for s in (-1, 1):
        N = (s * .5, -1, 0); q = lambda x, z, l=0.: P(s * x, z, l)
        leaf([q(.010, -.018, .001), q(.034, -.003, .002), q(.062, .012, .002), q(.085, .036, .001), q(.094, .064, .000)], [.004, .0215, .0200, .0085, 0], .20, N, 0, 'ink', 0)              # kohl, drawn out to the temple in a lick of flame
        leaf([q(.030, -.022, .001), q(.050, -.026, .001), q(.068, -.052, .000)], [.007, .006, 0], .2, N, 0, 'ink', 0)               # and one lick under it
        leaf([q(.020, -.010, .006), q(.041, .002, .0085), q(.070, .018, .005)], [.002, .0136, .001], .28, N, 0, 'glow', 0); leaf([q(.043, .012, .0105), q(.044, .002, .0115), q(.043, -.008, .0105)], [.001, .0042, .001], .3, N, 0, 'ink', 0)
        up_ = .006 if s > 0 else 0.
        leaf([q(.012, .030 + up_, .003), q(.040, .050 + up_, .007), q(.078, .060 + up_, .004), q(.096, .048 + up_, 0)], [.006, .0088, .006, 0], .5, N, 6, 'ink', 0, 60)       # brows raised, one higher
        leaf([q(.080, -.026, .000), q(.061, -.058, .002), q(.037, -.092, .001)], [.002, .0095, 0], .3, (s, -1, 0), 0, 'skinD', 0)
        detail(leaf([q(.050, -.040, .003), q(.056, -.047, .004), q(.050, -.054, .003)], [0, .0045, 0], .4, N, 0, 'metal', 0))
    leaf([P(0, .024, .002), P(0, -.020, .009), P(0, -.048, .024), P(0, -.060, .004)], [.005, .0062, .0100, .005], .9, (0, -1, 0), 0, 'skin', .35, 40)
    leaf([P(.008, -.020, .003), P(.012, -.046, .006), P(.004, -.063, .006)], [.001, .0045, .001], .4, (.5, -1, 0), 0, 'ink', 0)
    # the smile: wide, higher on her left, teeth in it
    leaf([P(-.036, -.092, .002), P(-.018, -.100, .004), P(.004, -.101, .005), P(.026, -.093, .004), P(.046, -.076, .001)], [.001, .0068, .0088, .0080, 0], .4, (0, -1, 0), 0, 'ink', 0)
    leaf([P(-.026, -.0935, .006), P(.002, -.0975, .009), P(.032, -.0865, .006)], [.001, .0036, .001], .4, (0, -1, 0), 0, 'bone', 0); leaf([P(.021, -.090, .009), P(.0235, -.106, .009)], [.0042, 0], .6, (.2, -1, 0), 0, 'bone', 0)
    leaf([P(-.022, -.112, .002), P(.004, -.117, .006), P(.030, -.107, .002)], [0, .0068, 0], .5, (0, -1, 0), 0, 'skinD', 0)
    leaf([P(0, .088, .003), P(0, .068, .010), P(0, .042, .004)], [0, .0095, 0], .6, (0, -1, 0), 0, 'metal', .4); detail(leaf([P(0, .080, .010), P(0, .068, .015), P(0, .054, .010)], [0, .0050, 0], .6, (0, -1, 0), 0, 'glow', 0))
    return on
def small_horn(s, k=1., rings_=2):
    """A neat horn that goes up and back from the hairline, its point turned out again; gold rings on it."""
    P = spline([V((s * .048, -.050, .086)), V((s * .070, -.044, .162)), V((s * .098, .006, .226)), V((s * .118, .080, .250)), V((s * .150, .150, .300))], 25); f = lambda t: P[int(round(clamp(t) * 24))]
    keep(sweep([f(t) for t in (0, .22, .42, .62, .82, 1)], [.0265, .0235, .0205, .0165, .0100, 0], 'bone', (s * .4, -1, .2), .35, 6, 1., 28), 1.8)
    for t, r, h in ((.20, .0285, .011), (.42, .0245, .009))[:rings_]: a, b = f(t - .06), f(t + .06); cuff(a, b, .5, r, h, 'metal', 8, (s, -1, 0), .5)

def hand_(M, side, pal='skinD', bar=.022):
    """A closed hand round a bar on local z, the first finger lying a little out; the wrist comes from local +x. side: +1 left, -1 right."""
    n0 = len(F.new)
    for i, z in enumerate((-.033, -.011, .011, .034)): k = 1.14 if i == 3 else 1.; sweep([(C(a) * bar * k, S(a) * bar * k, z) for a in [(-.3 - x) * side for x in (0, 1.3, 2.7, 3.9 - .8 * (i == 3))]], [.0125, .0135, .0125, .0075], pal, (0, 0, 1), 0, 5, .55, 40)
    sweep([(.045, .016 * side, .040), (.010, .034 * side, .034), (-.020, .030 * side, .014)], [.0125, .0130, .0070], pal, (0, 0, 1), 0, 5, .5, 40)
    T(loft([[V((x, y * w + .004, z * h)) for y, z in ((-1, -.8), (-1, .8), (.4, 1), (1, 0), (.4, -1))] for x, w, h in ((.012, .028, .044), (.040, .033, .046), (.095, .026, .030))], smooth=40), pal, .8)
    return put(M, F.new[n0:])

# ------------------------------------------------------------------ the dancer
HC, HK = V((0, -.030, 1.725)), 1.12
SD = ((-1, '_R'), (1, '_L'))
SH, EL, WR, GP = {s: V((s * .172, .012, 1.470)) for s in (-1, 1)}, {s: V((s * .318, .034, 1.250)) for s in (-1, 1)}, {s: V((s * .452, -.018, 1.045)) for s in (-1, 1)}, {s: V((s * .500, -.046, .972)) for s in (-1, 1)}
HIP, KNEE, ANK, BALL = {s: V((s * .084, .012, .975)) for s in (-1, 1)}, {s: V((s * .094, -.018, .560)) for s in (-1, 1)}, {s: V((s * .098, .052, .158)) for s in (-1, 1)}, {s: V((s * .102, -.062, .026)) for s in (-1, 1)}
KNOT = V((0, .085, 1.905)); HR2, HR3, HRE = V((0, .305, 1.870)), V((0, .375, 1.500)), V((0, .440, .980))
TL = [V((0, .100, 1.000)), V((0, .235, .800)), V((0, .390, .600)), V((0, .590, .520)), V((0, .800, .610))]          # the tail's joints; the last is its end
RB = {s: [V((s * .400, .030, 1.135)), V((s * .470, .200, .900)), V((s * .500, .300, .620)), V((s * .520, .390, .330))] for s in (-1, 1)}
PET = [(s * a, L, hw, fl) for s in (-1, 1) for a, L, hw, fl in ((.86, .50, .138, .17), (1.70, .58, .150, .23), (2.62, .76, .150, .30))]           # the skirt's petals: where round the hips, how long, half width, how far they stand out
def belt(a, z=1.015, k=1.): return V((S(a) * .160 * k, .010 - C(a) * (.112 if C(a) > 0 else .130) * k, z))
def petal_at(i, v): a, L, hw, fl = PET[i]; d = V((S(a), -C(a), 0)); return belt(a) + d * (fl * v ** 1.15 + .012) - UP * L * v
RING_N, RING_D = {s: nz(s * .30, -1, 0) for s in (-1, 1)}, {s: nz(s * .55, -.10, -.80) for s in (-1, 1)}
def ring_rest(s):
    n = RING_N[s]; d = RING_D[s]; d = (d - n * d.dot(n)).normalized(); return frame(GP[s] + d * GRIP_R, d, n)          # the grip in her hand, the ring beyond it
def bones(B):
    P = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, .010, 1.000)), 'spine': ('hips', (0, .010, 1.140)), 'chest': ('spine', (0, .012, 1.290)), 'head': ('chest', (0, -.002, 1.590)), 'hair': ('head', KNOT), 'hair2': ('hair', HR2), 'hair3': ('hair2', HR3),
         'tail1': ('hips', TL[0]), 'tail2': ('tail1', TL[1]), 'tail3': ('tail2', TL[2]), 'tail4': ('tail3', TL[3])}
    for s, sd in SD:
        P.update({'arm' + sd: ('chest', SH[s]), 'fore' + sd: ('arm' + sd, EL[s]), 'hand' + sd: ('fore' + sd, WR[s]), 'thigh' + sd: ('hips', HIP[s]), 'shin' + sd: ('thigh' + sd, KNEE[s]), 'foot' + sd: ('shin' + sd, ANK[s]), 'toe' + sd: ('foot' + sd, BALL[s]),
                  'rib' + sd: ('fore' + sd, RB[s][0]), 'ribb' + sd: ('rib' + sd, RB[s][1]), 'ribc' + sd: ('ribb' + sd, RB[s][2]), ('loop' if s < 0 else 'ring_L'): ('hand' + sd, ring_rest(s).to_translation())})
    for i in range(6): P['pet%d' % i] = ('hips', petal_at(i, 0)); P['petb%d' % i] = ('pet%d' % i, petal_at(i, .48))
    return {k: (p, tuple(h)) for k, (p, h) in P.items()}

def build():
    U = InkUnit('ixara_flamedancer', bones, old='flame_adept', tier=2); U.element = 'Fire'; U.palette(**SKINS); H = U.H; bn = lambda b: U.use('base', b)

    # ---------------- the body: a dancer's trunk, dark high-necked bodice, gold along its edges
    bn('chest'); tor = [(.905, .012, .118, .085, .100, 0), (.950, .012, .152, .104, .126, 0), (1.005, .012, .158, .108, .128, 0), (1.070, .010, .130, .094, .104, 0), (1.155, .008, .090, .076, .076, .004), (1.300, .002, .132, .108, .098, .008), (1.365, -.002, .146, .134, .106, .008), (1.420, .004, .152, .122, .108, .006), (1.475, .012, .148, .088, .096, .002), (1.515, .012, .105, .062, .074, 0), (1.545, .006, .062, .050, .056, 0)]
    body = keep(T(loft([kr((0, y, z), rx, yf, yb, k, 12, 0, 2.15) for z, y, rx, yf, yb, k in tor], smooth=46), 'own', 1.2), 1.3)
    BW = lambda c: (lambda a, b: {'hips': 1 - a, 'spine': a * (1 - b), 'chest': a * b})(sm(1.04, 1.19, c.z), sm(1.19, 1.34, c.z)); U.soft(body, BW)
    t_ = BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices], [list(p.vertices) for p in body.data.polygons])
    def fr(x, z, l=.004): h = t_.ray_cast(V((x, -1, z)), V((0, 1, 0))); h = h if h[0] is not None else t_.find_nearest(V((x, -.1, z))); return h[0] + h[1] * l
    paint(body, lambda c, n: 'hide' if c.z < 1.02 else None)
    U.soft(T(loft([kr((0, .006 - .010 * i, z), r, r * .92, r * .98, 0, 7) for i, (z, r) in enumerate(((1.530, .050), (1.600, .040), (1.690, .045)))], smooth=50), 'skin', .7), lambda c: (lambda t: {'chest': 1 - t, 'head': t})(sm(1.55, 1.64, c.z)))
    # the collar: high, cut in points like a flame's foot
    CN = 12
    def collar(u, v): a = u * 2 * pi; f = 1. if round(u * CN) % 2 == 0 else .0; r = mix(.074, .064, v); return V((S(a) * r * 1.05, .006 - .012 * v - C(a) * r * .92, 1.512 + v * (.050 + .026 * f + .016 * max(0, -C(a)))))
    keep(sheet(collar, CN, 1, .010, 'metal', 'ink', 1., 40, True), 1.6)
    # gold on the bodice: a flame-shaped yoke down the breastbone, two swept lines under the bust to the back
    U.soft(leaf([fr(0, 1.505), fr(0, 1.420, .010), fr(0, 1.330, .010), fr(0, 1.215, .006)], [.050, .036, .020, 0], .26, (0, -1, .1), 8, 'metal', .8, 40), BW); U.soft(leaf([fr(0, 1.455, .014), fr(0, 1.395, .020), fr(0, 1.330, .012)], [0, .0155, 0], .5, (0, -1, 0), 0, 'glow', .4), BW)
    for s in (-1, 1):
        U.soft(leaf([fr(s * .010, 1.250, .004), fr(s * .062, 1.284, .010), fr(s * .112, 1.345, .008), V((s * .152, .010, 1.415))], [.004, .0135, .0125, 0], .40, (s * .5, -1, .0), 8, 'metal', .7, 40), BW)
        U.soft(leaf([fr(s * .034, 1.500, .004), fr(s * .092, 1.462, .008), V((s * .150, -.030, 1.440))], [.006, .0125, 0], .4, (s * .5, -1, .3), 6, 'metal', .6, 40), BW)
        detail(U.soft(leaf([fr(s * .012, 1.215, .004), fr(s * .046, 1.235, .006), fr(s * .094, 1.290, .005)], [0, .006, 0], .4, (s * .4, -1, 0), 5, 'metal', .3), BW))
    # the waist: a broad sash of her side's colour wound twice, a gold flame buckle over her left hip
    def sash(u, v): a = u * 2 * pi; z = mix(1.172, 1.045, v) + .020 * S(a - .6); k = mix(.090, .150, sm(0, 1, v)); return V((S(a) * k, .009 - C(a) * k * (.80 if C(a) > 0 else .82), z)) + V((S(a), -C(a), 0)) * (.007 + .008 * S(v * pi) + (.006 if .30 < v < .7 else 0))
    sh_ = keep(sheet(sash, 12, 3, .010, 'field', 'ink', 1.2, 40, True), 1.8); U.soft(sh_, BW)
    for zz, w in ((.46, .0065),): U.soft(leaf([sash(u, zz + .10 * S(u * 2 * pi)) + V((S(u * 2 * pi), -C(u * 2 * pi), 0)) * .003 for u in [.62 + .76 * i / 9 for i in range(10)]], [0] + [w] * 8 + [0], .4, (0, -1, 0), 0, 'ink', 0), BW)
    bn('hips')
    rb_ = [belt(2 * pi * i / 14, 1.030 + .016 * S(2 * pi * i / 14 - .6), 1.02) for i in range(14)]; keep(band(rb_, .0165, .015, 'metal', .8, True, lambda i, p: (p.x, p.y - .01, 0)), 1.5)
    ha = .62; hb = belt(ha, 1.045, 1.10); hn = V((S(ha), -C(ha), 0)); hx = hn.cross(UP)
    leaf([hb - UP * .060, hb + hn * .014, hb + UP * .055 + hx * .008, hb + UP * .125 - hx * .012], [.012, .044, .030, 0], .34, hn, 7, 'metal', .8, 40); [leaf([hb - UP * .035 + hx * q * .012, hb + hx * q * .056 + UP * .012, hb + hx * q * .066 + UP * .085], [.012, .020, 0], .4, hn, 5, 'metal', .7, 40) for q in (-1, 1)]; leaf([hb - UP * .030 + hn * .016, hb + hn * .030 + UP * .004, hb + hn * .018 + UP * .060], [0, .018, 0], .6, hn, 0, 'glow', .4)
    for i in range(8):           # gold drops that ring at her hips
        a = 2 * pi * (i + .5) / 8 + .1
        if abs(a - ha) < .3: continue
        d = V((S(a), -C(a), 0)); b = belt(a, 1.012 + .016 * S(a - .6), 1.10); detail(leaf([b, b + d * .012 - UP * .030, b + d * .012 - UP * .074], [.004, .0150, 0], .5, d, 0, 'metal', .5))

    # ---------------- the skirt: six petals, open in front over the leading leg, the back ones longest
    PO = []
    for i, (a, L, hw, fl) in enumerate(PET):
        d = V((S(a), -C(a), 0)); X = V((C(a), S(a), 0)); bn('pet%d' % i)
        def pet(u, v, a=a, L=L, hw=hw, fl=fl, d=d, X=X, i=i):
            q = u * 2 - 1; w = hw * (.72 + .62 * S(min(1., v * 1.25) * pi * .62)) * (1 - v ** 3.2) ** .9; c = petal_at(i, v * (1 - .10 * abs(q) ** 1.5)); wr = q * w; f = .010 * (1 if round(u * 4) % 2 else -1) * v
            return c + X * wr - d * (wr * wr / .30) * (1 - .65 * v) + d * f + d * (.010 * (i % 2))
        nu, nv = 4, 5; o = keep(sheet(pet, nu, nv, .010, 'team', 'lining', 1.4, 45, ref=(0, .01, .75)), 2.2); U.chain(o, 'pet%d' % i, 'petb%d' % i)
        E = [pet(0, v) for v in (.40, .68, .88)] + [pet(.5, 1.) - UP * .012] + [pet(1, v) for v in (.88, .68, .40)]          # its gold hem
        o = keep(band([p + d * .003 for p in E], lambda t: .0100 * S(t * pi) ** .35 + .001, .008, 'metal', .5, False, lambda i, p, d=d: d), 1.4); o['freev'] = [clamp((belt(a).z - v.co.z) / L) for v in o.data.vertices]; U.chain(o, 'pet%d' % i, 'petb%d' % i)
        PO.append(F.new[-2])

    # ---------------- legs: leggings to the calf, bare shins, dark feet on their toes, gold at the ankles
    for s, sd in SD:
        h, k, a, b = HIP[s], KNEE[s], ANK[s], BALL[s]; lp = V.lerp
        P = [h + V((-s * .006, .008, .075)), lp(h, k, .06) + V((s * .004, .006, 0)), lp(h, k, .28) + V((s * .006, -.002, 0)), lp(h, k, .60), lp(h, k, .88) + V((0, -.002, 0)), k + V((0, -.004, 0)), lp(k, a, .12) + V((s * .002, .004, 0)), lp(k, a, .30) + V((s * .004, .014, 0)), lp(k, a, .58) + V((0, .008, 0)), lp(k, a, .86), a + V((0, .004, .010)), a + V((0, -.010, -.030))]
        R_ = [(.072, .080, .094), (.088, .092, .114), (.085, .095, .102), (.069, .079, .077), (.052, .061, .054), (.048, .057, .047), (.048, .052, .052), (.051, .046, .065), (.042, .040, .049), (.030, .033, .032), (.030, .034, .034), (.026, .028, .030)]
        bn('thigh' + sd); lg = keep(sweep(P, R_, 'skin', (s * .10, -1, 0), .10, 9, 1.15, 50), 1.5); joints(U, lg, ('thigh' + sd, 'shin' + sd, 'foot' + sd), (.055, .035)); cz = lp(k, a, .36).z; paint(lg, lambda c, n: 'hide' if c.z > cz else 'skinD' if c.z < a.z + .03 else None)
        bn('shin' + sd); cuff(k, a, .365, .050, .012, 'metal', 10); leaf([lp(k, a, .36) + V((0, -.050, 0)), lp(k, a, .16) + V((0, -.056, 0)), k + V((0, -.062, .010)), k + V((0, -.052, .070))], [.006, .020, .026, 0], .4, (s * .1, -1, 0), 6, 'metal', .7, 40)
        for t, r in ((.80, .040), (.90, .040)): cuff(k, a, t, r, .0095, 'metal', 9, ink=.6)
        # the foot: heel off the ground, an arch, the ball; five toes drawn as three
        bn('foot' + sd); hl = a + V((0, .040, -.050)); D = (b - a); ft = keep(sweep([a + V((0, .012, .020)), a + V((0, .014, -.018)), a + V((0, -.012, -.048)), lp(a, b, .58) + V((0, -.004, .012)), b + V((0, .008, .012)), b + V((0, -.014, .004))], [(.027, .030, .030), (.031, .032, .040), (.030, .028, .036), (.033, .022, .026), (.040, .020, .022), (.036, .015, .018)], 'skinD', (0, -1, .5), .12, 9, 1., 48), 1.4)
        U.soft(ft, lambda c, b=b, sd=sd: (lambda t: {'foot' + sd: 1 - t, 'toe' + sd: t})(sm(b.y + .020, b.y - .016, c.y)))
        bn('toe' + sd)
        for j, (x, L, r) in enumerate(((-s * .023, .062, .0155), (s * .003, .056, .0135), (s * .026, .044, .0125))): q = b + V((x, -.006, -.004)); keep(sweep([q, q + V((x * .10, -L * .55, .000)), q + V((x * .16, -L, -.010))], [(r, r, r), (r * .92, r * .9, r * .85), (r * .3, r * .4, r * .3)], 'skinD', (0, 0, 1), .2, 6, .6, 40), 1.3)

    # ---------------- arms: bare to the elbow with a gold band, dark gloves, bracers; gold flame-leaves on the shoulders
    for s, sd in SD:
        sh, el, wr, g = SH[s], EL[s], WR[s], GP[s]; lp = V.lerp; up = (s * .7, -.5, .5)
        P = [sh + V((-s * .050, 0, .030)), sh + V((-s * .012, 0, .018)), lp(sh, el, .16) + V((s * .008, 0, .006)), lp(sh, el, .42), lp(sh, el, .74), el + V((0, .002, 0)), lp(el, wr, .18) + V((s * .003, 0, .002)), lp(el, wr, .42), lp(el, wr, .80), wr]
        R_ = [(.036, .046, .046), (.055, .058, .058), (.056, .058, .057), (.045, .048, .047), (.036, .038, .037), (.034, .036, .038), (.039, .040, .042), (.037, .038, .038), (.027, .028, .028), (.025, .027, .026)]
        bn('arm' + sd); ar = keep(sweep(P, R_, 'skin', up, .12, 8, 1.05, 50), 1.5); joints(U, ar, ('arm' + sd, 'fore' + sd), (.045,)); ez = lp(el, wr, .02).z; paint(ar, lambda c, n: 'skinD' if c.z < ez else None)
        cuff(sh, el, .56, .046, .013, 'metal', 9, up)
        bn('fore' + sd); cuff(el, wr, .10, .046, .010, 'metal', 9, up, .6); keep(limb(el, wr, [(.52, .036), (.54, .047), (.66, .046), (.92, .036), (.95, .029)], 'metal', 9, .8, .22, up, 20), 1.4)
        for q in (-1, 0, 1): n_ = V(up).normalized(); leaf([lp(el, wr, .70) + n_ * .044 + YY * q * .020, lp(el, wr, .50) + n_ * .052 + YY * q * .034, lp(el, wr, .30 - .06 * (q == 0)) + n_ * .064 + YY * q * .046], [.010, .015, 0], .5, n_ + YY * q * .6, 0, 'metal', .6)
        bn('hand' + sd); M = ring_rest(s); t = M.to_3x3() @ XX; GM = grip_frame(g, t, el); hand_(GM, s)
        bn('arm' + sd)
        for (dy, dz, L, w, ax), q in (((0, .062, .215, .058, (1, .02, .42)), 1), ((.0, .030, .190, .050, (1, .02, -.30)), 0)):
            b_ = sh + V((-s * .055, dy, dz)); d = nz(s * ax[0], ax[1], ax[2]); m = nz(-s * .35 if q else s * .4, -.05, 1); f = lambda t, h=0.: b_ + d * L * t + m * (L * .20 * S(min(1, t * 1.1) * pi) + h)
            keep(leaf([f(0), f(.28), f(.58), f(1.)], [w * .5, w, w * .78, 0], .20, m, 8, 'metal' if q else 'field', 1., 50), 1.7)
            if q: leaf([f(.06, .012), f(.40, .016), f(.82, .008)], [.006, .012, 0], .5, m, 6, 'glow', .3)

    # ---------------- ribbons from both arms
    for s, sd in SD:
        P = spline(RB[s], 41); nv = 10; bn('rib' + sd)
        def rib(u, v, P=P, s=s):
            a = u * 2 - 1; t = v * (1 - .10 * (1 - abs(a)) * 1.); i = min(39, int(t * 40)); c = P[i].lerp(P[i + 1], t * 40 - i); d = (P[min(i + 2, 40)] - P[max(i - 1, 0)]).normalized(); th = -.5 + 1.5 * t; X = V((C(th), 0, 0)) + YY * S(th) * s; X = (X - d * X.dot(d)).normalized(); w = .034 + .050 * sm(0, .55, t) + .008 * t; n = d.cross(X); return c + X * a * w + n * .012 * S(t * 9) * a
        o = keep(sheet(rib, 2, nv, .009, 'team', 'team', 1.3, 60, ref=RB[s][1] + V((-s * .3, -.2, 0))), 2.6); U.chain(o, 'rib' + sd, 'ribb' + sd, 'ribc' + sd); o['freev'] = [f * .8 for f in o['freev']]
        T(ball(.024, RB[s][0], (1, 1, 1), 6, 4, 0), 'metal', .5)

    # ---------------- the head
    HM = Matrix.Translation(HC) @ Matrix.Scale(HK, 4); bn('head')
    with within(HM):
        face()
        for s in (-1, 1):
            b = V((s * .078, .016, -.004)); d = nz(s * .62, .62, .50); n = nz(s * .7, -.85, .15); q = lambda t, h=0.: b + d * .150 * t + UP * .030 * t * t + n * h
            leaf([q(-.06), q(.20), q(.50), q(1.)], [.018, .033, .024, 0], .30, n, 5, 'skin', .8, 45); leaf([q(.06, .008), q(.30, .010), q(.72, .005)], [.007, .015, 0], .2, n, 0, 'skinD', 0)
            c = q(.46) - UP * .012; leaf([c, c - UP * .030, c - UP * .062], [.004, .0105, 0], .6, n, 0, 'metal', .5); c = q(.70); detail(leaf([c + UP * .010, c - UP * .008, c - UP * .030], [.004, .0075, 0], .6, n, 0, 'metal', .4))
            small_horn(s)
        # hair: drawn back hard from the brow into the knot, a widow's peak, a long lock on each cheek
        line = lambda a: mix(mix(.094, .030, sm(.2, 1.0, abs(a))), -.105, sm(1.45, 2.5, abs(a))) - .026 * max(0, 1 - abs(a) / .24)
        def cap(u, v):
            a = (u * 2 * pi + pi) % (2 * pi) - pi; zl = line(a); t = v ** .8; z = mix(.150, zl, t); q = clamp((.150 - z) / .150); r = math.sqrt(max(0., 1 - (1 - q) ** 3)) if q < 1 else 1.; r *= 1 - .30 * sm(0, -.15, z); y = C(a); g = 1 + .035 * abs(S(a * 6)); return V((S(a) * .0905 * 1.07 * r * g, -y * (.102 if y > 0 else .126) * 1.08 * r * g + .006, z))
        sheet(cap, 14, 3, .008, 'hair', 'ink', .9, 50, True)
        kn = (HM.inverted() @ KNOT)
        for s in (-1, 1):
            leaf([(s * .024, -.092, .100), (s * .062, -.040, .142), (s * .056, .040, .160), kn + V((s * .02, 0, .0))], [.010, .026, .030, .016], .4, (s * .4, -.2, 1), 5, 'hair', .7, 60); leaf([(s * .086, -.030, .040), (s * .094, .040, .074), (s * .066, .100, .118), kn + V((s * .02, .01, -.01))], [.010, .026, .030, .014], .4, (s, .1, .4), 5, 'hair', .7, 60)
            keep(leaf([(s * .070, -.066, .074), (s * .100, -.058, .010), (s * .102, -.052, -.080), (s * .082, -.070, -.160), (s * .106, -.080, -.235)], [.006, .018, .0165, .012, 0], .42, (s, -.7, 0), 7, 'hair', .8, 60), 1.5)
    # the knot: three gold bands, and the whip of hair out of it
    kd = (V((0, .175, 1.990)) - KNOT).normalized()
    for t, r in ((-.022, .050), (.022, .045)): T(loft([ring(KNOT + kd * (t + h), q, q, 7, 2, XX, kd.cross(XX)) for h, q in ((-.019, r * .88), (0, r * 1.12), (.019, r * .88))], smooth=20), 'metal', .6)
    bn('hair'); K0 = KNOT + kd * .035
    def whip(dx, dy, w, e, ink=1.1, spl=10, th=.44, pal='hair', dz=0.): P = [K0, V((dx * .6, .185 + dy * .4, 2.000 + dz)), HR2 + V((dx, dy, 0)), V((dx * 1.2, .372 + dy, 1.690)), HR3 + V((dx * .8, dy, 0)), V((dx * 1.4, .372 + dy * 1.4, 1.260)), HRE + V((dx * .6, dy * 1.6, e))]; return keep(U.chain(leaf(P, [w * .40, w * .86, w, w * .92, w * .80, w * .56, 0], th, (1, .04, .1), spl, pal, ink, 60), 'hair', 'hair2', 'hair3'), 2.2)
    whip(0, 0, .076, 0, 1.4, 14); whip(.036, .050, .046, .16, .9); whip(-.036, .042, .048, .10, .9); whip(.0, -.045, .036, .30, .8)
    bn('hair2'); cuff(HR3 + V((0, -.01, .16)), HR3 + V((0, .0, .10)), .5, .066, .013, 'metal', 8, (1, 0, 0), .5); U.chain(F.new[-1], 'hair', 'hair2', 'hair3')

    # ---------------- the tail: a long S that ends in a black flame
    bn('tail1'); C_ = spline(TL, 13); o = keep(sweep(C_, [.036 * (1 - (i / 12)) ** .8 + .0085 for i in range(13)], 'skin', (0, 0, 1), .3, 6, 1.1), 2); U.chain(o, 'tail1', 'tail2', 'tail3', 'tail4'); paint(o, lambda c, n: 'skinD' if c.y > .50 else None)
    for y in (2, 4): p, q = C_[y], C_[y + 1]; c = cuff(p, q, .5, .0385 - .003 * y, .010, 'metal', 8, (0, 0, 1), .5); U.chain(c, 'tail1', 'tail2', 'tail3', 'tail4')
    F.bone = 'tail4'; e = C_[-1]; d = (C_[-1] - C_[-2]).normalized(); g = V((0, -d.z, d.y))
    keep(leaf([e - d * .03, e + d * .055 - g * .010, e + d * .130 + g * .018, e + d * .185 + g * .004, e + d * .270 + g * .060], [.010, .056, .042, .026, 0], .26, XX, 10, 'skinD', 1.1, 40), 2.2)
    for q in (-1, 1): keep(leaf([e + d * .030 + g * q * .020, e + d * .060 + g * q * .066, e + d * .140 + g * q * .090], [.018, .020, 0], .4, XX, 5, 'skinD', .8, 40), 1.6)
    leaf([e + d * .035, e + d * .100, e + d * .175 + g * .010], [0, .021, 0], 1.0, XX, 0, 'glow', 0)

    # ---------------- the rings
    for s, sd in SD: bn('loop' if s < 0 else 'ring_L'); ring_blade(ring_rest(s), s)

    # ---------------- worn: a notch in a ring, a bandage on the shin, a torn thigh
    U.use('W_0', 'shin_L'); limb(KNEE[1], ANK[1], [(.46, .040), (.48, .054), (.70, .046), (.73, .034)], 'mark', 9, .7, .1)
    U.use('W_0', 'loop'); M = ring_rest(-1); put(M, leaf([ring_pt(2.5, .250, -.016), ring_pt(2.42, .226, -.018), ring_pt(2.5, .206, -.016), ring_pt(2.44, .190, -.014)], [.010, .008, .007, 0], .4, (0, -1, 0), 0, 'ink', 0))
    U.use('W_0', 'arm_L'); limb(SH[1], EL[1], [(.24, .050), (.27, .062), (.42, .056), (.45, .042)], 'mark', 9, .7, .1, (.7, -.5, .5))

    # ---------------- elements. Her own: the rims burn, the hair's end and the petals catch
    U.kit(crest={'at': HM @ V((0, .030, .018)), 'k': (HK * .80, HK * .80, HK * .84)}, shoulders=[{'at': SH[s] + V((s * .030, .030, .085)), 's': s, 'k': .70, 'bone': 'arm' + sd} for s, sd in SD],
          sign=[{'at': petal_at(i, .52) + V((S(PET[i][0]), -C(PET[i][0]), 0)) * .05, 'k': .30, 'rot': (.24, 0, PET[i][0]), 'bone': 'pet%d' % i, 'on': [PO[i]]} for i in (1, 4)], back={'at': (0, .105, 1.420), 'k': .84}, feet={'k': .95})
    for el_ in ([U.element] if QUICK else ELEMENTS):
        for lv in (0, 1, 2):
            for s, sd in SD: U.use('E_%s_%d' % (el_, lv), 'loop' if s < 0 else 'ring_L'); ring_growth(ring_rest(s), el_, lv, s)
    HP = lambda *q: V(q)
    U.use('E_Fire_0', 'hair3')
    for x, y, z, L in ((.02, .400, 1.16, .26), (-.02, .425, 1.04, .30)): U.chain(flame((x, y, z), (x * 3, .30, -1), YY, L, .044, XX), 'hair', 'hair2', 'hair3')
    U.use('E_Fire_1', 'hair3')
    for x, y, z, L in ((-.03, .410, 1.42, .30), (.03, .350, 1.64, .28), (.0, .440, 1.22, .34)): U.chain(flame((x, y, z), (x * 3, 1, -.35), UP, L, .050, XX), 'hair', 'hair2', 'hair3')
    for lv, vs in ((1, ((.90, .24),)), (2, ((.62, .28),))):
        for i in range(6):
            if i % 3 == 0 and lv == 1: continue
            a, L, hw, fl = PET[i]; d = V((S(a), -C(a), 0)); X = V((C(a), S(a), 0)); U.use('E_Fire_%d' % lv, 'pet%d' % i)
            for v, l in vs:
                for q in ((-1 if i < 3 else 1,) if v < .8 else (0,)): p = petal_at(i, v) + X * q * hw * .8; o = flame(p - d * .01, d * .8 + UP * .35, X * (q or 1) + UP * .5, l, .046, X); U.chain(o, 'pet%d' % i, 'petb%d' % i)
    U.use('E_Fire_2', 'tail4'); [flame(e + d * t, d + g * q, g * q, L, .050, XX) for t, q, L in ((.03, .8, .22), (.08, -.7, .26), (.15, .3, .34))]
    U.rest = dict(GP=GP, RING=ring_rest, BALL=BALL, SH=SH, EL=EL, WR=WR, ANK=ANK, KNEE=KNEE, HIP=HIP, grip_frame=grip_frame, frame=frame, GRIP_R=GRIP_R,           # what her moves need to know of her
                  chains=[('hair', ['hair', 'hair2', 'hair3'], HRE), ('tail', ['tail1', 'tail2', 'tail3', 'tail4'], TL[4])] + [('rib', ['rib' + sd, 'ribb' + sd, 'ribc' + sd], RB[s][3]) for s, sd in SD] + [('pet', ['pet%d' % i, 'petb%d' % i], petal_at(i, 1.)) for i in range(6)])
    U.finish(actions=[], light=4300)

if __name__ == '__main__': build()
