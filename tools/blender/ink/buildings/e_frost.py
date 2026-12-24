"""Frostwing Aerie, Ink Legend (Bronze): a great white hawk mantles over its nest. It faces the inner corner of the stair; its folded wings, feather laid on feather in the team's colour, are the roofs of the two roosts,
its breast the tower between them. In the front corner, under the tip of a wing, the open nest."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_elves import *
U = elf_building('e_frost', bone=('#cdc6e8', '#8b80b6', '#332953'), brass=('#f0b63c', '#a8641f', '#43210f')); U.door = V((-.24, -1.22, 0)); U.guard = .66; U.door_r = 0
WH, SHD, BZ = 'own', 'bone', 0.
def feather(b, d, L, w, nrm, pal=WH, tip='hide', half=SHD, ink=1., tl=.34, at_=.62, bend=0.):
    """One big flat blade: a light half and a shaded half, its last third dipped in another colour; bend: how far its tip turns up along nrm."""
    b, d, n = V(b), V(d).normalized(), V(nrm).normalized(); q = lambda t: b + d * L * t + n * bend * t * t
    o = leaf([q(0), q(.28), q(at_), q(.86), q(1)], [w * .42, w * .86, w, w * .62, 0], .10, n, 0, pal, ink, 0, half=half, tmin=.010)
    if tip: c = 1 - tl; W_ = lambda t: w * (1. if t <= at_ else mix(1., .62, (t - at_) / (.86 - at_)) if t < .86 else mix(.62, 0, (t - .86) / .14)); o2 = leaf([q(c - .10), q(c), q(.87), q(1.012)], [0, W_(c) * 1.03, .60 * w * 1.04, 0], .135, n, 0, tip, 0, 0, tmin=.013); o2['freev'] = [0.] * len(o2.data.vertices)
    return o
MIR = Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))       # the stair is the same seen from the other side of its diagonal
# ------------------------------------------------------------------ the wings
def wing(P, hw, ez, nf, tips, wf=.155, seed=0):
    """A roof of feathers: rows laid from the bone of the wing down both sides, their tips over the eave."""
    r = leafroof(P, hw, ez, 'field', lobes=0, nt=10, spine=None, veins=False, flip=.02); rg = random.Random(seed)
    for sd in (-1, 1):
        f = r.fn(sd)
        for i in range(nf):
            t = (i + .5) / nf * .97; w = r.w(t)
            if w < .05: continue
            a, n0 = f(t, .30); b, n1 = f(min(1, t + .035), 1.02); d = b - a; o = feather(a + n0 * .012, d - n1 * .0, d.length * (1.24 + .06 * (i % 2)), wf * min(1, .45 + w * 1.6), n1, 'field', WH if i % 2 == tips else None, None, 1., tl=.26, bend=.03); keep(o, 1.3)
        for i in range(nf):
            t = (i + .0) / nf * .97 + .02; w = r.w(t)
            if w < .05: continue
            a, n0 = f(t, .0); b, n1 = f(min(1, t + .03), .44); d = b - a; feather(a + n0 * .030 + UP * .01, d, d.length * 1.02, wf * .80 * min(1, .45 + w * 1.6), n1, WH, None, SHD if i % 2 else None, .8, bend=.02)
    q = [r.P(1, t, 0) + UP * .045 for t in (0, .15, .32, .5, .68, .84, .97)]; leaf(q, [.060, .072, .075, .060, .048, .034, 0], .85, (0, 0, 1), 13, WH, 1.2, 40)       # the bone of it
    return r
LP = [(-.02, .08, 1.10), (-.40, .16, 1.30), (-.80, .46, 1.30), (-.92, .98, 1.12), (-.88, 1.36, 1.30)]
RP = [(.08, -.02, 1.10), (.14, -.42, 1.28), (.36, -.74, 1.20), (.86, -.78, .98), (1.30, -.70, .96)]
LW = wing(LP, [.30, .42, .42, .40, .06], [.62, .58, .55, .58, 1.06], 8, 0, seed=1); RW = wing(RP, [.30, .42, .44, .26, .04], [.62, .58, .55, .62, .84], 8, 0, seed=2)
for r, sd, tip in ((LW, 1, None), (RW, -1, None)):      # the long blades past the end of it
    p, d = r.c(.90); d.z = 0; d.normalize(); s = d.cross(UP)
    for i in range(4)[::-1]: a = (i - 1.2) * .24 * (1 if r is LW else -1); e = d * C(a) + s * S(a); keep(feather(r.c(.80 - .04 * i)[0] + UP * (.05 - .012 * i), e + UP * (.42 - .13 * i), .50 - .02 * i, .075, UP - e * .4, WH, 'field', SHD, 1.1, tl=.40), 1.3)
# ------------------------------------------------------------------ the roosts under them
LH = livewall([(-.15, .10), (-.46, .16), (-.78, .46), (-.92, .92), (-.92, 1.30)], [.30, .32, .33, .32, .20], .66, n=8); RH = livewall([(.10, -.15), (.16, -.44), (.36, -.72), (.74, -.80), (1.0, -.78)], [.30, .32, .31, .20, .10], .66, n=8)
# ------------------------------------------------------------------ the breast: a tower of living wood, feathered at the shoulders
D = V((-1, -1, 0)).normalized(); X = V((1, -1, 0)).normalized()
TT = trunk([(.05, .05, 0), (.05, .05, .14), (.03, .03, .60), (-.03, -.03, 1.05), (-.09, -.09, 1.42)], [.50, .42, .36, .34, .17], 8, .10, 0, steps=8, ph=-3 * pi / 4)
for row, (z, n, L, w, r) in enumerate(((1.36, 9, .36, .105, .17), (1.12, 11, .42, .125, .29), (.86, 11, .40, .13, .345))[::-1]):
    for i in range(n): a = 2 * pi * (i + .5 * (row % 2)) / n; e = D * C(a) + X * S(a); c = V((-.07, -.07, 0)) * (z - .8); feather(V((0, 0, z)) + c + e * r, e * .42 - UP, L, w, e + UP * .3, WH, 'hide' if row == 0 else None, SHD if i % 2 else None, .9, bend=.05)
def yr(y, cz, rx, zu, zd, keel=0., n=16, p=2.1):
    """A ring across the hawk's length, with a keel below."""
    out = []
    for i in range(n):
        a = 2 * pi * i / n; s, c = S(a), C(a); k = (abs(s) ** p + abs(c) ** p) ** (-1 / p); out.append(V((s * k * rx, y, BZ + cz - c * k * (zd if c > 0 else zu) - (keel if i == 0 else 0))))
    return out
