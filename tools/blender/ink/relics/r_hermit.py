"""Hermit's Lantern: one lantern alone, a strong warm light in a dark iron frame. Units from buildings with no adjacent building get stronger."""
from relic import *
R = Relic('r_hermit', own=('#4a4f70', '#2c2e49', '#131324'), hair=('#ffd23e', '#ffd23e', '#ffb01e'), leaf=('#fff8cc', '#fff8cc', '#fff8cc'), flesh=('#ff6a12', '#ff6a12', '#d8430c'))
q = lambda z, r: ring((0, 0, z), r, r, 6, 2.)
# foot, glass, roof
T(loft([q(-.62, .37), q(-.60, .41), q(-.54, .41), q(-.49, .33), q(-.46, .33)], smooth=0), 'own', 1.5)
T(loft([q(-.47, .31), q(.18, .38)], smooth=0), 'hair', .4)
T(loft([q(.17, .43), q(.20, .52), q(.25, .52), q(.40, .24), q(.46, .18), q(.48, .10)], smooth=0), 'own', 1.5)
T(loft([q(-.47, .32), q(-.45, .37), q(-.40, .37), q(-.38, .32)], smooth=0), 'metal', .7)
for i in range(6):
    a = i * pi / 3; d = V((C(a), S(a), 0)); beam(d * .325 + UP * -.42, d * .395 + UP * .18, .036, 'own', .8)
# the flame, big, just before the front pane; the light it throws; the ring
for y, k, pal, ink in ((-.34, 1., 'flesh', .8), (-.40, .5, 'leaf', 0.)): leaf([V((x * k, y, -.37 + z * k)) for x, z in ((.0, .0), (-.01, .10), (.0, .22), (.035, .36), (.0, .52))], [.07 * k, .135 * k, .125 * k, .06 * k, 0], .3, (0, -1, 0), 11, pal, ink, 60)
T(loft([[V((C(a) * (.11 + .038 * C(b)), .038 * S(b), .57 + S(a) * (.11 + .038 * C(b)))) for b in [2 * pi * k / 6 for k in range(6)]] for a in [2 * pi * i / 20 for i in range(20)]], closed=True, smooth=40), 'metal', 1.1)
for s in (-1, 1):
    for a, L in ((.55, .20), (0, .25), (-.55, .20)): b = V((s * .47, 0, -.13 + .30 * S(a))); d = V((s * C(a), 0, S(a))); leaf([b, b + d * L * .65, b + d * L], [.03, .072, 0], .3, (0, -1, 0), 0, 'hair', 1.)
R.finish(yaw=8, pitch=8)
