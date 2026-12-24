"""Pikeyard, Ink Legend: the pikeman himself, dug in. His helmet, prowed like a boat under a tall blue comb, is the tower's roof, two eyes glow in its shadow, the slashed sleeves are the barracks' roofs either side,
and behind him his company's great pikes stand open like a fan. Bronze."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_humans import *
U = InkBuilding('h_earth'); U.palette(wood=WOOD); U.use('base'); U.door = V((-1.27, -.315, 0)); U.door_r = .145
# ------------------------------------------------------------------ the fan of pikes
FC = V((0, .37, .30))
for i, (a, L, y) in enumerate(((-61, 1.50, -.02), (-42, 1.56, .04), (-22, 1.55, -.03), (0, 1.62, .03), (22, 1.55, -.03), (42, 1.56, .04), (61, 1.50, -.02))):
    a = math.radians(a); d = V((S(a), y, C(a))); pike(FC + d * .10, d, L - .10, .025, .31, .058, True, (0, -1, .15), (.46 if i in (1, 5) else 0))
# ------------------------------------------------------------------ the tower: a face in the shadow of the brim
TX, TY = 0., -.005
TT = Tw([(.03, .455, TX, TY), (.30, .365, TX, TY), (.56, .33, TX, TY), (.66, .30, TX, TY)]); TT.skin(cap=(False, True))
stones(TT, 5, [(.20, .05, .55), (.44, .3, .9)], 3); stones(TT, 0, [(.24, .45, 1.), (.50, .5, 1.)], 4); stones(TT, 1, [(.3, .2, .9)], 5); stones(TT, 4, [(.34, .1, .8)], 6); stones(TT, 2, [(.26, .1, .7), (.48, .4, .9)], 7); stones(TT, 3, [(.4, .2, .9)], 8)
for i in (1, 5, 2, 4): tbut(TT, i, .05, .54, .055)
keep(skirt((TX, TY, 0), .735, .56, .22, .465, 8, .15, ink=1.4, seed=1., wave=.0), 9)       # his collar
HY_ = TY - .02
T(loft([kr((TX, HY_, z), rx, yf, yb, k, 12) for z, rx, yf, yb, k in ((.66, .20, .20, .20, .02), (.76, .235, .25, .24, .04), (1.0, .27, .27, .27, .04), (1.12, .27, .27, .27, .03))], smooth=30), 'ink', .9)
for s in (-1, 1):       # eyes, cheek plates, the nose bar
    n = V((s * .45, -1, 0)); q = lambda x, z, o=.0: V((TX + s * x, HY_ - .305 + x * x * 1.9 - o, z)); keep(leaf([q(.032, .885, .012), q(.11, .915, .016), q(.215, .985, .014)], [.004, .042, .002], .3, n, 0, 'glow', 0), 9)
    keep(leaf([q(.225, 1.08, .0), q(.235, .92, .02), q(.185, .79, .045), q(.105, .675, .05)], [.055, .060, .062, .0], .42, (s * .75, -1, 0), 0, 'steel', 1.), 9); T(ball(.020, q(.232, .93, .055), 1, 6, 4, 0), 'metal', .3)
    leaf([V((TX + s * .27, HY_ + .04, 1.08)), V((TX + s * .272, HY_ + .06, .90)), V((TX + s * .24, HY_ + .05, .74))], [.10, .085, .03], .3, (s, 0, 0), 0, 'steel', .9)
keep(leaf([V((0, HY_ - .325, .80)), V((0, HY_ - .345, .90)), V((0, HY_ - .315, 1.10))], [.018, .030, .024], .8, (0, -1, 0), 0, 'metal', .7), 9)
for i in (-1, 1): window(frame((TX + i * .10, HY_ + .245, .82), UP, (i * .35, 1, 0)), .045, .13)
# the helmet: a brim drawn up to a prow before and behind, a faceted skull, a tall comb
HM = Matrix.Translation((TX, HY_ + .01, 1.075)) @ Euler((-.10, 0, -.06)).to_matrix().to_4x4(); NR = 14
def ov(rx, ry, z, up=0., pt=0., out=0.):
    P = []
    for i in range(NR): a = 2 * pi * i / NR; c = abs(C(a)); P.append(HM @ V((S(a) * rx, -C(a) * (ry + pt * c ** 6) , z + up * c ** 3)))
    return P
def hat(rs, pal, ink, cap=(False, False), back=None, sm_=0): return T(loft([ov(*q) for q in rs], cap, sm_), pal, ink, back)
keep(hat([(.27, .29, .04, .02), (.385, .47, -.055, .205, .125), (.41, .49, -.035, .225, .13), (.295, .315, .10, .04), (.27, .29, .10, .02)], 'steel', 1.6, back=('ink', lambda p: p.normal.z < -.15)), 9)
keep(T(loft([ov(.392 + d, .474 + d, -.045 + z, .213, .128) for d, z in ((-.010, .020), (.018, .012), (.018, -.016), (-.014, -.020))], closed=True, smooth=0), 'metal', .8), 9)
sk = lambda k, z, dy=0.: [HM @ V((S(a) * .288 * k, -C(a) * .312 * k + dy, z)) for a in [2 * pi * (i + .5) / 8 for i in range(8)]]
skull = keep(T(loft([sk(1.04, .06), sk(1.03, .17), sk(.80, .33), sk(.42, .44), sk(.05, .48)], (False, True), 0), 'steel', 1.5), 9)
for i in range(8): keep(leaf([sk(1.045, .15)[i], sk(.82, .335)[i], sk(.45, .447)[i]], [.013, .012, .006], .8, sk(1., .2)[i] - HM @ V((0, 0, 0)), 0, 'metal', .4), 1)
CB = [(-.345, .15, .03), (-.330, .30, .11), (-.21, .455, .16), (0, .54, .19), (.21, .46, .16), (.335, .30, .10), (.355, .14, .03)]
keep(T(loft([[HM @ V((x, y * k, z + o)) for x, k, o in ((-.030, .80, -.06), (-.040, .95, h * .30), (0, 1.03, h), (.040, .95, h * .30), (.030, .80, -.06))] for y, z, h in CB], (True, True), 0), 'field', 1.2), 9)
keep(leaf([HM @ V((0, y * 1.03, z + h)) for y, z, h in CB], [.012, .022, .026, .026, .026, .022, .012], .9, (1, 0, 0), 0, 'metal', .6), 3)
keep(hat([(.287, .307, .085, .02), (.322, .345, .095, .02), (.322, .345, .165, .02), (.287, .307, .160, .02)], 'field', .8), 9)      # a blue band round it
for a in (.5, 1.15, -.5, -1.15, 2.0, -2.0, 2.6, -2.6): T(ball(.020, HM @ V((S(a) * .325, -C(a) * .35, .13)), 1, 6, 4, 0), 'metal', .3)
pl = HM @ V((-.03, .33, .16))
for L, w, sg, d in ((.66, .075, .06, (.95, .22, 0)), (.48, .062, .20, (.9, .20, 0))): pennant(pl, L, w, d, sg, .05, 9)
SIGN = shield(place((0, TY - .445, .335), (.42, .38, .30), (-.10, 0, 0)), 0)
# ------------------------------------------------------------------ the barracks: two halls under slashed roofs
CYY = .175
for side, x0, x1, sd in ((-1, -1.40, -.18, 1), (1, .18, 1.40, 2)):
    hallwalls(cx=CYY, s0=x0, s1=x1, hw=.245, hz=.40, rz=.60, axis='x', z0=.02)
    R = hroof(CYY, x0 + .02, x1 - .02, .40, .74, .325, prow=(.10, .0) if side < 0 else (.0, .10), rise=(.13, .0) if side < 0 else (.0, .13), axis='x', nt=4, ov=.06)
    keep(F.new[-1], 9); ridge(R, .019)
    for sg in (-1, 1):
        f = R(sg)
        for t in ((.12, .31, .50, .69) if side < 0 else (.31, .50, .69, .88)): keep(slash(f, t, .042, .05, .97, bend=.02), 9)
        tiles(f, [(.215, .55), (.40, .68), (.60, .5)] if side < 0 else [(.40, .55), (.60, .7), (.79, .5)])
        yy = CYY - sg * .245 if 0 else CYY + sg * .245
        Mw = lambda x, z, yy=yy, sg=sg: frame((x, yy + sg * .004, z), UP, (0, sg, 0)); n = V((0, sg, 0))
        for x in ((-1.37, -1.10, -.82, -.52) if side < 0 else (.52, .82, 1.10, 1.37)): board((x, yy + sg * .012, .15), (x, yy + sg * .010, .42), .026, n, 'wood', .5)
        a, b = (-1.40, -.50) if side < 0 else (.50, 1.40); board((a, yy + sg * .020, .155), (b, yy + sg * .020, .160), .024, n, 'wood', .5)
        for x in ((-1.24,) if side < 0 else (1.24,)): board((x - .10 * side, yy + sg * .012, .18), (x + .10 * side, yy + sg * .012, .40), .018, n, 'wood', .4)
        xs = (-.96, -.67) if side < 0 else (.67, .96)
        for x in xs:
            if side < 0 and sg < 0 and x < -.8: continue
            window(Mw(x, .205), .038, .15)
        rib([(V((a + .12, yy + sg * .020, .085)), n), (V((a + .30, yy + sg * .020, .09)), n), (V((a + .46, yy + sg * .020, .085)), n)], .0065, 'joint', .4); fin3(((a + b) / 2 + .14 * side, yy, .02), (0, sg, 0), .055, .36, .045)
    xe = -1.40 if side < 0 else 1.40; Me = frame((xe + side * .004, CYY, 0), UP, (side, 0, 0)); n = V((side, 0, 0)); window(Me @ Matrix.Translation((0, 0, .20)), .055, .22); dec(Me @ Matrix.Translation((0, 0, .52)), lancet(.030, .10), 'ink', .006)
    for x in (-.235, .235): board(Me @ V((x, -.010, .05)), Me @ V((x * .98, -.010, .42)), .026, n, 'wood', .5); board(Me @ V((x, -.010, .43)), Me @ V((x * .16, -.010, .66)), .020, n, 'wood', .4)
    board(Me @ V((-.27, -.014, .425)), Me @ V((.27, -.014, .43)), .024, n, 'wood', .5)
door(frame((-.96, CYY - .278, .03), UP, (0, -1, 0)), .085, .34)
# snow, soot or moss on the roofs
# ------------------------------------------------------------------ the yard: set stakes, a rune stone with the hearth
for i, x in enumerate((-.86, -.74, -.62)): h = (.30, .35, .31)[i]; T(loft([ring((x, -.34, .0), .040, None, 5, phase=i), ring((x + .01, -.375, h * .7), .036, None, 5, phase=i), [V((x + .015, -.40, h))] * 5], (True, False), 0), 'wood', .8)
board((-.93, -.355, .15), (-.55, -.355, .16), .020, (0, -1, .3), 'leather', .5)
BC = V((.80, -.27, .33)); T(loft([ring(BC + UP * (z - .33), r, None, 6, phase=.3) for z, r in ((.0, .20), (.10, .165), (.22, .125), (.27, .15))], (True, True), 0), 'stone', 1.1); bowl(BC - UP * .07, .185, .15)
for s in (-1, 1): dec(frame((BC.x + s * .072, BC.y - .147, .055), (0, .28, 1), (s * .45, -1, 0)), [(-.012, 0), (.012, .02), (.012, .12), (-.012, .10)], 'glow', .004, .5)
for x, y, rx, ry, h, a in ((.42, -.43, .10, .05, .05, 0), (1.42, -.02, .06, .12, .06, 0), (-1.0, .46, .16, .04, .05, 0), (-.46, -.44, .09, .05, .05, .2)): drift(x, y, rx, ry, h, a, seed=int(abs(x * 77 + y * 31)))
# ------------------------------------------------------------------ wear
U.use('worn')
crack(TT, 5, [(.75, .58), (.55, .44), (.66, .32), (.45, .14)], .02); crack(TT, 0, [(.7, .60), (.55, .46), (.7, .34), (.6, .2)], .02); crack(TT, 2, [(.3, .6), (.5, .4), (.4, .2)], .02)
lay([skull], [HM @ V(p) for p in ((-.24, -.20, .18), (-.16, -.24, .26), (-.18, -.18, .33), (-.08, -.12, .42))], .016, 'ink'); arrow(HM @ V((.30, -.34, .08)), (.5, -.6, 1), (0, 0, .2)); arrow((-1.05, -.02, .60), (0, -1, .8), (.1, 0, .2)); arrow((1.15, .0, .62), (0, -1, .8), (-.2, 0, .1))
U.use('base')
U.kit(beacons={'at': BC + UP * .07, 'k': .74}, spires={'at': HM @ V((0, .02, .10)), 'r': .46, 'k': .66}, crowns=[{'at': (s * 1.28, CYY, .74), 'r': .12, 'k': .62} for s in (-1, 1)],
      ridges=[{'pts': [(-.92, CYY, .74), (-.62, CYY, .74)], 'k': .55}, {'pts': [(.62, CYY, .74), (.92, CYY, .74)], 'k': .55}], horns=[{'at': (s * .34, TY - .20, .52), 's': s, 'k': .7} for s in (-1, 1)], sign=SIGN,
      arcs=[(V((-1.1, .33, 1.35)), V((-.4, .33, 1.70))), (V((-.4, .33, 1.70)), V((.45, .33, 1.72))), (V((.45, .33, 1.72)), V((1.15, .33, 1.35)))], no_feet=[(0, -.45)])
small(.10); standard(U)
U.finish(light=2500)
