"""Wavebreaker, Ink Legend: a man with a breaking sea on his arm. A marine of the pier, as wide as he is tall, bare webbed feet planted far apart; before him a shield cut like a wave the moment it falls: it rises
from the ground, bends over his helmet and comes down in claws of foam. It is painted in the side's colour. In his right fist a boarding axe made of an anchor's fluke; on his head half a whale's skull with
barnacles on it, under it a jaw like a rock. Leather coat, rope for a belt, skirts and sash of the side's colour. Tidefolk, Bronze, melee, three at a time; its element is not settled, so nothing of its own
shape is one element's. Bones and clips are its own (moves/wavebreaker.py).
wave() (the shield), fluke() (the axe) and helm() are drawn in spaces of their own, so that Wavebreaker Pier can be hung with them."""
import os, sys; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_h, '..'), _h]
from race_tidefolk_ink import *
from steamcaller import webfoot, hemline, arrow_
SD = ((-1, '_R'), (1, '_L'))
COL = dict(hide=('#6a5590', '#3c2b60', '#150d26'), skin=('#c3b2d2', '#84709f', '#372b55'), wood=('#b79a78', '#7a5d4c', '#33222a'), cloth=('#4a4357', '#2c2738', '#120f1a'), flesh=('#a86f8e', '#6a3c5f', '#2a1430'), own=('#efe4dc', '#b3a096', '#4d3f45'), ownD=('#a99a8a', '#6d5f5c', '#30282f'))
# ------------------------------------------------------------------ the wave. Its own space: the grip at the origin, z up, its face to -y; 1.95 tall
WP = [(-.05, -.93), (-.115, -.62), (-.115, -.25), (-.060, .15), (.000, .50), (-.010, .78), (-.110, .965), (-.275, 1.015), (-.420, .930), (-.475, .800)]          # its line, seen from the side
WW = [.13, .235, .300, .330, .345, .355, .355, .345, .325, .300]
CX = -.075
def wv(u, v, off=0.):
    """A point of the wave: u across (0 its right edge), v from the ground up and over to the lip."""
    a = u * 2 - 1; k = clamp(v) * 9; i = min(8, int(k)); q = k - i; f = lambda A: (lambda b, c, d, e: .5 * (2 * c + (d - b) * q + (2 * b - 5 * c + 4 * d - e) * q * q + (3 * c - b - 3 * d + e) * q ** 3))(A[max(0, i - 1)] if i else 2 * A[0] - A[1], A[i], A[i + 1], A[i + 2] if i < 8 else 2 * A[9] - A[8])
    y, z, w = f([p[0] for p in WP]), f([p[1] for p in WP]), f(WW); up_ = sm(.45, .85, v); return V((CX + a * w, y + .21 * a * a * mix(1., .55, up_) - .05 * a * up_, z + .115 * a * sm(.25, .75, v) - .03 * a * a * up_ + .07 * a * a * (1 - sm(0, .2, v))))
