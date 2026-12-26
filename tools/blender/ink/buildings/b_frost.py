"""Rimehorn Pasture, Ink Legend: the great bull of the herd lies down along the back of its meadow and is the byre. Its spine is a roof of dyed hide under snow, a curtain of wool hangs down to
the ground, the herd goes in and out by the gate in its flank; the lowered head reaches forward on the right, past the end of the byre, with gold-hooped horns that rise over everything."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_beastkin import *
from race_beastkin_ink import hoof
U = InkBuilding('b_frost', ground='leaf'); U.use('base'); U.guard = .70; U.door = V((-1.70, -.70, 0))
U.palette(own=('#ebe7f0', '#a79fba', '#4a4260'), ownD=('#4f455c', '#2b2436', '#120e18'), hide=('#9d95b0', '#645b7a', '#2a2438'), bone=('#f3e6c4', '#b89f86', '#564452'), leaf=('#a4b591', '#64806c', '#2a3c42'))
# ------------------------------------------------------------------ the back. Side +1 looks to the front
B = Lodge([(-1.82, .36, .72, .38, .40), (-1.40, .36, 1.10, .42, .54), (-.80, .35, 1.16, .44, .57), (-.15, .35, 1.18, .44, .57), (.36, .32, 1.50, .52, .58), (.78, .22, 1.36, .62, .48)], nt=18, p=1.3, hem=.07)
B.walls('ownD', k=.80, flare=.02); R = B.roof(trim='metal', keel=.03); endzig(B, .035, .025, 8, .018, 'metal'); endzig(B, .955, .025, 8, .018, 'metal')
for sd in (-1, 1): B.seams(sd, (.16, .42, .62, .80), stitch=4)
keep(leaf([tuple(B.P(1, i / 14, 0) + UP * .035) for i in range(15)], [.008] + [.034] * 13 + [.008], .9, UP, 0, 'metal', .8), 2)
for i in range(9): t = .07 + .105 * i; p = B.P(1, t, 0) + UP * .03; h = .20 * (1 - .35 * (i % 2)); keep(leaf([p, p + V((-.03, 0, h * .5)), p + V((-.12, 0, h))], [.040, .032, 0], .45, (0, 1, 0), 0, 'metal', .6), 1.5)      # gold fins down the spine
for sd, s0 in ((1, 3), (-1, 8)):
    for t0, t1, a, b, k in ((.06, .34, .38, .18, 3), (.40, .60, .28, .14, 2), (.66, .94, .42, .20, 3)): drape(B(sd), zig(k, t0, t1, a, b, s0 + k), 'snow', .020, 3)
def wool(sd, ts, L, w=.085, z=.0, pal='own', alt='hide'):
    P = [B.P(sd, t, .97) - UP * z for t in ts]; fringe([p - B.side(t) * sd * .05 for p, t in zip(P, ts)], [B.side(t) * sd for t in ts], L, w, pal, alt=alt, seed=int(L * 100) + sd, out=.12)
GT = .535       # the gate's place along the spine
wool(1, [t for t in [.03 + .040 * i for i in range(24)] if abs(t - GT) > .095], .38, .080); wool(-1, [t for t in [.03 + .040 * i for i in range(24)] if min(abs(t - .30), abs(t - .66)) > .045], .38, .080)
fringe([(-1.86, .36 + .15 * i, .52) for i in (-2, -1, 0, 1, 2)], [(-1, 0, 0)] * 5, .42, .085, 'own', alt='hide', seed=5)
for t in (.30, .66): den(B.wallM(-1, t, 0, .80, .02), .12, .30)
GP = V((*B._(B.c, GT).xy, 0)) + V((0, -.70, 0)); GM = frame(GP, UP, (0, -1, 0)); DN = porch(GM, .205, .46, .34)
finial(GP + V((0, .0, .60)), .20, .022, 0)
# ------------------------------------------------------------------ flags
for t, h, L, w in ((.22, .92, .74, .135), (.02, .78, .56, .10)):
    p = B.P(1, t, 0); q = p + V((.02, 0, h)); pole(p - UP * .1, q, .026, .018, 'wood', .8, .05); pennant(q - UP * w * 1.2, L, w, WIND, .08, .05, 11); keep(leaf([q - UP * .04, q + UP * .07, q + UP * .22], [.012, .034, 0], .5, (0, -1, 0), 0, 'metal', .6), 1.5)
# ------------------------------------------------------------------ the neck: a landslide of wool
NC = lambda k: V((mix(.78, 1.12, k), mix(.10, -.34, k), 0))       # from the hump (0) down to the nape (1)
def reach(c, d, r): return min(r, max((1.07 - c.x) / max(d.x, .01), (.07 - c.y) / max(d.y, .01))) if d.x > 0 and d.y > 0 else r      # how far the wool may go toward the corner behind the head, where no tile lies
keep(T(loft([[NC(k) + UP * z + d * reach(NC(k), d, L - .07) for q in kr((0, 0, z), rx, f, b, .03, 10, .15, 2.1) for L, d in ((q.xy.length, V((q.x, q.y, 0)).normalized()),)] for k, z, rx, f, b in ((.3, .0, .56, .34, .46), (.4, .36, .58, .36, .46), (.5, .74, .52, .34, .42), (.35, 1.10, .40, .28, .34), (.1, 1.32, .24, .16, .24))], smooth=0), 'hide', 1.4), 1.5)
for row, (z, r0, L, n, pal) in enumerate(((1.36, .30, .46, 10, 'own'), (1.10, .47, .54, 12, 'own'), (.76, .60, .58, 13, 'own'))):
    for i in range(n):
        a = 2 * pi * (i + .5 * (row % 2)) / n; d = V((S(a), -C(a), 0)); c = V((mix(.84, 1.02, row / 2), mix(.08, -.10, row / 2), z)); r = reach(c, d, r0); L_ = L * (1 + .16 * S(i * 2.3)); keep(leaf([c + d * r * .82 + UP * .04, c + d * (r * 1.16) - UP * L_ * .42, c + d * r * 1.12 - UP * L_ + WIND * .04], [.070, .108, 0], .34, d + UP * .25, 0, 'own' if (i + row) % 3 else 'hide', 1.1, 0), 1.3)
for x, y, z, L, a in ((.84, .08, 1.34, .34, 0), (.98, -.02, 1.24, .34, .2), (.90, -.12, 1.22, .32, -.5), (.96, .04, 1.22, .32, .7), (.72, -.06, 1.26, .30, -.9), (1.14, -.10, 1.08, .32, .5)): d = V((S(a) * .8, -.35, 0)); keep(tuft((x, y, z), V((.35, 0, .75)) + d, (.6, -.2, -.9), L, .085, d + UP * .8, 'own', 1., 5), 1.3)      # the crown of the hump
# ------------------------------------------------------------------ forelegs folded, hooves out of the wool
for x, y, a in ((.70, -.70, -.12), (1.62, -.62, .20)):
    T(loft([kr((x, y + dy, z), rx, f, b, .02, 8, a) for dy, z, rx, f, b in ((.22, .46, .13, .13, .15), (.10, .30, .13, .13, .15), (.02, .14, .105, .10, .12), (.0, .05, .12, .11, .12))], smooth=0), 'ownD', 1.1); bracer(((x, y + .03, .20), (0, -.35, 1)), .125, w=.032, n=8); hoof((x, y - .01, 0), .125, .13, .24, 'ink', 1., a)
    for i in range(5): q = a + (i - 2) * .55; d = V((S(q), -C(q), 0)); keep(leaf([V((x, y + .08, .32)) + d * .09, V((x, y + .06, .20)) + d * .17, V((x, y + .04, .08)) + d * .15], [.045, .058, 0], .4, d, 0, 'own', .8), 1.2)
# ------------------------------------------------------------------ the head
HM = look((1.17, -.38, .76), .10, 1.0, .0)
with carve(HM):
    hd = keep(sweep([(0, .20, .14, .22, .18, .24), (0, .04, .13, .315, .22, .30, .01), (0, -.12, .04, .300, .19, .27, .02), (0, -.26, -.10, .230, .150, .20, .03), (0, -.40, -.25, .195, .125, .165, .02), (0, -.50, -.355, .185, .105, .13, .01), (0, -.555, -.42, .13, .06, .08)], 'ownD', 1.5, 12, 2.0, 0), 2.2)
    paint(hd, lambda c, n: 'hide' if -.24 * c.y - .255 * c.z > .168 else None)
    # the gold on its brow: a long plate with a prow
    lay(hd, [(0, .10, .34), (0, -.06, .27), (0, -.22, .08), (0, -.40, -.13)], [.105, .120, .060, .002], 'metal', off=.022, n=12); lay(hd, [(0, .06, .33), (0, -.06, .26), (0, -.20, .10), (0, -.30, -.02)], [.004, .045, .020, .001], 'field', off=.034, n=10)
    for s in (-1, 1):
        bigeye(s, (s * .235, -.170, .060), (s * .84, -.50, .30), .095, .058, .36, 'own', bw=.034, up=(0, .75, 1))
        leaf([(s * .055, -.590, -.350), (s * .105, -.575, -.330), (s * .135, -.530, -.300)], [.006, .030, .004], .4, (s * .3, -1, .4), 5, 'ink', 0); leaf([(s * .02, -.592, -.475), (s * .11, -.545, -.490), (s * .19, -.40, -.400)], [.008, .014, .001], .5, (s, -.6, -.2), 5, 'ink', 0)
        e = V((s * .30, .06, .16)); keep(leaf([e, e + V((s * .17, .04, -.03)), e + V((s * .33, .02, -.17))], [.040, .080, 0], .35, (s * .1, -1, .5), 5, 'ownD', 1., 30), 1.8); leaf([e + V((s * .05, -.03, 0)), e + V((s * .16, .0, -.035)), e + V((s * .27, -.0, -.12))], [.018, .040, 0], .2, (s * .1, -1, .5), 5, 'hide', 0)
        # the horns: out, down a little, forward and up
        P = [V((s * x, y, z)) for x, y, z in ((.18, .04, .28), (.44, .03, .27), (.70, -.03, .34), (.88, -.11, .58), (.91, -.17, .92), (.80, -.17, 1.24), (.60, -.12, 1.50))]; k = 15; Q = spline(P, k); Wd = [.150, .150, .146, .140, .134, .127, .119, .110, .100, .089, .077, .064, .049, .030, .002]
        h_ = keep(T(tube(Q, Wd, 8, k, smooth=0), 'bone', 1.5), 2.6)
        for i, w in ((2, .040), (4, .026), (9, .030)): bracer((Q[i], Q[i + 1] - Q[i - 1]), Wd[i] * .98, w=w, th=.022, n=8)
        for j in range(3): i = 5 + j; d = (Q[i + 1] - Q[i - 1]).normalized(); u = V((0, -1, 0)); u = (u - d * u.dot(d)).normalized(); v = d.cross(u); leaf([Q[i] + (v * C(b) + u * S(b)) * Wd[i] * 1.02 for b in (.5, 1.2, 1.9, 2.6)], [.002, .009, .009, .001], .5, u, 0, 'ink', 0)
    for x, y, z, L in ((0, .10, .36, .30), (-.10, .10, .35, .28), (.10, .10, .35, .28), (-.19, .10, .32, .26), (.19, .10, .32, .26)): keep(leaf([(x, y, z), (x * 1.25, y - L * .62, z + .02), (x * 1.5, y - L * 1.0, z - L * .52)], [.050, .060, 0], .4, (x, -.4, 1), 0, 'own', .9, 30), 1.4)
    for x, z, L in ((0, -.42, .30), (-.12, -.33, .32), (.12, -.33, .32), (-.21, -.20, .34), (.21, -.20, .34)): keep(leaf([(x, -.36 + abs(x) * .8, z + .02), (x * 1.1, -.36 + abs(x) * .8, z - L * .45), (x * .9, -.30 + abs(x) * .8, max(z - L, -.74))], [.055, .066, 0], .4, (x * 2, -1, 0), 0, 'own', .9), 1.3)
    c = V((0, -.605, -.505)); T(loft([[c + (XX * C(a) + V((0, -.25, 1)) * S(a)) * r + V((0, o, 0)) for r, o in ((.085, 0), (.105, -.022), (.128, 0), (.105, .022))] for a in [2 * pi * i / 12 for i in range(12)]], smooth=0, closed=True), 'metal', .9)
# ------------------------------------------------------------------ the meadow: a drinking stone where the element stands, a fence of horn, a clan stone
WS = V((-.98, -.56, 0)); T(loft([ring(WS + UP * z, r, r * .92, 9, phase=.2) for z, r in ((0, .34), (.10, .30), (.16, .24), (.24, .25))], smooth=0), 'stone', 1.3); bowl(WS + UP * .20, .27, .17, n=9)
for a in (.55, 1.65, 2.75, 3.85, 5.0, 6.1): d = polar(a); keep(leaf([WS + d * .255 + UP * .26, WS + d * .36 + UP * .40, WS + d * .30 + UP * .60], [.040, .036, 0], .7, d, 5, 'metal', .7), 1.5)
FP = [(-.42, -.92), (-.14, -.94), (.14, -.92), (.40, -.94)]
for i, (x, y) in enumerate(FP): keep(leaf([(x, y, -.01), (x + .015, y - .02, .18), (x - .02, y + .01, .36 + .05 * (i % 2))], [.038, .040, 0], .9, (0, -1, 0), 5, 'bone', .8), 1.5)
for (x0, y0), (x1, y1) in zip(FP, FP[1:]):
    for z in (.12, .23): beam((x0 - .05, y0, z), (x1 + .05, y1, z + .015), .017, 'wood', .6)
CS = V((.36, -.56, 0)); rock(CS, .13, .52, 41, lean=(-.06, .04), ry=.09, top=.62); SM = frame(CS + V((-.016, -.094, .29)), (0, .10, 1), (0, -1, .08)); spiral(SM, .075, off=.012, w=.012); detail(drape(lambda u, w: (CS + V((mix(-.09, .05, u), mix(-.06, .10, w), .545)), UP), [(0, 0, .8), (.5, 0, 1), (1, 0, .8)], 'snow', .01, 2))
for x, y, r, h, sd in ((-1.88, .88, .09, .16, 11), (1.86, -.14, .12, .20, 12), (.90, .90, .08, .12, 13), (-1.34, -.90, .07, .09, 14)): rock((x, y, 0), r, h, sd)
for x, y in ((-1.90, -.30), (-1.36, -.34), (-.66, -.90), (.58, -.92), (1.62, -.08), (.92, .72), (1.92, -.36), (-.60, -.32), (-1.10, -.93)): grass(x, y, 5, .17)
for i, a in enumerate(((-1.45, -.36, .20, .08, .06, 0), (-.72, -.74, .10, .06, .04, 0), (.44, -.84, .12, .07, .05, .2), (1.86, -.40, .09, .14, .07, 0), (.62, .90, .22, .07, .08, 0), (-1.90, .10, .06, .16, .06, 0), (.04, -.72, .10, .05, .03, 0))): drift(*a, seed=i + 3)
# ------------------------------------------------------------------ worn, whole
U.use('worn'); holes(B, ((1, .30, .62, .05, .17), (-1, .48, .55, .05, .17), (1, .73, .62, .04, .15))); p, n = B.on(1, .12, .5); arrow(p, n, (-.1, -.3, .5)); p, n = B.on(1, .66, .72); arrow(p, n, (.2, -.3, .4))
with carve(HM): lay(hd, [(.10, -.02, .30), (.17, -.12, .20), (.12, -.20, .10), (.17, -.30, -.04)], [.004, .018, .016, .001], 'ink', off=.018)
U.use('base'); SG = []
for sd, t in ((1, .30), (-1, .56)): p, n = B.on(sd, t, .55, .03); SG.append({'M': frame(p, UP - n * n.z, n) @ Matrix.Diagonal((.85, .85, .85, 1)), 'on': [R]})
tidy(U)
U.kit(beacons={'at': WS + UP * .36, 'k': 1.08}, spires={'at': B.P(1, .80, 0) - UP * .04, 'k': .78, 'r': .34}, crowns=[{'at': B.P(1, .10, 0) - UP * .04, 'k': .8, 'r': .24}] + [{'at': HM @ V((s * .86, -.16, 1.02)), 'k': .46, 'r': .13} for s in (-1, 1)],
      ridges=[{'pts': [tuple(B.P(1, t, 0)) for t in (.26, .38, .50, .62)], 'k': .72, 'yaw': 1.57}], horns=[{'at': DN @ V((s * .25, -.03, .30)), 's': s, 'k': 1.} for s in (-1, 1)], sign=SG,
      arcs=[(HM @ V((-.6, -.12, 1.5)), HM @ V((.6, -.12, 1.5))), (B.P(1, .8, 0) + UP * .9, HM @ V((-.8, -.17, 1.2))), (B.P(1, .8, 0) + UP * .8, B.P(1, .2, 0) + UP * .6), (WS + UP * .9, B.P(1, .3, 0) + UP * .4)])
done(U)
