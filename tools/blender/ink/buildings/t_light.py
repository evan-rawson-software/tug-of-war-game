"""Moonray Lagoon, Ink Legend: the oldest Moonray of all, come down to rest over its water and stayed there as a roof. Its wings, spread over all three tiles, are the pavilion's two great roofs, hemmed in gold, the
moon's phases painted along them and the full moon lying on its back; its calm old face looks out over a lagoon in the shape of a crescent, held in a ring of pearl shell and coral; its tail stands up behind for a
spire and carries a golden crescent with the moon risen between the horns. Out of the black water a moon bowl burns (Gold). The disc and the bells are the unit's own (units/moonray.py), and so is the head's drawing."""
import os, sys; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_h, '..'), os.path.join(_h, '..', 'units')]
from ink_build import *
from ink import detail
from race_tidefolk_ink import *
from race_beastkin_ink import sweep, paint
import race_tidefolk_ink as RT, ink_build as IB, moonray as MR
box = IB.box; rib = IB.rib; Z = MR.Z
U = InkBuilding('t_light', ground='stone'); keep(F.new[:], 3); U.use('base')
U.palette(**{k: v for k, v in RT.TIDE.items() if k not in ('cloth', 'clothD', 'skin', 'hair')}, dirt=('#17333f', '#0b1c28', '#04080f'), stone=('#a8a0ba', '#6c6486', '#2b2542'))
U.door = V((-.98, -.50, .10)); U.guard = 1.0; U.door_r = .15
CX, YB, YF = 0., U.at(1, 0)[1], U.at(1, 1)[1]          # the back row's middle line, the front row's
raw_ = lambda P, z, pal, free=0.: raw([V((p[0], p[1], z)) for p in P], [tuple(range(len(P)))], pal, 0., free, UP)

# ------------------------------------------------------------------ the lagoon: a crescent of black water in a ring of pearl shell
NO = 22; EY_ = .02
outer = lambda t, k=1.: V((-1.34 * C(pi * t) * k, EY_ - .87 * S(pi * t) ** .80 * k, 0))
inner = lambda t, k=1.: V((-1.34 * C(pi * t), EY_ - .30 * S(pi * t) ** .9 * k, 0))
def band(f, g, z, pal, n=NO, free=0.):
    a, b = [f(i / n) for i in range(n + 1)], [g(i / n) for i in range(n + 1)]; m = n + 1
    return keep(raw([V((p.x, p.y, z)) for p in a + b], [(i, i + 1, m + i + 1, m + i) for i in range(n)], pal, 0., free, UP), 9)
mixf = lambda k: (lambda t: outer(t).lerp(inner(t), k))
band(outer, inner, .012, 'dirt')
for k, a, b, w in ((.22, .10, .42, .013), (.24, .56, .93, .013), (.72, .14, .36, .010), (.76, .62, .88, .010), (.48, .20, .33, .008), (.50, .70, .80, .008)): leaf([mixf(k)(mix(a, b, i / 6)) + UP * .016 for i in range(7)], [0, w * .7, w, w * .8, w, w * .6, 0], .12, UP, 0, 'leaf', 0)
BWL = mixf(.46)(.5)
for i, (dx, dy, L) in enumerate(((-.36, .00, .12), (.36, .02, .13), (-.27, -.10, .09), (.28, -.09, .10), (-.27, .11, .10), (.26, .12, .08), (-.52, -.05, .07), (.54, -.03, .07))): c = BWL + V((dx, dy, .018)); leaf([c - XX * L, c, c + XX * L], [0, .016, 0], .12, UP, 0, 'mark', 0)          # the moon in it, broken
def rim(f, sgn, n, seed, w=.058, h=.095, pal='own'):
    """Lumps of shell and stone set side by side along the water."""
    g = random.Random(seed)
    for i in range(n):
        a, b = (i + .04) / n, (i + .96) / n; P = [f(mix(a, b, q)) for q in (0, .5, 1)]; hh = h * g.uniform(.75, 1.2); rs = []
        for j, p in enumerate(P): t = (P[min(j + 1, 2)] - P[max(j - 1, 0)]).normalized(); o = V((t.y, -t.x, 0)) * sgn; e = 1 if j == 1 else .80; rs.append([p - o * w * .75 * e, p - o * w * .45 * e + UP * hh * e, p + o * w * .55 * e + UP * hh * .9 * e, p + o * w * 1.0 * e])
        keep(T(loft(rs, (True, True), 0), pal if g.random() > .25 else 'flesh', 1.), 5)
