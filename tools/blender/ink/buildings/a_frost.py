"""Coldsteel Press, Ink Legend: a Coldsteel Sentry as big as a house: the great flaring shako is the cooling tower and breathes frost, the lamp watches from the gatehouse
under its peak, the two epaulettes are the roofs of the barracks, where finished sentries stand in their boxes, and in front a press stamps the next one. Bronze."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_automata import *
U = InkBuilding('a_frost'); U.palette(iron=IRON, own=('#4b4a66', '#2b2940', '#14111d')); U.use('base'); U.door = V((-1.36, .07, 0)); U.door_r = .10; CY = .47

# ------------------------------------------------------------------ the coat: the gatehouse
B = Hull([(0, .47, .43, .40, .03, CY), (.12, .43, .39, .37, .03, CY), (.34, .40, .35, .35, .03, CY), (.52, .34, .29, .32, .02, CY), (.64, .22, .20, .24, 0, CY), (.70, .16, .15, .18, 0, CY)], p=2.4, n=18)
B.body('field', 1.4); B.band(.05, .04, .04, .012, 'iron', .8)
for s in (-1, 1):
    P = [(s * -1.05, .56), (s * -.55, .44), (s * -.1, .32), (s * .35, .20), (s * .75, .10)]; rail([B.at(a, z, .012) for a, z in P], [B.nrm(a, z) for a, z in P], .050, .030 + .008 * (s > 0), 'mark', .8)
    P = [(s * (pi - 1.0), .56), (s * (pi - .45), .42), (s * (pi + .15), .26), (s * (pi + .65), .10)]; rail([B.at(a, z, .012) for a, z in P], [B.nrm(a, z) for a, z in P], .048, .028, 'mark', .7)
    leaf([B.at(s * .10, .56, .05), B.at(s * .75, .64, .09), B.at(s * 1.35, .72, .11)], [.05, .10, 0], .3, (s * .5, -1, .3), 0, 'field', 1.); leaf([B.at(s * .10, .52, .06), B.at(s * .75, .58, .11), B.at(s * 1.45, .66, .13)], [.018, .026, 0], .8, (s * .5, -1, .3), 0, 'metal', .6)
cog(frame(B.at(0, .30, .05), (0, -1, .2), (0, 0, 1)), .13, 8, .024, 'metal', .8, .5)

# ------------------------------------------------------------------ the head and the shako
K_ = 2.12; HM = Matrix.Translation((0, CY - .02, .54)) @ Matrix.Rotation(-.16, 4, 'X') @ Matrix.Diagonal((K_, K_, K_, 1)) @ Matrix.Translation((0, 0, -1.435)); G = lambda p: HM @ V(p)
def lean(v): t = sm(1.70, 2.14, v.z); return V((v.x + .02 * t, v.y - .03 * t, v.z + t * (-.30 * v.y + .05 * abs(v.x))))
SK = Hull([(1.695, .150, .145, .150, .012, 0), (1.79, .148, .142, .150, .016, 0), (1.92, .178, .170, .178, .024, 0), (2.075, .226, .214, .222, .034, 0)], p=2.2, n=18)
with xf(HM):
    T(loft([kr((0, .0, 1.40), .075, .07, .075, 0, 8), kr((0, -.01, 1.50), .06, .06, .065, 0, 8)]), 'ink', .6)
    HD = Hull([(1.435, .055, .07, .07, .03, -.02), (1.48, .095, .105, .10, .03, -.02), (1.55, .122, .122, .12, .018, -.01), (1.66, .126, .124, .125, .0, -.01), (1.74, .10, .10, .10, 0, 0), (1.775, .05, .05, .05, 0, 0)], p=2.2, n=14)
    HD.body('plate', 1., back=('ink', lambda p: p.center.z > 1.67)); HD.plate(-1.05, 1.05, 1.70, lambda q: 1.522 + .035 * abs(q), .004, 'ink', 'ink', .4, 6, 2, .008)
    HD.plate(1.95, 2 * pi - 1.95, 1.715, lambda q: 1.50 - .05 * (1 - abs(q)), .010, 'own', 'ink', .8, 6, 2, .012, .012)
    lamp(frame(HD.at(0, 1.603, .018), (0, 0, 1), (0, -1, 0)), .070, None, 'metal', 10, pupil=True, ink=.7)
    for s in (-1, 1):
        leaf([HD.at(s * .02, 1.508, .016), HD.at(s * .42, 1.494, .040), HD.at(s * .95, 1.512, .062), HD.at(s * 1.30, 1.60, .105)], [.020, .032, .024, 0], .7, (s * .5, -1, .2), 7, 'metal', .9, 40)
        for z in (1.60, 1.645): leaf([HD.at(s * 1.18, z, .012), HD.at(s * 1.42, z + .004, .013), HD.at(s * 1.72, z + .012, .012)], [.004, .013, .001], .4, (s, -.3, 0), 0, 'ink', 0)
    leaf([HD.at(0, 1.495, .008), HD.at(0, 1.465, .020), HD.at(0, 1.405, .012)], [.030, .032, 0], .5, (0, -1, 0), 0, 'plate', .6)
    n0 = len(F.new)
    sk = SK.body('field', 1.6, back=('ink', lambda p: p.normal.z > .8 and p.center.z > 2.05)); SK.band(1.735, .026, .024, .006, 'metal', .9); SK.band(2.062, .034, .032, .006, 'metal', 1.1)
    T(loft([[SK.at(2 * pi * i / 18, z, o) for i in range(18)] for z, o in ((2.07, -.012), (2.085, -.07), (2.02, -.11))]), 'ink', 0)
    for a in (-1.45, 1.45, 2.2, -2.2, 2.95, -2.95): leaf([SK.at(a, 1.985, .004), SK.at(a, 1.89, .006), SK.at(a, 1.775, .004)], [.004, .027, 0], .3, SK.nrm(a, 1.9), 0, 'ink', 0); leaf([SK.at(a, 1.965, .009), SK.at(a, 1.89, .011), SK.at(a, 1.80, .009)], [0, .016, 0], .4, SK.nrm(a, 1.9), 0, 'glow', 0)
    for s in (-1, 1):
        P = [SK.at(s * a, z, .016) for a, z in ((.22, 2.02), (.62, 1.83), (1.0, 1.80), (1.45, 1.90), (1.8, 2.03))]; rail(P, [SK.nrm(s * a, 1.9) for a in (.22, .62, 1.0, 1.45, 1.8)], .011, .013, 'mark', .6)
        P = [SK.at(s * a, z, .016) for a, z in ((pi, 1.80), (2.6, 1.83), (2.2, 1.94), (1.85, 2.03))]; rail(P, [SK.nrm(s * a, 1.9) for a in (pi, 2.6, 2.2, 1.85)], .011, .013, 'mark', .6)
    leaf([SK.at(0, 2.00, .010), SK.at(0, 2.09, .032), SK.at(0, 2.24, .02)], [.050, .058, 0], .40, (0, -1, .1), 0, 'metal', .9)
    for a, L in ((.52, .06), (-.52, .06), (1.04, .045), (-1.04, .045), (2.1, .05), (-2.1, .05), (pi, .06)): leaf([SK.at(a, 2.05, .012), SK.at(a, 2.10, .024), SK.at(a, 2.12 + L, .018)], [.034, .032, 0], .45, SK.nrm(a, 1.95), 0, 'metal', .7)
    for a, z0, z1 in ((.30, 1.80, 1.88), (-.9, 1.92, 2.0), (2.5, 1.95, 2.02), (-2.55, 1.78, 1.86), (1.2, 1.95, 2.01)): q = [(SK.at(a, z, .006), SK.nrm(a, z)) for z in (z0, (z0 + z1) / 2, z1)]; rib(q, .0045, 'ink')
    for o in F.new[n0:]: warp(o, lean)
    def peak(u, v): a = mix(-1.22, 1.22, u); r = 1 + v * (.60 * C(a * .92)); return V((S(a) * .154 * (1 + .12 * v), -C(a) * .157 * r - .010, 1.735 + .004 * v - .040 * v * abs(S(a))))
    keep(sheet(peak, 8, 2, .018, 'own', 'ink', 1.2, 40, ref=(0, 0, 1.4)), 1.6); rail([peak(i / 8, 1.0) + V((0, -.004, 0)) for i in range(9)], [(S(mix(-1.2, 1.2, i / 8)), -C(mix(-1.2, 1.2, i / 8)), .3) for i in range(9)], .014, .016, 'metal', .7)

# ------------------------------------------------------------------ the barracks under the epaulettes
EP = {}
def sentry(M, k=1.):
    """A finished one in its box, drawn flat: hat, lamp, coat, belts."""
    d = lambda P, pal, o, f=0.: detail(dec(M, [(x * k, z * k) for x, z in P], pal, o, f))
    d([(-.045, .0), (.045, .0), (.062, .19), (.05, .225), (-.05, .225), (-.062, .19)], 'field', .012); d([(-.05, .20), (-.03, .215), (.045, .05), (.028, .04)], 'mark', .016); d([(-.032, .225), (.032, .225), (.034, .285), (-.034, .285)], 'plate', .012)
    d([(-.017, .24), (.017, .24), (.017, .272), (-.017, .272)], 'glow', .018, .9); d([(-.044, .285), (.044, .285), (.062, .40), (-.062, .40)], 'field', .016); d([(-.050, .285), (.050, .285), (.050, .300), (-.050, .300)], 'metal', .020)
for s in (-1, 1):
    x0, x1 = sorted((s * .44, s * 1.30)); W = wall4(x0, x1, .21, .84, .62, flare=.05); so = 1 if s > 0 else 3
    for sd, us in ((0, (.40, .74) if s > 0 else (.26, .60)), (so, (.27, .73)), (2, (.30, .70) if s < 0 else (.30, .70))):
        for u in us: M = W(sd, u, .045); dec(M, lancet(.105, .47), 'metal', .006); dec(M, lancet(.084, .43, .01), 'ink', .009); sentry(M)
    c = V((s * .40, .50, .92))
    def ep(u, v, s=s, c=c): a = mix(-pi * .5, pi * .5, u); r = v; k = (abs(C(a)) ** 2.5 + abs(S(a)) ** 2.5) ** (-1 / 2.5); return c + V((s * (C(a) * k * r * 1.04), S(a) * k * r * .56, .10 * (1 - v) + .05 * S(v * pi) - .30 * v ** 2.2))
    def fn(u, v, ep=ep): return ep(u, mix(.10, 1, v))
    EP[s] = lap(fn, 10, 4, .045, w=.030, ink=1.6, ref=c - V((-s * .3, 0, .6)), spine=False, hemk=(1.,) * 11, strokes=((.28, .5, .22), (.72, .45, .2), (.14, .55, .2), (.86, .6, .2)))
    rail([fn(.5, t) + UP * .006 for t in (.0, .3, .6, .97)], [(0, 0, 1)] * 4, .034, .038, 'metal', .8, ws=[.6, 1.1, 1.1, .5])
    for t in (.30, .66): rail([fn(u, t) + UP * .004 for u in [.02 + .96 * j / 8 for j in range(9)]], [EP[s].out(clamp(u, .02, .98), t) for u in [.02 + .96 * j / 8 for j in range(9)]], .012, .014, 'mark', .5)
    for i in range(11):       # the fringe
        u = .02 + .96 * i / 10; q = fn(u, 1); a = mix(-pi * .5, pi * .5, u); d = V((s * C(a), S(a), 0)); L = .19 + .04 * (i % 2); leaf([q + UP * .015 - d * .015, q + d * .012 - UP * L * .4, q - d * .03 - UP * L], [.036, .042, 0], .55, d, 0, 'metal', .8)
    T(loft([ring(c + V((s * .03, 0, z)), r, r, 8) for z, r in ((.02, .15), (.13, .15), (.16, .11))], smooth=0), 'metal', .8)
    pipe([(s * .62, .66, .94), (s * .64, .70, 1.20), (s * .50, .66, 1.40), (s * .22, .60, 1.42)], .045, 'metal', (.04, .55), steps=9)
    stack((s * 1.02, .66, .80), .50, .085, (s * .03, .02), 'iron', 'metal', 5, (.35,), 6, .8, 1.1)
    flag_ = None

# ------------------------------------------------------------------ the press on the front tile
PY, HY = -.63, -.36       # the anvil, and the frame behind it: a screw press with a capstan
keep(T(loft([[V((x * k, PY + y * k, z)) for x, y in ((-.34, -.18), (0, -.27), (.34, -.18), (.36, .20), (0, .24), (-.36, .20))] for z, k in ((0, 1.06), (.06, 1.), (.07, .80), (.17, .74), (.20, .90), (.25, .88))], (True, True), 0), 'iron', 1.2), 2)
for s in (-1, 1):
    keep(leaf([(s * .40, HY, 0), (s * .43, HY, .26), (s * .37, HY, .54), (s * .26, HY - .02, .74)], [.085, .075, .066, .05], .9, (0, -1, 0), 0, 'plate', 1.1), 1.5); leaf([(s * .44, HY - .02, .0), (s * .464, HY - .02, .24), (s * .43, HY - .02, .50), (s * .48, HY - .02, .84)], [.03, .03, .034, 0], .9, (0, -1, 0), 0, 'metal', .7)
    wheel(frame((s * .36, HY - .10, .42), (0, -1, 0), (0, 0, 1)), .135, 9, .022, 'metal', 4, .8)
T(loft([[V((x, HY + y, z)) for y, z in ((-.09, .62), (-.13, .70), (-.02, .82 - .10 * abs(x)), (.10, .72), (.09, .62))] for x in (-.34, -.12, .12, .34)], (True, True), 0), 'field', 1.3); rail([(x, HY - .115, .635 - .05 * (abs(x) < .1)) for x in (-.35, -.18, 0, .18, .35)], [(0, -1, .2)] * 5, .024, .026, 'metal', .7)
sm_ = Matrix.Translation((0, HY - .03, .60)) @ Matrix.Rotation(-.20, 4, 'X')
T(loft([[sm_ @ q for q in ring((0, 0, z), r, r, 8)] for z, r in ((.42, .05), (.04, .05), (-.02, .075), (-.03, .19), (-.13, .21), (-.17, .14))], smooth=0), 'steel', 1.)
wheel(sm_ @ Matrix.Translation((0, 0, .38)), .25, 8, .026, 'metal', 4, 1., .22, 'steel')
with xf(Matrix.Translation((0, PY - .06, .262)) @ Matrix.Diagonal((1.25, 1.1, 1, 1))):       # on the die: a breastplate, still glowing
    leaf([(0, -.17, .01), (0, -.09, .04), (0, .06, .045), (0, .16, .02)], [.05, .15, .17, .10], .22, (0, 0, 1), 0, 'glow', .9); rib([(V((0, y, z)), UP) for y, z in ((-.15, .03), (-.05, .078), (.12, .05))], .010, 'ink')
    for q in (-1, 1): rib([(V((q * .03, -.03, .078)), UP), (V((q * .09, .02, .066)), UP), (V((q * .15, .0, .05)), UP)], .008, 'ink')

# ------------------------------------------------------------------ the back: tails and the key
for s in (-1, 1):
    def tail(u, v, s=s): x = s * mix(.05, .40, u); f = abs(S(u * 2.2 * pi)); L = .50 - .16 * (1 - u); return V((x * (1 + .10 * v) + .05 * v * v, CY + .36 + .11 * v ** .7 + .04 * f * v - .10 * u * u, .56 - .12 * u - (L - .12 * u) * v * (.86 + .14 * f)))
    sheet(tail, 6, 4, .012, 'team', 'lining', 1.3, 50, ref=(0, 0, .4))
block(frame((0, CY + .30, .46), (0, 1, 0), (0, 0, 1)), [(0, .10, .10, .10), (.08, .09, .09, .09), (.13, .06, .06, .06)], 'iron', .8, 2.4, 8, 0); bigkey((0, CY + .40, .50), (0, .22, 1), .72, 0.)
for a in ((-1.36, .86, .09, .08, .07, 0), (1.36, .80, .08, .12, .07, 0), (-.60, .08, .11, .06, .06, .3), (1.10, .07, .14, .06, .06, 0), (-.40, -.86, .07, .07, .05, 0), (.02, -.93, .11, .05, .05, 0), (.38, -.10, .08, .07, .05, 0)): heap(*a, seed=int(abs(a[0] * 77 + a[1] * 31)))
for s in (-1, 1): cap_on(EP[s], [(.04, .0, .26), (.16, .0, .58), (.27, .0, .30), (.40, .0, .66), (.53, .0, .28), (.66, .0, .54), (.80, .0, .28), (.96, .0, .5)], .014, 4)
U.use('worn')
with xf(HM):
    for P in ([(.62, 2.03), (.78, 1.96), (.66, 1.92), (.84, 1.84)], [(-.5, 1.93), (-.62, 1.86), (-.48, 1.82), (-.6, 1.78)]):
        o = leaf([SK.at(a, z, .008) for a, z in P], [.013, .009, .008, 0], .4, SK.nrm(P[1][0], 1.9), 0, 'ink', 0); warp(o, lean)
hole(surf(EP[-1]), .60, .60, .06, .12); hole(surf(EP[1]), .30, .62, .06, .12)
for s, u, v in ((-1, .3, .5), (1, .62, .5)): arrow(EP[s](u, v), surf(EP[s])(u, v)[1], (.1, -.1, .5))
U.use('base')

# ------------------------------------------------------------------ the elements
crown = HM @ lean(V((0, 0, 2.075))); SG = HM @ lean(SK.at(0, 1.885, .012))
U.kit(beacons={'at': crown - UP * .02, 'k': (1.05, 1.05, .74), 'rot': (-.10, 0, 0)}, embers=[{'at': V((s * 1.05, .68, 1.30)), 'k': .85} for s in (-1, 1)], spires={'at': HM @ V((0, 0, 1.90)), 'k': (.72, .72, .70), 'r': .50}, crowns=[{'at': (s * 1.0, .50, .82), 'k': .72, 'r': .26} for s in (-1, 1)],
      horns=[{'at': HM @ V((s * .15, -.10, 1.75)), 's': s, 'k': .9} for s in (-1, 1)], sign={'M': frame(SG, HM.to_3x3() @ V((0, -.42, 1)), HM.to_3x3() @ V((0, -1, -.4))) @ Matrix.Diagonal((.58, .58, .58, 1)), 'on': [sk]},
      arcs=[(crown + UP * .2, V((-1.05, .68, 1.5))), (crown + UP * .2, V((1.05, .68, 1.5)))])
done(U)
