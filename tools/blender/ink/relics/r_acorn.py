"""Deeproot Acorn: a fat acorn that has taken root, one green shoot on it. A building grows stronger each round it stays in its place."""
from relic import *
R = Relic('r_acorn', own=('#ffc04a', '#d9822a', '#5a2a16'), wood=('#8a4f34', '#5a2e26', '#26121a'), leaf=('#7fd048', '#3f9440', '#174428'), bone=('#f6e2b4', '#c09a6c', '#4c3028'))
# the nut
T(lathe([(.03, -.60), (.07, -.53), (.24, -.46), (.39, -.32), (.475, -.10), (.49, .12), (.46, .30), (.40, .40)], 24, smooth=60), 'own', 1.8)
# the cap: a dark dome with three rows of big scales
cap = [(.42, .28), (.53, .29), (.57, .36), (.53, .52), (.40, .67), (.20, .76), (.0, .78)]
T(lathe(cap, 24, smooth=50), 'wood', 1.8)
cp = spline([V((r, 0, z)) for r, z in cap[1:]], 21)
for t0, t1, n, ph in ((17, 11, 6, .0), (13, 6, 9, .3), (8, 1, 11, 0.)):
    for i in range(n):
        a = 2 * pi * (i + ph) / n; d = V((C(a), S(a), 0)); at = lambda k, o: V((d.x * (cp[k].x + o), d.y * (cp[k].x + o), cp[k].z + o * .5)); w = cp[t1].x * pi / n * 1.02
        leaf([at(t0, .0), at((t0 + t1) // 2, .045), at(t1, .085)], [w * .7, w, 0], .30, d + UP * .5, 0, 'wood', 1.1)
for o in F.new: warp(o, lambda v: V((v.x * 1.07, v.y * 1.07, v.z)))
# the stalk and its shoot
T(tube([(0, 0, .70), (.0, 0, .82), (.05, 0, .90)], [.09, .065, .055], 8), 'leaf', 1.2)
leaf([(.02, -.02, .86), (.17, -.06, 1.02), (.40, -.08, 1.05), (.62, -.06, .90)], [.03, .15, .15, 0], .35, (0, -1, .25), 9, 'leaf', 1.6)
# the roots
for P, w in (([(.02, -.02, -.44), (-.20, -.10, -.60), (-.54, -.14, -.60), (-.80, -.10, -.86)], .13), ([(-.02, -.02, -.44), (.20, -.10, -.60), (.54, -.14, -.62), (.80, -.10, -.84)], .13), ([(0, -.02, -.44), (.02, -.12, -.72), (-.07, -.12, -.86), (.02, -.10, -1.04)], .14)):
    T(tube(P, [w, w * .95, w * .62, .012], 7, 9, smooth=30), 'bone', 1.5)
R.finish(yaw=18, pitch=12)
