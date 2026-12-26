"""Sparkwright Shop, Ink Legend: a Spark Drone too big to fly, crouched like a hornet over its own workshops: a glaring lamp under swept brows, four scythes for a rotor,
an abdomen of lapped enamel that curls up between two long sheds and holds the live spark in its sting; both forelegs reach down to the landing pad in front, where the drones start,
and on the roof of the right shed a second spark burns. Silver."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_automata import *
U = InkBuilding('a_storm'); U.palette(iron=IRON); U.use('base'); PAD = .27; U.door = V((-.10, -1.16, PAD + .015)); U.door_r = .14

# ------------------------------------------------------------------ the body: a thorn along y that bends up behind (angle 0 on top, + to its left)
Y0, Z0, SB, K_ = -.44, .80, .84, 1.42
def bend(v):
    s = v.y - (Y0 + SB)
    if s <= 0: return v
    a = K_ * s; h = v.z - Z0; return V((v.x, Y0 + SB + S(a) / K_ - S(a) * h, Z0 + (1 - C(a)) / K_ + C(a) * h))
HM = frame((0, Y0, Z0), (0, 1, 0), (0, 0, 1))
B = Hull([(0, .30, .32, .30, 0), (.09, .40, .40, .38, .02), (.32, .47, .46, .44, .05), (.58, .45, .44, .42, .06), (.84, .36, .35, .34, .06), (1.10, .30, .28, .30, .05), (1.36, .25, .23, .25, .05), (1.62, .20, .19, .20, .04), (1.88, .15, .15, .15, .03), (2.10, .10, .11, .10, .02), (2.20, .07, .07, .07, 0)], HM, 2.1, 16)
n0 = len(F.new); B.body('iron', 1.5); wv = lambda q, s: (q * s + 1) / 2
B2 = 1.95
for z0, z1, off in ((1.64, 1.99, .020), (1.37, 1.74, .026), (1.10, 1.48, .032), (.82, 1.22, .038), (.52, .96, .044)):
    for s in (-1, 1):
        f = lambda q, z1=z1: z1 + .05 * (1 - wv(q, s)) - .11 * wv(q, s) ** 2; keep(B.plate(s * .02, s * B2, z0, f, off, 'field', 'ink', 1.3, 5, 2, .026, .022), 1.3); B.edge(s * .02, s * B2, f, off + .028, .022, .026, 'metal', .7, 6)
for s in (-1, 1):
    f = lambda q: .72 - .17 * wv(q, s) ** 1.4; keep(B.plate(s * .03, s * 1.92, .05, f, .055, 'field', 'ink', 1.5, 6, 4, .03, .02), 1.4); B.edge(s * .03, s * 1.92, f, .082, .032, .032, 'metal', .8, 7); B.edge(s * 1.93, s * .04, .08, .068, .026, .026, 'metal', .7, 7)
    for z in (.18, .42): rivet(B.at(s * 1.68, z, .06), B.nrm(s * 1.68, z), .032)
    for z0 in (.98, 1.24, 1.50, 1.76): B.edge(s * 2.0, s * pi, z0, .008, .034, .034, 'dark', .7, 4)
    B.edge(s * .30, s * .75, .16, .062, .012, .012, 'mark', 0, 4); B.edge(s * .30, s * .75, .24, .062, .012, .012, 'mark', 0, 4)
keep(leaf([B.at(0, .05, .05), B.at(0, .26, .085), B.at(0, .52, .088), B.at(0, .86, .16)], [.026, .058, .056, 0], .9, (0, 0, 1), 0, 'metal', .9), 1.4)
for z in (1.02, 1.28, 1.54, 1.80): leaf([B.at(0, z - .05, .05), B.at(0, z + .06, .075), B.at(0, z + .20, .15)], [.03, .036, 0], .9, (0, 0, 1), 0, 'metal', .7)
for o in F.new[n0:]: warp(o, bend)
TIP = bend(B.at(0, 2.20, 0) * .5 + B.at(pi, 2.20, 0) * .5); d_ = (TIP - bend(B.at(0, 2.02, 0) * .5 + B.at(pi, 2.02, 0) * .5)).normalized()
# the sting: two hooks round the spark
CUP = TIP + d_ * .10 + UP * .03; bowl(CUP - UP * .02, .15, .13, 'metal', 8, .9)
for s in (-1, 1): keep(leaf([TIP - d_ * .10 + V((s * .05, .02, 0)), CUP + V((s * .24, .02, .06)), CUP + V((s * .28, .0, .26)), CUP + V((s * .15, -.02, .48))], [.055, .066, .050, 0], .8, (0, -1, .2), 7, 'metal', 1., 40), 1.5)
keep(leaf([TIP - d_ * .08 + V((0, .04, 0)), CUP + V((0, .22, .03)), CUP + V((0, .22, .22)), CUP + V((0, .10, .36))], [.05, .055, .040, 0], .8, (1, 0, 0), 7, 'metal', .9, 40), 1.3)

# ------------------------------------------------------------------ the lamp, brows, mandibles: the drone's
Z = 1.95; FM = Matrix.Translation((0, -.36, Z0 + .05)) @ Matrix.Rotation(-.50, 4, 'X') @ Matrix.Diagonal((1.34,) * 3 + (1,)) @ Matrix.Translation((0, .47, -Z))
with xf(FM):
    LM = frame((0, -.47, Z + .0), (0, -.10, 1), (0, -1, -.10)); T(loft([[LM @ V((S(a) * r, y, C(a) * r)) for a in [2 * pi * i / 12 for i in range(12)]] for r, y in ((.24, .16), (.245, .02), (.20, .0))], smooth=30), 'ink', .8)
    lamp(LM, .235, None, 'metal', 12, ink=1.2)
    for s in (-1, 1):
        keep(leaf([LM @ V((s * .245, .02, .10)), LM @ V((s * .285, -.04, -.03)), LM @ V((s * .20, -.075, -.19)), LM @ V((s * .05, -.10, -.27))], [.035, .066, .062, 0], .5, (s * .6, -1, -.1), 0, 'plate', 1.1), 1.4)
        rivet(LM @ V((s * .30, -.055, -.05)), (s * .6, -1, 0), .024)
        b = lambda x, y, z: V((s * x, y, Z + z))
        keep(leaf([b(.0, -.60, .055), b(.15, -.585, .16), b(.32, -.44, .285), b(.485, -.12, .42)], [.050, .092, .078, 0], .55, (s * .35, -1, .75), 0, 'plate', 1.3), 1.5)
        leaf([b(.02, -.615, .035), b(.17, -.60, .115), b(.33, -.45, .225)], [.012, .022, 0], .9, (s * .35, -1, .4), 0, 'metal', .6)
        leaf([LM @ V((s * .10, -.03, -.24)), LM @ V((s * .16, .0, -.33)), LM @ V((s * .07, .09, -.40))], [.04, .045, 0], .7, (0, -1, 0), 0, 'metal', .8)

# ------------------------------------------------------------------ the rotor
RP = V((0, .10, 1.44)); block(Matrix.Translation((0, .10, 1.20)), [(0, .16, .16, .18, .02), (.06, .12, .12, .14, .02), (.12, .06, .06, .06, 0), (.24, .055, .055, .055, 0)], 'iron', 1., 2.2, 8, 20)
with xf(Matrix.Translation(RP) @ Matrix.Diagonal((1.21, 1.21, 1.2, 1))):
    block(Matrix.Identity(4), [(-.05, .075, .075, .075, 0), (.02, .105, .105, .105, 0), (.05, .07, .07, .07, 0)], 'iron', .9, 2., 8, 0); leaf([(0, 0, .03), (0, 0, .08), (0, 0, .19)], [.055, .055, 0], 1., (0, -1, 0), 0, 'metal', .8)
    for k in range(4):
        a = pi / 2 * k + pi / 4 + .22; d, f = V((C(a), S(a), 0)), V((-S(a), C(a), 0)); up = UP - f * .38; P = lambda r, q, z=0.: d * r + f * q + V((0, 0, z))
        keep(leaf([P(.04, 0), P(.20, .045, .005), P(.40, .035, .012), P(.56, -.03, .02), P(.67, -.15, .03)], [.030, .082, .096, .066, 0], .22, up, 0, 'field', 1.3), 1.8)
        keep(leaf([P(.10, .055, .012), P(.22, .122, .020), P(.41, .122, .030), P(.585, .035, .032), P(.69, -.16, .034)], [.012, .022, .026, .024, 0], .8, up, 0, 'metal', .8), 1.5)

# ------------------------------------------------------------------ the shop under it, the coil house behind
W = wall4(-.42, .42, -.36, .50, .56)
for sd, k in ((1, 1), (3, -1)): port(W(sd, .5 - k * .27, .26), .085); port(W(sd, .5 + k * .27, .26), .085); plates(W(sd, .5, 0), [(-.10, .10, .38), (-.42, -.24, .10), (.24, .42, .12)], sd + 3)
M = W(0, .5, .02); dec(M, lancet(.17, .42), 'metal', .006); dec(M, lancet(.135, .37), 'ink', .010); dec(M, lancet(.11, .32, .0), 'glow', .014, [1., .9, .3, 0., .4]); dec(M, [(-.007, 0), (.007, 0), (.007, .30), (-.007, .30)], 'ink', .018)
W = wall4(-.37, .37, .60, 1.40, .50)
for sd in (1, 2, 3): port(W(sd, .5, .27), .085)
for sd, r in ((1, [(-.32, -.12, .15), (.14, .34, .38)]), (2, [(-.30, -.13, .36), (.13, .30, .14)]), (3, [(-.32, -.14, .38), (.12, .33, .16)])): plates(W(sd, .5, 0), r, sd)
ROOFS = {}
hip = roof([(.48, .54, 0, 1.0), (.60, .42, 0, 1.0), (.78, .28, 0, .98)], 'field', 1.3, .04, .08, 8, pi / 8); edges(hip, .49, .78, .02, faces=range(8), k=2)
for s in (-1, 1):
    x0, x1 = sorted((s * .57, s * 1.40)); W = wall4(x0, x1, .60, 1.39, .46); so = 1 if s > 0 else 3
    if s < 0: ROOFS[s] = saw(x0, x1, .58, 1.44, .45, .30, 2, .07, over_=.06, sweep=.08, bars=3)
    else:       # the right one has one blade; the front half of its roof is a deck of enamel for the second spark
        ROOFS[s] = saw(x0, x1, 1.06, 1.46, .45, .33, 1, .07, over_=.06, sweep=.08, bars=3)
        q = [(x0 - .05, .53), (x1 + .05, .53), (x1 + .05, 1.06), (x0 - .05, 1.06)]; keep(T(loft([[V((x, y, z)) for x, y in q] for z in (.43, .485)], (True, True), 0), 'field', 1.2), 1.5); rail([(x, y, .465) for x, y in (q[3], q[0], q[1], q[2])], [(-1, 0, .3), (-.7, -.7, .3), (.7, -.7, .3), (1, 0, .3)], .026, .03, 'metal', .8)
    M = W(0, .5, .02); dec(M, [(-.27, 0), (.27, 0), (.24, .33), (0, .40), (-.24, .33)], 'metal', .005); dec(M, [(-.23, 0), (.23, 0), (.205, .29), (0, .35), (-.205, .29)], 'ink', .010)       # the hangar's mouth
    dec(M, [(-.19, 0), (.19, 0), (.17, .17), (0, .21), (-.17, .17)], 'glow', .014, [1., 1., .3, 0., .3])
    for x in (-.10, 0, .10): dec(M, [(x - .006, 0), (x + .006, 0), (x + .006, .19), (x - .006, .19)], 'ink', .018)
    for u in (.27, .73): port(W(so, u, .26), .078)
    M = W(2, .5, 0); port(M @ Matrix.Translation((-s * .12, 0, .26)), .078); plates(M, [(-.36, -.2, .16), (.16, .36, .36)], 4 + s); plates(W(so, .5, 0), [(-.10, .10, .14), (-.36, -.18, .39)], 7 + s)
    # the foreleg: a cream thigh, a steel shin, a claw on the pad's rim
    A, Kn, E = V((s * .36, -.34, .62)), V((s * .53, -.68, 1.00)), V((s * .36, -.86, PAD + .01)); T(ball(.10, A, 1, 7, 5), 'ink', .5)
    keep(leaf([A, A.lerp(Kn, .45) + UP * .05, Kn + (Kn - A) * .10], [.085, .115, .03], .8, (-s * .5, -.6, 1), 0, 'plate', 1.1), 1.5); keep(leaf([Kn - (E - Kn) * .22 + V((-s * .02, 0, 0)), Kn, Kn.lerp(E, .45) + V((s * .05, -.05, .02)), E], [0, .085, .062, .03], .85, (s * .5, -1, .3), 0, 'field', 1.1), 1.5)
    cog(frame(Kn + V((s * .03, -.07, -.01)), (s * .5, -1, .3), (0, 0, 1)), .10, 8, .02, 'metal', .7)
    for k in (-1, 0, 1): leaf([E + UP * .04, E + V((-s * .02 + k * .07, -.06 + k * s * .04, .05)), E + V((-s * .03 + k * .10, -.13 + k * s * .06, -.02))], [.03, .032, 0], .8, (0, -.4, 1), 0, 'metal', .7)
    # the hind leg, folded along the shop
    A, Kn, E = V((s * .30, .34, .64)), V((s * .53, .24, .97)), V((s * .43, .02, .0))
    keep(leaf([A, A.lerp(Kn, .5) + UP * .04, Kn], [.06, .08, .03], .8, (0, .3, 1), 0, 'plate', 1.), 1.4); keep(leaf([Kn + UP * .12, Kn, Kn.lerp(E, .5) + UP * .05, E], [0, .055, .045, 0], .9, (s, .3, .2), 0, 'metal', .9), 1.4)

# ------------------------------------------------------------------ the pads: the drones' in front, the spark's on the shed's deck
for c, k, h in ((V((0, -1.0, 0)), 1.12, PAD), (V((1.0, .785, .48)), .72, .115)):
    R = lambda r, z, n=8: [c + V((r * C(2 * pi * (i + .5) / n) * k, r * S(2 * pi * (i + .5) / n) * k, h + (z - .155) * k if z > .1 else z * k)) for i in range(n)]
    keep(T(loft([R(.40, 0), R(.37, .06), R(.36, .13), R(.33, .155)], (True, True), 0), 'iron', 1.2), 2.5); rail(R(.352, .145), [(q - c).normalized() + UP for q in R(.352, 0)], .022, .022, 'metal', .7, closed=True)
    T(loft([R(.29, .15), R(.285, .163)], (True, True), 0), 'field', .5); keep(raw(R(.20, .167), [tuple(range(8))], 'mark', 0., 0., UP), 9); keep(raw(R(.165, .170), [tuple(range(8))], 'ink', 0., 0., UP), 9)
    for i in range(4): a = pi / 2 * i + pi / 4; d = V((C(a), S(a), 0)); q = c + d * .315 * k + UP * h; leaf([q - d * .03, q, q + UP * .10], [.02, .032, 0], 1., d, 0, 'glow', .5) if h < .2 or i not in (0, 1, 3) else None
BC = V((1.0, .785, .73)); bowl(BC, .17, .15); T(loft([ring(BC + UP * z, r, r, 6) for z, r in ((-.14, .115), (-.08, .055), (.03, .05))], smooth=0), 'iron', .7)
for i in range(3): a = 2 * pi * i / 3 + pi / 6; d = V((C(a), S(a), 0)); leaf([BC + d * .195 + UP * .02, BC + d * .24 + UP * .14, BC + d * .18 + UP * .31], [.035, .032, 0], .7, d, 6, 'metal', .8, 40)
for s in (-1, 1): p = V((-1.30 if s < 0 else 1.16, 1.34, .74 if s < 0 else .62)); flagpole(p, .62, .46, .080, WIND, .016)
for a in ((-1.38, 1.44, .08, .04, .05, 0), (1.41, 1.2, .05, .14, .05, 0), (-.62, .54, .10, .04, .05, 0), (.45, -.40, .05, .08, .05, 0), (-.41, -1.41, .07, .06, .05, .4), (-.40, 1.43, .08, .05, .05, 0)): heap(*a, seed=int(abs(a[0] * 77 + a[1] * 31)))
for s in (-1, 1):
    for k, fn in enumerate(ROOFS[s]): cap_on(fn, [(.0, .05, .28), (.12, .05, .62), (.26, .05, .34), (.42, .05, .72), (.56, .05, .30), (.72, .05, .58), (.86, .05, .30), (1., .05, .5)] if (k + s) % 2 else [(.0, .05, .5), (.2, .05, .26), (.38, .05, .55), (.52, .05, .3), (.7, .05, .7), (.88, .05, .3), (1., .05, .42)], .012, 3)
U.use('worn')
for pts, w in (([(.55, .12), (.70, .24), (.58, .32), (.78, .48)], .02), ([(-.35, .30), (-.52, .42), (-.40, .48), (-.6, .62)], .018)): leaf([B.at(a, z, .068) for a, z in pts], [w, w * .7, w * .7, 0], .4, B.nrm(pts[1][0], .3), 0, 'ink', 0)
hole(surf(ROOFS[-1][0]), .60, .55, .07, .2); hole(surf(ROOFS[1][0]), .30, .50, .08, .2)
arrow(ROOFS[-1][1](.3, .5), (0, -.3, 1), (.2, -.1, .2)); arrow(B.at(.9, .30, .06), B.nrm(.9, .3), (.1, -.1, .4)); arrow(ROOFS[1][0](.7, .4), (0, -.3, 1), (-.2, -.1, .2))
U.use('base')

# ------------------------------------------------------------------ the elements
side = V(B.at(.80, .33, .075)); sM = lambda s: frame(B.at(s * .92, .32, .070), (0, .62, .45), B.nrm(s * .92, .32)) @ Matrix.Diagonal((.40, .40, .40, 1))
U.kit(beacons=[{'at': CUP + UP * .12, 'k': (.72, .72, .60)}, {'at': BC + UP * .17, 'k': (.72, .72, .62)}], embers=[{'at': (-1.0, 1.02, .78), 'k': .8}, {'at': (1.24, 1.08, .82), 'k': .7}], spires={'at': CUP - UP * .30, 'k': (.62, .62, .56), 'r': .28}, crowns=[{'at': (0, .10, 1.24), 'k': .7, 'r': .30}],
      ridges=[{'pts': [(s * .80, 1.02 if s < 0 else 1.10, .80), (s * 1.24, 1.02 if s < 0 else 1.10, .80)], 'k': .55} for s in (-1, 1)], horns=[{'at': (s * .40, -.40, .52), 's': s, 'k': .9} for s in (-1, 1)], sign=[{'M': sM(s)} for s in (-1, 1)],
      arcs=[(CUP + UP * .2, RP + V((-.5, -.4, .1))), (CUP + UP * .2, RP + V((.55, .1, .1))), (RP + V((.5, .5, .1)), BC + UP * .55)])
done(U)
