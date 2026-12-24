"""Spiresinger, Ink Legend: a bell with a voice. A wide lily of long petals under a slim body, two great rings of braided hair, a thin halo, and a lyre as tall as she is, strung with light."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_elves_ink import *
HC = V((0, -.025, 1.80)); S0, F0 = V((.33, -.03, .87)), V((.33, -.03, 2.02))
SH, EL, HN = {s: V((s * .20, .0, 1.50)) for s in (-1, 1)}, {-1: V((-.255, 0, 1.215)), 1: V((.275, 0, 1.215))}, {-1: V((-.29, -.01, .95)), 1: V((.33, -.02, .95))}
HIP, KNEE, ANK = {s: V((s * .08, 0, 1.0)) for s in (-1, 1)}, {s: V((s * .085, -.01, .55)) for s in (-1, 1)}, {s: V((s * .09, .015, .10)) for s in (-1, 1)}
LP = {s: V((s * .098, .055, 1.800)) for s in (-1, 1)}
U = InkUnit('spiresinger', {'hips': (0, 0, 1.04), 'spine': (0, 0, 1.14), 'chest': (0, 0, 1.34), 'head': (0, 0, 1.61), 'staff': tuple(S0), 'gem': tuple(F0), 'tip': tuple(F0 + V((0, 0, .06))), 'chimes': tuple(F0 + V((0, 0, -.12))),
    **{k + sd: tuple(p[s]) for s, sd in ((-1, '_R'), (1, '_L')) for k, p in (('arm', SH), ('fore', EL), ('hand', HN), ('thigh', HIP), ('shin', KNEE), ('foot', ANK), ('loop', LP))},
    'skirt_R': (-.06, 0, 1.08), 'skirt_L': (.06, 0, 1.08), 'panel_F': (0, -.13, 1.09), 'panel_B': (0, .13, 1.09)})
elf_palette(U)

# ------------------------------------------------------------------ the bell: a pale skirt, and long petals of the team's cloth over it that flick out at their points
PROF = spline([.120, .150, .185, .245, .335, .455], 31)
def br(v): t = clamp(v) * 30; i = min(int(t), 29); return mix(PROF[i], PROF[i + 1], t - i)
def bellp(a, v, k=0.): r = br(v) + k; return V((S(a) * r, -C(a) * r * .92 + .05 * v * v, 1.12 - 1.075 * v))
def rw(c): t = sm(1.08, .72, c.z); s = clamp(c.x / .18, -1, 1); return {'hips': 1 - t, 'skirt_L': t * (1 + s) / 2, 'skirt_R': t * (1 - s) / 2}
U.use('base', 'hips')
def skirt(u, v): f = tri(u * 12); p = bellp(u * 2 * pi, v * (1 - .035 * (1 - f)), .045 * (f - .5) * v); return p
U.soft(sheet(skirt, 24, 5, .010, 'own', 'hide', 1.4, 60, True), rw)
U.soft(loop([skirt(i / 24, .985) for i in range(24)], .014, .009, 'metal', .6, True, lambda i, p: (p.x, p.y, 0)), rw)
def petal(a, L, w, pal, rib, k=.012, flick=.10):
    n = V((S(a), -C(a), .35)); P = [bellp(a, t * L, k + .012 * S(t * pi) + flick * max(0, t - .55) ** 1.6 * 3.6) + V((0, 0, .10 * max(0, t - .7))) for t in (0, .2, .42, .64, .84, 1)]
    o = keep(U.soft(leaf(P, [.030, w * .70, w, w * .92, w * .56, 0], .14, n, 9, pal, 1.2, 55, sway=.9), rw), 1.5)
    if rib: U.soft(leaf([p + n.normalized() * w * .13 for p in (bellp(a, t * L, k + .012 * S(t * pi)) for t in (.06, .30, .60, .84))], [.004, .011, .010, 0], .6, n, 7, rib, .4, 50), rw)
    return o
for i in range(6): petal(i * pi / 3 + (.0 if i else .0), .84, .152, 'team', 'metal', .030, .26)
for i in range(6): petal((i + .5) * pi / 3, .48, .100, 'team', None, .050, .20)
T(loft([kr((0, .0, z), rx, yf, yb, k, 16, 0, 2.2) for z, rx, yf, yb, k in ((1.075, .134, .118, .122, .0), (1.085, .152, .134, .138, .010), (1.150, .124, .108, .108, .018), (1.162, .108, .092, .095, .0))], smooth=30), 'metal', .8)
for s in (-1, 1): leaf([(0, -.142, 1.020), (s * .042, -.150, 1.085), (s * .030, -.135, 1.190)], [0, .020, 0], .5, (0, -1, 0), 6, 'own', .6, 40)      # a small lyre for a clasp
detail(leaf([(0, -.145, 1.15), (0, -.160, 1.115), (0, -.148, 1.075)], [0, .015, 0], .7, (0, -1, 0), 0, 'glow', .4))
def strip(P, w0, w1, y):
    P = spline(P, 41)
    def fn(u, v): a = u * 2 - 1; t = v * (1 - .26 * abs(a)); i = min(int(t * 40), 39); c = P[i].lerp(P[i + 1], t * 40 - i); return c + V((a * mix(w0, w1, t), y * (.03 * a * a + .015 * S(a * 4 + 3 * t) * t), 0))
    return fn
U.use('base', 'panel_F'); pfn = strip([(0, -.150, 1.10), (0, -.235, .88), (0, -.300, .62), (0, -.40, .34)], .040, .125, 1); pf = sheet(pfn, 6, 6, .010, 'own', 'hide', 1.2, 45); loop([pfn(i / 6, 1) + V((0, -.004, .012)) for i in range(7)], .011, .008, 'metal', .5, nrm=lambda i, p: (0, -1, .3))
U.use('base', 'panel_B'); sheet(strip([(0, .150, 1.10), (0, .235, .88), (0, .330, .58), (0, .52, .16)], .060, .185, -1), 6, 6, .010, 'team', 'lining', 1.4, 45)

for s, sd in ((-1, '_R'), (1, '_L')):
    th, shn = elf_leg(HIP[s], KNEE[s], ANK[s], s * .12); U.use('base', 'thigh' + sd); th(); U.use('base', 'shin' + sd); shn(); U.use('base', 'foot' + sd); shoe(ANK[s], s * .16, .80, .92, 'own')

# ------------------------------------------------------------------ a close bodice laced with metal, a yoke of leaves, a collar open like a flower
U.use('base', 'chest')
to = elf_torso([(1.09, .110, .094, .098, 0, 0), (1.17, .094, .082, .088, .004, 0), (1.25, .108, .098, .092, .010, 0), (1.34, .134, .134, .104, .012, 0), (1.40, .146, .140, .108, .010, 0), (1.47, .158, .110, .105, .008, 0), (1.525, .130, .080, .085, 0, .005), (1.56, .070, .058, .066, 0, .01), (1.60, .050, .048, .052, 0, 0)])
U.soft(to, lambda c: {'hips': 1 - sm(1.10, 1.18, c.z), 'spine': sm(1.10, 1.18, c.z) * (1 - sm(1.18, 1.34, c.z)), 'chest': sm(1.18, 1.34, c.z)})
T(loft([kr((0, y, z), r, r, r, 0, 10) for z, r, y in ((1.50, .060, -.004), (1.56, .046, .002), (1.60, .040, -.002), (1.68, .040, -.012), (1.72, .042, -.015))]), 'skin', .7)
leaf([(0, -.130, 1.155), (0, -.160, 1.33), (0, -.140, 1.46), (0, -.092, 1.545)], [.010, .040, .040, .006], .28, (0, -1, .1), 8, 'own', .8, 50)
for z, w in ((1.235, .030), (1.300, .040), (1.365, .044), (1.430, .040)): leaf([(-w, -.142 + .02 * (z > 1.4), z + .012), (0, -.180 + .012 * (z > 1.4), z - .010), (w, -.142 + .02 * (z > 1.4), z + .012)], [0, .0075, 0], .6, (0, -1, 0), 0, 'metal', .4)
for s in (-1, 1):
    for a, L, w, z in ((.50, .235, .070, 1.555), (1.25, .225, .072, 1.560), (2.15, .235, .078, 1.560)):       # the yoke, laid round the shoulders
        d = V((s * S(a), -C(a) * .85, -.58)); leafplate(V((s * S(a) * .050, -C(a) * .045 + .005, z)), d, L, w, V((s * S(a), -C(a), 1.5)), 'field', None, .46, .16, .16, 1., .55)
    leafplate((s * .058, .010, 1.550), (s * .92, .30, .80), .235, .058, (-s * .3, -.95, .45), 'cloth', 'metal', .50, -.10, .16, 1., .7)
detail(leaf([(0, -.110, 1.565), (0, -.132, 1.530), (0, -.128, 1.480)], [0, .018, 0], .7, (0, -1, .1), 0, 'glow', .5))

# ------------------------------------------------------------------ head: singing; hair wound to the nape and hung in two great rings; the halo
HM = at(HC); U.use('base', 'head')
with within(HM):
    on = elf_face(mouth=False); P = lambda x, z, l=0.: V((x, on(x, z) + .008 - l, z))
    leaf([P(0, -.076, .003), P(0, -.096, .005), P(0, -.118, .003)], [.005, .0165, .003], .5, (0, -1, 0), 6, 'skinD', .3, 40); leaf([P(0, -.081, .009), P(0, -.096, .011), P(0, -.111, .008)], [.003, .0105, .002], .5, (0, -1, 0), 6, 'ink', 0)
    for s in (-1, 1): elf_ear(s, .33, .70, .66, .62, .037, ring_='metal')
    elf_cap()
    for s in (-1, 1):
        lock([(s * .004, -.098, .090), (s * .066, -.080, .092), (s * .098, -.015, .050), (s * .092, .055, .000)], [.010, .030, .032, .014], (s, -.6, .4), spl=9)
        lock([(s * .020, -.060, .128), (s * .070, .010, .115), (s * .078, .090, .060), (s * .040, .135, .000)], [.012, .034, .036, .016], (s, -.1, .5), spl=8)
        lock([(s * .082, -.055, .030), (s * .100, -.052, -.050), (s * .086, -.070, -.125)], [.010, .014, 0], (s, -.7, 0), spl=7)
    T(ball(.062, (0, .150, .010), (1, .75, .85), 10, 6), 'hair', .8)
    hoop((0, .150, .010), (1, 0, 0), (0, .12, 1), .062, .054, .010, .012, 'metal', .5, 14)
    # the halo: a thin moon of metal, open below, leaning back
    keep(hoop((0, .125, .055), (1, 0, 0), (0, .30, 1), .235, .245, .024, .010, 'metal', .8, 24, -.75, pi + .75, True), 1.5)
    leaf([(0, .185, .262), (0, .203, .320), (0, .225, .390)], [0, .020, 0], .5, (0, -1, .3), 0, 'metal', .7)
    loop([V((S(a) * .101, -C(a) * .110 + .002, .066 - .016 * C(a) + .02 * abs(S(a)))) for a in [(-1.2 + 2.4 * i / 8) for i in range(9)]], .0065, .008, 'metal', .5, nrm=lambda i, p: (p.x, p.y, 0)); leaf([(0, -.116, .015), (0, -.124, .045), (0, -.116, .085)], [0, .014, 0], .6, (0, -1, .1), 0, 'glow', .5)
for s, sd in ((-1, '_R'), (1, '_L')):
    U.use('base', 'loop' + sd); c = LP[s] + V((s * .052, .060, -.215)); out = V((s, .10, 0)).normalized(); Y = V((s * -.24, .0, 1)).normalized(); X = V((-.10 * s, 1, 0)).normalized()
    keep(hoop(c, X, Y, .115, .205, .040, .030, 'hair', 1.2, 18), 1.5)
    for i in range(5): a = .35 + 2 * pi * i / 5; e = X * C(a) * .115 + Y * S(a) * .205; tn = (Y * C(a) * .205 - X * S(a) * .115).normalized(); detail(leaf([c + e - tn * .045 - e.normalized() * .030 + out * .020, c + e + out * .033, c + e + tn * .045 + e.normalized() * .030 + out * .020], [0, .008, 0], .6, out, 0, 'cloth', 0))
    b = c - Y * .205; limb(b + X * .030, b - X * .030, [(0, .026), (.15, .050), (.85, .050), (1, .026)], 'metal', 8, .6, 0, (s, 0, 0), 30); leaf([b - Y * .035, b - Y * .075, b - Y * .165], [.008, .022, 0], .7, (s, -.4, 0), 0, 'metal', .7)

# ------------------------------------------------------------------ arms: tight sleeves, caps of two leaves, trumpets with a violet throat
for s, sd in ((-1, '_R'), (1, '_L')):
    sh, el, hn = SH[s], EL[s], HN[s]; dn = (hn - el).normalized()
    U.use('base', 'arm' + sd); limb(sh + V((0, 0, .02)), el, [(-.05, .040), (.08, .060), (.40, .050), (.80, .044), (1.05, .044), (1.12, .03)], 'cloth', 10, .9)
    for y, dz, L, w in ((-.030, -1.1, .24, .062), (.035, -.75, .27, .074)): leafplate(sh + V((-s * .010, y, .050)), (s, y * 4, dz), L, w, (s * .9, y * 6, .8), 'own', 'metal', .42, .15, .24, 1., .55)
    U.use('base', 'fore' + sd); limb(el - dn * .02, hn, [(0, .046), (.3, .043), (.7, .035), (1.02, .031)], 'cloth', 10, .8)
    bell_sleeve(el, dn, .050, .165, .040, .275, .045, .20, zig=.020, nu=16, nv=4, flat_=.86, tw=.014)
    limb(el + dn * .010, el + dn * .060, [(0, .044), (.0, .056), (.5, .060), (1, .054), (1, .044)], 'metal', 10, .7, .3)
    U.use('base', 'hand' + sd)
    if s > 0: fist(grip_frame(S0, (0, -.50, .86), el), s, 'skin', .84, .024); limb(hn + V((0, 0, .03)), S0 + V((0, .01, .03)), [(0, .025), (1, .026)], 'skin', 8, .6)
    else: elf_hand(at(hn), s, spread=.24, curl=.45)

# ------------------------------------------------------------------ the lyre staff; it stands across, so that both sides see it
CY = -.90; ax = V((C(CY), S(CY), 0)); nx = V((S(CY), -C(CY), 0)); B = F0 - V((0, 0, .60)); q = lambda x, z, y=0.: B + ax * x + nx * y + V((0, 0, z))
U.use('base', 'staff'); T(loft([kr(S0 + V((0, 0, z)), r, r, r, 0, 8) for z, r in ((-.80, .013), (-.60, .0175), (0, .0185), (.40, .0175), (.56, .022), (.60, .015))], smooth=50), 'clothD', 1.)
leaf([S0 + V((0, 0, -.70)), S0 + V((0, 0, -.77)), S0 + V((0, 0, -.86))], [.018, .030, 0], .8, nx, 0, 'metal', .7)
for z in (-.13, .13): T(loft([kr(S0 + V((0, 0, z + d)), r, r, r, 0, 8) for d, r in ((-.022, .018), (-.012, .028), (.012, .028), (.022, .018))], smooth=30), 'metal', .5)
for s in (-1, 1):
    keep(leaf([q(-s * .012, -.055), q(s * .115, .000), q(s * .205, .140), q(s * .190, .330), q(s * .130, .500), q(s * .150, .700), q(s * .275, .900)], [.030, .046, .050, .040, .030, .028, 0], .34, nx, 18, 'metal', 1.3, 50), 2.2)
    leaf([q(s * .175, .235), q(s * .265, .275), q(s * .345, .400)], [.020, .028, 0], .35, nx, 6, 'metal', .8, 40)
    leaf([q(s * .012, -.30), q(s * .062, -.20), q(s * .040, -.03)], [0, .028, .010], .5, nx, 7, 'own', .7, 50)
leaf([q(-.200, .500), q(-.08, .478), q(0, .455), q(.08, .478), q(.200, .500)], [0, .020, .026, .020, 0], .7, nx, 0, 'own', .8)
leaf([q(0, -.07), q(0, .02), q(0, .09)], [.036, .044, 0], .7, nx, 0, 'metal', .8)
for x in (-.084, -.028, .028, .084): T(tube([q(x * .55, .035 + .3 * abs(x)), q(x, .475)], [.0072, .0072], 5, 2, smooth=60), 'glow', .45)
U.use('base', 'gem')        # a prism floating in its mouth; the turning crystal of any element
g = lambda x, z, y=0.: F0 + ax * x + nx * y + V((0, 0, z)); T(loft([[g(0, -.085)] * 6, [F0 + V((C(a) * .046, S(a) * .046, .015)) for a in [i * pi / 3 for i in range(6)]], [g(0, .185) + V((C(a), S(a), 0)) * 1e-5 for a in [i * pi / 3 for i in range(6)]]], (False, False), 0), 'glow', .8)
for i in range(3): a = i * 2 * pi / 3; d = V((C(a), S(a), 0)); leaf([F0 + d * .028 - UP * .085, F0 + d * .076 + UP * .005, F0 + d * .050 + UP * .120], [.006, .024, 0], .5, d.cross(UP), 6, 'el', .6, 60)
U.use('base', 'staff')
for s in (-1, 1):
    for x, L in ((.235, .13), (.300, .18)): z0 = .275 + (x - .235) * 1.0; leaf([q(s * x, z0), q(s * x, z0 - L * .45), q(s * x, z0 - L)], [.006, .017, 0], .7, nx, 0, 'metal', .6)

# ------------------------------------------------------------------ the rings of sound (the clips show them)
def sound(c, X, Y, r, w, n):
    X, Y = V(X), V(Y); N = X.cross(Y); hoop(c, X, Y, r, r, w, w * .8, 'glow', .6, 18)
    for i in range(n): a = 2 * pi * i / n; e = X * C(a) + Y * S(a); leaf([c + e * (r - .05), c + e * r, c + e * (r + .13)], [0, .030, 0], .5, N, 0, 'el', .6)
U.use('base', 'note'); c = V(U.H['note']); sound(c, (1, 0, 0), (0, 0, 1), .20, .020, 6); hoop(c + V((0, .08, 0)), (1, 0, 0), (0, 0, 1), .12, .12, .014, .012, 'glow', .5, 14)
for k, r in ((1, .62), (2, .52), (3, .42)): U.use('base', 'ring%d' % k); sound(V(U.H['ring%d' % k]), (1, 0, 0), (0, 1, 0), r, .020, 5)

# her own element: the lyre is a dawn
U.use('E_Light_0', 'staff'); sun(q(0, .66), 7, .235, .20, .034, nx, a0=-1.2, a1=1.2, alt=.62)
U.use('E_Light_1', 'staff'); sun(q(0, .60, -.03), 11, .300, .30, .040, nx, a0=-1.75, a1=1.75, alt=.60)
for lv, off in ((1, 0.), (2, .5)):
    U.use('E_Light_%d' % lv, 'hips')
    for i in range(6): a = (i + off) * pi / 3; p = bellp(a, .84 if lv == 1 else .60, .10 if lv == 1 else .05); U.soft(wedge(p + UP * .10, V((S(a), -C(a), -.55)), .26, .036, V((S(a), -C(a), 1.2))), rw)

# ------------------------------------------------------------------ worn
U.use('W_0', 'chest'); leaf([(-.055, -.150, 1.24), (-.030, -.166, 1.30), (-.050, -.168, 1.34), (-.015, -.176, 1.41)], [.010, .008, .007, 0], .5, (0, -1, 0), 0, 'ink', 0)
U.use('W_0', 'staff'); leaf([q(.225, .10, .028), q(.180, .16, .028), q(.215, .20, .028), q(.165, .27, .028)], [.010, .009, .008, 0], .6, nx, 0, 'ink', 0); leaf([S0 + V((-.022, -.022, .22)), S0 + V((.022, -.022, .27)), S0 + V((-.022, -.022, .32)), S0 + V((.022, -.022, .37))], [.012] * 4, .4, (0, -1, 0), 0, 'bone', .5)
U.use('W_0', 'arm_R'); a, b = SH[-1], EL[-1]
for t in (.62, .74): limb(a.lerp(b, t), a.lerp(b, t + .12), [(0, .048), (.5, .054), (1, .048)], 'bone', 8, .5, up=(t, -1, .2))

U.kit(crest={'at': HC + V((0, .012, .012)), 'k': .84}, shoulders=[{'at': SH[s] + V((s * .05, .02, .070)), 's': s, 'bone': b, 'k': .82, 'first': s < 0} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      weapon={'at': S0 + V((0, 0, .13)), 'k': (2.0, 2.0, .42), 'rot': (0, 0, CY), 'bone': 'staff', 'blade': False}, sign={'at': (0, -.30, .60), 'k': .40, 'bone': 'panel_F', 'on': [pf]}, back={'at': (0, .13, 1.47), 'k': .90}, feet={'k': 1.12})
A = U.old; U.finish(actions=[(n, tuck(A['act_' + n], 'note', (-.33, .03, -.92), 9 if n == 'attack' else 1e9), n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die')])
