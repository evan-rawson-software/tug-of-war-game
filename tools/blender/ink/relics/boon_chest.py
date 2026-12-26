"""War Chest: an open chest full of gold. You start battles with more gold."""
from relic import *
R = Relic('boon_chest', el='Light', col=('#8a4fd0', '#5c2f98', '#26123f'), wood=('#a8602f', '#6b371f', '#2c1414'), own=('#ffe26a', '#ffb52a', '#a85a12'), ownD=('#5a2c1c', '#3a1a16', '#170a0c'))
crest()
w, d = .41, .20; n0 = len(F.new)
q = lambda k, z: [V((x * w * k, y * d * k, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
T(loft([q(.90, -.42), q(1, -.04)], smooth=0), 'wood', 1.8)
T(loft([q(1.05, -.10), q(1.06, -.0), q(.90, -.0)], (True, False), smooth=0), 'metal', 1.3)
for s in (-1, 1): box((s * w * .62, -d * .97, -.24), (.10, .05, .38), 'metal', 1.1)
box((0, -d * 1.05, -.12), (.17, .07, .19), 'metal', 1.4); box((0, -d * 1.05 - .04, -.13), (.05, .03, .09), 'ink', 0)
# the gold heaped in it
T(ball(.38, (0, .0, -.05), (1, .55, .62), n=16, rings=8), 'own', 1.2)
def coin(c, n, r=.105, t=.045):
    n = V(n).normalized(); X = n.orthogonal().normalized(); Y = n.cross(X); c = V(c); o = lambda q, h: ring(c + n * h, q, q, 14, 2., X, Y)
    T(loft([o(r * .9, -t / 2), o(r, -t / 4), o(r, t / 4), o(r * .9, t / 2), o(r * .70, t / 2), o(r * .66, t / 4), o(.001, t / 4)], smooth=20), 'own', 1.)
for c_, n in (((-.22, -.16, .10), (-.4, -1, .7)), ((.02, -.18, .16), (.1, -1, .5)), ((.24, -.14, .09), (.5, -1, .6))): coin(c_, n)
# the lid, thrown back
L = lambda x, k=1.: [V((x, .20 + a * k, .02 + b * k)) for a, b in ((0, 0), (.02, .28), (.10, .42), (.20, .44), (.26, .30), (.16, 0))]
T(loft([L(-w), L(w)], smooth=0), 'wood', 1.7)
for x in (-w * .62, w * .62, ): T(loft([[p + V((0, -.02, .015)) for p in L(x - .05)], [p + V((0, -.02, .015)) for p in L(x + .05)]], smooth=0), 'metal', 1.)
for o in F.new[n0:]: o.data.transform(Matrix.Translation((0, -.24, -.09)) @ Matrix.Diagonal((.90, .90, .80, 1))); o.data.update()
R.finish(yaw=0, pitch=16)
