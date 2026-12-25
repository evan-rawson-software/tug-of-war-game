"""Drillmaster's Whistle: a steel whistle on a red cord, blown hard. Units of one type attack faster."""
from relic import *
R = Relic('r_drill', el='Light', own=('#ea3b36', '#a01a30', '#460c20'), iron=('#c3cedd', '#76829c', '#2c3046'), hair=('#ffd03c', '#ff9d1e', '#a8480f'))
X, Z = (1, 0, 0), (0, 0, 1); W = .18; c = (.10, -.14)
disc = lambda r, y: ring((c[0], y, c[1]), r, r, 28, 2., X, Z)
T(loft([disc(.33, W), disc(.36, W - .03), disc(.36, -W + .03), disc(.33, -W)], smooth=20), 'iron', 1.6)
T(loft([disc(.30, -W + .01), disc(.30, -W - .03), disc(.25, -W - .03), disc(.24, -W + .01)], (False, False), smooth=20), 'iron', .8)
for z in (.005, -.155): cut([(c[0] + x, c[1] + z + dz) for x, dz in ((-.19, -.09), (0, .04), (.19, -.09), (.19, .02), (0, .15), (-.19, .02))], 0, 'own', .7, .04, on=lambda x, z: -W - .02)      # a sergeant's stripes
# the mouthpiece, and the slot where the sound comes out
P = lambda k, y: [V((x, y, z)) for x, z in ((-.60, .05 + k), (-.60, .22 - k), (-.02, .22 - k), (-.10, -.04), (-.20, -.02 + k))]
T(loft([P(.012, W - .01), P(0, W - .03), P(0, -W + .03), P(.012, -W + .01)], smooth=0), 'iron', 1.4)
box((-.60, 0, .03), (.10, 2 * W + .03, .21), 'metal', 1.)
T(loft([[V((x, y, z)) for x, z in ((-.02, .10), (-.02, .215), (.14, .205), (.10, .10))] for y in (-W - .01, W + .01)], smooth=0), 'ink', .4)
# the blast
for x, a, L in ((-.04, -.42, .28), (.10, .05, .36), (.27, .52, .28)): b = V((x, 0, .30)); d = V((S(a), 0, C(a))); leaf([b, b + d * L * .65, b + d * L], [.025, .07, 0], .3, (0, -1, 0), 0, 'hair', 1.)
# the ring and the cord
T(loft([[V((.50 + C(a) * (.075 + .03 * C(b)), .03 * S(b), -.24 + S(a) * (.075 + .03 * C(b)))) for b in [2 * pi * k / 6 for k in range(6)]] for a in [2 * pi * i / 16 for i in range(16)]], closed=True, smooth=40), 'metal', .9)
T(tube([(.52, 0, -.28), (.57, -.02, -.50), (.36, -.03, -.66), (.0, .0, -.66), (-.32, .06, -.52), (-.40, .10, -.25), (-.34, .12, .05)], [.045] * 7, 8), 'own', 1.2)
R.finish(yaw=-14, pitch=14)
