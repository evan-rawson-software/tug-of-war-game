"""Keystone: the gate of a tower, held by the gold stone over its arch. Each tower upgrade also gives your units +4% health and damage."""
from relic import *
R = Relic('r_keystone', stone=('#c2c8da', '#7f86a2', '#2a2c45'), own=('#8a91b0', '#565c7d', '#1f2137'))
def block(P, pal, ink, d=.18, k=.80, bev=.05, y0=0.):
    """A stone with a chamfered face, its front drawn in (x, z)."""
    cx = sum(p[0] for p in P) / len(P); cz = sum(p[1] for p in P) / len(P); g = lambda k, y: [V((cx + (x - cx) * k, y0 + y, cz + (z - cz) * k)) for x, z in P]
    T(loft([g(1, d), g(1, -d + bev), g(k, -d)], smooth=0), pal, ink)
# the tower: a wall, its battlements, the dark way in
block([(-.47, -.60), (.47, -.60), (.42, .34), (-.42, .34)], 'own', 1.6, .22, .97, .02, .12); block([(-.54, .30), (.54, .30), (.54, .44), (-.54, .44)], 'stone', 1.4, .30, .96, .03, .10)
for x in (-.42, .42): block([(x - .13, .44), (x + .13, .44), (x + .13, .66), (x - .13, .66)], 'stone', 1.4, .28, .84, .04, .10)
T(loft([[V((x, y, z)) for x, z in ((-.21, -.60), (.21, -.60), (.21, -.16), (.13, -.02), (-.13, -.02), (-.21, -.16))] for y in (.0, -.12)], smooth=0), 'ink', 0)
# the arch
for s in (-1, 1):
    block([(s * .20, -.60), (s * .40, -.60), (s * .40, -.17), (s * .20, -.17)], 'stone', 1.2); block([(s * .20, -.15), (s * .42, -.15), (s * .40, .10), (s * .15, .06)], 'stone', 1.2)
block([(-.11, -.14), (-.24, .50), (.24, .50), (.11, -.14)], 'metal', 1.9, .34, .74, .08)
R.finish(yaw=16, pitch=10)
