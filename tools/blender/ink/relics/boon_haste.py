"""Haste: a boot with a white wing at its heel. All your units attack faster."""
from relic import *
R = Relic('boon_haste', el='Light', col=('#3f8ee0', '#275ba8', '#10264f'), hide=('#e8862c', '#a84a1c', '#451a14'), own=('#ffffff', '#b9c6e4', '#46507a'), brass=('#ffd94a', '#ffd94a', '#8a5a14'), wood=('#7a4527', '#4d2a20', '#1f1014'))
crest()
# the boot, from its side: the toe to the left
bt = [(.21, .30), (.17, .05), (.20, -.20), (.19, -.32), (-.20, -.32), (-.44, -.32), (-.50, -.25), (-.46, -.16), (-.34, -.10), (-.20, -.06), (-.11, .04), (-.10, .30)]
b = lambda k, y: [V((.02 + (x + .02) * k, y, -.06 + (z + .06) * k)) for x, z in bt]
T(loft([b(.93, .12), b(1, .08), b(1, -.08), b(.90, -.13)], smooth=0), 'hide', 1.8)
T(loft([[V((x, y, z)) for x, z in ((.22, -.31), (.22, -.40), (.07, -.40), (.05, -.36), (-.46, -.36), (-.49, -.31))] for y in (.13, -.14)], smooth=0), 'wood', 1.)
T(loft([[V((x, y, z)) for x, z in ((.25, .40), (.24, .27), (-.13, .25), (-.15, .38))] for y in (.14, -.15)], smooth=0), 'brass', 1.3)
# the wing: three feathers swept back and up from the heel
for i, (a, L, w) in enumerate(((.98, .60, .095), (.62, .52, .090), (.24, .42, .080))):
    o = V((.04, -.19 - .02 * i, .0 - .10 * i)); d = V((C(a), 0, S(a))); u = V((-S(a), 0, C(a)))
    leaf([o, o + d * L * .45 - u * .03, o + d * L * .8, o + d * L + u * .05], [.05, w, w * .85, 0], .4, (0, -1, 0), 10, 'own', 1.5)
R.finish(yaw=0, pitch=6)
