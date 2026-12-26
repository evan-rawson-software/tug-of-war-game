"""Fenja Wildwhistle: your monsters, my pets. A giant wolf of lashed timber and fur sits on a deck of logs, its head thrown back, and howls at the crystal between its jaws; it wears a clan blanket and the greatest collar of all,
archers stand in hunting blinds at its shoulders, and every beast she has tamed has left its own collar hanging there."""
from tower_kinds import *
from build_commanders import Surf
from race_orcbeasts_ink import spar, fur, WEDGE
from race_demons_ink import sweep
FUR_ = [('#a89a8d', '#6f6264', '#2b2430'), ('#b4a89e', '#7b7075', '#302836'), ('#c0b8b3', '#887f88', '#352d3c'), ('#ccc6c4', '#948d98', '#3a3243'), ('#d9d5d6', '#a29dab', '#3f384a'), ('#e6e4e8', '#b1adbf', '#453e54'), ('#fbfafd', '#c6c4da', '#4b4566')]
WOOD_ = [('#8a6649', '#573d32', '#231720')] * 2 + [('#96704f', '#604437', '#261a22')] * 2 + [('#a47b57', '#6b4c3e', '#2a1d25')] * 2 + [('#b98f68', '#7b5a4a', '#30212a')]
def PAL(lv): return {'own': FUR_[lv], 'ownD': ('#655c70', '#3d364c', '#16121f') if lv < 6 else ('#9d99bb', '#635f86', '#292444'), 'wood': WOOD_[lv], 'stone': (WOOD_[lv][1], '#4a3630', '#1f151c'), 'hide': ('#d9bd90', '#94744f', '#3a2820'), 'leather': ('#6b4a38', '#432d28', '#1b1118'), 'dirt': ('#7d6a5c', '#514343', '#221a22'),
                     'bone': ('#fbf1d8', '#c1ad92', '#5a4754'), 'flesh': ('#cf6a6e', '#8f3f50', '#3a1626'), 'skin': ('#c98f55', '#86583a', '#33201c'), 'skinD': ('#514659', '#30283c', '#120e19'), 'hair': ('#fbf6ec', '#c8bfc6', '#51485a')}
def GEM(lv): return TI.GEM[lv]
PHI = 1.16                               # how far he looks away from the camera, toward the enemy
Z0 = [.27, .31, .38, .40, .58, .60, .66]          # the deck he sits on
HK = [.94, .99, 1.10, 1.13, 1.18, 1.24, 1.36]     # his head
WK = [.86, .90, .97, .99, 1.02, 1.05, 1.10]       # how broad he is
RISE, GAPE = 1.62, .86                   # the upper jaw's angle over the ground, and how far the lower one hangs open
MID = 1.33
def hinge(lv): D = .34 * 1.55 * CRY[lv] + .36 * HK[lv]; return V((0, D * C(MID), GEM(lv) - D * S(MID)))          # the corner of his mouth
def GROWTH(lv):          # behind his head as the player sees it, so that the face stays free
    g = growth(lv, GEM(lv) - hinge(lv).z + .05 * HK[lv], .92); o = SELF * -.42; return (o.x * K, g[1], -o.y * K, g[3])
def flip(s, *P): return [V((s * x, y, z)) for x, y, z in P]

# ------------------------------------------------------------------ bells and collars
def bell(M, r, ink=.7, pal='metal'):
    """A round bell hanging from the origin, its slit to -y."""
    c = -r * 1.22; T(loft([[M @ q for q in ring((0, 0, c + z * r), k * r, None, 8, 2, phase=pi / 8)] for z, k in ((-1., .30), (-.72, .74), (-.12, 1.), (-.04, 1.12), (.10, 1.12), (.18, .98), (.72, .66), (1., .22))], (True, True), 25), pal, ink); T(loft([[M @ q for q in ring((0, 0, z * r), k * r, None, 5)] for z, k in ((-.30, .22), (.12, .18))], (True, True), 0), pal, ink * .7)
    n = M.to_3x3() @ V((0, -1, -.4)); q = lambda x, z: M @ V((x * r, -math.sqrt(max(.02, 1.06 - x * x - z * z)) * r * 1.03, c + z * r)); raw([q(-.62, -.34), q(0, -.42), q(.62, -.34), q(.10, -.52), (q(.08, -.86)), q(-.08, -.86), q(-.10, -.52)], [(0, 1, 6), (1, 2, 3), (1, 3, 4, 5, 6)], 'ink', 0., 0., n)
def collar(M, r, h, rim='metal', n=10, bell_=.45, pal='field', th=.10, ink=.8, tag_=False, sy=1.):
    """A collar, its middle at the origin, round local z, the bell to -y."""
    R = lambda q, z: [M @ V((v.x, v.y * sy, v.z)) for v in ring((0, 0, z), r * q, None, n, 2, phase=-pi / 2)]
    T(loft([R(1 - th * .2, -h * .5), R(1 + th, -h * .46), R(1 + th, h * .46), R(1 - th * .2, h * .5)], closed=True, smooth=0), pal, ink)
    for z in (-1, 1): T(loft([R(1 + th * .4, z * h * .36), R(1 + th * 1.9, z * h * .42), R(1 + th * 1.7, z * h * .62), R(1 - th * .4, z * h * .60)], closed=True, smooth=0), rim, ink * .8)
    if bell_: bell(M @ Matrix.Translation((0, -r * sy * (1 + th * 1.2), -h * .30)), r * bell_, ink * .9)
    if tag_: a = M @ V((-r * .62, -r * sy * .86, -h * .5)); nn = M.to_3x3() @ V((-.5, -1, 0)); leaf([a, a - UP * h * .55, a - UP * h * 1.15], [.2 * h, .42 * h, 0], .3, nn, 0, 'mark', .5)
def smallcollar(M, r, h, rim='metal', n=8, bell_=.42, ink=.7, pal='field'):
    """The same, for the many: a band, two rims, a bell."""
    R = lambda q, z: [M @ v for v in ring((0, 0, z), r * q, None, n, 2, phase=-pi / 2)]
    T(loft([R(.96, -h * .5), R(1.1, 0), R(.96, h * .5)], closed=True, smooth=0), pal, ink)
    for z in (-1, 1): T(loft([R(.96, z * h * .34), R(1.24, z * h * .46), R(.96, z * h * .66)], closed=True, smooth=0), rim, ink * .8)
    b = r * bell_; o = V((0, -r * 1.12 - b * .5, -h * .3)); T(loft([[M @ (o + q) for q in ring((0, 0, z * b), k * b, None, 6)] for z, k in ((-1.1, .35), (-.4, 1.), (.4, 1.), (1.1, .35))], (True, True), 25), rim, ink * .9); raw([M @ (o + V((x * b, -b * 1.02, z * b))) for x, z in ((-.5, -.22), (.5, -.22), (.12, -.55), (-.12, -.55))], [(0, 1, 2, 3)], 'ink', 0., 0., M.to_3x3() @ V((0, -1, 0)))
def hungcollar(p, r, d, seed=0, rim='metal'):
    """One hanging on a peg at p, seen from d: an oval on edge, its bell at the bottom."""
    rg = random.Random(seed); d = V((d.x, d.y, 0)).normalized(); s = d.cross(UP); n = (d + s * rg.uniform(-.5, .5) + UP * .30).normalized(); down = (UP * -1 + n * n.z).normalized(); c = V(p) + down * r
    smallcollar(frame(c, n, down), r, r * .72, rim)
def rope_(c, X, Y, w, n=9, pal='hide', ink=.5, k=1.):
    """A turn of rope round something."""
    c, X, Y = V(c), V(X), V(Y); Z = X.cross(Y).normalized(); T(loft([[p + Z * w, p + o * w * 1.3, p - Z * w] for p, o in ((c + X * C(a) * k + Y * S(a) * k, (X * C(a) + Y * S(a)).normalized()) for a in [2 * pi * i / n for i in range(n)])], closed=True, smooth=0), pal, ink)
