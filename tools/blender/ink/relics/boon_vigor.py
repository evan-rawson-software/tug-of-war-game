"""Vigor: a big red heart, a white plus on it. All your units have more health."""
from relic import *
R = Relic('boon_vigor', el='Light', col=('#3f9a52', '#286b40', '#123424'), own=('#ff4a44', '#c01a36', '#560a24'), bone=('#fffaf0', '#e6cfc8', '#6a4650'))
crest()
def h(k, y): return [V((x, y, z)) for x, z in [(.0245 * k * 16 * S(t) ** 3, .0245 * k * (13 * C(t) - 5 * C(2 * t) - 2 * C(3 * t) - C(4 * t)) - .01) for t in [2 * pi * i / 40 for i in range(40)]]]
T(loft([h(.90, .10), h(1.0, .04), h(1.0, -.05), h(.86, -.15), h(.5, -.20), h(.04, -.21)], smooth=50), 'own', 1.8)
a, b = .062, .185; T(loft([[V((x * k, y, z * k + .03)) for x, z in ((-a, -b), (a, -b), (a, -a), (b, -a), (b, a), (a, a), (a, b), (-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a))] for k, y in ((1, -.16), (1, -.25), (.86, -.27))], smooth=0), 'bone', 1.1)
R.finish(yaw=8, pitch=6)
