"""Frostbreaker Hall, Ink Legend: a giant's warhammer struck into the ground, and the hall built where it fell. Its iron head, flat face one way and ice pick the other, is the roof of the back row;
its haft runs out as the ridge beam of the long gallery, down to the pommel over the door."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_dwarves import *
U = InkBuilding('d_frost'); whole(U); U.use('base'); U.door = V((-.34, -1.34, 0)); U.door_r = .14
# ------------------------------------------------------------------ the stone hall under the head
m = Mass((-1.18, 1.22, .66, 1.36), [(0, .13), (.14, .07), (.52, .0)], .12); m.skin()
m.joints('S', [(.22, -1.05, -.62), (.35, -.85, -.45), (.24, .55, 1.05), (.38, .75, 1.15)], 2); m.joints('N', [(.22, -.9, -.3), (.36, -.2, .4), (.24, .5, 1.05)], 3); m.joints('W', [(.30, .8, 1.2)], 4); m.joints('E', [(.26, .8, 1.2)], 4)
for f, u in (('S', -.98), ('S', 1.0), ('N', -.75), ('N', .0), ('N', .75), ('E', 1.0)): dwin(m.M(f, u, .13), .075, .19, 'iron')
for x in (-.79, .80): quoin((x, .675, 0), (0, -1, 0), .50, .06)
for x in (-1.12, -.38, .38, 1.12): quoin((x, 1.345, 0), (0, 1, 0), .52, .06)
# ------------------------------------------------------------------ the head of the hammer
HM = Matrix.Translation((0, 1.0, .90)) @ Euler((.0, -.075, 0)).to_matrix().to_4x4()
def head():
    L = lambda rs, pal, ink=1.4: T(loft(rs, (True, True), 0), pal, ink); O = octa
    L([O(-.34, .40, .43), O(-.28, .46, .49), O(.28, .46, .49), O(.34, .40, .43)], 'iron', 1.4)                      # the eye
    L([O(-.32, .36, .37), O(-.60, .33, .34), O(-.86, .37, .38)], 'field', 1.4); L([O(.32, .36, .37), O(.60, .33, .34), O(.84, .35, .36)], 'field', 1.4)       # enamelled cheeks
    for s in (-1, 1):
        for x, r in ((.39, .385), (.80, .40)): L([O(s * (x - .045), r - .03, r - .02), O(s * (x - .035), r + .028, r + .035), O(s * (x + .035), r + .028, r + .035), O(s * (x + .045), r - .03, r - .02)], 'metal', .9)
    L([O(-.84, .40, .41), O(-.92, .47, .49), O(-1.34, .50, .53), O(-1.44, .45, .47)], 'iron', 1.6)                    # the flat face
    L([O(-1.42, .36, .38), O(-1.475, .33, .35)], 'steel', .9)
    P = [(.84, .37, .38, .0), (.92, .42, .43, .0), (1.08, .35, .37, -.03), (1.28, .22, .25, -.14), (1.44, .11, .14, -.32), (1.53, .004, .006, -.53)]
    keep(L([O(x, ry, rz, z) for x, ry, rz, z in P], 'iron', 1.6), 1.6)                                                # the pick
    leaf([(.93, 0, .45), (1.10, 0, .365), (1.30, 0, .12), (1.46, 0, -.16), (1.535, 0, -.51)], [.05, .05, .045, .035, 0], .7, (.6, 0, 1), 7, 'steel', .8)
    for x, k in ((-1.13, 0),): rune(frame((x, -.489, -.17), UP, (0, -1, 0)), k, .34, .024)
    rune(frame((-1.13, .489, -.17), UP, (0, 1, 0)), 4, .34, .024); rune(frame((-1.482, 0, -.16), UP, (-1, 0, 0)), 6, .32, .022)
    for s in (-1, 1):       # the eye's collar, and lines and bolts on the cheeks
        for y in (-1, 1): bolts(frame((s * .60, y * .335, -.02), UP, (0, y, 0)), [(0, .0)], .03)
        rib([(V((s * .60, -.12, .348)), UP), (V((s * .61, .02, .348)), UP), (V((s * .60, .14, .348)), UP)], .008, 'ink')
    T(loft([ring((0, 0, z), r, None, 8, phase=pi / 8) for z, r in ((.44, .30), (.52, .33), (.60, .30), (.60, .22), (.50, .18))], (False, True), 0), 'metal', 1.1, back=('ink', lambda p: len(p.vertices) == 8 and p.normal.z > .5))
    for a in range(4): b = pi / 4 + a * pi / 2; d = V((C(b), S(b), 0)); leaf([d * .33 + UP * .47, d * .37 + UP * .60, d * .30 + UP * .76], [.05, .045, 0], .6, d, 0, 'iron', .8)
    # what has fallen on it
    def sf(r, z, x0, x1):
        k = r * .537; a, b, c = V((0, r - k, z)), V((0, k - r, z)), V((0, -r - .004, z - k)); w0 = .62
        def f(u, w): q = a.lerp(b, w / w0) if w < w0 else b.lerp(c, (w - w0) / (1 - w0)); return q + V((mix(x0, x1, u), 0, 0)), (UP if w < w0 - .05 else V((0, -.7, .9)).normalized() if w < w0 + .05 else V((0, -1, 1)).normalized())
        return f
    drape(sf(.50, .53, -1.35, -.93), [(u, 0, w) for u, _, w in zig(2, .0, 1., .98, .74, 1)], 'snow', .022, 8)
group(HM, head)
rubble([(-1.38, .62, .11), (-1.30, .52, .07), (-1.36, 1.36, .10), (-.98, .555, .07), (1.32, .60, .08)], 5)
# ------------------------------------------------------------------ the gallery and the haft
gx = .06; g = Mass((gx - .27, gx + .27, -1.00, .70), [(0, .09), (.12, .045), (.40, .0)], .07); g.skin()
for f, us in (('W', (-.62, -.12, .34)), ('E', (-.62, -.12, .34))):
    for u in us: dwin(g.M(f, u, .12), .065, .17, 'iron')
    g.joints(f, [(.20, -.42, -.30), (.30, .08, .2), (.22, -.95, -.80)], 6)
    for u in (-.88, -.37, .12): quoin(g.p(f, u, .0) - DIR[f] * .05, DIR[f], .42, .05)
h = Helm(gx, -1.06, .62, .40, .84, .345, 'y', (.12, 0), (.04, .06), .0, wide=(1.10, .96)); h.lames([0, .26, .50, .75, 1.], [-1] * 4)
for sd in (-1, 1): h.lines(sd, [(.13, .5), (.38, .62), (.62, .48), (.86, .58)]); [h.snow(sd, 11 + sd + k, 2, .30, .66, t, t + .20, .14) for k, t in enumerate((.28, .775) if sd < 0 else (.03, .53))]
icicles(h.P(-1, .03, 1) - UP * .03, h.P(-1, .95, 1) - UP * .03, 11, .13, 3, nrm=(-1, 0, 0)); icicles(h.P(1, .03, 1) - UP * .03, h.P(1, .95, 1) - UP * .03, 11, .13, 4, nrm=(1, 0, 0))
A, B = V((0, .62, .98)), V((gx + .02, -1.24, .905)); hp = lambda t: A.lerp(B, t)
T(tube([hp(t) for t in (0, .5, 1)], [.110, .088, .095], 7, None, smooth=0), 'wood', 1.4)
for t in (.10, .42, .74): M = frame(hp(t), B - A, UP); T(loft([[M @ V((r * C(2 * pi * i / 7), r * S(2 * pi * i / 7), z)) for i in range(7)] for z, r in ((-.05, .09), (-.045, .128), (.045, .128), (.05, .09))], (True, True), 0), 'metal', .9)
for i in range(4): t = .80 + .045 * i; M = frame(hp(t), B - A + V((.0, 0, .35)), UP); T(loft([[M @ V((r * C(2 * pi * k / 7), r * S(2 * pi * k / 7), z)) for k in range(7)] for z, r in ((-.035, .10), (-.018, .125), (.018, .125), (.035, .10))], (False, False), 0), 'leather', .8)
M = frame(B, B - A, UP); T(loft([[M @ V((r * C(2 * pi * i / 6), r * S(2 * pi * i / 6), z)) for i in range(6)] for z, r in ((-.03, .11), (.0, .165), (.08, .175), (.13, .12), (.26, .002))], (True, True), 0), 'iron', 1.3)
# the front: gable, door, the lamp under the pommel
f0 = g.r[2] - .0; ddoor(g.M('S', gx, .0), .125, .34, 'iron'); 
FM = frame((gx, -1.005, .40), UP, (0, -1, 0)); dec(FM, [(-.25, 0), (.25, 0), (.18, .14), (.05, .38), (-.05, .38), (-.18, .14)], 'stone', -.01)
for s in (-1, 1): leaf([(gx + s * .30, -1.06, .30), (gx + s * .335, -1.12, .52), (gx + s * .20, -1.17, .80), (gx + s * .08, -1.18, .98)], [.04, .055, .045, 0], .6, (s * .3, -1, .1), 6, 'iron', 1.)
icicles((gx - .24, -1.13, .56), (gx + .24, -1.13, .56), 5, .16, 8, .034)
wbanner(frame((-.60, .53, .62), (0, -.1, 1), (0, -1, 0)), .13, .44, .06, .05); wbanner(frame((.60, .53, .62), (0, -.1, 1), (0, -1, 0)), .13, .40, .06, .05)
wbanner(frame((-.40, 1.42, .66), UP, (0, 1, 0)), .13, .44, .05, .02); wbanner(frame((.40, 1.42, .66), UP, (0, 1, 0)), .13, .44, .05, .02)
drift(-.36, .45, .12, .10, .10, 0, seed=4); drift(.42, -.20, .09, .18, .08, 0, seed=5); drift(.34, -1.18, .13, .09, .07, .3, seed=6); drift(-.40, -.55, .07, .16, .07, 0, seed=7)
flagpole((.0, 1.40, 1.05), .82, .62, .10, (.8, .05, 0), .017)
# ------------------------------------------------------------------ finish
U.use('worn'); mcrack(m, 'S', [(-1.12, .46), (-.98, .36), (-1.06, .24), (-.94, .12)]); mcrack(g, 'W', [(-.80, .36), (-.72, .24), (-.82, .12)]); boards(m.M('S', 1.0, .13), .08, .19); boards(g.M('E', -.62, .12), .07, .17)
arrow((.55, .62, 1.02), (0, -1, .6), (.1, 0, .4)); arrow((-.12, -.3, .66), (-1, 0, .6), (0, -.2, .3)); arrow((-.2, .55, 1.0), (0, -1, .2), (.1, 0, .4))
U.use('base')
eye = HM @ V((0, 0, .60)); nk = lambda s: frame(HM @ V((s * .60, -.262, .275)), UP + V((0, .9, 0)), (0, -1, .95))
U.kit(beacons={'at': eye, 'k': .92}, embers=[{'at': (gx + .0, -1.17, .0), 'k': .01}] if 0 else None, spires={'at': eye + V((0, .10, -.30)), 'r': .44, 'k': .78}, crowns=[{'at': HM @ V((-1.12, 0, .30)), 'r': .40, 'k': .85}],
      ridges=[{'line': ((.42, 1.0, 1.30), (1.12, 1.0, 1.30), 2), 'k': .6}, {'line': ((gx, .30, 1.06), (gx, -1.05, 1.0), 3), 'k': .5}], horns=[{'at': (gx + s * .33, -1.08, .50), 's': s, 'k': .8} for s in (-1, 1)],
      arcs=[(eye + UP * .4, HM @ V((-1.2, 0, .75))), (eye + UP * .4, V((gx, -1.2, 1.35)))], sign={'M': nk(-1) @ Matrix.Diagonal((.95, .95, .95, 1))}, no_feet=[(gx, -1.5), (-.4, -1.4)])
U.finish()
