"""Lattice Compass: a square gold compass, its star reaching past the case over a grid. Your auras reach 2 tiles."""
from relic import *
R = Relic('r_lattice', el='Frost', own=('#c4ecff', '#5ba6e0', '#1f3f7a'), cloth=('#2c4a8c', '#1d3166', '#121c40'), flesh=('#ff5a40', '#b02432', '#4a1024'))
sq = lambda k, y, c=.80: [V((x * k, y, z * k)) for x, z in ((-1, -c), (-1, c), (-c, 1), (c, 1), (1, c), (1, -c), (c, -1), (-c, -1))]
T(loft([sq(.44, .12), sq(.47, .08), sq(.47, -.06), sq(.44, -.10), sq(.37, -.10), sq(.35, -.05), sq(.35, .0)], (True, False), smooth=0), 'metal', 1.6)
T(loft([sq(.37, .01), sq(.36, -.03)], smooth=0), 'cloth', 0)
for i in (-1, 0, 1):
    for h in (0, 1): p = [(i * .22 - .017, -.37), (i * .22 + .017, -.37), (i * .22 + .017, .37), (i * .22 - .017, .37)]; cut([(z, x) for x, z in p] if h else p, 0, 'own', 0, .01).data.transform(Matrix.Translation((0, -.045, 0)))
T(loft([ring((C(a) * .10, .0, .56 + S(a) * .10), .035, .035, 6, 2., (C(a), 0, S(a)), (0, 1, 0)) for a in [2 * pi * i / 16 for i in range(16)]], closed=True, smooth=40), 'metal', 1.1)
for i in list(range(1, 8, 2)) + list(range(0, 8, 2)):
    a = pi * i / 4; d = V((S(a), 0, C(a))); big = i % 2 == 0; L = .56 if big else .36; y = -.13 if big else -.10; w = .10 if big else .07
    leaf([V((0, y, 0)) - d * .0, V((0, y - .02, 0)) + d * .11, V((0, y, 0)) + d * L], [.03, w, 0], .6, (0, -1, 0), 0, 'flesh' if i == 0 else 'own', 1.2)
T(lathe([(.02, -.03), (.07, 0), (.05, .05), (.001, .06)], 10), 'metal', 1.).data.transform(Matrix.Translation((0, -.18, 0)) @ Matrix.Rotation(pi / 2, 4, 'X'))
R.finish(yaw=20, pitch=14)
