"""Whistler's Pen, Ink Legend: three monsters in one stockade, and the whistle that called them. Sharpened, lashed logs and tusks run round the U; out of the back left stall a frilled three-horned brute shoves its
head over the bars, in the tall cage at the back right hangs a moth with too many eyes, and out of the kennel in front something flat and full of teeth has its claws on the sill already. Each wears the broad
collar of the side's colour with its bell. Over the yard, on a crooked post, the great bone whistle; hides in the side's colour over every stall; the bowl of ice, a rack of collars, a trough. Bronze.
Collars, bells, whistle, traps and loops are the Trapper's own (units/trapper.py)."""
import os, sys; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_h, '..'), os.path.join(_h, '..', 'units')]
from build_beastkin import *
import trapper as TR
U = InkBuilding('c_pen', shape=['#.#', '###'], tier=0, element='Frost', ground='dirt'); U.use('base')
U.palette(skin=('#a3a867', '#626b47', '#252b22'), skinD=('#e3d6a4', '#a3936c', '#443b38'), hair=('#75527f', '#472f55', '#1b1224'), hide=('#b58fae', '#7a5578', '#2f1f36'), ownD=('#5d5869', '#373342', '#15131b'), own=TR.SKINS['own'], wood=('#96684a', '#5e3f33', '#241820'), dirt=('#85736a', '#594a4e', '#251d26'), flesh=('#a33a4e', '#5e1f38', '#260d1e'))
rg = random.Random(8); nz = lambda *v: V(v).normalized()

# ------------------------------------------------------------------ the stockade
def log(b, h, w=.056, lean=(0, 0), bend=.02, tip=.13, k=20):
    """A trunk, crooked, sharpened to a pale point."""
    b = V(b); a = rg.random() * 2; t = b + V((lean[0] + rg.uniform(-bend, bend), lean[1] + rg.uniform(-bend, bend), h)); s = b.lerp(t, 1 - tip / h) + V((rg.uniform(-bend, bend), rg.uniform(-bend, bend), 0)) * .5
    return keep(T(loft([ring(b - UP * .01, w * 1.10, None, 5, phase=a), ring(s, w * .92, None, 5, phase=a), [t] * 5], (False, False), 0), 'wood', 1., back=('own', lambda p: 5 <= p.index)), k)
def band_(*a, **k):
    """The Trapper's collar; its light copy is the band alone, whole, with the bell."""
    n = len(F.new); TR.collar(*a, **k); keep(F.new[n], 20); detail(F.new[n + 1:n + 3])
def lash(p, d, n, w=.055, L=.05):
    """A cross of rope where a rail meets a trunk."""
    x = V(d).normalized(); n = V(n).normalized(); u = n.cross(x)
    for s in (-1, 1): detail(rib([(p - x * w * s - u * L * .8, n), (p + n * .016, n), (p + x * w * s + u * L * .8, n)], .014, 'own', ends=(.8, .8)))
def run(a, b, n, h0, h1, out, rail=(.30, .72), w=.058, tusk=(), lean=.0, inner=False):
    """Logs from a to b, their heights from h0 to h1; out: the outer side; tusk: the numbers replaced by a tusk that stands higher."""
    a, b, out = V((*a, 0)), V((*b, 0)), V((*out, 0)); d = (b - a) / n; hs = []
    for i in range(n):
        c = a + d * (i + .5); h = mix(h0, h1, (i + .5) / n) * rg.uniform(.88, 1.12); hs.append(h)
        if i in tusk: c -= out * .01; e = d.normalized() * (1 if i < n / 2 else -1); keep(leaf([c - UP * .02, c + out * .05 + UP * h * .45, c + out * .02 + UP * h * .95 + e * .03, c - out * .13 + UP * h * 1.32 + e * .10], [w * 1.25, w * 1.15, w * .8, 0], .85, out, 7, 'bone', 1.2, 30), 2.2)
        else: log(c, h, w, (out.x * lean, out.y * lean))
    for f in rail:
        s = (out if not inner else -out) * w * .95; z0, z1 = h0 * f, h1 * f; p, q = a + s + UP * (z0 + .01), b + s + UP * (z1 - .01); beam(p, q, .021, 'wood', .8, 4)
        for i in range(0, n, 2): c = a + d * (i + .5) + s * 1.3 + UP * mix(z0, z1, (i + .5) / n); lash(c + s * .32, d, s)
    return hs
