"""Skyhook Charm: one great hook with wings. Melee units can hit flyers."""
from relic import *
R = Relic('r_skyhook', el='Storm', own=('#f7efdc', '#b7aec4', '#3a3350'), iron=('#7f93b8', '#4a5880', '#1d2140'))
# the hook: a shank, a deep bend, a barb
P = [V(q) for q in ((0, 0, .26), (0, 0, .02), (.01, 0, -.20), (-.06, 0, -.42), (-.27, 0, -.50), (-.45, 0, -.36), (-.47, 0, -.13))]
leaf(P, [.085, .085, .095, .115, .115, .085, .055], .9, (0, -1, 0), 25, 'iron', 1.7, 40)
leaf([V((-.27, 0, -.17)), V((-.44, 0, -.10)), V((-.50, 0, .12))], [.0, .115, .0], .6, (0, -1, 0), 0, 'iron', 1.5)
# the wings: three broad feathers each
for s in (-1, 1):
    for i, (dx, dz, w) in enumerate(((.62, .36, .115), (.60, .10, .11), (.46, -.11, .10))):
        b = V((s * .04, .03 + .04 * i, .22 - .07 * i)); leaf([b, b + V((s * dx * .5, .03, dz * .5 + .08)), b + V((s * dx, .06, dz))], [w * .7, w, 0], .30, (0, -1, .1), 9, 'own', 1.4, 60)
T(loft([ring((0, 0, z), w, w, 8) for z, w in ((.06, .10), (.09, .135), (.28, .135), (.31, .10))], smooth=20), 'metal', 1.4)
T(loft([[V((C(a) * (.115 + .045 * C(b)), .045 * S(b), .44 + S(a) * (.115 + .045 * C(b)))) for b in [2 * pi * k / 6 for k in range(6)]] for a in [2 * pi * i / 20 for i in range(20)]], closed=True, smooth=40), 'metal', 1.3)
R.finish(yaw=18, pitch=10)
