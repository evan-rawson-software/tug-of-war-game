"""Beacon Relay, Ink Legend: one eye on three legs: a great lens in a collar of sharp petals under an enamel cowl, a beacon burning on its crown, two signal blades
in the team's colour held out like arms and a key in its back to keep it awake. Bronze, a single tile."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_automata import *
U = InkBuilding('a_light'); U.palette(iron=IRON); U.use('base'); U.door_r = 0.

# ------------------------------------------------------------------ the shaft and its three legs
t = Tw([(0, .27, 0, .06), (.10, .225, 0, .06), (.36, .165, .01, .05), (.62, .150, .0, .06), (.72, .19, 0, .07)]); t.skin('plate', 1.3, cap=(False, True))
T(loft([[V((k * C(t.ph + 2 * pi * i / 6), .06 + k * S(t.ph + 2 * pi * i / 6), z)) for i in range(6)] for z, k in ((0, .30), (.09, .255), (.10, .20))], (True, True), 0), 'iron', .9)
stones(t, 0, [(.22, .2, .9), (.46, .1, .6)], 3); stones(t, 2, [(.30, .1, .8)], 4); stones(t, 3, [(.24, .3, .9), (.48, .1, .6)], 5); stones(t, 5, [(.26, .1, .8)], 6); stones(t, 4, [(.40, .2, .8)], 7)
for i in (0, 2, 3, 5): window(t.M(i, .5, .36), .032, .15)
T(loft([[V((k * C(t.ph + 2 * pi * i / 6), .06 + k * S(t.ph + 2 * pi * i / 6), z)) for i in range(6)] for z, k in ((.60, .155), (.625, .195), (.66, .195), (.685, .16))], smooth=0), 'metal', .8)
for a in (-.95, .95, pi):
    d = V((S(a), -C(a), 0)); c = V((0, .06, 0)); k = .84 if a == pi else 1.
    keep(leaf([c + d * .11 + UP * .66, c + d * .27 * k + UP * .60, c + d * .355 * k + UP * .36, c + d * .41 * k + UP * .02], [.055, .085, .070, .045], .80, d + UP * .3, 0, 'field', 1.2), 1.7)
    keep(leaf([c + d * .22 * k + UP * .665, c + d * .335 * k + UP * .625, c + d * .42 * k + UP * .36, c + d * .46 * k + UP * .06], [.012, .026, .026, .02], .9, d + UP * .3, 0, 'metal', .7), 1.4)
    q = c + d * .41 * k; leaf([q - d * .05 + UP * .03, q + UP * .055, q + d * .115 * k + UP * .005], [.075, .07, 0], .8, UP, 0, 'metal', .9)
    x = c + d * .25 * k + UP * .28; beam(c + d * .12 + UP * .20, c + d * .37 * k + UP * .30, .018, 'iron', .6, 5)

# ------------------------------------------------------------------ the head
HP_ = V((0, .02, .99)); HM = Matrix.Translation(HP_) @ Matrix.Rotation(-.30, 4, 'X')
with xf(HM):
    FR = frame((0, 0, 0), (0, 1, 0), (0, 0, 1))        # its hull lies along y: angle 0 on top
    B = Hull([(-.12, .24, .24, .24, 0), (-.05, .285, .285, .285, 0), (.10, .275, .28, .265, .02), (.24, .20, .22, .18, .03, .02), (.36, .09, .12, .08, .02, .05), (.40, .03, .04, .03, 0, .06)], FR, 2.1, 16); B.body('iron', 1.3)
    wv = lambda q, s: (q * s + 1) / 2
    for s in (-1, 1):       # the cowl: two enamel shells that meet in a keel and run out behind to a point
        f = lambda q, s=s: .30 + .17 * (1 - wv(q, s)) - .14 * wv(q, s) ** 2; keep(B.plate(s * .02, s * 2.0, -.06, f, .030, 'field', 'ink', 1.5, 6, 4, .026, .02), 1.7); B.edge(s * .02, s * 2.0, f, .055, .020, .024, 'metal', .7, 7); B.edge(s * .03, s * 2.0, -.045, .050, .022, .024, 'metal', .7, 7)
        rivet(B.at(s * 1.72, .06, .045), B.nrm(s * 1.72, .06), .030)
    keep(leaf([B.at(0, -.08, .04), B.at(0, .08, .075), B.at(0, .26, .08), V((0, .44, .20))], [.022, .045, .042, 0], .9, (0, 0, 1), 0, 'metal', .9), 1.4)
    LM = frame((0, -.155, 0), (0, 0, 1), (0, -1, 0)); lamp(LM, .235, None, 'metal', 12, ink=1.2)
    for i in range(12):       # the collar of petals, long and short
        a = 2 * pi * (i + .5) / 12; d = V((S(a), 0, C(a))); lg = i % 2 == 0; L = .225 if lg else .155
        if abs(C(a)) < -.9: continue
        keep(leaf([V((0, -.10, 0)) + d * .245, V((0, -.135 if lg else -.115, 0)) + d * (.265 + L * .42), V((0, -.17 if lg else -.14, 0)) + d * (.265 + L)], [.050, .072 if lg else .060, 0], .32, d * .35 + V((0, -1, 0)), 0, 'plate' if lg else 'metal', 1.), 1.5)
    for s in (-1, 1): keep(leaf([V((0, -.265, .10)), V((s * .11, -.26, .165)), V((s * .23, -.19, .25)), V((s * .34, -.02, .36))], [.034, .058, .050, 0], .6, (s * .25, -1, .6), 0, 'field', 1.1), 1.5)
CR = HM @ V((0, .02, .30))
for i in range(4): a = pi / 2 * i + pi / 4; d = V((S(a), -C(a), 0)); leaf([CR + d * .10 - UP * .05, CR + d * .15 + UP * .03, CR + d * .135 + UP * .17], [.028, .028, 0], .8, d, 0, 'metal', .7)
bowl(CR + UP * -.02, .125, .10, 'metal', 8, .9); T(loft([ring(CR + UP * z, r, r, 6) for z, r in ((-.09, .09), (-.0, .05))], smooth=0), 'iron', .5)

# ------------------------------------------------------------------ the signal arms
for s in (-1, 1):
    A = V((s * .22, .09, .82)); T(ball(.06, A, 1, 7, 5), 'ink', .4); up = .46 if s > 0 else -.12; E = A + V((s * .172, -.02, .06 + .10 * (s > 0))); d = (E - A).normalized()
    cog(frame(A + V((s * .04, -.07, 0)), (0, -1, 0), (0, 0, 1)), .075, 8, .016, 'metal', .6); rod(A, E + d * .02, .020)
    D = V((s * .22, -.03, up * .75)); n_ = V((0, -1, .35))       # a blade of enamel with a cream bar across it
    keep(leaf([E - D * .15, E + D * .10, E + D * .62, E + D * 1.0], [.045, .115, .125, .05], .14, n_, 0, 'field', 1.3), 1.8); w = D.cross(n_).normalized()
    for t_, k in ((.30, 1.), (.62, 1.)): rail([E + D * t_ - w * .115 * k + n_ * .012, E + D * t_ + n_ * .022, E + D * t_ + w * .115 * k + n_ * .012], [n_] * 3, .017, .014, 'mark', .4)
    leaf([E + D * .90 + w * .05, E + D * 1.02, E + D * .90 - w * .05], [.014, .034, .014], .8, n_, 0, 'metal', .6)
bigkey(HM @ V((0, .33, .02)), HM.to_3x3() @ V((0, 1, .5)), .50, 0.)
def tab(u, v): q = u * 2 - 1; return V((q * (.055 + .04 * v) + .05 * v * v, .37 + .035 * v + .02 * S(q * 3 + 4 * v) * v, .46 - .32 * v * (1 - .22 * abs(q))))
for x, y, h, k in ((-.34, -.33, .20, 0), (-.225, -.385, .17, 1), (-.40, -.215, .16, 2), (.02, -.40, .19, 3)):       # charged shells, ready for the neighbours
    T(loft([ring((x, y, z * h), r, r, 6) for z, r in ((0, .048), (.10, .048), (.12, .040), (.62, .040), (.64, .046), (.70, .046))], smooth=0), 'metal' if k % 2 else 'field', .8); T(loft([ring((x, y, z * h), r, r, 6) for z, r in ((.70, .036), (.92, .028), (1.25, .001))], smooth=0), 'glow', .7)
for a in ((-.38, .36, .08, .06, .05, 0), (.36, .38, .07, .06, .05, 0), (-.36, -.06, .06, .08, .04, 0), (.16, -.42, .07, .04, .04, 0)): heap(*a, seed=int(abs(a[0] * 77 + a[1] * 31)))
U.use('worn')
twcrack(t, 0, [(.3, .58), (.6, .48), (.4, .40), (.7, .24)], .018); twcrack(t, 5, [(.7, .55), (.4, .44), (.6, .36), (.35, .2)], .018)
with xf(HM):
    leaf([B.at(a, z, .056) for a, z in ((.35, .0), (.55, .08), (.42, .13), (.65, .24))], [.018, .012, .012, 0], .4, B.nrm(.5, .1), 0, 'ink', 0); leaf([LM @ V((x, -.09, z)) for x, z in ((-.10, .14), (-.04, .05), (-.08, .0), (-.02, -.12))], [.012, .008, .008, 0], .4, (0, -1, 0), 0, 'ink', 0)
arrow(HM @ B.at(-.8, .12, .04), HM.to_3x3() @ B.nrm(-.8, .12), (.1, -.1, .4)); arrow(t.p(5, .4, .5), t.nrm(5, .5), (-.1, -.1, .4))
U.use('base')

# ------------------------------------------------------------------ the elements
SGM = HM @ frame(B.at(1.12, .10, .062), (0, -.4, 1), B.nrm(1.12, .10)) @ Matrix.Diagonal((.36, .36, .36, 1)); SG2 = HM @ frame(B.at(-1.12, .10, .062), (0, -.4, 1), B.nrm(-1.12, .10)) @ Matrix.Diagonal((.36, .36, .36, 1))
U.kit(beacons={'at': CR + UP * .07, 'k': (.62, .62, .52)}, embers=[], spires={'at': HM @ V((0, .06, .05)), 'k': (.50, .50, .50), 'r': .56}, crowns=[], horns=[{'at': (s * .22, -.10, .70), 's': s, 'k': .7} for s in (-1, 1)], ridges=[{'pts': [HM @ V((0, .30, .16))], 'k': .42}], sign=[{'M': SGM}, {'M': SG2}])
done(U)
