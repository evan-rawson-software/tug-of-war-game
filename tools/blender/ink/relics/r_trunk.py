"""Traveler's Trunk: an old travel trunk, a tower looking out from under its lid. Buildings you have picked up still count for bonuses."""
from relic import *
R = Relic('r_trunk', hide=('#2fa58c', '#1b6a62', '#0d2c34'), wood=('#d99a55', '#96592f', '#3a1c1a'), dirt=('#143c42', '#0d262e', '#07131a'), stone=('#eef0fa', '#b3b9d4', '#4e5276'))
w, d = .54, .32
q = lambda k, z: [V((x * w * k, y * d * k, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
T(loft([q(.96, -.55), q(1, -.02), q(.90, -.02), q(.88, -.2)], smooth=0), 'hide', 1.8, back=('dirt', lambda p: p.center.z > -.25 and abs(p.center.x) < w * .9 and abs(p.center.y) < d * .9))
# the lid: half a barrel, tilted back on its hinge
A = .74; H = V((0, d, .0))
def L(x, k=1., o=0.):
    out = []
    for i in range(9):
        a = pi * i / 8; p = V((x, -d * C(a) * k, .02 + S(a) * .27 * k + o)); r = p - H; out.append(H + V((x, r.y * C(A) + r.z * S(A), -r.y * S(A) + r.z * C(A))))
    return out
T(loft([L(-w), L(w)], smooth=30), 'hide', 1.8, back=('dirt', lambda p: len(p.vertices) == 4 and p.normal.y < 0 and p.normal.z < -.3))
# straps round both, brass at the corners and the edges
for s in (-1, 1):
    x = s * .27
    T(loft([L(x - .065, 1.07), L(x + .065, 1.07)], smooth=30), 'wood', 1.2); box((x, -d - .005, -.54), (.13, .06, .52), 'wood', 1.2); box((x, -d - .035, -.24), (.17, .05, .13), 'metal', 1.1)
    for z, h in ((-.57, .16), (-.12, .11)): box((s * (w - .055), -d + .06, z), (.15, .16, h), 'metal', 1.1)
    T(loft([L(s * w - s * .09, 1.05), L(s * w + s * .02, 1.05)], smooth=30), 'metal', 1.1)
# the tower that looks out
f = [(-.15, -.25), (.15, -.25), (.14, .06), (.21, .12), (.21, .33), (.120, .33), (.120, .20), (.048, .20), (.048, .33), (-.048, .33), (-.048, .20), (-.120, .20), (-.120, .33), (-.21, .33), (-.21, .12), (-.14, .06)]
T(loft([[V((x, y, z * .92)) for x, z in f] for y in (-.27, -.06)], smooth=0), 'stone', 1.5)
R.finish(yaw=24, pitch=14)
