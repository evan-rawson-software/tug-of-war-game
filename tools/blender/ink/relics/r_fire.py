"""Ember Heart: a heart of charcoal, open in front, its fire inside and one flame on top. Fire counts as one more."""
from relic import *
R = Relic('r_fire', el='Fire', col='Fire', own=('#ff7a14', '#e04a0c', '#8a1a10'), ownD=('#6a4648', '#3f2833', '#1d131b'), hair=('#ffc62e', '#ff9a1c', '#c8400f'), bone=('#fff6c4', '#ffe07a', '#e08a20'))
plaque()
pt = lambda t: (.0290 * 16 * S(t) ** 3, .0290 * (13 * C(t) - 4.4 * C(2 * t) - 2 * C(3 * t) - C(4 * t)) - .03)
def rim(k, y, jag=0., n=48): return [V((x * k * (q := 1 - jag * (i % 4 == 0)), y, (z + .05) * k * q - .07)) for i, (x, z) in enumerate(pt(2 * pi * i / n) for i in range(n))]
T(loft([rim(.80, .14), rim(.98, .06), rim(1.03, -.02), rim(.98, -.10), rim(.80, -.16, .10), rim(.78, -.06, .10)], (True, False), 30), 'ownD', 1.8)
for k, y, sl in ((.80, -.09, 'own'), (.56, -.11, 'hair'), (.30, -.13, 'bone')): T(loft([rim(k, y + .03, .06), rim(k, y, .06)], smooth=0), sl, 0)
flame((0, -.02, .10), (0, 0, 1), (1, 0, 0), .54, .17, (0, -1, 0), spl=12, ink=1.4); flame((-.15, .04, .14), (-.25, 0, 1), (-1, 0, 0), .30, .10, (0, -1, 0), spl=9, ink=1.1)
R.finish(yaw=10, pitch=6)