def wn(u, v): d = 1e-2; n = (wv(min(u + d, 1), v) - wv(max(u - d, 0), v)).cross(wv(u, min(v + d, 1)) - wv(u, max(v - d, 0))).normalized(); return n
def on_w(pts, off=.004): return [wv(u, v) + wn(u, v) * off for u, v in pts]
def wave(full=True):
    nu, nv = (10, 14) if full else (6, 9); o = keep(sheet(wv, nu, nv, .032, 'field', 'field', 1.7, 40, ref=(CX, 1.2, .1)), 2.6); o['freev'] = [0.] * len(o.data.vertices)
    E = [wv(0, j / nv) for j in range(nv + 1)] + [wv(i / nu, 1) for i in range(1, nu)] + [wv(1, j / nv) for j in range(nv, -1, -1)] + [wv(i / nu, 0) for i in range(nu - 1, 0, -1)]; M = sum(E, V()) / len(E)
    N = [wn(0, j / nv) for j in range(nv + 1)] + [wn(i / nu, 1) for i in range(1, nu)] + [wn(1, j / nv) for j in range(nv, -1, -1)] + [wn(i / nu, 0) for i in range(nu - 1, 0, -1)]
    keep(loop([p - n * .014 for p, n in zip(E, N)], .024, .028, 'own', 1., True, lambda i, p: N[i], 30), 2)
    # the foam: it breaks over the lip in claws, long and short, and more of them lie back over the crest
    BK = lambda pts, off=.044: [wv(u, v) - wn(u, v) * off for u, v in pts]            # on its back, which looks up at the sky where it bends over
    for u, L, w, sd in ((.05, .25, .064, -.45), (.27, .33, .078, -.25), (.52, .37, .084, .0), (.76, .33, .078, .25), (.97, .27, .066, .5)) if full else ((.10, .28, .08, -.3), (.50, .36, .09, 0), (.90, .30, .08, .3)):
        p = wv(u, 1.); t = (wv(u, 1.) - wv(u, .94)).normalized(); n = wn(u, .98); q = lambda a_, b_, c_: p + t * L * a_ + n * L * b_ + XX * sd * L * c_
        keep(leaf([p - t * .09 - n * .040, q(.12, 0, .06) - n * .042, q(.52, -.02, .22) - n * .010, q(.80, .24, .40), q(.70, .56, .50)], [w * .9, w * .96, w * .62, w * .34, 0], .55, XX * (1 if u < .6 else -1) * .5 - n, 9, 'mark', 1.1, 45), 2.6)
        for k_, (dx, l_) in enumerate(((.055, .50), (-.045, .36))) if full else (): b_ = p + XX * dx * (1 if u < .5 else -1) * 1.6; keep(leaf([b_ - t * .03, b_ + t * L * l_ * .5 - n * L * .05, b_ + t * L * l_ + n * L * .12], [.034, .032, 0], .6, -n, 0, 'mark', .9, 40), 1.8)          # small ones between them
    for u, v1, w, s_ in ((.03, .80, .056, .03), (.20, .70, .062, .03), (.38, .81, .058, .02), (.56, .68, .064, .0), (.75, .80, .060, -.02), (.95, .71, .056, -.03)) if full else ((.12, .62, .10, 0), (.5, .58, .11, 0), (.88, .62, .10, 0)):
        keep(leaf(BK([(u, 1.), (u, mix(1, v1, .30)), (u, mix(1, v1, .62)), (u + s_, mix(1, v1, .85)), (u + s_ * 2.2, v1)]), [w * 1.1, w * 1.08, w * .92, w * .5, 0], .20, -wn(u, .88), 9, 'mark', .8, 50), 2.2)
    for u, v1, w in ((.12, .84, .050), (.38, .80, .054), (.64, .83, .054), (.88, .79, .050)) if full else (): keep(leaf(on_w([(u, 1.), (u, mix(1, v1, .5)), (u + .03, v1)], .010), [w * 1.2, w, 0], .22, wn(u, .92), 7, 'mark', .5, 50), 1.4)
    # the pull of the water up its face: two long strokes of light, two of shade
    for P, w, pal in (([(.20, .10), (.17, .32), (.24, .55), (.40, .70)], .020, 'mark'), ([(.80, .06), (.86, .28), (.80, .50), (.66, .64)], .024, 'mark'), ([(.34, .04), (.30, .24), (.34, .42), (.46, .56)], .022, 'lining'), ([(.64, .03), (.71, .22), (.68, .40), (.56, .53)], .022, 'lining')):
        leaf(on_w([(q.x, q.y) for q in spline([V((*q, 0)) for q in P], 9)], .006), [0] + [w * S(pi * (i / 8) ** .8 * .96) + .003 for i in range(1, 8)] + [0], .18, wn(.5, .3), 0, pal, 0, 50)
    # a cold light runs under the foam, on both sides
    leaf(BK([(.05, .50), (.20, .545), (.36, .49), (.52, .54), (.68, .49), (.84, .545), (.97, .50)], .042), [0, .015, .018, .019, .018, .015, 0], .5, -wn(.5, .52), 13, 'glow', .5, 50)
    leaf(on_w([(.05, .655), (.20, .61), (.36, .655), (.52, .60), (.68, .655), (.84, .60), (.97, .64)], .009), [0, .013, .016, .017, .016, .013, 0], .5, wn(.5, .62), 13, 'glow', .4, 50)
    if full:        # the inside: ribs of whalebone, a strap and a grip; and what grows on anything that stands in the sea
        for u in (.22, .52, .80): keep(leaf([wv(u, v) - wn(u, v) * .040 for v in (.03, .15, .28, .42)], [.008, .022, .022, .004], .9, -wn(u, .5), 0, 'own', .8, 40), 1.2)
        for v in (.30, .42): leaf([wv(u, v) - wn(u, v) * .050 for u in (.06, .35, .65, .94)], [.018, .022, .022, .018], .5, -wn(.5, v), 0, 'leather', .6)
        for u, v, r in ((.24, .055, .030), (.36, .035, .024), (.30, .115, .020), (.68, .05, .027), (.78, .10, .020)): barnacle(wv(u, v), wn(u, v), r)
    T(tube([(-.03, .0, -.125), (0, .0, -.06), (0, 0, .06), (-.03, 0, .125)], [.020, .026, .026, .020], 7, 5), 'leather', .7)
    for s in (-1, 1): T(tube([(-.03, 0, s * .125), (-.05, -.05, s * .15), wv(.62, .29 + s * .05) - wn(.62, .29 + s * .05) * .040], [.022, .020, .020], 6, 4), 'metal', .7)
    return o
