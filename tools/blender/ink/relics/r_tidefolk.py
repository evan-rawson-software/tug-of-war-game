"""Pearl of the Deep: a great pearl in an open shell. Tidefolk count as one more."""
from relic import *
R = Relic('r_tidefolk', col='Tidefolk', own=('#ffffff', '#cbd6f2', '#7a80b8'), flesh=('#ff8f86', '#d04a68', '#6a1f44'), ownD=('#ffd6c2', '#f0a496', '#94445a'), bone=('#ffffff', '#ffffff', '#c4ccf0'))
plaque()
def valve(c, n, wide, L, w, y, up=1, ink=1.5):
    """Half a shell: a fan of ribs from its hinge, broad and round at the edge, the middle ones longest and in front."""
    for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):
        k = (i - (n - 1) / 2) / ((n - 1) / 2); a = k * wide; l = L * (1 - .16 * k * k); d = V((S(a), 0, C(a) * up)); f = lambda t, q: V(c) + d * l * t + V((0, q + .06 * abs(k), 0))
        leaf([f(0, .04), f(.45, .07), f(.80, .02), f(.95, -.035), f(1., -.05)], [w * .22, w * .72, w * 1.10, w * .80, w * .30], .42, V((d.x * .25, -1, 0)), 0, 'ownD', ink, 0, half='flesh')
valve((0, -.04, -.27), 7, 1.05, .63, .125, 0)
valve((0, -.16, -.15), 5, 1.0, .34, .115, 0, -1)
# the pearl, its shine
c = V((0, -.36, -.12)); P = .215
T(loft([ring(c + V((0, 0, P * S(t))), max(P * C(t), .002), max(P * C(t), .002), 24) for t in [-pi / 2 + pi * k / 14 for k in range(15)]], smooth=60), 'own', 1.8)
R.finish(yaw=-4, pitch=8)
