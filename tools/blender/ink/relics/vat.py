"""The Alchemist's Vat, for its event: a hooped tub, the brew boiling over. Two of your buildings each gain a random trait and lose health."""
from relic import *
R = Relic('vat', el='Fire', own=('#a4eb5a', '#3fb14f', '#0e5040'), wood=('#a9683a', '#6d3d26', '#2c1719'), bone=('#fbffe0', '#d3f0a0', '#6cb070'))
P = [(.36, -.50), (.43, -.32), (.455, -.12), (.43, .06), (.40, .12)]; n = 10
rad = lambda z: next((mix(a[0], b[0], (z - a[1]) / (b[1] - a[1])) for a, b in zip(P, P[1:]) if z <= b[1]), P[-1][0])
at = lambda a, z, o=0.: V(((rad(z) + o) * C(a), (rad(z) + o) * S(a), z))
for i in range(n):
    a0, a1 = 2 * pi * i / n + .02, 2 * pi * (i + 1) / n - .02; T(loft([[at(a0, z), at((a0 + a1) / 2, z, .012), at(a1, z), at(a1, z, -.07), at(a0, z, -.07)] for _, z in P], (True, True), 0), 'wood', 1.5)
T(lathe([(.35, -.49), (.40, -.30), (.42, -.12), (.38, .08)], 20), 'ink', 0.)
for z, h in ((-.38, .10), (.0, .10)): T(loft([[at(2 * pi * i / 26, z + s * h / 2, o) for i in range(26)] for s, o in ((-1, .0), (-1, .045), (1, .045), (1, .0))], (False, False), 30), 'metal', 1.3)
# the brew: a heap of bubbles, and long drops over the hoops
T(lathe([(.01, .20), (.30, .20), (.435, .15), (.45, .09), (.40, .07)], 24), 'own', 1.)
for c, r in (((-.22, -.16, .27), .19), ((.23, -.12, .24), .165), ((.02, .06, .40), .215), ((.03, -.30, .18), .12)):
    T(ball(r, c, n=16, rings=10), 'own', 1.4); c = V(c); q = [c + V((-.60 + .34 * t, -.72, .12 + .52 * t)).normalized() * r * 1.03 for t in (0, .4, .75, 1)]; leaf(q, [0, r * .20, r * .18, 0], .3, (q[1] - c).normalized(), 5, 'bone', 0.)
for x, L, w in ((-.62, .40, .085), (-.12, .22, .065), (.48, .32, .080)):
    a = -pi / 2 + x; t = V((-S(a), C(a), 0)); d = V((C(a), S(a), 0)); rs = []
    for v, k in ((0, 1.5), (.18, 1.), (.55, .75), (.85, 1.), (1., .35)): c = at(a, min(.14 - v * L, .12), .055); c.z = .14 - v * L; rs.append([c - t * w * k - d * .06, c + d * .035 - t * w * k * .45, c + d * .035 + t * w * k * .45, c + t * w * k - d * .06])
    T(loft(rs, (True, True), 0), 'own', 1.3)
T(ball(.075, (-.36, -.1, .56), n=12, rings=8), 'own', 1.2); T(ball(.05, (.33, -.1, .52), n=12, rings=8), 'own', 1.2)
R.finish(yaw=8, pitch=16)
