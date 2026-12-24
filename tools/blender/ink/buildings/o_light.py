"""Ironhide Stockade, Ink Legend: a fort in an ironhide's armour. Four tiles of sharpened logs carry one giant spiked pauldron, tier over tier of painted plates bristling
with steel; the gate is the wearer's visor, two tusks beside it. On the fifth tile a small turret holds the beacon in a ring of spikes."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_orcs import *
U = begin('o_light'); U.door = V((.72, -.78, 0)); U.guard = .72; U.door_r = .13
CX, CY = -.50, .0
# ------------------------------------------------------------------ the wall of trunks, black inside, iron nailed on
T(loft([[V((CX + .80 * squarish(a) * C(a), CY + .80 * squarish(a) * S(a), z)) for a in [2 * pi * i / 16 for i in range(16)]] for z in (0, .85)], (False, True), 0), 'ink', 0)
logring(CX, CY, .885, .62, 32, .088, skip=lambda a: abs(a - 1.5 * pi) < .30, ph=.05)
def wallf(a, z, r=.955): d = V((C(a), S(a), 0)); q = squarish(a) * r; e = V((C(a + .05), S(a + .05), 0)) * squarish(a + .05) * r - V((C(a - .05), S(a - .05), 0)) * squarish(a - .05) * r; return frame(V((CX, CY, z)) + d * q, UP - d * .0, V((e.y, -e.x, 0)))
for a, w, z, h in ((-2.42, .20, .10, .40), (-.80, .20, .12, .38), (pi - .25, .24, .10, .42), (.32, .24, .12, .40), (1.15, .20, .10, .42), (2.05, .22, .14, .36)): ironplate(wallf(a, z), [(-w, 0), (w * .92, .02), (w, h), (.02, h + .05), (-w * .95, h - .02)], 'iron', .030, 1., [(-w * .74, .05), (w * .72, .06), (w * .74, h - .06), (-w * .74, h - .07)])
den(wallf(1.60, 0, .97), .15, .40, r=.034); 
# ------------------------------------------------------------------ the pauldron: iron below, the clan's colour above, spikes all round
T(loft([[V((CX + r * squarish(a) * C(a), CY + r * squarish(a) * S(a), z)) for a in [2 * pi * i / 12 for i in range(12)]] for r, z in ((.88, .50), (.70, .76), (.40, 1.18), (.06, 1.62))], (True, True), 0), 'ink', 0)
TC = Tier(CX, CY, .82, .72, .53, .925, 8, 'iron', 'metal', spike=.22, sr=.042, point=.05, seed=3, skip=(0,), up=.30, bulge=.03, w=.022)
TB = Tier(CX, CY, 1.24, .42, .84, .82, 8, 'field', 'metal', spike=.30, sr=.046, point=.07, seed=5, skip=(), up=.75, p=3.0, bulge=.05, w=.024)
TA = Tier(CX, CY, 1.70, .05, 1.30, .54, 6, 'field', 'metal', spike=.30, sr=.044, point=.08, seed=8, p=2.4, up=1.0, at=.62, bulge=.06, w=.024)
thorn((CX, CY, 1.64), (0, .02, 1), .48, .075, 'steel', 1., 4, 'metal')
for i, u, v0, v1 in ((1, .3, .2, .6), (7, .7, .25, .7), (2, .3, .2, .6), (3, .7, .2, .7), (5, .3, .2, .6), (6, .6, .1, .5)):
    f = TB.fn[i]; detail(rib([(f(u, mix(v0, v1, t)) + TB.nrm(i, u, mix(v0, v1, t)) * .016, TB.nrm(i, u, .5)) for t in (0, .5, 1)], .009, 'ink'))
for i in (2, 6): f = TB.fn[i]; [brush([(f(u + .03 * S(pi * j / 8), mix(.28, .86, j / 8)) + TB.nrm(i, u, .6) * .024, TB.nrm(i, u, .6)) for j in range(9)], .024) for u in (.20, .32, .70)]
# ------------------------------------------------------------------ the gate: the visor, the tusks, the portcullis
GM = frame((CX, -.945, 0), (0, .06, 1), (0, -1, 0)); g = lambda x, z, y=0.: GM @ V((x, y, z))
dec(GM, [(-.27, 0), (.27, 0), (.30, .34), (.20, .56), (-.20, .56), (-.30, .34)], 'ink', .02)
for x in (-.17, -.057, .057, .17): T(tube([g(x, .62, -.035), g(x, .16, -.035)], [.017, .017], 4, 2, smooth=0), 'metal', .5); keep(leaf([g(x, .20, -.035), g(x, .13, -.035), g(x, .04, -.035)], [.018, .034, 0], .6, (0, -1, 0), 0, 'metal', .6), 2)
for z in (.30, .44): T(tube([g(-.27, z, -.045), g(.27, z, -.045)], [.013, .013], 4, 2, smooth=0), 'metal', .4)
def vz(x, lo): return (.60 if lo else .96) + (.05 if lo else -.16) * abs(x) / .44 - (0 if lo else .0)
VX = (-.46, -.30, -.10, 0, .10, .30, .46); vd = lambda x: -.15 + .30 * abs(x) ** 1.4 * 1.0
keep(T(loft([[g(x, .49 + .18 * abs(x), vd(x) + .05), g(x, .52 + .18 * abs(x), vd(x) - .03), g(x, .74 + .02 * abs(x), vd(x) - .05), g(x, 1.02 - .28 * abs(x), vd(x) + .05), g(x, 1.04 - .28 * abs(x), vd(x) + .20), g(x, .49 + .18 * abs(x), vd(x) + .20)] for x in VX], (True, True), 18), 'iron', 1.4), 2)
for s in (-1, 1):
    X = [(.045, .665), (.20, .735), (.37, .795), (.36, .720), (.20, .650), (.06, .620)]; n_ = V((s * .35, -1, .1)); pt = lambda x, z, o: g(s * x, z, vd(x) - .048 - o)
    raw([pt(x + dx, z + dz, .006) for (x, z), (dx, dz) in zip(X, ((-.02, .03), (0, .03), (.03, .02), (.02, -.03), (0, -.03), (-.02, -.02)))], [tuple(range(6))], 'ink', 0., 0., n_); raw([pt(x, z, .014) for x, z in X], [tuple(range(6))], 'glow', 0., [.3, .9, .3, .3, 1., .4], n_)
    keep(leaf([g(s * .02, .70, vd(.02) - .075), g(s * .20, .80, vd(.2) - .075), g(s * .42, .90, vd(.42) - .045), g(s * .55, 1.04, vd(.5))], [.045, .050, .040, 0], .7, (s * .35, -1, .4), 0, 'metal', .9), 2)      # the angry brow
    tusk(g(s * .37, .02, -.02), [(s * .08, -.035, .14), (s * .10, -.03, .36), (-s * .02, -.02, .58)], .070, 'bone', 6, 1.1, band=(.14, 'metal'))
    rivet(g(s * .13, .93, vd(.13) + .005), (0, -1, .6), .020); rivet(g(s * .28, .88, vd(.28) + .005), (s * .2, -1, .6), .020)
keep(leaf([g(0, 1.02, .02), g(0, .82, -.215), g(0, .60, -.225), g(0, .42, -.18)], [.030, .040, .044, 0], .8, (0, -1, .1), 0, 'metal', .9), 2)      # the nose guard
for x, L in ((-.12, .24), (0, .32), (.12, .24)): thorn(g(x, 1.0 - .2 * abs(x), .02), (x * 1.5, -.35, 1), L, .034, 'steel', .7)
# ------------------------------------------------------------------ cloths under the plates on the other sides
def drop(a, w, L, seed, z1=.72):
    M = wallf(a, 0, 1.0); rg = random.Random(seed); h = [rg.uniform(0, .10) + .14 * (i % 2) for i in range(5)]
    def fn(u, v): i = min(3, int(u * 4)); t = v * (1 - mix(h[i], h[i + 1], u * 4 - i)); return M @ V(((u * 2 - 1) * w + .05 * t * t, -.03 - .03 * t - .012 * S(u * 6 + 3 * t), z1 - L * t))
    keep(sheet(fn, 4, 5, .012, 'team', 'lining', 1., 45, ref=(CX, CY, .4)), 3)
    for i in range(3): brush([(fn(.27 + .23 * i, .30 + .5 * j / 6) + M.to_3x3() @ V((0, -.020, 0)), M.to_3x3() @ V((0, -1, 0))) for j in range(7)], .022, 'mark', .3)
drop(pi, .17, .50, 1); drop(.02, .15, .46, 2); drop(1.98, .15, .48, 3)
# ------------------------------------------------------------------ the turret on the fifth tile and the wall that ties it to the fort
TX, TY = 1.17, -.34
T(loft([ring((TX, TY, z), .20, None, 8) for z in (0, .6)], (False, True), 0), 'ink', 0); logring(TX, TY, .245, .62, 9, .085, 2, lean=.02, seed=9)
hoop((TX, TY, .20), (.325, 0, 0), (0, .325, 0), .040, .022, 9, 'iron', .8)
Tier(TX, TY, .84, .16, .50, .335, 6, 'field', 'metal', p=2, spike=.20, sr=.034, point=.06, seed=12, up=.55, keel=.02, bulge=.06, w=.015)
BC = V((TX, TY, .80)); bowl(BC, .215, .16, 'iron')
for i in range(6): a = 2 * pi * (i + .5) / 6 - pi / 2; d = V((C(a), S(a), 0)); thorn(BC + d * .20 + UP * .06, UP + d * .35, .24, .026, 'steel', .7)
stakes((.46, -.12), (.94, -.14), 4, .56, (0, .03), 4, .072); ironplate(frame((.70, -.225, .12), UP, (0, -1, 0)), [(-.22, 0), (.22, .03), (.21, .22), (-.22, .20)], 'iron', .025, .9, [(-.17, .04), (.17, .06), (.16, .18), (-.17, .16)])
stakes((1.44, -.10), (1.44, -.04), 1, .40, (.03, .02), 4, .05)
great_axe(place((-1.36, -.93, 0), 1., (.05, -.10, .12)), 1.28, .92)
# the ground: earth against the logs, bent blades that found the plates, light on the floor
for x, y, rx, ry, h, a, sd in ((-1.16, -.93, .16, .05, .10, 0, 1), (.10, -.93, .20, .05, .10, 0, 2), (-1.44, .3, .05, .30, .10, 0, 3), (.45, .45, .05, .34, .10, 0, 4), (-.2, .95, .26, .05, .10, 0, 5), (1.2, -.76, .14, .06, .06, 0, 6)): mound(x, y, rx, ry, h, a, 8, sd)
for x, y, rx, ry, h, sd in ((-1.42, -.55, .06, .12, .05, 1), (.30, -.90, .10, .05, .018, 2), (1.42, -.45, .06, .12, .05, 3), (-.95, .95, .14, .04, .05, 4), (.46, .06, .04, .12, .05, 5), (.95, -.93, .1, .04, .018, 6)): drift(x, y, rx, ry, h, 0, 8, sd)
for i in (1, 7, 3, 5): f = TA.fn[i % 6]; drape(lambda u, w, f=f, i=i: (f(u, w) + TA.nrm(i % 6, u, max(.05, w)) * .020, TA.nrm(i % 6, u, max(.05, w))), [(.08, .0, .20), (.25, .0, .46), (.42, .0, .22), (.58, .0, .40), (.75, .0, .18), (.92, .0, .34)], 'snow', .004, 2)
for x, y, d, L in ((.36, -.72, (-.2, .3, 1), .30), (.12, -.96, (.3, .2, 1), .26)): b = V((x, y, 0)); d = V(d).normalized(); leaf([b, b + d * L * .85, b + d * L], [.026, .022, 0], .3, (.4, -1, 0), 0, 'steel', .6)
bones(-.10, -.95, .9, .2); pebbles(((.95, -.95, .025), (-.95, -.96, .02)))
# ------------------------------------------------------------------ worn
U.use('worn')
for i, a, b in ((7, .3, .8), (1, .5, .5), (3, .4, .6), (5, .5, .6)): f = TB.fn[i]; arrow(f(a, b), TB.nrm(i, a, b), (.1, -.1, .2))
for T_, i, pts in ((TB, 0, ((.70, .15), (.55, .35), (.66, .5), (.50, .75), (.58, .95))), (TB, 1, ((.2, .3), (.4, .5), (.3, .7), (.5, .95))), (TA, 0, ((.3, .4), (.45, .6), (.35, .75), (.5, .95)))): rib([(T_.fn[i](u, v) + T_.nrm(i, u, v) * .020, T_.nrm(i, u, v)) for u, v in pts], .020, 'ink')
U.use('base')
# ------------------------------------------------------------------ the seven kits
SP, SN = TB.fn[0](.5, .40), TB.nrm(0, .5, .40)
U.kit(beacons={'at': BC + UP * .13, 'k': .98}, spires={'at': (CX, CY, 1.46), 'r': .36, 'k': .74}, crowns=[], ridges=[{'pts': [TB.fn[i](.98, .55) for i in (0, 1, 6, 3)], 'k': .55}],
      horns=[{'at': g(s * .46, .84, -.04), 's': s, 'k': 1.} for s in (-1, 1)], sign={'M': frame(SP + SN * .035, UP - SN * SN.z, SN) @ Matrix.Diagonal((.78, .6, .78, 1))}, arcs=[((CX, CY, 1.9), BC + UP * .55), ((CX, CY, 1.9), (-1.36, -.95, 1.3))], no_feet=[(CX, -.95), (.7, -.95)])
settle(U); U.finish(light=2400)