run((-1.43, .92), (-.55, .92), 7, 1.02, .96, (0, 1), tusk=(3,)); run((-1.43, -.02), (-1.43, .88), 7, .70, .98, (-1, 0), tusk=(2, 5)); run((-1.43, -.50), (-1.43, -.06), 4, .36, .58, (-1, 0), (.55,))
run((-.565, .10), (-.565, .86), 5, .56, .84, (1, 0), tusk=(2,), rail=(.4,)); run((.565, .10), (.565, .88), 5, .40, .58, (-1, 0), (.55,)); run((.60, .925), (1.43, .925), 7, .60, .64, (0, 1), (.6,), tusk=(4,)); run((1.43, -.04), (1.43, .88), 7, .46, .62, (1, 0), (.55,), tusk=(2, 5))
run((-.48, -.065), (.48, -.065), 7, .34, .32, (0, 1), (.6,), w=.056)
for x, y, h, lx, ly in ((-1.42, -.93, .30, -.05, -.05), (-.90, -.945, .24, 0, -.05), (.36, -.945, .30, .0, -.05), (.47, -.94, .24, .02, -.05)): log((x, y, 0), h, .046, (lx, ly), tip=.12)

def zigrib(fn, us, vs, w, c):
    P = []
    for u, v in zip(us, vs): p = fn(u, v); n = (fn(min(u + .02, 1), v) - fn(max(u - .02, 0), v)).cross(fn(u, min(v + .04, 1)) - fn(u, max(v - .04, 0))).normalized(); n = n if n.dot(p - c) > 0 else -n; P.append((p + n * .022, n))
    rib(P, w, 'mark', 0., ends=(1, 1)); keep(F.new[-1], 9)
def hidecloth(fn, nu, nv, th=.018, zig=(), k=20, ink=1.5, inner='ink', ref=None, w=.013):
    """A dyed hide; zig = [(us, vs)] the pale zigzags on it."""
    o = keep(sheet(fn, nu, nv, th, 'field', inner, ink, 25, ref=ref), k); o['freev'] = [0.] * len(o.data.vertices)
    for us, vs in zig: zigrib(fn, us, vs, w, V(ref))
    return o
def zz(n, a, b, u0=0., u1=1.): return [mix(u0, u1, i / n) for i in range(n + 1)], [a if i % 2 else b for i in range(n + 1)]

# ------------------------------------------------------------------ back left: the frilled one, head and shoulders over the bars
def brute(M):
    with grown(M):
        hd = keep(sweep([(0, .16, .06, .15, .15, .15), (0, .02, .06, .205, .165, .19, .01, 0), (0, -.13, .02, .185, .130, .165, .015, 0), (0, -.27, -.055, .125, .090, .125, .015, 0), (0, -.385, -.115, .085, .062, .090, .01, 0), (0, -.455, -.165, .030, .030, .065)], 'skin', 1.4, 10, 2.2, 0), 2.4)
        paint(hd, lambda c, n: 'bone' if c.y < -.345 else 'skinD' if n.z < -.35 else None)
        sweep([(0, -.10, -.150, .130, .03, .05), (0, -.27, -.205, .085, .02, .045), (0, -.395, -.262, .034, .012, .030)], 'skinD', 1., 7, 2.1, 0); leaf([(0, -.445, -.235), (0, -.30, -.170), (0, -.16, -.130)], [.028, .080, .11], .1, (0, 0, -1), 0, 'ink', 0)
        # the frill: a scalloped shield of skin behind the skull, a spike of horn on every point
        NF = 12; A = 2.05
        def fr(u, v): a = (u * 2 - 1) * A; i = round(u * NF); r = mix(.13, .445 * (1. if i % 2 else .82) * (1 - .10 * abs(u * 2 - 1)), v); return V((S(a) * r * 1.08, .075 + .17 * v - .06 * v * v, .055 + C(a) * r))
        o = keep(sheet(fr, NF, 2, .030, 'skinD', 'skin', 1.4, 0, ref=(0, .8, .05)), 2.4); o['freev'] = [0.] * len(o.data.vertices)
        for i in range(1, NF, 2):
            p = fr(i / NF, .97); q = (p - V((0, .15, .055))).normalized(); keep(leaf([p - q * .05, p + q * .035, p + q * .125 - YY * .03], [.036, .032, 0], .8, (0, -1, 0), 0, 'bone', .8), 1.8)
            q0, q1 = fr(i / NF, .30), fr(i / NF, .86); detail(leaf([q0 - YY * .022, q0.lerp(q1, .55) - YY * .026, q1 - YY * .014], [.010, .024, .003], .3, (0, -1, 0), 0, 'skin', 0))
        for s in (-1, 1):
            keep(T(tube([(s * .095, -.045, .165), (s * .135, -.150, .275), (s * .150, -.300, .345), (s * .120, -.440, .385)], [.058, .047, .028, 0], 6, 8, smooth=0), 'bone', 1.3), 2.4)
            detail(bracer((V((s * .118, -.100, .225)), (s * .25, -1, .85)), .050, w=.020, th=.012, n=6))
            bigeye(s, (s * .178, -.150, .030), (s * .90, -.50, .32), .050, .036, .30, 'skin', bw=.026, up=(0, .5, 1))
            leaf([(s * .050, -.425, -.110), (s * .066, -.395, -.095)], [.012, .004], .4, (s * .7, -.6, .4), 0, 'ink', 0)
            detail(leaf([(s * .020, -.450, -.225), (s * .078, -.330, -.180), (s * .150, -.160, -.110)], [.004, .010, .001], .5, (s, -.5, -.1), 0, 'ink', 0))
        keep(leaf([(0, -.300, .010), (0, -.350, .085), (0, -.370, .185)], [.046, .038, 0], .9, (0, -1, .2), 0, 'bone', 1.1), 2)
