"""Magpie's Nest: a magpie sitting on the shiny things it stole. Your units are stronger for each relic you own."""
from relic import *
R = Relic('r_nest', wood=('#b98146', '#7d4c2a', '#331a18'), dirt=('#6b4028', '#46271f', '#1c0f12'), hair=('#d8a862', '#a06a38', '#4a2a1e'), clothD=('#2d3358', '#161a34', '#090a18'), bone=('#ffffff', '#c8cfe4', '#565a80'), own=('#ff4a50', '#c81838', '#560a24'), iron=('#4a5070', '#2a2d46', '#12121f'), skin=('#3f8cf0', '#2254b4', '#12245c'))
# the nest: a bowl of twigs, laid round and round
at = lambda q, z, w=0.: [V((C(a) * q * (1 + w * S(a * 9)), S(a) * q * .72 * (1 + w * S(a * 9)), z)) for a in [2 * pi * i / 36 for i in range(36)]]
T(loft([at(.24, -.58), at(.44, -.50), at(.55, -.32, .02), at(.56, -.18, .02), at(.44, -.14), at(.38, -.26)], smooth=0), 'dirt', 1.6)
rg = random.Random(3)
for i in range(22):
    a = -pi / 2 + (i % 11 - 5) * .33 + rg.uniform(-.1, .1); t = rg.uniform(-.11, .11); row = i % 3; z = (-.18, -.32, -.46)[row]; q = (.585, .56, .44)[row]
    P = [V((C(a + d) * q * k, S(a + d) * q * .74 * k, z + t * d * 3)) for d, k in ((-.42, 1.06), (0, 1.), (.42, 1.06))]
    T(tube(P, [.028, .040, .026], 5, 5, smooth=0), 'hair' if i % 2 else 'wood', 1.)
# the magpie: its white belly, its blue-black back, head and long tail
T(ball(1., (.10, .06, .10), (.30, .26, .34), n=14, rings=9), 'bone', 1.6)
leaf([V((.16, .10, .20)), V((.40, .16, .22)), V((.60, .20, .50)), V((.70, .24, .86))], [.10, .13, .10, .03], .4, (0, -1, 0), 8, 'clothD', 1.6)
leaf([V((.06, -.12, .30)), V((.26, -.20, .14)), V((.48, -.10, .04))], [.07, .15, 0], .4, (.1, -1, .2), 7, 'clothD', 1.5)
leaf([V((.10, -.24, .30)), V((.20, -.29, .22)), V((.33, -.27, .14))], [.03, .075, 0], .3, (.1, -1, .2), 6, 'bone', .8)
leaf([V((.22, -.26, .11)), V((.34, -.23, .05)), V((.47, -.14, .01))], [0, .06, 0], .3, (.1, -1, .2), 6, 'skin', .6)
H = V((-.14, -.06, .50)); T(ball(1., H, (.235, .22, .215), n=14, rings=9), 'clothD', 1.7)
T(loft([ring((x, y, z), r, r * .85, 12) for x, y, z, r in ((-.10, -.03, .44, .20), (-.02, .0, .30, .235), (.06, .03, .18, .25))], smooth=50), 'clothD', 1.4)
T(loft([[H + V((-.16, 0, .02)) + V((0, C(a) * .085, S(a) * .085)) for a in [2 * pi * i / 6 for i in range(6)]], [H + V((-.30, 0, -.01)) + V((0, C(a) * .06, S(a) * .06)) for a in [2 * pi * i / 6 for i in range(6)]], [H + V((-.46, 0, -.06))] * 6], smooth=0), 'iron', 1.4)
T(ball(.052, H + V((-.08, -.20, .05)), n=10, rings=6), 'snow', .6); T(ball(.026, H + V((-.095, -.245, .05)), n=8, rings=5), 'ink', 0)
# what it stole: a coin, a red gem, a ring
def coin(c, n, r=.16, t=.055):
    n = V(n).normalized(); X = n.orthogonal().normalized(); Y = n.cross(X); c = V(c); o = lambda q, h: ring(c + n * h, q, q, 16, 2., X, Y)
    T(loft([o(r * .9, -t / 2), o(r, -t / 4), o(r, t / 4), o(r * .9, t / 2), o(r * .72, t / 2), o(r * .68, t / 4), o(.001, t / 4)], smooth=20), 'metal', 1.2)
coin((-.30, -.26, -.03), (-.2, -1, .35), .215)
g = lambda q, z: [V((.03 + C(a) * q, -.34 + S(a) * q * .7, z)) for a in [2 * pi * i / 6 for i in range(6)]]
T(loft([g(.01, -.24), g(.175, -.02), g(.105, .085)], smooth=0), 'own', 1.4)
T(loft([[V((.30, -.28, -.08)) + V((S(a) * (.12 + .035 * C(b)), .035 * S(b), C(a) * (.12 + .035 * C(b)))) for b in [2 * pi * k / 6 for k in range(6)]] for a in [2 * pi * i / 18 for i in range(18)]], closed=True, smooth=40), 'metal', 1.)
R.finish(yaw=0, pitch=14)