def whistle(M, L, cord=True):
    """The bone whistle: a short curved horn with three holes, its mouth to +z; the cord in her colour."""
    P = [V((x * L, 0, z * L)) for x, z in ((.10, .52), (-.03, .28), (-.07, .0), (.0, -.28), (.20, -.50))]; q = spline(P, 11); T(tube([M @ v for v in P], [.050 * L, .070 * L, .092 * L, .105 * L, .13 * L], 7, 8, smooth=25), 'bone', 1.); e = q[-1]; d = (q[-1] - q[-2]).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X)
    raw([M @ v for v in ring(e + d * .004, .098 * L, None, 7, 2, X, Y)], [tuple(range(7))], 'ink', 0., 0., M.to_3x3() @ d)
    for i, r in ((0, .062), (8, .122)): c = q[i]; t = (q[min(i + 1, 10)] - q[max(i - 1, 0)]).normalized(); X = t.orthogonal().normalized(); Y = t.cross(X); T(loft([[M @ v for v in ring(c + t * h, r * L * k, None, 7, 2, X, Y)] for h, k in ((-.03 * L, .9), (-.024 * L, 1.2), (.024 * L, 1.2), (.03 * L, .9))], (True, True), 0), 'metal', .6)
    for i in (3, 5, 7): t = (q[i + 1] - q[i - 1]).normalized(); s = V((-t.z, 0, t.x)); w = (.090 + .004 * i) * L; raw([M @ (q[i] + V((0, -w * 1.02, 0)) + t * a * .040 * L + s * b * .034 * L) for a, b in ((-1, 0), (-.5, .9), (.5, .9), (1, 0), (.5, -.9), (-.5, -.9))], [tuple(range(6))], 'ink', 0., 0., M.to_3x3() @ V((0, -1, 0)))

# ------------------------------------------------------------------ the head: the corner of the mouth at the origin, looking to -y
SK = [(0, 1), (.52, .92), (1, .34), (.92, -.40), (.55, -1), (0, -1)]
def head(lv, h=0, k_ear=1., tongue=False, shut=False, jaw=GAPE):
    HD = spar([(V((0, .40, .06)), .15, .15, .17), (V((0, .22, .11)), .245, .215, .23), (V((0, .02, .13)), .262, .215, .20), (V((0, -.12, .115)), .205, .165, .13), (V((0, -.20, .100)), .152, .118, .105), (V((0, -.40, .078)), .122, .092, .085), (V((0, -.585, .062)), .104, .078, .070), (V((0, -.645, .055)), .070, .050, .050)], 'own', (0, 0, 1), SK, 1.4, 20)
    sf = Surf([HD]); q = lambda s, y, z, o=.012: (lambda t: t[0] + t[1] * o)(sf((0, y, z), (-s, 0, 0)))
    spar([(V((0, .42, .20)), .07, .05, .04), (V((0, .22, .315)), .135, .045, .05), (V((0, .02, .335)), .150, .045, .05), (V((0, -.12, .270)), .110, .040, .05), (V((0, -.21, .210)), .070, .034, .05), (V((0, -.42, .162)), .056, .030, .04), (V((0, -.58, .130)), .050, .022, .03)], 'ownD', (0, 0, 1), [(0, 1), (.7, .5), (1, -.4), (.5, -1), (0, -1)], .8, 0)
    T(loft([[V((x * .078 * k, -.60 - d, .082 + z * .060 * k)) for x, z in ((0, 1), (.8, .7), (1, -.1), (.45, -.9), (-.45, -.9), (-1, -.1), (-.8, .7))] for d, k in ((0, 1.), (.075, 1.05), (.105, .55))], (True, True), 25), 'ink', .8)
    N = V((0, 0, 1))
    for s in (-1, 1):
        # the eye: a black cut, a hard light in it, a brow like a wing
        leaf([q(s, -.255, .070), q(s, -.150, .125), q(s, -.02, .150), q(s, .135, .185)], [.010, .066, .072, 0], .22, (s, -.4, .2), 0, 'ink', 0)
        if shut: leaf([q(s, -.200, .095, .024), q(s, -.090, .110, .024), q(s, .06, .160, .024)], [0, .016, 0], .3, (s, -.4, .2), 0, 'own', 0)
        elif h < 4: leaf([q(s, -.225, .078, .026), q(s, -.110, .122, .030), q(s, .080, .160, .026)], [.004, .046, 0], .3, (s, -.4, .2), 0, 'glow', 0)
        leaf([q(s, -.330, .125, .02), q(s, -.190, .185, .030), q(s, -.03, .245, .034), V((s * .262, .17, .33)), V((s * .33, .36, .38))], [.018, .040, .046, .040, 0], .5, (s * .7, -.35, .7), 0, 'ownD' if lv < 6 else 'metal', .9)
        # war paint down the cheek, whisker dots
        leaf([q(s, -.17, .025, .022), q(s, -.02, .010, .022), q(s, .12, .030, .022), q(s, .27, .100, .022)], [0, .036, .044, 0], .2, (s, 0, 0), 0, 'field', 0)
        # the lip and the teeth of the upper jaw
        leaf([(s * .070, -.590, .000), (s * .108, -.40, -.004), (s * .128, -.20, -.006), (s * .185, -.04, -.03)], [.014, .022, .026, .010], .5, (s, 0, -.5), 0, 'ink', 0)
        for y, L, w in ((-.545, .200 if h < 2 or s > 0 else .09, .036), (-.38, .080, .026), (-.28, .090, .028), (-.17, .070, .024)): x = .070 + .055 * sm(-.55, -.16, y); leaf([(s * x, y, .010), (s * (x + .004), y - .012, .01 - L * .55), (s * (x - .006), y + .02, .01 - L)], [w, w * .72, 0], .8, (s, 0, 0), 0, 'bone' if lv < 6 or L < .1 else 'metal', .6)
        # cheeks: long pointed fur
        for (y, z), d, L, w, pal in (((.18, .24), (.50, .90, .30), .30, .085, 'ownD'), ((.10, -.10), (.50, .62, -.74), .26, .085, 'ownD'), ((.20, .13), (.68, .90, .10), .36, .110, 'own'), ((.16, .0), (.74, .74, -.34), .27, .100, 'own')): fur((s * .21, y, z), (s * d[0], d[1], d[2]), L, w, (s, -.6, .1), pal, (0, .6, -.6), .16, .9, 0)
        # ears, laid back
        e = V((s * .150, .10, .27)); k = k_ear * (1. if h < 1 or s > 0 else .62); E = [e, e + V((s * .075, .10, .14)) * k, e + V((s * .125, .27, .27)) * k, e + V((s * .130, .47, .36)) * k]; leaf(E, [.085, .115, .080, 0 if k == k_ear else .05], .34, (s * .75, -.75, .35), 0, 'ownD' if lv < 6 else 'own', 1.2); leaf([v + V((s * .026, -.030, .010)) for v in (E[0].lerp(E[1], .3), E[1], E[2], E[2].lerp(E[3], .6))], [.03, .066, .042, 0], .2, (s * .75, -.75, .35), 0, 'ink' if lv < 6 else 'field', 0)
    # the lower jaw, wide open; the tongue
    T(loft([[V((x, y, z)) for y, z in ((.10, .02), (-.30, .03), (-.20 * C(jaw) - .02, -.26 * S(jaw)), (.10, -.14))] for x in (-.125, .125)], (True, True), 0), 'ink', 0)
    with group(Matrix.Rotation(jaw, 4, 'X')):
        spar([(V((0, .20, -.04)), .155, .04, .12), (V((0, .02, -.035)), .165, .04, .130), (V((0, -.20, -.02)), .128, .030, .105), (V((0, -.42, -.005)), .092, .025, .080), (V((0, -.515, .008)), .050, .018, .045)], 'own', (0, 0, 1), [(0, 1), (.9, 1), (1, .2), (.6, -.8), (0, -1)], 1.2, 0)
        raw([V((x, y, .020 + .02 * (y < -.3))) for x, y in ((-.115, .0), (.115, .0), (.092, -.22), (.058, -.46), (-.058, -.46), (-.092, -.22))], [(0, 1, 2, 5), (5, 2, 3, 4)], 'ink', 0., 0., UP)
        P = [(0, .02, .03), (0, -.16, .075), (0, -.32, .085), (0, -.44, .120)] if not tongue else [(0, .02, .03), (.01, -.22, .07), (.05, -.46, .07), (.10, -.62, -.05), (.12, -.70, -.22)]; leaf(P, [.075, .088, .074, .0] if not tongue else [.075, .09, .09, .08, .02], .35, UP, 0, 'flesh', .6)
        for s in (-1, 1):
            leaf([(s * .062, -.470, .012), (s * .068, -.485, .080), (s * .056, -.470, .165)], [.030, .024, 0], .8, (s, 0, 0), 0, 'bone' if lv < 6 else 'metal', .6)
            for y in (-.33, -.19): x = .080 + (y + .46) * .16; leaf([(s * x, y, .008), (s * x, y + .008, .078)], [.024, 0], .8, (s, 0, 0), 0, 'bone', .5)
            fur((s * .10, .02, -.10), (s * .42, .75, -.62), .32, .08, (s, 0, -.2), 'own', (0, 1, 0), .1, .8, 0)
        for x, y, L in ((0, -.36, .17), (-.05, -.22, .22), (.05, -.22, .22)): fur((x, y, -.07), (x, .75, -.8), L, .055, (x * 4, 0, -1), 'own', (0, 1, 0), .1, .7, 0)
