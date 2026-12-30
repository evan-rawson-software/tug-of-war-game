"""The Storm Anvil, Ink Legend: an anvil as big as a house on a block of cut stone with the fire inside it; behind it a mast crowned with gold blades calls the lightning down on its face,
and Brunna Thunderhand's smithy leans against it under one steep roof. A hammer like hers waits by the fire."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_dwarves import *
U = InkBuilding('n_brunna'); whole(U); U.use('base'); U.door = V((-1.17, -.77, 0)); U.guard = 1.05; U.door_r = .16
P8 = -pi / 2 - pi / 8; AY = -.22                                   # the anvil's long axis
HX = lambda x, dy=0., z=0.: V((x, AY + dy, z))
# ------------------------------------------------------------------ the block: cut stone, an iron hoop, the furnace's mouth in its front
bl = Mass((-.64, .39, AY - .40, AY + .42), [(0, .10), (.12, .06), (.44, .0), (.50, .0)], .16); bl.skin(); bl.band(.40, .085, .035, 'iron', 1.)
bl.joints('S', [(.24, -.58, -.34), (.15, .18, .42)], 3); bl.joints('E', [(.22, -.45, -.05)], 5); bl.joints('N', [(.24, -.1, .3)], 6)
for u in (-.38, .0, .38): bolts(frame(bl.p('E', AY + u * .7, .40, .035), UP, (1, 0, 0)), [(0, 0)], .03)
bolts(frame(bl.p('S', -.125, .40, .035), UP, (0, -1, 0)), [(-.40, 0), (.40, 0)], .03)
# ------------------------------------------------------------------ the anvil
def ring8(x0, x1, hy, z, c=.10): return [HX(x, y, z) for x, y in ((x0 + c, -hy), (x1 - c, -hy), (x1, -hy + c), (x1, hy - c), (x1 - c, hy), (x0 + c, hy), (x0, hy - c), (x0, -hy + c))]
T(loft([ring8(-.68, .52, .37, .50), ring8(-.68, .52, .37, .60), ring8(-.48, .34, .29, .70), ring8(-.33, .23, .205, .84), ring8(-.31, .21, .195, .92), ring8(-.42, .34, .27, 1.06), ring8(-.60, .60, .345, 1.19)], (True, True), 0), 'iron', 1.6)
def sec(x, hy, z0, z1, c=.07): return [HX(x, y, z) for y, z in ((-hy, z0 + c), (-hy, z1 - .01), (-hy + .01, z1), (hy - .01, z1), (hy, z1 - .01), (hy, z0 + c), (hy - c, z0), (-hy + c, z0))]
body = T(loft([sec(-.80, .31, 1.33, 1.50, .04), sec(-.58, .355, 1.16, 1.50), sec(.62, .355, 1.16, 1.50), sec(.68, .34, 1.17, 1.50)], (True, True), 0), 'iron', 1.6)
face = T(loft([sec(-.84, .345, 1.50, 1.575, .012), sec(-.6, .385, 1.50, 1.575, .012), sec(.60, .385, 1.50, 1.575, .012), sec(.64, .37, 1.50, 1.575, .012)], (True, True), 0), 'steel', 1.4)
T(loft([sec(.62, .30, 1.20, 1.475, .06), sec(.82, .29, 1.20, 1.475, .06)], (True, True), 0), 'iron', 1.2)        # the step
def round_(x, ry, zb, zt, n=10):       # the horn: flat on top, a keel below
    zc = zb + (zt - zb) * .62; return [HX(x, ry * C(a) * (1 if S(a) < 0 else 1), zc + ((zt - zc) if S(a) > 0 else (zc - zb)) * (abs(S(a)) ** (.6 if S(a) > 0 else 1.)) * (1 if S(a) > 0 else -1)) for a in [2 * pi * i / n for i in range(n)]]
HORN = [(.80, .285, 1.13, 1.50), (.92, .275, 1.14, 1.505), (1.10, .225, 1.205, 1.52), (1.28, .155, 1.31, 1.555), (1.44, .075, 1.45, 1.61), (1.58, .004, 1.655, 1.665)]
horn_ = keep(T(loft([round_(*q) for q in HORN], (True, True), 28), 'steel', 1.6, back=('iron', lambda p: p.normal.z < -.25)), 2)
# gold: a collar at the horn's root, a girdle round the waist, straps at the heel
def hoop(q0, q1, d, w=1.):
    a, b = round_(*q0), round_(*q1); ca, cb = sum(a, V()) / len(a), sum(b, V()) / len(b); g = lambda r, c, k: [p + (p - c).normalized() * k for p in r]
    return T(loft([g(a, ca, -.02), g(a, ca, d), g(b, cb, d), g(b, cb, -.02)], (True, True), 0), 'metal', 1.)
hoop((.835, .29, 1.12, 1.505), (.95, .272, 1.145, 1.51), .034); hoop((1.27, .160, 1.305, 1.553), (1.34, .127, 1.36, 1.572), .022)
T(loft([ring8(-.35, .25, .225, .83), ring8(-.37, .27, .250, .845), ring8(-.37, .27, .250, .925), ring8(-.35, .25, .225, .94)], (True, True), 0), 'metal', 1.)
for x in (-.46, .52):
    T(loft([[p + (V((0, p.y - AY, p.z - 1.33)).normalized() * k) + XX * dx for p in sec(x, .355, 1.16, 1.50)] for dx, k in ((-.055, -.02), (-.05, .032), (.05, .032), (.055, -.02))], (True, True), 0), 'metal', .9)
bolts(frame(HX(-.46, -.388, 1.32), UP, (0, -1, 0)), [(0, .10), (0, -.06), (.98, .10), (.98, -.06)], .024)
for x0, y0, x1, y1 in ((-.66, .24, -.44, .27), (.30, -.27, .52, -.22), (-.30, -.29, -.12, -.26), (.42, .20, .54, .29), (-.76, -.12, -.72, -.27)): rib([(HX(x0, y0, 1.580), UP), (HX(mix(x0, x1, .5) + .01, mix(y0, y1, .5) + .012, 1.580), UP), (HX(x1, y1, 1.580), UP)], .007, 'ink')       # old blows
dec(frame(HX(-.60, 0, 1.577), (0, 1, 0), (0, 0, 1)), [(-.05, -.05), (.05, -.05), (.05, .05), (-.05, .05)], 'ink', .004)       # the hardy hole
FRONT = frame(HX(.03, -.355, 1.33), UP, (0, -1, 0)); BACK = frame(HX(.03, .355, 1.33), UP, (0, 1, 0))
for M in (FRONT, BACK): dec(M, [(-.38, -.115), (-.33, -.145), (.33, -.145), (.38, -.115), (.38, .145), (-.38, .145)], 'metal', .004); dec(M, [(-.355, -.105), (-.315, -.125), (.315, -.125), (.355, -.105), (.355, .125), (-.355, .125)], 'field', .010)
for k, x in ((0, -.24), (2, .24)): rune(FRONT, k, .17, .017, 'mark', x, -.085); rune(BACK, k + 1, .17, .017, 'mark', x, -.085)
# the work on it: a bar of glowing metal
T(loft([[V((x, y, z)) for y, z in ((AY - w, 1.575), (AY - w * .8, 1.575 + h), (AY + w * .8, 1.575 + h), (AY + w, 1.575))] for x, w, h in ((-.24, .055, .07), (-.20, .085, .13), (.26, .085, .13), (.46, .02, .04))], (True, True), 0, 1.), 'glow', 1.2)
# ------------------------------------------------------------------ the furnace's mouth
FM = frame((-.125, AY - .465, .01), UP, (0, -1, 0)); a, b = shouldered(.20, .33), shouldered(.29, .43)
a[0], a[1], b[0], b[1] = (-.20, 0), (.20, 0), (-.33, 0), (.33, 0)
T(loft([[FM @ V((x0, .03, z0)), FM @ V((x1, .03, z1)), FM @ V((x1 * .97, -.11, z1 * .985)), FM @ V((x0 * 1.03, -.09, z0))] for (x0, z0), (x1, z1) in zip(a[1:] + a[:1], b[1:] + b[:1])], (True, True), 0), 'metal', 1.1)
dec(FM, a, 'ink', .008); dec(FM, [(-.18, 0), (.18, 0), (.17, .13), (.10, .21), (.04, .15), (-.02, .27), (-.08, .16), (-.13, .20), (-.18, .10)], 'glow', .014, [1, 1, .5, 0, .6, 0, .6, 0, .5])
for x in (-.10, .0, .10): T(tube([FM @ V((x, -.055, -.01)), FM @ V((x, -.055, .33 - abs(x) * .5))], [.013, .013], 4, 2, smooth=0), 'ink', 0)
rubble([(-.52, -.74, .05), (.24, -.73, .045)], 6)
# ------------------------------------------------------------------ the smithy: one steep roof along the anvil's heel
W0, W1 = -1.36, -.82
sm_ = Mass((W0, W1, -.36, .90), [(0, .10), (.12, .05), (.60, .0)], .07); sm_.skin()
for f, u in (('W', -.02), ('W', .54), ('N', -1.09)): dwin(sm_.M(f, u, .20), .075, .23, 'iron')
sm_.joints('W', [(.22, .18, .34), (.42, -.30, -.16), (.30, .74, .9)], 4); sm_.joints('N', [(.2, -1.3, -1.2)], 3)
for u in (-.32, .26, .86): quoin(sm_.p('W', u, 0) + V((.14, 0, 0)), (-1, 0, 0), .60, .055)
hr = Helm(-1.09, -.42, .96, .58, 1.36, .43, 'y', (.10, .06), (.12, .06), .03); hr.skin('field', 1.6)
for t in (.02, .98): hr.band(t, .040, .028)
hr.band(.52, .032, .024); hr.ridge(.032)
for sd in (-1, 1): hr.lines(sd, [(.16, .30), (.30, .52), (.40, .24), (.66, .30), (.78, .55), (.90, .28)]); hr.snow(sd, 5 + sd, 3, .10, .24, .08, .48); hr.snow(sd, 9 + sd, 3, .08, .20, .56, .95)
GM = frame((-1.09, -.372, .56), UP, (0, -1, 0)); dec(GM, [(-.36, 0), (.36, 0), (.24, .32), (.03, .70), (-.03, .70), (-.24, .32)], 'stone', -.03)
ddoor(frame((-1.09, -.425, 0), UP, (0, -1, 0)), .165, .42, 'iron'); dwin(frame((-1.09, -.345, .64), UP, (0, -1, 0)), .075, .15, None, False)
# ------------------------------------------------------------------ the mast's stone foot, with the flue in it, and a low roof between
ft = Mass((-.30, .38, .30, .90), [(0, .09), (.14, .04), (.70, .0), (1.30, -.05), (1.42, -.05)], .13); ft.skin(); ft.band(1.36, .12, .04, 'iron', 1.); ft.band(.74, .07, .03, 'metal', .8)
for f, u in (('N', .04), ('E', .60)): dwin(ft.M(f, u, .24), .08, .25, 'iron'); rune(ft.M(f, u, .92), 3 if f == 'N' else 5, .24, .02)
ft.joints('E', [(.30, .32, .44), (.55, .70, .88), (1.05, .4, .5)], 7); ft.joints('N', [(.30, -.25, -.1), (.55, .2, .36), (1.12, -.2, -.05)], 8)
for x, y in ((-.33, .93), (.41, .93)): quoin(V((x, y, 0)) - V((x, y - .6, 0)).normalized() * .06, V((x - .04, y - .6, 0)), .95, .06)
lr = Helm(.62, -.80, -.24, .70, 1.10, .36, 'x', (.0, .0), (.0, .0), .0); lr.skin('field', 1.3, 2); lr.ridge(.026)
T(loft([[V((x, y, z)) for y, z in ((.34, .0), (.34, .74), (.62, 1.04), (.88, .74), (.88, .0))] for x in (-.84, -.26)], (True, True), 0), 'stone', 1.); dwin(frame((-.55, .88, .22), UP, (0, 1, 0)), .08, .25, 'iron')
sk = roof([(1.40, .50, .04, .60), (1.50, .40, .04, .60), (1.66, .25, .04, .60), (1.80, .15, .04, .595)], 'field', 1.4, .05, .10, 8, P8); tw_band(sk, 1.415, .06, .025)
for i, (u, a, b) in enumerate(((.5, 1.46, 1.58), (.35, 1.52, 1.64), (.6, 1.47, 1.56), (.4, 1.5, 1.62), (.6, 1.46, 1.6), (.4, 1.48, 1.58))): tw_tiles(sk, i, [(u, a, b)])
fl, FL = flue([(.70, .20, -.56, .62), (1.10, .17, -.57, .62), (1.50, .145, -.60, .64)], .045, .10, 'stone', 'iron'); tw_band(fl, 1.26, .06, .025); disc(frame(FL + UP * -.035, (0, 1, 0), (0, 0, 1)), .10, 6)
# the mast: iron, three rings of gold, a crown of blades
MX, MY = .04, .60; m_ = lambda z: V((MX, MY - .10 * ((z - 1.4) / 1.6) ** 2, z))
ms = Tw([(z, r, m_(z).x, m_(z).y) for z, r in ((1.38, .23), (1.52, .17), (1.80, .125), (2.40, .085), (2.66, .075))], 6); ms.skin('iron', 1.5)
for z, r in ((1.62, .27), (1.92, .22), (2.20, .175)):
    c = m_(z); keep(T(loft([ring(c + UP * dz, q, None, 8, phase=pi / 8) for dz, q in ((-.05, r * .45), (-.03, r * .92), (.0, r), (.03, r * .92), (.05, r * .45))], (True, True), 0), 'metal', 1.), 2)
c = m_(2.62); T(loft([ring(c + UP * dz, q, None, 6, phase=pi / 6) for dz, q in ((-.10, .06), (-.02, .16), (.05, .16), (.05, .12), (-.0, .10))], (False, True), 0), 'metal', 1., back=('ink', lambda p: p.normal.z > .8))
for i in range(4):
    a = pi / 4 + i * pi / 2; d = V((C(a), S(a), 0)); keep(leaf([c + d * .10, c + d * .27 + UP * .10, c + d * .27 + UP * .30, c + d * .13 + UP * .50], [.045, .062, .05, 0], .55, d.cross(UP), 6, 'metal', 1.), 2)
keep(T(loft([ring(c + UP * dz, q, None, 5) for dz, q in ((0, .05), (.18, .035), (.62, .002))], (True, True), 0), 'steel', 1.), 2)
pennant(m_(2.44) + V((.06, 0, 0)), .66, .125, WIND, .06, .05, 10)
# ------------------------------------------------------------------ the yard under the horn: the trough and giant tools
tq = Mass((.88, 1.28, -.78, -.36), [(0, .05), (.20, .0), (.27, .03), (.30, .03)], .09); tq.skin('stone', 1.2, (False, False)); tq.band(.27, .06, .03, 'iron', .9)
raw([V((p.x, p.y, .245)) for p in tq.ring(.2, d=-.0)], [tuple(range(8))], 'glow', 0., [1, .4, .1, 0, .2, .6, .9, 1], UP); T(loft([tq.ring(.29, d=.02), tq.ring(.29, d=-.06), tq.ring(.24, d=-.06)], (False, False), 0), 'stone', .8)
# tongs in the trough
for s in (-1, 1): T(tube([(1.10 + s * .02, -.60, .20), (1.10 + s * .10, -.50, .42), (1.12 - s * .01, -.42, .62), (1.15 + s * .05, -.28, .98)], [.022, .030, .034, .022], 5, 7, smooth=0), 'iron', .9)
bolts(frame((1.12, -.455, .62), UP, (0, -1, .4)), [(0, 0)], .04)
# ingots, and a sledge that leans on the block
for i, (x, y, z, w) in enumerate(((.98, -.19, 0, 0), (1.22, -.21, 0, .1), (1.10, -.19, .11, -.06))): box((x, y, z), (.20, .32, .11), 'metal', .9, w, (.72, .84))
hm = Matrix.Translation((.50, -.84, .0)) @ Euler((-.40, .10, .30)).to_matrix().to_4x4()
def sledge():       # the kind she carries: two iron halves in gold, light between them
    T(tube([(0, 0, .10), (0, 0, .92)], [.036, .030], 6, 2, smooth=0), 'wood', 1.); T(loft([ring((0, 0, z), r, None, 6) for z, r in ((.90, .03), (.93, .05), (.98, .045), (1.01, .003))], (True, True), 0), 'metal', .8)
    O = lambda x, r: octa(x, r * .88, r, .14); T(loft([O(-.05, .10), O(.05, .10)], (True, True), 0), 'glow', .8)
    for s in (-1, 1):
        T(loft([O(s * .035, .115), O(s * .17, .125)], (True, True), 0), 'iron', 1.); T(loft([O(s * .15, .12), O(s * .16, .145), O(s * .20, .145), O(s * .21, .12)], (True, True), 0), 'metal', .9); T(loft([O(s * .19, .128), O(s * .235, .115)], (True, True), 0), 'steel', .8)
group(hm, sledge)
drift(-.05, .955, .3, .05, .07, 0, seed=3)
# ------------------------------------------------------------------ worn
U.use('worn'); mcrack(bl, 'S', [(-.62, .34), (-.50, .22), (-.58, .10)], .022); mcrack(ft, 'E', [(.42, 1.25), (.52, 1.05), (.44, .90), (.56, .80)], .02); hole(hr.surf(-1), .72, .52, .07, .13); arrow(hr.P(-1, .30, .5), (-1, 0, .6), (0, -.3, .3)); boards(sm_.M('W', .54, .20), .08, .22)
# ------------------------------------------------------------------ the element: the storm lives in the mast's crown and strikes the anvil; every other element burns on the anvil
U.use('base'); E_ = [{'at': FL, 'k': 1.1}]; tip = c + UP * .10
common = dict(spires={'at': m_(1.50), 'r': .22, 'k': .80}, crowns=[{'at': (-1.09, .90, 1.34), 'r': .16, 'k': .5}], ridges=[{'line': ((-1.09, -.30, 1.36), (-1.09, .80, 1.34), 4), 'k': .5}], horns=[{'at': (-.125 + s * .36, -.80, .34), 's': s, 'k': .7} for s in (-1, 1)],
              arcs=[(c + UP * .5, HX(1.55, 0, 1.68)), (c + UP * .5, V((-1.09, -.45, 1.5)))], sign={'M': FRONT @ Matrix.Translation((0, -.012, .02)) @ Matrix.Diagonal((.40, .5, .36, 1))}, no_feet=[(.7, -.9), (1.35, -.85)])
U.kit(beacons=[{'at': HX(.02, .02, 1.70), 'k': .85}, {'at': tip + UP * .10, 'k': .52}], embers=E_, skip=('Storm',), **common)
def strike(a, b, w0, w1, zig_, nrm, sag=0.):
    """A drawn stroke of lightning from a to b: long limbs, short kinks that turn back; its width runs from w0 to w1."""
    a, b = V(a), V(b); d = b - a; s = d.normalized().cross(V(nrm)).normalized(); return keep(leaf([a + d * t + s * k * d.length + UP * sag * 4 * t * (1 - t) for t, k in zig_], [mix(w0, w1, t) * (.35 if i == 0 else 1) * (1 if i % 2 else .72) if t < 1 else .001 for i, (t, k) in enumerate(zig_)], .4, nrm, 0, 'el', .7, 0), 6)
if 'Storm' in ELEMENTS:
    U.kit(beacons=[{'at': tip + UP * .12, 'k': .62}], embers=E_, only=['Storm'], **common)
    U.use('E_Storm_0'); g = HX(.10, 0, 1.64)
    strike(c + V((.04, -.24, .20)), g, .055, .115, [(0, .0), (.24, .10), (.20, -.03), (.52, .075), (.46, -.075), (.78, .045), (.72, -.05), (1, 0)], (0, -1, .5))
    strike(g, HX(1.62, -.02, 1.75), .095, .036, [(0, 0), (.27, -.075), (.23, .03), (.56, -.055), (.51, .05), (.80, -.02), (.76, .04), (1, 0)], (0, -.7, .7), .10)
    for d, L in ((V((-.7, -.5, .5)), .36), (V((-.2, -.8, .35)), .30), (V((-.8, .4, .5)), .30)): bolt(g, d, d.cross(UP), L, .045, (0, -.7, .7), 2, .2)
    U.use('base')
U.finish()
