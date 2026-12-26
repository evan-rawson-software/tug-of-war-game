"""Weaver's Spindle: a spool fat with purple thread, a needle through it. A building's trait spreads to the ones that touch it."""
from relic import *
R = Relic('r_thread', own=('#c65cff', '#7f2bd0', '#34106a'), wood=('#f0b060', '#b06a34', '#4a221e'), iron=('#eef4ff', '#93a4c8', '#2e3452'), ownD=('#e08cff', '#9a3ce0', '#4a1888'))
M = Matrix.Rotation(math.radians(-14), 4, 'Y')
def L(prof, pal, ink, sm_=20): o = T(lathe(prof, 26, smooth=sm_), pal, ink); o.data.transform(M); o.data.update(); return o
for s in (-1, 1): L([(.10, s * .40), (.40, s * .40), (.46, s * .44), (.46, s * .53), (.41, s * .57), (.16, s * .57), (.13, s * .67), (.0, s * .67)], 'wood', 1.6)
n = 6; H = .82; p = []
for i in range(n):
    z = -H / 2 + H * i / n; b = .32 + .07 * S(pi * (i + .5) / n); p += [(b - .045, z), (b + .01, z + H / n * .2), (b + .02, z + H / n * .5), (b + .01, z + H / n * .8)]
L(p + [(.28, H / 2)], 'own', 1.7, 60)
# the needle, its eye at the upper right
a, b = V((-.78, -.24, -.40)), V((.72, -.24, .50)); d = (b - a).normalized(); X = V((-d.z, 0, d.x)); E_ = b
T(tube([a, a + d * .25, a + d * 1.2, b - d * .12], [.002, .05, .062, .062], 8, 8), 'iron', 1.5)
c = b + d * .04
T(loft([[c + d * (C(t) * (.19 + .045 * C(q))) + X * (S(t) * (.085 + .045 * C(q))) + YY * .045 * S(q) for q in [2 * pi * k / 8 for k in range(8)]] for t in [2 * pi * i / 18 for i in range(18)]], closed=True, smooth=50), 'iron', 1.3)
# the thread that trails from it
T(tube([c + YY * .10, c + V((.03, -.09, -.02)), c + V((.13, -.10, -.34)), c + V((-.02, -.12, -.70)), c + V((-.10, -.12, -.98)), c + V((.10, -.12, -1.10)), c + V((.26, -.10, -.96))], [.05] * 6 + [.03], 7, 30), 'ownD', 1.3)
R.finish(yaw=0, pitch=16)
