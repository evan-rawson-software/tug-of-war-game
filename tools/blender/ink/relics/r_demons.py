"""Infernal Brand: a branding iron, its horned head red hot. Demons count as one more."""
from relic import *
R = Relic('r_demons', col='Demons', el='Fire', iron=('#5b5a70', '#34323f', '#15131c'))
plaque()
# the iron: a rod with a grip
T(tube([(0, .02, .02), (0, .02, -.80)], [.055, .055], 6, 2, smooth=0), 'iron', 1.4)
T(loft([ring((0, .02, z), r, r, 8) for z, r in ((-.52, .06), (-.54, .085), (-.76, .075), (-.78, .10), (-.84, .10), (-.86, .05))], smooth=20), 'leather', 1.2)
T(loft([ring((0, .02, z), r, r, 8) for z, r in ((-.47, .06), (-.48, .10), (-.53, .10), (-.54, .06))], smooth=20), 'metal', 1.)
# its head: a horned mask, black iron behind, the face of it glowing
def head(k, y, pal, ink, th):
    for s in (-1, 1):
        o = leaf([V((s * .05, y, .10)), V((s * .28, y, .12)), V((s * .43, y, .30)), V((s * .36, y, .58))], [.09 + k, .10 + k, .085 + k, 0], th, (0, -1, 0), 9, pal, ink, 0)
        o = leaf([V((s * .16, y, .10)), V((s * .16, y, -.02)), V((s * .02, y, -.30 - k))], [.07 + k, .085 + k, 0 + k * .5], th, (0, -1, 0), 0, pal, ink, 0)
    leaf([V((0, y, .30 + k)), V((0, y, .10)), V((0, y, -.14))], [0, .09 + k, .03 + k], th, (0, -1, 0), 0, pal, ink, 0)
head(.065, .0, 'iron', 1.6, .5); head(-.012, -.09, 'el', .5, .3)
for o in F.new[2:]: o.data.transform(Matrix.Translation((.0, 0, .02)) @ Matrix.Scale(.86, 4)); o.data.update()
R.finish(yaw=-14, pitch=8, roll=24)