rim(outer, 1, 17, 3); 
# ------------------------------------------------------------------ the floor of the pavilion, two steps down to the water
def floor_(k, z0, z1, x0, yb, pal='stone'):
    P = [V((-x0, yb, 0)), V((-x0, .10, 0))] + [inner(i / 14, k) * 1. for i in range(1, 14)] + [V((x0, .10, 0)), V((x0, yb, 0))]; P = [V((clamp(p.x, -x0, x0), p.y, 0)) for p in P]; c = V((0, .45, 0))
    return keep(T(loft([[c + (p - c) * q + UP * z for p in P] for z, q in ((z0, 1), (z1 - .02, 1), (z1, .985))], (True, True), 0), pal, 1.1), 2.2)
floor_(1., 0, .07, 1.455, .96); floor_(.62, .06, .13, 1.40, .93, 'ownD')
FZ = .13

# ------------------------------------------------------------------ the manta: drawn in the unit's space, then laid over the pavilion
KY = .74; TILT = .11; MM = Matrix.Translation((0, .505, 1.235)) @ Matrix.Rotation(TILT, 4, 'X') @ Matrix.Diagonal((1.02, KY, 1.12, 1)) @ Matrix.Translation((0, 0, -Z))
WS = [(0, -.64, .80, .15, .10, 0), (.24, -.66, .78, .145, .10, -.005), (.46, -.62, .66, .125, .085, -.020), (.70, -.50, .55, .10, .065, -.030), (.95, -.30, .50, .080, .050, -.015), (1.20, -.02, .54, .060, .038, .055), (1.42, .28, .64, .035, .022, .180), (1.58, .62, .70, .002, .002, .330)]
def sec(x):
    d = min(abs(x), WS[-1][0]); i = next((j for j in range(len(WS) - 1) if WS[j + 1][0] >= d), len(WS) - 2); t = (d - WS[i][0]) / (WS[i + 1][0] - WS[i][0]); return [mix(a, b, t) for a, b in zip(WS[i], WS[i + 1])]
CH = [(0, .15), (.10, .66), (.36, 1.), (.66, .84), (.88, .40), (1., .10)]
def top(x, t, off=0.):
    _, f, b, up, dn, z = sec(x); i = next(j for j in range(len(CH) - 1) if CH[j + 1][0] >= t - 1e-9); q = (t - CH[i][0]) / (CH[i + 1][0] - CH[i][0]); return V((x, mix(f, b, t), Z + z + up * mix(CH[i][1], CH[i + 1][1], q) + off))