BM = look((-1.02, -.095, .815), .20, 1.06, .06)
keep(sweep([(-.98, .76, .30, .28, .24, .28), (-.99, .60, .46, .34, .32, .44), (-.99, .38, .54, .33, .30, .46), (-.985, .16, .64, .23, .21, .28), (-.98, .0, .76, .19, .17, .19)], 'skin', 1.4, 9, 2.2, 0), 1.6)          # its back and neck under the awning
brute(BM)
band_(frame((-.985, .125, .655), (0, -1, .62), (0, -.62, -1)), .262, .262, .058, 10, .018, .075)
def foot3(p, yaw=0.):          # a stump of a foot, three nails, over the bar
    p = V(p); X, D = V((C(yaw), S(yaw), 0)), V((S(yaw), -C(yaw), 0)); keep(T(loft([[p + D * d + UP * z + X * C(2 * pi * i / 7) * r + D * S(2 * pi * i / 7) * r * .9 for i in range(7)] for d, z, r in ((-.10, .16, .085), (-.02, .06, .092), (.03, -.045, .098), (.035, -.075, .080))], smooth=0), 'skin', 1.1), 1.5)
    for t in (-.7, 0, .7): q = p + D * (.03 + .092 * C(t)) + X * .092 * S(t) - UP * .040; leaf([q + UP * .045, q + D * .035, q + D * .03 - UP * .055], [.024, .027, 0], .8, D + X * S(t), 0, 'bone', .6); detail(F.new[-1])
foot3((-1.27, -.035, .520), -.15); foot3((-.700, -.03, .500), .2)
for z, x0, x1, dz in ((.42, -1.50, -.50, .02), (.20, -1.48, -.52, -.02)): beam((x0, .010, z), (x1, .004, z + dz), .036, 'wood', 1.1, 5, .030)
for x, h in ((-1.44, .74), (-.545, .66)): log((x, .02, 0), h, .058, tip=.12); lash(V((x, -.045, .43)), XX, (0, -1, 0), .07, .06)
for x, h in ((-1.17, .44), (-.83, .40)): log((x, .035, 0), h, .044, tip=.10)

# its awning: a hide over a bent pole, high behind, dipping to the front
AP = [V((x, y, z)) for x, y, z in ((-1.0, 1.00, 1.10), (-1.0, .78, 1.33), (-1.0, .50, 1.30), (-1.0, .17, 1.215))]; AQ = spline(AP, 25)
def awn(u, v):
    a = u * 2 - 1; i = round(u * 10); t = v * (1 + (.075 if i % 2 else -.035) * (v > .9)); k = min(t, 1) * 24; j = min(23, int(k)); p = AQ[j].lerp(AQ[j + 1], k - j); p = p + (AQ[24] - AQ[23]) * max(0, t - 1) * 24
    sag = -.050 * (1 - (2 * abs(a) - 1) ** 2); return p + V((a * .555, -.015 * (i % 2), sag - .12 * max(0, abs(a) - .82) / .18))
R1 = hidecloth(awn, 10, 3, zig=[zz(20, .90, .80, .02, .98), zz(16, .20, .12, .06, .94)], ref=(-1.0, .5, .4))
for s in (-1, 1):
    x = -1.0 + s * .475; log((x, .885, .02), 1.48, .042, (s * .02, -.065), tip=.14); log((x + s * .01, .13, .02), 1.38, .038, (0, .035), tip=.13)
    lash(V((x, .135, 1.20)), XX, (0, -1, .4), .05, .05); lash(V((x, .80, 1.35)), XX, (0, -.6, 1), .05, .05)
