"""Last Horn: an ivory war horn, sounding. When the tower falls to half health, every building spawns again."""
from relic import *
R = Relic('r_horn', own=('#fff4d8', '#cfae84', '#54393a'), flesh=('#e23a30', '#8f1a2a', '#3c0c18'))
P = spline([V((-.60, .05, .22)), V((-.54, .0, -.08)), V((-.26, -.03, -.36)), V((.12, -.06, -.30)), V((.30, -.12, .00)), V((.34, -.22, .22))], 26); W = spline([.045, .075, .125, .17, .20, .30], 26)
fr = []
for i in range(26): fr.append(frame(P[i], P[min(i + 1, 25)] - P[max(i - 1, 0)], (0, -1, 0)))
rg = lambda i, k=1., d=0.: [fr[i] @ V((v.x, v.y, d)) for v in ring((0, 0, 0), W[i] * k, None, 14)]
T(loft([rg(i) for i in range(26)] + [rg(25, .86), rg(20, .6)], smooth=35), 'own', 1.7, back=('ink', lambda p: p.index >= 26 * 14))
for a, b, k in ((0, 2, 1.4), (8, 10, 1.10), (16, 18, 1.08), (24, 25, 1.07)): T(loft([rg(a, k * .9), rg(a, k), rg(b, k), rg(b, k * .84, -.01)], closed=True, smooth=30), 'metal', 1.2)
# the call: two bows of sound before the bell
d = P[25] - P[22]; d.y = 0; d.normalize(); x = V((d.z, 0, -d.x)); c = P[25] - d * .10
for r, w, s in ((.42, .050, .70), (.60, .065, .74)): leaf([c + d * r * C(a) + x * r * S(a) for a in [s * i / 5 for i in range(-5, 6)]], [w * (1 - (i / 5) ** 2) ** .6 for i in range(-5, 6)], .5, (0, -1, 0), 0, 'flesh', 1.3, 50)
R.finish(yaw=0, pitch=10)
