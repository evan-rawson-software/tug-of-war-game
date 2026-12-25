"""Rime Shard: a great splinter of ice with smaller ones at its foot. Frost counts as one more."""
from relic import *
R = Relic('r_frost', el='Frost', col='Frost', own=('#ffffff', '#c9f4ff', '#6fd3ee'), ownD=('#58cdf0', '#2f96cf', '#1b5f9c'), iron=('#2a86c4', '#1c5f9e', '#123f74'))
plaque()
def ice(b, d, L, w, turn=0., ink=1.4, lop=.0, at=.62):
    """A six-sided splinter from b along d, its tip cut to one side: white where the light falls, then sky, then deep blue."""
    M = frame(b, d, (0, -1, 0)); r = lambda z, k, s=0.: [M @ V((w * k * C(a) + s, .8 * w * k * S(a), z * L)) for a in [turn + 2 * pi * i / 6 for i in range(6)]]
    o = T(loft([r(0, .55), r(.12, .92), r(at, 1.), r(1., .02, lop * w)], smooth=0), 'own', ink); uv = o.data.uv_layers['UV']
    for p in o.data.polygons:
        s = 'ownD' if p.normal.x > -.05 else 'own'
        if p.normal.x > .62 or p.normal.z < -.5: s = 'iron'
        for l in p.loop_indices: uv.data[l].uv.x = (PAL[s] + .5) / NPAL
ice((-.01, -.10, -.50), (.12, 0, 1), 1.12, .225, .30, 1.7, .30)
for b, d, L, w, t in (((-.14, -.16, -.46), (-.62, -.1, 1.), .58, .115, .3), ((.16, -.16, -.46), (.80, -.1, 1.), .60, .120, .3), ((.02, -.30, -.52), (.10, -.35, 1.), .34, .10, .3)): ice(b, d, L, w, t, 1.3, .2, .55)
R.finish(yaw=0, pitch=8)
