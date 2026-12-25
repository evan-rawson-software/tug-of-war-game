"""Surgeon's Satchel: a leather doctor's bag with a red heart on it. Your units heal fully at the end of each round."""
from relic import *
R = Relic('r_satchel', hide=('#a84e2c', '#6d2a1f', '#2c1016'), own=('#ef3340', '#a51432', '#4a0a22'), wood=('#5e2c22', '#3a1a1a', '#1a0b12'))
q = lambda z, w, d, p=5.: ring((0, 0, z), w, d, 24, p)
T(loft([q(-.42, .50, .22), q(-.38, .54, .26), q(-.10, .53, .25), (q(.16, .46, .17)), q(.30, .40, .075, 4)], smooth=35), 'hide', 1.7)
T(loft([q(-.44, .52, .24), q(-.40, .57, .285), q(-.31, .57, .285), q(-.29, .54, .26)], smooth=20), 'wood', 1.)
# the gold frame it opens at, its clasp, and the handle
T(loft([q(.25, .42, .09), q(.27, .45, .115), q(.35, .45, .115), q(.37, .42, .09)], smooth=20), 'metal', 1.2)
T(tube([(-.22, 0, .34), (-.21, 0, .50), (-.10, 0, .58), (.10, 0, .58), (.21, 0, .50), (.22, 0, .34)], [.045, .045, .055, .055, .045, .045], 8), 'wood', 1.2)
for s in (-1, 1): T(tube([(s * .22, 0, .34), (s * .22, 0, .43)], [.065, .06], 8, 2, smooth=20), 'metal', .8)
T(loft([ring((0, y, .29), w, w * 1.1, 8, 3, (1, 0, 0), (0, 0, 1)) for y, w in ((-.05, .075), (-.15, .075), (-.17, .05))], smooth=20), 'metal', .9)
# the heart on its patch
F0 = lambda z: -.255 + .24 * max(0, z + .10) ** 1.2
disc = [(.27 * C(2 * pi * i / 24), .27 * S(2 * pi * i / 24) - .06) for i in range(24)]
cut(disc, -.02, 'mark', .9, .04, on=lambda x, z: F0(z))
def h(k, y): return [V((x, F0(z) + y, z)) for x, z in [(.0128 * k * 16 * S(t) ** 3, .0128 * k * (13 * C(t) - 5 * C(2 * t) - 2 * C(3 * t) - C(4 * t)) - .035) for t in [2 * pi * i / 28 for i in range(28)]]]
T(loft([h(1, .0), h(1, -.06), h(.72, -.105), h(.05, -.12)], smooth=50), 'own', 1.)
R.finish(yaw=20, pitch=14)
