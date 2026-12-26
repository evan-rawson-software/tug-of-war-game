"""Prospector's Pick: a miner's pick struck into dark rock, a vein of gold split open. Each gold mine level unlocks more tiles."""
from relic import *
R = Relic('r_shaft', el='Light', wood=('#c9803f', '#86492a', '#33191a'), iron=('#c3cede', '#76829c', '#2a2b3d'), stone=('#4d4a6e', '#33304f', '#171529'), hair=('#ffe04a', '#ffb71c', '#a85a12'))
A = pi / 4 + .05; d, e = V((C(A), 0, -S(A))), V((S(A), 0, C(A)))       # d: down the handle, e: across it
o = V((-.12, 0, .30)); at = lambda a, b, y=0.: o + d * a + e * b + V((0, y, 0))
T(tube([at(-.13, 0), at(.40, 0), at(.98, 0)], [.062, .058, .070], 8, 4), 'wood', 1.5)
T(tube([at(.93, 0), at(1.03, 0)], [.092, .088], 8, 2, smooth=20), 'metal', 1.2)
# the head: a long curve of steel, pointed at both ends
arc_ = [(.24, -.66), (.07, -.40), (0, -.13), (0, .13), (.07, .40), (.24, .66)]
leaf([at(*p) for p in arc_], [0, .080, .115, .115, .080, 0], .85, (0, -1, 0), 15, 'iron', 1.7)
T(loft([[at(a, b, y) for a, y in ((-.15, -.13), (.15, -.13), (.15, .13), (-.15, .13))] for b in (-.115, .115)], smooth=0), 'metal', 1.4)
# the rock it stands in, and the vein
def lump(P, y0, y1, pal, ink, k=.72):
    cx = sum(p[0] for p in P) / len(P); cz = sum(p[1] for p in P) / len(P); g = lambda q, y: [V((cx + (x - cx) * q, y, cz + (z - cz) * q)) for x, z in P]
    T(loft([g(.9, y1), g(1, .08), g(.97, y0 + .10), g(k, y0)], smooth=0), pal, ink)
lump([(-.76, -.70), (.24, -.70), (.30, -.50), (.12, -.26), (-.12, -.20), (-.30, -.06), (-.58, -.10), (-.80, -.38)], -.26, .3, 'stone', 1.8, .80)
for i, (x, z, r) in enumerate(((-.60, -.25, .10), (-.42, -.36, .135), (-.20, -.45, .165), (.03, -.56, .13))): T(rock(r, (x, -.25, z), (1.15, .75, .95), 5 + i), 'hair', 1.4)      # the vein, standing out of its face
R.finish(yaw=12, pitch=12)
