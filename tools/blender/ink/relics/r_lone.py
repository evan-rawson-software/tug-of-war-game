"""Lone Banner: one torn red war standard, planted alone. A building you have only one of spawns 1 more unit every 3 rounds."""
from relic import *
R = Relic('r_lone', el='Light', hair=('#ffcb2e', '#e09a1c', '#553014'), flesh=('#e2352c', '#96192b', '#430c20'), wood=('#b5733f', '#7a4527', '#33191a'), stone=('#a89cb4', '#6c6180', '#2c263c'))
T(tube([(0, .03, -.60), (0, .03, .50)], [.045, .045], 8, 2), 'wood', 1.4)
leaf([(0, .0, .46), (0, .0, .54), (0, .0, .74)], [.03, .10, 0], .6, (0, -1, 0), 0, 'metal', 1.3)
T(tube([(-.42, 0, .42), (.42, 0, .42)], [.042, .042], 8, 2), 'metal', 1.3)
for s in (-1, 1): leaf([(s * .40, 0, .42), (s * .45, 0, .42), (s * .55, 0, .42)], [.03, .075, 0], .9, (0, -1, 0), 0, 'metal', 1.1)
hem = (.72, .90, .70, .94, 1.12, .90, 1.02, .66, .84, .62, .78)
sheet(lambda u, v: V(((u - .5) * (.74 + .04 * v), -.05 - .05 * S(u * 9 + v * 2) * v, .40 - v * .86 * hem[round(u * 10)])), 10, 8, .025, 'flesh', 'flesh', 1.6, 40, ref=(0, 5, 0))
# the mark: a crown
o = cut([(-.21, -.17), (-.27, .17), (-.13, .04), (0, .25), (.13, .04), (.27, .17), (.21, -.17)], 0, 'hair', 1.4, .05); warp(o, lambda v: v + V((0, -.15, 0)))
o = cut([(-.20, -.10), (.20, -.10), (.205, -.065), (-.205, -.065)], 0, 'ink', 0, .02); warp(o, lambda v: v + V((0, -.18, 0)))
T(rock(.3, (0, .03, -.60), (1.15, .8, .45), 3), 'stone', 1.5)
R.finish(yaw=-14, pitch=8)
