"""Moonwell, Ink Legend (Gold): the moon comes up out of its well. A golden crescent as tall as a tower stands over the back and pours its light down into a lotus of the team's petals that floats in the pool at its foot; the pool runs forward in two arms round an open court, like a crescent itself,
and over each arm the long leaf of a roof climbs from the front to the tower beside the moon like a raised wing."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_elves import *
U = elf_building('e_light', dirt=('#4f8296', '#355a74', '#1c2b46')); U.door_r = 0
def rim(d):       # the line of the well's wall, d further out than its middle: round the two arms and the back, open to the front
    a, b, P = .63, 1.36, []; H = [(a, -b + .10), (a + .10, -b), (b - .28, -b), (b, -b + .28), (b, b - .30), (b - .30, b)]; Q = [(a, a - .10), (a - .10, a)]; L = H + [(-x, y) for x, y in H[::-1]] + [(-x, y) for x, y in Q] + Q[::-1]
    for i, p in enumerate(L):
        o, q, r = V((*L[i - 1], 0)), V((*p, 0)), V((*L[(i + 1) % len(L)], 0)); u, v = (q - o).normalized(), (r - q).normalized(); m = V((u.y + v.y, -u.x - v.x, 0)); P.append(q + m * (d * 2 / m.length_squared))
    return P
def band(prof, pal, ink=1.): return keep(T(loft([[p + UP * z for p, (_, z) in zip(k, prof)] for k in zip(*[rim(o) for o, _ in prof])], closed=True, smooth=0), pal, ink), 40)
# ------------------------------------------------------------------ the well
band(((-.055, .0), (.11, .0), (.075, .13), (.06, .19), (-.055, .19)), 'own', 1.3); band(((-.075, .185), (.085, .185), (.075, .225), (.01, .24), (-.065, .225)), 'metal', .9)
from mathutils.geometry import tessellate_polygon
vs = [p + UP * .125 for p in rim(-.045)]; raw(vs, [tuple(f) for f in tessellate_polygon([vs])], 'dirt', 0., 0., UP)
def pool(x, y, rx, ry, pal='glow', z=.131, n=11, seed=1, fr=.3): q = random.Random(seed); return raw([V((x + rx * C(2 * pi * i / n) * q.uniform(.82, 1.12), y + ry * S(2 * pi * i / n) * q.uniform(.82, 1.12), z)) for i in range(n)], [tuple(range(n))], pal, 0., fr, UP)
pool(0, .96, .56, .27, seed=4); pool(-1.0, -1.02, .25, .25, seed=6); pool(1.0, -.98, .25, .27, seed=7)
Mw = Matrix.Translation((-.98, -1.04, .125)) @ Matrix.Rotation(-pi / 2, 4, 'X') @ Matrix.Rotation(.5, 4, 'Y'); moonsign(Mw, .15, 'glow')      # the moon in the water
rg = random.Random(3)
for x, y, a in ((-.86, -.62, .1), (.84, -.70, -.1), (-.80, -.10, 1.4), (.98, -1.14, .3), (.82, .08, 1.7), (.66, .98, .1), (-.66, .90, 0)): d = V((C(a), S(a), 0)); rib([(V((x, y, .129)) - d * .15, UP), (V((x, y + .02, .129)), UP), (V((x, y, .129)) + d * .14, UP)], .014, 'glow', ends=(0, 0))
for x, y, k, a in ((-.82, -.34, 1., .4), (-.92, -.72, .7, 2.), (.80, -.44, .9, 1.2), (.84, -.88, .65, 3.), (.52, .78, .8, .3), (-.54, .80, .7, 1.)):       # lily pads
    raw([V((x, y, .140))] + [V((x + .085 * k * C(a + t), y + .085 * k * S(a + t), .140)) for t in [.35 + 5.6 * j / 9 for j in range(10)]], [(0, j, j + 1) for j in range(1, 10)], 'leaf', .6, 0., UP)
for s, y0, y1 in ((-1, -.7, .7), (1, -.7, .7)):
    for y, z in ((y0 * .7, .09), (0, .07), (y1 * .6, .10)): rib([(V((s * 1.462, y - .13, z)), V((s, 0, 0))), (V((s * 1.462, y, z + .01)), V((s, 0, 0))), (V((s * 1.462, y + .14, z)), V((s, 0, 0)))], .006, 'joint', .5)
# ------------------------------------------------------------------ the lotus, where the moon's light falls
FC = V((0, .92, 0)); T(loft([ring(FC + UP * z, r, r, 9) for z, r in ((.02, .22), (.16, .14), (.27, .20), (.33, .27))], (True, True), 0), 'own', 1.)
for i in range(8): d = polar(2 * pi * i / 8 + .39); petal(FC + d * .16 + UP * .12, d, .40, .185, .17, .13, 'field', 'field', 'metal', ink=1.3, ribw=.017, root_=.35)
for i in range(8): d = polar(2 * pi * i / 8); petal(FC + d * .20 + UP * .10, d, .20, .11, .12, .13, 'own', 'hide', None, ink=.9, nu=2, nv=4)
for d in range(4):      # moons cut in the wall of the well
    for t in (-.62, .62) if d else (-.90, .90): moonsign(Matrix.Rotation(pi / 2 * d, 4, 'Z') @ frame((t, -1.466, .108), UP, (0, -1, 0)), .060, 'metal')
for s in (-1, 1):
    for y in (-.90, .02): moonsign(frame((s * .524, y, .108), UP, (-s, 0, 0)), .055, 'metal')
# ------------------------------------------------------------------ the towers at the back
TW = {}
for s in (-1, 1):
    X0, Y0 = s * 1.10, 1.08; H = 1.42 + (.12 if s > 0 else 0)
    t = trunk([(X0, Y0, 0), (X0, Y0, .12), (X0 - s * .01, Y0, .70), (X0 - s * .03, Y0, H)], [.37, .29, .21, .25], 6, .12, .25 * s, ph=-pi / 2, steps=7)
    b = bud([(H - .08, .41, X0 - s * .03, Y0), (H + .06, .31, X0 - s * .03, Y0), (H + .32, .21, X0 - s * .03, Y0), (H + .66, .09, X0 - s * .05, Y0 + .02), (H + 1.02, 0, X0 - s * .10, Y0 + .05)], 6, twist=1.0 * s, ribs='metal', drop=.12, dent=.16); TW[s] = (t, b, H)
    TM = lambda a, z, t=t, H=H: frame(t(a, z / H)[0], UP, V((t(a, z / H)[1].x, t(a, z / H)[1].y, 0)).normalized())
    for a, z in ((.5, .92), (2.5, .40), (3.5, .40), (1.5, .60) if s > 0 else (4.5, .60), (2.5, .92), (3.5, .92)): leafwin(TM(a, z), .046, .24)
    T(loft([[V((X0 - s * .02 + r * C(pi / 3 * i - pi / 2), Y0 + r * S(pi / 3 * i - pi / 2), z)) for r, z in ((.19, .74), (.245, .765), (.245, .81), (.19, .835))] for i in range(6)], closed=True, smooth=0), 'metal', .7)
    finial(b.top - UP * .02, .20, .022, 1); pennant(b.top + UP * .10, .52, .075, WIND, .06, .04, 10); budcap(b, .74, .58, 6, 5 + s); cloth(TM(3.0, 1.26), .10, .52, .06, .06); cloth(TM(4.5 if s < 0 else 1.5, 1.26), .10, .46, .06, .06)
# ------------------------------------------------------------------ the wings
R = {}
for s in (-1, 1):
    P = [(s * 1.06, .98, 1.26), (s * 1.07, .52, 1.14), (s * 1.08, -.05, .98), (s * 1.08, -.62, .88), (s * 1.06, -1.12, .92), (s * 1.02, -1.60, 1.20)]
    r = leafroof(P, [.30, .37, .40, .38, .30, 0], [.96, .82, .68, .58, .60, 1.16], lobes=5, depth=.18, ribw=.026, flip=.05); R[s] = r
    for y, h in ((-1.16, .60), (-.60, .60), (-.02, .70), (.50, .84)):      # stems that carry them: from the rims to the eaves
        for x, o in ((1.40, -1), (.64, 1)): leaf([(s * x, y, .18), (s * (x + o * .02), y, .18 + (h - .18) * .5), (s * (x + o * .12), y, h + .02), (s * 1.06, y, h + .16)], [.040, .028, .032, .012], .85, (0, -1, 0), 7, 'own', .9)
    for y0, y1, h in ((-1.16, -.60, .60), (-.60, -.02, .64), (-.02, .50, .76)):     # a rail of pointed arches on the outer side
        ym = (y0 + y1) / 2
        for q in (0, 1): a = (y0, y1)[q]; leaf([(s * 1.395, a, h - .26), (s * 1.385, mix(a, ym, .45), h - .09), (s * 1.375, ym, h - .04)], [.026, .024, .016], .8, (s, 0, 0), 5, 'wood', .7)
        lantern((s * 1.375, ym, h - .04), .85, .05)
    m = frame((s * 1.045, -1.36, .80), (0, -.10, 1), (0, -1, -.05)); pl = T(plate(almond(.165, .50), .035, smooth=0), 'field', 1.1); warp(pl, lambda v: m @ V((v.x, v.y, v.z - .34)))
    L_ = almond(.165, .50); T(loft([[m @ V((x * (1 + o * .22), yy, (z - .25) * (1 + o * .10) - .09)) for o, yy in ((-.5, -.022), (0, -.045), (.8, -.015), (.4, .02))] for x, z in L_], closed=True, smooth=0), 'metal', .8); R[s].sign = {'M': m @ Matrix.Translation((0, -.02, -.10)) @ Matrix.Scale(.52, 4), 'on': [pl]}
# ------------------------------------------------------------------ the moon, the boughs that hold it, the light that falls from it
MN = V((.10, -1, .16)).normalized(); MC = V((0, 1.04, 1.86)); mid = -.50
for s in (-1, 1):
    leaf([(s * .98, 1.10, .30), (s * .80, 1.12, .78), (s * .46, 1.10, 1.06), (s * .10, 1.06, 1.16)], [.080, .070, .060, .035], .85, (0, -1, .3), 9, 'own', 1.1, 40)
    leaf([(s * .92, 1.12, .92), (s * .80, 1.12, 1.24), (s * .82, 1.10, 1.52)], [.055, .045, 0], .8, (0, -1, .3), 6, 'own', .9, 40); lantern((s * .52, 1.06, 1.02), 1.1, .12)
cr = crescent(MC, .80, MN, .33, .075, mid=mid, span=4.55, n=20, ink=1.7); crescent(MC + MN * .055, .735, MN, .10, .045, mid=mid, span=3.6, n=14, ink=.5, pal='glow')
for i, t in enumerate((.20, .34, .5, .66, .80)): p = cr(t, -.01); e = (p - MC).normalized(); L = (.13, .17, .21, .17, .13)[i]; leaf([p - e * .03, p + e * L * .5, p + e * L], [.028, .042, 0], .5, MN, 0, 'metal', .7)
SP = V((cr(0).x + .02, MC.y - .02, MC.z + .14)); T(loft([ring(SP + UP * z, max(1e-4, r), None, 6) for z, r in ((-.17, 0), (-.05, .085), (.05, .085), (.17, 0))], (False, False), 0), 'glow', .9); T(tube([cr(.0), SP + UP * .17], [.012, .012], 4, 2), 'metal', .4)       # the star it carries
def fall(u, v): w = .115 + .07 * v; return V(((u * 2 - 1) * w, 1.05 - .02 * S(v * pi * .5) - .012 * abs(S(u * 9)), mix(1.13, .32, v ** 1.25)))
f_ = sheet(fall, 4, 4, .02, 'glow', 'glow', .9, 0, ref=(0, 3, .6)); f_['freev'] = [.75 if v.co.x * (1 if v.co.z > .6 else -1) > -.02 else .2 for v in f_.data.vertices]
for x, a, b in ((-.05, .1, .6), (.045, .3, .95), (.0, .55, .8)): rib([(fall(.5 + x * 4, mix(a, b, k)) + V((0, -.03, 0)), V((0, -1, .1))) for k in (0, .5, 1)], .009, 'mark')
# ------------------------------------------------------------------ the front corners: lamps; what lies about
EM = []
for s in (-1, 1):
    b = V((s * 1.33, -.0, 0)); fern((s * 1.44, 1.44, 0), 5, .17, .03, 3 + s);
    p = V((s * .70, -1.31, .22)); T(tube([p, p + UP * .16, p + V((s * .01, 0, .32))], [.036, .020, .026], 6, 4, smooth=0), 'own', .7); T(loft([ring(p + UP * z, r, None, 7) for z, r in ((.29, .02), (.34, .085), (.36, .06))], (True, True), 0), 'metal', .7); EM.append({'at': p + UP * .355, 'k': .95})
for a in ((-.55, 1.42, .16, .05, .05, 0), (.60, 1.43, .14, .05, .05, 0), (1.44, .92, .05, .14, .05, 0), (-1.45, .80, .05, .14, .05, 0), (-1.42, -1.38, .09, .08, .06, 0), (-1.02, -1.45, .14, .04, .04, 0)): drift(*a, seed=int(abs(a[0] * 30)))
for s in (-1, 1):
    for sd in (-1, 1): litter(R[s], sd, .22, .78, .10, .40, 4, 3 + s + sd)
U.use('worn')
for s in (-1, 1): t, b, H = TW[s]; wallcrack(t, [(.3, .52), (.6, .42), (.2, .32), (.5, .20)], .02); hole(R[s].fn(1), .46, .6, .06, .17); hole(R[s].fn(-1), .60, .6, .06, .17); p, n = t(5.4 if s < 0 else .6, .45); arrow(p, n, (.1, -.1, .5))
rib([(cr(.36) + MN * .09 + V((.06, 0, .08)), MN), (cr(.38) + MN * .10 + V((.0, 0, .0)), MN), (cr(.37) + MN * .06 - V((.02, 0, .10)), MN)], .018, 'ink')
U.use('base'); tuck_in(U)
U.kit(beacons={'at': FC + UP * .36, 'k': 1.1}, embers=EM, spires={'at': (0, 1.12, 1.45), 'r': .42, 'k': .95}, crowns=[{'at': (s * 1.07, 1.08, TW[s][2]), 'r': .33, 'k': .8} for s in (-1, 1)], ridges=[{'pts': [R[s].P(1, t, 0) for t in (.30, .48, .66, .82)], 'k': .62} for s in (-1, 1)],
      horns=None, sign=[R[-1].sign, R[1].sign], arcs=[(MC + UP * .7, TW[-1][1].top), (MC + UP * .7, TW[1][1].top), (TW[1][1].top, R[1].P(1, .5, 0)), (TW[-1][1].top, R[-1].P(1, .5, 0))])
U.finish()