for sd, a, b in ((0, .10, .42), (1, .62, .92)): detail(drape(lambda u, w: (awn(u, w) + UP * .012, nz(0, -.1, 1)), zig(2, a, b, .52, .36, 3 + sd), 'snow', .012, 2))

# ------------------------------------------------------------------ back right: a moth with too many eyes in a cage of bent saplings
CC = V((1.0, .455, 0)); NB = 9
def bar(i, off=0.):
    a = 2 * pi * (i + .5) / NB; d = polar(a); w = {0: .16, NB - 1: -.16}.get(i, 0); e = V((C(a), S(a), 0)) * w
    return [CC + d * .40 - UP * .02, CC + d * .455 + e * .55 + UP * .34, CC + d * .465 + e + UP * .70, CC + d * .36 + e * .5 + UP * 1.08, CC + d * .10 + UP * 1.34, CC - d * .05 + UP * 1.50]
for i in range(NB): keep(T(tube(bar(i), [.034, .034, .031, .029, .025, .006], 5, 7, smooth=0), 'wood', 1.), 1.5)
for z, r in ((.115, .425), (.985, .405)): keep(TR.hoop(lambda a: (CC + polar(a) * r + UP * z, polar(a), UP), [(-.026, -.020), (.034, -.012), (.034, .012), (-.026, .020)], 12, 'wood' if z < .5 else 'own', .9), 1.5)
def moth(M):
    with grown(M):
        bd = keep(T(loft([kr((0, y, z), r, f, b, .01, 10, 0, 2.1) for z, r, f, b, y in ((-.36, .07, .07, .07, .03), (-.26, .16, .15, .15, .02), (-.10, .205, .19, .19, .01), (.04, .175, .15, .17, 0), (.10, .20, .18, .18, -.01), (.22, .225, .20, .20, -.015), (.33, .15, .13, .15, 0), (.38, .05, .05, .06, .01))], smooth=0), 'hair', 1.4), 2.2)
        t = BVHTree.FromPolygons([v.co.copy() for v in bd.data.vertices], [list(p.vertices) for p in bd.data.polygons])
        def sk(x, z, o=.006): h = t.ray_cast(V((x, -1, z)), V((0, 1, 0))); h = h if h[0] is not None else t.find_nearest(V((x, -.2, z))); return h[0] + h[1] * o, h[1]
        for x, z, r in ((.0, .225, .072), (.128, .245, .046), (-.128, .240, .048), (.066, .325, .030), (-.072, .322, .028), (.185, .180, .026), (-.180, .185, .028)):         # the eyes: round, wide awake
            p, n = sk(x, z); X = n.cross(UP).normalized(); Y = X.cross(n); pg = lambda k, o, m=7: [p + n * o + (X * C(2 * pi * i / m) + Y * S(2 * pi * i / m)) * r * k for i in range(m)]
            detail(raw(pg(1.42, .002), [tuple(range(7))], 'ink', 0., 0., n)) if r < .03 else raw(pg(1.42, .002), [tuple(range(7))], 'ink', 0., 0., n); keep(raw([p + n * .016] + pg(1.0, .010), [(0, i + 1, (i + 1) % 7 + 1) for i in range(7)], 'glow', 0., [1.] + [.6] * 7, n), 3)
            leaf([p + n * .019 + Y * r * .7, p + n * .022, p + n * .019 - Y * r * .7], [.001, r * .20, .001], .3, n, 0, 'ink', 0) if r > .03 else None; detail(F.new[-1]) if .03 < r < .06 else None
        P = [sk(x, z, .008)[0] for x, z in ((-.13, .140), (-.06, .105), (0, .098), (.06, .105), (.13, .140))]; leaf(P, [.002, .020, .024, .020, .002], .3, (0, -1, 0), 0, 'ink', 0)
        for x in (-.085, -.03, .03, .085): q = sk(x, .125 + .5 * x * x, .016)[0]; detail(leaf([q, q - UP * .050], [.013, 0], .7, (0, -1, 0), 0, 'bone', .3))
        for i in range(9): a = (i - 4) / 4 * 2.6; d = polar(a); keep(leaf([d * .150 + UP * .075, d * .235 + UP * .0, d * .205 - UP * (.13 + .03 * (i % 2))], [.052, .066, 0], .3, d, 0, 'hide' if i % 2 else 'hair', .8), 1.2); detail(F.new[-1])          # a ruff under the collar
        for i in range(7): a = (i - 3) / 3 * 2.4 + .2; d = polar(a); detail(leaf([d * .185 - UP * .10, d * .215 - UP * .20, d * .16 - UP * .34], [.050, .058, 0], .3, d, 0, 'hair', .7))
        for s in (-1, 1):
            f = [V(q) for q in ((s * .055, -.02, .36), (s * .13, -.09, .47), (s * .25, -.16, .50), (s * .36, -.20, .43))]; keep(leaf(f, [.012, .013, .010, 0], .8, (0, -1, .3), 7, 'hide', .7), 2)          # feelers, like combs
            for k in range(4): q = f[1].lerp(f[3], k / 3.4) + UP * .012; detail(leaf([q, q + V((s * .03, -.01, .075 - .012 * k))], [.011, 0], .5, (0, -1, 0), 0, 'hide', .4))
            # the wings, forced out between the bars: three fingers with skin between
            w0 = V((s * .16, .06, .06)); tp = [V((s * .52, .02, .50)), V((s * .60, -.08, .12)), V((s * .50, -.12, -.28)), V((s * .22, .02, -.36))]
            for j in range(3):
                a_, b_ = tp[j], tp[j + 1]; m = a_.lerp(b_, .5).lerp(w0, .30); keep(raw([w0, a_, m, b_] + [q + V((0, .022, 0)) for q in (w0, a_, m, b_)], [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (1, 5, 6, 2), (2, 6, 7, 3), (0, 4, 5, 1), (0, 3, 7, 4)], 'hair' if j % 2 == 0 else 'hide', 1.1, 0., lambda c, w0=w0, a_=a_, b_=b_: c - (w0 + a_ + b_) / 3), 3)
            for j in range(3): e = tp[j]; keep(leaf([w0, w0.lerp(e, .55) - YY * .02, e, e + (e - w0).normalized() * .09 - UP * .05], [.022, .017, .014, 0], .9, (0, -1, 0), 0, 'ownD' if j else 'bone', .8), 1.6)