def topy(x, y, off=0.): _, f, b, *_r = sec(x); return top(x, clamp((y - f) / max(1e-3, b - f)), off)
under = lambda x, y: (MM @ (lambda q: V((q.x, q.y, Z + sec(q.x)[5] - sec(q.x)[4] * .8)))(MM.inverted() @ V((x, y, 1.3)))).z
with within(MM):
    X = [-w[0] for w in WS[:0:-1]] + [w[0] for w in WS]; BT = [(.87, -.55), (.55, -1.), (.12, -.62)]; rs = [[V((x, mix(sec(x)[1], sec(x)[2], t), Z + sec(x)[5] + sec(x)[3] * h)) for t, h in CH] + [V((x, mix(sec(x)[1], sec(x)[2], t), Z + sec(x)[5] + sec(x)[4] * h)) for t, h in BT] for x in X]
    m = len(CH) + len(BT); wing = keep(T(loft(rs, (True, True), 0), 'field', 1.7, back=('ink', lambda p: p.index < (len(X) - 1) * m and p.index % m >= len(CH) - 1)), 9)
    for s in (-1, 1):
        # gold: the hem all round, and three bands of the harness
        for t, w in ((0, .026), (1, .026)): keep(loop([top(s * mix(.20 if t == 0 else .10, 1.575, (i / 10) ** .9), t, .0) for i in range(11)], lambda q, w=w: mix(w, .012, q), .026, 'metal', 1., nrm=lambda i, p, t=t: V((0, -.6 if t == 0 else .6, 1)), smooth=30), 2.5)
        for x, w in ((.42, .026), (.80, .022), (1.16, .018)): P = [top(s * x, t, .008) for t in (0, .10, .23, .36, .51, .66, .77, .88, 1.)]; keep(loop(P, w, .022, 'metal', .8, nrm=lambda i, p: UP, smooth=30), 2); e = P[0]; leaf([e + V((0, .03, .01)), e + V((0, -.035, -.012)), e + V((0, .01, -.075))], [w * 1.2, w * 1.5, 0], .6, (0, -1, 0), 0, 'metal', .7)
        for x0, y0, x1, y1, w in ((.50, .40, 1.05, .38, .020), (.50, .10, 1.10, .16, .022), (.50, -.24, .92, -.10, .018)): P = [topy(s * mix(x0, x1, t), mix(y0, y1, t) - .05 * S(t * pi), .006) for t in (0, .3, .65, 1.)]; leaf(P, [.004, w, w * .8, 0], .16, UP, 0, 'lining', 0); detail(F.new[-1])
        def disc(cx, cy, R, bite, sl='mark', n=9):
            ou = [(cx + C(-pi / 2 + pi * i / n) * R, cy + S(-pi / 2 + pi * i / n) * R * 1.25) for i in range(n + 1)]; inn = [(cx + C(-pi / 2 + pi * i / n) * R * bite, cy + S(-pi / 2 + pi * i / n) * R * 1.25) for i in range(n + 1)]
            return keep(T(loft([[topy(s * px, py, h) for (px, py), h in ((a, .003), (a, .016), (b, .016), (b, .003))] for a, b in zip(ou, inn)], smooth=0), sl, .7), 5)
        disc(.945, .13, .115, .38); disc(1.265, .32, .075, .60)
    # the body, its face and crown: the unit's
    bd = keep(sweep([(0, .83, Z + .030, .085, .075, .06), (0, .58, Z + .030, .190, .150, .11, .008), (0, .28, Z + .035, .255, .190, .15, .010), (0, -.05, Z + .035, .285, .205, .165, .010), (0, -.36, Z + .035, .300, .195, .170, .008), (0, -.62, Z + .030, .295, .165, .170, .006), (0, -.82, Z + .012, .265, .130, .160, .004), (0, -.95, Z - .010, .190, .080, .120), (0, -.985, Z - .030, .110, .035, .080)], 'hide', 1.5, 12, 2.3, 38), 2.2); bd['hd'] = 1
    paint(bd, lambda c, n: 'skinD' if n.z < -.25 and c.z < Z - .02 or c.y < -.84 and c.z < Z - .07 else None); n0 = len(F.new); MR.face_(); keep(F.new[n0:], 2.2)
    keep(leaf([(0, -.955, Z + .068), (0, -.875, Z + .150), (0, -.72, Z + .215), (0, -.52, Z + .245)], [.0, .095, .105, 0], .30, (0, -.55, 1), 7, 'metal', 1.1, 40), 5); leaf([(0, -.905, Z + .150), (0, -.815, Z + .205), (0, -.73, Z + .240)], [0, .045, 0], .6, (0, -.6, 1), 0, 'glow', .5)
    for s in (-1, 1):
        keep(leaf([(s * .070, -.83, Z + .155), (s * .150, -.77, Z + .165), (s * .245, -.67, Z + .185), (s * .350, -.50, Z + .270)], [.036, .040, .030, 0], .45, (s * .4, -.5, 1), 8, 'metal', .9, 40), 2)
        Q = [(s * .245, -.62, Z - .035), (s * .310, -.87, Z - .075), (s * .375, -1.09, Z - .095), (s * .500, -1.235, Z - .080), (s * .655, -1.215, Z - .035), (s * .705, -1.07, Z + .010), (s * .605, -.985, Z + .030), (s * .53, -1.06, Z + .030)]
        keep(leaf(Q, [.085, .105, .105, .088, .066, .048, .030, 0], .34, (-s * .25, -.20, 1), 13, 'hide', 1.4, 45, half='ownD'), 2.4); SQ = spline(Q, 21); keep(leaf([SQ[j] + V((0, 0, .040 - .0012 * j)) for j in (6, 9, 13, 17)], [.004, .026, .020, .002], .3, (-s * .25, -.20, 1), 9, 'field', 0), 2)
        c = SQ[4]; d = (SQ[5] - c).normalized(); w = .112; M = frame(c, d, (0, 0, 1)); keep(T(loft([[M @ V((C(a) * w * k, S(a) * w * .42 * k, dz)) for a in [2 * pi * j / 8 for j in range(8)]] for dz, k in ((-.028, .82), (-.014, 1.02), (.014, 1.02), (.028, .82))], smooth=24), 'metal', .8), 1.5)
        for x in (.34, .50): MR.bells((s * x, sec(x)[1] - .005, Z - .015), 1, .048, .10, .1, s)
