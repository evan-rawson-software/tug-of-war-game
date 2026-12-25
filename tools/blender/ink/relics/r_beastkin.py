"""Primal Fang: one great fang on a cord, with a bead and a feather. Beastkin count as one more."""
from relic import *
R = Relic('r_beastkin', col='Beastkin', own=('#fff6dc', '#cdb48c', '#5a4038'), flesh=('#35c0b4', '#1a6d78', '#0e2f3c'), ownD=('#f0682c', '#a83420', '#46141a'))
plaque()
# the cord
for s in (-1, 1): T(tube([(.02 + s * .05, -.08, .30), (s * .20, -.04, .41), (s * .32, .10, .50), (s * .355, .24, .535), (s * .33, .36, .47)], [.045] * 5, 7, 13), 'leather', 1.2)
# the fang
Q = spline([(.03, -.10, .26), (.14, -.12, .06), (.14, -.12, -.20), (.0, -.12, -.42), (-.24, -.12, -.56)], 15); W = spline([.175, .185, .155, .095, 0.], 15); rs = []
for i, c in enumerate(Q):
    t = (Q[min(i + 1, 14)] - Q[max(i - 1, 0)]).normalized(); M = frame(c, -t, (-.25, -1, 0)); w = max(W[i], 1e-4); rs.append([M @ v for v in kr((0, 0, 0), w, w * .9, w * .8, w * .25, 10)])
T(loft(rs, smooth=35), 'own', 1.7)
# its gold cap
A = V((-.42, 0, .91)).normalized(); c = lambda t, r: ring(V((.03, -.10, .28)) + A * t, r, r * .95, 12, 2., (A.z, 0, -A.x), (0, 1, 0), pi / 12)
T(loft([c(-.16, .20), c(-.14, .235), c(-.05, .235), c(-.03, .205), c(.05, .19), c(.12, .13), c(.16, .05)], smooth=20), 'metal', 1.3)
# bead and feather
T(loft([ring((-.27, -.12, .36 + z), r, r, 10) for z, r in ((-.085, .03), (-.06, .07), (0, .09), (.06, .07), (.085, .03))], smooth=50), 'flesh', 1.)
f = [V((-.28, -.14, .28)), V((-.35, -.15, .12)), V((-.36, -.15, -.08)), V((-.44, -.14, -.34))]
leaf(f, [.03, .10, .10, 0], .25, (0, -1, 0), 9, 'ownD', 1.3, 60); leaf([q + V((0, -.03, 0)) for q in f[:3]] + [f[3].lerp(f[2], .3) + V((0, -.03, 0))], [.012, .014, .010, 0], .4, (0, -1, 0), 9, 'own', 0)
R.finish(yaw=-12, pitch=10)
