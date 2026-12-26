"""Patchwork Cloak: a hooded cloak of big patches, worn by nobody. Your units are stronger for each faction or element bonus you have on."""
from relic import *
R = Relic('r_motley', el='Light', cloth=('#3560c4', '#22408c', '#111c48'), flesh=('#f0432f', '#a81f2e', '#4a0e22'), bone=('#fff3d8', '#cdb8b4', '#57475a'), hair=('#ffc21f', '#d0821c', '#553014'), leaf=('#1fa08e', '#15686a', '#0c3040'), own=('#2a1c3c', '#1c1230', '#0e081c'))
prof = [(.0, .18, .24), (.10, .38, .17), (.24, .56, .02), (.55, .64, -.30), (1., .78, -.72)]
def at(t):
    for (a, r0, z0), (b, r1, z1) in zip(prof, prof[1:]):
        if t <= b + 1e-6: k = (t - a) / (b - a); return mix(r0, r1, k), mix(z0, z1, k)
def P(a, t, k=1.):
    """The cloak round nobody: a = its angle from the front, + to its left."""
    r, z = at(t); f = 1 + .10 * max(0, t - .3) * C(a * 7); return V((S(a) * r * f * k, -C(a) * r * f * .50 * k, z - .05 * max(0, t - .6) * C(a * 7)))
gap = lambda t: .02 + .30 * max(0, t - .16) ** 1.1
for s, up, lo, z0, z1 in ((-1, 'flesh', 'hair', .50, .62), (1, 'bone', 'leaf', .56, .42)):       # z0, z1: how far down the seam is at the front and at the side
    A = lambda u, t: s * mix(gap(t), 1.9, u); Z = lambda u: mix(z0, z1, u)
    for c, top, n in ((up, True, 8), (lo, False, 6)):
        def fn(u, v, top=top): t = Z(u) * v if top else mix(Z(u), 1., v); return P(A(u, t), t)
        sheet(fn, 14, n, .035, c, 'own', 1.6, 40, ref=(0, 0, -.2))
    for u in (.10, .32, .54):      # the stitches over the seam
        a, b = (P(A(u + h, Z(u) + g), Z(u) + g, 1.05) for h, g in ((-.012, -.062), (.012, .062))); T(tube([a, b], [.026, .026], 6, 2), 'ink', .3)
sheet(lambda u, v: P(mix(1.9, 2 * pi - 1.9, u), v), 14, 6, .03, 'own', 'own', 1., 50, ref=(0, 0, -.2))
# the hood, empty, its tip hanging to one side
def hood(x, y, z, rx, ry, n=20): return ring((x, y, z), rx, ry, n, 2.3, (1, 0, 0), (0, 0, 1))
T(loft([hood(0, -.20, .36, .21, .25), hood(0, -.25, .37, .27, .32), hood(0, -.18, .38, .30, .345), hood(0, .02, .39, .29, .33), hood(.03, .17, .42, .20, .24), hood(.08, .28, .46, .08, .10)], (False, True), smooth=50), 'cloth', 1.8)
T(loft([hood(0, -.21, .355, .215, .255), hood(0, -.13, .35, .17, .21)], smooth=30), 'own', .4)
leaf([(-.10, -.10, .66), (.02, -.08, .74), (.20, .02, .86), (.34, .06, .80)], [.16, .14, .07, 0], .8, (0, -1, 0), 7, 'cloth', 1.4)
# the clasp
o = lambda r, y: ring((0, y, .06), r, r, 8, 2, (1, 0, 0), (0, 0, 1), pi / 8)
T(loft([o(.13, -.24), o(.13, -.33), o(.095, -.37), o(.07, -.35)], smooth=0), 'metal', 1.5)
R.finish(yaw=14, pitch=8)