MM = look(CC + V((.0, -.065, .500)), .30, 1.06, -.26); moth(MM); band_(MM @ Matrix.Translation((0, -.004, .060)), .208, .198, .050, 10, .016, .068)
def cap(u, v): a = 2 * pi * u; i = round(u * 14) % 14; f = max(0, C(a - .25)) ** 1.5; r = spline([.045, .13, .30, .49 - .08 * f], 25)[int(round(v * 24))]; z = spline([1.485, 1.39, 1.25 + .02 * f, 1.05 + .14 * f], 25)[int(round(v * 24))]; k = (.050 if i % 2 else -.030) * (v > .9); return CC + polar(a) * (r + k * .3) + UP * (z - k) + V((.02 * (1 - v), 0, 0))
R2 = keep(sheet(cap, 14, 3, .018, 'field', 'ink', 1.5, 25, True, ref=tuple(CC + UP * 1.0)), 20); R2['freev'] = [0.] * len(R2.data.vertices)
zigrib(cap, [i / 14 for i in range(15)], [.875 if i % 2 else .708 for i in range(15)], .015, CC + UP * .9)
keep(TR.hoop(lambda b: (CC + polar(b) * .050 + UP * 1.475 + V((.02, 0, 0)), polar(b), UP), [(-.01, -.03), (.022, -.018), (.022, .018), (-.01, .03)], 7, 'metal', .7), 1.5)

# ------------------------------------------------------------------ front right: the low kennel
KX = .885; KW = .385
T(loft([[V((KX + x, y, z)) for x, z in ((-KW + .05, 0), (KW - .05, 0), (KW - .05, h), (-KW + .05, h))] for y, h in ((-.60, .37), (-.13, .50))], smooth=0), 'ink', .8)
for s in (-1, 1):
    x = KX + s * KW
    for i, (z, y0) in enumerate(((.055, -.74), (.160, -.71), (.265, -.73), (.365, -.66))): y1 = -.10 - .01 * i; keep(T(loft([ring((x + s * -.012 * i, y, z), .056, .056, 5, 2, XX, UP, .3 * i) for y in (y0, y1)] , smooth=0), 'wood', 1., back=('own', lambda p: abs(p.normal.y) > .7)), 1.4)
    log((x + s * .045, -.60, 0), .62, .040, (s * -.01, 0), tip=.10)
