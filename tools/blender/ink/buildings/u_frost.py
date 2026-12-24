"""Bone Chill Obelisk, Ink Legend: a dead giant's hand breaks out of the frozen ground and holds up a grave obelisk whose tip is the frost itself.
Painted panels and a wound cloth carry its side's colour; at its foot a skeleton is already hauling itself out: what the building does (Silver)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_undead import *
U = setup('u_frost'); U.door_r = 0
# ------------------------------------------------------------------ the ground bursts open round a wrist
for i, (a, r, L, w) in enumerate(((.55, .30, .20, .13), (1.35, .33, .24, .14), (2.2, .31, .22, .15), (3.0, .33, .26, .14), (3.9, .33, .22, .15), (4.75, .31, .24, .13), (5.6, .31, .17, .12))):
    d = polar(a); slab(d * (r + .02) - UP * .02, UP * 1.0 + d * .52, L * (1.45 if i in (0, 1, 6) else 1.15), w * 1.1, .05, d + UP * .6, 20 + i, 'dirt' if i % 2 else 'stone', 1., top=.62); warp(F.new[-1], lambda v: V((clamp(v.x, -.495, .495), clamp(v.y, -.495, .495), v.z)))
T(loft([[polar(2 * pi * i / 9 + .2 * k) * r * (1 + .15 * S(i * 2.3)) + UP * z for i in range(9)] for r, z, k in ((.43, .0, 0), (.33, .10, 0), (.20, .16, 0), (.12, .15, 0))], (False, True), 0), 'dirt', 1.)
for s in (-1, 1): limb((s * .11 + .02, .05 * s, .06), (s * .055, .03 * s, .40), [(0, .058), (.35, .052), (.7, .072), (1, .06)], 'bone', 7, 1.1, .3, (s * .3, -1, 0), 0)
T(loft([kr((0, 0, z), rx, y, y, .02, 8) for z, rx, y in ((.28, .06, .05), (.32, .125, .10), (.38, .14, .115), (.42, .09, .08))], (True, True), 0), 'bone', 1.)
# ------------------------------------------------------------------ the obelisk
OB = Tw([(.44, .10, .0, .0), (.54, .225, .0, .0), (1.22, .150, -.045, .035)], 4, -3 * pi / 4); OB.skin('stone', 1.4)
top = OB.at(1.22); TC = V((top[1], top[2], 1.22)); ax = (V((-.045, .035, .76))).normalized()
CAP = Tw([(1.19, .180, -.043, .034), (1.23, .198, -.046, .036), (1.28, .170, -.049, .038)], 4, -3 * pi / 4); CAP.skin('metal', 1.)
RUN = (((-.030, .0), (.030, .10), (-.026, .16), (.026, .27)), ((.0, .0), (.0, .26), (-.030, .18)), ((-.03, .02), (.0, .12), (.03, .02), (.0, .12), (.0, .27)), ((.028, .0), (-.028, .08), (.028, .17), (-.02, .26)))
for i in range(4):
    q = lambda u, z, o=.006: OB.p(i, u, z, o); P = [q(.09, .56), q(.91, .56), q(.89, 1.10), q(.5, 1.185), q(.11, 1.10)]; raw(P, [(0, 1, 2, 3, 4)], 'field', 0., 0., OB.nrm(i, .7))
    B = P + [P[0]]
    for a, b in zip(B, B[1:]): leaf([a, b], [.010, .010], .8, OB.nrm(i, .7), 0, 'metal', .45)
    M = OB.M(i, .5, .84)
    for a, b in zip(RUN[i], RUN[i][1:]) if i else (): rib([(M @ V((a[0], -.014, a[1])), OB.nrm(i, .7)), (M @ V((b[0], -.014, b[1])), OB.nrm(i, .7))], .012, 'glow', 1., ends=(1, 1))
for i in range(4): a = -3 * pi / 4 + pi / 2 * i; d = V((C(a), S(a), 0)); thorn(CAP.v(i, 1.25) - d * .02, UP + d * .30, .25, .034, 'metal', -d * .42, .8)      # four prongs: the frost they hold is the tip
# ------------------------------------------------------------------ the hand: four fingers behind and to the right, the thumb in front on the left
def finger(a, k, side=0., r0=.215, z0=.47, claw=.24):
    d = polar(a); t = d.cross(UP) * side; W = d * .07 + UP * .37; P = [d * r0 + UP * z0, d * (r0 + .135) + UP * (z0 + .16 * k) + t * .3, d * (r0 + .125) + UP * (z0 + .37 * k) + t * .7, d * (r0 - .005) + UP * (z0 + .54 * k) + t]
    for (p, q), r in zip(((W, P[0]), (P[0], P[1]), (P[1], P[2]), (P[2], P[3])), (.050, .056, .050, .043)):
        keep(limb(p, q, [(.05, r * .75), (.13, r * 1.32), (.34, r * .84), (.66, r * .80), (.87, r * 1.28), (.95, r * .75)], 'bone', 7, 1.2, .30, d + UP * .2, 0), 1.6)
    for q in P[:3]: T(ball(.036, q, 1, 6, 3, 0), 'ink', 0)
    b = P[3]; keep(thorn(b - UP * .015 + d * .01, UP * .60 - d * .62, claw * k, .046, 'metal', -d * .30 - UP * .16, .9, 5), 1.6)
for a, k, s in ((.72, .90, -.02), (1.66, 1.06, .0), (2.60, 1.12, .02), (3.55, 1.0, .02)): finger(a, k, s)
finger(5.20, .76, .05, claw=.26)
# ------------------------------------------------------------------ the cloth wound round it, its tails in the wind
for z0, z1, o in ((.60, .76, .016), (.71, .60, .024)):
    rs = []
    for i in range(5): p = OB.v(i % 4, mix(z0, z1, i / 4)); n = (p - V((*OB.at(p.z)[1:], p.z))).normalized(); rs.append([p + n * o + UP * .040, p + n * (o + .022), p + n * o - UP * .040, p - n * .03])
    T(loft(rs, (True, True), 0), 'team', .8)
pennant(OB.p(1, .45, .72, .03), .40, .062, (.55, .75, 0), .14, .05, 9); pennant(OB.p(3, .4, .68, .03), .36, .055, (-.2, .9, 0), .14, .05, 8)
rags(OB.p(0, .02, .67, .03), OB.p(0, .70, .62, .03), .50, (.10, -1, 0), 4, 8, flare=.20)
# ------------------------------------------------------------------ one of the raised, at its foot; frost on the edges
SKM = frame((-.20, -.375, .19), (.05, .15, 1), (-.10, -1, -.05)); skull(SKM, .64)
for s in (-1, 1): bones((-.20 + s * .06, -.34, .09), (-.20 + s * .135, -.35, .075), .018); bones((-.20 + s * .135, -.35, .08), (-.20 + s * .15, -.40, .19 if s < 0 else .02), .016)
hand(frame((-.35, -.40, .19), (-.15, -.10, 1), (0, 1, .1)), -1, .72, ln=.17, w=.015); hand(frame((-.05, -.39, .03), (.1, -1, .12), (0, .1, 1)), 1, .60, ln=.15, w=.015)
grave(frame((.38, .38, 0), (.18, .12, 1), (.6, -.8, 0)), .085, .30, .035, 3)
for a, L in ((.15, .46), (.75, .48), (-.35, .40), (-1.0, .46), (1.5, .46), (2.4, .5), (-2.0, .46)): b, t = polar(a), polar(a).cross(UP); rib([(b * .22 + UP * .165, b * .7 + UP), (b * .33 + t * .03 + UP * .112, b + UP), (b * .39 - t * .02 + UP * .058, b + UP), (b * L + UP * .012, UP)], .014, 'glow' if a in (.15, -1.0, 2.4) else 'ink')
heap((-.38, .36, 0), .05, 2, .24, 5); grave(frame((-.41, .02, 0), (-.18, .0, 1), (-.8, -.6, 0)), .07, .24, .03, 0)
for a in ((.10, -.40, .13, .06, .05, .1), (-.42, -.16, .07, .10, .05, 0), (.42, .10, .06, .13, .06, 0), (0, .42, .16, .05, .06, 0)): drift(*a, seed=int(abs(a[0] * 77)))
for i in range(4): drape(lambda u, w, i=i: (CAP.p(i, u, max(1.195, 1.28 - w)), CAP.nrm(i, 1.25)), zig(2, .02, .98, .02, .085, 5 + i), 'snow', .012, 2)
U.use('worn'); crack(OB, 0, [(.8, 1.16), (.55, 1.04), (.70, .94), (.4, .80)], .018); crack(OB, 1, [(.2, 1.12), (.5, .98), (.35, .86), (.6, .72)], .018); crack(OB, 2, [(.7, 1.1), (.4, .92), (.6, .72)], .018); arrow(OB.p(1, .6, 1.02), OB.nrm(1, .9), (.0, -.2, .5)); arrow(OB.p(0, .3, 1.0), OB.nrm(0, .9), (-.2, 0, .5))
U.use('base')
U.kit(sign={'M': OB.M(0, .5, .95) @ Matrix.Translation((0, -.02, 0)) @ Matrix.Diagonal((.36, .36, .36, 1))}, beacons={'at': TC + V((-.004, .003, .09)), 'k': .72}, spires={'at': TC - UP * .16, 'r': .20, 'k': .52}, crowns=[{'at': TC - UP * .22, 'r': .21, 'k': .62}], horns=[{'at': (s * .24, .0, .26), 's': s, 'k': .8} for s in (-1, 1)])
U.finish()
