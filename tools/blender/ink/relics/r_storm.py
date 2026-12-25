"""Thunder Horn: a copper war horn, a bolt of lightning bursting from its mouth. Storm counts as one more."""
from relic import *
R = Relic('r_storm', el='Storm', col='Storm', own=('#d05c36', '#93352a', '#3a1226'))
plaque()
P = [V(q) for q in ((-.54, -.12, -.06), (-.40, -.14, -.27), (-.14, -.16, -.36), (.10, -.17, -.29), (.25, -.18, -.11), (.31, -.19, .02))]
W = [.045, .062, .095, .135, .175, .205]
horn = lambda a, b, k, pal, ink, n=9: T(tube(spline(P, 41)[a:b], [x * k for x in spline(W, 41)[a:b]], 12, n, smooth=50), pal, ink)
horn(0, 41, 1., 'own', 1.6, 24)
horn(0, 3, 1.5, 'metal', .9, 3); horn(14, 18, 1.18, 'metal', .9, 3)
# the bell: a flared gold lip, dark inside
c = P[-1]; ax = (spline(P, 41)[40] - spline(P, 41)[37]).normalized(); ax = (ax + V((0, -.22, 0))).normalized(); X = ax.cross(V((0, 1, 0))).normalized(); Y = ax.cross(X)
o = lambda h, r: ring(c + ax * h, r, r, 20, 2., X, Y)
T(loft([o(-.05, .20), o(.03, .245), o(.06, .28), o(.085, .27), o(.07, .22)], (True, False), smooth=30), 'metal', 1.3); T(loft([o(.07, .222), o(.0, .10), o(-.01, .001)], (False, False), smooth=30), 'ink', 0)
b = cut([(.02, .54), (-.24, .15), (-.05, .15), (.24, -.06), (.17, .24), (.02, .24), (.24, .54)], -.22, 'el', 2.2, .07); paint_free(b, lambda c: 1.)
R.finish(yaw=0, pitch=8)
