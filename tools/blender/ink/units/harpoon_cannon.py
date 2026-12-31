"""Harpoon Cannon, Ink Legend: an eel that spits a mast. A whaler's great gun gone to war: the barrel is an open-jawed eel, and out of its throat stands a barbed harpoon as long as the gun; it lies in a cradle of
whale ribs on two wheels like sand dollars; behind a scallop as wide as the carriage (the side's colour) hangs a big canvas over the breech, under it a drum of rope, and between the shafts, as with a barrow,
one small stout gunner in a limpet hat, who loves it. Tidefolk, Storm, Silver, a siege engine that comes alone. Bones and clips are its own (moves/harpoon_cannon.py, on _siege.py).
harpoon(), eel(), sand_dollar() and scallop() (race_tidefolk_ink) draw what its building may be hung with. The gun lies along BM's z, its top toward BM's -y."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_tidefolk_ink import *
SLUG = 'harpoon_cannon'; SDS = ((-1, '_R'), (1, '_L')); FULL = [1]
COL = dict(own=('#f3e8dc', '#b5a1b1', '#4b3958'), ownD=('#a99a9c', '#6f6077', '#2c2138'), hide=('#5f4a88', '#372860', '#130b22'), skin=('#c3b3d2', '#836f9f', '#352750'), skinD=('#d8c8cc', '#94809c', '#3f2f50'), bone=('#f0e2c6', '#b99f8c', '#544050'), wood=('#dcc191', '#9d7a58', '#432d30'), iron=('#6b6088', '#40365a', '#1a1326'))
PIV = V((0, -.05, 1.50)); AX = V((0, -1, .055)).normalized(); TOP = V((0, AX.z, -AX.y)).normalized(); BM = frame(PIV, AX, TOP); MZ = 1.42; WR, WX = .70, .84; AXL = V((0, -.05, WR)); JP = V((0, .10, .78)); DR = V((0, .98, .93)); GB = V((0, 1.72, 0)); CRANK = .27

# ------------------------------------------------------------------ what it shoots, along local z: its tail at 0, its point at 2.55
def harpoon(cloth=True, lite=False):
    N = V((0, -1, 0)); keep(T(tube([(0, 0, 0), (0, 0, 1.9)], [.046, .046], 7, 2, smooth=40), 'bone', 1.1), 2)
    for z, r in ((.04, .07), (1.16, .062), (1.80, .075)): T(loft([ring((0, 0, z + q), r * k, None, 7) for q, k in ((-.05, .75), (-.035, 1.05), (.035, 1.05), (.05, .75))], smooth=20), 'metal', .7)
    keep(leaf([(0, 0, 1.78), (0, 0, 1.98), (0, 0, 2.18), (0, 0, 2.62)], [.050, .085, .150, 0], .42, N, 0, 'steel', 1.4, 0), 2.4)          # the head
    for s in (-1, 1): keep(leaf([(s * .05, 0, 2.16), (s * .150, 0, 2.02), (s * .245, 0, 1.80), (s * .285, 0, 1.60)], [.060, .072, .046, 0], .62, N, 0, 'steel', 1.3, 0), 2.4)          # two great barbs
    for s in (-1, 1): keep(leaf([(0, s * .04, 2.02), (0, s * .115, 1.90), (0, s * .175, 1.70)], [.046, .044, 0], .7, XX, 0, 'steel', 1., 0), 1.8)
    leaf([(0, -.052, 1.98), (0, -.070, 2.18), (0, -.012, 2.50)], [.012, .040, 0], .5, N, 0, 'el', .4, 0); leaf([(0, .052, 1.98), (0, .070, 2.18), (0, .012, 2.50)], [.012, .040, 0], .5, -N, 0, 'el', .4, 0)
def eel(bn=lambda b: None):
    """The barrel, on BM: from the breech (z -.92) to the lips."""
    bn('barrel'); R_ = [(-.92, .235), (-.88, .315), (-.70, .345), (-.30, .345), (.20, .315), (.52, .290), (.70, .315), (.82, .345), (.92, .33)]
    keep(T(loft([[V((S(a) * r * .96, -C(a) * r * (1.04 if C(a) > 0 else .98), z)) for a in [2 * pi * i / 14 for i in range(14)]] for z, r in R_] + [[V((S(a) * .15, -C(a) * .15, .60)) for a in [2 * pi * i / 14 for i in range(14)]]], (True, True), 40), 'hide', 1.6, back=('ink', lambda p: p.index >= 14 * 8)), 2)
    from race_beastkin_ink import paint
    paint(F.new[-1], lambda c, n: 'skinD' if n.y > .55 and c.z > -.2 and c.z < .9 else None)
    for z, r, w in ((-.80, .345, .055), (.585, .315, .05)): keep(T(loft([ring((0, 0, z + q), r * k, None, 14) for q, k in ((-w, .94), (-w * .8, 1.08), (w * .8, 1.08), (w, .94))], smooth=25), 'metal', .9), 1.6)
    keep(T(loft([ring((0, 0, z), r, None, 12) for z, r in ((-.90, .25), (-1.02, .25), (-1.02, .17), (-.94, .16))], (False, True), 25), 'metal', .9, back=('ink', lambda p: p.index >= 24)), 1.5)          # the breech is open: the next one goes in from behind
    for z in (.395, .465, .275, .345): T(loft([ring((0, 0, z + q), r, None, 12) for q, r in ((-.030, .300), (-.018, .340), (.018, .340), (.030, .300))], smooth=25), 'dark' if z in (.395, .275) else 'el', .6)          # coils: copper, or whatever drives it
    def jaw_(top):
        s = -1 if top else 1; L = .86 if top else .74          # s: which way it lies in BM (-y is up)
        def fn(u, v):
            a = (u * 2 - 1) * (1.72 if top else 1.36); r = mix(.350, .165, v ** 1.35) * (1 + .06 * S(v * pi)); w = 1 - .22 * v; hook_ = (.10 * v ** 3 if top else -.05 * v ** 2); lift = (.10 * S(v * pi * .8) if top else 0)
            return V((S(a) * r * w, s * (C(a) * r * (1.05 if top else .82) + lift - hook_) + (0 if top else .235 * v), .78 + L * v - .10 * v * abs(S(a)) ** 2))
        o = keep(sheet(fn, 8, 5, .045, 'hide' if top else 'skinD', 'flesh', 1.6, 34, ref=(0, 0, 1.1)), 2.2); return fn
    up = jaw_(True); E = [up(0, v) for v in (0, .2, .4, .6, .8, 1)] + [up(i / 8, 1) for i in range(1, 8)] + [up(1, v) for v in (1, .8, .6, .4, .2, 0)]; keep(loop(E, .030, .022, 'hide', .8, nrm=lambda i, p: V((0, 1, 0))), 1.2)
    for s in (0, 1):
        x = -1 if s == 0 else 1
        for v, L in ((.30, .11), (.48, .14), (.66, .13), (.84, .17)): p = up(s, v); (keep if v > .6 else detail)(leaf([p + V((0, -.02, 0)), p + V((x * .006, L * .5, .015)), p + V((-x * .012, L, -.02))], [.034, .028, 0], .8, (x, 0, 0), 0, 'bone', .7))
    for u in (.36, .64): p = up(u, 1.); keep(leaf([p + V((0, .01, -.02)), p + V((0, .13, .015)), p + V((0, .24, -.05))], [.042, .034, 0], .8, (0, 0, 1), 0, 'bone', .8), 1.6)
    for x in (-1, 1):          # the eyes, set in under a crest that runs back into spines
        c = up(.5 + x * .235, .20); n = V((x * .80, -.50, .25)).normalized(); t = V((x * -.25, -.12, 1)).normalized(); w = n.cross(t).normalized() * x; q = lambda a, b, l=0.: c + t * a + w * b + n * (.012 + l)
        keep(leaf([q(-.135, .012), q(-.02, .0, .014), q(.13, -.020)], [.004, .066, .002], .3, n, 6, 'ink', 0), 2); keep(leaf([q(-.085, .008, .012), q(.0, .0, .026), q(.088, -.012, .010)], [.002, .044, .002], .4, n, 6, 'glow', 0), 2); leaf([q(.012, .036, .034), q(.010, -.036, .034)], [.007, .009], .4, n, 0, 'ink', 0)
        g = -1 if (q(0, .1) - c).y > 0 else 1; keep(leaf([q(-.20, .070 * g, .0), q(-.04, .070 * g, .04), q(.10, .040 * g, .045), q(.21, -.010 * g, .02)], [0, .044, .040, 0], .7, n, 7, 'hide', 1.), 1.8)
        A = [V((x * .305, y, z)) for y, z in ((-.10, .66), (.02, .62), (.13, .66))]; fin(A, [V((x * .56, -.26, .30)), V((x * .64, .03, .24)), V((x * .54, .28, .36))], 'leaf', 'own', (x * .5, 0, 1), .8, .35, .016)
        leaf([up(.5 + x * .16, .93) + V((0, -.004, 0)), up(.5 + x * .20, .86) + V((0, -.012, 0)), up(.5 + x * .22, .78)], [.004, .018, .002], .4, (x * .4, -1, .1), 0, 'ink', 0)          # nostrils
    for z, L in ((1.10, .13), (.93, .20), (.75, .26), (.57, .22)): b = V((0, -mix(.36, .345, 0) + (.05 if z < .7 else .0) - (.045 if .8 < z < 1.2 else 0), z)); keep(leaf([b + UP * .06, b + V((0, -L * .55, -.03)), b + V((0, -L, -L * .75))], [.060, .056, 0], .5, XX, 0, 'el', 1., 0, half='dark'), 2)
    bn('jaw'); lo = jaw_(False)
    for s in (0, 1):
        x = -1 if s == 0 else 1
        for v, L in ((.40, .10), (.62, .13), (.84, .19)): p = lo(s, v); (keep if v > .6 else detail)(leaf([p + V((0, .02, 0)), p + V((x * .010, -L * .5, .015)), p + V((-x * .008, -L, -.02))], [.034, .028, 0], .8, (x, 0, 0), 0, 'bone', .7))
    T(loft([ring((0, .10, z), r, r * .7, 8) for z, r in ((.70, .20), (.84, .20), (.90, .12))], smooth=40), 'ink', 0)
def sand_dollar(c, s, r, w=.075):
    """A wheel on the side s of its axle: a sand dollar in an iron tyre, five petals of the side's colour round a boss."""
    c = V(c); X = V((s, 0, 0)); P = lambda a, q, x: c + X * x + V((0, C(a), S(a))) * q; n = 20
    keep(T(loft([[P(2 * pi * i / n, q, x) for i in range(n)] for q, x in ((r * .87, -w), (r, -w * .9), (r, w * .9), (r * .87, w))], closed=True, smooth=28), 'iron', 1.4), 6)
    keep(T(loft([[P(2 * pi * i / n, q, x) for i in range(n)] for q, x in ((r * .90, -w * .3), (r * .90, w * .42), (r * .62, w * .95), (r * .20, w * 1.35))] + [[P(2 * pi * i / n, r * .55, -w * .7) for i in range(n)]], (True, True), 40), 'own', .9, back=('ownD', lambda p: p.index >= 3 * n)), 1.3)
    for i in range(5):
        a = 2 * pi * i / 5 + .3; q = lambda t, l: P(a, r * t, w * mix(1.45, .55, t) + l); keep(leaf([q(.16, .0), q(.36, .012), q(.60, .012), q(.80, .004)], [.030, .098, .118, .0], .16, X, 6, 'field', .8, 45), 2); detail(leaf([q(.28, .030), q(.48, .032), q(.66, .026)], [.004, .012, .002], .4, X, 0, 'mark', 0))
        b = a + pi / 5; detail(leaf([P(b, r * .84, w * .60), P(b, r * .68, w * .92), P(b, r * .52, w * 1.08)], [.030, .022, 0], .3, X, 0, 'ink', 0))          # the slots between
        detail(leaf([P(a, r * .80, -w * .50), P(a, r * .50, -w * .74), P(a, r * .24, -w * .74)], [.030, .020, .004], .3, -X, 0, 'ink', 0)); d = V((0, C(b), S(b))); keep(leaf([P(b, r * .93, 0), P(b, r * 1.02, 0), P(b, r * 1.055, 0)], [.075, .060, .030], .8, X, 0, 'metal', .6), 1.4)          # studs that grip
    T(loft([[P(2 * pi * i / 8, q, x) for i in range(8)] for q, x in ((.115, w * .9), (.135, w * 1.5), (.110, w * 2.1), (.055, w * 2.5), (.002, w * 3.6))], smooth=25), 'metal', 1.)

