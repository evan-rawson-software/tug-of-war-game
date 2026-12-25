"""Clockwork Heart: a heart of brass plates with a turning cog in it and a key to wind it. Automata count as one more."""
from relic import *
R = Relic('r_automata', col='Automata', brass=('#f2a65a', '#a3572c', '#3f1d1c'), iron=('#c9d4e4', '#75839c', '#2b3148'))
plaque()
pt = lambda t: V((.0275 * 16 * S(t) ** 3, 0, .0285 * (13 * C(t) - 5 * C(2 * t) - 2 * C(3 * t) - C(4 * t)) - .02)); n = 40; H = [pt(2 * pi * i / n) for i in range(n)]
r = lambda s, y: [V((q.x * s, y, (q.z + .02) * s - .06)) for q in H]
T(loft([r(.90, .10), r(1., .06), r(1., -.10), r(.86, -.20), r(.80, -.20)], smooth=0), 'brass', 1.7)
# the window, its rim and the cog
D = lambda y, q, c=(0, 0): ring((c[0], y, c[1] - .01), q, q, 24, 2., (1, 0, 0), (0, 0, 1))
T(loft([D(-.19, .245), D(-.24, .25), D(-.25, .23), D(-.235, .205)], smooth=0), 'metal', 1.); T(loft([D(-.19, .21), D(-.238, .21)], smooth=0), 'ink', 0)
G = []; k = 8
for i in range(k):
    for da, q in ((-.30, .125), (-.20, .19), (.20, .19), (.30, .125)): a = 2 * pi * (i + da) / k; G.append((q * S(a), q * C(a)))
g = lambda y, s: [V((x * s, y, z * s - .01)) for x, z in G]
T(loft([g(-.23, 1), g(-.285, 1), g(-.295, .93)], smooth=0), 'iron', .9); T(loft([D(-.28, .06), D(-.33, .055), D(-.34, .03)], smooth=0), 'metal', .7)
for x, z in ((-.29, .16), (.29, .16), (0, -.36)): T(loft([ring((x, y, z), q, q, 8, 2., (1, 0, 0), (0, 0, 1)) for y, q in ((-.15, .035), (-.215, .035), (-.23, .018))], smooth=0), 'iron', .6)
# the key
def key(M):
    T(loft([[M @ v for v in ring((0, 0, z), q, q, 6)] for z, q in ((-.05, .075), (.03, .075), (.04, .04), (.20, .04))], smooth=0), 'iron', 1.)
    for s in (-1, 1): T(loft([[M @ V((s * .115 + C(a) * (.095 + .038 * C(b)), .035 * S(b), .27 + S(a) * (.085 + .038 * C(b)))) for b in [2 * pi * j / 6 for j in range(6)]] for a in [2 * pi * i / 16 for i in range(16)]], closed=True, smooth=30), 'iron', 1.2)
key(frame((.22, -.02, .22), (.75, 0, 1), (0, -1, 0)))
R.finish(yaw=-16, pitch=10)
