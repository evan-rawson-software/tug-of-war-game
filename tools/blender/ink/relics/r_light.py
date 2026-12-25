"""Dawn Prism: a clear cut prism, broad rays of light breaking out over it. Light counts as one more."""
from relic import *
R = Relic('r_light', el='Light', col='Light', own=('#ffffff', '#ffffff', '#d5ecff'), skin=('#a4dcff', '#6fb4ee', '#4a86cc'), skinD=('#ffc9e4', '#d9a0e0', '#8a6ac0'))
plaque()
for i in range(7):
    a = (i - 3) * .56; L = (.52, .50)[i % 2] if i != 3 else .58; d = V((S(a), 0, C(a))); wedge(d * .08 + V((0, -.02, -.02)), d, L, .085, (0, -1, 0), 'el', 1.2, .72, .25)
# a three-sided bar of glass, one edge toward the eye, pointed above and below
def face(P, pal, ink=1.5): n = len(P); P = [V(p) for p in P]; T(loft([P, [p + V((0, .05, 0)) for p in P]], smooth=0), pal, ink)
A, B, C_ = V((-.25, -.12, 0)), V((-.01, -.34, 0)), V((.25, -.12, 0)); up, dn = V((0, -.14, .42)), V((0, -.14, -.55)); z0, z1 = V((0, 0, -.30)), V((0, 0, .17))
face([A + z0, B + z0 , B + z1 , A + z1], 'own'); face([B + z0, C_ + z0, C_ + z1, B + z1], 'skin')
face([A + z1, B + z1, up], 'skinD'); face([B + z1, C_ + z1, up], 'own'); face([A + z0, dn, B + z0], 'skin'); face([B + z0, dn, C_ + z0], 'skinD')
R.finish(yaw=0, pitch=6)