def kroof(u, v): i = round(u * 10); t = v * (1 + (.11 if i % 2 else -.05) * (v > .9)); a = u * 2 - 1; return V((KX + a * .475, mix(-.075, -.645, t), mix(.640, .525, t) + .060 * (1 - a * a) - .055 * max(0, abs(a) - .78) / .22 - .035 * S(pi * t) - .10 * max(0, t - .93)))
R3 = hidecloth(kroof, 10, 3, zig=[zz(20, .88, .75, .02, .98)], ref=(KX, -.45, .2))
detail(drape(lambda u, w: (kroof(u, w) + UP * .012, UP), zig(2, .52, .90, .50, .26, 9), 'snow', .012, 2))
def gulper(M):
    """Flat, wide, charcoal: all jaw, four eyes on top."""
    with grown(M):
        hd = keep(sweep([(0, .30, .10, .17, .10, .12), (0, .10, .13, .225, .11, .10, .01, 0), (0, -.06, .125, .245, .085, .07, .014, 0), (0, -.20, .10, .205, .062, .05, .012, 0), (0, -.29, .085, .11, .04, .035)], 'ownD', 1.4, 10, 2.3, 0), 2.3); keep(sweep([(0, .10, .030, .20, .03, .04), (0, -.08, .020, .235, .02, .04), (0, -.22, .018, .195, .016, .035), (0, -.31, .022, .10, .012, .028)], 'ownD', 1.2, 8, 2.3, 0), 2)
        leaf([(0, .02, .062), (0, -.16, .058), (0, -.27, .055)], [.21, .195, .10], .12, UP, 0, 'flesh', 0)
        for s in (-1, 1):
            for j, a in enumerate((.10, .42, .78, 1.16)): p = V((s * S(a) * .222, -.055 - C(a) * .232, .068)); up = j % 2; q = p + UP * (.018 if up else -.022); (keep if j < 2 else detail)(leaf([q, q + UP * (-.085 if up else .090)], [.021, 0], .8, V((s * S(a), -C(a), 0)), 0, 'bone', .5))
            bigeye(s, (s * .105, -.110, .194), (s * .55, -1, .85), .050, .032, .30, 'ownD', bw=.020, up=(0, .7, 1))
            M_ = frame((s * .182, -.045, .188), (0, .7, 1), (s * .8, -1, .8)); dec(M_, [(-.044, 0), (0, -.024), (.044, 0), (0, .024)], 'ink', .010); dec(M_, [(-.028, 0), (0, -.014), (.028, 0), (0, .014)], 'glow', .014, 1.)
            detail(leaf([(s * .035, -.285, .122), (s * .055, -.262, .130)], [.010, .003], .4, (0, -.5, 1), 0, 'ink', 0))
        for y, L in ((-.02, .07), (.14, .13), (.23, .12)): keep(leaf([(0, y - .03, .215), (0, y + .02, .235 + L * .6), (0, y + .10, .235 + L)], [.034, .028, 0], .5, XX, 0, 'bone', .8), 1.5)
GM = look((KX, -.625, .035), .14, .94); gulper(GM); band_(GM @ frame((0, .055, .100), (0, -1, .10), (0, -.10, -1)), .268, .182, .052, 10, .018, .05, full=False); detail(F.new[-1])
for x, yw in ((KX - .285, -.25), (KX + .265, .20)):          # claws on the sill
    bigpaw((x, -.72, .0), yw, .070, .085, .150, 'ownD', 3, 'bone', .085, .9)

