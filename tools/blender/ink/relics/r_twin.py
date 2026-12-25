"""Twin Seal: two red wax seals on one deed, the same to the last drop. Copies of buildings in your base cost less gold."""
from relic import *
R = Relic('r_twin', own=('#f03c3a', '#a8192f', '#470a20'), ownD=('#a3142c', '#7a0f28', '#3d0a1e'), flesh=('#ffc2a6', '#f0745e', '#7a1828'), cloth=('#f7ebcf', '#c9b08c', '#5c463c'))
X, Z = (1, 0, 0), (0, 0, 1)
def seal(cx, cz, y0):
    w = lambda a: 1 + .075 * S(a * 5 + .4) + .05 * S(a * 3 + 2.) + .05 * S(a * 7)
    blob = lambda r, y: [V((cx + C(a) * r * w(a), y0 + y, cz + S(a) * r * w(a))) for a in [2 * pi * i / 48 for i in range(48)]]
    o = lambda r, y: ring((cx, y0 + y, cz), r, r, 48, 2., X, Z)
    T(loft([blob(.29, .05), blob(.325, .0), blob(.31, -.06), o(.255, -.10), o(.225, -.10), o(.215, -.04)], (True, False), smooth=30), 'own', 1.6)
    T(loft([o(.222, -.03), o(.222, -.05)], smooth=0), 'ownD', .3)
    # the stamp: a tower
    cut([(cx + x, cz + z) for x, z in ((-.09, -.17), (-.03, -.17), (-.03, -.06), (.03, -.06), (.03, -.17), (.09, -.17), (.09, .04), (.13, .07), (.13, .18), (.075, .18), (.075, .12), (.028, .12), (.028, .18), (-.028, .18), (-.028, .12), (-.075, .12), (-.075, .18), (-.13, .18), (-.13, .07), (-.09, .04))], 0, 'flesh', .8, .05, on=lambda x, z: y0 - .08)
# the deed they close, its corners cut and curled
T(loft([[V((x * k, y, z * k)) for x, z in ((-.44, -.50), (.30, -.50), (.44, -.36), (.44, .54), (-.30, .54), (-.44, .40))] for k, y in ((1, .16), (1, .12), (.96, .11))], smooth=0), 'cloth', 1.6)
for s in (-1, 1): T(tube([(-.46 * s - .02, .12, .52 * s + .02), (.46 * s, .12, .52 * s + .02)], [.055, .055], 8, 2), 'cloth', 1.2)
seal(-.21, .22, .0); seal(.21, -.22, -.03)
R.finish(yaw=8, pitch=8)