# ------------------------------------------------------------------ the head, the Frostwing's own hawk
MH = Matrix.Translation((-.13, -.13, 1.60)) @ Matrix.Rotation(-pi / 4, 4, 'Z') @ Matrix.Rotation(.10, 4, 'X') @ Matrix.Scale(1.95, 4)
with within(MH):
    def hr(y, cz, rx, zu, zd, n=14, p=2.0): return [q - V((0, 0, BZ)) for q in yr(y, cz, rx, zu, zd, 0, n, p)]
    T(loft([hr(*q) for q in ((.150, .0, .045, .045, .05), (.105, .0, .092, .085, .085), (.030, .002, .112, .100, .092), (-.050, .0, .108, .096, .082), (-.120, -.008, .080, .074, .062), (-.165, -.012, .055, .056, .048))], smooth=48), WH, 1.2)
    leaf([(0, -.135, -.004), (0, -.215, .012), (0, -.300, -.006), (0, -.350, -.075), (0, -.335, -.170)], [.056, .064, .056, .038, 0], .74, (1, 0, 0), 13, 'brass', 1.2, 45)        # the hook
    leaf([(0, -.120, -.014), (0, -.158, -.006), (0, -.190, .000)], [.064, .068, .058], .90, (1, 0, 0), 5, 'metal', .8, 40)                                    # the cere, banded in metal
    for s in (-1, 1):
        leaf([(s * .038, -.165, -.050), (s * .046, -.230, -.044), (s * .030, -.305, -.062)], [.004, .009, 0], .5, (s, -.2, 0), 0, 'ink', 0)
        leaf([(s * .096, -.012, -.046), (s * .076, -.100, -.058), (s * .044, -.170, -.050)], [0, .011, .006], .5, (s, -.3, -.2), 0, 'ink', 0)                      # the gape
        leaf([(s * .054, -.168, .010), (s * .090, -.115, .020), (s * .116, -.045, .026), (s * .118, .030, .010)], [.004, .034, .030, 0], .28, (s, -.35, .1), 7, 'ink', 0, 50)      # the eye's socket
        leaf([(s * .082, -.140, .014), (s * .108, -.092, .022), (s * .123, -.040, .030)], [.002, .0185, .002], .5, (s, -.4, .1), 5, 'glow', 0, 50); leaf([(s * .109, -.112, .020), (s * .114, -.100, .021), (s * .118, -.088, .022)], [0, .010, 0], .5, (s, -.4, .1), 0, 'ink', 0)
        keep(leaf([(s * .020, -.200, .046), (s * .078, -.135, .062), (s * .128, -.055, .075), (s * .150, .050, .100), (s * .150, .200, .175)], [.010, .030, .036, .034, 0], .42, (s * .75, -.25, .75), 11, WH, 1.1, 50), 1.5)      # the brow: one hard stroke
        leaf([(s * .030, -.196, .040), (s * .086, -.130, .046), (s * .134, -.045, .054)], [.003, .010, 0], .6, (s, -.3, .0), 5, 'ink', 0)
        for (y, z, L, w, up_) in ((.010, -.030, .27, .046, .02), (.0, -.078, .22, .040, -.22)): feather((s * .098, y, z), (s * .30, 1, up_), L, w, (s, -.15, .15), WH, 'hide', None, .8)
    leaf([(0, -.195, .058), (0, -.110, .104), (0, .000, .124), (0, .110, .115)], [.012, .034, .038, 0], .5, (0, -.2, 1), 8, 'metal', .9, 45); detail(leaf([(0, -.150, .100), (0, -.105, .124), (0, -.055, .134)], [0, .012, 0], .7, (0, -.4, 1), 0, 'glow', .4))
    for x, L, w in ((0, .36, .048), (-.055, .29, .042), (.055, .29, .042)): feather((x, .045, .095), (x * 2.4, 1, .30), L, w, (x * 6, -.35, 1), WH, 'hide', SHD, .9)
