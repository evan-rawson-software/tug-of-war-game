"""Wyvern Roost, Ink Legend: a wyvern's wing for a roof. A crag wears a wyvern's skull under a nest of broken trees; from its shoulder one great wing in the clan's
colour spreads over the whole front row, its finger bones planted in the ground, and the arches between them are the hangar's doors."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_orcs import *
U = begin('o_storm', stone=('#a9a3b4', '#6f687e', '#322d42')); U.door = V((-1.74, -.78, 0)); U.guard = .92
rg = random.Random(4)
# ------------------------------------------------------------------ the crag: three leaning blocks on a skirt of slabs
rock([(0, .50, -1.50, .22, .76), (.30, .43, -1.50, .22, .68), (.62, .39, -1.50, .22, .56), (.66, .35, -1.49, .22, .50)], 9, 21, 'stone', 1.4, jit=.10)
rock([(.55, .39, -1.50, .24, .50), (.62, .42, -1.50, .22, .56), (.96, .35, -1.48, .22, .44), (1.0, .30, -1.48, .22, .38)], 8, 7, 'stone', 1.4, (True, True), .10)
rock([(.90, .32, -1.48, .26, .38), (.96, .36, -1.48, .24, .44), (1.24, .33, -1.47, .22, .37)], 8, 15, 'stone', 1.4, (True, True), .09)
for i, (x, y, L, w, dx, dy) in enumerate(((-1.92, .55, .62, .34, -1, .2), (-1.55, .93, .80, .40, 0, 1), (-1.10, .62, .56, .32, 1, .2), (-1.93, .02, .46, .30, -1, 0), (-1.12, -.32, .48, .30, .6, -1), (-1.90, .92, .30, .2, -1, 1))): slab((x, y, -.02), (-dx * .22, -dy * .22, 1), L, w, .16, (dx, dy, 0), 60 + i, 'stone', 1.1, .55)
for pts in (((-1.62, -.50, .44), (-1.52, -.52, .34), (-1.58, -.55, .30), (-1.46, -.57, .14)), ((-1.99, .20, .60), (-1.99, .32, .46), (-1.99, .26, .42), (-1.99, .40, .24)), ((-1.40, .82, .92), (-1.50, .85, .74), (-1.44, .87, .70), (-1.56, .92, .50))):
    out = V((-1.50, .22, 0)); f_ = ray(F.groups['base'][-9:-6], (0, 1, 0) if pts[0][1] < 0 else (1, 0, 0) if pts[0][0] < -1.9 else (0, -1, 0), .012); n = V((0, -1, 0)) if pts[0][1] < 0 else V((-1, 0, 0)) if pts[0][0] < -1.9 else V((0, 1, 0)); P = [f_(p) for p in pts]
    rib([(p, n) for p in P], .045, 'ink', ends=(0, 0)); rib([(p + n * .008, n) for p in P], .026, 'glow', .3, ends=(0, 0))
# the way in under the skull
den(frame((-1.30, -.555, .0), (0, .12, 1), (.1, -1, 0)), .15, .40, r=.036)
# ------------------------------------------------------------------ the nest, and the skull that carries it
NC = V((-1.47, .25, 1.24)); keep(T(loft([ring(NC + UP * z, r, r * 1.05, 9) for z, r in ((-.04, .22), (.10, .36), (.20, .42), (.20, .30), (.08, .20))], (True, True), 0), 'wood', 1.2, back=('ink', lambda p: p.normal.z > .8 and p.center.z < NC.z + .12)), 2)
for i in range(15):
    a = 2 * pi * i / 15; o = V((C(a), S(a), 0)); t = V((-S(a), C(a), 0)) * (1 if i % 3 else -1); c = NC + o * (.37 + .02 * (i % 2)) + UP * (.07 + .05 * (i % 3)); L = rg.uniform(.20, .30)
    keep(stake(c - t * L + o * -.02, c + t * L + o * rg.uniform(.03, .08) + UP * rg.uniform(.03, .12), .026, 'wood' if i % 4 else 'leather', 'hide', .7, 4, cut_=.8), 1.4)
SK = beast_skull(place((-1.44, -.22, 1.14), 1., (.34, 0, .16)), .74, .30, [(.06, .08, .12), (.18, .26, .24), (.26, .46, .30), (.28, .66, .24)], .070, 1.05)
for s in (-1, 1):      # frills behind its cheeks
    for j, (L, z) in enumerate(((.30, .04), (.24, -.05), (.18, -.12))): on(SK, claw((s * .27, .02 + .03 * j, z), (s * 1., .55, .25 - .25 * j), L, .036, (0, -.5, 1), (0, 1, 0), 'bone', .3, .7))
# ------------------------------------------------------------------ the wing
W = V((.30, -.10, 1.52)); ARM = [V((-1.26, -.02, 1.02)), V((-.86, -.06, 1.34)), V((-.35, -.08, 1.36)), W]
TIPS = [(1.95, -.12, .0), (1.72, -.92, .0), (.98, -.965, .0), (.18, -.965, .0), (-.66, -.965, .0)]
def finger(T_, k=1.):
    T_ = V(T_); h = T_ - W; h.z = 0; return spline([W, W + h * .36 + UP * .06 * k, W + h * .74 - UP * .28, W + h * .95 - UP * .80, T_], 21)
FG = [finger(t) for t in TIPS]
at = lambda P, t: (lambda q: P[min(int(q), len(P) - 2)].lerp(P[min(int(q), len(P) - 2) + 1], q - min(int(q), len(P) - 2)))(clamp(t) * (len(P) - 1))
AP = spline(ARM[::-1], 21)
def web(A, B, sc, sag, nu=6, nv=7, seed=1, pal='field'):
    """A sheet of skin between two bones, hollow between them, its hem drawn up in an arch."""
    r = random.Random(seed); c = (at(A, .5) + at(B, .5)) / 2
    def fn(u, v): t = v * (1 - sc * S(pi * u) ** .75) * .97 + .0; p = at(A, t).lerp(at(B, t), u); return p + UP * (.016 - sag * S(pi * u) * S(pi * min(1, t * 1.1)) ** .8)
    o = keep(sheet(fn, nu, nv, .020, pal, 'lining', 1.4, 30, ref=c - UP * .8), 9); o['freev'] = [0.] * len(o.data.vertices)
    for u, a, b in ((.33, .22, .50), (.62, .30, .58), (.48, .10, .28)):
        q = lambda v: (fn(u, v) + UP * .018, UP); detail(rib([q(a), q((a + b) / 2), q(b)], .008, 'ink'))
    return fn
def wn(f, u, v): a, b = f(min(1, u + .06), v) - f(max(0, u - .06), v), f(u, min(1, v + .06)) - f(u, max(0, v - .06)); n = a.cross(b).normalized(); return n if n.y < 0 or n.z > .8 else -n
WEB = [web(FG[i], FG[i + 1], (.44, .50, .50, .50)[i], (.10, .11, .11, .11)[i], seed=i) for i in range(4)]
def last(u, v):      # between the arm and the last finger, tied to the crag's foot
    top = at(AP, u); f = at(FG[4], v); e = V((-1.12, -.62, .50)); g = at(spline([ARM[0], V((-1.24, -.40, .82)), e], 11), v); q = f.lerp(g, u) if True else top; return W.lerp(W, 0) * 0 + q.lerp(top, (1 - v) ** 2 * 1.) + UP * (.016 - .09 * S(pi * u) * S(pi * v) + .34 * S(pi * u) * v ** 5)
o = keep(sheet(last, 6, 7, .020, 'field', 'lining', 1.4, 30, ref=(-.6, -.4, .3)), 9); o['freev'] = [0.] * len(o.data.vertices)
for k, P in enumerate(FG):      # the bones over the skin, a claw of iron where they stand
    keep(T(tube([P[i] + UP * .030 for i in (0, 4, 8, 12, 16, 20)], [.052, .044, .046, .038, .040, .030], 6, 11, smooth=28), 'bone', 1.1), 2)
    for i, r in ((8, .056), (16, .048)): d = (P[i + 1] - P[i - 1]).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X); hoop(P[i] + UP * .030, X * r, Y * r, .022, .012, 7, 'metal', .6)
    e = P[20]; h = (e - W); h.z = 0; h.normalize(); hoop(P[19] + UP * .03, (.044, 0, 0), (0, .044, 0), .03, .014, 6, 'metal', .6)
    mound(e.x - h.x * .02, min(-.10, e.y + .03) if k else -.12, .12, .07 if k else .09, .08, 0, 7, 30 + k)
arm = keep(spar([(ARM[0] - V((.16, 0, .16)), .10, .12, .12), (ARM[0], .095, .11, .11), (ARM[1], .075, .085, .085), (ARM[2], .062, .07, .07), (W, .080, .085, .085), (W + V((.05, 0, .03)), .04, .04, .04)], 'bone', (0, 0, 1), WEDGE, 1.3), 2)
tusk(W + UP * .04, [(-.04, -.02, .16), (-.16, -.03, .34), (-.36, -.02, .42)], .055, 'bone', 6, 1., band=(.12, 'metal'))
for i, t in enumerate((.22, .50, .74)): p = at(ARM, t); q = at(ARM, t + .02); binding(p, q - p, .088 - .012 * i, 3, 'leather', .020)
mk = last
for i in range(3):
    u = .30 + .17 * i; brush([(mk(uu, vv) + wn(mk, uu, vv) * .030, wn(mk, uu, vv)) for uu, vv in [(u + .05 * S(j / 8 * pi), mix(.36 - .05 * (i == 1), .72 + .05 * (i == 1), j / 8)) for j in range(9)]], .030)
# ------------------------------------------------------------------ the hangar's back wall: hides laced to poles, two dens, a cloth
BW = [(-1.0, .98), (-.5, 1.18), (.0, 1.32), (.45, 1.36), (.95, 1.18), (1.45, .92), (1.86, .52)]
def bw(x): 
    for a, b in zip(BW, BW[1:]):
        if x <= b[0]: return mix(a[1], b[1], (x - a[0]) / (b[0] - a[0]))
    return BW[-1][1]
keep(T(loft([[V((x, -.115 + (.03 if i % 2 else 0), 0)), V((x, -.095 + (.03 if i % 2 else 0), z * .6)), V((x, -.12, z)), V((x, -.18, z * .98)), V((x, -.18, 0))] for i, (x, z) in enumerate(BW)], (True, True), 0), 'hide', 1.2), 2)
T(loft([ring((x, -.42, z), .5, .22, 6) for x, z in ()] or [[V((x, y, z)) for y, z in ((-.18, 0), (-.18, bw(x) - .16), (-.60, max(.3, bw(x) - .60)), (-.62, 0))] for x in (-.92, .3, 1.5)], (True, True), 0), 'ink', 0)
for x in (-.98, -.5, .0, .46, .95, 1.42, 1.84): h = bw(x); stake((x, -.075, 0), (x + rg.uniform(-.03, .03), -.05, h + rg.uniform(.10, .20)), .036, 'wood', 'hide', .8)
for x, k in ((-.24, 1.), (1.18, .85)): den(frame((x, -.085, 0), UP, (0, 1, 0)), .16 * k, .42 * k, r=.034)
def cl(u, v): return V((.72 - .40 * u + .10 * v * v, -.045 + .03 * v * v + .012 * S(u * 7 + v * 3), 1.14 - .66 * v * (1 - .16 * abs(2 * u - 1)) - .10 * (.5 - u)))
sheet(cl, 5, 6, .012, 'team', 'lining', 1., 45, ref=(.5, -3, .8))
for i in range(3): brush([(cl(.26 + .24 * i, .2 + .55 * j / 6) + V((0, .02, 0)), YY) for j in range(7)], .024, 'mark', .2)
# eyes in the dark of the doors, harpoons ready between them
for x, z, k in ((.58, .40, 1.), (-.25, .42, 1.1), (1.34, .34, .8)): 
    for s in (-1, 1): raw([V((x + s * a * k, -.635, z + b * k)) for a, b in ((.035, 0), (.15, .075), (.09, -.012))], [(0, 1, 2)], 'glow', 0., [.3, 1, .3], V((0, -1, .3)))
for i, (x, dx) in enumerate(((-1.06, .07), (-.96, .03), (.60, -.04), (.70, -.08))):
    a, b = V((x, -.90 + .02 * (i % 2), .0)), V((x + dx, -.70, .74)); 
    if i < 2: a, b = V((x, -.88, 0)), V((x + dx, -.70, .86))
    else: a, b = V((x - .05, -.86, 0)), V((x + dx, -.66, .60))
    d = (b - a).normalized(); T(tube([a, b], [.014, .014], 5, 2, smooth=0), 'wood', .6); keep(leaf([b - d * .02, b + d * .06, b + d * .22], [.014, .042, 0], .5, (0, -1, .2), 0, 'steel', .8), 3)
    for s in (-1, 1): claw(b + d * .03, d * -.7 + XX * s, .07, .014, (0, -1, 0), d * -1, 'steel', .4, .5)
# ------------------------------------------------------------------ the pinnacle at the far end, a harpoon for a lightning rod
rock([(0, .24, 1.70, -.36, .22), (.30, .19, 1.70, -.36, .18), (.60, .15, 1.69, -.34, .14), (.86, .09, 1.68, -.34, .09)], 7, 31, 'stone', 1.2, jit=.12)
HP0 = V((1.68, -.34, .80)); bowl(HP0 + UP * .0, .12, .12, 'metal', 6, .8); clip_ring(HP0 + UP * -.10, .12, 4, .26, .022)
HT = V((-1.80, .62, .88)); T(tube([HT, HT + V((-.03, .03, .55)), HT + V((-.02, .04, 1.05))], [.028, .025, .020], 6, 4, smooth=25), 'wood', .9); e = HT + V((-.02, .04, 1.05))
keep(leaf([e - UP * .03, e + UP * .07, e + UP * .30], [.018, .055, 0], .5, (0, -1, 0), 0, 'steel', .9), 3)
for s in (-1, 1): claw(e + UP * .03, (s, 0, -.5), .12, .022, (0, -1, 0), (0, 0, -1), 'steel', .4, .6)
pennant(e - UP * .13, .66, .12, WIND, .06, .05, 10)
for x, y, rx, ry, h, a, sd in ((-1.02, -.62, .14, .08, .07, .2, 5), (1.86, -.50, .10, .12, .08, 0, 6), (-1.55, -.60, .16, .07, .07, .1, 8)): mound(x, y, rx, ry, h, a, 8, sd)
for x, y, rx, ry, h, sd in ((-1.86, -.38, .09, .08, .05, 2), (.55, -.90, .10, .05, .03, 3), (-.25, -.92, .12, .04, .03, 4), (.6, -.05, .2, .04, .06, 5), (-1.18, .92, .10, .06, .05, 6), (1.35, -.90, .1, .05, .03, 7)): drift(x, y, rx, ry, h, 0, 8, sd)
drape(lambda u, w: (at(AP, u) + UP * .10 + V((0, -.05 - w * .10, -w * .16)), V((0, -.5, .8))), zig(4, .10, .86, .9, .35, 3), 'snow', .006, 3)
pebbles(((-1.34, -.93, .03), (-1.45, -.90, .02), (1.4, -.12, .03), (-1.94, -.94, .03))); bones(.0, -.90, 1., .5)
# ------------------------------------------------------------------ worn
U.use('worn')
for k, (u, v, r_) in enumerate(((.5, .34, .09), (.42, .30, .11), (.58, .42, .08))):
    f = WEB[(0, 2, 3)[k]]; P = [f(u + r_ * a * .9, v + r_ * b * .8) + UP * .024 for a, b in ((-1, -.3), (-.4, -.9), (.2, -.6), (.9, -.8), (.7, .2), (1, .8), (.1, .5), (-.5, 1), (-.6, .2))]; raw(P, [tuple(range(9))], 'ink', 0., 0., UP)
arrow(WEB[2](.3, .5), (0, -.6, .8), (.1, -.1, .3)); arrow(WEB[0](.5, .4), (.3, -.6, .8), (.1, -.1, .3)); arrow((-1.60, -.36, .80), (0, -1, .2), (-.2, 0, .3))
U.use('base')
# ------------------------------------------------------------------ the seven kits
SPt = WEB[1](.5, .80); SN = wn(WEB[1], .5, .80)
U.kit(beacons={'at': NC + UP * .16, 'k': 1.12}, embers=[{'at': HP0 + UP * .11, 'k': 1.2}], spires={'at': NC + V((0, .14, -.02)), 'r': .30, 'k': .95}, crowns=[{'at': HP0 + UP * -.10, 'r': .20, 'k': .7}],
      ridges=[{'pts': [at(ARM, t) + UP * .06 for t in (.36, .62, .86)], 'k': .58}, {'pts': [FG[1][9], FG[2][9], FG[3][9]], 'k': .45}], horns=[{'at': (-1.30 + s * .22, -.60, .30), 's': s, 'k': .8} for s in (-1, 1)], sign={'M': frame(SPt + SN * .035, V((0, .5, 1)), SN) @ Matrix.Diagonal((.72, .6, .72, 1))},
      arcs=[(NC + UP * .5, W + UP * .30), (W + UP * .30, HP0 + UP * .3)], no_feet=[(-1.30, -.9), (.58, -.9), (-.24, -.9)])
settle(U); U.finish(light=2400)
