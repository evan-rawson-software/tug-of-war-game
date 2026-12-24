"""Lightning Rod, Ink Legend: a giant's gauntlet thrust up out of the ground, copper wound round its enamelled arm, a storm caught in its iron claws; the rod stands in the storm."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_dwarves import *
U = InkBuilding('d_storm'); whole(U); U.use('base'); U.door_r = 0
P8 = -pi / 2 - pi / 8
# ------------------------------------------------------------------ the stone it breaks out of
ft = Tw([(0, .475, .0, .02), (.10, .43, 0, .02), (.22, .385, 0, .02)], 8, P8); ft.skin('stone', 1.4); ft2 = Tw([(.18, .40, 0, .02), (.21, .42, 0, .02), (.27, .41, 0, .02)], 8, P8); ft2.skin('iron', 1.1)
for i, k in ((0, 0), (2, 3), (4, 5), (6, 1)): rune(ft.M(i, .5, .035), k, .13, .014)
for i, (x, y) in enumerate(((-.41, -.40), (-.41, .41), (.41, .41))):       # grounding posts on the corners
    d = V((x, y, 0)).normalized(); b = V((x, y, 0)); c = b - d * .05
    T(loft([ring(c + UP * z, r, None, 5, phase=.3) for z, r in ((0, .085), (.10, .06), (.30, .042))], (False, True), 0), 'iron', 1.); leaf([c + UP * .26, c + d * .02 + UP * .44, c + d * .07 + UP * .66], [.04, .034, 0], .9, d.cross(UP), 0, 'metal', .8)
    for z in (.31, .40): T(loft([ring(c + UP * (z + dz) + d * (z - .28) * .12, r, None, 6) for dz, r in ((-.022, .035), (-.015, .064), (.015, .064), (.022, .035))], (True, True), 0), 'metal', .6)
    pipe([c + UP * .33 - d * .05, c * .80 + UP * .28, c * .58 + UP * .20], .022, 'metal', 5, 5, .6)
rubble([(.24, -.43, .055), (-.10, -.44, .055), (.45, .02, .05)], 8)
for i, u0, u1, sd in ((7, .1, .9, 1), (1, .2, .95, 2), (3, .1, .8, 3), (5, .2, .9, 4)): drape(ft2.surf(i), [(u, .268, w) for u, _, w in [(mix(u0, u1, k / 4), 0, .268 - (.085 if k % 2 else .03)) for k in range(5)]], 'snow', .014, 2)
drift(-.02, .44, .16, .05, .06, 0, seed=2); drift(.44, -.16, .04, .10, .05, 0, seed=5)
# ------------------------------------------------------------------ the arm
AX = lambda z: V((-.035 * S(z * 3.6), .035 + .02 * z, z))
arm = Tw([(z, r, AX(z).x, AX(z).y) for z, r in ((.24, .33), (.36, .34), (.60, .25), (.82, .175), (.90, .165))], 8, P8); arm.skin('field', 1.5, cap=(False, False))
P = []
for i in range(27):
    t = i / 26; z = mix(.32, .80, t); a = -pi / 2 - .5 + t * 2 * pi * 3.05; r, x, y = arm.at(z); P.append(V((x + (r + .012) * C(a), y + (r + .012) * S(a), z)))
T(tube(P, [.030] * 27, 5, None, smooth=0), 'metal', .8)        # the winding
cuff = Tw([(.85, .19, AX(.87).x, AX(.87).y), (.88, .245, AX(.88).x, AX(.88).y), (.93, .25, AX(.93).x, AX(.93).y), (.97, .20, AX(.97).x, AX(.97).y)], 8, P8); cuff.skin('metal', 1.1)
# ------------------------------------------------------------------ the hand: a cup and five claws
O_ = V((-.01, .055, 1.24)); R0 = .205; w = AX(.95)
T(loft([ring(w + UP * (z - .95) + V((.01 * k, 0, 0)), r, r * .92, 8, phase=pi / 8) for k, (z, r) in enumerate(((.93, .175), (1.0, .215), (1.08, .25), (1.13, .225), (1.13, .15), (1.06, .10)))], (False, True), 0), 'iron', 1.4, back=('ink', lambda p: p.normal.z > .6))
def claw(a, w, r=.29, top=1.0):
    """A finger of plates: three lames, each hollow behind the next, black in the joints, and a long copper talon."""
    d = V((C(a), S(a), 0)); c = V((O_.x, O_.y, 0)); q = [c + d * r * .74 + UP * 1.03, c + d * r * 1.22 + UP * 1.15, c + d * r * 1.16 + UP * (1.35 * top), c + d * r * .72 + UP * (1.49 * top), c + d * .035 + UP * (1.55 * top)]
    for i, k in ((0, 1.), (1, .94), (2, .80)):
        e = (q[i + 1] - q[i]).normalized(); limb(q[i] - e * .03, q[i + 1] + e * .03, [(0, w * k * .55), (1, w * k * .5)], 'ink', 5, .3, 0, d, 0)
        limb(q[i] - e * .012, q[i + 1], [(0, w * k * .85), (.10, w * k * 1.22), (.5, w * k * 1.0), (.93, w * k * .66), (.94, w * k * .4)], 'iron', 6, 1.1, .55, d, 0)
    e = (q[4] - q[3]).normalized(); keep(leaf([q[3] - e * .05 - d * .01, q[3].lerp(q[4], .35) + UP * .035, q[4] + UP * .0], [w * .80, w * .66, 0], .85, d + UP * .5, 0, 'metal', 1.), 2)
    for k in (1, 2): leaf([q[k] - UP * .03, q[k] + d * w * 1.1 + UP * .02, q[k] + d * w * 1.5 + UP * .11], [w * .5, w * .42, 0], .8, d.cross(UP), 0, 'metal', .7)       # studs on the knuckles
for n, a in enumerate((-54, 18, 90, 162, 234)): claw(a * pi / 180, .060 + .006 * (n in (1, 2)), .29 if n else .275, .97 if n == 0 else 1.)
orb = ball(R0, O_, n=9, rings=6, smooth=0); vs = orb.data.vertices; orb['freev'] = [clamp(.55 + .55 * ((v.co - O_) / R0).dot(V((-.55, -.55, .62)))) for v in vs]; T(orb, 'glow', 1.)
# the rod
rod_ = [(1.38, .040), (1.60, .034), (1.61, .072), (1.66, .072), (1.67, .032), (1.76, .030), (1.77, .056), (1.81, .056), (1.82, .026), (1.94, .034), (2.12, .002)]
T(loft([ring((O_.x + .015 * (z - 1.4), O_.y, z), r, None, 6) for z, r in rod_], (True, True), 0), 'metal', 1.)
for s in (-1, 1): keep(leaf([(O_.x, O_.y, 1.88), (O_.x + s * .10, O_.y, 1.91), (O_.x + s * .12, O_.y, 2.05)], [.022, .024, 0], .8, (0, -1, 0), 0, 'metal', .7), 2)
pennant((O_.x + .02, O_.y + .01, 1.74), .46, .085, (.8, .35, 0), .05, .04, 9)
SG = shield(place((-.03, -.275, .56), (.50, .55, .27), (-.30, 0, 0)), 1); SG['M'] = place((-.03, -.33, .60), .52, (-.30, 0, 0)); SG.pop('on')
U.use('worn'); crack(ft, 7, [(.2, .20), (.45, .12), (.3, .03)], .02); crack(arm, 1, [(.2, .80), (.6, .66), (.35, .56), (.7, .44)], .018); arrow(arm.p(6, .5, .55), arm.nrm(6, .55), (-.2, 0, .4))
U.use('base')
U.kit(beacons={'at': O_ + UP * .06, 'k': .72}, spires={'at': (O_.x, O_.y, 1.12), 'r': .32, 'k': .60}, crowns={'at': (AX(.9).x, AX(.9).y, .88), 'r': .24, 'k': .50}, ridges=[{'pts': [(-.38, -.37, .24)], 'k': .45}, {'pts': [(.38, .38, .24)], 'k': .45}],
      arcs=[(V((-.44, -.43, .66)), O_ + UP * .4), (V((.44, .44, .66)), O_ + UP * .4), (V((-.44, .44, .66)), O_ + UP * .3)], sign=SG, no_feet=[(.40, -.40)])
U.finish()