with within(MH): leaf([(0, -.095, -.052), (0, -.180, -.066), (0, -.265, -.088)], [.030, .026, 0], .85, (1, 0, 0), 6, 'brass', .9, 45); leaf([(0, -.110, -.030), (0, -.180, -.040), (0, -.240, -.062)], [.016, .014, 0], 1.4, (1, 0, 0), 0, 'ink', 0)
# ------------------------------------------------------------------ the tail
for i in (0, 4, 1, 3, 2): a = (i - 2) * .30; e = -D * C(a) + X * S(a); keep(feather(V((.17, .17, .92)) + UP * .012 * (2 - abs(i - 2)), e * .62 + UP * .62, .74 - .05 * abs(i - 2), .105, UP - e * .6, WH, 'field', SHD, 1.1, tl=.42), 1.4)
# ------------------------------------------------------------------ doors, windows, stems
c0 = V((.05, .05, 0)); BM = frame(c0 - D * .375 + UP * .20, UP - D * -.10, -D); leafwin(BM, .065, .30); cloth(frame(c0 - D * .33 + X * .22 + UP * .84, UP, -D + X * .6), .075, .54, .05, .07); cloth(frame(c0 - D * .33 - X * .22 + UP * .84, UP, -D - X * .6), .075, .54, .05, .07)
for a in (.5, 2.5, 5.5): root(c0 + polar(a - .78) * .38, polar(a - .78), .16, .06, .14, .1)
leafdoor(frame(c0 + D * .425, UP, D), .13, .46)
def fr(w): return -1 if w.p(-1, .7, .3).y < w.p(1, .7, .3).y else 1
FO = 1 if (LH.p(1, .4, .3) - LH.p(-1, .4, .3)).x < 0 else -1         # the outer side of the left roost
FI = fr(RH)
for t in (.36, .60, .84): leafwin(LH.M(FO, t, .20), .05, .24)
for t in (.62, .86): leafwin(LH.M(-FO, t, .20), .05, .22)
LH.stems(FO, (.22, .48, .72, .96), w=.034); LH.stems(-FO, (.50, .74, .97), w=.034)
leafwin(RH.M(FI, .40, .20), .05, .24); RH.stems(FI, (.24, .54, .80, .97), w=.034); leafwin(RH.M(FI, .67, .20), .045, .22); leafwin(RH.M(-FI, .62, .20), .045, .22); RH.stems(-FI, (.45, .76, .97), w=.034)
LH.grain(FO, [(.30, .1, .4), (.53, .3, .55), (.90, .1, .4)], 1); RH.grain(FI, [(.32, .1, .3), (.60, .3, .5), (.74, .1, .4)], 2)
leafwin(frame((-.922, 1.335, .16), UP, (0, 1, 0)), .07, .30)
# ------------------------------------------------------------------ the nest
N = V((1.10, -1.10, 0)); rg = random.Random(4)
T(loft([[N + V((r * C(a), r * S(a), z)) for a in [2 * pi * i / 10 for i in range(10)]] for r, z in ((.24, .0), (.34, .15), (.36, .27), (.28, .29), (.18, .18), (.02, .15))], (True, True), 25), 'wood', 1.2, back=('ink', lambda p: p.index >= 30))
for i in range(15): a = 2 * pi * i / 15 + rg.uniform(-.1, .1); e = V((C(a), S(a), 0)); t = e.cross(UP) * (1 if i % 2 else -1); z = .10 + .17 * ((i * 7) % 5) / 4; p = N + e * (.31 + .05 * z / .3) + UP * z; leaf([p - t * .20 - e * .03, p + e * .03, p + t * .17 + e * .02 + UP * rg.uniform(-.02, .07)], [.0, .022, 0], .8, e, 0, 'own' if i % 5 == 0 else 'wood', .6)
for x, y, k in ((-.17, -.09, 1), (.02, -.19, .9), (-.12, .13, .85)): T(loft([ring(N + V((x, y, .20 + z * k)), r * k, None, 8) for z, r in ((0, .04), (.05, .072), (.11, .060), (.165, .004))], (True, False), 60), WH, .8)
for a, L in ((2.3, .30), (3.6, .26), (.4, .26)): p = N + polar(a) * .30 + UP * .24; feather(p, polar(a) * .5 + UP * .7, L, .045, polar(a), WH if L > .27 else 'field', 'field' if L > .27 else WH, None, .7)
# ------------------------------------------------------------------ a perch for the Frostwing at the door; cloth; what lies about
pp = U.door; T(tube([(pp.x + .02, pp.y, 0), (pp.x, pp.y, .10), (pp.x + .01, pp.y, .19)], [.045, .028, .026], 6, 4, smooth=0), 'wood', .8); leaf([pp + V((-.15, .02, .20)), pp + V((0, 0, .175)), pp + V((.15, -.02, .21))], [.014, .024, .014], .9, (0, 0, 1), 5, 'wood', .8)
cloth(LH.M(FO, .72, .56), .10, .46, .06, .06); cloth(RH.M(FI, .54, .56), .10, .44, .06, .06)
for q in ((-1.36, -.38), (-1.40, 1.36), (.42, .38), (.36, -1.38), (1.38, -.62), (-.40, -.62)): fern((*q, 0), 5, .17, .028, int(abs(q[0] * 50)))
for a in ((-1.22, -.30, .13, .08, .06, .4), (-1.36, 1.02, .07, .15, .06, 0), (.64, -1.36, .16, .07, .05, 0), (.36, .20, .08, .16, .06, 0), (1.34, -.62, .12, .07, .05, 0)): drift(*a, seed=int(abs(a[0] * 30)))
U.use('worn'); wallcrack(LH.surf(FO), [(.50, .56), (.54, .42), (.49, .28), (.53, .10)]); wallcrack(RH.surf(FI), [(.50, .56), (.47, .40), (.52, .26), (.48, .10)])
for a, t in ((.5, .30), (6.6, .5), (3.2, .4)): p, n = TT(a, t); arrow(p, n, (.1, -.1, .5))
for r, sd, t in ((LW, FO, .62), (RW, FI, .42), (LW, -FO, .5)): hole(r.fn(sd), t, .66, .07, .17, False)
U.use('base'); tuck_in(U)
U.kit(beacons={'at': N + UP * .26, 'k': .95}, embers=None, spires={'at': (.0, .0, 1.15), 'r': .28, 'k': .95}, crowns=None, ridges=[{'pts': [LW.P(1, t, 0) + UP * .03 for t in (.30, .52, .74)], 'k': .62}, {'pts': [RW.P(1, t, 0) + UP * .03 for t in (.30, .52)], 'k': .62}], horns=None, sign=None,
      arcs=[(V((-.05, -.05, 1.9)), LW.P(1, .8, 0)), (V((-.05, -.05, 1.9)), RW.P(1, .8, 0))], no_feet=[(-.5, -.5)])
U.finish()
