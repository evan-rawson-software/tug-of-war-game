"""Chapter of Dawn, Ink Legend: a chapel with the sun coming up out of it: a blue dome in a crown of silver rays, as on the Paladin's shield, over the steep roofs of a nave and its one transept.
On the right the crossing ends in a gable of its own, flush under the dome.
Before its door his great hammer stands head down where it struck the ground, and light breaks out of the cracks. Silver."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_humans import *
U = InkBuilding('h_light'); U.palette(wood=WOOD); U.use('base'); U.door = V((.19, -1.80, 0)); U.door_r = .15
CX, CY = .5, .5; X0, X1 = CX - 1.40, CX + .40       # the ends of the transept and of the crossing
# ------------------------------------------------------------------ nave and transepts: high walls between blades of stone, steep roofs with a prow at each end
hallwalls(CX, -.93, .45, .285, .60, .98); hallwalls(CY, X0, X1, .285, .60, .98, axis='x')
NR = hroof(CX, -.90, .30, .58, 1.12, .365, prow=(.10, 0), rise=(.20, 0), nt=5, ov=.06); keep(F.new[-1], 9)
TR = {}
for s in (-1, 1): TR[s] = hroof(CY, X0 + .03 if s < 0 else CX + .10, CX - .10 if s < 0 else X1 - .02, .58, 1.12, .365, prow=(.09, 0) if s < 0 else (0, .05), rise=(.18, 0) if s < 0 else (0, .10), axis='x', nt=4 if s < 0 else 2, ov=.06); keep(F.new[-1], 9)
ridge(NR, .020); p = NR.P(1, 0, 0); keep(leaf([p + V((0, .10, 0)), p + V((0, -.02, .10)), p + V((0, -.035, .32))], [.030, .042, 0], .6, (1, 0, 0), 0, 'metal', .8), 9)
for s in (-1, 1):
    ridge(TR[s], .020)
p = TR[-1].P(1, 0, 0); keep(leaf([p + V((.10, 0, .0)), p + V((-.02, 0, .10)), p + V((-.035, 0, .30))], [.030, .040, 0], .6, (0, 1, 0), 0, 'metal', .8), 9)
gable_snow((NR(-1), NR(1)), 31, 3, .10, .34, .06, .55); gable_snow((TR[-1](-1), TR[-1](1)), 32, 2, .10, .32, .06, .52)
for sd in (-1, 1): tiles(NR(sd), [(.14, .6), (.55, .66), (.72, .5)]); tiles(TR[-1](sd), [(.12, .55), (.52, .7), (.66, .5)])
def bbut(M, x, H=.62):       # a blade of stone leaning on a wall in the plane of M
    rs = []
    for z, o, k in ((0, .185, 1.25), (.45, .100, 1.05), (.80, .065, .8), (1., .02, .3)): q = V((x, 0, z * H + .02)); rs.append([M @ (q + V((-.055 * k, .02, 0))), M @ (q + V((0, -o, 0))), M @ (q + V((.055 * k, .02, 0)))])
    keep(T(loft(rs, (True, True), 0), 'plate', 1.), 3)
W = {}
for s in (-1, 1):
    M = W[s] = frame((CX + s * .289, -.42, .0), UP, (s, 0, 0)); bs = (-.40, -.02, .36) if s > 0 else (-.36, .02, .40)
    for x in bs[:3]: bbut(M, x) if abs(x) < .5 else None
    for x in ((bs[0] + bs[1]) / 2, (bs[1] + bs[2]) / 2): window(M @ Matrix.Translation((x, -.004, .17)), .068, .37)
    wallstones(M, [(bs[0] + .08, bs[0] + .30, .10)], 3 + s)
for f in (-1, 1):       # the transept, before and behind
    M = frame((X0 + .48, CY + f * .289, 0), UP, (0, f, 0))
    for x in (.02 * f, .38 * f): bbut(M, x)
    for x in (-.20, .20): window(M @ Matrix.Translation((x, -.004, .17)), .072, .37)
    wallstones(M, [(-.28, -.06, .10), (.08, .30, .12)], 6 + f)
def sun_(M, r, n=12, pal='metal', core='glow', ink_=.6):
    """A flat sun on a wall: rays round a lit eye."""
    for i in range(n): a = 2 * pi * i / n; d = V((S(a), 0, C(a))); L = r * (1. if i % 2 == 0 else .74); b = d * r * .40; leaf([M @ (b - V((0, .012, 0))), M @ (b + d * (L - r * .4) * .45 - V((0, .020, 0))), M @ (d * L - V((0, .010, 0)))], [r * .09, r * .12, 0], .4, M.to_3x3() @ V((0, -1, 0)), 0, pal, .4)
    dec(M, [(C(2 * pi * i / 12) * r * .46, S(2 * pi * i / 12) * r * .46) for i in range(12)], pal, .020); dec(M, [(C(2 * pi * i / 12) * r * .36, S(2 * pi * i / 12) * r * .36) for i in range(12)], 'ink', .024); dec(M, [(C(2 * pi * i / 12) * r * .28, S(2 * pi * i / 12) * r * .28) for i in range(12)], core, .028, 1.)
for s in (-1, 1):       # the ends of the transept and the crossing: a sun over a tall light, a banner either side
    M = frame((X0 - .004 if s < 0 else X1 + .004, CY, 0), UP, (s, 0, 0)); sun_(M @ Matrix.Translation((0, 0, .70)), .17); window(M @ Matrix.Translation((0, -.004, .14)), .070, .33)
    for x in (-.19, .19): wbanner(M, x, .60, .055, .38, .02, (2, 4))
    for x in (-.285, .285): fin3(M @ V((x, .02, .02)), M.to_3x3() @ V((0, -1, 0)), .055, .60, .05)
# ------------------------------------------------------------------ the front: door, sun, two needles
GM = frame((CX, -.934, 0), UP, (0, -1, 0)); door(GM @ Matrix.Translation((0, 0, .02)), .125, .46, 'field', 'metal', 2); sun_(GM @ Matrix.Translation((0, 0, .73)), .16); verge(NR, 0, (0, -1, 0)); verge(TR[-1], 0, (-1, 0, 0)); verge(TR[1], 1, (1, 0, 0))
SIGN = shield(place((CX, CY - .475, 1.68), (.50, .42, .34), (-.42, 0, 0)), 1)
for s in (-1, 1):
    fin3((CX + s * .300, -.90, .02), (s * .35, -1, 0), .12, .80, .070); fin3((CX + s * .27, -.86, .02), (s, 0, 0), .15, .66, .060)
    wbanner(GM, s * .205, .74, .062, .56, .02, (3, 5))
# ------------------------------------------------------------------ the apse
AT = Tw([(.03, .46, CX, 1.42), (.30, .39, CX, 1.40), (.66, .375, CX, 1.40)]); AT.skin(cap=(False, False))
for i in (1, 2, 3): window(AT.M(i, .5, .20), .055, .30)
for i in (1, 2, 3, 4): tbut(AT, i, .05, .66, .055)
AR = roof([(.64, .475, CX, 1.40), (.80, .33, CX, 1.38), (1.02, .19, CX, 1.34), (1.36, 0, CX, 1.30)], ink=1.4); keep(F.new[-1], 3); finial(AR.v(0, 1.355), .20, .018, 1); capsnow(AR, 1.35, 1.12, 1.0, 7, 1); edges(AR, .645, 1.02, .015, k=2); [tw_tiles(AR, i, [(.35, .86, .70), (.7, .82, .68)]) for i in (1, 2, 3)]
# ------------------------------------------------------------------ the crossing: the drum, the crown of rays, the dome
DT = Tw([(.86, .475, CX, CY), (1.24, .43, CX, CY), (1.32, .475, CX, CY), (1.37, .475, CX, CY)], 8, -pi / 8 - pi / 2); DT.skin(cap=(False, True))
for i in range(8): window(DT.M(i, .5, 1.06), .046, .17, False)
D8 = lambda r, z, n=16: [V((CX + S(2 * pi * i / n) * r, CY - C(2 * pi * i / n) * r, z)) for i in range(n)]
for i in range(16):       # the rays: eight great ones, eight between; the one over the right edge stands steeper
    a = 2 * pi * i / 16; d = V((S(a), -C(a), 0)); g = i % 2 == 0; L = .56 if g else .34; u = (d + UP * (2.0 if i == 4 else .42 if g else .75)).normalized(); b = V((CX, CY, 1.365)) + d * .40; nn = (UP - u * u.z).normalized()
    keep(leaf([b, b + u * L * .40, b + u * L], [.075, .100 if g else .070, 0], .32, nn, 0, 'metal' if g else 'mark', 1.2), 9)
keep(T(loft([D8(r, z, 16) for r, z in ((.42, 1.36), (.50, 1.365), (.50, 1.43), (.42, 1.45))], closed=True, smooth=0), 'metal', .9), 3)
DOME = [(.425, 1.42), (.435, 1.53), (.395, 1.68), (.30, 1.81), (.17, 1.90), (.12, 1.92)]
dm = keep(T(loft([D8(r, z, 8) for r, z in DOME], (False, True), 0), 'field', 1.7), 9)
for i in range(8): a = 2 * pi * i / 8; d = V((S(a), -C(a), 0)); leaf([V((CX, CY, z)) + d * (r + .004) for r, z in DOME[:-1]], [.024, .024, .020, .016, .011], .9, d + UP * .5, 0, 'metal', .6)
for i in (0, 2, 5, 7): a = 2 * pi * (i + .55) / 8; d = V((S(a), -C(a), 0)); lay([dm], [V((CX, CY, z)) + d * r for r, z in ((.42, 1.50), (.41, 1.60), (.36, 1.71))], .010, n=4)
# the lantern on top: the first light
T(loft([D8(r, z, 8) for r, z in ((.11, 1.90), (.15, 1.92), (.15, 1.95), (.11, 1.96))], (True, True), 0), 'metal', .8); T(loft([D8(r, z, 6) for r, z in ((.050, 1.95), (.075, 2.0), (.075, 2.07), (.045, 2.13))], (True, True), 0), 'glow', .5)
for i in range(4): a = 2 * pi * (i + .5) / 4; d = V((S(a) * .100, -C(a) * .100, 0)); beam(V((CX, CY, 1.94)) + d, V((CX, CY, 2.14)) + d, .013, 'metal', .6)
LR = roof([(2.12, .185, CX, CY), (2.19, .11, CX, CY), (2.29, .045, CX, CY), (2.42, 0, CX, CY)], ink=1.2, lip=.02, under=.03); finial(LR.v(0, 2.415), .13, .015, 2); pennant(LR.v(0, 2.41) + UP * .02, .62, .075, WIND, .06, .05, 10)
# ------------------------------------------------------------------ the hammer, and the ground it broke
HP_ = V((CX + .10, -1.43, 0)); T(loft([[HP_ + V((S(2 * pi * i / 8 + .39) * r, -C(2 * pi * i / 8 + .39) * r, z)) for i in range(8)] for r, z in ((.385, .0), (.365, .055), (.34, .062))], (False, True), 0), 'stone', 1.1)
raw([HP_ + V((S(2 * pi * i / 14) * r, -C(2 * pi * i / 14) * r, .066)) for i, r in enumerate((.27, .19, .25, .20, .28, .18, .26, .20, .25, .19, .28, .20, .24, .18))], [tuple(range(14))], 'ink', 0., 0., UP)
for i, (a, L) in enumerate(((.4, .32), (1.3, .33), (2.2, .31), (3.1, .33), (4.0, .32), (4.8, .33), (5.7, .32))): d = V((S(a), -C(a), 0)); e_ = V((C(a), S(a), 0)); rib([(HP_ + d * .10 + UP * .070, UP), (HP_ + d * .20 + e_ * .02 + UP * .070, UP), (HP_ + d * L * .82 - e_ * .012 + UP * .070, UP), (HP_ + d * L + UP * .070, UP)], .016, 'glow', 1., ends=(1, 0))
AX = V((.05, .10, 1)).normalized(); HF = frame(HP_ + UP * .03, AX, V((-.32, -1, 0))); HK = 1.42; HF = HF @ Matrix.Diagonal((HK, HK, HK * .98, 1)); hb = lambda x, y, z: HF @ V((x, y, z))
for s in (-1, 1):       # two faces and a waist
    keep(T(loft([[hb(s * x, y * w, .165 + z * h) for y, z in ((-1, -.62), (-.62, -1), (.62, -1), (1, -.62), (1, .62), (.62, 1), (-.62, 1), (-1, .62))] for x, w, h in ((.045, .088, .095), (.125, .098, .110), (.145, .125, .140), (.225, .125, .140), (.240, .105, .118))], (True, True), 0), 'steel', 1.3), 3)
    T(loft([[hb(s * x, y * .132, .165 + z * .147) for y, z in ((-1, -.62), (-.62, -1), (.62, -1), (1, -.62), (1, .62), (.62, 1), (-.62, 1), (-1, .62))] for x in (.158, .185)], (True, True), 0), 'metal', .7)
keep(T(loft([[hb(x * .07, y * .108, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (.05, .285)], (True, True), 0), 'metal', 1.), 9)
for f in (-1, 1): sun_(HF @ Matrix.Translation((0, f * .100, .165)) @ Matrix.Rotation(0 if f < 0 else pi, 4, 'Z'), .085, 8, 'mark')
keep(pole(hb(0, 0, .28), hb(0, 0, 1.06), .050, .042, 'leather', 1.1, 6), 3)
for z, r, h in ((.29, .056, .06), (.52, .044, .035), (.76, .042, .035), (1.02, .046, .05)): T(loft([[hb(*q) for q in ring((0, 0, z + dz), k, None, 6)] for dz, k in ((0, r * .8), (h * .3, r), (h * .7, r), (h, r * .8))], smooth=0), 'metal', .6)
keep(leaf([hb(0, 0, 1.05), hb(0, 0, 1.10), hb(0, 0, 1.24)], [.044, .066, 0], .9, (0, -1, 0), 0, 'metal', .9), 9); pennant(hb(0, 0, .985), .52, .090, (.9, .35, 0), .16, .05, 9)
for x, y, rx, ry, h, a in ((-.40, -.55, .07, .13, .06, 0), (.42, -.18, .05, .12, .05, 0), (-1.42, .92, .06, .06, .04, 0), (-.80, .06, .14, .05, .05, 0), (-.36, 1.78, .09, .10, .05, 0)): drift(CX + x, y, rx, ry, h, a, seed=int(abs(x * 77 + y * 31)))
# ------------------------------------------------------------------ wear
U.use('worn')
crack(DT, 7, [(.3, 1.34), (.5, 1.24), (.35, 1.12), (.6, 1.0)], .018); crack(DT, 0, [(.7, 1.32), (.5, 1.20), (.65, 1.04)], .018); lay([dm], [V((CX + .12, CY - .39, 1.56)), V((CX + .19, CY - .32, 1.67)), V((CX + .12, CY - .27, 1.76)), V((CX + .15, CY - .16, 1.85))], .016)
hole(NR(1), .60, .55, .08, .2); hole(TR[-1](-1), .55, .6, .07, .2); arrow(NR(-1)(.5, .5)[0], NR(-1)(.5, .5)[1], (0, -.2, .3)); arrow(TR[-1](-1)(.3, .3)[0], TR[-1](-1)(.3, .3)[1], (0, -.2, .3)); arrow(hb(0, -.02, .66), (-.4, -1, .3), (0, 0, .2))
U.use('base')
U.kit(beacons={'at': HP_ + UP * .11, 'k': .95}, spires={'at': (CX, CY, 1.48), 'r': .70, 'k': .66}, crowns=[{'at': (CX, 1.40, .84), 'r': .36, 'k': .62}] ,
      ridges=[{'pts': [tuple(NR.P(1, t, 0)) for t in (.18, .44, .70)], 'k': .60}] + [{'pts': [tuple(TR[-1].P(1, t, 0)) for t in (.20, .52)], 'k': .60}], horns=[{'at': (CX + s * .16, -.95, .34), 's': s, 'k': .7} for s in (-1, 1)], sign=SIGN,
      arcs=[(V((CX, CY, 2.3)), V((CX - 1.2, CY, 1.3))), (V((CX, CY, 2.3)), V((CX, 1.34, 1.3))), (V((CX, CY - .1, 2.2)), hb(0, 0, 1.15))], no_feet=[tuple(HP_.xy)])
small(.09); standard(U)
U.finish(light=2600)