# ------------------------------------------------------------------ the axe. The grip at the origin, z along the haft to its head, the edge to -y; from -.24 to .62
def fluke(full=True, part='all'):
    if part in ('all', 'haft'):
        keep(T(tube([(0, .010, -.22), (0, -.004, -.05), (0, .004, .20), (0, 0, .56)], [.027, .026, .025, .027], 7, 7, smooth=0), 'wood', 1.), 2)
        for z, h, r in ((-.215, .018, .040), (.555, .020, .044), (.305, .016, .041)): T(loft([ring((0, 0, z + dz), r * k, None, 8) for dz, k in ((-h, .72), (-h * .6, 1.), (h * .6, 1.), (h, .72))], smooth=20), 'metal', .7)
        for z in (.10, .13, .16, .19): detail(T(loft([ring((0, 0, z + dz), r, None, 7) for dz, r in ((-.013, .026), (0, .036), (.013, .026))], smooth=30), 'own', .4))
        if full: keep(hoop((0, .012, -.275), (0, 1, 0), (0, 0, 1), .042, .045, .010, .010, 'own', .7, 9), 1.2); leaf([(0, .02, -.31), (.01, .05, -.39), (-.005, .06, -.47)], [.011, .014, .018], .8, XX, 5, 'own', .6)
    if part in ('all', 'head', 'worn'):
        N = XX; e = part == 'worn'
        keep(T(loft([ring((0, 0, z), r * .80, r, 8) for z, r in ((.36, .034), (.385, .050), (.50, .052), (.525, .036))], smooth=20), 'iron', 1.), 1.6)
        # the fluke: a broad barb that swings out and down like an anchor's arm
        P = [V(q) for q in ((0, -.02, .440), (0, -.13, .485), (0, -.255, .450), (0, -.335, .335), (0, -.350, .180))]; keep(leaf(P, [.044, .050, .056, .060 if not e else .050, 0], .62, N, 9, 'iron', 1.2, 40), 2.4)
        out = [(-.180, .555), (-.335, .555), (-.420, .400), (-.395, .200), (-.345, .115), (-.300, .235), (-.285, .345), (-.215, .420)]
        if e: out[2:3] = [(-.415, .440), (-.372, .395), (-.412, .345)]
        keep(T(blade_(out, .017), 'steel', 1.2), 2.4)
        # the hook behind, and the point
        keep(leaf([(0, .02, .450), (0, .125, .480), (0, .205, .420), (0, .200, .325)], [.036, .034, .024, 0], .75, N, 7, 'iron', 1.1, 40), 2.2); keep(leaf([(0, 0, .52), (0, -.004, .61), (0, .004, .74)], [.034, .036, 0], .8, N, 0, 'steel', 1.), 2)
def blade_(out, t):
    """A flat blade drawn in (y, z), thick in the middle, sharp at its edge."""
    c = sum((V((0, y, z)) for y, z in out), V()) / len(out); m = [c.lerp(V((0, y, z)), .55) for y, z in out]; e = [V((0, y, z)) for y, z in out]; return loft([[p + XX * -t for p in m], [p - XX * .003 for p in e], [p + XX * .003 for p in e], [p + XX * t for p in m]], (True, True), 0)