# ------------------------------------------------------------------ the whistle on its crooked post
WM = frame((-.480, -.480, 1.150), (1, -.02, .06), (-.05, .15, 1)); TR.whistle(WM, 4.35, 8, hk=1.15, side=1.35, fat=.86)
keep([o for o in F.new[-6:] if len(o.data.polygons) > 60], 20); detail(F.new[-1])
for t, w in ((.10, .0225), (.135, .0235), (.90, .0425)): c = WM @ V((0, .010 * 4.35 if t < .5 else -.052 * 4.35, t * .245 * 4.35)); d = V((1, 0, .12 if t < .5 else .75)).normalized(); detail(TR.hoop(lambda a: (c + (YY * -S(a) + d.cross(YY) * C(a)) * w * 3.74, YY * -S(a) + d.cross(YY) * C(a), d), [(-.004, -.010), (.006, 0), (-.004, .010)], 8, 'ink', 0))
PB = [V((.16, -.40, -.02)), V((.08, -.37, .42)), V((.16, -.42, .82)), V((.10, -.47, 1.09))]; keep(T(tube(PB, [.085, .070, .062, .056], 6, 8, smooth=0), 'wood', 1.3), 2)
for d, L in ((V((-.55, .05, 1)), .30), (V((.60, -.02, 1)), .26)): b = PB[3] - UP * .10; keep(leaf([b, b + V((d.x * .22, d.y * .2, .11)), b + V((d.x * .30, d.y * .3, L))], [.048, .042, .010], .9, (0, -1, 0), 5, 'wood', 1.1), 2)          # the fork that holds it
for a in (.5, 2.4, 4.3): p = V((.14, -.40, 0)) + polar(a) * .10; detail(rock(p, .085, .13, int(a * 9), 'stone'))
wp = lambda t, o=0.: WM @ V((0, .008 * 4.35 + o, t * .245 * 4.35))
for t in (.40, .52): c = wp(t); T(tube([c + V((0, -.155, .02)), c + V((.01, -.10, .150)), c + V((.0, .10, .145)), c + V((0, .15, -.02)), c + V((.0, .0, -.165)), c + V((0, -.155, .02))], [.020] * 6, 4, 11, smooth=0), 'own', .7); detail(F.new[-1])
def tail_(b, L, w, seed):          # the long ends of the cord's cloth, hanging in the wind
    fn = lambda u, v: V(b) + WIND * (.20 * L * v * v) + V(((u - .5) * 2 * w * (1 - .1 * v), .025 * S(5 * v + seed), -L * v * (1 - .16 * (1 - abs(u * 2 - 1)))))
    keep(sheet(fn, 2, 6, .010, 'team', 'lining', 1.1, 45, ref=V(b) + V((0, 1, -L * .5))), 2.2)
tail_(wp(.235) + V((.0, -.10, -.02)), .56, .060, 0); tail_(wp(.235) + V((.05, -.03, -.02)), .40, .050, 2); detail(F.new[-1])
# hung under it: a collar far too big for anything in this pen
hb = wp(.74) - UP * .10; HB_ = V((.360, -.485, .800)); T(tube([hb, HB_ + UP * .17], [.012, .012], 4, 2, smooth=0), 'own', .6); band_(frame(HB_, (.45, -1, .10), (0, 0, -1)), .155, .155, .050, 10, .016, .062)
pennant(wp(.985) + V((-.04, .02, .20)), .62, .085, WIND, .06, .05, 9)

# ------------------------------------------------------------------ the yard: the bowl of ice, a rack of collars, a trough, a trap, a catch-pole
FC = V((-.400, -.690, .335))
for a in (.4, 2.5, 4.6): d = polar(a); b = V((FC.x, FC.y, 0)); keep(leaf([b + d * .25 - UP * .01, b + d * .265 + UP * .16, b + d * .19 + UP * .33, b + d * .255 + UP * .50], [.040, .040, .032, 0], .9, d, 6, 'bone', 1., 30), 2.2)
keep(T(loft([ring(V((FC.x, FC.y, FC.z + z)), .245 * k, None, 9) for z, k in ((-.20, .40), (-.10, .86), (0, 1.05), (.014, .94), (-.045, .72))], (True, True), 25), 'stone', 1.3, back=('ink', lambda p: p.normal.z > .8)), 2.2); detail(bracer((FC - UP * .055, UP), .238, 'metal', .022, .018, 9))
RY = -.175
for x in (-.40, .43): log((x, RY, 0), .60, .036, tip=.09)
beam((-.47, RY - .01, .475), (.50, RY - .015, .490), .021, 'wood', .8, 5)
for x, r, t in ((-.27, .096, .2), (-.04, .104, -.12)): band_(frame((x, RY - .055, .480 - r * .92), (t, -1, .25), (0, -.1, -1)), r, r, .030, 9, .012, .032, full=False); detail(F.new[-4:])
def trough(x0, x1, y, r):
    q = lambda x, a, k: V((x, y + S(a) * r * k, .035 + r - C(a) * r * k * .95)); A = [-1.45 + 2.9 * i / 5 for i in range(6)]
    keep(T(loft([[q(x, a, 1.) for a in A] + [q(x, a, .74) for a in A[::-1]] for x in (x0, x1)], smooth=0), 'wood', 1.2, back=('own', lambda p: abs(p.normal.x) > .8)), 2)
    raw([V((x, y + s * r * .74, .035 + r * .74)) for x, s in ((x0 + .03, -1), (x1 - .03, -1), (x1 - .03, 1), (x0 + .03, 1))], [(0, 1, 2, 3)], 'flesh', 0., 0., UP)
    for i in range(5): x = mix(x0 + .08, x1 - .08, i / 4); d = V((S(i * 2.1) * .7, C(i * 1.7) * .5, .55)).normalized(); b = V((x, y, .035 + r * .7)); leaf([b, b + d * .07, b + d * .15], [.020, .014, .022], .8, (0, -1, .5), 0, 'bone', .6); detail(F.new[-1])
