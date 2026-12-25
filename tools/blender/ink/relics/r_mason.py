"""Mason's Level: a brass spirit level, dead level on a full row of bricks. +10% damage for each full row in your base."""
from relic import *
R = Relic('r_mason', flesh=('#cf4632', '#8c2422', '#3b1118'), leaf=('#5cf06a', '#1fae4c', '#0c4a34'), stone=('#f0e4cc', '#b3a49c', '#4a3f4c'))
# two courses of brick, pale mortar between
box((0, 0, -.55), (.99, .34, .52), 'stone', 1.)
for x, w in ((-.355, .325), (0, .325), (.355, .325)): box((x, 0, -.28), (w, .40, .23), 'flesh', 1.1)
for x, w in ((-.435, .165), (-.1775, .29), (.1775, .29), (.435, .165)): box((x, 0, -.56), (w, .40, .23), 'flesh', 1.1)
# the level: a brass beam with a window in its middle and capped ends
box((0, 0, -.03), (1.18, .24, .36), 'metal', 1.6)
X, Z = (1, 0, 0), (0, 0, 1)
T(loft([ring((0, y, 0.15), w, h_, 20, 4., X, Z) for y, w, h_ in ((-.11, .37, 0.155), (-.15, .37, 0.155), (-.15, .32, .09), (-.11, .32, .09))], (False, False), 20), 'ink', .8)
T(tube([(-.31, -.09, 0.15), (0, -.09, 0.156), (.31, -.09, 0.15)], [.10, .10, .10], 12, 7), 'leaf', .3)
T(ball(.085, (0, -.175, 0.155), (1.25, .5, .85), 12, 8), 'mark', .6)
for s in (-1, 1): box((s * .16, -.20, .03), (.035, .03, .22), 'ink', .0); T(loft([ring((s * .48, y, 0.15), r, r, 8, 2., X, Z) for y, r in ((-.11, .06), (-.14, .05), (-.14, .001))], smooth=0), 'ink', .3)
R.finish(yaw=16, pitch=20)