# ------------------------------------------------------------------ the head: the middle of the skull at the origin, face to -y
def helm():
    """Half a whale's skull: a long brow of bone with a keel, cut off at the cheeks, barnacles on one side."""
    def fn(u, v):
        a = mix(-2.25, 2.25, u); c = C(a); zl = mix(.050, -.085, sm(.75, 1.7, abs(a))) + .014 * max(0, 1 - abs(a) / .3); q = v ** .85; z = mix(.168, zl, q); r = math.sqrt(max(0., 1 - (1 - min(1, q * 1.02)) ** 2.4)); br = max(0, c) ** 3 * q ** 3
        return V((S(a) * (.146 + .010 * q) * r, .012 - c * (.140 if c > 0 else .150) * r - .034 * br, z - .006 * br))
    keep(sheet(fn, 14, 5, .014, 'own', 'ink', 1.4, 30, ref=(0, 0, -.05)), 2.2)
    keep(leaf([fn(.5, 1.) + V((0, -.030, -.020)), fn(.5, .96) + V((0, -.020, .012)), fn(.5, .55) + V((0, -.010, .018)), (0, .0, .176), (0, .105, .150), (0, .190, .070)], [.004, .022, .026, .030, .026, 0], 1.4, (0, -.3, 1), 11, 'own', 1.1, 35), 2)
    E = [fn(i / 14, 1.) for i in range(15)]; loop(E, .013, .011, 'metal', .7, nrm=lambda i, p: V((p.x, p.y - .012, .02)))
    for s in (-1, 1):
        b = fn(.5 + s * .5, .98); keep(leaf([b + V((0, -.02, .05)), b + V((s * .006, -.035, -.03)), b + V((-s * .012, -.070, -.115))], [.040, .038, 0], .35, (s, -.3, 0), 0, 'own', 1., half='ownD'), 1.6)      # cheek pieces
        for i, (a, z) in enumerate(((.62, .074), (.98, .060))): p = fn(.5 + s * a / 4.5, .74 - .05 * i); leaf([p + V((-s * .022, .0, .012)), p + V((0, -.008, 0)), p + V((s * .024, .006, .008))], [0, .0085, 0], .3, (s * .6, -1, .4), 0, 'ink', 0)
    for a, v, r in ((.72, .42, .034), (1.12, .36, .026), (.98, .60, .022), (1.45, .52, .028), (-.62, .40, .036), (-1.02, .32, .028), (-.98, .58, .030), (-1.35, .50, .022), (-.40, .60, .020)): p = fn(.5 + a / 4.5, v); barnacle(p, p - V((0, 0, -.02)), r, 'bone', .7, 1.1)
def face():
    """A lantern jaw, an underbite, two eyes a long way in under the bone."""
    F.bone = 'head'; sk = [(0, -.052, -.112, .070, .060, .060), (0, -.034, -.080, .104, .092, .090, .004), (0, -.012, -.030, .118, .112, .118, .004), (0, .0, .030, .122, .112, .128), (0, .008, .080, .108, .092, .115), (0, .012, .125, .060, .050, .070)]
    hd = keep(T(loft(rings(sk, 14, 2.3), smooth=40), 'hide', 1.1), 1.5); on = on_parts([hd]); P = lambda x, z, l=0.: V((x, on(x, z) + .008 - l, z))
    for s in (-1, 1):
        N = (s * .5, -1, 0); leaf([P(s * .012, .010, .002), P(s * .046, .016, .004), P(s * .086, .028, .004), P(s * .108, .040, .001)], [.012, .031, .026, .001], .25, N, 0, 'ink', 0)
        leaf([P(s * .024, .004, .009), P(s * .050, .009, .012), P(s * .086, .022, .008)], [.002, .0165, .001], .35, N, 0, 'glow', 0); leaf([P(s * .050, .024, .018), P(s * .049, -.006, .018)], [.0062, .0044], .4, N, 0, 'ink', 0)
        leaf([P(s * .014, -.016, .003), P(s * .050, -.030, .005), P(s * .092, -.020, .003)], [0, .0065, 0], .3, N, 0, 'ink', 0)
        fin([V((s * .104, .010, z)) for z in (.010, -.030, -.070)], [V((s * .205, .095, .010)), V((s * .215, .085, -.075)), V((s * .165, .060, -.140))], 'flesh', 'bone', (s * .4, -1, 0), .9, .35, .009)
    leaf([P(0, .020, .003), P(0, -.020, .018), P(0, -.042, .022), P(0, -.052, .004)], [.012, .015, .026, .010], .8, (0, -1, 0), 0, 'hide', .5, 40)
    leaf([P(-.075, -.022, .004), P(-.040, -.045, .006), P(-.052, -.070, .006), P(-.020, -.085, .006)], [0, .0052, .0045, 0], .3, (-.4, -1, 0), 0, 'flesh', 0)       # an old scar
    F.bone = 'jaw'; jw = keep(T(loft(rings([(0, -.066, -.192, .062, .046, .050), (0, -.066, -.172, .094, .076, .070, .006), (0, -.054, -.128, .112, .094, .080, .005), (0, -.042, -.088, .104, .092, .070)], 12, 2.4), smooth=34), 'skin', 1.2, back=('ink', lambda p: p.normal.z > .8)), 1.6); oj = on_parts([jw]); J = lambda x, z, l=0.: V((x, oj(x, z) + .008 - l, z))
    leaf([J(-.080, -.094, .004), J(-.030, -.088, .010), J(.030, -.088, .010), J(.080, -.094, .004)], [.004, .010, .010, .004], .9, (0, -1, .2), 0, 'flesh', .5, 40)
    for x, L in ((-.054, .052), (.050, .042), (-.022, .022), (.018, .024)): leaf([J(x, -.096, .008), J(x, -.080, .012), J(x * 1.05, -.092 + L, .010)], [.012, .012, 0], .8, (0, -1, 0), 0, 'bone', .6, 0)
    leaf([J(0, -.128, .002), J(0, -.150, .006), J(0, -.170, .002)], [0, .0055, 0], .4, (0, -1, 0), 0, 'ink', 0)
    for s in (-1, 1): leaf([J(s * .030, -.120, .002), J(s * .052, -.134, .004), J(s * .080, -.128, .002)], [0, .005, 0], .3, (s * .4, -1, 0), 0, 'skinD', 0)