def antler(s, lv, cut_=False):
    """An antler from the crown of the skull: back and out, then up past the crystal. World up is -y here, behind him is +z."""
    k = (0, 0, .84, .87, .90, .87, .81)[lv]; tall = 1 + .05 * max(0, lv - 3); pal = 'bone' if lv < 6 else 'hair'; o = V((s * .105, .04, .30)); at = lambda x, y, z: o + V((s * x, y * tall, z)) * k; P = [at(0, 0, -.03), at(.13, .03, .13), at(.31, -.05, .24), at(.42, -.30, .26), at(.41, -.62, .17), at(.27, -.92, .08)]
    if cut_: P = P[:3] + [at(.36, -.15, .26)]
    n = 11; C_ = spline(P, n); r = [.062 * k * (1 - (i / (n - 1)) ** 1.6 * (1. if not cut_ else .3)) + .002 for i in range(n)]; T(tube(C_, r, 5, n, smooth=25), pal, 1.)
    if cut_: return
    T_ = ((2, (.05, -.30, .02), .046), (5, (.24, -.12, .16), .044), (7, (.20, -.24, .10), .040)) + (((9, (.14, -.24, .12), .034),) if lv >= 4 else ()) + (((4, (-.10, -.22, .14), .034),) if lv >= 5 else ())
    for i, d, w in T_: b = C_[i]; d = V((s * d[0], d[1], d[2])) * k; leaf([b, b + d * .5 + V((s * .02, .02, .02)), b + d * 1.05 - V((0, .03, 0))], [w * k, w * k * .85, 0], .9, (0, -.2, 1), 0, pal, .8); lv >= 5 and leaf([b + d * .62 + V((s * .014, .012, .01)), b + d * .80, b + d * 1.10 - V((0, .03, 0))], [w * k * .75, w * k * .74, 0], 1.0, (0, -.2, 1), 0, 'metal', .7)
    if lv >= 3: c = C_[1]; t = (C_[2] - C_[0]).normalized(); X = t.orthogonal().normalized(); Y = t.cross(X); T(loft([ring(c + t * z, .062 * k * q_, None, 6, 2, X, Y) for z, q_ in ((-.03, .9), (-.024, 1.25), (.024, 1.2), (.03, .9))], (True, True), 0), 'metal', .7)

# ------------------------------------------------------------------ the body, looking to -y; z as it is in the world
SEC = ((-.04, .15, .43, .40, .40), (.16, .15, .46, .40, .43), (.36, .08, .42, .40, .40), (.56, -.02, .385, .40, .35), (.72, -.03, .33, .36, .30), (.86, .03, .255, .27, .24), (.95, .07, .20, .21, .20))
class Body:
    def __init__(s, p):
        lv = s.lv = p.lv; s.w = WK[lv]; s.z0 = Z0[lv]; s.h = hinge(lv); s.k = HK[lv]; s.zn = s.h.z - .30 * s.k; s.H = s.zn - s.z0; s.M = facing((0, 0, 0), polar(SEEN + PHI))
    def z(s, f): return s.z0 + f * s.H
    def sec(s, f):
        for a, b in zip(SEC, SEC[1:]):
            if f <= b[0] or b is SEC[-1]: t = clamp((f - a[0]) / (b[0] - a[0])); return [mix(x, y, t) * s.w for x, y in zip(a[1:], b[1:])]
def paw(M, w, ln, h, pal='own', claws='ink'):
    """A carved paw: three knuckles and their claws, the ankle over the origin, toes to -y."""
    T(loft([[M @ V((x * w * q, y, z * h * t)) for x, z in ((-1, 0), (-1, .55), (-.55, 1), (.55, 1), (1, .55), (1, 0))] for y, q, t in ((w * .85, .75, .9), (0, .95, 1.1), (-ln * .55, 1.02, .85))], (True, True), 0), pal, 1.1)
    for i in (-1, 0, 1):
        x = i * w * .66; T(loft([[M @ V((x + a * w * .33 * q, y, b * h * t)) for a, b in ((-1, 0), (-.9, .7), (0, 1.05), (.9, .7), (1, 0))] for y, q, t in ((-ln * .35, .9, .85), (-ln * .72, 1.05, .80), (-ln * .98, .75, .45))], (True, True), 0), pal, .8)
        leaf([M @ V((x, -ln * .88, h * .30)), M @ V((x, -ln * 1.12, h * .30)), M @ V((x, -ln * 1.28, .0))], [w * .15, w * .13, 0], .9, M.to_3x3() @ V((1, 0, 0)), 0, claws, .5)
def torso(B, d):
    """Chest and back in one, of carved staves; the haunches; ink grooves between the staves."""
    w = B.w; S_ = [kr((0, y, B.z(f)), rx, yf, yb, .03 * w, 14, p=2.2) for f, (y, rx, yf, yb) in ((q[0], B.sec(q[0])) for q in SEC)]; dark = d == 4; tag('cttorso'); o = [T(loft(S_, (True, True), 0), 'own' if not dark else 'skinD', 1.5)]
    for s in (-1, 1):
        tag('cthaunch%d' % s); z = lambda f: B.z0 + f * min(B.H, 1.55); o.append(T(loft([kr((s * x * w, y * w, z(f)), rx * w, yf * w, yb * w, .02, 10, yaw=-s * .10) for f, x, y, rx, yf, yb in ((-.02, .36, .05, .17, .30, .27), (.09, .40, .06, .205, .37, .33), (.24, .41, .06, .205, .37, .35), (.38, .37, .08, .17, .29, .32), (.48, .30, .11, .10, .17, .22))], (True, True), 0), 'own' if not dark else 'skinD', 1.3))
        paw(Matrix.Translation((s * .47 * w, -.28 * w, B.z0)) @ Matrix.Rotation(s * .12, 4, 'Z'), .115 * w, .24 * w, .135 * w)
    return o