def shield(M, R=1.0, ribs=7, spread=2.80, nu=4):
    """The gunner's shield: a scallop standing in M's x and z, its hinge at the origin, its hollow toward -y; round lobes, a cream line along each valley. Returns (the shell, fn(u, v))."""
    def fn(u, v):
        x = u * ribs; w = abs(S(x * pi)) ** .75; a = (u - .5) * spread; L = R * (.90 + .12 * w) * (1 - .10 * abs(u * 2 - 1) ** 3) * mix(.18, 1, v); q = mix(.18, 1, v)
        return M @ V((S(a) * L, -.30 * R * (abs(u * 2 - 1) ** 2 * .7 + .75 * q * q) + (w - .5) * .13 * R * q, C(a) * L))
    n = ribs * nu; o = keep(sheet(fn, n, 4, .022, 'field', 'field', 1.6, 24, ref=M @ V((0, -R * 2.2, R * .5))), 7); o['freev'] = [0.] * len(o.data.vertices); Y = M.to_3x3() @ V((0, 1, 0))
    keep(loop([fn(i / n, 1.) for i in range(n + 1)], .024, .022, 'metal', .8, nrm=lambda i, p: Y, smooth=40), 5)
    for i in range(1, ribs):
        for k in (-1, 1): keep(leaf([fn(i / ribs, v) + Y * k * (.010 if k < 0 else .034) for v in (.16, .55, .98)], [.008, .016, .024], .5, Y * k, 0, 'own', .5), 1.3)
    return o, fn

