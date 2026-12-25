"""Master's Blueprint: a plan whose one thick line forks in two. Buildings that spawn units get both upgrade paths at Lv 4."""
from relic import *
R = Relic('r_both', own=('#2f78ea', '#1f4bb0', '#101f58'), ownD=('#9cc6ff', '#5f86d8', '#25377e'))
W, H = .44, .40; Q = .085
def path(v):
    """The sheet from its top curl, over the flat, to its bottom curl: (y, z)."""
    L = 2 * H; K = 1.5 * pi * Q; s = v * (L + 2 * K) - K
    if s < 0: a = -s / Q; k = 1 - .10 * a / pi; return (-Q + Q * k * C(a), H + Q * k * S(a))
    if s > L: a = (s - L) / Q; k = 1 - .10 * a / pi; return (-Q + Q * k * C(a), -H - Q * k * S(a))
    return (0., H - s)
sheet(lambda u, v: V(((u - .5) * 2 * W, *path(v))), 16, 36, .02, 'own', 'ownD', 1.5, 50, ref=(0, 5, 0))
# drawn on it, all within 4 mm of the paper so that it throws no shadow there: a grid, and the line that forks
flat = lambda P, y0, y1, pal, ink: T(loft([[V((x, y, z)) for x, z in P] for y in (-y0, -y1)], smooth=0), pal, ink)
for a in (-.22, 0, .22):
    flat([(-W, a - .008), (W, a - .008), (W, a + .008), (-W, a + .008)], 0, .0015, 'ownD', 0.)
    for j in range(-4, 4): flat([(a - .008, j * .1), (a + .008, j * .1), (a + .008, j * .1 + .1), (a - .008, j * .1 + .1)], 0, .0015, 'ownD', 0.)
w = .058; half = [(w, -.33), (w, -.10), (.22 + w, .05), (.22 + w, .11), (.36, .11), (.22, .28), (.08, .11), (.22 - w, .11), (.22 - w, .085)]
flat(half + [(0, -.04)] + [(-x, z) for x, z in half[::-1]], 0, .0035, 'mark', .8)
R.finish(yaw=18, pitch=14)
