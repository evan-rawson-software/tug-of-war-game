"""Burrowback Sett, Ink Legend: a badger that lifts the hill on its shoulders. The striped face and two sets of claws come out from under slabs of broken ground; behind them its broad back
is the roof, a dyed hide pegged over ribs of bone, with a ring of stones on top where the element stands."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_beastkin import *
U = InkBuilding('b_earth', ground='dirt'); U.use('base'); U.guard = .62
U.palette(hide=('#978a82', '#5d5054', '#2a222b'), own=('#f6eedb', '#b8a9b0', '#4b3d4c'), ownD=('#453b49', '#282029', '#100c13'), stone=('#bdb3ae', '#7c7079', '#372f3d'), dirt=('#8a6042', '#56362e', '#271820'), leaf=('#8fb04a', '#4f7a3a', '#20382a'))
# ------------------------------------------------------------------ the back
B = Lodge([(.02, -.30, .86, .50, .62), (.01, -.05, 1.00, .42, .74), (0, .25, 1.04, .36, .80), (0, .55, .94, .32, .76), (0, .84, .66, .28, .58)], nt=12, p=1.9, hem=.08)
B.walls('dirt', k=.88, flare=.10); R = B.roof(); B.seams(1, (.24, .50, .76), v0=.30, stitch=3); B.seams(-1, (.24, .50, .76), v0=.30, stitch=3)
endzig(B, .05)
for sd in (-1, 1): ribs(B, sd, (.28, .40, .68, .80, .92), 'bone', .032, .08, k=.88); den(B.wallM(sd, .54, 0, .88, .10), .135, .28)
for x in (-.24, .24): leaf([(x * 1.2, .98, 0), (x * 1.15, 1.0, .18), (x * .9, .93, .40)], [.034, .038, .015], .9, (0, 1, .2), 5, 'bone', .8)
den(frame((0, .925, 0), UP, (0, 1, 0)), .12, .27)
RC = B.P(1, .56, 0) + UP * -.02; T(loft([ring(RC + UP * z, r, r, 9, phase=.2) for z, r in ((-.10, .40), (.03, .37), (.075, .31), (.06, .235), (.035, .20))], smooth=0), 'stone', 1.2, back=('ink', lambda p: len(p.vertices) == 9 and p.normal.z > .8))
for i, a in enumerate((.5, 1.7, 2.9, 4.1, 5.4)): d = polar(a); rock(RC + d * .335 - UP * .06, .070, .22 + .05 * (i % 3), 30 + i, lean=(d.x * .12, d.y * .12), ry=.05)
for sd, s0 in ((1, 3), (-1, 8)): drape(B(sd), zig(4, .30, .93, .62, .40, s0), 'snow', .020, 3)
# ------------------------------------------------------------------ broken ground round the neck
def crust(b, n, w, L, out, seed, t=.075, tw=0.):
    """A plate of the hill's own skin, torn up and stood on edge: earth in front, turf on its back and hanging over the top."""
    rg = random.Random(seed); n = V(n).normalized(); M = frame(b, (UP * out[1] + V((n.x, n.y, 0)).normalized() * -out[0]), n) @ Matrix.Rotation(tw, 4, 'Y'); j = lambda k: k * rg.uniform(.86, 1.12)
    P = [(-w * .72, -.10), (w * .72, -.10), (w * 1.0, j(L * .42)), (w * .62, j(L * .80)), (w * .10, L), (-w * .45, j(L * .72)), (-w * 1.0, j(L * .50))]; rs = [[M @ V((x * k, y, z * (k if z > 0 else 1))) for x, z in P] for y, k in ((-t * .5, .90), (t * .15, 1.), (t * .62, 1.03), (t, .92))]
    o = keep(T(loft(rs, (True, True), 0), 'dirt', 1.3), 2.2); paint(o, lambda c, nn: 'leaf' if (M.inverted() @ c).y > t * .16 else None)
    for x0, z0, x1, z1 in ((-w * .55, L * .30, w * .1, L * .26), (-w * .1, L * .55, w * .55, L * .48)): rib([(M @ V((x0, -t * .5 - .006, z0)), n), (M @ V(((x0 + x1) / 2, -t * .5 - .006, z0 + .03)), n), (M @ V((x1, -t * .5 - .006, z1)), n)], .008, 'ink')
    q = M @ V((w * .10, t * .5, L * .93)); [detail(leaf([q + XX * d, q + XX * d * 1.5 + UP * h * .55, q + XX * d * 2.4 + UP * h + WIND * .06], [.018, .017, 0], .4, (0, -1, 0), 0, 'leaf', .5)) for d, h in ((-.05, .10), (.0, .16), (.045, .11))]
