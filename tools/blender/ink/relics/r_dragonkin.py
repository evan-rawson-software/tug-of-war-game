"""Ember Fang: a dragon's fang, black as coal and split by the fire still in it, in its crimson scales. Dragonkin count as one more."""
from relic import *
R = Relic('r_dragonkin', col='Dragonkin', el='Fire', own=('#6a5058', '#38262f', '#170e15'), flesh=('#e0342e', '#971a2c', '#430c20'), hair=('#ffd23c', '#ff8a1c', '#c8380f'), bone=('#fff6c4', '#ffe07a', '#e08a20'), hide=('#b01f2c', '#7c1526', '#340818'))
plaque()
# the fang, curved the other way than the Primal Fang and broader
Q = spline([(-.06, -.12, .20), (-.17, -.14, .02), (-.17, -.15, -.20), (-.04, -.15, -.42), (.20, -.15, -.60)], 17); W = spline([.235, .245, .205, .125, 0.], 17); rs = []
for i, c in enumerate(Q):
    t = (Q[min(i + 1, 16)] - Q[max(i - 1, 0)]).normalized(); M = frame(c, -t, (.2, -1, 0)); w = max(W[i], 1e-4); rs.append([M @ v for v in kr((0, 0, 0), w, w * .85, w * .8, w * .22, 10)])
T(loft(rs, smooth=30), 'own', 1.8)
# the fire in the split: a jagged crack from the root to near the point, brighter inside
def split(k, y, pal, a, b):
    P = [(-.09, .16), (-.12, .02), (-.19, -.08), (-.13, -.18), (-.12, -.30), (-.02, -.40), (.06, -.50)]
    leaf([V((x, y - .05 * S(pi * i / 6), z)) for i, (x, z) in enumerate(P)][a:b], [.10 * k, .085 * k, .10 * k, .06 * k, .075 * k, .035 * k, 0][a:b], .25, (0, -1, 0), 0, pal, .4 if k == 1 else 0)
split(1, -.315, 'hair', 0, 7); split(.45, -.345, 'bone', 0, 7)
# its scales: three rows that lap over the root
for z, r, n, L, ph in ((.18, .27, 7, .20, 0.), (.29, .285, 6, .21, .5), (.40, .25, 6, .20, 0.)):
    for j in range(n):
        a = (-1.35 + 2.7 * (j + ph) / (n - 1)) if j + ph <= n - 1 else 9
        if a == 9: continue
        o = V((S(a), -C(a), 0)); p = V((-.02, -.03, z)) + V((o.x * r, o.y * r * .9, 0))
        leaf([p + o * -.02 + V((0, 0, .08)), p + o * .035 + V((0, 0, -.03)), p + o * .02 + V((0, 0, -L * .8))], [.09, .105, 0], .5, o + V((0, 0, .15)), 0, 'flesh', 1.5, half='hide')
T(loft([ring((-.02, -.02, z), r, r * .9, 12) for z, r in ((.20, .18), (.34, .22), (.46, .20), (.52, .10))], smooth=30), 'flesh', 1.2)
# and flames out of the root
flame((-.02, -.04, .44), (.05, 0, 1), (1, 0, 0), .40, .16, (0, -1, 0), spl=12, ink=1.4); flame((-.20, .0, .42), (-.4, 0, 1), (-1, 0, 0), .26, .09, (0, -1, 0), spl=9, ink=1.1); flame((.17, .0, .42), (.45, 0, 1), (1, 0, 0), .24, .085, (0, -1, 0), spl=9, ink=1.1)
for o in F.new[2:]: o.data.transform(Matrix.Translation((.04, 0, -.05)) @ Matrix.Scale(.80, 4)); o.data.update()
R.finish(yaw=6, pitch=8)
