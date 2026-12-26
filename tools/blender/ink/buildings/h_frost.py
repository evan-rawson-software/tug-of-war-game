"""Winterguard Keep, Ink Legend: the sample Evan picked (2026-12-23), as the grand citadel it is in the game (Gold).
The gatehouse is the knight's helm: it stands in the middle of a long front wall with a crooked needle tower at its left end and an open beacon tower at its right. Behind it, on a hall of its own,
the donjon with its needle spire, a third tower at its right shoulder and a turret on the left gable."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink_build import *
U = InkBuilding('h_frost'); n0 = len(F.new); U.use('base'); U.door = V((-1.84, -.86, 0)); U.door_r = .07; U.guard = .74; GY = -.45      # GY: how far the gate stands in front of the middle
def browband(ws, up, out):
    rs = []
    for a in (-2.99, -2, -1, 0, 1, 2, 2.99): z = .765 + .026 * abs(a) + (.0 if a else -.012); rs.append([HP(a, z + ws, .004), HP(a, z, out), HP(a, z - ws * .7, .002), HP(a, z, -.02)])
    T(loft(rs, (True, True), 0), 'metal', .8)
def wings(k, L0):
    for s in (-1, 1):
        for j in range(k):
            L = L0 * (1 - .24 * j); b = HP(s * 1.75, .80 - .07 * j, .0); o = V((s, .15, 0)).normalized(); leaf([b, b + o * L * .22 + V((0, .03, L * .22)), b + o * L * .42 + V((0, .05, L * .62)), b + o * L * .36 + V((0, .05, L * 1.10))], [.04, .055, .038, 0], .3, (s * .3, -1, .25), 5, 'metal', .8, 0)

MT = Tw([(.03, .43, -.12, .47), (.45, .345, -.128, .47), (1.0, .285, -.158, .47), (1.62, .255, -.185, .475)])
FT = Tw([(.03, .39, -1.5, -.53), (.42, .295, -1.505, -.53), (1.06, .245, -1.53, -.525)])
BT = Tw([(.03, .41, 1.5, -.55), (.36, .315, 1.5, -.55), (.66, .295, 1.5, -.55), (.76, .375, 1.5, -.55), (.86, .375, 1.5, -.55)])
KT = Tw([(.03, .39, .55, .53), (.5, .29, .555, .53), (1.10, .25, .57, .535)])
for a in ((-.60, -.80, .16, .07, .07, 0), (.72, -.82, .14, .07, .06, 0), (-1.86, -.30, .06, .18, .09, 0), (1.88, -.16, .06, .10, .08, 0), (1.10, -.86, .14, .07, .07, .1), (-1.20, -.90, .14, .06, .06, 0), (-.92, .20, .05, .14, .08, 0), (-.50, .92, .22, .05, .07, 0), (.12, .94, .10, .05, .06, 0), (.94, .22, .05, .12, .07, 0), (-1.12, -.08, .10, .05, .07, 0)): drift(a[0], a[1], a[2], a[3], a[4], a[5], seed=int(abs(a[0] * 77 + a[1] * 31)))
MT.skin(z1=1.46, cap=(False, False)); FT.skin(z1=1.0, cap=(False, False)); KT.skin(z1=.60, cap=(False, False)); BT.skin(cap=(False, True))
stones(MT, 5, [(.80, .0, .55), (1.06, .35, .95), (1.42, .05, .5)], 1); stones(MT, 4, [(.92, .3, 1.), (1.24, .0, .55)], 2); stones(MT, 0, [(.86, .3, .95), (1.16, .5, 1.)], 3); stones(MT, 1, [(1.0, .1, .7), (1.34, .4, .95)], 4); stones(MT, 2, [(.7, .1, .7), (1.22, .3, .9)], 5); stones(MT, 3, [(.8, .3, .9), (1.12, .1, .6)], 6)
stones(FT, 5, [(.28, .1, .8), (.60, .45, 1.)], 7); stones(FT, 0, [(.36, .3, 1.), (.72, .0, .5)], 8); stones(FT, 4, [(.32, .2, .8), (.70, .3, 1.)], 9); stones(FT, 1, [(.4, .2, .9)], 10); stones(FT, 3, [(.5, .1, .7)], 23)
stones(BT, 5, [(.24, .3, 1.), (.52, .0, .6)], 11); stones(BT, 0, [(.30, .0, .6), (.56, .4, 1.)], 12); stones(BT, 1, [(.26, .2, .8), (.5, .3, .9)], 13); stones(BT, 4, [(.4, .2, .8)], 14)
stones(KT, 1, [(.24, .1, .7), (.46, .4, 1.)], 15); stones(KT, 2, [(.3, .3, .9)], 16); stones(KT, 0, [(.34, .3, .9)], 17); stones(KT, 3, [(.3, .2, .8)], 24)
for i in (2, 4): tbut(MT, i, .12, 1.15, .06)
for i in (1, 5): tbut(FT, i, .13, .70);
for i in (1, 5): tbut(BT, i, .13, .55)
for i in (1, 3): tbut(KT, i, .05, .62)
def face(side, fn, *a, **kw):
    """What was drawn for a wall that looks to the right (its x and y), on one that looks to the front (side -1) or the back (1)."""
    k = len(F.new); fn(*a, **kw); R = Matrix.Rotation(side * pi / 2, 4, 'Z')
    for o in F.new[k:]: o.data.transform(R); o.data.update()
sW = lambda x, y, z: frame((x, y, z), UP, (0, -1, 0)); nW = lambda x, y, z: frame((x, y, z), UP, (0, 1, 0))
WH = dict(cx=-.42, s0=-1.38, s1=1.38, hw=.275, axis='x'); DH = dict(cx=.49, s0=-.90, s1=.86, hw=.36, axis='x'); GH = dict(cx=0, s0=-.66, s1=.30, hw=.225)      # the front wall, the donjon's hall, the gate's own
for q, hz, rz in ((WH, .68, .86), (DH, .70, .90), (GH, .80, 1.06)): hallwalls(**q, hz=hz, rz=rz)
FY, BY, DF, DB = -.715, -.125, .11, .87      # the walls' faces: of the front wall, front and back; of the hall behind it, front and back
for x in (-.86, -.50, .50, .86): window(sW(x, FY + .003, .24), .042, .17)
for x in (-1.0, -.62): window(nW(x, BY - .003, .24) if x < -.9 else nW(x + .16, DB - .003, .24), .042, .17)
window(nW(1.06, BY - .003, .24), .042, .17); window(wallM(-.919, .49, .24, -1), .06, .24)
wallstones(sW(0, FY, .05), [(-1.08, -.74, .47), (-.66, -.36, .13), (.40, .74, .47), (.72, 1.02, .12)], 5); wallstones(nW(0, DB, .05), [(-.34, -.10, .52), (.20, .40, .46), (-.84, -.60, .16)], 7); wallstones(wallM(-.905, .49, .05, -1), [(-.30, -.12, .18), (.10, .28, .34)], 9)
PLAN = [(0, -.485), (.175, -.41), (.275, -.30), (.265, -.08)]
HK = [(.03, 1.05), (.30, 1.0), (.60, 1.0), (.74, 1.04), (.86, 1.0), (.97, .84), (1.06, .56), (1.11, .10)]
def hk(z):
    for a, b in zip(HK, HK[1:]):
        if z <= b[0]: return mix(a[1], b[1], (z - a[0]) / (b[0] - a[0]))
    return HK[-1][1]
def HP(a, z, off=0.):
    """A point on the helm: a = -3..3 round from the keel, z up."""
    s = 1 if a >= 0 else -1; a = min(abs(a), 2.999); i = int(a); (x0, y0), (x1, y1) = PLAN[i], PLAN[i + 1]; k = hk(z) + off * 3.2; return V((s * mix(x0, x1, a - i) * k, GY - .12 + (mix(y0, y1, a - i) + .12) * k, z))
T(loft([[HP(a, z) for a in (0, 1, 2, 2.999, -2.999, -2, -1)] for z, _ in HK], (False, True), 0), 'plate', 1.3)
def hband(z0, z1, A, pal, off, free=0.):
    vs = [HP(a, f(abs(a)), off) for a in A for f in (z0, z1)]; fr = [free, 1 - free] * len(A); return raw(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(A) - 1)], pal, 0., fr, lambda c: c - V((0, GY - .12, c.z)))
AA = (-2.5, -2, -1, 0, 1, 2, 2.5)
hband(lambda a: .640 + .012 * a, lambda a: .735 + .022 * a, AA, 'ink', .008); hband(lambda a: .665 + .013 * a, lambda a: .708 + .020 * a, (-2.2, -2, -1, 0, 1, 2, 2.2), 'glow', .014, 1.)
for s in (-1, 1):       # the mouth of the gate, its bars, its frame
    g = [(0, .05), (.72, .05), (.72, .36), (0, .59)]; raw([HP(s * a, z, .006) for a, z in g], [(0, 1, 2, 3)], 'ink', 0., 0., V((s * .3, -1, 0)))
    for a, z1 in ((.24, .51), (.50, .43)): rib([(HP(s * a, .10, .010), V((s * .3, -1, 0))), (HP(s * a, .13, .010), V((s * .3, -1, 0))), (HP(s * a, z1, .010), V((s * .3, -1, 0)))], .0075, 'metal', 0., ends=(0, 1))
    for z in (.20, .34): rib([(HP(0, z, .010), V((s * .3, -1, 0))), (HP(s * .72, z, .010), V((s * .3, -1, 0)))], .006, 'metal', 0., ends=(1, 1))
    for i in range(3): rib([(HP(s * (1.12 + .02 * i), .56 - .075 * i, .007), V((s * .8, -1, 0))), (HP(s * 1.5, .575 - .075 * i, .007), V((s * .8, -1, 0))), (HP(s * 1.9, .60 - .075 * i, .007), V((s * .8, -1, 0)))], .011, 'ink')
T(loft([[HP(a + d * w, z + e * w * .22, o) for d, e, o in ((-1, 0, 0), (0, 0, .03), (1, 0, 0))] if False else [HP(a, z, .004), HP(a, z, .026), HP(a + (.16 if a > 0 else -.16) if abs(a) > .1 else 0, z + (.045 if abs(a) < .1 else .012), .022), HP(a + (.16 if a > 0 else -.16) if abs(a) > .1 else 0, z + (.045 if abs(a) < .1 else .012), .0)] for a, z, w in ((-.74, .05, 1), (-.74, .37, 1), (0, .595, 1), (.74, .37, 1), (.74, .05, 1))], (True, True), 0), 'metal', .9)
leaf([HP(0, .80, .03), HP(0, .72, .052), HP(0, .60, .03)], [.020, .026, .006], .7, (0, -1, .1), 0, 'plate', .7)
leaf([HP(0, .79, .015), HP(0, .97, .02), V((0, GY - .20, 1.115)), V((0, GY, 1.10))], [.026, .032, .034, .02], .7, (0, -.5, 1), 0, 'plate', .9)
ZB = -.80
def shp(a, v): z = mix(ztop(a), ZB, v); x = a * SHW(z); return V((x, shy(x, z), z))
BC = V((1.5, -.55, .86)); bowl(BC, .215, .20)
for i in range(3): a = 2 * pi * i / 3 + pi / 2; d = V((C(a), S(a), 0)); leaf([BC + d * .265 + V((0, 0, -.01)), BC + d * .235 + V((0, 0, .12)), BC + d * .27 + V((0, 0, .29))], [.03, .026, 0], .7, d, 0, 'metal', .7)
BZ = V((.40, -.85, .06))
T(loft([ring(BZ + V((0, 0, z)), r, None, 5) for z, r in ((0, .055), (.05, .03), (.30, .024))], (True, True), 0), 'metal', .7); bowl(BZ + V((0, 0, .29)), .085, .085, ink=.7, n=6)
hang(MT, 0, .60, 1.40, .070, .50, .06); hang(MT, 5, .40, 1.40, .070, .54, .05)
hang(MT, 2, .42, 1.34, .075, .50, .05, n=(4, 5)); hang(MT, 3, .58, 1.34, .075, .44, .05, n=(4, 5))
PD = nW(.13, DB, .05); dec(PD, lancet(.10, .34), 'metal', .008); dec(PD, lancet(.075, .30), 'leather', .012)
for x in (-.025, .025): dec(PD, [(x - .003, .0), (x + .003, .0), (x + .003, .24), (x - .003, .24)], 'ink', .016)
hang(FT, 0, .5, 1.02, .10, .84, .10); hang(BT, 5, .5, .66, .085, .48, .06)
# ------------------------------------------------------------------ the grand citadel
browband(.034, 0, .046); wings(3, .40)
for a, L in ((-1.3, .11), (-.65, .13), (0, .19), (.65, .13), (1.3, .11)):
    p = HP(a, .80 + .02 * abs(a), .02); d = (p - V((0, GY - .12, p.z))).normalized(); leaf([p, p + d * .025 + V((0, 0, L * .45)), p + d * .005 + V((0, 0, L))], [.030, .026, 0], .5, d, 0, 'metal', .6)
g = crown_gallery(MT, 1.32, 1.44, .385, .27); spikes(g, 1.44, .24, .055, range(6), .03)
skirt_ = roof([(1.43, .455, -.18, .475), (1.54, .33, -.18, .475), (1.72, .25, -.18, .477)], ink=1.4)
UT = Tw([(1.60, .235, -.18, .477), (1.90, .205, -.18, .48)]); UT.skin('plate', 1.1)
for i in (5, 1, 3): window(UT.M(i, .5, 1.73), .036, .15)
crown_gallery(UT, 1.90, 1.97, .275, .21)
MT2 = roof([(1.97, .37, -.18, .48), (2.08, .25, -.18, .482), (2.28, .155, -.168, .49), (2.54, .088, -.132, .51), (2.80, .036, -.078, .54), (3.0, 0, -.02, .57)], ink=1.6)
capsnow(MT2, 2.995, 2.60, 2.40, 2); finial(MT2.v(0, 2.995), .25, .024, 1); tw_tiles(MT2, 5, [(.35, 2.2, 2.0), (.65, 2.34, 2.16)]); tw_tiles(MT2, 0, [(.4, 2.24, 2.04), (.7, 2.12, 1.99)]); tw_tiles(MT2, 4, [(.5, 2.2, 2.02)])
tw_tiles(skirt_, 5, [(.3, 1.58, 1.44), (.6, 1.66, 1.5), (.8, 1.56, 1.44)]); tw_tiles(skirt_, 0, [(.4, 1.6, 1.45), (.75, 1.56, 1.44)]); eave_snow(skirt_, 5, .1, .7, 1.43, .08, 13); eave_snow(skirt_, 1, .2, .9, 1.43, .08, 14)
for i in (1, 2, 4, 5): a = MT.ph + 2 * pi * i / 6; needle((-.18 + .385 * C(a), .475 + .385 * S(a)), 1.66, .125, .62, .04, 0, 1.1, .14)
edges(MT2, 1.975, 2.56, .020)
FT.skin(z0=1.0, cap=(False, True)); crown_gallery(FT, 1.12, 1.24, .32, .25); FT2 = roof([(1.24, .385, -1.53, -.525), (1.37, .26, -1.53, -.525), (1.70, .125, -1.515, -.515), (2.30, 0, -1.43, -.45)], ink=1.4); capsnow(FT2, 2.295, 1.82, 1.62, 7, 1); finial(FT2.v(0, 2.295), .24, .020, 1); edges(FT2, 1.245, 1.70, .017, k=2); tw_tiles(FT2, 5, [(.35, 1.46, 1.26)]); tw_tiles(FT2, 0, [(.6, 1.48, 1.28)])
KT.skin(z0=.60, z1=1.02, cap=(False, True)); crown_gallery(KT, .98, 1.08, .325, .26); KT2 = roof([(1.08, .385, .565, .535), (1.21, .26, .565, .535), (1.50, .125, .575, .545), (2.0, 0, .63, .59)], ink=1.4); capsnow(KT2, 1.995, 1.64, 1.46, 9, 1); finial(KT2.v(0, 1.995), .22, .018, 1); edges(KT2, 1.085, 1.50, .017, k=2); tw_tiles(KT2, 0, [(.4, 1.36, 1.16)]); tw_tiles(KT2, 1, [(.5, 1.34, 1.14)])
WR = hroof(-.42, -1.30, 1.22, .66, 1.18, .34, axis='x', prow=(0, 0), rise=(.06, .0), nt=6); DR = hroof(.49, -.86, .84, .68, 1.24, .42, axis='x', prow=(.05, .0), rise=(.10, .0), ov=.05, nt=4); GR = hroof(0, -.70, .30, .78, 1.34, .29, prow=(.08, .0), rise=(.14, .0), ov=.03, nt=3)
gable_snow((WR(-1), WR(1)), 23, 6, .2, .46); gable_snow((DR(-1), DR(1)), 25, 4, .2, .46); gable_snow((GR(-1), GR(1)), 27, 2, .16, .40)
tiles(WR(-1), [(.17, .62), (.28, .74), (.36, .6), (.66, .72), (.76, .6), (.84, .74)]); tiles(WR(1), [(.18, .66), (.30, .72), (.74, .6)]); tiles(DR(-1), [(.12, .66), (.24, .74)]); tiles(DR(1), [(.12, .62), (.3, .74), (.5, .6), (.62, .7)])
ridge(WR, .020); ridge(DR, .020); crest(GR, 3, .15, .034)
for q, ts in ((WR, (.20, .29, .38, .62, .71, .80)), (DR, (.10, .20))):      # swept fins along the long ridges, out from the gate
    for i, t in enumerate(ts): p = q.P(1, t, 0); d = -1 if t < .5 else 1; h = .17 * (1 - .35 * (i % 2)); leaf([p, p + V((d * .03, 0, h * .5)), p + V((d * .11, 0, h))], [.036, .029, 0], .35, (0, -1, 0), 0, 'metal', .6)
needle((-.80, .50), 1.40, .20, .62, -.03, 0, 1.2, .15, body=(.95, 1.40))
T(loft([[V((1.5 + r * C(BT.ph + pi / 3 * i), -.55 + r * S(BT.ph + pi / 3 * i), z)) for r, z in ((.37, .76), (.40, .79), (.40, .83), (.37, .86))] for i in range(6)], closed=True, smooth=0), 'metal', .8); spikes(BT, .82, .34, .055, range(6), .05)
for tw, i, u, z in ((MT, 4, .5, .98), (MT, 1, .5, .98), (MT, 3, .5, .95), (MT, 2, .5, .95), (FT, 5, .5, .60), (FT, 4, .5, .62), (KT, 1, .5, .68)): window(tw.M(i, u, z), .045, .20, True, 'metal')
pennant(MT2.v(0, 2.995) + V((0, 0, .17)), 1.06, .14, (.9, .38, 0), .10, .08, 16); pennant(FT2.v(0, 2.295) + V((0, 0, .13)), .56, .08, (.45, .9, 0), .06, .04, 10); pennant(KT2.v(0, 1.995) + V((0, 0, .12)), .46, .08, (.35, .42, 0), .06, .04, 10)
hang(KT, 1, .5, .94, .10, .62, .06); hang(FT, 5, .5, .56, .09, .42, .05); hang(FT, 4, .5, .56, .09, .42, .03)
def baseline(x, s0, s1): T(loft([[V((x + d, s, z)) for d, z in ((.01, .115), (.035, .10), (.04, .06), (-.005, .06))] for s in (s0, s1)], (True, True), 0), 'metal', .7)      # gilded, along the foot of a wall
for a, b in ((-1.14, -.34), (.34, 1.12)): face(-1, baseline, .715, a, b)
face(1, baseline, .87, -.50, .80)
for x in (-1.04, -.68, .68, 1.06): face(-1, blade_but, .71, x, 1, .96, .050)
for x in (.70, .18): face(1, blade_but, .825, x, 1, .94, .050)
tbut(MT, 2, .12, 1.32, .07); tbut(MT, 4, .12, 1.32, .07)
SIGN = shield(Matrix.Translation((-.010, GY - .425, 1.225)) @ Euler((-.14, 0, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((.60, .50, .43, 1)), 2)
# ------------------------------------------------------------------ the open battlements; a worn keep has lost some, has cracks, arrows and boarded windows
def bt_mer(i, half):
    a = BT.ph + 2 * pi * (i + .5 * half) / 6; p = BT.v(i, .85) if not half else BT.p(i, .5, .85); return frame(p + V((-C(a) * .03, -S(a) * .03, 0)), UP, V((C(a), S(a), 0)))
for i in range(6):
    for hf in (0, 1): U.use('whole' if (i, hf) in ((0, 1), (2, 0), (3, 1), (5, 0)) else 'base'); merlon(bt_mer(i, hf), .066, .17 if hf else .20, .035)
U.use('worn')
for i, hf in ((0, 1), (2, 0), (3, 1), (5, 0)): M = bt_mer(i, hf); T(loft([[M @ V((x, y, z)) for x, z in ((-.066, 0), (.066, 0), (.05, .03), (.0, .055), (-.04, .02))] for y in (-.035, .035)], (True, True), 0), 'plate', .7)
crack(MT, 5, [(.10, 1.30), (.22, 1.14), (.12, 1.02), (.30, .86), (.24, .74)], .022); crack(MT, 1, [(.8, 1.3), (.62, 1.1), (.72, .94), (.5, .7)], .02); crack(FT, 5, [(.75, .90), (.60, .74), (.72, .60), (.5, .42), (.56, .28)], .022); crack(FT, 0, [(.2, .30), (.32, .18), (.24, .08)], .018); crack(BT, 5, [(.15, .68), (.30, .52), (.18, .40), (.34, .22)], .022); crack(BT, 0, [(.7, .78), (.55, .60), (.66, .46), (.5, .30)], .022); crack(BT, 4, [(.6, .7), (.4, .5), (.5, .3)], .02)
for M in (sW(-.50, FY + .003, .24), sW(.86, FY + .003, .24), nW(-.46, DB - .003, .24), MT.M(1, .5, .98), FT.M(5, .5, .60)):
    for z, r in ((.03, .25), (.10, -.2), (.16, .12)): c = M @ V((0, -.018, z)); X = M.to_3x3() @ V((C(r), 0, S(r))); leaf([c - X * .10, c + X * .10], [.024, .022], .4, M.to_3x3() @ V((0, -1, 0)), 0, 'leather', .6)
for tw, i, u, z in ((MT, 0, .3, .80), (FT, 5, .3, .40), (FT, 0, .75, .84), (BT, 5, .7, .62), (BT, 0, .35, .46)): arrow(tw.p(i, u, z), tw.nrm(i, z), (.1, -.1, .5))
hole(WR(-1), .31, .55, .06, .20); hole(WR(-1), .74, .6, .05, .18); hole(WR(1), .70, .55, .06, .2, False); hole(DR(1), .42, .55, .08, .2)
U.use('base')
# ------------------------------------------------------------------ the seven kits
SX, FX, KX = V((-.18, .475, 0)), V((-1.53, -.525, 0)), V((.56, .53, 0)); TOP = SX + V((.02, .02, 2.15))
U.kit(beacons={'at': BC + V((0, 0, .19))}, embers={'at': BZ + V((0, 0, .34))}, spires={'at': SX + V((0, 0, 1.46))}, crowns=[{'at': FX + V((0, 0, 1.2))}, {'at': KX + V((0, 0, .9)), 'r': .2}],
      ridges=[{'pts': [(x, -.42, 1.14) for x in (-1.02, -.70, -.38)], 'yaw': pi / 2}, {'pts': [(x, -.42, 1.12) for x in (.42, .76, 1.08)], 'yaw': pi / 2}, {'pts': [(x, .49, 1.18) for x in (-.62,)], 'yaw': pi / 2}], horns=[{'at': HP(s * 1.65, .74), 's': s} for s in (-1, 1)], sign=SIGN,
      arcs=[(SX + V((-.36, -.06, 1.62)), FX + V((.10, .12, 1.72))), (SX + V((.30, -.10, 1.62)), V((1.48, -.53, 1.50))), (TOP, KX + V((-.05, 0, 1.45))), (TOP, V((-.80, .50, 1.98)))], no_feet=[(0, -.95)])
for o in F.new[n0:]: move(o, (0, 0, -.052))       # the sample stood on a plinth of its own
U.finish()