# ------------------------------------------------------------------ the skeleton
CREW = dict(hip=.50, chest=.70, head=1.05, sh=(.265, .93), elb=.70, wri=.465, leg=.135, knee=.29, ank=.10)
def bones(B=None):
    P = {'root': (None, (0, 0, 0)), 'body': ('root', (0, -.05, WR)), 'barrel': ('body', PIV), 'jaw': ('barrel', BM @ JP), 'load': ('barrel', BM @ V((0, 0, MZ))), 'line': ('body', (0, -1.05, 1.02)), 'rope': ('barrel', BM @ V((0, .02, .30))), 'drum': ('body', DR),
         'cov_R': ('barrel', (-.37, .30, 1.50)), 'cov_L': ('barrel', (.37, .30, 1.50)), 'covB': ('barrel', (0, .78, 1.62)), 'streak': ('load', BM @ V((0, .05, 2.20))), 'wheel_FR': ('root', (-WX, -.05, WR)), 'wheel_FL': ('root', (WX, -.05, WR))}
    c = CREW; at_ = lambda x, y, z: tuple(GB + V((x, y, z))); p = 'g_'
    P.update({'g_hips': ('root', at_(0, 0, c['hip'])), 'g_chest': ('g_hips', at_(0, 0, c['chest'])), 'g_head': ('g_chest', at_(0, -.03, c['head']))})
    for s, sd in SDS: x, z = c['sh']; P.update({p + 'arm' + sd: ('g_chest', at_(s * x, 0, z)), p + 'fore' + sd: (p + 'arm' + sd, at_(s * (x + .05), .02, c['elb'])), p + 'hand' + sd: (p + 'fore' + sd, at_(s * (x + .06), -.02, c['wri'])), p + 'thigh' + sd: ('g_hips', at_(s * c['leg'], 0, c['hip'] - .03)), p + 'shin' + sd: (p + 'thigh' + sd, at_(s * c['leg'], -.01, c['knee'])), p + 'ft' + sd: (p + 'shin' + sd, at_(s * c['leg'], .01, c['ank']))})
    return {k: (q, tuple(h)) for k, (q, h) in P.items()}