def foreleg(B, s, stub=False):
    """A trunk of a leg, bound with rope, a bracer in her colour over the paw."""
    w = B.w; x = s * .205 * w; top_ = B.z(.60); y0, y1 = -.20 * w, -.385 * w; P = [(top_, y0, .155, .18), (B.z(.42), mix(y0, y1, .45), .130, .150), (B.z(.20), mix(y0, y1, .85), .105, .112), (B.z0 + .10 * w, y1, .100, .105), (B.z0 + .02, y1, .115, .12)]
    if stub: P = P[:2] + [(B.z(.36), mix(y0, y1, .55), .115, .13)]
    tag('ctleg%d' % s); T(loft([kr((x * (1 + .06 * i), y, z), rx * w, r * w, r * w, .02, 9) for i, (z, y, rx, r) in enumerate(P)], (True, True), 0), 'own', 1.2)
    if stub: z, y = P[-1][:2]; [leaf([(x + a * .06, y + b * .06, z + .05), (x + a * .07, y + b * .07, z - L)], [.045, 0], .8, (0, -1, 0), 0, 'hide', .7) for a, b, L in ((-1, .3, .13), (.2, -1, .17), (1, .4, .09), (0, 1, .12))]; return
    paw(Matrix.Translation((x * 1.24, y1, B.z0)) @ Matrix.Rotation(s * .06, 4, 'Z'), .125 * w, .25 * w, .145 * w)
    tag('ctleg%dbit' % s)
    rope_((x * 1.16, mix(y0, y1, .88), B.z(.18)), XX * .113 * w, YY * .123 * w, .026, 8)
    if B.lv >= 1: rope_((x * 1.05, mix(y0, y1, .52), B.z(.40)), XX * .136 * w, YY * .158 * w, .024, 8)
BURN = {}
def cloak(B, objs, d):
    """The clan's blanket over back, shoulders and flanks, down to a zigzag hem; returns its surface."""
    sf = Surf(objs); w = B.w; f1, f0 = .84, .20 if B.lv < 5 else .15; VV = (0, .18, .35, .49, .62, 1.); nu, nv = 20, 5; top_ = 2.75; low = 2.10; rg = random.Random(4); G_ = []
    for i in range(nu + 1):
        u = i / nu * 2 - 1; r0 = 0; col = []; zig = i % 2; z1 = B.z(f1); up_ = 0 if d < 3 else (.24 if .05 < u < .72 or u < -.7 else 0) if d == 3 else .30 + .10 * S(i * 1.9); BURN[i] = up_ > 0; up_ = up_ * B.H * rg.uniform(.75, 1.2) - (.05 if zig else 0) * (up_ > 0); hem = B.z(f0 - .02 * abs(u)) - (.10 if zig else 0) - .16 * B.H * (1 - abs(u)) ** 1.5 * (B.lv > 0) + up_
        for j in range(nv + 1):
            v = VV[j]; z = mix(z1, max(hem, B.z0 + .03), v); a = pi + u * mix(top_, low, v ** .7); D = V((S(a), -C(a), 0)); c = V((0, .06 * w, z)); r = max(max((sf(V((0, c.y, zz)), D * -1)[0] - c).dot(D) for zz in ([z] if j < 2 else [z + q_ * .04 * B.H for q_ in range(-3, 6 if j == nv else 3)])) + (.030 if j < 3 else .042), r0 * (1.0 if v > .35 else .98)); r0 = r; col.append(c + D * (r + (.028 if zig else -.004) * v))
        G_.append(col)
    def fn(u, v): k = max(j for j in range(nv) if VV[j] <= v + 1e-6 or j == 0); i, j = u * nu, k + (v - VV[k]) / (VV[k + 1] - VV[k]); a, b = min(int(i), nu - 1), min(int(j), nv - 1); s, t = i - a, j - b; return G_[a][b].lerp(G_[a + 1][b], s).lerp(G_[a][b + 1].lerp(G_[a + 1][b + 1], s), t)
    N = lambda u, v: (lambda p: ((fn(min(1, u + .02), v) - fn(max(0, u - .02), v)).cross(fn(u, max(0, v - .03)) - fn(u, min(1, v + .03)))).normalized())(0)
    n0 = N(.5, .5); sg = 1 if n0.y > 0 else -1; NN = lambda u, v: N(u, v) * sg
    tag('roofcloak'); T_ = sheet(lambda u, v: fn(u, VV[int(round(v * nv))]), nu, nv, .026, 'field', 'ink', 1.4, 24, ref=(0, .05, B.z(.4)))
    tag('roofbit'); q = lambda u, v, o=.022: fn(u, v) + NN(u, v) * o
    for i in range(nu):          # the pale zigzag over the hem, a line of it along the edge
        a, b = i / nu, (i + 1) / nu
        if BURN[i] or BURN[i + 1]:
            if i % 3 == 0: leaf([q(a, .97, .024), q((a + b) / 2, .90, .024), q(b, .97, .024)], [.004, .026, .004], .3, NN(a, .9), 0, 'glow', 0)
            continue
        va, vb = (.64, .79) if i % 2 else (.79, .64); th = .10; raw([q(a, va, .026), q(b, vb, .026), q(b, vb + th, .026), q(a, va + th, .026)], [(0, 1, 2), (0, 2, 3)] if i % 2 == 0 else [(0, 1, 3), (1, 2, 3)], 'mark', 0., 0., NN((a + b) / 2, .8))
    if B.lv >= 5: [raw([q(i / nu, .93), q((i + 1) / nu, .93), q((i + 1) / nu, 1.), q(i / nu, 1.)], [(0, 1, 2, 3)], 'metal', 0., 0., NN((i + .5) / nu, .95)) for i in range(nu) if not (BURN[i] or BURN[i + 1])]
    for s in (0, 1): leaf([q(abs(s - .012), v, .012) for v in (.02, .25, .5, .75, 1.)], [.020, .022, .022, .022, .016], .6, NN(abs(s - .02), .5), 0, 'metal' if B.lv >= 2 else 'hide', .7)
    return q, NN
def hole(Q, u, v, a, b, seed, tags):
    """Burnt through the blanket and the staves under it: black, two charred ribs across."""
    q, N = Q; n = N(u, v); M = frame(q(u, v, 0), UP - n * UP.dot(n), n); bite(rag(M, a, b, .17, seed), 'ink', tags, .7); tag('char')
    for k in (-.45, .30): T(tube([M @ V((k * a, .010, b * 1.0)), M @ V((k * a * 1.3, .006, -b * 1.0))], [.016, .018], 4, 2, smooth=0), 'leather', .6)
    T(tube([M @ V((-a * 1.0, -.004, b * .15)), M @ V((a * 1.0, -.004, -.1 * b))], [.014, .014], 4, 2, smooth=0), 'leather', .6)
def ruff(B, d=0):
    """The mane over the shoulders, and the bib between the forelegs."""
    w = B.w; rg = random.Random(9); dark = d == 4
    for j, (f, n, L, wd, out, pal) in enumerate(((.76, 11, .42, .120, .02, 'ownD'), (.86, 11, .46, .130, .02, 'own'), (.955, 10, .40, .098, .0, 'own'))[0 if B.lv >= 1 else 1:][:2 if dark else 3]):
        y, rx, yf, yb = B.sec(f)
        for i in range(n):
            if dark and (i * 5 + j) % 7 < 3: continue
            a = 2 * pi * (i + .5 * (j % 2)) / n; D = V((S(a), -C(a), 0)); r = V((S(a) * rx, -C(a) * (yf if C(a) > 0 else yb), 0)).length + out; l = L * w * rg.uniform(.88, 1.14) * (1.15 if C(a) > .3 else .92); c = V((0, y, B.z(f))); leaf([c + D * r * .80 + UP * .05, c + D * (r + .10 * w) - UP * l * .40, c + D * (r + .075 * w) - UP * l], [wd * w * .8, wd * w, 0], .42, D + UP * .35, 0, pal if not dark else ('skinD', 'ownD')[i % 2], 1.)
    for j, (f, n) in enumerate(((.34, 1), (.44, 2), (.54, 3), (.63, 2))):
        y, rx, yf, yb = B.sec(f)
        for i in range(n): x = (i - (n - 1) / 2) * .15 * w; c = V((x, y - yf * (1 - .5 * (x / rx) ** 2), B.z(f))); leaf([c + V((0, .06, .08)), c + V((x * .1, -.055, -.06)), c + V((x * .1, -.02, -.32 * w))], [.085 * w, .10 * w, 0], .45, (x * 3, -1, .2), 0, 'skinD' if dark else 'own' if j < 3 or i % 2 == 0 or not B.lv else 'ownD', .9)
