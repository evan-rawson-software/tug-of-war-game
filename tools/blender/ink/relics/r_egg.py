"""Broodmother's Egg: a big spotted egg, cracked open, something looking out. One more unit each spawn, but each is weaker."""
from relic import *
R = Relic('r_egg', el='Light', own=('#2fd0b8', '#148a8c', '#0c3a4c'), ownD=('#17607a', '#103f5c', '#0a2036'), hair=('#ffe94a', '#ffc21c', '#c8580c'), bone=('#fff6dc', '#cfb294', '#4a3438'), cloth=('#d8fff0', '#8fd6cc', '#2a6a70'))
N = 26
def rad(z): t = clamp((z + .58) / 1.24, .0001, .9999); return .50 * (S(pi * t ** .82)) ** .62
zig = lambda i, h: h * (1 if i % 2 else -1) * (1, .7, 1.2, .8, 1.1)[i % 5]
A = [2 * pi * i / N - pi / 2 for i in range(N)]
def low(i): return .07 + .10 * (1 - C(A[i] + pi / 2)) + zig(i, .055)
pt = lambda i, z, k=1.: V((C(A[i]) * rad(z) * k, S(A[i]) * rad(z) * k, z))
T(loft([[pt(i, mix(-.579, low(i), v)) for i in range(N)] for v in (0, .02, .07, .16, .3, .5, .75, 1)] + [[pt(i, low(i), .86) for i in range(N)], [pt(i, low(i) - .25, .8) for i in range(N)]], (True, False), 60), 'own', 1.8, back=('cloth', lambda p: 7 * N <= p.index < 8 * N))
# the lid, pushed up and tipped back
top = lambda i: .22 + .05 * (1 - C(A[i] + pi / 2)) + zig(i + 1, .055)
o = T(loft([[pt(i, top(i) + .1, .8) for i in range(N)], [pt(i, top(i), .86) for i in range(N)]] + [[pt(i, mix(top(i), .659, v)) for i in range(N)] for v in (0, .3, .55, .75, .9, .97, 1)], (False, True), 60), 'own', 1.8, back=('cloth', lambda p: N <= p.index < 2 * N))
def spot(a, z, s, M=None, k=1.):
    a = a - pi / 2; q = lambda f, o: [V((C(a + u / rad(z)) * (rad(z + v) + o), S(a + u / rad(z)) * (rad(z + v) + o), z + v)) for u, v in [(s * f * C(t), s * f * k * S(t)) for t in [2 * pi * i / 12 for i in range(12)]]]
    b = T(loft([q(1, -.02), q(1, .010), q(.85, .022), q(.01, .026)], smooth=60), 'ownD', .5)
    if M: b.data.transform(M); b.data.update()
L = Matrix.Translation((.07, .06, .20)) @ Matrix.Rotation(.20, 4, 'Y') @ Matrix.Rotation(-.12, 4, 'X'); o.data.transform(L); o.data.update()
for a, z, s in ((-.62, -.22, .13), (.30, -.30, .16), (1.05, -.02, .11), (-.05, -.10, .07), (-1.25, .02, .10), (1.2, -.36, .10), (-.45, -.46, .08)): spot(a, z, s)
for a, z, s in ((-.45, .44, .09), (.55, .40, .11)): spot(a, z, s, L)
# the dark inside, and the eyes
T(ball(.40, (.02, .02, .18), (1, .95, .95)), 'ink', 0)
for s in (-1, 1): leaf([(s * .05, -.37, .16), (s * .15, -.385, .235), (s * .28, -.35, .33)], [.03, .085, 0], .4, (0, -1, 0), 0, 'hair', 0.); leaf([(s * .145, -.43, .17), (s * .145, -.43, .30)], [.022, .012], .4, (0, -1, 0), 0, 'ink', 0.)
R.finish(yaw=10, pitch=8)
