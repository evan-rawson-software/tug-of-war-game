"""Surveyor's Stakes: stakes, a taut cord and a red flag round a corner of tiles. You start every battle with 6 more."""
from relic import *
R = Relic('r_stakes', el='Light', wood=('#e0a05c', '#96592f', '#3a1c1a'), leaf=('#93c448', '#5c9440', '#24492e'), own=('#cfe886', '#83b04c', '#35602f'), flesh=('#f0432f', '#e2321f', '#7c1424'), hair=('#fff6d8', '#dcb878', '#5a3420'))
n = .26
for i in (-1, 0):
    for j in (-1, 0):
        x, y = (i + .5) * n * 2, (j + .5) * n * 2; q = lambda k, z: [V((x + a * k, y + b * k, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        T(loft([q(n - .01, -.40), q(n - .01, -.27)], smooth=0), 'dirt', 1.3); T(loft([q(n, -.27), q(n, -.21), q(n - .03, -.185)], smooth=0), 'own' if (i + j) % 2 else 'leaf', 1.1)
def stake(x, y, h, foot, w=.075):
    """A square stake sharpened at the foot, bound with cord."""
    c = lambda k, z: [V((x + a * k, y + b * k, z)) for a, b in ((-1, -.6), (-.6, -1), (.6, -1), (1, -.6), (1, .6), (.6, 1), (-.6, 1), (-1, .6))]
    T(loft([c(.004, foot), c(w, foot + .24), c(w, h - .10), c(w * 1.25, h - .09), c(w * 1.25, h - .02), c(w * .9, h)], smooth=0), 'wood', 1.6); T(loft([c(w * 1.3, z) for z in (-.09, .0)], smooth=0), 'hair', .9)
e = .56; stake(-e, -e, 1.24, -.60, .098); stake(-e, e, .14, -.50, .088); stake(e, -e, .14, -.50, .088)
for a, b in (((-e, -e), (-e, e)), ((-e, -e), (e, -e))): T(tube([(*a, -.045), (*b, -.045)], [.042, .042], 6, 2), 'hair', 1.1)
d = V((.7, -.7, 0)); k = V((.7, .7, 0))
sheet(lambda u, v: V((-e, -e, 1.18)) + d * (.06 + .84 * u) + k * (.06 * S(u * 6) - .06) + V((0, 0, -.52 * v * (1 - u) - .26 * u)), 8, 4, .02, 'flesh', 'flesh', 1.6, 40, ref=(5, 5, 0))
R.finish(yaw=45, pitch=37)