DM = MM @ Matrix.Translation((0, .12, Z + .205)) @ Matrix.Rotation(-.10, 4, 'X') @ Matrix.Diagonal((1.08, 1.08 / KY, 1.1, 1))
n0 = len(F.new)
with within(DM): MR.moon_disc(.33)
keep([o for o in F.new[n0:] if 24 < len(o.data.polygons) < 40 or len(o.data.polygons) < 24 and max(o.dimensions) < .3], 5)
for s in (-1, 1): p = MM @ top(s * 1.555, .5); keep(leaf([p - V((s * .10, 0, .05)), p + V((s * .005, 0, .06)), p + V((s * -.015, .0, .22))], [.045, .040, 0], .7, (0, -1, .2), 5, 'metal', .9), 2); MR.bells(p + V((-s * .03, -.03, -.02)), 1, .062, .16, .1, s)

# ------------------------------------------------------------------ the tail, a spire: a crescent of gold, and the moon risen in it
TP = [MM @ V((0, .70, Z + .05)), V((0, 1.00, 1.52)), V((-.03, 1.01, 1.72)), V((.0, .965, 1.93)), V((.02, .93, 2.10))]
tentacle(TP, [.080, .078, .066, .056, .050], XX, 12, 7, 'hide', 'hide', None, ink=1.4, k=2.6); SQ = spline(TP, 21)
for j, w in ((7, .098), (12, .086), (17, .082)): d = (SQ[j + 1] - SQ[j - 1]).normalized(); M = frame(SQ[j], d, XX); keep(T(loft([[M @ q for q in ring((0, 0, dz), w * k, None, 7)] for dz, k in ((-.034, .8), (-.016, 1.05), (.016, 1.05), (.034, .8))], smooth=20), 'metal', .8), 1.8)
MC = V((.02, .91, 2.52)); CR = Matrix.Translation(MC) @ Matrix.Rotation(-.18, 4, 'X') @ Matrix.Rotation(.30, 4, 'Y')
A = [pi * (1.5 + k * .70) for k in (-1, -.72, -.36, 0, .36, .72, 1)]
with within(CR):
    keep(leaf([V((C(a) * .40, 0, S(a) * .40)) for a in A], [0, .078, .125, .150, .125, .078, 0], .42, (0, -1, 0), 13, 'metal', 1.4, 40), 4)
    for a in (-.62, 0, .62): d = V((S(a), 0, -C(a))); keep(leaf([d * .50, d * .57, d * .68], [.040, .034, 0], .7, (0, -1, 0), 0, 'metal', .9), 1.8)
o = keep(T(ball(.245, MC + V((0, 0, .07)), 1, 14, 9), 'el', 1.2), 3); o['freev'] = [.95] * len(o.data.vertices)
for v, r in ((V((-.35, -1, .35)), .080), (V((.45, -1, .05)), .055), (V((.05, -1, -.35)), .045), (V((.30, 1, .30)), .085), (V((-.35, 1, .0)), .06), (V((1, .1, .35)), .07), (V((-1, .2, .15)), .07)): n = v.normalized(); x = n.orthogonal().normalized(); y = n.cross(x); q = raw([MC + UP * .07 + (n * .245 + (x * C(2 * pi * i / 8) + y * S(2 * pi * i / 8)) * r).normalized() * .253 for i in range(8)] + [MC + UP * .07 + n * .262], [(i, (i + 1) % 8, 8) for i in range(8)], 'el', 0., .20, n); keep(q, 5)