def neck(B, d):
    """From between the shoulders up to the skull, and the great collar round it."""
    h, k, w, lv = B.h, B.k, B.w, B.lv; a = V((0, .02 * w, B.z(.80))); b = h + V((0, .16, -.20)) * k; P = [a, a.lerp(b, .5) + V((0, .035, 0)), b]; tag('hatneck'); r = [.245 * w, .225 * k * .92, .215 * k]; T(loft([[q for q in kr(P_, rr, rr * 1.02, rr, .02, 10, pitch=0)] for P_, rr in zip(spline(P, 5), spline(r, 5))], (True, True), 0), 'own', 1.2)
    t = (b - a).normalized(); c = a.lerp(b, .42); q = frame(c, t + V((0, -.30, 0)), (-.62, -1, 0)); rr = .285 * mix(w, k, .5) * 1.05; hh = .25 * mix(w, k, .5) * (.8 if lv == 0 else 1); tag('hatcollar'); collar(q, rr, hh, 'metal' if lv else 'hide', 12, .40 if lv else .34, ink=1.1, tag_=False)
    if lv >= 2:
        for i in range(8):
            a_ = 2 * pi * (i + .5) / 8; u = V((S(a_), -C(a_), 0)); m = q @ (u * rr * 1.09); n = q.to_3x3() @ u; o = n.cross(q.to_3x3() @ UP); e = q.to_3x3() @ UP
            if lv >= 6: leaf([m - n * .02 - e * .05 * k, m + n * .12 * k - e * .03 * k, m + n * .25 * k + e * .10 * k], [.050 * k, .044 * k, 0], .6, e, 0, 'metal', .8); continue          # a crown of blades
            T(loft([[m + (o * x + e * z) * .032 * k * s_ + n * y for x, z in ((-1, 0), (0, -1), (1, 0), (0, 1))] for s_, y in ((1, 0), (.6, .03), (.05, .05 + .012 * lv))], (True, True), 0), 'metal', .5)
    # fur between the collar and the jaw
    rg = random.Random(3)
    for i in range(9): a_ = 2 * pi * i / 9; D = V((S(a_), -C(a_), 0)); c_ = a.lerp(b, .93); rr_ = .20 * k; l = .22 * k * rg.uniform(.9, 1.15); leaf([c_ + D * rr_ * .85 + UP * .04, c_ + D * (rr_ + .055 * k) - UP * l * .45, c_ + D * (rr_ + .06 * k) - UP * l], [.075 * k, .085 * k, 0], .4, D + UP * .3, 0, 'own' if i % 3 else 'ownD', .9)
    return q, rr, hh
def tail(B):
    """It lies round him on the camera's side... a long brush that ends in a point."""
    w = B.w; z = B.z0; tag('cttail'); P = [V((.05 * w, .50 * w, z + .22)), V((-.30 * w, .68 * w, z + .13)), V((-.64 * w, .50 * w, z + .12)), V((-.80 * w, .18 * w, z + .12)), V((-.78 * w, -.10 * w, z + .22))]; sweep(P, [(r * w, r * w, r * w) for r in (.09, .13, .15, .12, .0)], 'own', UP, .1, 7, 1.2, 0, 9); C_ = spline(P, 9)
    for i, L in ((2, .30), (4, .36), (5, .34), (6, .30)): c = C_[i]; t = (C_[i + 1] - C_[i - 1]).normalized(); s = t.cross(UP).normalized(); [leaf([c - t * .14 * w + s * e * .05 * w, c + s * e * .15 * w, c + s * e * .15 * w + t * L * .55, c + s * e * .10 * w + t * L], [.01, .06 * w, .055 * w, 0], .6, UP, 0, 'ownD' if i > 4 else 'own', .8) for e in (-1, 1)]

# ------------------------------------------------------------------ what men have built on him
def bow_(M, L, aim=0.):
    """A war bow on a post, its arrow to -y, the bow standing in the plane of y and z."""
    R = M.to_3x3(); X = R @ XX; P = [(0, .13, .52), (0, -.02, .36), (0, -.13, .10), (0, -.13, -.10), (0, -.02, -.36), (0, .13, -.52)]; leaf([M @ (V(q) * L) for q in [(0, .06, .60)] + P + [(0, .06, -.60)]], [0, .022 * L, .036 * L, .044 * L, .044 * L, .036 * L, .022 * L, 0], 1.0, X, 0, 'bone', 1.)
    T(tube([M @ V((0, .135 * L, .50 * L)), M @ V((0, .32 * L, 0)), M @ V((0, .135 * L, -.50 * L))], [.008, .008, .008], 4, 3, smooth=0), 'hide', .4); T(tube([M @ V((0, .34 * L, 0)), M @ V((0, -.52 * L, 0))], [.014, .014], 4, 2, smooth=0), 'wood', .6)
    leaf([M @ V((0, -.48 * L, 0)), M @ V((0, -.55 * L, 0)), M @ V((0, -.74 * L, 0))], [.012, .055 * L, 0], .5, X, 0, 'metal', .7)
    for z in (-1, 1): leaf([M @ V((0, .20 * L, z * .012)), M @ V((0, .30 * L, z * .070 * L)), M @ V((0, .40 * L, z * .065 * L))], [.014, .045 * L, .006], .3, X, 0, 'field', .5)
def quiver(c, d, h, n=4):
    c, d = V(c), V(d).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X); T(loft([ring(c + d * z * h, r, None, 6, 2, X, Y) for z, r in ((0, .040), (.62, .058), (.64, .066), (.72, .066))], (True, True), 0), 'leather', .8)
    for i in range(n): e = c + (X * C(i * 2.2) + Y * S(i * 2.2)) * .034 + d * h * .7; t = d + (X * C(i * 2.2) + Y * S(i * 2.2)) * .12; leaf([e, e + t * h * .28, e + t * h * .34, e + t * h * .55, e + t * h * .60], [.007, .007, .026, .026, 0], .3, SELF, 0, 'mark' if i % 2 else 'field', .5)