# ------------------------------------------------------------------ where everything is
HC = V((0, -.120, 1.440)); HM = at(HC, (.02, 0, 0), 1.18); hp = lambda *p: HM @ V(p)
SH = {s: V((s * .295, -.010, 1.215)) for s in (-1, 1)}; ELB = {-1: V((-.500, .060, 1.000)), 1: V((.550, -.110, .985))}
GA = V((-.480, -.300, .930)); DA = V((-.10, -.30, 1)).normalized(); EA = V((-.10, -1, -.25)); AM = frame(GA, DA, EA)          # the axe: grip, haft, edge
GS = V((.430, -.440, .955)); SMX = Matrix.Translation(GS) @ Euler((0, 0, .10)).to_matrix().to_4x4()          # the shield
HIP, KNEE, ANK = {s: V((s * .135, .020, .690)) for s in (-1, 1)}, {s: V((s * .225, -.070, .400)) for s in (-1, 1)}, {s: V((s * .250, .045, .110)) for s in (-1, 1)}
def wrist(g, along, e): d = V(along).normalized(); w = e - g; return g + (w - d * w.dot(d)).normalized() * .098
WR = {-1: wrist(GA, DA, ELB[-1]), 1: wrist(GS, UP, ELB[1])}
def bones(B=None):
    P = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, .02, .720)), 'spine': ('hips', (0, .025, .830)), 'chest': ('spine', (0, .025, .980)), 'head': ('chest', (0, -.040, 1.300)), 'jaw': ('head', tuple(hp(0, -.02, -.09))),
         'kF': ('hips', (0, -.180, .760)), 'kB': ('hips', (0, .225, .760)), 'capeA': ('chest', (0, .190, 1.260)), 'capeB': ('capeA', (0, .300, .960)), 'knot': ('hips', (-.200, -.110, .760))}
    for s, sd in SD: P.update({'arm' + sd: ('chest', tuple(SH[s])), 'fore' + sd: ('arm' + sd, tuple(ELB[s])), 'hand' + sd: ('fore' + sd, tuple(WR[s])), 'thigh' + sd: ('hips', tuple(HIP[s])), 'shin' + sd: ('thigh' + sd, tuple(KNEE[s])), 'foot' + sd: ('shin' + sd, tuple(ANK[s]))})
    P['axe'] = ('hand_R', tuple(GA)); P['shield'] = ('hand_L', tuple(GS)); return P

