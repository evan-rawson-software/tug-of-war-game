"""The Golden Egg after it has hatched, Ink Legend: the bud is a flower. Its scales stand open round the fire that burns in it, and the great Dragon is at home: his neck rises out of the flames, his head lies on the golden rim with eyes half shut, his claws beside it.
The top of the shell lies in the hoard before the mother's skull; the sash still holds, torn (Unique, built as Gold; the same place as q_egg.py)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from q_egg_parts import *
U = InkBuilding('q_egg_open', shape=['#', '#'], tier=2, element='Fire', ground='stone'); setup(U)
U.door = V((-.32, -.80, 0)); U.guard = 0; U.door_r = .10
m, drop = hoard_(5, spots=COINS[3:5] + [COINS[i] for i in (8, 11)], avoid=((.20, -.62), (.31, -.72), (.36, -.38)))
RIM = lambda a: max(rad(9), SASH(a) + SW * .85)          # how far up the shell still stands
body = T(loft([[E(2 * pi * i / 18, mix(-1.35, RIM(2 * pi * i / 18), j / 7), -.012) for i in range(18)] for j in range(8)] + [[AXIS(.90) + (E(2 * pi * i / 18, RIM(2 * pi * i / 18), -.012) - AXIS(.9)) * k + UP * dz for i in range(18)] for k, dz in ((.86, .0), (.80, -.16), (.05, -.20))], (True, True), 50), 'ink', 0)
FL = AXIS(1.02); raw([FL + V((S(2 * pi * i / 12) * .40, -C(2 * pi * i / 12) * .46, -.02)) for i in range(12)] + [FL], [(i, (i + 1) % 12, 12) for i in range(12)], 'el', 0., [.3] * 12 + [1.4], UP)
# ------------------------------------------------------------------ the scales: closed below, thrown open above
SC = []
for i, (f, n, h) in enumerate(ROWS[:5]):
    for j in range(n):
        a = 2 * pi * (j + .5 * h) / n + .10; a = (a + pi) % (2 * pi) - pi; f0 = rad(f); f1 = rad(f + LEN); w = pi * rr(rad(f + 9)) / n * 1.12
        if sash_covers(a, f0, f1): continue
        if i < 2: SC += keep(scale(a, f0, f1, w, 'metal', .055 if abs(f1 - rad(2) - SASH(a)) < SW * 1.05 else .125), 1.4); continue
        front = C(a) > .55; o = V((S(a) * .9, -C(a) * .9, 0)); b = E(a, max(min(f0, rad(8)), RIM(a) - rad(17)), -.01)
        L = (.46, .62, .50)[i - 2] * (1 + .10 * S(j * 2.1)) * (.62 if front else 1.) * mix(1, .92, clamp((RIM(a) - rad(9)) / rad(22))); out = (.20, .11, .0)[i - 2]; w *= (1.05, 1.1, .9)[i - 2]
        if i == 4 and (front or j % 2): continue
        P = [b, b + UP * L * .34 + o * out * .25, b + UP * L * .72 + o * out * .75, b + UP * L + o * (out + .05)]; n_ = (o + UP * -.35).normalized(); W = [w * .85, w, w * .78, 0]
        lost = (i, j) in ((3, 2), (3, 5), (2, 6)); U.use('whole' if lost else 'base'); n1 = len(F.new); keep(leaf(P, W, .24, n_, 0, 'metal', 1.3, 0), 2.2)
        q = [p + n_ * (.018 + .08 * w) for p in P]
        if i == 3: keep(leaf([q[0], q[1], q[2], q[2].lerp(q[3], .5)], [w * .6, w * .74, w * .54, 0], .22, n_, 0, 'field', .7, 0), 2)
        q = [p - n_ * (.018 + .07 * w) for p in P]; keep(leaf([q[1], q[2], q[2].lerp(q[3], .55)], [w * .66, w * .5, 0], .15, n_, 0, 'dark' if i < 4 else 'glow', 0, 0), 1.5)       # the inside of the shell, scorched
        if lost: U.use('worn'); leaf([P[0], P[1], P[1].lerp(P[2], .5), P[2] - o.cross(UP) * w * .6], [W[0], W[1], w * .6, 0], .24, n_, 0, 'metal', 1.2, 0)
        SC += F.new[n1:]; U.use('base')
warp(body, lambda v: v if v.z > 1.55 else AXIS(v.z).lerp(v, .95)); under_sash(SC, .062); fn, SB = band(-1, 1, a0=rad(-26), a1=rad(292), n=24); keep(SB[0], 14)
for a, d_, L, sw in ((-26, -1, .46, .0), (-68, 1, .42, .0)):         # its torn ends hang down over the ribs
    q0, q1 = [E(rad(a), SASH(rad(a)) + SW * b, .10) for b in (1, -1)]; o = V((S(rad(a)), -C(rad(a)), 0)); x = V((C(rad(a)), S(rad(a)), 0)) * d_
    def tail(u, v, q0=q0, q1=q1, o=o, x=x, L=L, sw=sw, d_=d_): t = v * (.80 + .20 * abs(S(u * 2.5 * pi))); b = q0.lerp(q1, u); w = b.lerp(q1 + x * .24 * (1 - u) * 1.0 + UP * .05 * (1 - u), sm(0, .55, t)); w += UP * -L * sm(.15, 1, t) + o * (.10 * S(t * 2.6) + .025 * S(u * 7 + t * 3)) + WIND * sw * t; w.z = max(w.z, .05 + .04 * u); return w
    keep(sheet(tail, 6, 6, .013, 'field', 'ink', 1.3, 40, ref=AXIS(.8)), 4)
TP = bones(-.2); MS = mother(place((-.11, -.56, .16), .90, (.12, 0, .03))); [detail(o) for o in MS if o.dimensions.length < .16]
sword((-.40, -.46, .08), (-.12, -.05, 1), .60, nrm=(.3, -1, .2))
# ------------------------------------------------------------------ the Dragon
HIDE, DARK, BEL = 'own', 'ownD', 'hide'; HK = .92
HD = Matrix.Translation((-.05, -.05, 1.70)) @ Matrix.Rotation(.16, 4, 'Z') @ Matrix.Rotation(.24, 4, 'X') @ Matrix.Rotation(-.14, 4, 'Y') @ Matrix.Diagonal((HK, HK, HK, 1)); H0_ = Matrix.Diagonal((1.12, 1.12, 1.12, 1)); hp = lambda x, y, z: HD @ H0_ @ V((x, y, z)); hn = lambda *n: (HD.to_3x3() @ V(n)).normalized()
n0 = len(F.new)
with D.At(HD):
    dragon_head(H0_, .10, HIDE, DARK, BEL, scarred=False, beard=False)
    P_ = lambda x, y, z: H0_ @ V((x, y, z))
    for s in (-1, 1):
        N_ = (s * .6, -.55, .7); keep(leaf([P_(s * .066, -.300, .088), P_(s * .140, -.185, .140), P_(s * .205, -.040, .172)], [.004, .046, .004], .35, N_, 0, 'ink', .6, 0), 3)            # his eye, half shut, turned up to whoever looks down on him
        keep(leaf([P_(s * .086, -.285, .108), P_(s * .150, -.180, .158), P_(s * .192, -.075, .180)], [.002, .026, .002], .5, N_, 0, 'glow', 0), 3)
        keep(leaf([P_(s * .040, -.300, .090), P_(s * .092, -.195, .160), P_(s * .145, -.050, .200), P_(s * .195, .09, .220)], [.016, .030, .030, 0], .6, (s * .4, -.4, .9), 0, 'metal', .9), 2)        # gold over it
    keep(leaf([P_(0, -.24, .100), P_(0, -.14, .150), P_(0, .03, .172)], [.040, .058, 0], .30, (0, -.2, 1), 0, 'metal', .8, 0), 2)
for o in F.new[n0:]: keep(o, 1.6) if sum(len(p.vertices) - 2 for p in o.data.polygons) > 30 or o.dimensions.length > .22 else detail(o)
NP = [hp(0, .02, -.01), hp(0, .16, -.02), (.0, .32, 1.80), (.05, .52, 1.62), (.10, .60, 1.30), (.08, .50, .92)]; NR = [.12, .135, .15, .175, .20, .23]; NQ = spline([V(p) for p in NP], 16); NW = spline(NR, 16)
NK = keep(D.sweep(NQ, NW, HIDE, UP, .16, 10, 1.5, 40), 2)
TH_ = []
for i in range(1, 11, 2):
    t = (NQ[i + 1] - NQ[i - 1]).normalized(); b = XX.cross(t).normalized(); b = b if b.dot(V((0, .5, .8))) > 0 else -b; p = NQ[i] + b * NW[i] * .9; L = .14 + .008 * i; e = p + b * L + t * L * .8; TH_.append((p, e)); keep(leaf([p - t * .03, p + b * L * .6 + t * L * .2, e], [.050, .036, 0], .6, XX, 0, DARK, .9, 0), 1.5)
for (p, e), (q, r) in zip(TH_, TH_[1:]): keep(sheet(lambda u, v: p.lerp(q, u).lerp(e.lerp(r, u) - (e - p) * .25 * S(u * pi), v * .92), 3, 1, .012, 'field', 'field', 1., 30, ref=(-5, 0, 1.6)), 2)
def collar(u, v):         # the broad collar of his side's scales, as he wears it in battle
    i = mix(2.2, 11.5, v * (.82 + .18 * abs(((u * 6) % 1) * 2 - 1))); k = min(14, int(i)); f = i - k; c = NQ[k].lerp(NQ[k + 1], f); t = (NQ[min(15, k + 2)] - NQ[max(0, k - 1)]).normalized(); b = XX.cross(t).normalized(); b = b if b.dot(V((0, .5, .8))) > 0 else -b; a = (u * 2 - 1) * 1.95
    return c + (b * C(a) * 1.04 + b.cross(t) * S(a)) * (mix(NW[k], NW[k + 1], f) + .020 + .055 * v)
keep(sheet(collar, 12, 4, .014, 'field', 'ink', 1.3, 30, ref=V((.03, .30, 1.45))), 3); keep(leaf([collar(i / 12, 1) for i in range(13)], [.020] * 13, .8, UP + YY, 0, 'metal', .7, 0), 1.5)
for s in (-1, 1):         # his claws on the rim: three great talons each
    HM_ = frame((s * .35, -.27, 1.40), (s * .10, -.85, -.42), (s * .1, -.45, 1)); hq = lambda x, y, z: HM_ @ V((x, y, z)); hu = HM_.to_3x3() @ V((0, -1, 0))
    D.sweep([hq(0, .0, -.12), hq(0, -.02, .0), hq(0, .0, .10)], [(.06, .06, .05), (.095, .055, .045), (.090, .035, .04)], HIDE, hu, .2, 8, 1.1)
    for u in (-1, 0, 1):
        b, j, e = hq(u * .062, 0, .06), hq(u * .115, -.045, .16), hq(u * .150, .045, .255); D.sweep([b, j, e], [.036, .044, .034], DARK, hu, .35, 6, 1., 20); keep(claw(e - (e - j) * .12, (e - j).normalized() - hu * .55, .17, .036, hu.cross(e - j), -hu, 'bone', .5, 1., 0), 2.2)
    D.sweep([(s * .22, .16, 1.16), (s * .36, -.04, 1.46), (s * .35, -.20, 1.44)], [.090, .095, .085], HIDE, (s * .3, -.5, 1), .2, 8, 1.1)
# ------------------------------------------------------------------ the top of the shell, on its side in the hoard
n0 = len(F.new); KM = Matrix.Translation((.255, -.52, .22)) @ Euler((2.30, 0, .30)).to_matrix().to_4x4() @ Matrix.Diagonal((.86, .86, .86, 1)) @ Matrix.Translation(-(AXIS(1.88)))
T(loft([[E(2 * pi * i / 10, f, o) for i in range(10)] for f, o in ((rad(82), -.012), (rad(66), -.012), (rad(50), -.012), (rad(50), -.06), (rad(66), -.06), (rad(80), -.06))], (True, True), 50), 'ink', 0)
for j in range(7): a = 2 * pi * j / 7; n_ = EN(a, rad(50)); L = .17 + .05 * (j % 3); keep(leaf([E(a, rad(60), .015), E(a, rad(49), .02), E(a, rad(48), .02) + (E(a, rad(40)) - E(a, rad(50))).normalized() * L * .5, E(a, rad(48), .03) + (E(a, rad(40)) - E(a, rad(50))).normalized() * L], [.13, .14, .085, 0], .22, n_, 0, 'metal', 1., 0), 2)
for f, n, h in ROWS[5:]:
    for j in range(n):
        a = 2 * pi * (j + .5 * h) / n + .1; f1 = min(rad(f + LEN), rad(88)); keep(scale(a, rad(f), f1, pi * rr(rad(f + 9)) / n * 1.12, 'metal', .085), 1.5)
for o in F.new[n0:]: o.data.transform(KM); o.data.update()
U.use('worn'); hole(lambda t, v: (fn(t, v), EN(mix(rad(-26), rad(292), t), SASH(mix(rad(-26), rad(292), t)))), .26, .5, .035, .22, False)
for a, f in ((rad(38), rad(-12)), (rad(200), rad(20)), (rad(120), rad(12))): arrow(E(a, f, .13), EN(a, f), (0, 0, .4))
U.use('base')
SG = [{'M': frame(fn((a / (2 * pi)) % 1, .5), E(a, SASH(a) + .1) - E(a, SASH(a) - .1), EN(a, SASH(a))) @ Matrix.Diagonal((.46, .46, .46, 1)), 'on': [SB[0]]} for a in (rad(22), rad(165))]
U.kit(beacons=[{'at': FL + V((s * .27, .10 + .06 * s, .13)), 'k': .92} for s in (-1, 1)], spires={'at': (.05, .50, 1.55), 'r': .34, 'k': .58}, sign=SG, ridges=[{'pts': [TP[i] for i in q], 'k': .46, 'yaw': 1.57} for q in ((0, 1, 2), (4, 5, 6))], horns=[{'at': (-.11 + s * .15, -.62, .30), 's': s, 'k': .62} for s in (-1, 1)], no_feet=[(-.11, -.95)])
home(U); small(.09); standard(U); weigh(12)
U.finish(light=2000)