for x, y, z, n, w, L, out, sd, tw in ((-.60, -.22, .34, (-.55, -1, .3), .21, .40, (.34, 1), 3, -.30), (-.31, -.13, .62, (-.25, -1, .3), .22, .42, (.40, 1), 5, -.16), (.11, -.08, .72, (.0, -1, .3), .24, .36, (.50, 1), 8, .05), (.50, -.14, .60, (.3, -1, .3), .21, .40, (.40, 1), 11, .18), (.76, -.20, .30, (.6, -1, .3), .18, .36, (.30, 1), 14, .32)): crust((x, y, z), n, w, L, out, sd, tw=tw)
# ------------------------------------------------------------------ the arms and the spades on them
for s, x, y, yaw in ((-1, -.37, -.52, -.06), (1, .63, -.46, .12)):
    T(loft([kr(c, rx, f, b, .02, 8, 0, 2.3) for c, rx, f, b in (((mix(x, .1, .3), -.10, .54), .13, .14, .16), ((mix(x, .1, .06), -.24, .46), .20, .20, .20), ((x, y + .10, .26), .175, .17, .18), ((x, y + .02, .12), .16, .15, .16), ((x, y, .0), .17, .15, .16))], smooth=0), 'ownD', 1.3)
    bracer(((x, y + .085, .215), (0, -.35, 1)), .185, w=.035, n=8); bigpaw((x, y, 0), yaw, .175, .17, .27, 'ownD', 4, None)
    for i in range(4):
        t = (i - 1.5) / 1.5; a = yaw + t * .20; d = V((S(a), -C(a), 0)); q = V((x + t * .128 * C(yaw), y - .13 + .02 * abs(t) + t * .128 * S(yaw), .125)); L = (.31, .36, .36, .31)[i]
        keep(leaf([q, q + d * L * .42 + UP * .045, q + d * L * .80 + UP * .0, q + d * L - UP * .115], [.036, .044, .034, 0], .95, (0, .15, 1), 7, 'bone', .9, 30), 1.6)
