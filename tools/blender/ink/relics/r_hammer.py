"""Old Smith's Hammer: a heavy, square forge hammer, sparks at its face. Upgrades past level 3 cost less."""
from relic import *
R = Relic('r_hammer', el='Fire', wood=('#b5733f', '#7a4527', '#33191a'), iron=('#a9b6c9', '#66718a', '#2a2b3d'))
q = lambda x, w, d, k=.78: [V((x, a * d, .34 + b * w)) for a, b in ((-1, -k), (-1, k), (-k, 1), (k, 1), (1, k), (1, -k), (k, -1), (-k, -1))]
T(loft([ring((0, 0, z), w, w * 1.1, 8, 2.6) for z, w in ((-.74, .08), (-.72, .095), (-.40, .080), (.10, .078), (.60, .08), (.66, .06))], smooth=30), 'wood', 1.5)
T(loft([ring((0, 0, z), w, w * 1.1, 8, 2.6) for z, w in ((-.78, .09), (-.76, .125), (-.62, .115), (-.60, .09))], smooth=20), 'metal', 1.2)
for i in range(3): T(loft([ring((0, 0, -.52 + .10 * i + dz), w, w * 1.1, 8, 2.6) for dz, w in ((0, .088), (.02, .102), (.055, .102), (.075, .088))], smooth=20), 'leather', .6)
# the head: two square faces, narrower between them, a gold band round its middle
T(loft([q(-.50, .23, .20), q(-.47, .26, .23), q(-.30, .26, .23), q(-.22, .19, .17), q(.22, .19, .17), q(.30, .26, .23), q(.47, .26, .23), q(.50, .23, .20)], smooth=0), 'iron', 1.8)
T(loft([q(-.125, .19, .17), q(-.11, .225, .20), q(.11, .225, .20), q(.125, .19, .17)], smooth=0), 'metal', 1.2)
for a, L in ((2.5, .17), (3.14, .24), (3.78, .17)): b = wedge((-.55 + .06 * abs(S(a)), 0, .34 + .30 * S(a)), (C(a), 0, S(a)), L, .06, (0, -1, 0), 'el', 1.); paint_free(b, lambda c: .5)
R.finish(yaw=16, pitch=14, roll=36)
