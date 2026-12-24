"""Nightblade Den, Ink Legend (Bronze): the assassin's own hood, big enough to live in. Two eyes burn in its dark, its cloak falls in long points over both arms of the corner and is the roof;
behind it his two curved blades stand point to point and make the moon."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_elves import *
U = elf_building('e_shadow'); U.door = V((-.80, -.80, 0)); U.guard = .82; U.door_r = .12
YAW = .34; HC = V((-.42, -.02, 1.10)); K = 2.75; HM = Matrix.Translation(HC) @ Matrix.Rotation(YAW, 4, 'Z') @ Matrix.Rotation(-.30, 4, 'X') @ Matrix.Scale(K, 4); FD = V((S(YAW), -C(YAW), 0)); SD = V((C(YAW), S(YAW), 0))
# ------------------------------------------------------------------ the walls: dark wood round the corner
WL = livewall([(-.46, -.42), (-.48, .10), (-.50, .55), (-.50, .86)], [.34, .37, .33, .17], .60, pal='wood', n=6, foot=.05); WR = livewall([(-.46, -.42), (-.10, -.44), (.18, -.46)], [.34, .33, .22], .60, pal='wood', n=5, foot=.05)
inn = lambda w, t: 1 if abs((w.p(1, t, .3) - V((.4, .4, .3))).length) < abs((w.p(-1, t, .3) - V((.4, .4, .3))).length) else -1
IL = inn(WL, .7); FR = -1 if WR.p(-1, .5, .3).y < WR.p(1, .5, .3).y else 1
# ------------------------------------------------------------------ the cloak: two leaves for the arms, long points between them
CL = leafroof([(-.44, -.10, 1.02), (-.47, .28, .90), (-.50, .66, .78), (-.52, .92, .76), (-.56, 1.13, .90)], [.40, .46, .40, .24, 0], [.60, .50, .46, .54, .86], lobes=4, depth=.26, spine=None, flip=.05, hollow=.85)
CR = leafroof([(-.44, -.30, 1.00), (-.12, -.42, .88), (.20, -.46, .74), (.44, -.48, .70), (.66, -.50, .80)], [.40, .44, .38, .22, 0], [.60, .50, .46, .52, .76], lobes=4, depth=.26, spine=None, flip=.05, hollow=.85)
def flap(a, L, w, z0=.98, r0=.26, z1=.40, pal='field', bow=.10):
    d = polar(a + YAW); c = V((HC.x, HC.y - .10, 0)); q = lambda r, z: c + d * r + UP * z; keep(leaf([q(r0, z0), q(mix(r0, L, .45) + bow * .3, mix(z0, z1, .38) + .05), q(mix(r0, L, .80) + bow * .2, mix(z0, z1, .74)), q(L, z1)], [w * .70, w, w * .78, 0], .16, (d * .8 + UP * .6).normalized(), 7, pal, 1.2, 0), 1.5)
for a, L, w, z1 in ((-1.62, .60, .17, .34), (-1.05, .62, .17, .32), (-.50, .60, .15, .44), (.50, .60, .15, .44), (2.2, .60, .16, .46)): flap(a, L, w, z1=z1)
# ------------------------------------------------------------------ the hood
def hood(u, v):
    a = (u * 2 - 1) * 2.42; c = max(0, C(a)); top = c ** 2.2; y0 = -.095 - .110 * top + .030 * max(0, -C(a)); t = v; r = math.sqrt(max(0, 1 - max(0, t - .22) ** 2 / .62)) if t < 1 else 0
    r = max(.03, r); rx, rz = .126 * r * (1 + .10 * S(t * pi)), .160 * r; y = mix(y0, .225, t ** .9); z = rz * C(a) + .024 - .040 * top * (1 - t) ** 3.2 + .060 * S(t * pi) * c - .02 * t * t; return HM @ V((rx * S(a) * (1 - .22 * max(0, -C(a))), y, z))
keep(sheet(hood, 16, 8, .035, 'field', 'ink', 1.6, 34, ref=tuple(HC)), 1.6)
loop([hood(i / 16, 0) + FD * .012 for i in range(17)], .034, .026, 'metal', .9, nrm=lambda i, p: p - HC + FD * .5)
keep(leaf([hood(.5, t) + UP * .012 for t in (0, .06, .16, .32, .55, .80)], [.012, .046, .055, .050, .034, 0], .8, (0, 0, 1), 0, 'metal', .8), 1.5)
leaf([hood(.5, 0) - FD * .08 + UP * .01, hood(.5, 0) + FD * .03 - UP * .035, hood(.5, 0) + FD * .055 - UP * .20], [.055, .046, 0], .8, FD + UP * .5, 6, 'metal', .8, 40)
h1 = hood(.5, .86); T(tube([h1 - FD * -.05, h1 - FD * .16 + UP * .02, h1 - FD * .34 - UP * .07, h1 - FD * .44 - UP * .24], [.15, .10, .055, 0], 6, 7, smooth=30), 'field', 1.2)       # the point of it hangs back
T(loft([[HM @ V((x * S(a), y, z + zz * C(a))) for a in [2 * pi * i / 10 for i in range(10)]] for x, zz, y, z in ((.100, .130, -.030, .005), (.104, .135, .02, .005), (.05, .06, .10, .01))], (True, True), 0), 'ink', 0.)       # the dark in it
for s in (-1, 1):
    E = lambda x, z, y=-.040: HM @ V((s * x, y, z)); leaf([E(.010, -.014, -.052), E(.036, -.004, -.062), E(.068, .020, -.058), E(.100, .058, -.046)], [.012, .066, .058, 0], .28, FD, 0, 'glow', 0)
    detail(leaf([E(.034, -.004, -.075), E(.048, .005, -.077), E(.062, .014, -.073)], [0, .030, 0], .3, FD, 0, 'mark', 0))
keep(leaf([HM @ V((0, -.060, -.052)), HM @ V((0, -.080, -.090)), HM @ V((0, -.055, -.155))], [.17, .22, .10], .30, FD, 0, 'hide', .7, 0), 1.3)       # the cloth over the mouth
for z, w in ((-.070, .075), (-.105, .066)): rib([(HM @ V((x * w, -.088 + abs(x) * .025, z + x * .006)), FD) for x in (-1, -.3, .3, 1)], .010, 'ink')
NC = HC + FD * .595 - UP * .325 + SD * .02; crescent(NC, .15, FD + UP * .75, .062, .03, span=4.5, n=12, ink=1.1)      # the clasp
# ------------------------------------------------------------------ the two blades, the moon
MC = HC + UP * .10 - FD * .26; MN = (FD + UP * .12).normalized(); mu = (UP - MN * UP.dot(MN)).normalized(); mp = lambda a, r: MC + (SD * S(a) - mu * C(a)) * r
for s in (-1, 1):
    A = [.42, .75, 1.15, 1.60, 2.05, 2.45, 2.84]; keep(leaf([mp(s * a, r) for a, r in zip(A, (.63, .655, .68, .685, .67, .64, .60))], [.040, .070, .098, .108, .096, .066, 0], .20, MN, 13, 'steel', 1.5, 40), 2)
    leaf([mp(s * a, r) + MN * .018 for a, r in zip((.80, 1.3, 1.9, 2.4), (.63, .645, .635, .61))], [0, .020, .018, 0], .5, MN, 8, 'glow', .3)
    leaf([mp(s * .44, .50), mp(s * .42, .63) + MN * .02, mp(s * .46, .79)], [0, .040, .012], .8, MN, 5, 'metal', .9); leaf([mp(s * .42, .63), mp(s * .22, .63), mp(s * .02, .66)], [.036, .034, .036], .9, MN, 5, 'leather', .8)
# ------------------------------------------------------------------ the door in the fold of the cloak, windows, stems
DM = WR.M(FR, .22, 0) @ Matrix.Translation((0, -.035, 0)); leafdoor(DM, .115, .42, pal='ink', frame_='own')
for w, sd, ts in ((WL, IL, (.50, .80)), (WL, -IL, (.30, .55, .80)), (WR, FR, (.70,)), (WR, -FR, (.70,))):
    for t in ts: leafwin(w.M(sd, t, .15), .045, .22)
WL.stems(IL, (.38, .65, .95), w=.032, pal='own'); WL.stems(-IL, (.16, .43, .68, .95), w=.032, pal='own'); WR.stems(FR, (.52, .90), w=.032, pal='own'); WR.stems(-FR, (.52, .95), w=.032, pal='own'); leafwin(frame((-.50, .868, .16), UP, (0, 1, 0)), .05, .24)
for x, y, a, L in ((-.75, -.60, -1.0, .16), (-.12, -.74, .4, .17), (.36, -.34, 1.9, .16), (-.22, .82, 2.4, .16)): root((x, y, .05), polar(a), L, .05, .10, .1, 'own')
# ------------------------------------------------------------------ the brazier on the last tile: a crescent on a stump
BZ = V((.66, -.40, 0)); T(loft([ring(BZ + UP * z, r, r, 8) for z, r in ((0, .25), (.06, .18), (.22, .145), (.34, .165))], (True, True), 0), 'wood', 1.1); bowl(BZ + UP * .30, .215, .17, ink=1.)
for a in (.6, 2.2, 3.9, 5.2): root(BZ + polar(a) * .13 + UP * .04, polar(a), .22, .05, .09, .15, 'wood')
for i in range(3): d = polar(2 * pi * i / 3 + .4); leaf([BZ + d * .225 + UP * .36, BZ + d * .29 + UP * .46, BZ + d * .245 + UP * .66], [.030, .034, 0], .6, d, 6, 'metal', .8)
# ------------------------------------------------------------------ knives in a post, toadstools, what lies about
PT = V((.34, -.86, 0)); T(tube([PT, PT + UP * .30], [.055, .045], 6, 2, smooth=0), 'own', .8)
for z, a, r in ((.25, .1, .2), (.17, -.7, -.3), (.30, .9, .5)): d = (polar(a) * -1 + UP * -.25).normalized(); p = PT + UP * z - d * .045; leaf([p + d * .03, p - d * .06, p - d * .10], [.004, .020, .012], .3, UP.cross(d), 0, 'steel', .5); leaf([p - d * .10, p - d * .17], [.010, .012], .9, UP, 0, 'metal', .5)
for x, y, k in ((.10, -.90, .8), (.90, -.14, 1.1), (.80, -.08, .7), (-.90, .20, .9), (-.90, .90, 1.), (-.12, .90, .8)):
    c = V((x, y, 0)); detail([T(tube([c, c + UP * .09 * k], [.018 * k, .014 * k], 5, 2), 'own', .5), T(loft([ring(c + UP * z * k, r * k, None, 7) for z, r in ((.07, .02), (.075, .062), (.11, .045), (.14, 0))], (True, False), 0), 'glow', .7)])
for q in ((-.92, -.36), (.92, -.62), (-.08, .24), (-.88, .60), (.52, -.10)): fern((*q, 0), 5, .17, .028, int(abs(q[0] * 50)))
for a in ((-.16, -.88, .14, .06, .05, 0), (.86, -.42 + .16, .08, .14, .05, 0), (-.06, .56, .07, .16, .05, 0), (-.92, .40, .05, .15, .05, 0)): drift(*a, seed=int(abs(a[0] * 30)))
for r, sd, a, b in ((CL, 1, .40, .86), (CL, -1, .34, .80), (CR, 1, .46, .88), (CR, -1, .46, .88)): litter(r, sd, a, b, .10, .42, 3, int(a * 50))
cloth(WL.M(IL, .66, .52), .080, .42, .05, .10); cloth(WL.M(-IL, .43, .52), .080, .42, .05, .10)
U.use('worn')
wallcrack(WR.surf(FR), [(.52, .55), (.58, .40), (.50, .28), (.55, .10)], pal='ink'); hole(CL.fn(1), .52, .62, .08, .17); hole(CL.fn(-1), .60, .60, .08, .17); hole(CR.fn(1), .56, .60, .08, .17); hole(CR.fn(-1), .60, .56, .08, .17)
p = hood(.72, .35); arrow(p, (p - HC).normalized(), (.1, 0, .2)); p = hood(.30, .5); arrow(p, (p - HC).normalized(), (.1, 0, .2))
U.use('base'); tuck_in(U)
U.kit(beacons={'at': BZ + UP * .44, 'k': .95}, embers=None, spires={'at': HC + UP * .22 - FD * .12, 'r': .30, 'k': .72}, crowns=None, ridges=[{'pts': [CL.P(1, t, 0) for t in (.46, .66, .86)], 'k': .55}, {'pts': [CR.P(1, t, 0) for t in (.55, .82)], 'k': .55}],
      horns=[{'at': DM @ V((s * .15, -.03, .36)), 's': s, 'k': .75} for s in (-1, 1)], sign=None, arcs=[(mp(-2.84, .6), CL.P(1, .9, 0)), (mp(2.84, .6), BZ + UP * .9)], no_feet=[(-.30, -.90)])
U.finish()
