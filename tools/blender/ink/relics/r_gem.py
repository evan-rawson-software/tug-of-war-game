"""Rough Diamond: a dull lump of stone broken open on a bright cut diamond. Units from your buildings with poor rolls are stronger."""
from relic import *
R = Relic('r_gem', stone=('#b09a86', '#7c675a', '#33272c'), dirt=('#43323a', '#2a2029', '#130e17'), own=('#ffffff', '#f2fdff', '#a8ecff'), ownD=('#7fe9ff', '#38c4ee', '#167bb8'), skin=('#c4f6ff', '#8be4fa', '#38a8d8'), skinD=('#38b4e6', '#1c86c4', '#0f4d86'))
# the lump: its outline drawn, faceted, its front broken off round a hollow, the broken edge in teeth
O = [(-.60, -.10), (-.50, -.40), (-.18, -.56), (.16, -.50), (.44, -.46), (.60, -.14), (.52, .16), (.40, .34), (.18, .22), (.0, .30), (-.20, .26), (-.36, .46), (-.56, .24)]
K = (.76, .54, .70, .52, .72, .56, .76, .66, .92, .95, .92, .52, .74)
at = lambda y, k=1.: [V((x * k, y + .07 * (i % 2), z * k)) for i, (x, z) in enumerate(O)]
hol = lambda y, m=1.: [V((x * k * m, y - .05 * (i % 2), z * k * m)) for i, ((x, z), k) in enumerate(zip(O, K))]
T(loft([at(.34, .60), at(.18, .93), at(-.02), at(-.18, .93), hol(-.26)], (True, False), smooth=0), 'stone', 1.8)
T(loft([hol(-.26), hol(-.06, .92)], (False, True), smooth=0), 'dirt', 1.2)
# the diamond: table, crown, girdle and point
c = V((.03, -.24, .10)); n = 8; k = 1.
rr = lambda q, z, ph=0.: [c + V((C(2 * pi * i / n + ph) * q, S(2 * pi * i / n + ph) * q * .62, z)) for i in range(n)]
A, B, G, P = rr(.24, .37), rr(.41, .17), rr(.41, .13), c + V((0, 0, -.38))
def f(P_, pal, ink=1.2): raw_ = [V(p) for p in P_]; m = V((c.x, c.y + .1, c.z)); T(loft([raw_, [p + (m - p) * .12 for p in raw_]], smooth=0), pal, ink)
f(A, 'own')
CR = ['ownD', 'own', 'skin', 'own', 'skin', 'own', 'skin', 'ownD']; PV = ['skinD', 'ownD', 'skin', 'skinD', 'own', 'skin', 'skinD', 'ownD']
CR = {4: 'own', 5: 'skin', 6: 'own', 7: 'ownD'}; PV = {4: 'skin', 5: 'ownD', 6: 'skin', 7: 'skinD'}
for i in range(n):
    j = (i + 1) % n; f([A[i], A[j], B[j], B[i]], CR.get(i, 'skin')); f([B[i], B[j], P], PV.get(i, 'ownD'))
R.finish(yaw=12, pitch=8, roll=10)
