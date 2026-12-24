"""Stormcrow Rookery, Ink Legend: a giant crow that mantles over its brood. It grips a crag in the middle, its two wings are the roofs: they reach out to both sides and round to the front in
long boards of feather; behind the left one a tree that lightning has split holds the nest where the storm sits."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_beastkin import *
U = InkBuilding('b_storm', ground='stone'); U.use('base'); U.guard = .54; U.door = V((-1.27, -1.36, .10)); U.door_r = .10
U.palette(own=('#544d6e', '#322c48', '#14101f'), ownD=('#8b83a6', '#5a5275', '#241f36'), hair=('#e2b45c', '#96602c', '#3c2024'), wood=('#8a7f86', '#574c5c', '#231c2c'), stone=('#b9b2bd', '#7d7689', '#3a3447'))
# ------------------------------------------------------------------ the wings
W = {}
for s in (-1, 1):
    tip = [(-.99, -.76, .74, .36, .32), (-.90, -1.02, .54, .32, .20)] if s < 0 else [(1.02, -.80, .74, .34, .34), (1.0, -1.14, .52, .30, .20)]
    L = W[s] = Lodge([(s * .16, .10, 1.16, .72, .24), (s * .60, .18, 1.26, .54, .35), (s * 1.0, .04, 1.22, .44, .42), (s * 1.05, -.40, .98, .40, .38)] + tip, nt=13, p=1.15, hem=.05)
    out = 1 if L.side(.5).x * s > 0 else -1           # the side away from the body
    L.walls('stone', k=.80, flare=.05); L.roof(trim=None, keel=.03)
    ribs(L, out, (.46, .58, .70, .82), 'bone', .030, .06, k=.80); ribs(L, -out, (.52, .66, .80), 'bone', .030, .06, k=.80)
    for sd in (-1, 1):
        f = L.surf(sd); N = 11
        for i in range(N):
            t = mix(.06, .97, (i + .5) / N); p, n = f(t, .80); q = f(t, 1.)[0]; dn = (q - f(t, .5)[0]).normalized(); al = (L._(L.c, min(t + .05, 1)) - L._(L.c, max(t - .05, 0))).normalized(); bk = .55 if sd == out else .30
            if sd != out and .28 < t < .5 and i % 2: continue
            plume(p - n * .012, dn + al * bk, .36 if sd == out else .28, .088, n, 'own', 'ownD' if i % 2 else None, (0, 0, -.05))
        for i in range(8):
            t = mix(.10, .92, (i + .5) / 8); p, n = f(t, .36); dn = (f(t, .8)[0] - f(t, .2)[0]).normalized(); al = (L._(L.c, min(t + .05, 1)) - L._(L.c, max(t - .05, 0))).normalized(); plume(p + n * .008, dn + al * .5, .30, .105, n, 'field', 'metal' if i % 2 else None, ink=1.1, th=.16)
    Q = [tuple(L.P(1, i / 12, 0) + UP * .035) for i in range(13)]; keep(leaf(Q, [.01] + [.032] * 10 + [.022, .004], .9, UP, 0, 'metal', .8), 2)       # the arm of silver along the top
    e, m = L.P(1, 1, 0), (L._(L.c, 1) - L._(L.c, .94)).normalized(); X = m.cross(UP)
    for i, a in enumerate((-.75, -.38, 0, .38, .75) if s > 0 else (-.2, .15, .5, .85)): a *= -s if s < 0 else 1; plume(e - m * .10 + X * S(a) * .06 - UP * (.02 + .012 * abs(i - 2)), m * C(a) + X * S(a) + UP * (-.25 if s > 0 else .05), (.40, .46, .48, .46, .40)[i] * (1 if s > 0 else .84), .080, UP + m * .3, 'field' if i % 2 == 0 else 'own', 'metal' if i % 2 == 0 else None, (0, 0, -.25))
den(W[1].wallM(1 if W[1].side(.74).x < 0 else -1, .74, 0, .80, .05), .11, .25); window(W[1].wallM(-1 if W[1].side(.74).x < 0 else 1, .64, .10, .80, .05), .045, .14); window(W[-1].wallM(1 if W[-1].side(.5).x < 0 else -1, .64, .10, .80, .05), .045, .14)
for s in (-1, 1): window(frame((s * .62, .47, .16), UP, (0, 1, 0)), .05, .17); window(frame((s * .56, -.17, .16), UP, (0, -1, 0)), .05, .17)
DN = porch(frame((-.80, -1.20, 0), UP, (.12, -1, 0)), .150, .34, .30)
# ------------------------------------------------------------------ the crag and the bird
T(loft([kr((0, y, z), rx, f, b, .05, 9, .1, 2.6) for y, z, rx, f, b in ((.0, 0, .46, .44, .46), (.02, .22, .40, .38, .42), (.03, .40, .37, .35, .38), (.04, .50, .30, .28, .32))], smooth=0), 'stone', 1.4)
SPM = frame((0, -.375, .20), (0, .12, 1), (0, -1, .1)); dec(SPM, [(C(a) * .165, S(a) * .165) for a in [2 * pi * i / 10 for i in range(10)]], 'ink', .035); spiral(SPM, .135, off=.045, w=.017)
keep(T(loft([kr((0, y, z), rx, f, b, k, 10, 0, 2.1) for y, z, rx, f, b, k in ((.06, .42, .22, .22, .24, .02), (.04, .62, .31, .30, .30, .03), (.06, .86, .33, .30, .28, .04), (.08, 1.06, .28, .25, .22, .03), (.05, 1.26, .20, .20, .17, .02))], smooth=0), 'own', 1.5), 1.6)
for z, y, n, L, w, pal in ((.80, -.29, 3, .30, .095, 'own'), (.96, -.275, 4, .32, .090, 'ownD'), (1.12, -.225, 3, .32, .095, 'own')):
    for i in range(n): x = (i - (n - 1) / 2) * .145; plume((x, y + abs(x) * .45, z), (x * .3, -.16, -1), L, w, (x * 1.5, -1, .16), pal, None, (0, .10, 0), k=1.3)
for s in (-1, 1):
    limb((s * .15, -.10, .56), (s * .17, -.24, .44), [(0, .085), (1, .06)], 'hair', 7, .9, .1)
    for a in (-.45, 0, .45): d = V((S(a + s * .15), -C(a + s * .15), 0)); b = V((s * .17, -.22, .46)); keep(leaf([b, b + d * .13 + UP * .045, b + d * .22 - UP * .03, b + d * .24 - UP * .16], [.034, .036, .028, 0], .9, UP + d * .4, 0, 'hair', .8), 1.4)
for i in range(5): a = (i - 2) * .22; plume((S(a) * .16, .26, .86 - .02 * abs(i - 2)), (S(a) * .9, .42, -.80), .62, .095, (S(a) * .4, 1, .5), 'field' if i % 2 == 0 else 'own', 'metal' if i % 2 == 0 else None)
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
# ------------------------------------------------------------------ the split tree and the nest
TB = V((-1.06, 1.04, 0)); NC = TB + V((.04, -.02, 1.06))
T(loft([ring(TB + V((x, y, z)), r, r * .94, 7, phase=.2) for x, y, z, r in ((0, 0, 0, .26), (.01, 0, .10, .17), (.03, -.01, .42, .125), (.01, 0, .72, .135), (.02, 0, .90, .19))], smooth=0), 'wood', 1.4)
for a in (.3, 1.5, 2.8, 4.0, 5.2): d = polar(a); keep(leaf([TB + d * .13 + UP * .17, TB + d * .25 + UP * .06, TB + d * .37], [.055, .045, .008], .8, d + UP, 0, 'wood', .8), 1.2)
rib([(TB + V((.09, -.115, .10)), V((.4, -1, 0))), (TB + V((.02, -.14, .34)), V((0, -1, 0))), (TB + V((.08, -.125, .52)), V((0, -1, 0))), (TB + V((.0, -.15, .80)), V((0, -1, 0)))], .026, 'glow', 1.)
for a, r, h in ((2.4, .40, .62), (3.7, .42, .46), (5.0, .40, .34), (1.0, .38, .30)): d = polar(a); briar([NC + d * .08 - UP * .22, NC + d * .34 - UP * .10, NC + d * (r + .02) + UP * h * .4, NC + d * (r - .10) + UP * h], .055, ((.55, a), (.72, a + 2)), 'wood', .9, tn=.12)
T(loft([ring(NC + UP * z, r, r * .95, 9, phase=.1) for z, r in ((-.14, .15), (-.03, .29), (.07, .33), (.10, .29), (.02, .20))], smooth=0), 'leather', 1.2, back=('ink', lambda p: p.normal.z > .8))
for i in range(11): a = 2 * pi * i / 11; d, t = polar(a), polar(a + 1.5); c = NC + d * .30 + UP * (.02 + .03 * (i % 3)); (keep if i % 2 else detail)(leaf([c - t * .16 + d * .04, c + UP * .02, c + t * .17 + d * .05 + UP * .03], [.012, .021, .003], .8, d, 0, 'wood' if i % 2 else 'leather', .6))
# ------------------------------------------------------------------ the front ledges, a brood in the small nest

for x, y, r, h, sd in ((-1.36, .62, .10, .16, 11), (-1.40, -.62, .08, .13, 12), (1.40, .42, .09, .15, 13), (.60, -1.38, .08, .11, 14), (-.62, 1.38, .09, .15, 15), (-.58, -.62, .07, .11, 16), (1.42, -.95, .07, .12, 17)): rock((x, y, 0), r, h, sd)

for x, y in ((-1.42, 1.40), (-1.40, .40), (-.60, .66), (1.40, .10), (.60, -.56), (-.56, -1.38), (-1.42, -.86), (.10, .47)): grass(x, y, 4, .17)
FB = V((.66, -1.02, 0)); rock(FB, .09, .16, 21, waist=1., top=.9); bowl(FB + UP * .15, .085, .06, ink=.7, n=6)
drift(-.62, 1.02, .10, .16, .06, 0, seed=4); drift(1.36, .20, .08, .13, .05, 0, seed=5); drift(-1.38, -.25, .06, .14, .05, 0, seed=6)
U.use('worn')
for s, t, v in ((1, .62, .30), (-1, .36, .30)): L = W[s]; holes(L, ((1 if L.side(t).x * s > 0 else -1, t, v, .05, .16),))
arrow((.10, -.24, .92), (.2, -1, .2), (0, 0, .3)); arrow(W[-1].P(1, .5, .1), (-.4, -.5, .8), (0, 0, .1))
U.use('base'); tidy(U)
R_ = [o for o in F.groups['base']]; SG = []
for s in (-1, 1): L = W[s]; sd = 1 if L.side(.5).x * s > 0 else -1; t = .40; p, n = L.on(sd, t, .50, .05); SG.append({'M': frame(p, UP - n * n.z, n) @ Matrix.Diagonal((.55, .55, .55, 1)), 'on': R_})
U.kit(beacons={'at': NC + UP * .08, 'k': 1.0}, embers={'at': FB + UP * .22, 'k': 1.0}, spires={'at': (0, .10, 1.38), 'k': .62, 'r': .36}, crowns=[{'at': W[s].P(1, .40, 0) - UP * .02, 'k': .62, 'r': .16} for s in (-1, 1)],
      ridges=[{'pts': [tuple(W[s].P(1, t, 0)) for t in (.58, .72, .86)], 'k': .52} for s in (-1, 1)], horns=[{'at': DN @ V((s * .19, -.03, .20)), 's': s, 'k': .8} for s in (-1, 1)], sign=SG,
      arcs=[(NC + UP * .7, HM @ V((-.05, .2, .5))), (HM @ V((.1, .1, .5)), W[1].P(1, .42, 0) + UP * .25), (NC + UP * .55, W[-1].P(1, .45, 0) + UP * .2)])
done(U)