# ------------------------------------------------------------------ the face
HM = look((.13, -.36, .52), .04, 1.0, .10)
with carve(HM):
    SEC = [(0, .18, .0, .26, .20, .22), (0, .04, .03, .36, .24, .27, .01), (0, -.12, .01, .335, .22, .25, .015), (0, -.27, -.06, .235, .165, .185, .02), (0, -.41, -.125, .145, .115, .125, .02), (0, -.52, -.165, .095, .075, .080, .01)]
    hd = keep(sweep(SEC, 'own', 1.5, 14, 2.1, 0), 2.2); SP = [spline([q[i] for q in SEC], 41) for i in (3, 2, 4)]; ang = lambda c: (lambda i: math.atan2(abs(c.x) / SP[0][i], (c.z - SP[1][i]) / SP[2][i]))(int(clamp((c.y - .18) / -.70) * 40))
    paint(hd, lambda c, n: 'ownD' if .42 < ang(c) < 1.40 else None)
    T(ball(.072, (0, -.535, -.140), (1.15, .75, .80), 8, 5, 0), 'ink', .7)
    for s in (-1, 1):
        bigeye(s, (s * .215, -.255, .055), (s * .60, -.62, .52), .100, .060, .34, 'own', bw=.026)
        leaf([(s * .24, -.20, -.215), (s * .165, -.38, -.245), (s * .06, -.53, -.235)], [.001, .018, .008], .5, (s, -.4, -.3), 6, 'ink', 0)
        e = V((s * .285, .04, .165)); d = V((s * .75, .1, 1)).normalized(); n = V((s * .3, -1, .35)); keep(leaf([e - d * .04, e + d * .085, e + d * .185], [.085, .105, .02], .42, n, 6, 'ownD', 1.1, 20), 2); leaf([e + n * .046, e + d * .08 + n * .050, e + d * .145 + n * .036], [.044, .060, .008], .25, n, 5, 'own', 0)
        for i, (z, L, w, pal) in enumerate(((.02, .30, .10, 'ownD'), (-.11, .34, .11, 'own'), (-.22, .28, .09, 'own'))): keep(tuft((s * .29, -.03 + .02 * i, z), (s * .62, .55, -.18 - .28 * i), (0, .4, .1), L, w, (s * .8, -.6, .1), pal, 1.), 1.4)
        keep(leaf([(s * .085, -.455, -.245), (s * .100, -.485, -.165), (s * .092, -.490, -.090)][::1], [.028, .024, 0], .9, (0, -1, 0), 0, 'bone', .6), 1.5)
    jw = sweep([(0, -.08, -.20, .21, .06, .10), (0, -.27, -.225, .155, .03, .08), (0, -.42, -.250, .095, .02, .055), (0, -.49, -.262, .05, .01, .03)], 'own', 1., 9, 2., 0); paint(jw, lambda c, n: 'ink' if n.z > .5 else None)
# ------------------------------------------------------------------ the yard: what it has thrown out
for x, y, r, h, sd in ((.93, -.10, .09, .13, 11), (.91, .10, .07, .09, 12), (-.92, -.18, .09, .14, 13), (-.88, .93, .10, .15, 14), (.86, .90, .12, .17, 15), (.28, -.90, .07, .08, 16)): rock((x, y, 0), r, h, sd, 'stone' if sd % 2 else 'dirt')
for x, y in ((-.92, -.42), (.93, -.42), (-.55, .93), (.45, .95), (.14, -.93), (-.94, .55)): grass(x, y, 5, .19)
FB = V((.92, -.62, 0)); rock((-.10, -.90, 0), .09, .10, 21, waist=1., top=.9); bowl((-.10, -.90, .09), .085, .06, ink=.7, n=6)
drift(-.16, .95, .14, .05, .06, 0, seed=4); drift(-.92, .22, .06, .14, .06, 0, seed=5); drift(.93, .46, .06, .14, .06, 0, seed=6)
U.use('worn'); holes(B, ((1, .30, .62, .07, .16), (-1, .70, .62, .07, .16))); p, n = B.on(1, .62, .80); arrow(p, n, (.2, -.2, .5)); arrow((-.40, -.44, .44), (-.5, -1, .2), (0, 0, .5))
with carve(HM): lay(hd, [(.03, .02, .26), (.07, -.10, .23), (.02, -.17, .18), (.06, -.27, .10)], [.004, .018, .016, .001], 'ink', off=.016)
U.use('base'); SG = []
for s in (-1, 1): p, n = B.on(s, .50, .80, .03); SG.append({'M': frame(p, UP - n * n.z, n) @ Matrix.Diagonal((.62, .62, .62, 1)), 'on': [R]})
tidy(U)
U.kit(beacons={'at': RC + UP * .07, 'k': 1.0}, embers={'at': (-.10, -.90, .15), 'k': .9}, spires={'at': RC + UP * -.02, 'k': .58, 'r': .52}, crowns=[{'at': HM @ V((0, .06, .14)), 'k': .60, 'r': .30}],
      ridges=[{'pts': [tuple(B.P(s, t, .62)) for t in (.34, .66)], 'k': .55} for s in (-1, 1)], horns=[{'at': (.13 + s * .52, -.44, .50), 's': s, 'k': .85} for s in (-1, 1)], sign=SG,
      arcs=[(RC + UP * .6, HM @ V((-.3, .1, .4))), (RC + UP * .6, HM @ V((.35, .1, .4)))])
done(U)