def build():
    U = InkUnit('wavebreaker', bones, old='shade_imp', tier=0); U.element = 'Frost'; tide_palette(U, **COL); H = U.H; bn = lambda b: U.use('base', b)
    TW = lambda c: (lambda a, b: {'hips': 1 - a, 'spine': a * (1 - b), 'chest': a * b})(sm(.76, .88, c.z), sm(.90, 1.04, c.z))
    # ---------------- the body: a barrel in a wet leather coat
    bn('chest'); prof = [(.690, .020, .190, .150, .160), (.760, .015, .215, .180, .185), (.860, .010, .235, .205, .195), (.980, .010, .260, .215, .210), (1.100, .015, .285, .210, .220), (1.200, .015, .275, .175, .205), (1.275, .010, .200, .130, .160), (1.320, .0, .130, .100, .120)]
    to = keep(T(loft([kr((0, y, z), rx, yf, yb, .006, 14, 0, 2.3) for z, y, rx, yf, yb in prof], smooth=42), 'leather', 1.4), 1.5); U.soft(to, TW)
    def on_b(a, z, k=1.04):
        i = next((j for j in range(len(prof) - 1) if prof[j + 1][0] >= z), len(prof) - 2); t = clamp((z - prof[i][0]) / (prof[i + 1][0] - prof[i][0])); y, rx, yf, yb = (mix(prof[i][j], prof[i + 1][j], t) for j in (1, 2, 3, 4)); s_, c_ = S(a), C(a); q = (abs(s_) ** 2.3 + abs(c_) ** 2.3) ** (-1 / 2.3) * k; return V((s_ * q * rx, y - c_ * q * (yf if c_ > 0 else yb), z))
    # the coat's opening, its buckles; the sash of the side's colour over it
    U.soft(leaf([on_b(.10, 1.23), on_b(.12, 1.08), on_b(.06, .92), on_b(.02, .80)], [.004, .010, .010, .004], .4, (0, -1, 0), 0, 'ink', 0), TW)
    for z in (1.10, .96): U.soft(detail(leaf([on_b(-.10, z, 1.05), on_b(.12, z - .005, 1.06), on_b(.34, z + .006, 1.05)], [.014, .017, .012], .5, (0, -1, 0), 0, 'metal', .6)), TW)
    def sash(u, v): a = mix(-1.45, 2.05, u); z0 = mix(1.255, .840, sm(0, 1, u) * .75 + .25 * u); return on_b(a, z0 + .062 - .125 * v, 1.075)
    ss = keep(sheet(sash, 10, 2, .012, 'field', 'ink', 1.1, 40, ref=(0, .01, 1.0)), 1.8); U.soft(ss, TW)
    def sashb(u, v): a = mix(-1.45, -4.23, u); z0 = mix(1.255, .840, u); return on_b(a, z0 + .062 - .125 * v, 1.075)
    ss = keep(sheet(sashb, 8, 2, .012, 'field', 'ink', 1.1, 40, ref=(0, .01, 1.0)), 1.8); U.soft(ss, TW)
    bn('chest'); T(tube([(0, -.005, 1.27), tuple(hp(0, .03, -.06))], [.135, .118], 9, 3), 'ink', 0); keep(sheet(lambda u, v: (lambda a: V((S(a) * mix(.150, .185, v), .005 - C(a) * mix(.120, .150, v), 1.262 + (.052 + .040 * max(0, -C(a)) + .012 * abs(S(a))) * v)))(mix(.42, 2 * pi - .42, u)), 12, 2, .014, 'leather', 'ink', 1., 40, ref=(0, .005, 1.25)), 1.5)          # a stiff collar
    # the rope he wears for a belt, wound twice, and its knot
    bn('hips')
    for z, t in ((.752, .02), (.798, -.025)):
        R_ = [on_b(2 * pi * i / 14, z + t * S(2 * pi * i / 14), 1.08) for i in range(14)]; T(loft([[p + (p - V((0, .015, p.z))).normalized() * .020 * C(b) + UP * .024 * S(b) for b in [2 * pi * j / 5 for j in range(5)]] for p in R_], closed=True, smooth=30), 'wood', .9)
        for i in range(0, 14, 1): a = 2 * pi * (i + .5) / 14; p = on_b(a, z + t * S(a), 1.08); d = (p - V((0, .015, p.z))).normalized(); x = UP.cross(d); detail(leaf([p + d * .021 - x * .018 - UP * .018, p + d * .024 + x * .018 + UP * .018], [.0045, .0045], .5, d, 0, 'ink', 0))
    bn('knot'); k_ = H['knot']; T(ball(.048, k_ + V((0, -.01, .01)), (1.1, .8, .9), 6, 5, 0), 'wood', .8)
    for dx, L in ((-.03, .24), (.025, .18)): b = k_ + V((dx * .4, -.02, 0)); keep(leaf([b, b + V((dx, -.03, -L * .55)), b + V((dx * 1.3, -.02, -L))], [.018, .019, .026], .9, (0, -1, 0), 0, 'wood', .7, 30), 1.2)
    # ---------------- the skirts of the coat: the side's colour, open in front, cut in waves
    def skirt(u, v):
        a = mix(.22, 2 * pi - .22, u); i = round(u * 18); w = 1 if i % 2 else -1; t = v * (1 + (.09 if i % 2 else -.08) * (v > .85)); r = mix(1.16, 1.78, t ** .85) * (1 + .035 * w * t); p = on_b(a, .760, 1.); return V((p.x * r, .015 + (p.y - .015) * r * (1.12 if C(a) < 0 else 1.02), .765 - (.340 + .07 * max(0, -C(a))) * t))
    def KW(c):
        t = sm(.74, .46, c.z); a = math.atan2(c.x, -(c.y - .02)); b = abs(a); f = (1 - sm(.3, .9, b)) * t * .6; k = sm(1.9, 2.8, b) * t; s = max(0, t - f - k) * .72; o = {'hips': 1 - f - k - s, 'kF': f, 'kB': k, ('thigh_L' if a > 0 else 'thigh_R'): s}; return {q: x for q, x in o.items() if x > .004}
    bn('hips'); sk_ = keep(sheet(skirt, 18, 5, .013, 'team', 'lining', 1.5, 30, ref=(0, .015, .60)), 2.2); U.soft(sk_, KW); U.soft(hemline(skirt, [i / 18 for i in range(19)], [.93 if i % 2 else .87 for i in range(19)], .015, .011, free=.9), KW)
    # ---------------- a short sea cape from the shoulders, so that he is his side's from behind too
    NC = 12
    def cp_(u, v):
        a = u * 2 - 1; i = round(u * NC); L = 1 - (.10 if i % 2 else -.02) * (v > .8) - .10 * a * a; t = v * L; q = spline([V((0, .165, 1.285)), V((0, .275, 1.14)), V((0, .325, .92)), V((0, .390, .66))], 25); j = min(23, int(t * 24)); c = q[j].lerp(q[j + 1], t * 24 - j); w = mix(.235, .330, t); return c + V((a * w, -.17 * abs(a) ** 2.3 * (1 - .35 * t) + .022 * (1 if i % 2 else -1) * t, .0))
    CW = lambda c: (lambda t, q: {'chest': 1 - t, 'capeA': t * (1 - q), 'capeB': t * q})(sm(1.27, 1.12, c.z), sm(1.02, .78, c.z)); bn('capeA'); ca = keep(sheet(cp_, NC, 6, .013, 'team', 'lining', 1.5, 40, ref=(0, 0, 1.)), 2.2); U.soft(ca, CW); U.soft(hemline(cp_, [i / NC for i in range(NC + 1)], [.92 if i % 2 == 0 else .87 for i in range(NC + 1)], .015, .011, free=.88), CW)
    # ---------------- head
    with within(HM): face(); bn('head'); helm()
    # ---------------- arms: thick, bare below the elbow; a scallop on the axe's shoulder, rope on the other
    for s, sd in SD:
        sh, el, wr = SH[s], ELB[s], WR[s]; o_ = (s * .8, -.3, .5)
        bn('arm' + sd); keep(limb(sh, el, [(-.22, .070), (.0, .112), (.40, .108), (.85, .088), (1.02, .080)], 'leather', 9, 1.2, .12, o_, 42), 1.5); limb(sh, el, [(.78, .090), (.84, .106), (1.00, .104), (1.05, .088)], 'field', 9, .8, .12, o_, 0)
        bn('fore' + sd); keep(limb(el, wr, [(-.14, .070), (.10, .084), (.45, .078), (.85, .052), (1.02, .046)], 'hide', 9, 1.1, .16, o_, 42), 1.5)
        limb(el, wr, [(.52, .066), (.56, .082), (.84, .068), (.88, .054)], 'wood', 9, .7, .12, o_, 0)
        fin([el.lerp(wr, t) + V((s * .02, .03, 0)) for t in (.0, .28, .52)], [el.lerp(wr, -.10) + V((s * .10, .15, .02)), el.lerp(wr, .20) + V((s * .12, .13, -.03)), el.lerp(wr, .52) + V((s * .08, .09, -.05))], 'flesh', 'bone', (s, 0, .5), .8, .4, .009)
        bn('hand' + sd); fist(grip_frame(GA if s < 0 else GS, DA if s < 0 else UP, el), s, 'hide', 1.28, .034, 3)
    bn('arm_R'); scallop(frame(SH[-1] + V((.060, .015, .115)), (-.90, -.05, -.42), (.30, .10, -1)), .255, 4, 2.5, .30, .030, 'own', 'ink', 'metal', 3, r0=.18, rimw=.013, ink=1.3)
    # ---------------- shield and axe
    bn('shield')
    with within(SMX): sf = wave()
    bn('axe')
    with within(AM):
        fluke(part='haft'); U.use('blade_good', 'axe'); fluke(part='head'); U.use('blade_worn', 'axe'); fluke(part='worn'); bn('axe')
        for z in (.40, .455): leaf([(.040, -.030, z), (.044, .0, z + .012), (.040, .030, z)], [.004, .009, .004], .4, XX, 0, 'glow', 0); leaf([(-.040, -.030, z), (-.044, .0, z + .012), (-.040, .030, z)], [.004, .009, .004], .4, -XX, 0, 'glow', 0)
    # ---------------- legs: short breeches, bare shins, the feet of the faction, bigger
    for s, sd in SD:
        h, k, a = HIP[s], KNEE[s], ANK[s]; o_ = (s * .3, -1, 0)
        bn('thigh' + sd); keep(limb(h, k, [(-.16, .100), (.10, .128), (.50, .118), (.95, .098), (1.06, .078)], 'cloth', 9, 1.1, .12, o_, 42), 1.4)
        bn('shin' + sd); keep(limb(k, a, [(-.20, .080), (-.05, .102), (.10, .100), (.14, .078)], 'cloth', 9, .9, .1, o_, 0), 1.3); keep(limb(k, a, [(.02, .072), (.28, .084), (.68, .058), (1.05, .052)], 'hide', 9, 1.1, .18, o_, 42), 1.4)
        limb(k, a, [(.72, .056), (.76, .070), (.90, .068), (.94, .056)], 'wood', 8, .6, .1, o_, 0)
        bn('foot' + sd); webfoot(a, s * .34, 1.42)
    # ---------------- worn
    U.use('W_0', 'shield')
    with within(SMX): leaf(on_w([(.62, .72), (.55, .64), (.63, .57), (.52, .47), (.57, .40)], .012), [.002, .014, .011, .013, 0], .3, wn(.55, .55), 0, 'ink', 0); arrow_(wv(.30, .50), wn(.30, .50) + V((.1, 0, .35)))
    U.use('W_0', 'fore_L'); limb(ELB[1], WR[1], [(.05, .086), (.09, .098), (.44, .092), (.48, .078)], 'mark', 9, .6, .12, (.8, -.3, .5), 0)
    # ---------------- the elements
    rimp = [(SMX @ wv(u, v), SMX.to_3x3() @ V((d, 0, z)), k) for u, v, d, z, k in ((0, .30, -1, .1, 1.), (0, .50, -1, .2, 1.1), (1, .28, 1, .1, 1.), (1, .48, 1, .2, 1.15), (1, .66, 1, .4, 1.1), (0, .70, -1, .4, 1.))]
    U.kit(crest={'at': hp(0, .030, .072), 'k': (1.12, 1.16, 1.0)}, shoulders=[{'at': SH[s] + V((s * .06, .035, .115)), 's': s, 'k': .86, 'bone': 'arm' + sd} for s, sd in SD], weapon={'M': AM @ Matrix.Translation((0, .0, -.02)) @ Matrix.Rotation(-pi / 2, 4, 'Z') @ Matrix.Diagonal((3.0, 3.0, .56, 1)), 'bone': 'axe', 'blade': False},
          sign={'M': SMX @ frame(wv(.5, .36) + V((0, .02, 0)), (0, .12, 1), (0, -1, .1)) @ Matrix.Diagonal((.72, 1, .72, 1)), 'bone': 'shield', 'on': [sf]}, rim={'points': rimp, 'bone': 'shield'}, back={'at': (0, .20, 1.18), 'k': .74}, feet={'k': 1.0})
    # whatever its element is, it is in the wave: it breaks out of the crest, more of it each time
    import kits; pt = lambda u, v, k: (SMX @ (wv(u, v) - wn(u, v) * .035), SMX.to_3x3() @ (-wn(u, v) + UP * .35 + YY * .5), k)
    for e in ([U.element] if QUICK else ELEMENTS):
        for lv, P in ((0, ((.18, .66, 1.25), (.62, .69, 1.35))), (1, ((.40, .76, 1.7), (.86, .74, 1.5))), (2, ((.05, .80, 2.0), (.30, .84, 2.3), (.55, .60, 2.2), (.75, .84, 2.3), (.97, .78, 2.0)))): U.use(f'E_{e}_{lv}', 'shield'); kits.rim(e, [pt(*q) for q in P])
    U.WB = dict(GA=GA, GS=GS, DA=DA, EA=EA); U.finish()

if __name__ == '__main__': build()
