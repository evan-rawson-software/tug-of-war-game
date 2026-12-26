"""Balanced Scales: a merchant's scales hanging level, the same tower in both pans. Your units are stronger while all your buildings are the same level."""
from relic import *
R = Relic('r_scales', wood=('#8a4a34', '#5a2a28', '#26121a'), own=('#4f9bff', '#2560cf', '#14265f'), ownD=('#bfe2ff', '#5f9fe8', '#1d3c86'))
# the foot, the post and its point
T(loft([ring((0, 0, z), w, w * .8, 8, 2.6, phase=pi / 8) for z, w in ((-.62, .30), (-.52, .30), (-.46, .20), (-.40, .11))], smooth=0), 'wood', 1.6)
T(loft([ring((0, 0, z), w, w, 8, 2., phase=pi / 8) for z, w in ((-.42, .075), (-.36, .062), (.40, .058), (.44, .06))], smooth=20), 'wood', 1.4)
# the beam: level, thick in the middle, its ends curled up
for s in (-1, 1): T(tube([(0, -.02, .43), (s * .22, -.02, .45), (s * .42, -.02, .43), (s * .50, -.02, .44)], [.088, .070, .056, .055], 8, 8, smooth=30), 'metal', 1.4); T(ball(.082, (s * .50, -.02, .44), n=10, rings=6), 'metal', 1.)
T(loft([ring((0, y, .43), r, r, 14, 2., (1, 0, 0), (0, 0, 1)) for y, r in ((.08, .12), (.09, .14), (-.11, .14), (-.14, .10))], smooth=20), 'metal', 1.4)
T(loft([ring((0, -.02, z), r, r, 4, 2.) for z, r in ((.52, .05), (.62, .095), (.80, .004))], smooth=0), 'metal', 1.2)
# the pans on their cords, a tower in each
def pan(cx):
    z = -.20; r = .285; at = lambda q, zz: ring((cx, -.02, z + zz), q, q * .85, 20)
    T(loft([at(.06, -.20), at(.17, -.165), at(.26, -.07), at(r, .0), at(r + .015, .035), at(r - .03, .035), at(.20, -.05), at(.05, -.09)], smooth=30), 'metal', 1.6, back=('wood', lambda p: p.normal.z > .5 and p.center.z < z + .02))
    for a in (pi, 0, ): T(tube([(cx + C(a) * (r - .015), -.02, z + .03), (cx, -.02, .42)], [.024, .024], 6, 2), 'wood', .9)
    # the tower: a block with three teeth
    f = [(-.115, -.06), (.115, -.06), (.105, .12), (.165, .17), (.165, .34), (.090, .34), (.090, .235), (.038, .235), (.038, .34), (-.038, .34), (-.038, .235), (-.090, .235), (-.090, .34), (-.165, .34), (-.165, .17), (-.105, .12)]
    T(loft([[V((cx + x, y, z + .02 + zz)) for x, zz in f] for y in (-.17, .10)], smooth=0), 'own', 1.5)
pan(-.47); pan(.47)
R.finish(yaw=10, pitch=10)
