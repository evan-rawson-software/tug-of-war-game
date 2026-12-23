"""Winterguard Keep, Ink Legend: the sample Evan picked (2026-12-23), as the grand citadel it is in the game (Gold).
One crooked needle spire in the crossing, a second tower front left, an open beacon tower front right, a third roof back right. The gatehouse is the knight's helm."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink_build import *
U = InkBuilding('h_frost'); n0 = len(F.new); U.use('base'); U.door = V((-1.34, -1.36, 0)); U.door_r = .07; U.guard = .74
def browband(ws, up, out):
    rs = []
    for a in (-2.99, -2, -1, 0, 1, 2, 2.99): z = .765 + .026 * abs(a) + (.0 if a else -.012); rs.append([HP(a, z + ws, .004), HP(a, z, out), HP(a, z - ws * .7, .002), HP(a, z, -.02)])
    T(loft(rs, (True, True), 0), 'metal', .8)
def wings(k, L0):
    for s in (-1, 1):
        for j in range(k):
            L = L0 * (1 - .24 * j); b = HP(s * 1.75, .80 - .07 * j, .0); o = V((s, .15, 0)).normalized(); leaf([b, b + o * L * .22 + V((0, .03, L * .22)), b + o * L * .42 + V((0, .05, L * .62)), b + o * L * .36 + V((0, .05, L * 1.10))], [.04, .055, .038, 0], .3, (s * .3, -1, .25), 5, 'metal', .8, 0)

MT = Tw([(.03, .43, .02, .07), (.45, .345, .012, .07), (1.0, .285, -.018, .07), (1.62, .255, -.045, .075)])
FT = Tw([(.03, .39, -1, -1.03), (.42, .295, -1.005, -1.03), (1.06, .245, -1.03, -1.025)])
BT = Tw([(.03, .41, 1, -1.05), (.36, .315, 1, -1.05), (.66, .295, 1, -1.05), (.76, .375, 1, -1.05), (.86, .375, 1, -1.05)])
KT = Tw([(.03, .39, 1, 1.03), (.5, .29, 1.005, 1.03), (1.10, .25, 1.02, 1.035)])
for a in ((-.62, -.40, .07, .06, .03, .2), (.60, -.60, .10, .18, .07, .1), (-1.36, -.62, .12, .20, .10, 0), (1.36, -.50, .10, .22, .09, 0), (-1.40, 1.0, .08, .30, .08, 0), (.62, 1.36, .10, .12, .08, .4), (-.62, .75, .09, .30, .08, 0), (1.40, .62, .08, .2, .07, 0), (.72, -1.40, .16, .08, .07, .1), (-.72, -1.42, .14, .07, .05, 0)): drift(a[0], a[1], a[2], a[3], a[4], a[5], seed=int(abs(a[0] * 77 + a[1] * 31)))
MT.skin(z1=1.46, cap=(False, False)); FT.skin(z1=1.0, cap=(False, False)); KT.skin(z1=.60, cap=(False, False)); BT.skin(cap=(False, True))
stones(MT, 5, [(.80, .0, .55), (1.06, .35, .95), (1.42, .05, .5)], 1); stones(MT, 4, [(.92, .3, 1.), (1.24, .0, .55)], 2); stones(MT, 0, [(.86, .3, .95), (1.16, .5, 1.)], 3); stones(MT, 1, [(1.0, .1, .7), (1.34, .4, .95)], 4); stones(MT, 2, [(.7, .1, .7), (1.22, .3, .9)], 5); stones(MT, 3, [(.8, .3, .9), (1.12, .1, .6)], 6)
stones(FT, 5, [(.28, .1, .8), (.60, .45, 1.)], 7); stones(FT, 0, [(.36, .3, 1.), (.72, .0, .5)], 8); stones(FT, 4, [(.32, .2, .8), (.70, .3, 1.)], 9); stones(FT, 1, [(.4, .2, .9)], 10); stones(FT, 3, [(.5, .1, .7)], 23)
stones(BT, 5, [(.24, .3, 1.), (.52, .0, .6)], 11); stones(BT, 0, [(.30, .0, .6), (.56, .4, 1.)], 12); stones(BT, 1, [(.26, .2, .8), (.5, .3, .9)], 13); stones(BT, 4, [(.4, .2, .8)], 14)
stones(KT, 1, [(.24, .1, .7), (.46, .4, 1.)], 15); stones(KT, 2, [(.3, .3, .9)], 16); stones(KT, 0, [(.34, .3, .9)], 17); stones(KT, 3, [(.3, .2, .8)], 24)
for i in (2, 4): tbut(MT, i, .12, 1.15, .06)
for i in (1, 5): tbut(FT, i, .13, .70);
for i in (1, 5): tbut(BT, i, .13, .55)
for i in (1, 3): tbut(KT, i, .05, .62)
LH = dict(cx=-1, s0=-.80, s1=1.30, hw=.275); RH = dict(cx=1, s0=-.80, s1=.80, hw=.275); CH = dict(cx=.10, s0=-.75, s1=.75, hw=.20, axis='x')
hallwalls(**LH, hz=.46, rz=.60); hallwalls(**RH, hz=.46, rz=.60); hallwalls(**CH, hz=.44, rz=.56)
for (x, side), ss in (((-1.29, -1), (-.36, .28, .92)), ((1.29, 1), (-.34, .28))):
    for a, s in enumerate(ss): rib([(V((x + side * .012, s + .12, .30 + .05 * (a % 2))), V((side, 0, 0))), (V((x + side * .006, s + .27, .31 + .05 * (a % 2))), V((side, 0, 0))), (V((x + side * .006, s + .40, .30 + .05 * (a % 2))), V((side, 0, 0)))], .0065, 'joint', .3 * a)
for s in (.0, .61): window(wallM(-1.291, s, .24, -1), .042, .17)
window(wallM(1.291, -.01, .24, 1), .042, .17); window(wallM(.709, -.42, .24, -1), .035, .15); window(wallM(-.709, .85, .24, 1), .042, .17)
window(frame((-1, 1.301, .24), UP, (0, 1, 0)), .06, .24)
PLAN = [(0, -.485), (.175, -.41), (.275, -.30), (.265, -.08)]
HK = [(.03, 1.05), (.30, 1.0), (.60, 1.0), (.74, 1.04), (.86, 1.0), (.97, .84), (1.06, .56), (1.11, .10)]
def hk(z):
    for a, b in zip(HK, HK[1:]):
        if z <= b[0]: return mix(a[1], b[1], (z - a[0]) / (b[0] - a[0]))
    return HK[-1][1]
def HP(a, z, off=0.):
    """A point on the helm: a = -3..3 round from the keel, z up."""
    s = 1 if a >= 0 else -1; a = min(abs(a), 2.999); i = int(a); (x0, y0), (x1, y1) = PLAN[i], PLAN[i + 1]; k = hk(z) + off * 3.2; return V((s * mix(x0, x1, a - i) * k, -.12 + (mix(y0, y1, a - i) + .12) * k, z))
T(loft([[HP(a, z) for a in (0, 1, 2, 2.999, -2.999, -2, -1)] for z, _ in HK], (False, True), 0), 'plate', 1.3)
def hband(z0, z1, A, pal, off, free=0.):
    vs = [HP(a, f(abs(a)), off) for a in A for f in (z0, z1)]; fr = [free, 1 - free] * len(A); return raw(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(A) - 1)], pal, 0., fr, lambda c: c - V((0, -.12, c.z)))
AA = (-2.5, -2, -1, 0, 1, 2, 2.5)
hband(lambda a: .640 + .012 * a, lambda a: .735 + .022 * a, AA, 'ink', .008); hband(lambda a: .665 + .013 * a, lambda a: .708 + .020 * a, (-2.2, -2, -1, 0, 1, 2, 2.2), 'glow', .014, 1.)
for s in (-1, 1):       # the mouth of the gate, its bars, its frame
    g = [(0, .05), (.72, .05), (.72, .36), (0, .59)]; raw([HP(s * a, z, .006) for a, z in g], [(0, 1, 2, 3)], 'ink', 0., 0., V((s * .3, -1, 0)))
    for a, z1 in ((.24, .51), (.50, .43)): rib([(HP(s * a, .10, .010), V((s * .3, -1, 0))), (HP(s * a, .13, .010), V((s * .3, -1, 0))), (HP(s * a, z1, .010), V((s * .3, -1, 0)))], .0075, 'metal', 0., ends=(0, 1))
    for z in (.20, .34): rib([(HP(0, z, .010), V((s * .3, -1, 0))), (HP(s * .72, z, .010), V((s * .3, -1, 0)))], .006, 'metal', 0., ends=(1, 1))
    for i in range(3): rib([(HP(s * (1.12 + .02 * i), .56 - .075 * i, .007), V((s * .8, -1, 0))), (HP(s * 1.5, .575 - .075 * i, .007), V((s * .8, -1, 0))), (HP(s * 1.9, .60 - .075 * i, .007), V((s * .8, -1, 0)))], .011, 'ink')
T(loft([[HP(a + d * w, z + e * w * .22, o) for d, e, o in ((-1, 0, 0), (0, 0, .03), (1, 0, 0))] if False else [HP(a, z, .004), HP(a, z, .026), HP(a + (.16 if a > 0 else -.16) if abs(a) > .1 else 0, z + (.045 if abs(a) < .1 else .012), .022), HP(a + (.16 if a > 0 else -.16) if abs(a) > .1 else 0, z + (.045 if abs(a) < .1 else .012), .0)] for a, z, w in ((-.74, .05, 1), (-.74, .37, 1), (0, .595, 1), (.74, .37, 1), (.74, .05, 1))], (True, True), 0), 'metal', .9)
leaf([HP(0, .80, .03), HP(0, .72, .052), HP(0, .60, .03)], [.020, .026, .006], .7, (0, -1, .1), 0, 'plate', .7)
leaf([HP(0, .79, .015), HP(0, .97, .02), V((0, -.20, 1.115)), V((0, .0, 1.10))], [.026, .032, .034, .02], .7, (0, -.5, 1), 0, 'plate', .9)
ZB = -.80
def shp(a, v): z = mix(ztop(a), ZB, v); x = a * SHW(z); return V((x, shy(x, z), z))
BC = V((1, -1.05, .86)); bowl(BC, .215, .20)
for i in range(3): a = 2 * pi * i / 3 + pi / 2; d = V((C(a), S(a), 0)); leaf([BC + d * .265 + V((0, 0, -.01)), BC + d * .235 + V((0, 0, .12)), BC + d * .27 + V((0, 0, .29))], [.03, .026, 0], .7, d, 0, 'metal', .7)
BZ = V((.425, -.385, .06))
T(loft([ring(BZ + V((0, 0, z)), r, None, 5) for z, r in ((0, .055), (.05, .03), (.30, .024))], (True, True), 0), 'metal', .7); bowl(BZ + V((0, 0, .29)), .085, .085, ink=.7, n=6)
hang(MT, 0, .80, 1.40, .070, .80, .08); hang(MT, 5, .20, 1.40, .070, .88, .05)
hang(MT, 2, .42, 1.34, .075, .62, .05, n=(4, 5)); hang(MT, 3, .58, 1.34, .075, .56, .05, n=(4, 5))
PB = frame((0, .328, .05), UP, (0, 1, 0)); PD = frame((-.54, .322, .05), UP, (0, 1, 0)); dec(PD, lancet(.10, .34), 'metal', .008); dec(PD, lancet(.075, .30), 'leather', .012)
for x in (-.025, .025): dec(PD, [(x - .003, .0), (x + .003, .0), (x + .003, .24), (x - .003, .24)], 'ink', .016)
wallstones(PB, [(-.64, -.42, .20), (-.66, -.48, .31)], 5); wallstones(frame((0, -.126, .05), UP, (0, -1, 0)), [(-.60, -.40, .30), (.44, .62, .26)], 6)
wallstones(wallM(-.724, .85, .1, 1), [(-.32, -.08, .20), (.10, .34, .12)], 7); wallstones(wallM(.724, .62, .1, -1), [(-.10, .12, .22)], 8); wallstones(frame((-1, 1.302, .05), UP, (0, 1, 0)), [(-.24, -.10, .16), (.10, .24, .30)], 9)
for s in (-.52, .46): window(wallM(1.291, s, .24, 1), .036, .15)
window(wallM(-.709, .45, .24, 1), .036, .15); window(wallM(-1.291, 1.10, .24, -1), .036, .15)
hang(FT, 0, .5, 1.02, .10, .84, .10); hang(BT, 5, .5, .66, .085, .48, .06)
def home(p):
    best = None
    for (cx, hx, hy) in ((-1, .5, 1.5), (1, .5, 1.5), (0, .6, .5)):
        q = V((max(cx - hx, min(cx + hx, p.x)), max(-hy, min(hy, p.y)), p.z)); d = (p - q).length
        if best is None or d < best[0]: best = (d, q)
    d, q = best; return p if d <= .14 else q + (p - q) * (.14 / d)
for g in F.groups:
    if g[0] == 'E':
        for o in F.groups[g]: warp(o, home)
# ------------------------------------------------------------------ the grand citadel
browband(.034, 0, .046); wings(3, .40)
for a, L in ((-1.3, .11), (-.65, .13), (0, .19), (.65, .13), (1.3, .11)):
    p = HP(a, .80 + .02 * abs(a), .02); d = (p - V((0, -.12, p.z))).normalized(); leaf([p, p + d * .025 + V((0, 0, L * .45)), p + d * .005 + V((0, 0, L))], [.030, .026, 0], .5, d, 0, 'metal', .6)
g = crown_gallery(MT, 1.32, 1.44, .385, .27); spikes(g, 1.44, .24, .055, range(6), .03)
skirt_ = roof([(1.43, .455, -.04, .075), (1.54, .33, -.04, .075), (1.72, .25, -.04, .077)], ink=1.4)
UT = Tw([(1.60, .235, -.04, .077), (1.90, .205, -.04, .08)]); UT.skin('plate', 1.1)
for i in (5, 1, 3): window(UT.M(i, .5, 1.73), .036, .15)
crown_gallery(UT, 1.90, 1.97, .275, .21)
MT2 = roof([(1.97, .37, -.04, .08), (2.08, .25, -.04, .082), (2.28, .155, -.028, .09), (2.54, .088, .008, .11), (2.80, .036, .062, .14), (3.0, 0, .12, .17)], ink=1.6)
capsnow(MT2, 2.995, 2.60, 2.40, 2); finial(MT2.v(0, 2.995), .25, .024, 1); tw_tiles(MT2, 5, [(.35, 2.2, 2.0), (.65, 2.34, 2.16)]); tw_tiles(MT2, 0, [(.4, 2.24, 2.04), (.7, 2.12, 1.99)]); tw_tiles(MT2, 4, [(.5, 2.2, 2.02)])
tw_tiles(skirt_, 5, [(.3, 1.58, 1.44), (.6, 1.66, 1.5), (.8, 1.56, 1.44)]); tw_tiles(skirt_, 0, [(.4, 1.6, 1.45), (.75, 1.56, 1.44)]); eave_snow(skirt_, 5, .1, .7, 1.43, .08, 13); eave_snow(skirt_, 1, .2, .9, 1.43, .08, 14)
for i in (1, 2, 4, 5): a = MT.ph + 2 * pi * i / 6; needle((-.04 + .385 * C(a), .075 + .385 * S(a)), 1.66, .125, .62, .04, 0, 1.1, .14)
edges(MT2, 1.975, 2.56, .020)
FT.skin(z0=1.0, cap=(False, True)); crown_gallery(FT, 1.12, 1.24, .32, .25); FT2 = roof([(1.24, .385, -1.03, -1.025), (1.37, .26, -1.03, -1.025), (1.70, .125, -1.015, -1.015), (2.30, 0, -.93, -.95)], ink=1.4); capsnow(FT2, 2.295, 1.82, 1.62, 7, 1); finial(FT2.v(0, 2.295), .24, .020, 1); edges(FT2, 1.245, 1.70, .017, k=2); tw_tiles(FT2, 5, [(.35, 1.46, 1.26)]); tw_tiles(FT2, 0, [(.6, 1.48, 1.28)])
KT.skin(z0=.60, z1=1.02, cap=(False, True)); crown_gallery(KT, .98, 1.08, .325, .26); KT2 = roof([(1.08, .385, 1.015, 1.035), (1.21, .26, 1.015, 1.035), (1.50, .125, 1.025, 1.045), (2.0, 0, 1.08, 1.09)], ink=1.4); capsnow(KT2, 1.995, 1.64, 1.46, 9, 1); finial(KT2.v(0, 1.995), .22, .018, 1); edges(KT2, 1.085, 1.50, .017, k=2); tw_tiles(KT2, 0, [(.4, 1.36, 1.16)]); tw_tiles(KT2, 1, [(.5, 1.34, 1.14)])
for H_, hz, rz in ((LH, .68, .86), (RH, .68, .86), (CH, .64, .84)): hallwalls(**H_, hz=hz, rz=rz)
LR2 = hroof(-1, -.70, 1.26, .66, 1.26, .34, prow=(.03, .16), rise=(.0, .24)); RR2 = hroof(1, -.62, .72, .66, 1.22, .34, prow=(.13, .0), rise=(.18, .0), nt=4); CR2 = hroof(.09, -.66, .66, .64, 1.10, .27, axis='x', prow=(0, 0), rise=(0, 0), ov=0, nt=2)
gable_snow((LR2(-1), LR2(1)), 23, 4, .2, .46); gable_snow((RR2(-1), RR2(1)), 25, 3, .2, .46)
tiles(LR2(-1), [(.18, .62), (.34, .74), (.52, .6), (.70, .72)]); tiles(LR2(1), [(.25, .66), (.5, .72), (.72, .6)]); tiles(RR2(-1), [(.25, .62), (.5, .74), (.75, .6)]); tiles(RR2(1), [(.3, .7), (.62, .62)])
crest(LR2, 6, .17, .036); crest(RR2, 4, .17, .036)
needle((-1.0, 1.13), 1.42, .20, .62, .05, 0, 1.2, .15, body=(.95, 1.42))
t = Tw([(.90, .44, 1, -1.02), (.94, .47, 1, -1.02), (.97, .44, 1, -1.02)]); T(loft([[V((1 + r * C(t.ph + pi / 3 * i), -1.05 + r * S(t.ph + pi / 3 * i), z)) for r, z in ((.37, .76), (.40, .79), (.40, .83), (.37, .86))] for i in range(6)], closed=True, smooth=0), 'metal', .8); spikes(BT, .82, .34, .055, range(6), .05)
for tw, i, u, z in ((MT, 4, .5, .98), (MT, 1, .5, .98), (MT, 3, .5, .95), (MT, 2, .5, .95), (FT, 5, .5, .60), (FT, 4, .5, .62), (KT, 1, .5, .68)): window(tw.M(i, u, z), .045, .20, True, 'metal')
pennant(MT2.v(0, 2.995) + V((0, 0, .17)), 1.12, .14, WIND, .10, .08, 16); pennant(FT2.v(0, 2.295) + V((0, 0, .13)), .56, .08, (.45, .9, 0), .06, .04, 10); pennant(KT2.v(0, 1.995) + V((0, 0, .12)), .46, .08, (.35, .42, 0), .06, .04, 10)
hang(KT, 1, .5, .94, .10, .62, .06); hang(FT, 5, .5, .56, .09, .42, .05); hang(FT, 4, .5, .56, .09, .42, .03)
for x in (-1, 1):      # gilded base line of the arms
    s0, s1 = (-.6, 1.30) if x < 0 else (-.6, .62); T(loft([[V((x * 1.30, s, .115)), V((x * 1.325, s, .10)), V((x * 1.33, s, .06)), V((x * 1.285, s, .06))] for s in (s0, s1)], (True, True), 0), 'metal', .7)
for x, side, ss in ((-1.29, -1, (-.36, .28, .92)), (1.29, 1, (-.34, .28))):
    for s in ss: blade_but(x, s, side, .96, .055)
tbut(MT, 2, .12, 1.32, .07); tbut(MT, 4, .12, 1.32, .07)
SIGN = shield(Matrix.Translation((-.010, -.435, 1.225)) @ Euler((-.14, 0, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((.60, .50, .43, 1)), 2)
# ------------------------------------------------------------------ the open battlements; a worn keep has lost some, has cracks, arrows and boarded windows
def bt_mer(i, half):
    a = BT.ph + 2 * pi * (i + .5 * half) / 6; p = BT.v(i, .85) if not half else BT.p(i, .5, .85); return frame(p + V((-C(a) * .03, -S(a) * .03, 0)), UP, V((C(a), S(a), 0)))
for i in range(6):
    for hf in (0, 1): U.use('whole' if (i, hf) in ((0, 1), (2, 0), (3, 1), (5, 0)) else 'base'); merlon(bt_mer(i, hf), .066, .17 if hf else .20, .035)
U.use('worn')
for i, hf in ((0, 1), (2, 0), (3, 1), (5, 0)): M = bt_mer(i, hf); T(loft([[M @ V((x, y, z)) for x, z in ((-.066, 0), (.066, 0), (.05, .03), (.0, .055), (-.04, .02))] for y in (-.035, .035)], (True, True), 0), 'plate', .7)
crack(MT, 5, [(.10, 1.30), (.22, 1.14), (.12, 1.02), (.30, .86), (.24, .74)], .022); crack(MT, 1, [(.8, 1.3), (.62, 1.1), (.72, .94), (.5, .7)], .02); crack(FT, 5, [(.75, .90), (.60, .74), (.72, .60), (.5, .42), (.56, .28)], .022); crack(FT, 0, [(.2, .30), (.32, .18), (.24, .08)], .018); crack(BT, 5, [(.15, .68), (.30, .52), (.18, .40), (.34, .22)], .022); crack(BT, 0, [(.7, .78), (.55, .60), (.66, .46), (.5, .30)], .022); crack(BT, 4, [(.6, .7), (.4, .5), (.5, .3)], .02)
for M in (wallM(-1.291, .0, .24, -1), wallM(1.291, -.01, .24, 1), MT.M(1, .5, .98), FT.M(5, .5, .60)):
    for z, r in ((.03, .25), (.10, -.2), (.16, .12)): c = M @ V((0, -.018, z)); X = M.to_3x3() @ V((C(r), 0, S(r))); leaf([c - X * .10, c + X * .10], [.024, .022], .4, M.to_3x3() @ V((0, -1, 0)), 0, 'leather', .6)
for tw, i, u, z in ((MT, 0, .3, .80), (FT, 5, .3, .40), (FT, 0, .75, .84), (BT, 5, .7, .62), (BT, 0, .35, .46)): arrow(tw.p(i, u, z), tw.nrm(i, z), (.1, -.1, .5))
hole(LR2(-1), .55, .55, .10, .20); hole(LR2(1), .35, .6, .09, .18); hole(RR2(-1), .5, .55, .12, .2); hole(RR2(1), .62, .5, .10, .2, False)
U.use('base')
# ------------------------------------------------------------------ the seven kits
SX, FX, KX = V((-.04, .075, 0)), V((-1.03, -1.025, 0)), V((1.01, 1.03, 0)); TOP = SX + V((.02, .02, 2.15))
U.kit(beacons={'at': BC + V((0, 0, .19))}, embers={'at': BZ + V((0, 0, .34))}, spires={'at': SX + V((0, 0, 1.46))}, crowns=[{'at': FX + V((0, 0, 1.2))}, {'at': KX + V((0, 0, .9)), 'r': .2}],
      ridges=[{'pts': [(-1, y, 1.20) for y in (-.18, .14, .48, .82, 1.14)]}, {'pts': [(1, y, 1.16) for y in (-.32, .02, .36)]}], horns=[{'at': HP(s * 1.65, .74), 's': s} for s in (-1, 1)], sign=SIGN,
      arcs=[(SX + V((-.36, -.06, 1.62)), FX + V((.10, .12, 1.72))), (SX + V((.30, -.10, 1.62)), V((.98, -1.03, 1.50))), (TOP, KX + V((-.05, 0, 1.45))), (TOP, V((-1, 1.12, 1.48)))], no_feet=[(0, -.5)])
for o in F.new[n0:]: move(o, (0, 0, -.052))       # the sample stood on a plinth of its own
U.finish()