def blind(B, Q, s, d):
    """A hunting blind at a shoulder: a half ring of planks on struts, a hide in her colour round the rail, and a great bow."""
    lv, w = B.lv, B.w; f = .50; y, rx, yf, yb = B.sec(f); c = V((s * (rx + .02), y - .10 * w, B.z(f))); r = (.30 + .012 * lv) * w; n = 5; A = [s * (pi / 2 + (i / (n - 1) - .5) * pi * .92) for i in range(n)]; T0 = 'ctnest%d' % s; tag(T0); m = 'metal' if lv >= 2 else 'iron'
    at = lambda a, q, z: c + V((S(a), -C(a), 0)) * q + UP * z; inn = c - V((s * .16, 0, 0))
    T(loft([[inn + YY * -r * .9 + UP * z] + [at(a, r * k, z) for a in A] + [inn + YY * r * .9 + UP * z] for z, k in ((-.055, .92), (-.045, 1.), (0, 1.))], (True, True), 0), 'wood', 1.1)
    for a in A[1:-1]: b = at(a, r * .86, -.04); T(tube([b, V((s * rx * .80, c.y + (b.y - c.y) * .3, c.z - .34 * w))], [.026, .024], 5, 2, smooth=0), 'leather', .7)
    h = .17 + .008 * lv; tag(T0)          # the hide hung round it
    vs = [at(mix(A[0], A[-1], i / 6), r * 1.05, 0) for i in range(7)]; fn = lambda u, v: vs[int(round(u * 6))] + (vs[int(round(u * 6))] - c).normalized() * (.028 * v) + UP * mix(h * .92, -.12 - (.07 if int(round(u * 6)) % 2 else 0), v); sheet(fn, 6, 1, .018, 'field', 'ink', 1., 20, ref=(c.x, c.y, c.z)); tag('bit')
    for i in range(6): a_, b_ = fn(i / 6, 0).lerp(fn(i / 6, 1), .5), fn((i + 1) / 6, 0).lerp(fn((i + 1) / 6, 1), .5); o = ((a_ + b_) / 2 - c).normalized() * .020; o.z = 0; za, zb = (-.055, .005) if i % 2 else (.005, -.055); raw([a_ + o * 1. + UP * za, b_ + o + UP * zb, b_ + o + UP * (zb + .040), a_ + o + UP * (za + .040)], [(0, 1, 2, 3)], 'mark', 0., 0., o)
    tag(T0)
    for i, a in enumerate(A): b = at(a, r * 1.0, -.03); T(loft([ring(b + UP * z, q_, None, 5) for z, q_ in ((0, .024), (h + .02, .022), (h + .10, 0))], (True, True), 0), 'wood', .7)
    a = s * (pi / 2 - .15); b = at(a, r * .92, h + .02)
    FA = Matrix.Rotation(.25 if s < 0 else -.25, 4, 'Z') @ Matrix.Rotation(-.22, 4, 'X'); L = (.58 + .03 * lv) * w; tag('ctarc%d' % s); T(tube([at(a, r * .92, 0), b + UP * .06], [.030, .024], 5, 2, smooth=0), 'leather', .7); bow_(Matrix.Translation(b + UP * .12) @ FA, L)
    tag(T0); quiver(at(s * (pi - .55), r * .84, .0), V((s * .16, .10, 1)), .30, 3)
    return c, r
def fallenleg(w):
    """A foreleg that has broken off, standing on its paw at the origin."""
    T(loft([kr((0, 0, z * w), r_ * w, r_ * 1.05 * w, r_ * 1.05 * w, .02, 8) for z, r_ in ((.02, .115), (.12, .102), (.36, .110), (.66, .135))], (True, True), 0), 'own', 1.1); paw(Matrix.Identity(4), .125 * w, .25 * w, .145 * w); [leaf([(a * .07, b * .07, .62 * w), (a * .07, b * .07, .62 * w + L)], [.045, 0], .8, (0, -1, 0), 0, 'hide', .7) for a, b, L in ((-1, .3, .13), (.2, -1, .17), (1, .4, .09))]; [rope_((0, 0, z * w), XX * .112 * w, YY * .118 * w, .016) for z in (.24, .29)]
def cub(M, k, coat='own', dark='ownD', ear=0, howl=1.):
    """A beast that has stayed: small, sitting, howling along; its own collar on."""
    q = lambda *v: V(v) * k; n0 = len(F.new)
    with group(M):
        T(loft([kr(q(0, y, z), rx * k, yf * k, yb * k, 0, 8) for z, y, rx, yf, yb in ((0, .06, .15, .14, .18), (.09, .06, .17, .15, .19), (.24, .0, .125, .12, .13), (.36, -.01, .085, .09, .09), (.44, .01, .07, .07, .07))], (True, True), 0), coat, .9)
        for s in (-1, 1):
            T(loft([kr(q(s * x, y, z), .040 * k, .055 * k, .040 * k, 0, 5) for z, x, y in ((.24, .07, -.07), (.0, .08, -.16))], (True, True), 0), coat, .7)
            T(loft([kr(q(s * .13, .06, z), .065 * k, .13 * k, .11 * k, 0, 7) for z in (.0, .12)] + [kr(q(s * .11, .07, .19), .03 * k, .06 * k, .06 * k, 0, 7)], (True, True), 0), coat, .8)
        leaf([q(.02, .20, .06), q(.12, .32, .05), q(.24, .28, .09), q(.30, .16, .16)], [.05 * k, .075 * k, .055 * k, 0], .8, (0, 0, 1), 0, dark, .9)
        smallcollar(Matrix.Translation(q(0, -.0, .40)) @ Matrix.Rotation(.12, 4, 'X'), .092 * k, .075 * k, 'metal', 7, .46, .6)
        with group(Matrix.Translation(q(0, .01, .52)) @ Matrix.Rotation(-(.95 * howl), 4, 'X')):
            spar([(q(0, .10, .0), .055 * k, .06 * k, .07 * k), (q(0, .0, .015), .092 * k, .078 * k, .075 * k), (q(0, -.09, .005), .060 * k, .045 * k, .035 * k), (q(0, -.21, .0), .036 * k, .028 * k, .022 * k)], coat, (0, 0, 1), SK, .9, 0); leaf([q(0, -.195, .012), q(0, -.225, .004), q(0, -.235, -.01)], [.026 * k, .028 * k, .01 * k], .9, (0, -1, .3), 0, 'ink', .4); leaf([q(0, -.04, -.05), q(0, -.13, -.075), q(0, -.185, -.085)], [.045 * k, .036 * k, 0], .5, UP, 0, coat, .6)
            for s in (-1, 1):
                rib([(q(s * .060, -.100, .026), V((s, -.3, .3))), (q(s * .098, -.030, .036), V((s, -.3, .3))), (q(s * .100, .03, .042), V((s, -.3, .3)))], .020 * k, 'ink'); rib([(q(s * .070, -.080, .030), V((s, -.3, .3))), (q(s * .102, -.028, .040), V((s, -.3, .3))), (q(s * .103, .010, .042), V((s, -.3, .3)))], .010 * k, 'glow', 1.)
                if ear < 2: e = q(s * .055, .03, .065); leaf([e, e + q(s * .035, .03, .07) * (1 + .5 * ear), e + q(s * .05, .08, .15) * (1 + .5 * ear)], [.034 * k, .040 * k * (1 + .4 * ear), 0], .4, (s * .5, -1, .2), 0, dark, .8)
                else: e = q(s * .06, .02, .06); T(tube([e, e + q(s * .10, .0, .03), e + q(s * .15, -.08, .02), e + q(s * .12, -.16, .05)], [.034 * k, .032 * k, .022 * k, 0], 5, 6, smooth=0), 'bone', .7)
def rack(b, X, w, h, n, seed, m):
    """Two posts, a pole, and collars on it."""
    b, X = V(b), V(X).normalized(); D = X.cross(UP); D = D if D.dot(b) > 0 else -D; [T(loft([ring(b + X * s * w + UP * z, r, None, 5) for z, r in ((0, .030), (h + .02, .026), (h + .10, 0))], (True, True), 0), 'wood', .8) for s in (-1, 1)]; T(tube([b - X * (w + .08) + UP * h, b + X * (w + .08) + UP * (h - .02)], [.022, .020], 5, 2, smooth=0), 'leather', .8)
    for i in range(n): hungcollar(b + X * (mix(-w, w, (i + .5) / n)) + UP * (h + .01) + D * .025, (.085, .068, .095, .075)[(i + seed) % 4], D, seed + i, m)

def deck(p, B):
    """The logs he sits on, a den under them; from level 4 a gallery round it."""
    lv = p.lv; z0 = B.z0; tag('wall'); W = p.W = Tw([(.09, .68, 0, 0), (z0 - .03, .645, 0, 0)]); W.skin('ownD', 1.2); n = max(2, int(round((z0 - .12) / .115))); r_ = (z0 - .11) / n / 2
    for j in range(n):
        z = .11 + r_ * (2 * j + 1)
        if lv >= 4 and z < .26: continue
        for i in range(6):
            a, b = W.v(i, z), W.v(i + 1, z); d = (b - a).normalized(); e = .07 if (i + j) % 2 else .02; o = W.nrm(i, z) * .015; tag('ctlog%d' % j); T(loft([[c + W.nrm(i, z) * r_ * 1.05 * C(t) + UP * r_ * 1.02 * S(t) for t in [2 * pi * k / 6 + .5 for k in range(6)]] for c in (a - d * e + o, b + d * e + o)], (True, True), 0), 'wood', .9, back=('hide', lambda f: abs(f.normal.dot(d)) > .9))
    tag('ctfloor'); T(loft([[polar(az(i)) * r + UP * z for i in range(6)] for z, r in ((z0 - .045, .70), (z0 - .035, .735), (z0, .725))], (True, True), 0), 'wood', 1.1); tag('ctfloorbit')
    for x in (-.45, -.27, -.09, .09, .27, .45): L = .60 - abs(x) * .45; rib([(V((x, -L, z0 + .004)), UP), (V((x, L, z0 + .004)), UP)], .009, 'ink', ends=(.4, .4))
