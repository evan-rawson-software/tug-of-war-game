"""Ember Heart: a heart of charcoal that burns from inside. Fire counts as one more."""
from relic import *
R = Relic('r_fire', el='Fire', col='Fire')
plaque()
def heart(k, d, pal, ink, y=0., n=36, f=None):
    pt = lambda t: (.0300 * 16 * S(t) ** 3, .0300 * (13 * C(t) - 5 * C(2 * t) - 2 * C(3 * t) - C(4 * t)) + .02)
    P = [pt(2 * pi * i / n) for i in range(n)]; r = lambda s, yy: [V((x * s * k, y + yy, (z + .02) * s * k - .10)) for x, z in P]
    o = T(loft([r(.02, d), r(.6, d * .85), r(.93, d * .40), r(1., 0), r(.93, -d * .40), r(.62, -d * .85), r(.02, -d)], smooth=50), pal, ink)
    if f: paint_free(o, f)
    return o
heart(.80, .20, 'el', 1.7, f=lambda c: .62 - 1.35 * V((c.x, 0, c.z + .08)).length)
# charred plates over it, the fire in the gaps
M = lambda x, z: -.215 * max(0., 1 - (x / .47) ** 2 - ((z + .08) / .52) ** 2) ** .5 - .035
for pts in ([(-.40, .02), (-.36, .20), (-.24, .27), (-.14, .22), (-.17, .06), (-.30, -.04)], [(-.08, .19), (.06, .10), (.22, .27), (.13, .06), (.06, .00), (-.09, .05)], [(.27, .27), (.40, .16), (.41, .0), (.31, -.10), (.19, .04)],
            [(-.32, -.10), (-.17, .00), (-.06, -.01), (-.05, -.20), (-.14, -.33)], [(.02, -.06), (.14, .0), (.26, -.14), (.13, -.32), (.02, -.24)], [(-.07, -.27), (.0, -.30), (.08, -.36), (.0, -.50), (-.09, -.40)]):
    cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts); g = lambda k, o: [V((cx + (x - cx) * k, M(cx + (x - cx) * k, cz + (z - cz) * k) + o, cz + (z - cz) * k)) * .92 for x, z in pts]
    T(loft([g(.90, .05), g(.90, -.005), g(.62, -.04)], smooth=0), 'dark', .6)
for x, y, L, w, c in ((-.20, .02, .40, .10, -1), (.0, -.03, .56, .13, 1), (.19, .02, .42, .10, 1)): flame((x, y, .12), (x * .5, 0, 1), (c, 0, 0), L, w, (0, -1, 0), spl=9, ink=1.1)
R.finish(yaw=14, pitch=10)
