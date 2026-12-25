"""Anvil Sigil: a heavy anvil of dark iron with a gold rune, a hammer. Dwarves count as one more."""
from relic import *
R = Relic('r_dwarves', col='Dwarves', iron=('#7f8aa3', '#454b62', '#1f2030'))
plaque()
q = lambda z, w, d, x=0., k=.74: [V((x + a * w, b * d, z)) for a, b in ((-1, -k), (-k, -1), (k, -1), (1, -k), (1, k), (k, 1), (-k, 1), (-1, k))]
h = lambda x, z0, z1, d: [V((x, a * d, mix(z0, z1, (b + 1) / 2))) for a, b in ((-1, -.3), (-1, 1), (1, 1), (1, -.3), (.45, -1), (-.45, -1))]
# foot, waist and body; then the horn on the left, the heel on the right and the bright face on top
T(loft([q(-.46, .36, .25), q(-.37, .36, .25), q(-.30, .27, .19)], smooth=0), 'metal', 1.4)
T(loft([q(-.33, .27, .19), q(-.24, .185, .14), q(-.08, .155, .12), q(.02, .20, .15), q(.09, .27, .18), q(.30, .27, .18)], smooth=0), 'iron', 1.6)
T(loft([h(-.24, .04, .31, .175), h(-.36, .10, .31, .155), h(-.48, .18, .325, .11), h(-.58, .26, .35, .055), h(-.66, .375, .38, .002)], smooth=30), 'iron', 1.6)
T(loft([h(.24, .08, .31, .18), h(.34, .13, .31, .18), h(.50, .16, .31, .175)], smooth=0), 'iron', 1.5)
T(loft([q(.29, .39, .19, .13, .8), q(.36, .39, .19, .13, .8), q(.375, .36, .165, .13, .8)], smooth=0), 'steel', 1.2)
# the rune: the smith's own mark, a hammer
for P, w in (([(0, .06), (0, -.24)], .034), ([(-.145, .10), (.145, .10)], .070)): leaf([V((x, -.215, z)) for x, z in P], [w] * 2, .5, (0, -1, 0), 0, 'metal', .8)
R.finish(yaw=-22, pitch=17)
