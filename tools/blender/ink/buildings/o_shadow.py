"""Headhunter Camp, Ink Legend: a hooded thing with a horned skull for a face looms over the camp: a cloak of hides as tall as a tower, the way in under its chin, a quiver
at its side. Behind it a bone bow as big as a house, drawn on a lookout; along the front the yard where the hunters stand, a low sharp lodge with its trophies on poles, a target, and their fire."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_orcs import *
U = begin('o_shadow'); U.door = V((-.74, -.70, 0)); U.guard = .80
# ------------------------------------------------------------------ the hooded one: pleats that fall from the shoulders, a peak that leans over
CY = -.46; CXY = lambda z: V((-1.49 + .02 * z, CY + .02 * z, 0))
SEC = [(.05, .47, .47), (.22, .455, .455), (.50, .41, .425), (.80, .38, .40), (1.00, .36, .39), (1.12, .29, .31), (1.24, .31, .32), (1.44, .30, .32), (1.60, .22, .25)]
N = 16
def cloak(z, rx, ry, i, k=1.):
    a = 2 * pi * i / N - pi / 2; f = (1.07 if i % 2 else .90) if z < 1.05 else (1.03 if i % 2 else .97); c = CXY(z); return V((c.x + rx * f * k * C(a), c.y + ry * f * k * S(a), z))
rg = random.Random(6); hem = [(.05 if i % 2 else .20) + rg.uniform(-.03, .05) for i in range(N)]
T(loft([[cloak(z, rx, ry, i, .90) for i in range(N)] for z, rx, ry in ((0, .47, .47), (.5, .41, .42), (.9, .36, .39))], (False, True), 0), 'leather', .8)
rs = [[(lambda p: V((p.x, p.y, hem[i])))(cloak(.05, .47, .47, i, 1 - .12 * hem[i])) for i in range(N)]] + [[cloak(z, rx, ry, i) for i in range(N)] for z, rx, ry in SEC[1:]]
PK = [(1.74, .15, .17, .02, .02), (1.86, .085, .10, .05, .07), (1.95, .035, .04, .10, .16), (1.95, .0004, .0004, .14, .27)]
rs += [[CXY(z) + V((x + rx * C(2 * pi * i / N - pi / 2), y + ry * S(2 * pi * i / N - pi / 2), z)) for i in range(N)] for z, rx, ry, x, y in PK]
hood = keep(T(loft(rs, (False, True), 22), 'field', 1.6), 2.2); fr = ray([hood]); SRF = lambda x, z, l=0.: fr(V((x, 0, z))) + V((0, -l, 0))
# the mouth of the hood: black, with a thick fold round it; the slit of the cloak under it, the way in
hx, hz = CXY(1.25).x, 1.27
RM = [(0, .27), (.15, .22), (.225, .08), (.215, -.08), (.13, -.21), (0, -.25), (-.13, -.21), (-.215, -.08), (-.225, .08), (-.15, .22)]
raw([SRF(hx + x, hz + z, .012) for x, z in RM], [tuple(range(10))], 'ink', 0., 0., V((0, -1, 0)))
rr = []
for i, (x, z) in enumerate(RM): o_ = V((x, 0, z)).normalized(); p = SRF(hx + x, hz + z); k = 1.35 if z > .2 else 1.; rr.append([p - o_ * .012 + V((0, .0, 0)), p + V((0, -.075 * k, 0)), p + o_ * .055 * k + V((0, -.045, 0)), p + o_ * .075 * k + V((0, .02, 0))])
keep(T(loft(rr, closed=True, smooth=25), 'field', 1.1), 2)
sx = -1.485; SL = [(-.155, 0), (.155, 0), (.125, .30), (.055, .62), (0, .80), (-.055, .62), (-.125, .30)]
raw([V((sx + x, min(SRF(sx + x, max(z, .08)).y, CY - .40) - .035, z)) for x, z in SL], [tuple(range(7))], 'ink', 0., 0., V((0, -1, 0)))
for s in (-1, 1):
    P = [V((sx + s * x, min(SRF(sx + s * x, max(z, .08)).y, CY - .40) - .04 - (.03 if z < .4 else 0), z)) for x, z in ((.20, .0), (.17, .30), (.09, .62), (-.02, .88))]; keep(leaf(P, [.050, .052, .042, 0], .7, (s * .3, -1, .1), 7, 'field', .9), 2)
    raw([V((sx + s * a, CY - .57, .44 + b)) for a, b in ((.02, 0), (.085, .045), (.05, -.012))], [(0, 1, 2)], 'glow', 0., [.3, 1, .3], V((0, -1, 0)))
SK = beast_skull(place((hx, CY - .335, 1.33), 1., (.62, 0, 0)), .62, .255, [(.10, .05, .03), (.30, .16, .07), (.44, .27, .20), (.43, .33, .40), (.35, .36, .58)], .062, 1., tk=0)
for s in (-1, 1):      # silver caps on its horns, teeth and feathers strung over its breast
    q = SK @ V((s * (.143 + .29 * 1.06), .12, .20)); 
    for j in range(3): x = s * (.10 + .10 * j); z = 1.00 - .035 * j; p = SRF(hx + x, z, .02); keep(leaf([p, p + V((s * .01, -.02, -.08)), p + V((s * .02, -.005, -.19 + .03 * j))], [.026, .030, 0], .5, (s * .3, -1, 0), 0, 'bone', .7), 2)
P = [SRF(hx + x, 1.02 - .16 * (1 - (abs(x) / .33) ** 2) * .4, .022) for x in (-.33, -.2, -.07, .07, .2, .33)]; T(tube(P, [.016] * 6, 5, 9), 'leather', .6)
# pen strokes in the pleats
for i, z0, z1 in ((13, .60, .30), (15, .72, .40), (1, .70, .42), (3, .62, .28), (5, .66, .36), (7, .60, .34), (9, .7, .4), (11, .62, .3)):
    def cp(z, i=i):
        for a, b in zip(SEC, SEC[1:]):
            if z <= b[0]: t = (z - a[0]) / (b[0] - a[0]); return cloak(z, mix(a[1], b[1], t), mix(a[2], b[2], t), i)
    n = V((C(2 * pi * i / N - pi / 2), S(2 * pi * i / N - pi / 2), .2)); detail(rib([(cp(z) * 1 + n * .010, n) for z in (z0, (z0 + z1) / 2, z1)], .009, 'ink'))
# the quiver at its side
qb, qt = V((-1.10, CY + .20, .60)), V((-.98, CY + .28, 1.24)); d = (qt - qb).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X)
keep(T(loft([ring(qb, .08, None, 7, 2, X, Y), ring(qb + d * .30, .115, None, 7, 2, X, Y), ring(qt, .13, None, 7, 2, X, Y), ring(qt - d * .02, .10, None, 7, 2, X, Y), ring(qt - d * .10, .09, None, 7, 2, X, Y)], (True, True), 25), 'hide', 1.1, back=('ink', lambda p: (p.center - qt).dot(d) > -.12 and p.normal.dot(d) > .7)), 2); hoop(qt - d * .10, X * .13, Y * .13, .030, .012, 8, 'metal', .7); hoop(qb + d * .12, X * .098, Y * .098, .022, .012, 8, 'metal', .6)
for a, L in ((.5, .44), (2.6, .52), (4.6, .40)):
    b = qt + X * C(a) * .06 + Y * S(a) * .06 - d * .1; e = b + (d + (X * C(a) + Y * S(a)) * .16) * L; T(tube([b, e], [.014, .014], 4, 2, smooth=0), 'wood', .5)
    for k in (0, 1): n = Matrix.Rotation(k * pi / 2 + a, 3, d) @ X; keep(leaf([e - d * .20, e - d * .15, e + d * .02, e - d * .01], [.004, .050, .044, .0], .14, n, 0, 'fur' if a != 2.6 else 'mark', .6), 2)
# ------------------------------------------------------------------ the lookout and the bow
TC = V((.50, .46, 0)); ZP = .76
for sx_ in (-1, 1):
    for sy in (-1, 1): stake(TC + V((sx_ * .37, sy * .37, 0)), TC + V((sx_ * .25, sy * .25, ZP + .20)), .048, 'wood', 'hide', .9)
for s in (-1, 1): log(TC + V((-.36, s * .35, .18)), TC + V((.30, s * .30, .56)), .024); log(TC + V((s * .35, .36, .18)), TC + V((s * .30, -.30, .56)), .024)
keep(T(loft([[TC + V((x, y, z)) for x, y in ((-.40, -.36), (-.05, -.42), (.38, -.38), (.42, .0), (.38, .38), (-.36, .40), (-.42, .05))] for z in (ZP - .03, ZP + .03)], (True, True), 0), 'wood', 1.1, back=('hide', lambda p: p.normal.z > .8)), 2)
for x in (-.22, -.02, .18): detail(rib([(TC + V((x, y, ZP + .036)), UP) for y in (-.34, 0, .34)], .009, 'ink', ends=(.6, .6)))
def skirt(a0, a1, seed, L=.30):
    r_ = random.Random(seed); nn = 5
    def fn(u, v): a = mix(a0, a1, u); q = squarish(a, 5) * .415; j = (int(round(u * nn)) % 2) * .4 * r_.uniform(.8, 1.1) if v > .9 else 0; w = V((C(a), S(a), 0)); return TC + w * (q + .05 * v) + UP * (ZP + .035 - L * v * (1 - j))
    o = keep(sheet(fn, nn, 2, .018, 'field', 'ink', 1.2, 20, ref=TC + UP * ZP), 9); o['freev'] = [0.] * len(o.data.vertices)
skirt(-pi * .98, -pi * .02, 3); skirt(pi * .06, pi * .94, 5); ladder(TC + V((-.52, -.02, 0)), TC + V((-.43, .0, ZP + .06)), .14, 5, (0, 1, 0))
AIM = V((.80, -.10, .60)).normalized(); PP = V((-AIM.z, 0, AIM.x)).normalized(); BN = AIM.cross(PP); BC = TC + V((-.04, -.02, 1.36))
stake(TC + V((-.02, .03, ZP)), BC + V((0, .03, .02)), .055, 'wood', 'wood', .9); binding(BC - UP * .05, UP, .062, 3, 'leather', .018)
for s in (-1, 1):      # the two limbs: bone, spurred like a rib cage
    P = [BC + AIM * .16 + PP * s * .02, BC + AIM * .20 + PP * s * .20, BC + AIM * .08 + PP * s * .44, BC - AIM * .16 + PP * s * .68, BC - AIM * .10 + PP * s * .80]; keep(T(tube(P, [.058, .056, .044, .030, 0], 6, 11, up=BN, smooth=26), 'bone', 1.2), 2.5)
    for t, L in ((.30, .17), (.52, .20), (.74, .15)): q = P[int(t * 4)].lerp(P[int(t * 4) + 1], t * 4 - int(t * 4)); keep(claw(q, AIM * .9 + PP * s * .55, L, .030, BN, PP * s, 'bone', .3, .7), 2)
    q = P[1].lerp(P[0], .4); binding(q, PP, .060, 2, 'leather', .020); hoop(P[3], AIM * .036, BN * .036, .022, .012, 6, 'metal', .5)
    T(tube([P[3], BC - AIM * .40], [.010, .010], 4, 2, smooth=0), 'bone', .5)
T(tube([BC - AIM * .42, BC + AIM * .50], [.020, .020], 5, 2, smooth=0), 'wood', .8); e = BC + AIM * .48
keep(leaf([e, e + AIM * .08, e + AIM * .30], [.022, .070, 0], .4, (0, -1, .3), 0, 'steel', .9), 3); rib([(e + AIM * t - BN * 0 + V((0, -.032, .01)), V((0, -1, .3))) for t in (.05, .14, .24)], .012, 'glow', .2)
for s in (-1, 1): claw(e + AIM * .05, AIM * -.6 + PP * s, .11, .022, (0, -1, .3), AIM * -1, 'steel', .4, .6)
for k in (0, 1): n = BN if k else PP; keep(leaf([BC - AIM * .22, BC - AIM * .28, BC - AIM * .44, BC - AIM * .40], [.004, .060, .050, 0], .14, n, 0, 'fur', .6), 2)
# ------------------------------------------------------------------ the lodge: low, sharp, its hides over crossed poles; trophies on the poles
B = Hide([(-.40, -.50), (.34, -.50), (1.08, -.52)], [.41, .42, .40], [.70, .61, .66], 2, .85, .10); B.body('hide', 1.); B.skin(0, 1, -.92, .92, .16, 'leather', nu=4, seed=21, o=-.004, ink=.7); B.skin(0, 1, -.80, .80, .18, nu=4, seed=9, over=(.03, .05)); B.end(0, off=.03); B.end(1., off=.03)
for u in (.04, .5, .96):
    p = B.pt(u, 0); d = B.d(u); s_ = V((d.y, -d.x, 0))
    for sg in (-1, 1): a = B.pt(u, sg * .96, .02); a.z = 0; keep(stake(a, p + UP * .22 - s_ * sg * .13 + d * .02 * sg, .030, 'wood', 'hide', .8), 1.5)
    binding(p + UP * .05, d, .042, 2, 'hide', .016)
B.slash(.27, .22, .60, .062, .024); B.slash(.73, -.60, -.22, .062, .024); B.seam(.88, .25, .94, .62); B.strokes([(.12, .2, .5), (.42, .45, .7), (.60, .2, .4), (.2, -.3, -.6), (.42, -.3, -.55)]); B.snow(.08, .40, 3, .12, .30, 1, 3); B.snow(.60, .92, 3, .12, .30, 1, 6); B.snow(.1, .9, 4, .10, .3, -1, 8)
den(frame((.00, -.90, 0), (0, .25, 1), (0, -1, 0)), .13, .34, r=.030)
for x, y, h, k, yw in ((-.72, -.12, 1.10, 1.9, -.2), (.34, -.93, .72, 1.6, .15), (1.08, -.90, .80, 1.7, -.2), (1.10, -.08, 1.04, 1.9, .3)):
    q = V((x, y, h)); stake((x, y, 0), q + UP * .10, .024, 'wood', 'hide', .8); skull(place(q + UP * .06, 1., (.05, 0, yw)), k)
    for s in (-1, 1): keep(leaf([q + V((s * .02, -.02, -.06)), q + V((s * .07, -.03, -.14)), q + V((s * .08, -.02, -.28))], [.014, .036, 0], .2, (s * .2, -1, 0), 0, 'fur' if s > 0 else 'mark', .5), 2)
    binding(q - UP * .07, UP, .026, 2, 'leather', .014)
# ------------------------------------------------------------------ the fire and the target
FB = V((1.50, -.56, .36)); bowl(FB, .22, .20, 'iron'); 
for i in range(3): a = 2 * pi * i / 3 + .5; d = V((C(a), S(a), 0)); tusk(FB + d * .30 - UP * .36, [d * .06 + UP * .20, d * .0 + UP * .42, d * -.12 + UP * .60], .052, 'bone', 6, .9, band=(.30, 'metal'))
for i in range(6): a = 2 * pi * i / 6; pebble = rock([(0, .06, 1.50 + .26 * C(a), -.56 + .26 * S(a)), (.07, .045, 1.50 + .26 * C(a), -.56 + .26 * S(a))], 5, i, 'stone', .7); detail(pebble)
M = frame((1.74, -.14, .40), (.0, .16, 1), (-.25, -1, 0)); 
for r, y0, pal in ((.27, .0, 'hide'), (.20, -.052, 'mark'), (.13, -.058, 'field'), (.055, -.064, 'ink')):
    if r == .27: keep(T(loft([[M @ V((r * C(2 * pi * i / 12), y, r * S(2 * pi * i / 12))) for i in range(12)] for y in (.03, -.045)], (True, True), 30), pal, 1.1), 2)
    else: raw([M @ V((r * C(2 * pi * i / 12), y0, r * S(2 * pi * i / 12))) for i in range(12)], [tuple(range(12))], pal, 0., 0., M.to_3x3() @ V((0, -1, 0)))
for s in (-1, 1): stake(M @ V((s * .16, .02, -.40)), M @ V((s * .07, .03, .36)), .024, 'wood', 'hide', .7)
for x, z in ((.03, .05), (-.09, .02), (.08, -.12)): arrow(M @ V((x, -.05, z)), M.to_3x3() @ V((0, -1, 0)), (.05, 0, .25))
stakes((1.93, -.22), (1.93, -.72), 3, .32, (.03, 0), 6, .045)
for x, y, rx, ry, h, a, sd in ((-1.45, -.06, .34, .05, .10, 0, 1), (-.46, -.08, .20, .06, .08, 0, 2), (-.32, -.93, .14, .05, .06, 0, 3), (.5, -.93, .24, .05, .06, 0, 4), (.5, .93, .26, .05, .06, 0, 5)): mound(x, y, rx, ry, h, a, 8, sd)
for x, y, rx, ry, h, sd in ((-.94, -.24, .08, .06, .05, 1), (.75, -.93, .12, .05, .04, 2), (1.35, -.92, .1, .05, .03, 3), (.18, .20, .08, .10, .05, 4), (-1.12, -.93, .08, .05, .04, 5), (.86, .84, .10, .08, .05, 6)): drift(x, y, rx, ry, h, 0, 8, sd)
bones(-.92, -.40, 1., .4); bones(.80, .16, 1., 1.2); pebbles(((-.52, -.94, .025), (1.7, -.95, .025), (.5, .45, .05), (.62, .36, .035)))
# ------------------------------------------------------------------ worn
U.use('worn'); B.patch(.60, .70, .25, .5, 'ink'); B.patch(.08, .16, .34, .6, 'hide'); B.patch(.2, .32, -.6, -.3, 'ink'); arrow(B.on(.30, .5), B.nrm(.30, .5), (.1, -.1, .4))
for z, x in ((.62, .22), (.45, -.28)): arrow(SRF(-1.48 + x, z), (x * 2, -1, .1), (0, -.1, .4))
P = [SK @ V(q) for q in ((.03, -.02, .150), (.06, -.12, .152), (.02, -.20, .135), (.05, -.30, .110))]; rib([(p, SK.to_3x3() @ UP) for p in P], .018, 'ink', ends=(.1, .1))
U.use('base')
# ------------------------------------------------------------------ the seven kits
SP, SN = B.on(.75, .45, .02), B.nrm(.75, .45)
U.kit(beacons={'at': FB + UP * .14, 'k': 1.05}, embers=[{'at': (.24, .20, ZP + .06), 'k': .9}], spires={'at': (-1.47, CY + .10, 1.20), 'r': .34, 'k': .78}, crowns=[{'at': (.5, .46, .80), 'r': .34, 'k': .7}],
      ridges=[{'pts': [B.pt(u, 0) for u in (.15, .5, .85)], 'k': .55}], horns=[{'at': (sx + s * .24, CY - .47, .44), 's': s, 'k': .9} for s in (-1, 1)], sign={'M': frame(SP, UP - SN * SN.z, SN) @ Matrix.Diagonal((.70, .6, .70, 1))},
      arcs=[((-1.47, CY + .10, 1.9), BC + AIM * .7), (BC + AIM * .7, FB + UP * .6)], no_feet=[(-1.48, -.9), (0, -.95)])
settle(U); U.finish(light=1900)