def gunner(U, bn):
    """The old salt: a barrel in a coat, a limpet for a hat, a beard that has a mind of its own."""
    H = U.H; h = lambda n: H['g_' + n]; B0 = GB; g = lambda b: bn('g_' + b)
    for s, sd in SDS:
        g('thigh' + sd); limb(h('thigh' + sd) + UP * .05, h('shin' + sd), [(0, .105), (.5, .100), (1.05, .080)], 'hide', 7, .9)
        g('shin' + sd); keep(limb(h('shin' + sd) + UP * .02, h('ft' + sd), [(-.05, .082), (.0, .122), (.18, .126), (.22, .095), (1.0, .080)], 'leather', 8, 1., .1), 1.4)
        g('ft' + sd); a = h('ft' + sd); keep(T(loft([[a + V((x * w, y, -.10 + z * q)) for x, z in ((-1, 0), (-.9, .6), (0, 1), (.9, .6), (1, 0))] for y, w, q in ((.085, .055, .10), (.05, .080, .16), (-.06, .090, .150), (-.15, .105, .095), (-.215, .060, .04))], smooth=35), 'leather', 1.), 1.4)
    WT = lambda c: (lambda t: {'g_hips': 1 - t, 'g_chest': t})(sm(.58, .78, c.z)); g('chest')
    to = keep(T(loft([kr(B0 + V((0, .0, z)), rx, yf, yb, .012, 12, 0, 2.2) for z, rx, yf, yb in ((.46, .235, .215, .195), (.58, .285, .275, .225), (.72, .295, .285, .235), (.86, .275, .235, .225), (.97, .215, .170, .190), (1.04, .120, .105, .120))], smooth=42), 'field', 1.4), 2); U.soft(to, WT); on = on_parts([to])
    P = [V((.03, on(0 + .03, z) - .006, z)) for z in (.97, .84, .70, .56)]; U.soft(detail(leaf(P, [.012, .016, .016, .010], .4, (0, -1, 0), 0, 'lining', 0)), WT)
    for z in (.88, .74, .61): U.soft(detail(T(ball(.026, (-.045, on(-.045, z) - .004, z), (1, .6, 1), 6, 4), 'mark', .4)), WT)
    def sk(u, v): a = u * 2 * pi; f = abs(S(a * 3.5)); k = mix(1., 1.34 + .10 * f, v); return B0 + V((S(a) * .270 * k, -C(a) * .235 * k, .56 - (.27 + .045 * (1 - f)) * v))
    g('hips'); o = keep(sheet(sk, 14, 2, .012, 'team', 'lining', 1.2, 50, True), 2); U.soft(o, lambda c: (lambda t, q: {'g_hips': 1 - t, 'g_thigh_L': t * (q + 1) / 2, 'g_thigh_R': t * (1 - q) / 2})(.7 * sm(.50, .32, c.z), clamp(c.x / .12, -1, 1)))
    T(loft([kr(B0 + V((0, 0, z)), rx, yf, yb, 0, 12, 0, 2.2) for z, rx, yf, yb in ((.545, .262, .245, .205), (.55, .298, .285, .235), (.605, .304, .292, .24), (.61, .27, .25, .21))], smooth=28), 'leather', .9); scallop(frame(B0 + V((0, -.292, .535)), (0, -.05, 1), (0, -1, 0)), .085, 3, 2.2, -.12, .03, 'metal', None, None, 2, r0=.2, ink=.6)
    # the head: broad and flat, a mouth from ear to ear, heavy lids, and the beard
    hc = h('head') + V((0, -.045, .145)); M = Matrix.Translation(hc) @ Matrix.Scale(1.12, 4); g('head')
    with within(M):
        hd = keep(T(loft([kr((0, y, z), rx, yf, yb, k, 12, 0, 2.2) for z, rx, yf, yb, k, y in ((-.150, .080, .080, .09, 0, 0), (-.115, .150, .135, .13, .004, 0), (-.045, .182, .165, .15, .006, 0), (.03, .172, .150, .15, .004, 0), (.10, .135, .115, .13, 0, 0), (.14, .06, .05, .06, 0, 0))], smooth=45), 'skin', 1.1), 1.6); onh = on_parts([hd]); q = lambda x, z, l=0.: V((x, onh(x, z) + .008 - l, z))
        leaf([q(0, .030, .004), q(0, -.015, .040), q(0, -.045, .010)], [.024, .040, .020], .9, (0, -1, .2), 5, 'skin', .7, 45)          # a potato of a nose
        leaf([q(-.125, -.038, .004), q(-.06, -.066, .012), q(0, -.070, .012), q(.06, -.066, .012), q(.130, -.030, .004)], [.002, .013, .015, .013, .002], .4, (0, -1, 0), 0, 'ink', 0)
        for s in (-1, 1):
            n = V((s * .4, -1, .1)); keep(leaf([q(s * .020, .026, .004), q(s * .065, .040, .012), q(s * .118, .034, .004)], [.004, .030, .003], .3, n, 5, 'ink', 0), 1.6); leaf([q(s * .036, .030, .014), q(s * .066, .037, .020), q(s * .098, .033, .012)], [.002, .018, .002], .4, n, 5, 'mark', 0); leaf([q(s * .056, .050, .024), q(s * .058, .024, .024)], [.007, .008], .4, n, 0, 'ink', 0)
            keep(leaf([q(s * .008, .044, .012), q(s * .062, .066, .030), q(s * .132, .040, .010)], [.010, .024, .004], .7, n, 5, 'hide', .7), 1.4)
            for i, (x, L, w, sw) in enumerate(((.036, .25, .036, .06), (.088, .22, .034, .10), (.132, .15, .028, .11))):          # its arms: dark, curled at the ends
                b = q(s * x, -.082, .004); keep(leaf([b + UP * .02, b + V((s * sw * .3, -.055, -L * .35)), b + V((s * sw * .5, -.045, -L * .72)), b + V((s * sw * 1.1, -.075, -L * .98)), b + V((s * sw * 1.6, -.100, -L * .80))], [w, w * 1.05, w * .8, w * .5, 0], .8, (s * .2, -1, 0), 9, 'hide', .8, 50), 1.5)
        # the hat: a limpet, its rim turned up in front and long behind
        def hat(u, v):
            a = u * 2 * pi; i = round(u * 16); j = min(4, int(round(v * 4))); r = (.300, .235, .165, .085, .006)[j]; z = (.045, .105, .195, .275, .325)[j]; bk = max(0, -C(a)); k = 1 + (.07 if i % 2 else -.03) * (1 - v)
            return V((S(a) * r * k, -C(a) * r * k * (.92 if C(a) > 0 else 1.0 + .42 * (1 - v)) + .015, z + (.050 * max(0, C(a)) ** 2 - .130 * bk ** 1.5) * (1 - v) ** 1.5 + .012 * (1 if i % 2 else -1) * (1 - v)))
        keep(sheet(hat, 16, 4, .016, 'own', 'ink', 1.5, 24, True, ref=(0, 0, -.1)), 2.2)
        T(loft([kr((0, .02, z), r, r, r * 1.12, 0, 12) for z, r in ((.118, .224), (.128, .240), (.165, .208), (.170, .19))], smooth=25), 'field', .8); barnacle((.12, -.10, .205), (.7, -.6, .5), .032); barnacle((-.05, .13, .22), (-.3, .8, .5), .036)
        T(tube([(-.10, -.170, -.062), (-.135, -.235, -.075), (-.150, -.270, -.055)], [.013, .012, .014], 5, 4), 'bone', .5); keep(T(loft([ring((-.152, -.278, z), r, None, 7) for z, r in ((-.075, .022), (-.05, .036), (-.005, .034), (-.004, .020))], smooth=25), 'bone', .7), 1.2); T(ball(.020, (-.152, -.278, -.004), (1, 1, .5), 6, 3), 'glow', 0)
    for s, sd in SDS:
        a, e, w = h('arm' + sd), h('fore' + sd), h('hand' + sd); hn = w + V((0, -.02, -.07)); g('arm' + sd); keep(T(tube([a + V((-s * .06, 0, .01)), a.lerp(e, .45) + V((s * .02, 0, 0)), e], [.110, .112, .092], 8, 4), 'field', 1.1), 1.8)
        g('fore' + sd); T(ball(.080, e, 1, 7, 5), 'field', .5); keep(limb(e, w, [(-.05, .080), (.10, .098), (.55, .104), (.58, .075)], 'field', 8, 1., .1), 1.4); limb(e, w, [(.48, .084), (.50, .112), (.62, .112), (.64, .08)], 'own', 8, .7, .05); limb(e, hn, [(.45, .062), (.95, .060)], 'skin', 7, .8)
        g('hand' + sd); keep(T(loft([kr(hn + V((s * x, y, z)), rx, ry, ry, 0, 8, 0, 3) for z, rx, ry, x, y in ((.080, .036, .046, 0, 0), (.03, .058, .072, .008, 0), (-.035, .062, .078, .004, 0), (-.072, .040, .058, 0, 0))], smooth=32), 'skin', .9), 1.6)
        for i in (0, 1, 2): y = -.048 + .048 * i; detail(leaf([hn + V((s * .056, y, .0)), hn + V((s * .038, y, -.066)), hn + V((-s * .034, y, -.074)), hn + V((-s * .064, y, -.02))], [.020, .023, .021, .013], .8, (0, 0, -1), 0, 'skin', .5, 50))

