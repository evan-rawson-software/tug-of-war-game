"""Old Smith's Hammer: a heavy, worn forge hammer, sparks at its face. Upgrades past level 3 cost less."""
from relic import *
R = Relic('r_hammer', el='Fire', wood=('#b5733f', '#7a4527', '#33191a'), iron=('#a9b6c9', '#66718a', '#2a2b3d'))
q = lambda x, z, w, d, k=.72: [V((x, a * d, z + b * w)) for a, b in ((-1, -k), (-1, k), (-k, 1), (k, 1), (1, k), (1, -k), (k, -1), (-k, -1))]
T(loft([ring((0, 0, z), w, d, 8, 2.6) for z, w, d in ((-.62, .052, .06), (-.60, .075, .085), (-.40, .062, .072), (0, .055, .065), (.30, .066, .075), (.52, .066, .075))], smooth=30), 'wood', 1.4)
T(loft([ring((0, 0, z), w, w * 1.1, 8, 2.6) for z, w in ((-.62, .085), (-.60, .092), (-.50, .084), (-.48, .078))], smooth=20), 'metal', 1.1)
for i in range(3): T(loft([ring((0, 0, -.36 + .085 * i + dz), w, w * 1.12, 8, 2.6) for dz, w in ((0, .070), (.02, .080), (.045, .080), (.06, .070))], smooth=20), 'leather', .6)
# the head: a square face on the left, a wedge on the right
T(loft([q(-.40, .30, .185, .185), q(-.375, .30, .21, .21), q(-.27, .30, .21, .21), q(-.22, .30, .155, .155), q(-.10, .30, .15, .15), q(.10, .30, .15, .15), q(.18, .30, .155, .15), q(.40, .27, .10, .165), q(.47, .25, .022, .17)], smooth=0), 'iron', 1.6)
T(loft([q(-.095, .30, .155, .155), q(-.085, .30, .175, .175), q(.085, .30, .175, .175), q(.095, .30, .155, .155)], smooth=0), 'metal', 1.)
T(loft([ring((0, 0, z), w, w, 6) for z, w in ((.44, .05), (.51, .05), (.53, .02))], smooth=0), 'wood', .7)
for o in F.new[-3:]: warp(o, lambda v: V((v.x * 1.42, v.y * 1.3, .30 + (v.z - .30) * 1.45)))
for a, L in ((2.45, .30), (3.14, .38), (3.83, .30)): b = wedge((-.68, 0, .30 + .26 * S(a)), (C(a), 0, S(a)), L, .075, (0, -1, 0), 'el', 1.); paint_free(b, lambda c: .5)
R.finish(yaw=20, pitch=20, roll=38)
