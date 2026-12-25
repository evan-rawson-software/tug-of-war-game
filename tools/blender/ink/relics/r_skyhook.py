"""Skyhook Charm: a grapnel with wings. Melee units can hit flyers."""
from relic import *
R = Relic('r_skyhook', el='Storm', own=('#f7efdc', '#b7aec4', '#3a3350'), iron=('#7f93b8', '#4a5880', '#1d2140'))
# the shank, its eye, and three flukes
T(loft([ring((0, 0, z), w, w, 8, 2.4) for z, w in ((-.36, .06), (-.30, .085), (.0, .058), (.30, .062), (.34, .08))], smooth=30), 'iron', 1.3)
T(loft([[V((C(a) * (.105 + .038 * C(b)), .038 * S(b), .43 + S(a) * (.105 + .038 * C(b)))) for b in [2 * pi * k / 6 for k in range(6)]] for a in [2 * pi * i / 20 for i in range(20)]], closed=True, smooth=40), 'metal', 1.1)
for a in (0, pi, -pi / 2):
    d = V((C(a), S(a), 0)); P = [V((0, 0, -.36)), d * .16 + V((0, 0, -.47)), d * .36 + V((0, 0, -.36)), d * .43 + V((0, 0, -.12)), d * .40 + V((0, 0, .02))]
    leaf(P, [.075, .078, .070, .058, 0], 1., d.cross(UP), 12, 'iron', 1.3, 50); leaf([d * .47 + V((0, 0, -.17)), d * .40 + V((0, 0, .04)), d * .24 + V((0, 0, -.16))], [0, .062, 0], .5, d.cross(UP), 0, 'iron', 1.)
# the wings
for s in (-1, 1):
    for i, (L, up, w) in enumerate(((.62, .44, .085), (.60, .22, .080), (.50, .03, .070), (.36, -.12, .058))):
        b = V((s * .05, .02 + .03 * i, .19 - .055 * i)); leaf([b, b + V((s * L * .45, .05, up * .75 * L + .10)), b + V((s * L, .10, up * L * 1.25 + .06))], [w * .7, w, 0], .30, (0, -1, .15), 9, 'own', 1.1, 60)
    leaf([V((s * .02, -.05, .20)), V((s * .20, -.04, .34)), V((s * .42, .0, .47))], [.06, .065, 0], .5, (0, -1, 0), 8, 'metal', .9)
T(loft([ring((0, 0, z), w, w, 8) for z, w in ((.12, .07), (.14, .095), (.24, .095), (.26, .07))], smooth=20), 'metal', 1.)
R.finish(yaw=22, pitch=14)