trough(-1.24, -.68, -.300, .115)
n_ = len(F.new); TR.jaws(frame((.215, -.790, .022), UP, (.25, -1, 0)), .135, .95, 5); detail(F.new[n_:])
cp0, cp1 = V((-1.27, -.40, .0)), V((-1.44, -.16, .86)); cd = (cp1 - cp0).normalized(); keep(beam(cp0, cp0 + cd * .92, .021, 'wood', .9, 5), 2); TR.noose(frame(cp0 + cd * 1.09, cd, (.45, -1, 0)), .150, 1.1, 12, False); bracer((cp0 + cd * .885, cd), .022, 'metal', .036, .014, 6)
for x, y in ((.50, -.52), (1.38, -.48), (-.88, -.90), (-.13, -.93)): grass(x, y, 4, .13)
for a in ((-1.05, -.55, .15, .07, .035, .3), (.02, -.86, .17, .06, .04, -.1), (1.28, .30, .10, .14, .05, 0), (-.72, .48, .10, .12, .05, 0), (.44, -.80, .08, .12, .035, 0)): detail(drift(*a, seed=int(a[0] * 10) + 30))
for x, y, a, L in ((-1.08, -.72, .4, .14), (-.18, -.78, 2.2, .12), (.05, -.62, 1.1, .11)): b = V((x, y, .012)); d = polar(a); detail(leaf([b - d * L * .5, b, b + d * L * .5], [.016, .010, .016], .8, UP, 0, 'bone', .5))
# ------------------------------------------------------------------ worn, whole
U.use('worn')
p = awn(.70, .55); arrow(p, (0, 0, 1), (.2, -.3, 0)); p = cap(.10, .60); arrow(p, polar(.6) + UP * .6, (0, 0, .2)); p = kroof(.35, .5); arrow(p, UP, (-.3, .2, 0))
for fn, pts in ((awn, ((.26, .35), (.34, .50), (.27, .62), (.38, .80))), (kroof, ((.62, .20), (.70, .42), (.62, .55), (.72, .75)))): q = [(fn(u, v) + UP * .022, UP) for u, v in pts]; rib(q, .022, 'ink')
U.use('base')
tidy(U)
def flat(fn, u, v, k): n = (fn(u + .03, v) - fn(u - .03, v)).cross(fn(u, v + .04) - fn(u, v - .04)).normalized(); n = n if n.z > 0 else -n; return frame(fn(u, v) + n * .02, UP - n * n.z + V((0, .001, 0)), n) @ Matrix.Diagonal((k, k, k, 1))
U.kit(beacons={'at': FC - UP * .02, 'k': 1.0}, embers=[{'at': V((-1.43, -.30, .55)), 'k': .8}, {'at': V((1.43, .10, .56)), 'k': .8}], spires={'at': CC + V((.02, 0, 1.36)), 'k': .56, 'r': .16}, crowns=[{'at': V((-1.475, .82, 1.36)), 'k': .50, 'r': .13}, {'at': V((-.525, .82, 1.36)), 'k': .50, 'r': .13}],
      ridges=[{'pts': [tuple(wp(t) + UP * h) for t, h in ((.18, .09), (.44, .13), (.68, .15))], 'k': .52}], horns=[{'at': (KX + s * .40, -.60, .52), 's': s, 'k': .62} for s in (-1, 1)], sign=[{'M': flat(awn, .5, .50, .62), 'on': [R1]}, {'M': flat(kroof, .5, .42, .46), 'on': [R3]}],
      arcs=[(wp(.05) + UP * .1, V((-1.0, .3, 1.35))), (wp(1.) + UP * .2, CC + UP * 1.45), (FC + UP * .5, wp(.2))], no_feet=[(1.38, -.88), (KX, -.95), (KX - .3, -.95)])
for g, os_ in F.groups.items():          # the kennel's sign is too fine for the light copy; the awning's keeps its six arms
    if g[0] == 'E' and g[-1] == '0':
        for o in os_:
            c = sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices)
            if abs(c.x - KX) < .30 and -.60 < c.y < -.12 and c.z < .80 or abs(c.x + 1.) < .4 and c.y > 0 and max((v.co - c).length for v in o.data.vertices) < .050: detail(o)
done(U, light=1660)
