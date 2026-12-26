"""Casting Floor, Ink Legend: one mould, any number of soldiers. A great painted mould stands open like a book: in its left half the next Blank still glows from head to foot, in the
right half gapes the hollow he will leave, pins and keyhole and all. Between them the king post tips a crucible of live metal: it falls in a bright string down to the floor and runs off to both leaves,
and on the bench in front the last three stand in a row, each exactly like the one before. Silver."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_automata import *
from mathutils.geometry import tessellate_polygon
U = InkBuilding('c_casting', shape=['##', '#.'], tier=1, element='Storm'); U.palette(iron=IRON, own=('#5a5b78', '#33324a', '#15131f')); U.use('base'); U.door = V((-.76, -.80, 0)); U.door_r = .14

# ------------------------------------------------------------------ the Blank (units/blank.py) in few faces, in his own metres: he faces -y
def lit(o):
    """Live metal: white in the middle of every form, its colour toward the edge."""
    me = o.data; me.update(); o['freev'] = [clamp(.02 + .80 * max(0, -v.normal.y) ** 1.6) for v in me.vertices]; return o
def figure(M, n=8, hot=False, keyh=True):
    a = 'el' if hot else 'plate'; b = 'el' if hot else 'field'; m = 'el' if hot else 'metal'; q0 = len(F.new); ik = .7
    def h(rows, pal, p=2.4, ink=ik, M_=None): return Hull(rows, M_, p, n, .4).body(pal, ink, smooth=30)
    if not hot: h([(.80, .12, .12, .12), (1.44, .12, .11, .12), (1.60, .11, .10, .10)], 'ink', ink=.3)
    h([(.98, .15, .13, .13), (1.16, .25, .20, .18, .03), (1.34, .34, .24, .22, .04), (1.46, .29, .18, .18, .02), (1.53, .13, .10, .12)], b, 2.5)
    h([(1.50, .06, .06, .05, .02, -.07), (1.57, .14, .13, .12, .03, -.04), (1.69, .175, .16, .17, .02, -.02), (1.86, .115, .10, .12, 0, 0), (1.98, .06, .055, .06, 0, .02), (2.03, .045, .045, .045, 0, .025), (2.05, .06, .06, .06, 0, .025), (2.16, .05, .05, .05, 0, .03)], a, 2.3)
    h([(.74, .11, .11, .11), (.83, .20, .17, .17), (.94, .15, .13, .13)], a)
    for s in (-1, 1):
        A = V((s * .42, 0, 1.42)); E = V((s * .555, .03, 1.12)); W = V((s * .575, -.09, .84)); d = (W - E).normalized(); X = V((s, 0, 0)); rs = []
        for x, top, dp, sh, lo in ((-.12, .06, .12, .02, -.02), (.10, .15, .19, .10, -.12), (.265, .06, .10, -.02, -.14)): c = A + X * x; rs.append([c + V((0, y, z)) for y, z in ((0, top), (-dp * .7, sh), (-dp, lo), (dp, lo), (dp * .7, sh))])
        T(loft(rs, smooth=20), b, ik + .1); limb(A + V((s * .11, 0, .12)), A + V((s * .19, 0, .33)), [(0, .070), (.4, .036), (.55, .048), (1, .044)], m, 5, .5, 0, smooth=0)
        limb(A, E, [(.2, .075), (.9, .065)], a, 5, .5, 0); h([(-.03, .06, .06, .06), (.06, .10, .10, .09), (.27, .12, .115, .11), (.31, .08, .08, .08)], b, M_=frame(E, d, (s, -.35, .1)))
        h([(-.01, .085, .08, .08), (.05, .13, .12, .115), (.17, .165, .155, .14), (.285, .125, .12, .105)], a, 3.6, M_=frame(W, d + V((0, -.12, 0)), (s * .55, -1, .1)))
        h([(.10, .125, .13, .13, .02, .0, s * .215), (.20, .118, .118, .12, .02, 0, s * .213), (.44, .07, .075, .075, 0, -.02, s * .205)], b); h([(.44, .068, .07, .07, 0, -.02, s * .205), (.62, .115, .12, .12, .01, 0, s * .185), (.78, .10, .10, .10, 0, 0, s * .17)], a)
        f = V((s * .2, -1, 0)).normalized(); Y = V((f.y, -f.x, 0)) * -1; c0 = V((s * .215, .02, 0)); T(loft([[c0 + f * q - Y * w, c0 + f * q + UP * hh, c0 + f * q + Y * w] for q, w, hh in ((-.12, .09, .10), (.06, .11, .13), (.28, .035, .03))], smooth=0), a, ik)
    if not hot: T(loft([[V((x * w, y, z)) for x, y in ((-1, 0), (0, -.02), (1, 0), (0, .03))] for z, w, y0 in ((.92, .13, 0), (.36, .19, 0))], smooth=0), 'field', ik); warp(F.new[-1], lambda v: V((v.x, v.y - .20 - (.92 - v.z) * .22, v.z)))
    if keyh:
        k = .125; r = .43 * k
        for g, y, pal in ((.05, -.235, 'ink'), (.0, -.250, 'ink' if hot else 'glow')):
            if hot and g == 0: continue
            P = [(S(t) * (r + g), .46 * k + C(t) * (r + g)) for t in [mix(-2.75, 2.75, i / 6) for i in range(7)]] + [(.40 * k + g, -k - g), (-.40 * k - g, -k - g)]
            raw([V((x * 1.2, y, 1.70 + z * 1.2)) for x, z in P], [tuple(f) for f in tessellate_polygon([[V((x, 0, z)) for x, z in P]])], pal, 0., 1. if pal == 'glow' else 0., V((0, -1, 0))); keep(F.new[-1], 9)
    for o in F.new[q0:]:
        if hot and int(o.data.uv_layers['UV'].data[0].uv[0] * NPAL) == PAL['el']: lit(o)
        o.data.transform(M); o.data.update(); keep(o, 1. if hot else .6) if not o.get('keep') else None

# ------------------------------------------------------------------ the mould: two leaves on one post
W_, YAW, TILT = 1.00, .40, .17; HINGE = V((0, .62, 0)); KF, CX, CZ = .535, .505, .075
PAGE = [(.03, .0), (.98, .0), (1.005, .22), (.985, 1.06), (.80, 1.27), (.505, 1.42), (.20, 1.30), (.03, 1.20)]
HALF = [(.075, 2.17), (.085, 2.02), (.15, 1.88), (.205, 1.70), (.165, 1.56), (.34, 1.53), (.44, 1.60), (.53, 1.80), (.665, 1.76), (.655, 1.58), (.745, 1.42), (.720, 1.26), (.735, 1.02), (.80, .80), (.80, .58), (.70, .50), (.50, .50), (.415, .62), (.405, 1.02), (.32, 1.16), (.215, .98), (.26, .82), (.32, .46), (.39, .02), (.10, .02), (.085, .40), (0, .66)]
HOLE = [(CX + x * KF, CZ + z * KF) for x, z in [(-x, z) for x, z in HALF[:-1]] + HALF[::-1]]          # counterclockwise as seen from the front
def leafM(s): return Matrix.Translation(HINGE) @ Matrix.Diagonal((s, 1, 1, 1)) @ Matrix.Rotation(-YAW, 4, 'Z') @ Matrix.Rotation(-TILT, 4, 'X')
LM = {s: leafM(s) for s in (-1, 1)}
def tess(loops, y): vs = [V((x, y, z)) for L in loops for x, z in L]; return vs, [tuple(f) for f in tessellate_polygon([[V((x, 0, z)) for x, z in L] for L in loops])]
def scaled(P, k, c=(.505, .66)): return [(c[0] + (x - c[0]) * k, c[1] + (z - c[1]) * k) for x, z in P]
for s in (-1, 1):
    with xf(LM[s]):
        FR = V((0, -1, 0)); D = .115
        vs, fs = tess([PAGE, HOLE], 0); keep(raw(vs, fs, 'field', 0., 0., FR), 9)
        n = len(HOLE); vs = [V((x, y, z)) for y in (0, D) for x, z in HOLE]; mids = []
        def inward(c):
            i = min(range(n), key=lambda i: ((HOLE[i][0] + HOLE[(i + 1) % n][0]) / 2 - c.x) ** 2 + ((HOLE[i][1] + HOLE[(i + 1) % n][1]) / 2 - c.z) ** 2); a, b = HOLE[i], HOLE[(i + 1) % n]; return V((-(b[1] - a[1]), 0, b[0] - a[0]))
        ccw = sum(HOLE[i][0] * HOLE[(i + 1) % n][1] - HOLE[(i + 1) % n][0] * HOLE[i][1] for i in range(n)) > 0
        keep(raw(vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 'glow' if s < 0 else 'own', 0., .6, (lambda c: inward(c)) if ccw else (lambda c: -inward(c))), 9)
        vs, fs = tess([HOLE], D); keep(raw(vs, fs, 'ink', 0., 0., FR), 9)
        rail([V((x, -.002, z)) for x, z in HOLE], [FR] * n, .015, .018, 'metal', .5, closed=True, smooth=0); detail(F.new[-1])
        off = []          # a flat silver line under that rail: all the light copy keeps of it
        for i in range(n):
            a, b, c = V((*HOLE[i - 1], 0)), V((*HOLE[i], 0)), V((*HOLE[(i + 1) % n], 0)); u_, v_ = (b - a).normalized(), (c - b).normalized(); n0, n1 = V((u_.y, -u_.x, 0)), V((v_.y, -v_.x, 0)); m = (n0 + n1).normalized(); off.append(b + m * (.017 if ccw else -.017) / max(.5, m.dot(n0)))
        keep(raw([V((x, -.004, z)) for x, z in HOLE] + [V((q.x, -.004, q.y)) for q in off], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 'metal', 0., 0., FR), 9)
        # the shell behind, its bands and the great latch on its free edge
        T(loft([[V((x, y, z)) for x, z in scaled(PAGE, k)] for y, k in ((0, 1.), (.07, 1.01), (.17, .90), (.235, .70))], (False, True), 0), 'field', 1.5); keep(F.new[-1], 2)
        rail([V((x, -.004, z)) for x, z in PAGE], [FR] * len(PAGE), .036, .040, 'metal', 1.1, closed=True, smooth=0); keep(F.new[-1], 2)
        for z in (.34, .94): leaf([(-.02, .13, z), (.30, .245, z), (.70, .245, z), (.965, .09, z), (1.02, -.02, z - .02)], [.05, .048, .048, .06, 0], .5, (0, 1, 0), 0, 'iron', .9); keep(F.new[-1], 1.5)
        for z in (.34, .94):
            for x in (.30, .70): rivet((x, .262, z), (0, 1, 0), .034)
        with xf(Matrix.Translation((.505, .235, .64))):       # on its back: a rib over the peak, and the lock every one of them will have
            rail([(0, -.005, -.62), (0, .030, -.40), (0, .034, .32), (0, -.06, .66), (0, -.225, .80)], [(0, 1, 0)] * 5, .034, .036, 'metal', .8); k = .15
            def kh(g): r_ = .43 * k + g; return [(S(t) * r_, .46 * k + C(t) * r_) for t in [mix(-2.75, 2.75, i / 8) for i in range(9)]] + [(.40 * k + g, -k - g), (-.40 * k - g, -k - g)]
            for g, y0, y1, pal in ((.055, .0, .055, 'metal'), (.022, .0, .064, 'ink'), (0, .0, .072, 'glow')): P = kh(g); T(loft([[V((x, y, z)) for x, z in P] for y in (y0, y1)], smooth=0), pal, .8 if pal == 'metal' else 0); F.new[-1]['free'] = 1.; keep(F.new[-1], 2)
        # what the hollow keeps of him: guide pins and their sockets at the corners, the lock's core
        for x, z in ((.90, .14), (.88, 1.06), (.12, 1.10)):
            if s < 0: block(frame((x, 0, z), (0, -1, 0), (0, 0, 1)), [(-.01, .040, .040, .040), (.03, .034, .034, .034), (.075, .012, .012, .012)], 'metal', .6, 2., 6, 0)
            else: dec(Matrix.Translation((x, 0, z)), [(S(t) * .042, C(t) * .042) for t in [-2 * pi * i / 7 for i in range(7)]], 'ink', .008)
        FG = Matrix.Translation((CX, D - .075, CZ)) @ Matrix.Diagonal((KF, KF * .80, KF, 1))
        if s < 0: figure(FG, 8, True)
        else:
            kz = CZ + 1.70 * KF; T(loft([[V((CX + x * k, y, kz + z * k)) for x, z in ((-.036, -.075), (-.016, .0), (-.036, .030), (-.022, .066), (.022, .066), (.036, .030), (.016, .0), (.036, -.075))] for y, k in ((D, 1.25), (.035, 1.))], smooth=0), 'metal', .6)
            rib([(V((CX, D - .006, CZ + z * KF)), FR) for z in (1.5, 1.2, .9, .7)], .010, 'glow', .6); leaf([(CX - .20, D - .02, CZ + .03), (CX - .13, .02, CZ + .05), (CX - .07, D - .02, CZ + .02)], [.02, .05, .02], .5, (0, -1, .4), 0, 'el', .4)
        # a roof over the leaf: one blade folded over its peak, a prow in front
        def rf(u, v):
            x = mix(.045, 1.055, u); e = abs(x - .505) / .56; z = 1.50 - .15 * e - .24 * e ** 2.2 + .05 * (1 - e) * (1 - v); y = mix(.27, -.13 - .10 * max(0, 1 - e * 1.4), v); return V((x, y, z + .10 * v * max(0, 1 - e * 1.6) - .05 * S(v * pi) * -1))
        RF = lap(rf, 8, 3, .035, w=.020, ref=(.505, .05, 1.0), spine=False, hemk=(1.,) * 9, strokes=((.2, .25, .4), (.38, .45, .35), (.64, .2, .4), (.82, .4, .4))); RF_ = RF
        us = [i / 8 for i in range(9)]; T(loft([[V((clamp(rf(u, .3).x, .03, .985), y, rf(u, .3).z - .035)) for u in us] + [V((x, y, 1.02)) for x in (.95, .505, .06)] for y in (.030, .20)], smooth=0), 'ink', 0)       # the dark under it
        rail([rf(.469, t) + UP * .008 for t in (0, .35, .7, 1.)], [UP] * 4, .026, .032, 'metal', .8, ws=[.7, 1, 1, 1.3]); leaf([rf(.469, 1) + V((0, .03, .0)), rf(.469, 1) + V((0, -.03, .06)), rf(.469, 1) + V((0, -.05, .14))], [.034, .036, 0], .8, (1, 0, 0), 0, 'metal', .8)
        cap_on(rf, [(.02, .1, .5), (.12, .1, .75), (.22, .1, .45), (.34, .1, .8), (.44, .1, .5)] if s < 0 else [(.54, .1, .5), (.66, .1, .85), (.78, .1, .45), (.88, .1, .7), (.98, .1, .4)], .016, 3)

# ------------------------------------------------------------------ the king post between the leaves, the crucible tipping on its head
ax = V((0, S(TILT), C(TILT))); PT = lambda z: HINGE + V((0, -.02, 0)) + ax * z
T(loft([ring(PT(z), r, r, 8) for z, r in ((0, .13), (.05, .13), (.09, .080), (1.06, .070), (1.10, .10), (1.16, .10))], smooth=0), 'iron', 1.2)
for z in (.22, .58, .94): keep(T(loft([ring(PT(z + d), r, r, 8) for d, r in ((-.07, .084), (-.05, .108), (.05, .108), (.07, .084))], smooth=0), 'metal', .8), 1.5)
CP = V((0, .66, 1.50)); LT = Matrix.Translation(CP) @ Matrix.Rotation(.24, 4, 'X')
def rr(r, z, lip=0.): return [LT @ V((S(2 * pi * i / 12) * r, -C(2 * pi * i / 12) * r - (lip if i == 0 else 0), z)) for i in range(12)]
keep(T(loft([rr(.10, -.30), rr(.175, -.24), rr(.215, -.08), rr(.235, .03, .09), rr(.195, .03, .07), rr(.180, -.03)], (True, False), 20), 'iron', 1.4), 1.8); rail(rr(.230, .02, .085), [(p - LT @ V((0, 0, 0))).normalized() + UP * .3 for p in rr(.230, .02, .085)], .024, .026, 'metal', .9, closed=True); rail(rr(.198, -.14), [(p - LT @ V((0, 0, -.14))).normalized() for p in rr(.198, -.14)], .020, .020, 'metal', .7, closed=True)
o = raw(rr(.188, .000, .05) + [LT @ V((0, 0, .015))], [(i, (i + 1) % 12, 12) for i in range(12)], 'glow', 0., [.55] * 12 + [1.], UP); keep(o, 9)
for s in (-1, 1):       # the fork that holds it, its two horns, the cogs that tip it
    keep(leaf([PT(1.08) + V((s * .04, 0, 0)), PT(1.12) + V((s * .20, -.02, .03)), CP + V((s * .285, .02, -.08)), CP + V((s * .290, .02, .12)), CP + V((s * .25, .03, .215))], [.05, .062, .055, .045, 0], .8, (0, -1, .1), 0, 'metal', 1.1), 2); detail(cog(frame(CP + V((s * .285, -.03, -.03)), (s * .5, -1, .2), (0, 0, 1)), .095, 8, .02, 'metal', .7))
sp = LT @ V((0, -.300, .02)); FL = lambda z: V((0, HINGE.y - .02 + z * S(TILT) / C(TILT) - .145, z))       # what it pours: a bright string down the front of the post
keep(leaf([sp + V((0, .05, .02)), sp + V((0, -.01, .0)), sp + V((0, -.03, -.12)), FL(.80), FL(.45), FL(.05)], [.045, .060, .050, .036, .040, .052], .7, (0, -1, .1), 12, 'el', .7, 40), 3)

# ------------------------------------------------------------------ the floor: a basin and the runners that lead from it to both leaves and to the bench
BS = V((0, .42, 0)); T(loft([[BS + V((C(t) * r, S(t) * r * .85, z)) for t in [2 * pi * (i + .5) / 8 for i in range(8)]] for r, z in ((.19, 0), (.17, .075), (.135, .075), (.12, .035))], (False, False), 0), 'iron', .9); raw([BS + V((C(t) * .13, S(t) * .105, .045)) for t in [2 * pi * (i + .5) / 8 for i in range(8)]], [tuple(range(8))], 'glow', 0., 1., UP)
def runner(P, w=.030):
    rib([(V((x, y, .007)), UP) for x, y in P], w * 1.9, 'ink', 0, ends=(1, 1)); rib([(V((x, y, .011)), UP) for x, y in P], w, 'glow', .9, ends=(1, .6))
runner([(-.10, .33), (-.24, .22), (-.44, .20), (-.47, .32)]); runner([(.10, .33), (.24, .22), (.44, .20), (.47, .32)]); runner([(0, .29), (-.06, .10), (-.30, -.02), (-.34, -.18), (-.60, -.24)])

# ------------------------------------------------------------------ the bench and the last three
BX, BY, BH = -.493, -.46, .085
keep(T(loft([[V((BX + x * k, BY + y * k * (1 if y > 0 else 1), z)) for x, y in ((-.47, -.13), (0, -.17), (.47, -.13), (.47, .15), (-.47, .15))] for z, k in ((0, 1.), (.03, .97), (BH, .97))], smooth=0), 'field', 1.2), 9); rail([V((BX + x * .98, BY + y * .98, BH - .004)) for x, y in ((-.47, -.13), (0, -.17), (.47, -.13), (.47, .15), (-.47, .15))], [UP] * 5, .016, .020, 'metal', .6, closed=True); detail(F.new[-1])
for x in (-.312, .0, .312): figure(Matrix.Translation((BX + x, BY + .02, BH)) @ Matrix.Diagonal((.214, .245, .256, 1)), 6)
# the right leaf's side: the sign, bars of raw metal, a heap
SG = shield(frame((.80, .10, .30), (.0, .30, 1), (.35, -1, .30)) @ Matrix.Diagonal((.36, .36, .30, 1)), 1)
for i, (x, y, z, a) in enumerate(((.36, .17, 0, .2), (.48, .14, 0, .2), (.42, .155, .062, .5))): box((x, y, z), (.095, .22, .06), 'metal', .8, a, (.7, .85))
for a in ((-.90, .06, .07, .10, .05, 0), (.92, .36, .05, .08, .05, 0), (.14, .05, .08, .05, .04, .3), (-.90, -.10, .05, .05, .04, 0), (.60, .93, .12, .05, .05, 0), (-.55, .94, .14, .05, .05, 0)): heap(*a, seed=int(abs(a[0] * 77 + a[1] * 31)))

# ------------------------------------------------------------------ worn
U.use('worn')
for s, P in ((-1, [(.10, 1.02), (.17, .93), (.10, .86), (.17, .76)]), (1, [(.93, .96), (.85, .86), (.93, .80), (.86, .68)]), (1, [(.10, .30), (.18, .24), (.11, .17)])):
    with xf(LM[s]): rib([(V((x, -.010, z)), V((0, -1, 0))) for x, z in P], .018, 'ink')
with xf(LM[1]): arrow((.95, -.01, .50), (0, -1, 0), (-.2, 0, .4)); hole(surf(rf), .72, .55, .05, .16)
with xf(LM[-1]): arrow(rf(.70, .5), (0, -.2, 1), (.2, -.1, .1))
U.use('base')

# ------------------------------------------------------------------ the elements
pk = lambda s, u, v=.5: LM[s] @ rf(u, v)
U.kit(beacons={'at': LT @ V((0, .01, .05)), 'k': (.88, .88, .70)}, embers=[{'at': LM[s] @ V((1.02, .09, .98)), 'k': .8} for s in (-1, 1)], spires={'at': CP - UP * .18, 'k': (.60, .60, .54), 'r': .26}, crowns=[{'at': pk(s, .469, .3) - UP * .05, 'k': .55, 'r': .20} for s in (-1, 1)],
      ridges=[{'pts': [pk(s, .20, .4), pk(s, .82, .4)], 'k': .50} for s in (-1, 1)], horns=[{'at': LM[s] @ V((1.02, .02, .78)), 's': s, 'k': .7} for s in (-1, 1)], sign=SG,
      arcs=[(CP + UP * .3, pk(-1, .9)), (CP + UP * .3, pk(1, .9))])
done(U)