def build():
    U = InkUnit(SLUG, bones, old='dawn_cannon', tier=1); U.element = 'Storm'; tide_palette(U, **COL); H = U.H; bn = lambda b: U.use('base', b)
    with within(BM): eel(bn)
    HM = BM @ Matrix.Translation((0, 0, .50)); bn('load')
    with within(HM): harpoon()
    # a streamer of the side's colour tied under its barbs
    bn('streak'); k = BM @ V((0, .05, 2.20))
    for s, L, w in ((1, .62, .085), (-1, .46, .070)): o = keep(leaf([k, k + V((s * .06, .12, -L * .35)), k + V((s * .02, .24, -L * .70)), k + V((s * .10, .34, -L))], [.024, w, w * .9, 0], .12, (1, .2 * s, .1), 7, 'team', 1., 50), 2); o['freev'] = [clamp((v.co - k).length / L) for v in o.data.vertices]
    # ---------------- the carriage: a cradle of whale ribs on a keel
    bn('body'); T(tube([AXL + XX * -WX, AXL + XX * WX], [.070, .070], 8, 2), 'iron', 1.); KY = [(-.92, .98, .06), (-.70, .84, .115), (-.35, .80, .125), (.05, .82, .125), (.45, .84, .105), (.80, .74, .06)]
    keep(T(loft([[V((x * r, y, z + q * r)) for x, q in ((-1, 0), (-.6, .9), (.6, .9), (1, 0), (.5, -.9), (-.5, -.9))] for y, z, r in KY], smooth=25), 'bone', 1.2), 1.5)
    for y in (-.62, -.36, -.10, .16, .42): detail(leaf([(0, y - .03, .90), (0, y + .02, .985), (0, y + .10, 1.05)], [.055, .045, 0], .8, XX, 0, 'bone', .6))
    for s in (-1, 1):
        for y, top, ln, w in ((-.80, 1.98, -.30, .062), (-.62, 1.62, -.10, .050), (.60, 1.70, .10, .052), (.80, 2.02, .30, .064)):          # ribs that rise beside the gun
            keep(leaf([(s * .05, y * .85, .80), (s * .34, y * .95, .92), (s * .465, y, 1.28), (s * .455, y + ln * .5, top - .22), (s * .345, y + ln, top)], [w * 1.0, w * 1.15, w, w * .8, 0], .75, (0, 1, 0), 11, 'bone', 1.2, 45), 2.2)
        P = [(s * .30, -.60, .72), (s * .44, .0, .60), (s * .44, .60, .56), (s * .36, 1.10, .56), (s * .335, 1.55, .66), (s * .345, 1.98, .80)]; keep(leaf(P, [.055, .092, .092, .076, .058, .038], .85, (s, 0, .25), 15, 'bone', 1.4, 45), 2.4)          # the shafts
        for t0, t1 in (((1.66, .688), (1.96, .795)),): T(tube([V((s * .336, t0[0], t0[1])), V((s * .345, t1[0], t1[1]))], [.055, .050], 7, 2), 'leather', .7)
        keep(leaf([(s * .40, .98, .60), (s * .40, 1.06, .32), (s * .38, 1.12, .0)], [.052, .050, .030], .8, (0, 1, 0), 0, 'bone', 1.1, 40), 1.8); keep(leaf([(s * .38, 1.12, .10), (s * .38, 1.13, .03), (s * .38, 1.18, .0)], [.075, .095, .070], .4, (0, -1, .4), 0, 'metal', .7), 1.2)          # what it stands on
        loft_ = T(loft([[V((s * x, y, z)) for x, y in ((.36, .02 + q), (.52, .02 + q), (.52, .16 + q), (.36, .16 + q))] for z, q in ((.50, 0), (.72, 0))], smooth=0), 'metal', .6)
        T(tube([(s * .455, -.42, 1.50), (s * .33, -.42, 1.50)], [.085, .085], 8, 2), 'metal', .7)
    for i, y in enumerate((-.80, .80)): T(tube([(-.44, y, 1.26), (0, y, 1.12), (.44, y, 1.26)], [.036, .040, .036], 6, 6), 'wood', .8)          # slings of rope under the barrel
    # spare ones, slung on its left side
    SP = frame(V((.60, 1.42, .86)), (0, -1, .10), (1, 0, .1)) @ Matrix.Diagonal((.72, .72, .80, 1)); keep(T(tube([SP @ V((0, 0, 0)), SP @ V((0, 0, 1.9))], [.036, .036], 6, 2), 'bone', .9), 1.4); keep(leaf([SP @ V((0, 0, 1.80)), SP @ V((0, 0, 2.18)), SP @ V((0, 0, 2.62))], [.05, .11, 0], .4, (1, 0, 0), 0, 'steel', 1., 0), 1.6)
    for q in (-1, 1): keep(leaf([SP @ V((q * .05, 0, 2.14)), SP @ V((q * .16, 0, 1.92)), SP @ V((q * .22, 0, 1.68))], [.045, .045, 0], .6, (1, 0, 0), 0, 'steel', .9, 0), 1.4)
    # ---------------- the shield: a scallop as wide as the carriage
    SM = frame(V((0, -.30, 1.30)), (0, .42, 1), (0, 1, -.42)); shl, fn = shield(SM)
    # ---------------- the canvas over the breech, tied down, its hem in scallops
    Z0, Z1 = -.93, .16; RC = .385; NU = 12
    def cover(u, v):
        s = v * 2 - 1; i = round(u * NU); a = abs(s); sg = 1 if s >= 0 else -1; z = mix(Z0, Z1, u) - .16 * max(0, a - .45) * (1 - u) * 1.2; L = 1 + (.10 if i % 3 else -.10) * (a > .85); arc = min(a / .52, 1) * 1.50; q = V((sg * S(arc) * RC, -C(arc) * RC, z)); fall = max(0, a - .52) / .48 * L
        p = BM @ q; return p + V((sg * (.05 * S(fall * pi) + .10 * fall + .022 * (1 if i % 2 else -1) * fall), 0, -.62 * fall))
    bn('barrel'); cv = keep(sheet(cover, NU, 12, .016, 'team', 'lining', 1.6, 42, ref=(0, .3, 1.1)), 2.2); cv['freev'] = [clamp((1.46 - v.co.z) / .60) for v in cv.data.vertices]; CW = lambda c: (lambda t: {'barrel': 1 - t, 'cov_L' if c.x > 0 else 'cov_R': t})(.95 * sm(1.56, 1.22, c.z)); U.soft(cv, CW)
    for u in (.18, .80):          # lashings
        o = keep(loop([cover(u, v) + (cover(u, v) - BM @ V((0, 0, mix(Z0, Z1, u)))).normalized() * .014 for v in [i / 12 for i in range(13)]], .020, .018, 'wood', .8, nrm=lambda i, p, u=u: p - BM @ V((0, 0, mix(Z0, Z1, u)))), 1.4); U.soft(o, CW)
    for v in (.055, .945): E = [cover(i / NU, v) + V(((1 if v > .5 else -1) * .016, 0, 0)) for i in range(NU + 1)]; o = loop(E, .020, .010, 'mark', .3, nrm=lambda i, p, v=v: V((1 if v > .5 else -1, 0, .2)), smooth=50); o['freev'] = [clamp((1.46 - w.co.z) / .60) for w in o.data.vertices]; U.soft(o, CW)
    bn('covB')
    def tail(u, v): a = u * 2 - 1; L = 1 - .34 * (1 - abs(a)); t = v * L; b = BM @ V((S(a * 1.25) * (RC + .01), -C(a * 1.25) * (RC + .01), Z0 + .05)); return b + V((a * .05 * t, .46 * t, -.10 * t - .42 * t * t + .02 * (1 if round(u * 8) % 2 else -1) * t))
    tl = keep(sheet(tail, 8, 4, .014, 'team', 'lining', 1.4, 45, ref=(0, .6, 1.0)), 2); U.soft(tl, lambda c: (lambda t: {'barrel': 1 - t, 'covB': t})(sm(.82, 1.0, c.y)))
    # ---------------- the drum
    bn('drum'); prof = [(-.30, .06), (-.30, .235), (-.255, .245), (-.25, .16)]; X_ = lambda x, r, n=12: ring(DR + XX * x, r, None, n, 2, (0, 1, 0), (0, 0, 1))
    keep(T(loft([X_(x, r, 10) for x, r in sum([[(-.24 + .096 * i, .175), (-.215 + .096 * i, .215), (-.165 + .096 * i, .215)] for i in range(5)], []) + [(.24, .175)]], smooth=30), 'wood', 1.), 1.5)
    for s in (-1, 1):
        keep(T(loft([X_(s * x, r) for x, r in ((.235, .10), (.240, .262), (.275, .262), (.285, .10))], smooth=25), 'metal', 1.), 1.4); T(tube([DR + XX * s * .28, DR + XX * s * .44], [.050, .050], 7, 2), 'iron', .8)
        e = V((0, 0, CRANK)) if s > 0 else V((0, 0, CRANK)); keep(leaf([DR + XX * s * .415, DR + XX * s * .415 + e * .5, DR + XX * s * .415 + e], [.050, .036, .042], .7, XX, 0, 'iron', .9), 1.4); T(tube([DR + XX * s * .40 + e, DR + XX * s * .58 + e], [.036, .036], 7, 2), 'leather', .8)
    # the rope: from the harpoon's ring down in a bow, and back under the gun; and the rope that has run out (it sleeps in the throat)
    bn('line'); q = BM @ V((0, .05, 1.96)); P = [q, V((.02, -1.86, 1.06)), V((.02, -1.40, .86)), V((0, -1.02, 1.00)), V((0, -.80, .98))]; keep(T(tube(P, [.026] * 5, 6, 12, smooth=35), 'wood', .8), 1.6)
    bn('rope'); O = H['rope']; P = [O + V((.05 * S(i * 1.9) * min(1, i), -.105 * i, .09 * C(i * 1.35) * min(1, i * .5))) for i in range(10)]; keep(T(tube(P, [.030] * 10, 5, 22, smooth=35), 'wood', .8), 2)          # modelled short, inside the barrel; the clips draw it out 4 times as long
    # ---------------- wheels, gunner
    for b, s in (('wheel_FR', -1), ('wheel_FL', 1)): bn(b); sand_dollar(H[b], s, WR)
    gunner(U, bn)
    # ---------------- worn
    U.use('W_0', 'barrel'); T(ball(.001, (0, 0, 1.5), 1, 4, 3), 'ink', 0)
    with within(BM): leaf([(.20, -.275, .70), (.12, -.335, .78), (.17, -.33, .84), (.06, -.37, .98)], [.004, .022, .016, 0], .4, (.3, -1, 0), 0, 'ink', 0)
    U.use('W_0', 'body'); from race_beastkin_ink import arrow; arrow(fn(.78, .6), (.35, -1, .45), 1.4); arrow(V((-.44, .3, .64)), (-1, .4, .5), 1.3)
    # ---------------- the elements
    RIM = [(fn((i + .5) / 7, 1.), SM.to_3x3() @ V((S(((i + .5) / 7 - .5) * 2.8), 0, C(((i + .5) / 7 - .5) * 2.8))), 1.8) for i in range(7)]
    U.kit(crest={'M': BM @ Matrix.Translation((0, -.30, 1.02)) @ Matrix.Rotation(-pi / 2, 4, 'X') @ Matrix.Rotation(pi, 4, 'Z') @ Matrix.Diagonal((1.35, 1.35, 1.15, 1)), 'bone': 'barrel'}, shoulders=[{'at': (s * .42, .92, 1.62), 's': s, 'k': 1.05, 'bone': 'body'} for s in (-1, 1)], weapon={'M': HM @ Matrix.Translation((0, 0, .95)) @ Matrix.Diagonal((3.0, 3.0, .95, 1)), 'bone': 'load', 'blade': False},
          sign=[{'M': Matrix.Translation((s * .52, .30, 1.36)) @ Matrix.Rotation(s * pi / 2, 4, 'Z') @ Matrix.Diagonal((.80, 1, .80, 1)), 'bone': 'barrel', 'on': [cv]} for s in (-1, 1)], rim={'points': RIM, 'bone': 'body'}, back={'at': (0, .50, 1.55), 'k': 1.05, 'bone': 'body'}, feet={'k': 2.2})
    for g_, os_ in F.groups.items():          # the signs hang with the canvas
        for o in os_:
            if g_[0] == 'E' and g_[-1] == '0' and o['bone'] == 'barrel' and .30 < abs(sum(v.co.x for v in o.data.vertices) / len(o.data.vertices)) and sum(v.co.y for v in o.data.vertices) / len(o.data.vertices) > .05: F.wts[o.name] = CW
    U.use('E_Storm_1', 'wheel_FR')          # its own storm: sparks off the wheels, a crown of lightning down the coils
    for b, s in (('wheel_FR', -1), ('wheel_FL', 1)):
        F.bone = b
        for i in range(5): a = 2 * pi * i / 5 + .93; d = V((0, C(a), S(a))); bolt(H[b] + d * WR * .55 + XX * s * .10, d, d.cross(XX), .34, .030, XX * s, 2, .20)
    U.use('E_Storm_2', 'barrel')
    with within(BM):
        for i in range(6): a = 2 * pi * i / 6 + .5; d = V((S(a), -C(a), 0)); bolt(d * .33 + UP * .37, d + UP * .35, UP - d * .3, .46, .040, d.cross(UP), 3, .18)
    U.R0 = dict(PIV=PIV, AX=AX, GB=GB, DR=DR, CRANK=CRANK, WR=WR)
    return U
if __name__ == '__main__':
    U = build()
    if os.environ.get('PARTS'):
        c = {}
        for o in F.groups['base']: c.setdefault(o['bone'], []).append(sum(len(p.vertices) - 2 for p in o.data.polygons))
        for b, l in sorted(c.items(), key=lambda q: -sum(q[1])): print('PARTS', b, sum(l), sorted(l)[::-1][:12])
    U.finish(actions=[(n, U.old['act_' + n], n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die')], light=4700)
