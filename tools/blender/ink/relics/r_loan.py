"""Debtor's Purse: a fat purse spilling gold, an iron ball chained to its neck. 100 more gold now, 10 less each round."""
from relic import *
R = Relic('r_loan', hide=('#c07a3e', '#7f4723', '#341a1a'), iron=('#6b7496', '#3b405e', '#161729'), own=('#7f4723', '#7f4723', '#341a1a'), brass=('#4c5273', '#2b2d46', '#12121f'))
def sack(z, r, w=.0, n=24): return [V((C(a) * r * (1 + w * S(a * 8)), S(a) * r * .85 * (1 + w * S(a * 8)), z)) for a in [2 * pi * i / n for i in range(n)]]
T(loft([sack(-.50, .20), sack(-.47, .33), sack(-.32, .42), sack(-.12, .40), sack(.04, .28, .03), sack(.15, .16, .10), sack(.20, .15, .10), sack(.30, .25, .10), sack(.36, .30, .08), sack(.34, .24, .06)], smooth=60), 'hide', 1.7)
for a, L in ((-2.25, .20), (-1.75, .22), (-1.2, .24)): leaf([V((C(a) * r, S(a) * r * .85, z)) for r, z in ((.19, .13), (.30, .04), (.30 + L * .42, .04 - L))], [.022, .026, 0], .5, (C(a), S(a), .3), 0, 'own', 0.)      # the folds under its neck
def coin(c, n, r=.12, t=.045):
    n = V(n).normalized(); X = n.orthogonal().normalized(); Y = n.cross(X); c = V(c); o = lambda q, h: ring(c + n * h, q, q, 14, 2., X, Y)
    T(loft([o(r * .9, -t / 2), o(r, -t / 4), o(r, t / 4), o(r * .9, t / 2), o(r * .72, t / 2), o(r * .68, t / 4), o(.001, t / 4)], smooth=20), 'metal', .8)
for c_, n in (((-.10, -.05, .37), (-.3, -.6, 1)), ((.12, -.04, .38), (.4, -.6, 1)), ((.0, .03, .45), (.1, -.9, .6))): coin(c_, n)
for c_, n in (((-.34, -.36, -.44), (-.1, -.5, 1)), ((-.14, -.44, -.47), (.2, -.4, 1)), ((-.24, -.42, -.36), (-.2, -.9, .7))): coin(c_, n)
# the shackle and its ball
T(loft([[V((C(a) * (.19 + .05 * C(b)), S(a) * (.17 + .05 * C(b)), .175 + .055 * S(b))) for b in [2 * pi * k / 8 for k in range(8)]] for a in [2 * pi * i / 24 for i in range(24)]], closed=True, smooth=20), 'iron', 1.1)
def link(c, d, nrm, L=.10, r=.036):
    M = frame(c, d, nrm); T(loft([[M @ V((C(a) * (.06 + r * C(b)), r * S(b), S(a) * (L + r * C(b)))) for b in [2 * pi * k / 6 for k in range(6)]] for a in [2 * pi * i / 14 for i in range(14)]], closed=True, smooth=40), 'iron', .8)
link((.17, -.23, .08), (.35, -.35, -1), (1, -.6, 0)); link((.24, -.36, -.06), (.3, -.3, -1), (-.3, -1, .2))
T(ball(.21, (.33, -.42, -.32), n=16, rings=10), 'brass', 1.5)
R.finish(yaw=0, pitch=16)
