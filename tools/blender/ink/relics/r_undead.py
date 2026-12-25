"""Gravebound Phylactery: a soul alight in a vessel of iron and bone, bound in chains. Undead count as one more."""
from relic import *
R = Relic('r_undead', col='Undead', own=('#7dffb4', '#1fbf86', '#0c4a44'), iron=('#4d5170', '#2c2e44', '#141320'), stone=('#9aa3c2', '#565d7e', '#23253a'), bone=('#fff6dc', '#b9a68c', '#594a55'))
plaque()
h = lambda z, r: ring((0, .02, z), r * .95, r * .8, 6, 2., phase=pi / 6)
T(loft([h(-.58, .01), h(-.49, .08), h(-.42, .22), h(-.37, .33), h(-.29, .33), h(-.27, .27)], smooth=0), 'iron', 1.5)
T(loft([h(-.30, .28), h(-.10, .355), h(.12, .355), h(.27, .25)], smooth=0), 'own', 1.4)
T(loft([h(.23, .26), h(.24, .34), h(.31, .34), h(.38, .20), h(.42, .09), h(.46, .07)], smooth=0), 'iron', 1.5)
T(loft([[V((C(a) * (.065 + .03 * C(b)), .03 * S(b), .50 + S(a) * (.065 + .03 * C(b)))) for b in [2 * pi * k / 6 for k in range(6)]] for a in [2 * pi * i / 14 for i in range(14)]], closed=True, smooth=40), 'metal', 1.)
for a in range(6): a = pi / 6 + a * pi / 3; f = lambda r, z: (.95 * r * C(a), .02 + .8 * r * S(a), z); T(tube([f(.29, -.30), f(.365, -.10), f(.365, .12), f(.27, .25)], [.030] * 4, 4, 7, smooth=0), 'iron', .8)
# the skull before the light
sk = lambda z, rx, f, p=2.4: [V((v.x * .98, v.y - .26, v.z + .02)) for v in kr((0, 0, z), rx, f, .10, .012, 14, p=p)]
T(loft([sk(-.23, .085, .10), sk(-.13, .10, .13), sk(-.10, .15, .12), sk(-.03, .175, .15), sk(.02, .165, .14), sk(.05, .19, .17), sk(.12, .185, .165), sk(.18, .13, .11), sk(.21, .02, .02)], smooth=30), 'bone', 1.5)
for s in (-1, 1):
    leaf([V((s * .03, -.42, -.02)), V((s * .085, -.415, .01)), V((s * .15, -.375, .04))], [.025, .058, .030], .35, (s * .2, -1, 0), 0, 'ink', .3)
    leaf([V((s * .045, -.45, -.005)), V((s * .09, -.44, .006)), V((s * .135, -.41, .022))], [.0, .036, .0], .4, (s * .2, -1, 0), 0, 'own', 0)
leaf([V((0, -.42, -.03)), V((0, -.42, -.10))], [.005, .034], .4, (0, -1, 0), 0, 'ink', 0)
for x in (-.045, 0, .045): leaf([V((x, -.405, -.14)), V((x, -.37, -.22))], [.009, .009], .5, (0, -1, 0), 0, 'ink', 0)
# the chain, hung round it from side to side
def link(c, d, flat, L=.096, w=.060, r=.030):
    n = V((0, -1, 0)); d = V(d).normalized(); x = d.cross(n).normalized() * (1 if flat else .35)
    T(loft([[c + x * C(a) * (w + r * C(b)) + d * S(a) * (L + r * C(b)) + n * r * S(b) for b in [2 * pi * k / 5 for k in range(5)]] for a in [2 * pi * i / 10 for i in range(10)]], closed=True, smooth=0), 'stone', 1.)
P = spline([V((-.52, -.05, .14)), V((-.38, -.28, -.16)), V((0, -.42, -.34)), V((.38, -.28, -.16)), V((.52, -.05, .14))], 9)
for i, c in enumerate(P): link(c, P[min(i + 1, 8)] - P[max(i - 1, 0)], i % 2 == 0)
R.finish(yaw=-12, pitch=8)
