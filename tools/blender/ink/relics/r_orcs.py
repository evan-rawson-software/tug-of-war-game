"""Bloodtusk Totem: a fierce head carved in a log, with two great tusks dipped in red. Orcs count as one more."""
from relic import *
R = Relic('r_orcs', col='Orcs', el='Fire', skin=('#8fa04e', '#55642c', '#25291a'), wood=('#d9a067', '#8a5330', '#331a18'), flesh=('#ee3b30', '#a01826', '#450c1a'))
plaque()
b = lambda z, w, f, bk=.16, k=.0, p=5., sl=0.: kr((0, 0, z), w, f, bk, k, 12, p=p, pitch=-sl)
# the log, its bare end on top, painted all over but for its foot
T(loft([b(-.56, .22, .16), b(-.40, .24, .18), b(-.36, .24, .18)], smooth=0), 'wood', 1.5)
T(loft([b(.49, .26, .20, .20, sl=.45), b(.46, .29, .23, .23, sl=.45), b(.12, .28, .20, k=.04), b(.0, .25, .19, k=.03), b(-.10, .28, .21, k=.02), b(-.18, .33, .25), b(-.38, .30, .23, k=.03), b(-.43, .24, .18)], smooth=0), 'skin', 1.6)
# eyes, the heavy brow, the nose
for s in (-1, 1):
    leaf([V((s * .03, -.245, .03)), V((s * .14, -.245, .075)), V((s * .28, -.20, .14))], [.06, .11, .04], .3, (0, -1, 0), 0, 'ink', .3)
    leaf([V((s * .055, -.285, .030)), V((s * .14, -.285, .062)), V((s * .23, -.255, .115))], [.0, .070, .0], .4, (0, -1, 0), 0, 'glow', .3)
    leaf([V((s * -.02, -.30, .085)), V((s * .17, -.30, .18)), V((s * .36, -.20, .30))], [.06, .075, .02], .6, (0, -1, .1), 0, 'skin', 1.2)
T(loft([[V((x * k, y - d, z)) for x, y in ((-.06, -.18), (0, -.25), (.06, -.18))] for z, k, d in ((.12, .5, .02), (-.08, 2.1, .11), (-.135, 1.5, .02))], smooth=0), 'skin', 1.)
# the mouth, its teeth, the tusks
leaf([V((-.28, -.24, -.255)), V((0, -.29, -.265)), V((.28, -.24, -.255))], [.04, .095, .04], .3, (0, -1, 0), 0, 'ink', .4)
for x, u in ((-.13, -1), (0, -1), (.13, -1), (-.065, 1), (.065, 1)): leaf([V((x, -.31, -.265 - u * .085)), V((x, -.32, -.265 + u * .035))], [.055, 0], .5, (0, -1, 0), 0, 'bone', .5)
for s in (-1, 1):
    P = spline([V((s * .18, -.22, -.34)), V((s * .33, -.34, -.34)), V((s * .45, -.34, -.12)), V((s * .46, -.27, .14)), V((s * .36, -.24, .38))], 17); W = spline([.085, .10, .085, .055, 0.], 17)
    T(tube(P[:12], W[:12], 8, 12, smooth=30), 'bone', 1.4); T(tube(P[11:], [q * 1.03 for q in W[11:16]] + [0], 8, 6, smooth=30), 'flesh', 1.3)
    T(tube([P[1], P[3]], [W[1] * 1.12, W[3] * 1.12], 8, 2, smooth=0), 'metal', .9)
for o in F.new:
    if not o.get('still'): o.data.transform(Matrix.Diagonal((.88, .88, .90, 1)))
R.finish(yaw=-14, pitch=18)