# ------------------------------------------------------------------ under its wings: a drum of pearl shell with light in it, whorled columns, scallops along the back
tw = Tw([(FZ, .53, 0, .455), (FZ + .10, .52, 0, .455), (FZ + .16, .46, 0, .455), (.86, .43, 0, .455), (1.20, .49, 0, .455)], ph=-pi / 3); keep(tw.skin('own', 1.4), 9)
keep(T(loft([[tw.v(i, z) + (tw.v(i, z) - V((0, .47, z))).normalized() * o for i in range(6)] for z, o in ((.83, .004), (.86, .034), (.90, .034), (.93, .004))], (False, False), 0), 'metal', .9), 2.5)
for i in range(6): M = tw.M(i, .5, FZ + .45) @ Matrix.Translation((0, 0, -.27)); dec(M, lancet(.135, .55, -.02), 'metal', .008); dec(M, lancet(.110, .50), 'ink', .013); dec(M, lancet(.080, .43, .02), 'glow', .018, [.2, .2, .7, 1., .7]); dec(M, [(-.007, 0), (.007, 0), (.007, .42), (-.007, .42)], 'ink', .022)
raw_([(-.13, -.02), (.13, -.02), (.20, -.17), (-.20, -.17)], FZ + .004, 'own'); raw_([(-.09, -.03), (.09, -.03), (.13, -.13), (-.13, -.13)], FZ + .007, 'glow', .8)          # light out of the door
def column(x, y, r=.075, turns=.9, n=6):
    """A shaft that winds like a whelk's spire, gold at foot and head."""
    h = under(x, y) + .02; zs = [(FZ - .02, 1.75), (FZ + .05, 1.7), (FZ + .10, 1.0)] + [(mix(FZ + .16, h - .16, k / 4), .98 if k % 2 else .86) for k in range(5)] + [(h - .10, 1.0), (h - .05, 1.7), (h, 1.9)]
    keep(T(loft([ring((x, y, z), r * k, None, n, phase=turns * 2 * pi * (z / h)) for z, k in zs], (True, True), 0), 'own', 1.2), 2.2)
    for z in (FZ + .10, h - .10): keep(T(loft([ring((x, y, z + dz), r * k, None, 8) for dz, k in ((-.030, 1.0), (-.012, 1.38), (.012, 1.38), (.030, 1.0))], (False, False), 20), 'metal', .8), 1.6)
for s in (-1, 1): column(s * .80, .16); column(s * 1.20, .56, .068); column(s * .80, .62, .07)
for s in (-1, 1):
    sf = scallop(frame((s * .95, .80, FZ - .02), (0, .10, 1), (0, 1, .1)), .67, 5, 2.15, .13, .020, 'field', 'field', 'metal', 3, r0=.16, th=.020, ink=1.5, rimw=.020, edge=.12)

# ------------------------------------------------------------------ the moon bowl on the water, stepping stones, lamps
BZ = .20; BW = V((BWL.x, BWL.y, BZ)); keep(T(loft([ring((BW.x, BW.y, z), r, None, 9) for z, r in ((0, .20), (.035, .205), (.055, .15), (.09, .07), (.15, .06))], (True, True), 0), 'own', 1.1), 2); keep(bowl(BW - UP * .07, .205, .12, 'metal', 10, 1.2), 5)
for s in (-1, 1): keep(leaf([BW + V((s * .10, -.02, -.07)), BW + V((s * .225, -.03, -.02)), BW + V((s * .285, -.03, .11)), BW + V((s * .225, -.03, .26))], [.05, .052, .040, 0], .5, (0, -1, .1), 9, 'metal', .9, 40), 2)          # it lies in a crescent
for x, y, r in ((.62, -.62, .085), (.80, -.44, .075), (.47, -.80, .06), (-.62, -.36, .07)): g = [ring((x, y, z), r * k, r * k * .8, 7, phase=x) for z, k in ((0, 1.1), (.035, 1.), (.045, .85))]; keep(T(loft(g, (True, True), 0), 'stone', .9), 2)
def lamp(x, y, h, s, r=.066):
    """A black iron-dark hook of coral with a pearl of light."""
    P = [(x, y, 0), (x - s * .02, y, h * .45), (x + s * .015, y, h * .85), (x + s * .09, y, h), (x + s * .165, y, h * .90)]; keep(T(tube(P, [.040, .028, .024, .020, .008], 6, 9, smooth=0), 'own', 1.), 1.8); c = V((x + s * .165, y, h * .90 - .10)); o = keep(T(ball(r, c, 1, 8, 6), 'glow', .9), 2); o['freev'] = [.9] * len(o.data.vertices)
    keep(T(loft([ring(c + UP * z, q, None, 6) for z, q in ((r * .55, r * .92), (r * 1.0, r * .60), (r * 1.7, .010))], (True, True), 0), 'metal', .8), 1.6)
