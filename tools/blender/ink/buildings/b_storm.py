"""Stormcrow Rookery, Ink Legend: a giant crow that mantles over its brood. It grips a crag in the middle, its two wings are the roofs: they spread wide to both sides along the back in
long boards of feather; before it, over the den, a tree that lightning has split holds the nest where the storm sits."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_beastkin import *
U = InkBuilding('b_storm', ground='stone'); U.use('base'); U.guard = .54; U.door = V((-.33, -1.36, .10)); U.door_r = .10
U.palette(own=('#544d6e', '#322c48', '#14101f'), ownD=('#8b83a6', '#5a5275', '#241f36'), hair=('#e2b45c', '#96602c', '#3c2024'), wood=('#8a7f86', '#574c5c', '#231c2c'), stone=('#b9b2bd', '#7d7689', '#3a3447'))
# ------------------------------------------------------------------ the wings
W = {}
for s in (-1, 1):
    L = W[s] = Lodge([(s * .14, .72, 1.18, .72, .26), (s * .50, .98, 1.36, .56, .38), (s * .90, 1.03, 1.32, .44, .42), (s * 1.27, .98, .98, .36, .32)], nt=10, p=1.15, hem=.05)
    out = 1 if L.side(.5).y < 0 else -1           # the front
    L.walls('stone', k=.80, flare=.05); L.roof(trim=None, keel=.03)
    ribs(L, out, (.44, .60, .76, .90), 'bone', .030, .06, k=.80); ribs(L, -out, (.42, .62, .82), 'bone', .030, .06, k=.80)
    for sd in (-1, 1):
        f = L.surf(sd); N = 9
        for i in range(N):
            t = mix(.06, .97, (i + .5) / N); p, n = f(t, .80); q = f(t, 1.)[0]; dn = (q - f(t, .5)[0]).normalized(); al = (L._(L.c, min(t + .05, 1)) - L._(L.c, max(t - .05, 0))).normalized(); bk = .55 if sd == out else .30
            plume(p - n * .012, dn + al * bk, .36 if sd == out else .28, .088, n, 'own', 'ownD' if i % 2 else None, (0, 0, -.05))
        for i in range(6):
            t = mix(.14, .92, (i + .5) / 6); p, n = f(t, .36); dn = (f(t, .8)[0] - f(t, .2)[0]).normalized(); al = (L._(L.c, min(t + .05, 1)) - L._(L.c, max(t - .05, 0))).normalized(); plume(p + n * .008, dn + al * .5, .30, .105, n, 'field', 'metal' if i % 2 else None, ink=1.1, th=.16)
    Q = [tuple(L.P(1, i / 12, 0) + UP * .035) for i in range(13)]; keep(leaf(Q, [.01] + [.032] * 10 + [.022, .004], .9, UP, 0, 'metal', .8), 2)       # the arm of silver along the top
    e, m = L.P(1, 1, 0), (L._(L.c, 1) - L._(L.c, .94)).normalized(); X = m.cross(UP)
    for i, a in enumerate((-.75, -.38, 0, .38, .75)): plume(e - m * .10 + X * S(a) * .06 - UP * (.02 + .012 * abs(i - 2)), m * C(a) + X * S(a) + UP * -.75, (.40, .46, .48, .46, .40)[i] * .9, .085, UP + m * .3, 'field' if i % 2 == 0 else 'own', 'metal' if i % 2 == 0 else None, (0, 0, -.25))
for s in (-1, 1):
    for y, h in ((1, .66), (-1, .62)): sd = 1 if W[s].side(h).y * y > 0 else -1; window(W[s].wallM(sd, h - .11, .10, .80, .05), .05, .16); window(W[s].wallM(sd, h + .16, .10, .80, .05), .045, .14)
DN = porch(frame((.05, -1.17, 0), UP, (-.10, -1, 0)), .150, .34, .30)
# ------------------------------------------------------------------ the crag and the bird (drawn round its own middle, then set back between the wings), a ledge of the crag before it
n0, BY = len(F.new), .44
T(loft([kr((0, y, z), rx, f, b, .05, 9, .1, 2.6) for y, z, rx, f, b in ((.0, 0, .46, .44, .46), (.02, .22, .40, .38, .42), (.03, .40, .37, .35, .38), (.04, .50, .30, .28, .32))], smooth=0), 'stone', 1.4)
keep(T(loft([kr((0, y, z), rx, f, b, k, 10, 0, 2.1) for y, z, rx, f, b, k in ((.06, .42, .22, .22, .24, .02), (.04, .62, .31, .30, .30, .03), (.06, .86, .33, .30, .28, .04), (.08, 1.06, .28, .25, .22, .03), (.05, 1.26, .20, .20, .17, .02))], smooth=0), 'own', 1.5), 1.6)
for z, y, n, L, w, pal in ((.80, -.29, 3, .30, .095, 'own'), (.96, -.275, 4, .32, .090, 'ownD'), (1.12, -.225, 3, .32, .095, 'own')):
    for i in range(n): x = (i - (n - 1) / 2) * .145; plume((x, y + abs(x) * .45, z), (x * .3, -.16, -1), L, w, (x * 1.5, -1, .16), pal, None, (0, .10, 0), k=1.3)
for s in (-1, 1):
    limb((s * .15, -.10, .56), (s * .17, -.24, .44), [(0, .085), (1, .06)], 'hair', 7, .9, .1)
    for a in (-.45, 0, .45): d = V((S(a + s * .15), -C(a + s * .15), 0)); b = V((s * .17, -.22, .46)); keep(leaf([b, b + d * .13 + UP * .045, b + d * .22 - UP * .03, b + d * .24 - UP * .16], [.034, .036, .028, 0], .9, UP + d * .4, 0, 'hair', .8), 1.4)
for i in range(5): a = (i - 2) * .22; plume((S(a) * .16, .34, 1.12 - .02 * abs(i - 2)), (S(a) * .9, .56, -.72), .80, .105, (S(a) * .4, 1, .5), 'field' if i % 2 == 0 else 'own', 'metal' if i % 2 == 0 else None)
# ------------------------------------------------------------------ the head
HM = look((0, -.02, 1.42), 0, 1.0, .10)
with carve(HM):
    hd = keep(sweep([(0, .22, -.10, .15, .14, .18), (0, .10, .0, .245, .19, .24, .01), (0, -.05, .02, .270, .195, .23, .015), (0, -.18, -.015, .205, .150, .175, .02), (0, -.25, -.04, .14, .11, .12, .01)], 'own', 1.5, 12, 2.0, 0), 2.2)
    keep(sweep([(0, -.17, -.035, .165, .125, .070, .02), (0, -.30, -.045, .135, .120, .058, .03), (0, -.43, -.075, .095, .098, .050, .03), (0, -.54, -.130, .055, .064, .040, .02), (0, -.595, -.195, .022, .030, .022, .006), (0, -.605, -.265, .001, .001, .001)], 'hair', 1.4, 10, 1.8, 0), 2.4)
    o = sweep([(0, -.155, -.02, .185, .140, .085, .02), (0, -.215, -.025, .180, .145, .080, .03), (0, -.25, -.035, .150, .125, .065, .03)], 'metal', 1., 10, 1.8, 0); leaf([(0, -.22, .150), (0, -.36, .095), (0, -.50, -.020)], [.045, .034, 0], .5, (0, -.5, 1), 0, 'metal', .7)
    jw = sweep([(0, -.15, -.125, .135, .03, .06), (0, -.30, -.150, .095, .02, .05), (0, -.44, -.190, .045, .01, .03), (0, -.51, -.225, .004, .004, .004)], 'hair', 1., 8, 2., 0); paint(jw, lambda c, n: 'ink' if n.z > .5 else None)
    for s in (-1, 1):
        bigeye(s, (s * .205, -.150, .055), (s * .72, -.52, .50), .095, .062, .42, 'ownD', bw=.030)
        for i, (z, L, pal) in enumerate(((.05, .32, 'ownD'), (-.06, .36, 'own'), (-.16, .32, 'ownD'))): keep(tuft((s * .21, .0 + .02 * i, z), (s * .50, .85, .05 - .35 * i), (0, .3, .3), L, .080, (s, -.4, .2), pal, .9), 1.4)
    for i, (x, L, a) in enumerate(((0, .52, 1.0), (-.08, .46, .72), (.08, .46, .72), (-.15, .38, .42), (.15, .38, .42))): plume((x * .9, .02 + abs(x) * .3, .17 - abs(x) * .35), (x * 2.6, .85, a), L, .070, (x * 4, -.8, .8), 'field', 'metal' if i == 0 else None, (0, .10, .28), k=2.2)
for o in F.new[n0:]: warp(o, lambda p: p + V((0, BY, 0)))
HM = Matrix.Translation((0, BY, 0)) @ HM
T(loft([kr((x, y, z), rx, f, b, .05, 9, .1, 2.8) for x, y, z, rx, f, b in ((0, -.05, 0, .47, .42, .50), (.01, -.04, .20, .43, .38, .48), (-.01, -.02, .33, .39, .33, .46), (0, .02, .39, .30, .24, .40))], smooth=0), 'stone', 1.4)
for s in (-1, 1): SPM = frame((s * .435, -.08, .20), (-s * .16, 0, 1), (s, 0, .16)); dec(SPM, [(C(a) * .150, S(a) * .150) for a in [2 * pi * i / 10 for i in range(10)]], 'ink', .025); keep(spiral(SPM, .125, off=.035, w=.017, n=14), 9)
detail(rock((.23, -.31, .30), .11, .11, 22)); detail(rock((-.16, -.16, .34), .08, .07, 23))
for x, y, a, pal in ((-.02, -.30, .5, 'field'), (.24, -.08, -.9, 'ownD')): detail(plume((x, y, .40), (S(a), -C(a), .02), .26, .055, UP, pal, 'metal'))       # feathers it has shed
# ------------------------------------------------------------------ the split tree and the nest
TB = V((.02, -.88, 0)); NC = TB + V((.0, -.02, .80))
T(loft([ring(TB + V((x, y, z)), r, r * .94, 7, phase=.2) for x, y, z, r in ((0, 0, 0, .26), (.01, 0, .10, .17), (.02, -.01, .32, .140), (.01, 0, .52, .150), (.0, 0, .66, .19))], smooth=0), 'wood', 1.4)
for a in (.3, 1.5, 2.8, 4.0, 5.2): d = polar(a); keep(leaf([TB + d * .13 + UP * .17, TB + d * .25 + UP * .06, TB + d * .37], [.055, .045, .008], .8, d + UP, 0, 'wood', .8), 1.2)
rib([(TB + V((.09, -.115, .10)), V((.4, -1, 0))), (TB + V((.02, -.14, .34)), V((0, -1, 0))), (TB + V((.08, -.135, .52)), V((0, -1, 0))), (TB + V((.0, -.17, .62)), V((0, -1, 0)))], .026, 'glow', 1.)
for a, r, h in ((2.0, .40, .46), (4.3, .40, .50), (5.4, .38, .30), (.9, .38, .28)): d = polar(a); briar([NC + d * .08 - UP * .22, NC + d * .34 - UP * .10, NC + d * (r + .02) + UP * h * .4, NC + d * (r - .10) + UP * h], .055, ((.55, a), (.72, a + 2)), 'wood', .9, tn=.12)
keep(T(loft([ring(NC + UP * z, r, r * .95, 9, phase=.1) for z, r in ((-.14, .15), (-.03, .29), (.07, .33), (.10, .29), (.02, .20))], smooth=0), 'leather', 1.2, back=('ink', lambda p: p.normal.z > .8)), 2.5)
for i in range(11): a = 2 * pi * i / 11; d, t = polar(a), polar(a + 1.5); c = NC + d * .30 + UP * (.02 + .03 * (i % 3)); (keep if i % 2 else detail)(leaf([c - t * .16 + d * .04, c + UP * .02, c + t * .17 + d * .05 + UP * .03], [.012, .021, .003], .8, d, 0, 'wood' if i % 2 else 'leather', .6))
# ------------------------------------------------------------------ the front ledges, a brood in the small nest

for x, y, r, h, sd in ((-1.38, .62, .09, .16, 11), (1.39, .63, .09, .15, 13), (.40, -.62, .08, .14, 14), (-.62, 1.40, .08, .15, 15), (-.41, -.66, .07, .11, 16), (.40, 1.42, .07, .12, 17), (-.08, 1.24, .20, .26, 18)): rock((x, y, 0), r, h, sd)

for x, y in ((-1.42, 1.42), (-.62, .58), (1.42, 1.38), (.72, .57), (-.42, -.92), (.43, -.88), (.20, 1.44)): grass(x, y, 4, .17)
FB = V((-.33, -.36, .30)); rock(FB, .09, .14, 21, waist=1., top=.9); bowl(FB + UP * .13, .085, .06, ink=.7, n=6)
drift(-.95, 1.41, .16, .07, .05, 0, seed=4); drift(1.0, .58, .15, .06, .05, 0, seed=5); drift(.36, -1.08, .08, .14, .05, 0, seed=6)
U.use('worn')
for s, t, v in ((1, .62, .30), (-1, .36, .30)): L = W[s]; holes(L, ((1 if L.side(t).y < 0 else -1, t, v, .05, .16),))
arrow((.10, BY - .24, .92), (.2, -1, .2), (0, 0, .3)); arrow(W[-1].P(1, .5, .1), (-.4, -.5, .8), (0, 0, .1))
U.use('base'); tidy(U)
R_ = [o for o in F.groups['base']]; SG = []
for s in (-1, 1): L = W[s]; sd = 1 if L.side(.5).y < 0 else -1; t = .52; p, n = L.on(sd, t, .50, .05); SG.append({'M': frame(p, UP - n * n.z, n) @ Matrix.Diagonal((.55, .55, .55, 1)), 'on': R_})
U.kit(beacons={'at': NC + UP * .08, 'k': .88}, embers={'at': FB + UP * .20, 'k': 1.0}, spires={'at': (0, BY + .10, 1.38), 'k': .62, 'r': .36}, crowns=[{'at': W[s].P(1, .40, 0) - UP * .02, 'k': .62, 'r': .16} for s in (-1, 1)],
      ridges=[{'pts': [tuple(W[s].P(1, t, 0)) for t in (.58, .72, .86)], 'k': .52} for s in (-1, 1)], horns=[{'at': DN @ V((s * .19, -.03, .20)), 's': s, 'k': .8} for s in (-1, 1)], sign=SG,
      arcs=[(NC + UP * .7, HM @ V((-.05, .2, .5))), (HM @ V((.1, .1, .5)), W[1].P(1, .42, 0) + UP * .25), (NC + UP * .55, W[-1].P(1, .45, 0) + UP * .2)])
done(U)
