"""Ember Range, Ink Legend: the archer himself, in stone. A tower under his great blue hood, two eyes in its shadow, looks down a long lane;
beside it his longbow lies drawn on the shooting stand, a burning arrow on the string, and at the far end stands the target. Bronze."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_humans import *
U = InkBuilding('h_fire'); U.palette(wood=WOOD); U.use('base'); U.door = V((-.80, -1.835, 0)); U.door_r = .12
HX, HY, DZ = .465, -1.445, .14
# ------------------------------------------------------------------ the hooded tower
HT = Tw([(.03, .415, HX, HY), (.36, .325, HX, HY), (1.12, .285, HX, HY)]); HT.skin(cap=(False, True))
stones(HT, 5, [(.22, .1, .6), (.46, .4, 1.)], 3); stones(HT, 0, [(.30, .2, .9)], 4); stones(HT, 1, [(.24, .1, .7), (.44, .4, 1.)], 5); stones(HT, 2, [(.32, .2, .8)], 6); stones(HT, 3, [(.4, .2, .8)], 7)
for i in (1, 5, 2, 4): tbut(HT, i, .06, .56, .05)
def mantle(z0, z1, r0, r1, n, dag, seed, pal='field', ink=1.3, front=0.):
    """A shoulder cape round the tower, its hem cut in long points."""
    def fn(u, v):
        a = u * 2 * pi; k = u * n; t = abs((k % 1) * 2 - 1); z = mix(z0, z1, v ** .8) - dag * (1 - t) * v ** 3 + .02 * S(a * 2 + seed) * v; r = mix(r0, r1, v ** .65); return V((HX + S(a) * r, HY - C(a) * r - front * v * max(0, C(a)), z))
    return sheet(fn, n * 2, 3, .016, pal, 'ink', ink, 30, True, ref=(HX, HY, z1))
mantle(1.16, .87, .26, .475, 9, .19, 1)
def zz(u):       # the cream zigzag round the hem, as on the archer's own cape
    a = u * 2 * pi; t = abs(((u * 9) % 1) * 2 - 1); r = .480; return V((HX + S(a) * r * .985, HY - C(a) * r * .985, .90 - .135 * (1 - t) + .02 * S(a * 2 + 1)))
P = [zz(i / 18) for i in range(19)]; vs = []; 
for p in P: d = V((p.x - HX, p.y - HY, .5)).normalized(); vs += [p + d * .012 + UP * .050 - V((d.x, d.y, 0)) * .022, p + d * .012 + UP * .018 - V((d.x, d.y, 0)) * .006]
raw(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(18)], 'mark', 0., 0., lambda c: c - V((HX, HY, c.z)))
# the hood: arches one behind the other, from the open face to the drooping tip
def arch(y, w, z0, zt, zb, lean=0., k=1.):
    c = V((HX, HY + y, DZ)); Q = [(-.70, 0), (-.98, .30), (-.88, .58), (-.48, .82), (0, 1.), (.48, .82), (.88, .58), (.98, .30), (.70, 0)]; return [c + V((x * w * k, lean * (1 - q) - .0, mix(z0, zt, q))) for x, q in Q] + [c + V((0, 0, zb))]
A = [arch(-.34, .27, .93, 1.55, .90, .08), arch(-.455, .325, .84, 1.72, .80, .11), arch(-.38, .378, .82, 1.85, .82, .10), arch(-.16, .405, .84, 1.89, .86, .05), arch(.09, .375, .86, 1.76, .88), arch(.27, .265, .90, 1.52, .92), arch(.38, .13, 1.00, 1.30, .98), arch(.44, .02, 1.10, 1.16, 1.10)]
o_ = hood = loft([A[0]] + A[1:], (True, True), 40); T(hood, 'field', 1.6, back=('ink', lambda p: all(min((o_.data.vertices[i].co - q).length for q in A[0]) < 1e-3 or min((o_.data.vertices[i].co - q).length for q in A[1]) < 1e-3 for i in p.vertices) and p.normal.y < .2 or len(p.vertices) == 10 and p.normal.y < -.5)); keep(hood, 3)
T(loft([[a.lerp(V((HX, a.y, 1.18 + DZ)), -.02) + V((0, dy, 0)) if s else a.lerp(V((HX, a.y, 1.18 + DZ)), .10) + V((0, dy, 0)) for s, dy in ((0, .02), (0, -.022), (1, -.022), (1, .02))] for a in A[1][:9]], (True, True), 25), 'metal', .8)      # its copper edge
for s in (-1, 1): leaf([(HX + s * .045, HY - .345, 1.185 + DZ), (HX + s * .125, HY - .365, 1.225 + DZ), (HX + s * .225, HY - .375, 1.30 + DZ)], [.004, .038, .002], .35, (s * .25, -1, 0), 0, 'glow', 0)
# its tail hangs down behind and blows away with the wind
def tail(u, v):
    P = TL[min(int(v * 24), 24)]; w = mix(.10, .002, v ** 1.5); a = u * 2 * pi; return P + V((C(a) * w, S(a) * w * .35, S(a) * w * .8))
TL = spline([V((HX, HY + .02, 1.76 + DZ)), V((HX + .02, HY + .30, 1.80 + DZ)), V((HX + .08, HY + .50, 1.56 + DZ)), V((HX + .10, HY + .53, 1.20 + DZ)), V((HX + .20, HY + .56, .94 + DZ)), V((HX + .34, HY + .57, .86 + DZ))], 25)
keep(T(tube(TL[::3], [.13, .12, .105, .09, .08, .07, .055, .035, 0], 6, 17, flat=.6, smooth=40), 'field', 1.2), 3)
band_ = TL[15]; T(tube([TL[14], TL[16]], [.085, .080], 6, 2, flat=.75), 'metal', .5)
for s in (-1, 1):
    for q in (((-.33, 1.62, .25), (-.10, 1.66, .28), (.14, 1.50, .27)), ((-.30, 1.36, .39), (-.02, 1.38, .41), (.20, 1.22, .34)), ((-.32, 1.06, .38), (-.10, 1.02, .40), (.10, 1.12, .38)), ((.02, 1.80, .12), (.18, 1.60, .20), (.27, 1.34, .24))): lay(hood, [(HX + s * x, HY + y, z + DZ) for y, z, x in q], .010)
# the tower's face below: a lit loop, a door to the yard, the house's shield
window(HT.M(1, .5, .30), .036, .17); window(HT.M(3, .5, .30), .036, .17); window(HT.M(5, .45, .34), .034, .15)
SIGN = shield(place((HX, HY - .405, .50), (.46, .40, .34), (-.16, 0, 0)), 0)
# ------------------------------------------------------------------ the shooting stand
SX, SY = -.50, -1.28
oblong((SX, SY, .03), .39, .27, .60, k=(1.10, .98, .94)); 
for M, rows, sd in ((frame((SX, SY - .285, .03), UP, (0, -1, 0)), [(-.05, .20, .30), (.02, .30, .46)], 1), (frame((SX - .39, SY, .03), UP, (-1, 0, 0)), [(-.18, .1, .24), (-.05, .2, .42)], 2)): wallstones(M, rows, sd)
door(frame((SX + .16, SY - .292, .04), V((0, .10, 1)), (0, -1, 0)), .085, .34)
oblong((SX, SY, .62), .47, .345, .075, 'wood', 1.1, (1., 1.02, 1.), .02)
for x in (-.42, -.14, .14, .42): board((SX + x, SY - .36, .60), (SX + x * .86, SY - .27, .42), .022, (0, -1, 0), 'wood', .5)
def valance(u, v): k = u * 7; t = abs((k % 1) * 2 - 1); return V((SX + mix(-.47, .44, u), SY - .362 - .022 * v - .012 * S(u * 9) * v, .685 - v * (.085 + .085 * (1 - t))))
sheet(valance, 14, 2, .012, 'field', 'ink', 1., 30, ref=(SX, SY, .6))
def valance2(u, v): k = u * 5; t = abs((k % 1) * 2 - 1); return V((SX - .478 - .020 * v, SY + mix(.34, -.34, u), .685 - v * (.085 + .085 * (1 - t))))
sheet(valance2, 10, 2, .012, 'field', 'ink', 1., 30, ref=(SX, SY, .6))
for x in (-.30, -.15, .0, .15, .30): dec(frame((SX + x, SY - .33, .696), (0, 1, 0), (0, 0, 1)), [(-.005, 0), (.005, .02), (.004, .62), (-.004, .60)], 'ink', .003)
for x, y in ((-.41, -.28), (.41, -.28), (-.41, .28), (.41, .28)): merlon(frame((SX + x, SY + y, .69), UP, (0, -1, 0)), .062, .17, .055)
# the great bow, drawn, on its mount; the arrow lies along the lane
G = V((SX, SY + .30, 1.02)); AX = V((0, 1, .10)).normalized(); NK = G - AX * .66; ZA = V((0, -.10, 1))
T(loft([ring((SX, SY + .02, .68), .13, .13, 6), ring((SX, SY + .02, .80), .06, .06, 6), ring((SX, SY + .02, .94), .055, .055, 6), ring((SX, SY + .02, 1.0), .09, .16, 6)], smooth=0), 'metal', .8)
T(loft([[G + AX * a + V((x, 0, 0)) + ZA * z for x, z in ((-w, -.02), (-w, -.09), (0, -.12), (w, -.09), (w, -.02))] for a, w in ((-.70, .045), (-.1, .055), (.06, .04))], smooth=0), 'wood', .9)
tips = []
for s in (-1, 1):
    B = [G + V((s * x, 0, 0)) + AX * a + ZA * z for x, a, z in ((0, .02, 0), (.16, .05, .01), (.36, -.06, .03), (.50, -.25, .05), (.575, -.30, .06), (.63, -.255, .075))]; keep(leaf(B, [.060, .072, .064, .048, .036, 0], .85, ZA, 13, 'wood', 1.2, 50), 3); tips.append(B[4])
    for k in (.20, .42): p = G + V((s * k, 0, 0)) + AX * (.045 if k < .3 else -.13) + ZA * .02; d = V((s, -.15 if k < .3 else -1.1, 0)).normalized(); leaf([p - d * .022, p + d * .022], [.080, .076], .95, ZA, 0, 'metal', .5)
    leaf([B[4] - AX * .01, NK], [.008, .008], .9, ZA, 0, 'mark', .4)
leaf([G + V((-.085, .02, 0)), G + V((.085, .02, 0))], [.084, .084], .95, ZA, 0, 'field', .7)
TIP = G + AX * .52; pole(NK - AX * .04, TIP, .025, .025, 'leather', .7)
keep(leaf([TIP - AX * .05, TIP + AX * .02, TIP + AX * .22], [.03, .092, 0], .35, ZA, 0, 'steel', .9), 2)
for k in range(3): a = 2 * pi * k / 3 + pi / 2; m = V((C(a), 0, 0)) + ZA * S(a); leaf([NK + m * .035 + AX * .00, NK + m * .10 + AX * .02, NK + m * .022 + AX * .24], [.02, .034, 0], .25, AX.cross(m), 0, 'field' if k != 1 else 'mark', .5)
# ------------------------------------------------------------------ the lane: a long roofed stand on the left, a low wall on the right, distance marks between
raw([V((x, y, .006)) for x, y in ((-.62, -.92), (-.16, -.92), (-.13, 1.20), (-.62, 1.20))], [(0, 1, 2, 3)], 'dirt', 0., 0., UP)
for y in (-.55, .0, .55): dec(Matrix.Translation((-.385, y, .008)) @ Matrix.Rotation(-pi / 2, 4, 'X'), [(-.21, -.018), (.21, -.014), (.21, .014), (-.21, .018)], 'mark', .002)
wall([(-.105, y, .02) for y in (-.95, -.4, .15, .7, 1.12)], .075, .050, [.34, .30, .33, .29, .32]); coping([(-.095, y, z) for y, z in ((-.97, .355), (-.4, .315), (.15, .345), (.7, .305), (1.13, .335))], .072, .05, 'stone', .7)
wallstones(wallM(-.030, -.4, .05, 1), [(-.4, -.05, .10), (.2, .5, .16), (.8, 1.2, .10)], 11); wallstones(wallM(-.158, -.4, .05, -1), [(-1.2, -.8, .12), (-.4, .0, .15)], 12)
for y in (-.68, -.12, .42, .92): fin3((-.05, y, .02), (1, 0, 0), .040, .30, .04)
GX = -.795
wall([(-.925, y, .02) for y in (-.98, -.2, .5, 1.15)], .055, .040, .52)
wallstones(wallM(-.972, 0, .05, -1), [(-.9, -.55, .18), (-.2, .15, .30), (.4, .8, .16), (.0, .3, .10)], 13)
for y in (-.62, .08, .72): window(wallM(-.968, y, .20, -1), .036, .17)
for y in (-.27, .40, 1.02): fin3((-.945, y, .02), (-1, 0, 0), .045, .46, .045)
for y in (-.90, -.38, .14, .66, 1.12): post((-.655, y, .02), .50, .024, lean=(.0, .012))
GR = hroof(GX, -.92, 1.08, .50, .92, .235, prow=(.04, .16), rise=(.02, .16), ov=.06, nt=5)
T(loft([[V((GX + x, y, z)) for x, z in ((-.17, .50), (.13, .50), (0, .80))] for y in (-.90, 1.06)], smooth=0), 'ink', 0.)
tiles(GR(1), [(.14, .5), (.30, .66), (.46, .45), (.60, .7), (.80, .55)]); tiles(GR(-1), [(.2, .6), (.42, .72), (.64, .5), (.85, .66)]); gable_snow((GR(-1), GR(1)), 5, 5, .10, .34, .30, .97); ridge(GR, .017)
for t in (.10, .36, .62, .88): p = GR.P(1, t, 1); board(p + V((-.03, 0, -.01)), V((-.655, p.y, .36)), .016, (0, -1, 0), 'wood', .4)
for y, z in ((-.64, 0), (-.12, 0), (.40, 0)): board((-.66, y - .15, .33), (-.66, y + .20, .335), .022, (1, 0, 0), 'wood', .5)
for i, y in enumerate((-.60, -.50, .42, .50, .58)): leaf([V((-.70, y, .06)), V((-.675, y + .02, .38))], [.010, .010], .9, (1, 0, 0), 0, 'leather', .4); leaf([V((-.678, y + .016, .34)), V((-.675, y + .02, .38)), V((-.672, y + .02, .45))], [.012, .026, .010], .3, (1, 0, 0), 0, 'field', .4)
# ------------------------------------------------------------------ the target, and the great brazier over it
TM = frame((-.46, 1.36, .70), V((0, .22, 1)), (0, -1, .22)); keep(disc(TM, .44, .055, [(.95, 'mark', 0.), (.76, 'field', 0.), (.55, 'mark', 0.), (.34, 'metal', 0.), (.17, 'glow', 1.)], 18, 1.4), 2)
for x, z, t in ((-.16, .13, .2), (.10, -.18, -.1), (.02, .05, .05), (.22, .16, .1)): p = TM @ V((x, -.06, z)); d = V((t, -1, .16)).normalized(); pole(p, p + d * .30, .012, .012, 'leather', .5, 4); [leaf([p + d * .20 + m * .012, p + d * .25 + m * .034, p + d * .33 + m * .02], [.006, .022, .010], .3, d.cross(m), 0, 'field' if m.x < 0 else 'mark', .4) for m in (V((1, 0, .5)).normalized(), V((-1, 0, .5)).normalized())]
for s in (-1, 1): 
    board((-.46 + s * .37, 1.22, .02), (-.46 + s * .25, 1.60, 1.22), .040, (s * .3, -1, 0), 'wood', .9, .8); board((-.46 + s * .36, 1.84, .02), (-.46 + s * .22, 1.58, 1.16), .034, (s, 0, 0), 'wood', .8, .8)
    leaf([V((-.46 + s * .19, 1.60, 1.10)), V((-.46 + s * .31, 1.60, 1.24)), V((-.46 + s * .30, 1.60, 1.52))], [.04, .036, 0], .6, (0, -1, 0), 7, 'metal', .8)
board((-.88, 1.46, .16), (-.04, 1.46, .16), .036, (0, -1, 0), 'wood', .8, .8); board((-.80, 1.74, .30), (-.18, 1.70, .86), .026, (0, 1, 0), 'wood', .6); board((-.12, 1.74, .30), (-.74, 1.70, .86), .026, (0, 1, 0), 'wood', .6)
BC = V((-.46, 1.60, 1.24)); bowl(BC - UP * .12, .20, .17)
for x, y, rx, ry, h, a in ((-.19, 1.72, .15, .12, .09, .3), (-.84, 1.70, .13, .16, .08, 0), (.86, -1.16, .12, .11, .07, 0), (.16, -1.14, .12, .08, .06, .3)): drift(x, y, rx, ry, h, a, seed=int(abs(x * 77 + y * 31)))
# the brazier where the arrows are lit
flagpole((-.93, -.965, .02), 1.40, .55, .085, WIND, .017)
BZ = V((-.16, -1.78, 0)); T(loft([ring(BZ + UP * z, r, None, 5) for z, r in ((.0, .06), (.05, .03), (.26, .024))], smooth=0), 'metal', .7); bowl(BZ + UP * .25, .085, .085, ink=.7, n=6)
# ------------------------------------------------------------------ wear
U.use('worn')
crack(HT, 5, [(.8, .62), (.6, .48), (.72, .34), (.5, .2)], .02); crack(HT, 1, [(.2, .60), (.42, .44), (.3, .3), (.5, .16)], .02)
hole(GR(1), .45, .5, .07, .24); hole(GR(-1), .7, .5, .07, .22); arrow((HX - .38, HY - .1, 1.30), (-1, -.2, .3), (0, -.2, .3)); arrow((-.6, .3, .80), (.6, -.3, 1), (.1, -.1, .2)); arrow((HX + .30, HY - .16, .9), (1, -.4, .5), (0, -.2, .3))
U.use('base')
k = .8
U.kit(beacons={'at': BC + V((0, 0, .04)), 'k': .86}, embers=[{'at': TIP + AX * .10 + UP * .02, 'k': 1.0, 'rot': (-.9, 0, 0)}, {'at': BZ + UP * .32}], spires={'at': (HX, HY + .02, 1.50), 'r': .60, 'k': .64},
      crowns=[{'at': (HX, HY, .98), 'k': .55, 'r': .60}], ridges=[{'pts': [tuple(GR.P(1, t, 0)) for t in (.16, .36, .56, .76, .94)], 'k': .55}], horns=[{'at': (-.46 + s * .40, 1.40, .86), 's': s, 'k': .8} for s in (-1, 1)], sign=SIGN,
      arcs=[(BC + UP * .4, V((HX, HY, 1.95))), (V((HX, HY, 1.9)), TIP)], no_feet=[(-.16, -1.8)])
small(.09); standard(U)
U.finish()
