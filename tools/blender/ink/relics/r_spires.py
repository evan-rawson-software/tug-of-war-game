"""Twin Spires: two slim towers side by side, one roof red and one blue, a bridge between them. Your tower counts as two buildings."""
from relic import *
R = Relic('r_spires', el='Light', flesh=('#f0432f', '#a81f2e', '#4a0e22'), own=('#3f74e0', '#2647a0', '#121f52'), cloth=('#fbf0d8', '#c4b09c', '#564452'), stone=('#a89cb4', '#6c6180', '#2c263c'))
def tower(x, top, tip, pal, r=.15, n=14):
    L = lambda *p, sm=25: lathe(p, n, (x, 0, 0), sm)
    T(L((r * 1.22, -.72), (r * 1.22, -.60), (r * 1.02, -.54), (r, top - .16), (r * 1.22, top - .08), (r * 1.22, top + .02)), 'cloth', 1.7)
    T(L((r * 1.66, top - .02), (r * 1.68, top + .04), (r * .92, top + .32), (.002, tip), sm=50), pal, 1.8)
    T(L((.045, tip - .10), (.07, tip - .05), (.045, tip), (.002, tip + .13)), 'metal', 1.1)
    y = -r - .005
    cut([(x + a, b) for a, b in ((-.055, top - .42), (.055, top - .42), (.055, top - .24), (0, top - .17), (-.055, top - .24))], y, 'ink', 0, .03)
tower(-.335, .16, .82, 'flesh'); tower(.335, -.06, .60, 'own')
# the bridge
def arch(z0, z1, h, y): return [V((x, y, z)) for x, z in [(-.21, z1), (-.21, z0 - .10)] + [(-.20 + .40 * i / 6, z0 - .10 + h * S(pi * i / 6)) for i in range(7)] + [(.21, z0 - .10), (.21, z1)]]
T(loft([arch(-.24, -.16, .13, y) for y in (-.12, .12)], smooth=0), 'stone', 1.4)
box((0, 0, -.14), (.46, .28, .10), 'metal', 1.2)
R.finish(yaw=0, pitch=8)
