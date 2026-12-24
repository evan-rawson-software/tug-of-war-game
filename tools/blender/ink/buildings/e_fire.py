"""Sunfire Circle, Ink Legend (Bronze): the Flame Adept's staff grown as big as a house. A great crescent stands in an opened flower of the team's petals and cradles the fire;
behind it the same flower in bud, twisted like a flame, is the adepts' tower, and a leaf of a roof runs from it round the back of the circle, licks of flame along its ridge."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_elves import *
U = elf_building('e_fire'); U.door = V((-1.27, -.78, 0)); U.guard = .80
FC = V((-.42, -.46, 0))
# ------------------------------------------------------------------ the circle: a round step, the open flower, the crescent
T(loft([ring(FC + UP * z, r, r * .98, 12, phase=.26) for z, r in ((0, .52), (.045, .50), (.055, .47))], (True, True), 0), 'own', 1.1)
for i in range(9): a = 2 * pi * i / 9 + .1; rib([(FC + polar(a + .02 * (i % 2)) * r + UP * .059, UP) for r in (.24, .33, .46)], .006, 'joint', .3)
T(loft([ring(FC + UP * z, r, r, 9) for z, r in ((.05, .20), (.16, .12), (.30, .15), (.42, .25))], (True, True), 0), 'own', 1.)
for i in range(7):
    a = 2 * pi * i / 7 + .28; d = polar(a); petal(FC + d * .15 + UP * .06, d, .52, .235, .20, .27, 'field', 'field', 'metal', ink=1.4, ribw=.020, root_=.32)
for i in range(7):
    a = 2 * pi * (i + .5) / 7 + .28; d = polar(a); petal(FC + d * .19 + UP * .05, d, .20, .10, .12, .16, 'own', 'hide', None, ink=.9, nu=2, nv=5)
CN = V((.42, -1, .22)).normalized(); CC = FC + V((.0, .06, 1.05)); cr = crescent(CC, .64, CN, .235, .080, span=4.7, n=18, ink=1.5, rim='own')
for t, s in ((.08, -1), (.92, 1)): p = cr(t, .0); e = (p - CC).normalized(); leaf([p - e * .05, p + e * .09 + UP * .04, p + e * .16 + UP * .24], [.045, .055, 0], .5, CN, 6, 'metal', .8)
x_ = UP.cross(CN).normalized()
for s in (-1, 1): leaf([FC + UP * .26 + x_ * s * .05, cr(.5 + s * .16, .02) + CN * .02, cr(.5 + s * .29, .06) + CN * .02, cr(.5 + s * .33, .20)], [.055, .065, .05, 0], .7, CN, 8, 'wood', 1.)      # the wood that holds it
# ------------------------------------------------------------------ the bud
TT = trunk([(1.0, .50, 0), (1.0, .50, .10), (1.0, .52, .45), (1.0, .53, .90)], [.45, .36, .275, .32], 6, .12, .25, ph=-pi / 2, steps=7)
B = bud([(.78, .47, 1.0, .53), (.92, .37, 1.0, .53), (1.18, .28, 1.02, .53), (1.48, .13, .97, .53), (1.84, 0, .86, .52)], 6, twist=1.25, ribs='metal', drop=.14, dent=.16)
def TM(a, z): t = z / .90; p, n = TT(a, t); n = V((n.x, n.y, 0)).normalized(); return frame(p, UP, n)
for a in (.5, 1.5, 2.5, 5.5): leafwin(TM(a, .30), .050, .25)
for a in (0, 1, 2, 3, 5): d = polar(pi / 3 * a); root(V((1.0, .5, .10)) + d * .30, d, .15, .055, .14, .1, 'wood')
for a in range(6): d = polar(pi / 3 * a + .1); leaf([V((1.0, .51, .10)) + d * .345, V((1.0, .52, .40)) + d * .285, V((1.0, .53, .66)) + d * .31, V((1.0, .53, .80)) + d * .37], [.030, .024, .024, .034], .8, d, 6, 'wood', .8)
finial(B.top - UP * .02, .16, .020, 1)
# ------------------------------------------------------------------ the leaf that runs round the back
P = [(.86, .55, 1.08), (.45, .59, 1.00), (.05, .55, .92), (-.26, .46, .99), (-.54, .34, 1.24)]
R1 = leafroof(P, [.34, .40, .42, .27, 0], [.64, .58, .54, .66, 1.20], lobes=4, depth=.24, flip=.05)
W1 = livewall([(.80, .55), (.40, .58), (.05, .535), (-.22, .46)], [.29, .31, .30, .18], [.68, .64, .62, .72], n=6)
W1.stems(-1, (.02, .27, .70, .97), w=.034); W1.stems(1, (.03, .36, .66, .97), w=.034)
for t, k in ((.30, .9), (.47, 1.1), (.64, 1.), (.80, .8)): p, d = R1.c(t); d.z = 0; keep(leaf([p - UP * .03, p + d * .02 + UP * .13 * k, p + d * .13 + UP * .24 * k, p + d * .15 + UP * .42 * k], [.055 * k, .075 * k, .05 * k, 0], .3, d.cross(UP), 7, 'field', 1., 60), 1.6)
FR = -1 if W1.p(-1, .5, .3).y < W1.p(1, .5, .3).y else 1; BKs = -FR       # which side of the hall looks to the front
leafdoor(W1.M(FR, .48, 0), .115, .44); leafwin(W1.M(FR, .84, .20), .045, .22); leafwin(W1.M(BKs, .50, .22), .05, .24); leafwin(W1.M(BKs, .18, .22), .05, .24); leafwin(W1.M(BKs, .82, .22), .042, .22)
W1.grain(FR, [(.62, .08, .34), (.30, .20, .46), (.92, .06, .3)], 3); W1.grain(BKs, [(.10, .1, .4), (.42, .05, .3), (.60, .3, .55), (.9, .1, .4)], 4)
dp = W1.M(FR, .48, 0); dn = dp.to_3x3() @ V((0, -1, 0)); dx = dp.to_3x3() @ XX
for k, (o, w, h) in enumerate(((.13, .20, .07), (.24, .26, .035))): c = dp.translation + dn * o; T(loft([[c + dx * a * w * q + dn * b * .075 * q + UP * z for a, b in ((-1, -1), (-.75, 1), (.75, 1), (1, -1))] for z, q in ((0, 1.04), (h, .97))], (True, True), 0), 'own', .8)
cloth(TM(4.52, .72), .085, .52, .05)
cloth(TM(1.0, .70) @ Matrix.Translation((0, -.05, 0)), .080, .50, .05)
# ------------------------------------------------------------------ lesser staffs round the circle, each with its spark
EM = []
for x, y, h, n in ((.13, -.84, .60, (.3, -1, .1)), (.36, -.22, .72, (.5, -1, .1)), (-1.22, -.16, .74, (-.2, -1, .1))):
    b = V((x, y, 0)); t = b + V((.02, .0, h)); T(tube([b, b + V((.012, .0, h * .5)), t], [.034, .020, .017], 5, 4, smooth=0), 'wood', .8); root(b + UP * .02, (.6, -.8, 0), .11, .028, .05, 0, 'wood', .6); root(b + UP * .02, (-.8, -.4, 0), .10, .026, .05, 0, 'wood', .6)
    crescent(t + UP * .105, .125, n, .050, .022, span=4.5, n=10, ink=.9); T(loft([ring(t + UP * z, r, None, 6) for z, r in ((-.03, .016), (.005, .045), (.02, .03))], (True, True), 0), 'metal', .6); EM.append({'at': t + UP * .02, 'k': .85})
# ------------------------------------------------------------------ what lies about
fern((-1.36, -.36, 0), 5, .20, .030, 1); fern((.34, -.60, 0), 4, .15, .028, 2); fern((-.40, .84, 0), 5, .20, .03, 3); fern((1.38, .92, 0), 5, .2, .03, 4); fern((1.40, .10, 0), 5, .18, .03, 5); fern((-.92, -.10, 0), 4, .16, .026, 6)
drift(-.02, -.90, .13, .06, .05, .2, seed=2); drift(-1.05, -.22, .14, .08, .05, .5, seed=4); drift(.55, .90, .18, .08, .06, 0, seed=6); drift(1.36, .34, .08, .16, .06, 0, seed=8)
litter(R1, FR, .42, .80, .10, .42, 3, 1); litter(R1, BKs, .22, .66, .14, .48, 3, 2); budcap(B, .72, .58, 6, 3)
U.use('worn')
wallcrack(W1.surf(FR), [(.30, .56), (.34, .42), (.30, .30), (.36, .14)]); wallcrack(W1.surf(BKs), [(.68, .56), (.72, .42), (.66, .30), (.70, .12)])
hole(R1.fn(FR), .52, .60, .07, .17); hole(R1.fn(BKs), .40, .62, .08, .18); p, n = TT(5.3, .5); arrow(p, n, (.1, -.1, .5)); p, n = TT(1.2, .6); arrow(p, n, (.1, -.1, .5)); arrow(cr(.30), CN, (.2, 0, .5))
U.use('base'); tuck_in(U)
U.kit(beacons={'at': cr(.5, 0) + UP * .06, 'k': 1.05}, embers=EM, spires={'at': (1.0, .53, 1.0), 'r': .33, 'k': .72}, crowns=None, ridges=[{'pts': [R1.P(1, t, 0) for t in (.38, .55, .72)], 'k': .6}],
      horns=[{'at': W1.M(FR, .48, .42) @ V((s * .15, -.03, 0)), 's': s, 'k': .8} for s in (-1, 1)], sign=None, arcs=[(cr(.05), B.top), (cr(.95), V((.45, .59, 1.1)))], no_feet=[(.05, -.95)])
U.finish()