def gallery2(p, B, dd):
    lv = p.lv; z = .30 + .02 * (lv - 4); r = .90 + .015 * (lv - 4); tag('ctg'); T(loft([[polar(az(i)) * rr + UP * zz for i in range(6)] for zz, rr in ((z - .05, .60), (z - .05, r - .01), (z, r), (z, .60))], closed=True, smooth=0), 'wood', 1.2)
    for i in range(6): T(tube([polar(az(i)) * (r - .05) + UP * (z - .03), polar(az(i)) * .72 + UP * .08], [.034, .034], 5, 2, smooth=0), 'leather', .8)
    m = 'metal'; tag('merlon')
    for i in range(6):
        a, b = polar(az(i)) * (r - .02) + UP * z, polar(az(i + 1)) * (r - .02) + UP * z
        if i in (5, 0): a, b = (a, a.lerp(b, .55)) if i == 5 else (a.lerp(b, .45), b)          # the way to the den
        n = 3 if i not in (5, 0) else 2
        for k in range(n): c = a.lerp(b, k / n if i != 5 else k / n); T(loft([ring(c + UP * zz, q, None, 5) for zz, q in ((-.02, .028), (.17, .026), (.27, 0))], (True, True), 0), 'wood' if (k + i) % 2 or lv < 5 else 'hide', .7)
        T(tube([a + UP * .12, b + UP * .12], [.017, .017], 4, 2, smooth=0), 'hide', .5)

def arrows_(objs, n, seed, M, k=1.):
    """Arrows that have found him, from the enemy's side and the camera's."""
    sf = Surf(objs); rg = random.Random(seed); tag('keeparrow')
    for i in range(n):
        a = SEEN + (rg.uniform(-.5, 1.3) if i % 3 else rg.uniform(2.2, 3.6)); D = polar(a); z = M[0] + (M[1] - M[0]) * ((i * .618 + .2) % 1); s = D.cross(UP); h, nn = sf(s * rg.uniform(-.22, .22) + UP * z, D * -1); d = (D + UP * rg.uniform(.1, .5) + s * rg.uniform(-.3, .3)).normalized(); L = .30 * k
        T(tube([h - d * .05, h + d * L], [.013, .012], 4, 2, smooth=0), 'leather', .6); [leaf([h + d * L * .62, h + d * L * .80 + e * .040, h + d * L * 1.08 + e * .036], [.008, .026, .004], .3, d.cross(e), 0, 'hair', .5) for e in (d.cross(UP).normalized(), -d.cross(UP).normalized())]