lamp(-1.40, -.90, .50, 1); lamp(1.40, -.42, .60, -1)
for p, d, L, w, pal, fk in (((-1.33, -.20, .02), (-.05, 0, 1), .42, .042, 'flesh', ((.40, 1, .60), (.62, -1, .5))), ((1.38, -.16, .02), (.05, .05, 1), .46, .044, 'flesh', ((.38, -1, .60), (.60, 1, .5))), ((-1.36, -.55, .02), (-.1, -.1, 1), .30, .036, 'flesh', ((.45, 1, .6), (.66, -1, .4))), ((.80, -.92, .02), (-.1, -.05, 1), .25, .034, 'flesh', ((.45, -1, .6), (.66, 1, .4))), ((-1.38, .92, .05), (-.05, .02, 1), .55, .044, 'flesh', ((.40, 1, .6), (.62, -1, .5))), ((1.38, .92, .05), (.05, .02, 1), .50, .044, 'flesh', ((.40, -1, .6), (.62, 1, .5)))): coral(p, d, L, w, (0, -1, .15), pal, 1., fk)
for x, y, R_, dx in ((-.98, -.90, .25, -.25), (1.05, -.88, .27, .25)): scallop(frame((x, y, .02), (dx, .35, 1), (dx * .6, -1, .55)), R_, 5, 2.5, .16, .020, 'field' if R_ > .2 else 'own', 'field' if R_ > .2 else 'own', 'metal', 2, r0=.08, rimw=.014, ink=1.1, edge=.12); keep(T(ball(R_ * .17, (x, y - .01, R_ * .13), 1, 6, 4, 0), 'metal', .8), 1.5); detail(F.new[-1])
for x, y, r in ((-1.17, -.93, .040), (.66, -.955, .032), (1.24, -.70, .045), (-1.36, -.30, .045), (1.40, -.05, .04)): keep(T(ball(r, (x, y, r * .8), 1, 7, 4), 'mark', .8), 1.5); detail(F.new[-1])
for P in ([(1.44, -.60), (1.36, -.58), (1.33, -.52)], [(-1.44, -.74), (-1.36, -.72), (-1.30, -.76)]): rib([(V((*q, .008)), UP) for q in P], .008, 'joint', .5, ends=(1, .2))

U.use('worn')
with within(MM):
    for s, x, y in ((1, .62, .10), (-1, .66, .22)):
        leaf([topy(s * x, y - .17, .010), topy(s * (x + .03), y, .012), topy(s * (x - .01), y + .19, .010)], [.002, .016, .001], .4, UP, 0, 'ink', 0)
        for j in (-.08, .02, .12): leaf([topy(s * (x - .055), y + j, .012), topy(s * x, y + j + .01, .018), topy(s * (x + .065), y + j - .01, .012)], [.005, .010, .005], .6, UP, 0, 'mark', .3)
arrow(MM @ topy(-.95, .30, .0), (-.25, -.3, 1), (.2, 0, .3))
U.use('base')
sg = [{'M': frame(MM @ topy(s * .61, .06, .03), (0, -1, 0), (0, -.17, 1)) @ Matrix.Rotation(pi, 4, 'Y') @ Matrix.Diagonal((.42, 1, .42, 1)), 'on': [wing]} for s in (-1, 1)]
U.kit(beacons={'at': tuple(BW + UP * .05), 'k': .72}, embers=[{'at': (0, -.10, FZ), 'k': .01}] if 0 else None, spires={'at': (.02, .90, 2.20), 'r': .30, 'k': .72}, crowns=[{'at': tuple(MM @ top(s * 1.40, .5, -.02)), 'r': .10, 'k': .55} for s in (-1, 1)],
      ridges=[{'pts': [tuple(MM @ top(s * x, .97)) for x in (.62, 1.0)], 'k': .5} for s in (-1, 1)], horns=[{'at': (s * .34, .20, .55), 's': s, 'k': .6} for s in (-1, 1)], sign=sg, arcs=[((0, .9, 2.5), (1.3, .6, 1.6)), ((0, .9, 2.5), (-1.3, .6, 1.6))], no_feet=[])
for o in F.groups['base']:          # the light copy: small things are cut harder than what carries the outline
    if o.get('keep', 1) < 5 and max(o.dimensions) < .55: o['keep'] = min(o.get('keep', 1.), 1.15)
    if sum(len(q.vertices) - 2 for q in o.data.polygons) < 24 and o.get('keep', 1) < 5 and max(o.dimensions) < .16: detail(o)
    if o.get('keep', 1) < 5: o['keep'] = o.get('keep', 1.) * .66
for g, q in F.groups.items():
    if g[0] == 'E' and g.endswith('_0'): keep([o for o in q if o.data.vertices[0].co.z < 1.1], 2.6)
U.finish(light=2850)
