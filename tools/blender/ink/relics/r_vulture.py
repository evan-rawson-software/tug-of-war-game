"""Vulture's Eye: a fierce orange eye over a hooked beak. More damage to enemies that are slowed, stunned, frozen or burning."""
from relic import *
R = Relic('r_vulture', skin=('#7a7299', '#463f66', '#1f1a33'), own=('#ffa01f', '#e8560f', '#6a1a0c'), ownD=('#fff6e2', '#ab9fb8', '#3a3350'), bone=('#ffe2a0', '#cf9a52', '#5c3a2c'), iron=('#4a4460', '#2f2a44', '#17131f'))
# the ruff, the bald skull and the beak, seen from its side
for i in range(5): a = 2.75 + .42 * i; d = V((C(a), 0, S(a))); leaf([d * .26, d * .50, d * (.70 + .06 * (i % 2))], [.10, .135, 0], .35, (0, -1, 0), 0, 'ownD', 1.4)
E_ = lambda y, k, pts: [V((x * k, y, z * k)) for x, z in pts]
hd = [(.26, .28), (.08, .42), (-.18, .41), (-.38, .26), (-.44, .0), (-.36, -.26), (-.14, -.38), (.12, -.32), (.26, -.16)]
T(loft([E_(.12, .8, hd), E_(.08, 1, hd), E_(-.08, 1, hd), E_(-.16, .80, hd)], smooth=0), 'skin', 1.7)
B = [V((.14, -.03, .06)), V((.36, -.03, .15)), V((.53, -.03, .00)), V((.54, -.03, -.24)), V((.41, -.03, -.48))]
leaf(B, [.24, .20, .16, .10, 0], .55, (0, -1, 0), 13, 'bone', 1.7); Q = spline(B, 13); W = spline([.24, .20, .16, .10, 0], 13)
leaf([q + V((0, -.02, 0)) for q in Q[8:]], [q * 1.06 for q in W[8:]], .55, (0, -1, 0), 0, 'iron', 1.2)
leaf([V((.36, -.16, .17)), V((.46, -.15, .13))], [.012, .034], .4, (0, -1, 0), 0, 'ink', 0)
# the eye under its brow
D = lambda y, q, c=(-.05, .02): ring((c[0], y, c[1]), q, q, 20, 2., (1, 0, 0), (0, 0, 1))
T(loft([D(-.12, .285), D(-.19, .28), D(-.20, .24)], smooth=0), 'ink', .8); T(loft([D(-.18, .24), D(-.22, .22), D(-.23, .18)], smooth=0), 'own', .6); T(loft([D(-.22, .095), D(-.245, .09)], smooth=0), 'ink', 0)
leaf([V((-.14, -.255, .12)), V((-.07, -.255, .07))], [.042, .025], .4, (0, -1, 0), 0, 'snow', 0)
leaf([V((.30, -.20, .06)), V((-.02, -.25, .25)), V((-.48, -.16, .48))], [.075, .115, 0], .5, (0, -1, 0), 7, 'skin', 1.5)
R.finish(yaw=-12, pitch=8)