def build(p):
    lv, d, G = p.lv, p.d, p.G; dd = d if d < 5 else 0; m = 'metal' if lv else 'iron'; footing(p, steps=(('dirt', 1.4), ('ownD', 1.1))); B = p.B = Body(p); p.foot = FOOT * .98; M = B.M; w = B.w; X = polar(SEEN + pi / 2); p.gem = V((0, 0, G)); deck(p, B); near = -1
    OB = []
    with group(M):
        OB = torso(B, dd)
        for s in (-1, 1) if d < 5 else (): foreleg(B, s, stub=dd >= 3 and s == near)
        Q = cloak(B, OB, dd); p.Q = Q; tag('roofruff'); ruff(B, dd); tail(B)
        if d == 5: remove('cthaunch', 'cttail')
        # grooves between the staves where the body shows
        tag('bit'); sf = Surf(OB[1:]) if d < 5 else None
        for s in (-1, 1) if d < 5 else ():
            for j in range(3): P = [sf((s * .4 * w, (.05 - .13 * j - .02 * t) * w, B.z0 + z), (-s, .25, 0)) for t, z in ((0, .52 - .09 * j), (1, .36 - .06 * j), (2, .18), (2.5, .06))]; rib([(a + n * .006, n) for a, n in P], .012, 'ink', ends=(.1, .5))
        cq, cr, ch = neck(B, dd)
        if lv >= 1 and d < 5:
            for s in (-1, 1):
                if dd >= 3 and s == near: continue
                blind(B, Q, s, dd)
        # the head
        HM = p.HM = Matrix.Translation(B.h) @ Matrix.Rotation(-RISE, 4, 'X') @ Matrix.Scale(B.k, 4); tag('hathead')
        with group(HM):
            head(lv, dd)
            if lv >= 2: [antler(s, lv, dd >= 2 and s == near) for s in (-1, 1)]
        if lv >= 2 and dd < 4:          # the whistle, on a cord from the collar
            c = cq @ V((.10, -cr * 1.12, -ch * .5)); tag('hatwhistle'); y = B.sec(.60); o = V((-.24 * w, y[0] - y[2] - .13 * w, B.z(.57))); [T(tube([cq @ V((x, -cr * .98, -ch * .55)), o + UP * .20 * w], [.013, .013], 4, 2, smooth=0), 'field', .5) for x in (-.16, .02)]; whistle(Matrix.Translation(o) @ Matrix.Rotation(-.35, 4, 'Z') @ Matrix.Rotation(-.30, 4, 'Y'), .62 * w * (1 + .03 * (lv - 2)))
    # ---- the den, a gate between two tusks
    tag('gate'); solid([[V((x * k, y, z)) for x, z in ((-.19, .05), (.19, .05), (.18, .36), (.05, .54), (-.05, .54), (-.18, .36))] for y, k in ((-.76, 1.), (-.40, .95))], 'wood', 1.2); tag('gatebit'); Mg = frame((0, -.761, .06), UP, (0, -1, 0)); dec(Mg, [(-.125, 0), (.125, 0), (.11, .28), (0, .42), (-.11, .28)], 'ink', .006); dec(Mg, [(-.05, .01), (.05, .01), (.035, .20), (.0, .30), (-.035, .20)], 'glow', .012, .8)
    tag('gatehat'); [T(tube([(s * .19, -.74, .05), (s * .25, -.82, .26), (s * .17, -.84, .48), (s * .02, -.82, .62)], [.046, .046, .034, 0], 6, 8, smooth=25), 'bone', .9) for s in (-1, 1)]; p.gate = dict(at=(0, -.76, .06), w=.12, h=.38, tags=('gate',)); tag('gatebit'); smallcollar(frame((0, -.86, .56), (0, -1, .25), (0, 0, -1)), .085, .06, m)
    for s in (-1, 1): torch(p, (s * .33, -.82, .78), (s * .19, -.68, .42), 'iron' if lv < 2 else 'metal')
    # ---- collars left behind, on posts; cubs; racks
    tag('ctpeg')
    for i, (a, h) in enumerate(((SEEN - .95, .62), (SEEN + .55, .50), (SEEN + 2.6, .60), (SEEN + 3.7, .55))[:(1, 2, 3, 4, 0, 0, 0)[lv] if d < 5 else 0]):
        if dd >= 3 and i == 1: continue
        b = polar(a) * .70 + UP * .09; tag('ctpeg%d' % i); T(loft([ring(b + UP * z, r, None, 5) for z, r in ((0, .040), (h, .034), (h + .11, 0))], (True, True), 0), 'wood', .9); hungcollar(b + UP * (h - .02) + polar(a) * .04, .095, polar(a), i, m)
    if lv >= 4: gallery2(p, B, dd)
    if lv >= 4:
        for i, a in enumerate((SEEN - .62, SEEN + pi - .3)[:1 if lv == 4 else 2]):
            if d >= 3 or d == 2 and i == 0: continue
            tag('ctrack%d' % i); rack(polar(a) * .80 + UP * (.30 + .02 * (lv - 4)), polar(a + pi / 2), .24, .40, 3 - i, i, 'metal')
    if lv >= 3:
        zc = .10 if lv < 4 else .30 + .02 * (lv - 4)
        for i, (a, r, k, c1, c2, e, t) in enumerate(() if d >= 2 else ((SEEN + .46, .84 if lv < 4 else .80, .84, 'skin', 'leather', 1, .7), (SEEN - .22, .84 if lv < 4 else .80, .72, 'ownD', 'own', 2, 1.0), (SEEN + pi + .35, .82, .78, 'skin', 'leather', 0, .3))[:1 if d == 1 else 3 if lv < 5 else 2]):
            tag('ctcub%d' % i); cub(facing(polar(a) * r + UP * zc, polar(a + t)), k + .02 * (lv - 3), c1, c2, e)
    if lv >= 5 and dd < 2: tag('banner'); [pennant(M @ V((s * .34 * w, .05 * w, B.z(.66))), .34, .075, WIND if s > 0 else V((-.7, .75, 0)), .08, .05, 6) for s in (-1, 1)]
    # ---- damage of his own
    W_ = lambda *v: M @ V(v)
    if dd in (1, 2, 3, 4):
        for u, v, a, b, d0 in ((.80, .52, .10, .14, 1), (.22, .45, .11, .14, 1), (.64, .40, .12, .16, 2), (.90, .30, .10, .13, 2), (.40, .62, .12, .15, 2)):
            if dd == 4 and u > .7 or dd == 3 and d0 == 2 and u < .7: continue
            if dd >= d0:
                Qw = (lambda uu, vv, o=.022: M @ Q[0](uu, vv, o), lambda uu, vv: M.to_3x3() @ Q[1](uu, vv)); hole(Qw, u, v, a * (1 + .12 * (dd - d0)), b * (1 + .12 * (dd - d0)), 11 + lv + int(u * 50), ('roofcloak', 'cttorso', 'cthaunch'))
        if dd >= 3:          # his frame shows through the staves
            sb = Surf(OB); iv = M.inverted(); R3 = M.to_3x3()
            def bq(a, f, o=.022): z = B.z(f); D = V((S(a), -C(a), 0)); h_, n_ = sb(M @ V((0, .06 * w, z)), R3 @ D * -1); return h_ + n_ * o, n_
            if dd == 4:          # the bent staves of the frame, bare
                tag('char')
                for f, t0, t1 in ((.22, .35, 2.7), (.44, .5, 2.8), (.64, .3, 2.8)):
                    for s in (-1, 1): P = [bq(s * mix(t0, t1, i / 5), f + .05 * S(i / 5 * pi), .030)[0] for i in range(6)]; T(tube(P, [.012] + [.030 * w] * 4 + [.012], 5, 6, smooth=0), 'wood', .8)
            for a, f, ha, hb in ((-1.05, .30, .15, .20), (-1.75, .44, .14, .17), (-.62, .55, .13, .16), (1.3, .34, .15, .19))[0 if dd == 4 else 3:]: hole((lambda u, v, o=.022: bq(u, v, o)[0], lambda u, v: bq(u, v)[1]), a, f, ha * w, hb * w, 60 + lv + int(f * 100), ('roofcloak', 'cttorso', 'cthaunch'))
        arrows_([o for o in OB if o.name in bpy.data.objects], (0, 4, 6, 4, 4)[dd], 5 + lv, (B.z(.15), B.z(.62)))
    if dd in (3, 4):          # a foreleg has come down, and the blind with it
        tag('rubble'); a = SEEN + .50; lay(lambda: fallenleg(w), polar(a) * .90 + UP * .20, (1.42, .0, a + 2.05))
        if lv:
            c = V((-(B.sec(.50)[1] + .02), B.sec(.50)[0] - .10 * w, B.z(.50))); n0 = len(F.new)
            with group(Matrix.Translation(polar(SEEN - .48) * .80 + UP * .32) @ Matrix.Rotation(SEEN + 1.05, 4, 'Z') @ Euler((.25, -.95, 0)).to_matrix().to_4x4() @ Matrix.Scale(.92, 4) @ Matrix.Translation(-c)): blind(B, Q, near, dd)
            tag('x')
            for o in F.new[n0:]: o['tag'] = 'rubble'
        if dd == 4: tag('rubble'); r = .30 * mix(w, B.k, .5); collar(frame(polar(SEEN + .02) * .80 + UP * (.17 + r * .78), UP * .55 + polar(SEEN + .3), polar(SEEN) * .55 - UP), r, .25 * mix(w, B.k, .5), 'metal' if lv else 'hide', 10, .38, ink=1.)
    p.walls = [(p.W, .12, B.z0 - .05, ('wall',))]; p.cloth = ('banner',); p.loose = ('merlon',); zl = B.z(.86); e = M @ V((0, .05, 0)); p.lean = (('hathead', 'hatneck', 'hatcollar', 'claw'), zl, (e.x, e.y)); p.top = dict(strip=('hat', 'claw'), z=B.z(.86), r=.20 * w, tip=B.z(.86) + .62 + .03 * lv, mid=(e.x, e.y), cut=('none',)); p.stump = B.z0 + .16; p.relic = relic
def relic(p):
    """His head on its side in the heap, the tongue out; the great collar leans behind it, its bell in front; rags of the blanket."""
    lv = p.lv; X = polar(SEEN + pi / 2); k = HK[lv]; tag('keep'); dz = max(0, Z0[lv] - .30) * .75; L = (UP * .80 + SELF * .60).normalized(); F_ = X * .86 + SELF * .50 - UP * .16; F_ = (F_ - L * F_.dot(L)).normalized()
    with group(frame(SELF * .46 - X * .16 + UP * (.56 + .03 * k + dz), L.cross(-F_), F_) @ Matrix.Scale(k * .92, 4)):
        head(lv, 5, .84, tongue=True, shut=True, jaw=.52); [antler(s, lv, True) for s in (-1, 1)] if lv >= 2 else None
    tag('roof')
    def rag_(W_, L):
        fn = lambda u, v: V(((u * 2 - 1) * W_ * (1 + .12 * v), -L * v * (1 if round(u * 6) % 2 else .86), .09 * (1 - (u * 2 - 1) ** 2) + .05 * S(v * 5 + u * 4) * (1 - v))); sheet(fn, 6, 3, .024, 'field', 'ink', 1.2, 24, ref=(0, 0, -2)); [raw([fn(i / 6, v_) + UP * .022 for v_ in ((.62, .80) if i % 2 else (.80, .62))[:1]] + [fn((i + 1) / 6, (.80, .62)[(i + 1) % 2]) + UP * .022, fn((i + 1) / 6, (.80, .62)[(i + 1) % 2] + .10) + UP * .022, fn(i / 6, (.80, .62)[i % 2] + .10) + UP * .022], [(0, 1, 2, 3)], 'mark', 0., 0., UP) for i in range(6)]
    for a, r_, W_, L in ((SEEN - .72, .28, .36, .80), (SEEN + 1.12, .30, .34, .74), (SEEN + 2.5, .24, .36, .80), (SEEN + 3.9, .24, .34, .80)): lay(lambda: rag_(W_, L), polar(a) * r_ + UP * (.58 + dz), (.50 + dz * .5, .08, a))
    tag('keep'); r = .30 * mix(WK[lv], k, .5); collar(frame(-SELF * .20 - X * .52 + UP * (.62 + .10 * k + dz), UP * .42 + SELF * .9 - X * .3, SELF * .7 - UP * .7), r, .25 * mix(WK[lv], k, .5), 'metal' if lv else 'hide', 12, .40, ink=1.1)
