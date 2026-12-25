"""Stone Idol: a squat stone idol with a stern face, moss creeping over it. Earth counts as one more."""
from relic import *
R = Relic('r_earth', el='Earth', col='Earth', stone=('#dccbb0', '#94806c', '#3b2d2c'), leaf=('#8fc93a', '#4c8a2c', '#1c3d22'), own=('#ffb52e', '#ffb52e', '#e07a18'))
plaque(); n0 = len(F.new)
def block(secs, pal='stone', ink=1.5, dx=0.):
    """Hewn stone with bevelled corners, from sections (z, half width, front, back)."""
    q = lambda z, w, f, b: [V((x * w + dx, y, z)) for x, y in ((-1, -f * .55), (-.72, -f), (.72, -f), (1, -f * .55), (1, b * .6), (.7, b), (-.7, b), (-1, b * .6))]
    return T(loft([q(*s) for s in secs], smooth=0), pal, ink)
def mark(pts, y, pal, ink=.3): o = cut(pts, 0, pal, ink, .03); warp(o, lambda v: v + V((0, y, 0)))
block([(-.58, .30, .20, .12), (-.54, .33, .24, .14), (-.28, .29, .22, .14), (-.24, .2, .20, .14)])                                      # the body, and the hands on it
for s in (-1, 1): block([(-.50, .07, .26, .1), (-.46, .10, .31, .1), (-.31, .10, .30, .1), (-.26, .07, .2, .1)], dx=s * .16, ink=1.2)
block([(-.29, .27, .24, .12), (-.25, .31, .28, .12), (.10, .33, .27, .12), (.30, .32, .25, .12), (.34, .28, .22, .12)])                  # the head, and its stepped crown
block([(.30, .35, .29, .13), (.33, .37, .31, .14), (.42, .37, .31, .14), (.45, .35, .29, .13)], ink=1.3); block([(.44, .20, .24, .1), (.46, .22, .26, .1), (.55, .21, .25, .1), (.58, .18, .22, .1)], ink=1.3)
for s in (-1, 1): block([(-.16, .05, .12, .1), (-.12, .08, .14, .1), (.10, .08, .14, .1), (.15, .05, .12, .1)], dx=s * .37, ink=1.3)       # the ears
T(loft([[V((x * w, y, z)) for x, y in ((-1, -.25), (-.6, -.25 - d), (.6, -.25 - d), (1, -.25))] for z, w, d in ((-.06, .10, .12), (-.03, .115, .15), (.16, .06, .13))], smooth=0), 'stone', 1.)   # the nose
for s in (-1, 1):
    o = block([(.10, .175, .33, .1), (.125, .19, .38, .1), (.20, .19, .37, .1), (.245, .17, .30, .1)], ink=1.2, dx=s * .18); warp(o, lambda v: v + V((0, 0, .26 * (abs(v.x) - .19))))   # the brow, drawn down over the nose
    mark([(s * .075, .10), (s * .275, .14), (s * .27, -.01), (s * .12, -.02)], -.285, 'ink'); mark([(s * .125, .085), (s * .235, .10), (s * .225, .02), (s * .15, .015)], -.31, 'own', 0)
mark([(-.13, -.11), (.13, -.11), (.22, -.21), (.12, -.185), (-.12, -.185), (-.22, -.21)], -.285, 'ink')
# moss on one corner of the crown and at the foot
leaf([(-.40, -.20, .40), (-.24, -.27, .47), (.03, -.27, .46)], [.05, .075, .0], .9, (0, -1, .3), 8, 'leaf', 1.3, 50)
for x, L, w in ((-.33, .27, .085), (-.20, .17, .06)): leaf([(x, -.31, .46), (x, -.37, .38), (x + .01, -.40, .46 - L)], [w * .9, w, .012], .4, (0, -1, 0), 6, 'leaf', 1.1, 50)
leaf([(.10, -.22, -.56), (.24, -.27, -.52), (.37, -.18, -.40)], [.02, .07, .0], .7, (0, -1, .2), 7, 'leaf', 1.2, 50)
for o in F.new[n0:]: o.data.transform(Matrix.Diagonal((.80, .80, .88, 1)))
R.finish(yaw=-14, pitch=8)
