"""Silverleaf Circlet: a silver circlet that rises to pointed leaves, one bright gem in front. Elves count as one more."""
from relic import *
R = Relic('r_elves', col='Elves', own=('#f4f8ff', '#a3b2cf', '#3c4668'), ownD=('#d255ff', '#7a22b8', '#3a1160'))
plaque()
at = lambda a, r, z: V((r * S(a), -r * .85 * C(a), z))
N = 40; r0 = .41
T(loft([[at(2 * pi * i / N, r0 + dr, z) for dr, z in ((0, -.42), (.04, -.38), (.04, -.24), (0, -.20), (-.025, -.20), (-.025, -.42))] for i in range(N)], closed=True, smooth=30), 'own', 1.4)
# the leaves, highest in front
for a, L, w in ((0, .80, .135), (-.62, .58, .10), (.62, .58, .10), (-1.2, .42, .085), (1.2, .42, .085), (2.6, .40, .09), (-2.6, .40, .09)):
    o = V((S(a), -C(a), 0)); f = lambda k: r0 + .02 + .10 * k * k; s = V((C(a), S(a), 0)) * (.10 * L * (0 if a == 0 else 1 if a > 0 else -1))
    leaf([at(a, f(0), -.26), at(a, f(.4), -.26 + L * .42) + s * .3, at(a, f(1), -.26 + L) + s], [w * .42, w * 1.08, 0], .40, o + V((0, 0, .1)), 9, 'own', 1.2, 0, half='steel')
# the gem in its gold setting
c = V((0, -.42, -.24)); g = lambda y, k: [c + V((x * k, y, z * k)) for x, z in ((0, .16), (.10, .055), (.10, -.055), (0, -.18), (-.10, -.055), (-.10, .055))]
T(loft([g(.02, 1.3), g(-.03, 1.3), g(-.05, 1.05)], smooth=0), 'metal', 1.1)
T(loft([g(-.04, .98), g(-.07, .92), g(-.12, .45)], smooth=0), 'ownD', .7)
R.finish(yaw=0, pitch=13)
