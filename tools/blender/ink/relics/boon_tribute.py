"""Tribute: three stacks of gold coins, each higher than the last. You earn more gold each round."""
from relic import *
R = Relic('boon_tribute', el='Light', col=('#1d8a8c', '#135c66', '#0a2a34'), own=('#ffe26a', '#ffb52a', '#a85a12'), ownD=('#f09a1e', '#c06a14', '#6a300c'))
crest()
def stack(x, y, n, r=.165, t=.105):
    for i in range(n):
        z = -.42 + i * t; j = .012 * S(i * 2.4 + x * 9); o = lambda q, h: ring((x + j, y, z + h), q, q, 18)
        T(loft([o(r * .95, .004), o(r, .02), o(r, t - .02), o(r * .95, t - .004)] + ([o(r * .72, t - .004), o(r * .68, t - .02), o(.001, t - .02)] if i == n - 1 else []), smooth=20), 'ownD' if i % 2 else 'own', 1.5)
stack(-.315, -.06, 2); stack(.0, -.02, 4); stack(.315, .0, 7)
R.finish(yaw=0, pitch=20)
