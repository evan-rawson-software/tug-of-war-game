"""Sunspear Terrace, Ink Legend: a sun temple's stairs, and at their top the Sunspear's own frill as big as a roof: nine thorns of bone with leather in the side's colour between them, tilted up at the sun, a copper dish at its hub that burns.
Three terraces of warm sandstone climb to it from between two stone paws; javelins stand racked on the steps, and on the tile beside them straw targets bristle with those that were thrown. Bronze: copper dish, copper coins in the walls."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from dragon_sails import *
from race_orcbeasts_ink import paw
U = InkBuilding('dr_light', ground='dirt'); U.use('base')
for o in F.new: keep(o, 9)
U.palette(skin=('#fff7e2', '#e6d2ab', '#8c6f5a'), stone=('#f0cf98', '#bb8e62', '#573c3a'), own=('#cfa06a', '#8d6047', '#40292d'), hide=('#fbf0d6', '#d6bd98', '#86695a'), bone=('#fdf3dc', '#cdb08e', '#63494a'), wood=('#80573f', '#56372d', '#2a1a1b'), hair=('#ecc765', '#b3803a', '#5b3a28'), dirt=('#a9825f', '#735447', '#33232a'))
CX = -.5; Z1, Z2, Z3 = .27, .54, .84
U.door = V((-.79, -.66, Z1)); U.guard = .80; U.door_r = .11
rg = random.Random(8)
# ------------------------------------------------------------------ three terraces, each on the last, their walls leaning in
class Terrace:
    def __init__(s, w, y0, y1, z0, z1, b=.035, seed=0):
        s.q = (w, y0, y1, z0, z1, b); r = random.Random(seed); j = lambda: r.uniform(-.010, .006); R = lambda k, z: [V((CX + sx * (w / 2 + k) + j() * (z < z1), (y0 - k if sy < 0 else y1 + k * .5) + j() * (z < z1), z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        keep(T(loft([R(b, z0), R(0, z1 - .05)], (False, False), 0), 'stone', 1.3, back=('own', lambda p: p.normal.y < -.7)), 9); keep(T(loft([R(-.02, z1 - .055), R(.022, z1 - .045), R(.022, z1)], (True, True), 0), 'stone', 1.1), 9)
    def M(s, side, a, z):
        """A frame on a wall: side 'l', 'r', 'f', 'b'; a along it, z up."""
        w, y0, y1, z0, z1, b = s.q; t = (z - z0) / (z1 - .05 - z0); k = b * (1 - t) + .004; h = z1 - .05 - z0
        if side in 'lr': d = -1 if side == 'l' else 1; return frame((CX + d * (w / 2 + k), a, z), (-d * b, 0, h), (d, 0, b / h))
        return frame((CX + a, y0 - k if side == 'f' else y1 + k * .5, z), (0, b if side == 'f' else -b * .5, h), (0, -1 if side == 'f' else 1, b / h))
TA = Terrace(.90, -.94, 1.455, 0, Z1, .04, 1); TB = Terrace(.80, -.16, 1.44, Z1, Z2, .035, 2); TC = Terrace(.68, .56, 1.42, Z2, Z3, .035, 3)
PR = [(-1.462, .012)]            # the line of the steps, for the runner
def stair(w0, w1, y0, y1, z0, z1, n):
    for i in range(n):
        a = i / n; w = mix(w0, w1, a); y = mix(y0, y1, a); z = z0 + (z1 - z0) * a; h = (z1 - z0) / n; q = [(-w / 2, z), (w / 2, z), (w / 2, z + h), (-w / 2, z + h)]
        keep(T(loft([[V((CX + x, yy, zz)) for x, zz in q] for yy in (y, y1 + .02)], (True, True), 0), 'stone', 1., back=('own', lambda p: p.normal.y < -.7)), 9); keep(dec(frame((CX, y, z), UP, (0, -1, 0)), [(-w / 2, 0), (w / 2, 0), (w / 2, .014), (-w / 2, .014)], 'ink', .004), 9)
        PR.extend([(y, z), (y, z + h)])
stair(.50, .44, -1.43, -.95, 0, Z1, 3); PR.append((-.52, Z1)); stair(.42, .36, -.50, -.17, Z1, Z2, 3); PR.append((.20, Z2)); stair(.34, .28, .22, .55, Z2, Z3, 3); PR.append((.92, Z3))
RUN = PR[3:]; RUN[0] = (RUN[0][0], RUN[0][1] - .03)          # a runner in the side's colour, from the dish down to the first flight
for x0, x1, pal, o in ((-.090, .090, 'field', .012), (-.116, -.090, 'hide', .013), (.090, .116, 'hide', .013)):
    vs = [V((CX + x, y - o, z + o)) for y, z in RUN for x in (x0, x1)]; keep(raw(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(RUN) - 1)], pal, 0., 0., V((0, -.7, 1))), 9)
for (y, z), (y1, z1) in zip(RUN, RUN[1:]):
    if y == y1: keep(raw([V((CX + x, yy - .0145, zz + .0145)) for x, yy, zz in ((-.115, y, z), (.115, y, z), (.115, y, z + .030), (.055, y, z + .040), (-.02, y, z + .026), (-.115, y, z + .034))], [tuple(range(6))], 'ink', 0., 0., V((0, -1, 0))), 9)          # black under each step
    if y == y1: keep(raw([V((CX + x, y - .0142 + a, z1 + .0142 + b)) for x, a, b in ((-.115, 0, -.004), (.115, 0, -.004), (.115, .004, .003), (-.115, .004, .003))], [(0, 1, 2, 3)], 'ink', 0., 0., V((0, -1, 1))), 9)
y, z = RUN[0]; keep(raw([V((CX + x, y - .013, z + zz)) for x, zz in ((-.116, .03), (.116, .03), (.09, -.012), (0, -.045), (-.09, -.012))], [tuple(range(5))], 'hide', 0., 0., V((0, -1, 0))), 9)
for z, pts in ((Z1, (((-.90, -.82), (-.74, -.80), (-.70, -.86)), ((-.92, -.40), (-.80, -.38), (-.78, -.24)), ((-.30, -.84), (-.16, -.82)), ((-.24, -.36), (-.10, -.34)))), (Z2, (((-.86, -.02), (-.74, .0), (-.71, -.10)), ((-.30, .03), (-.16, .01)), ((-.86, .42), (-.74, .43)))), (Z3, (((-.80, .74), (-.70, .72), (-.66, .84)), ((-.36, .78), (-.22, .76)), ((-.80, 1.22), (-.66, 1.24))))):
    for q in pts: detail(rib([(V((x, y, z + .004)), UP) for x, y in q], .007, 'joint', .5))
def lap(tr, side, a0, a1, n, L=.13):
    """Lapping scales in the side's colour hung under the lip of a terrace."""
    z = tr.q[4] - .045; fr = [tr.M(side, mix(a0, a1, i / (2 * n)), z) for i in range(2 * n + 1)]
    for r in (1, 0): o = keep(sheet(lambda u, v: fr[int(round(u * 2 * n))] @ V((0, -.012 - .020 * v - .012 * (1 - r), -L * (.62 + .42 * r) * v * (1 - (.42 if (int(round(u * 2 * n)) + r) % 2 == 0 else 0)))), 2 * n, 1, .012, 'field', 'ink', 1.1, 24, ref=(CX, .4, z)), 4); o['freev'] = [0.] * len(o.data.vertices)
    detail(o)          # (the upper row: the light copy has the longer one)
for sd in 'lr': lap(TB, sd, -.13, 1.41, 9); lap(TC, sd, .58, 1.40, 5, .15)
lap(TC, 'b', -.32, .32, 4, .15); lap(TB, 'b', -.38, .38, 5)
for w, (y0, y1, z0, z1) in ((.215, (-.40, -.12, Z1, Z2)), (.175, (.34, .60, Z2, Z3))):        # cheeks beside the upper flights
    for s in (-1, 1): keep(T(loft([[V((CX + s * w + x, y, z)) for x, z in ((-.032, z0), (.032, z0), (.024, h), (-.024, h))] for y, h in ((y0, z0 + .13), (y0 + .06, z0 + .15), (y1, z1 + .07))], (True, True), 0), 'own', .9), 2)
# ------------------------------------------------------------------ two paws of the same stone, laid either side of the first flight
for s in (-1, 1):
    n0 = len(F.new); paw((CX + s * .365, -1.10, .17), .125, .30, 'own', 3, 'bone', yaw=s * .04, back=.20); 
    for o in F.new[n0:]: o.pop('detail') if 'detail' in o else None
    keep(leaf([V((CX + s * .365, -.92, .25)), V((CX + s * .365, -1.05, .30)), V((CX + s * .365, -1.10, .42))], [.07, .055, 0], .7, (s, 0, 0), 0, 'own', .9), 1.5)
# ------------------------------------------------------------------ copper coins in the walls, light in their square holes; joints
def sun_coin(M, r, lit=True):
    p = M @ V((0, -.012, 0)); n = M.to_3x3() @ V((0, -1, 0)); K = coin(p, n, r, M.to_3x3() @ UP, 'metal', .8, True)
    if lit: on(K, raw([V((x * r, -.13 * r - .006, z * r)) for x, z in ((-.17, 0), (0, -.17), (.17, 0), (0, .17))], [(0, 1, 2, 3)], 'glow', 0., .4, (0, -1, 0)))
for tr, side, a, z, r in ((TA, 'l', -.30, .125, .085), (TA, 'l', .70, .125, .085), (TA, 'l', .22, .125, .085), (TA, 'r', -.10, .125, .085), (TA, 'r', .80, .125, .085), (TA, 'r', .35, .125, .085)): sun_coin(tr.M(side, a, z), r)
sun_coin(frame((CX, 1.475, .22), UP, (0, 1, 0)), .19)
for k, (tr, side, rows) in enumerate(((TA, 'l', [(-.75, -.45, .08), (-.12, .08, .14), (.95, 1.35, .07)]), (TB, 'l', [(-.05, .20, .10), (.60, .95, .16), (1.1, 1.35, .08)]), (TC, 'l', [(.62, .84, .14)]), (TA, 'r', [(-.40, -.22, .14), (.02, .22, .08), (1.0, 1.35, .14)]), (TB, 'r', [(-.05, .22, .15), (.60, 1.0, .09)]), (TC, 'r', [(.62, .84, .10), (1.18, 1.36, .16)]),
      (TA, 'b', [(-.38, -.24, .10), (.24, .40, .14)]), (TB, 'b', [(-.36, -.24, .12), (.22, .34, .08)]), (TC, 'b', [(-.25, .20, .15)]), (TA, 'f', [(-.42, -.28, .13), (.27, .42, .10)]), (TB, 'f', [(-.36, -.25, .14), (.24, .36, .1)]))):
    n0 = len(F.new)
    for a0, a1, z in rows:
        M = tr.M(side, (a0 + a1) / 2, tr.q[3] + z); h = (a1 - a0) / 2; wallstones(M, [(-h, h, 0)], k * 7 + int(z * 99))
    detail(F.new[n0:])
# horns at the corners of the terraces
for s in (-1, 1):
    for tr, y, L in ((TA, -.90, .8), (TB, -.12, .75), (TC, .60, .9)):
        w, z = tr.q[0] / 2, tr.q[4]; b = V((CX + s * (w - .035), y, z - .02)); D.horn([b, b + V((s * .030, -.05, .13)) * L, b + V((s * .020, -.03, .27)) * L, b + V((-s * .03, .05, .40)) * L], .044 * L + .008, 'bone', 3, 9, (0, -1, 0), .9, None, 6); keep(F.new[-1], 1.4)
        T(loft([ring(b + UP * zz, r * L, None, 6) for zz, r in ((.0, .062), (.045, .058), (.055, .040))], (True, True), 0), 'metal', .7)
# ------------------------------------------------------------------ the frill
TN = .64; HB = V((CX, .98, 1.30)); FN = V((0, -C(TN), S(TN))); FU = V((0, S(TN), C(TN))); NR = 9; RA = [math.radians(-126 + 31.5 * i) for i in range(NR)]
def RL(i): a = RA[i]; return min((.86, .76)[i % 2] * (1 - .16 * abs(a) / 2.2), .650 / max(.01, abs(S(a))))
RY = [ray3(HB, FU * C(a) + XX * S(a) - FN * .06, RL(i), FN * -.05) for i, a in enumerate(RA)]
WEB = [leather(RY[i], RY[i + 1], .90, .17, FN * -.05, nu=4, ref=HB + FN * 3, t0=.12, pal='skin', hem='field') for i in range(NR - 1)]
for o, _ in WEB: keep(o, 3.6)
for i, f in enumerate(RY): thorn_(lambda t, f=f: f(t) + FN * .012, (.038, .032)[i % 2], up=FN, k=1.6, t0=.10)
# its hub: a dish of copper; the mast, and the bones that prop it from behind
HM_ = frame(HB + FN * .03, FU, FN)
on(HM_, keep(T(loft([ring((0, y, 0), r, r, 14, 2, XX, UP) for y, r in ((.05, .10), (.02, .205), (-.05, .235), (-.075, .225), (-.045, .175), (-.015, .09))], (True, True), 25), 'metal', 1.1), 3))
on(HM_, raw([V((S(2 * pi * i / 12) * .125, -.040, C(2 * pi * i / 12) * .125)) for i in range(12)] + [V((0, -.018, 0))], [(i, (i + 1) % 12, 12) for i in range(12)], 'glow', 0., [.2] * 12 + [1.], (0, -1, 0)))
for i in range(NR + 3): a = 2 * pi * i / (NR + 3); d = V((S(a), 0, C(a))); on(HM_, (keep if i % 2 == 0 else lambda o, k: detail(o))(leaf([d * .215 + V((0, -.03, 0)), d * .255 + V((0, -.03, 0)), d * (.345 if i % 2 == 0 else .30) + V((0, -.02, 0))], [.030, .032, 0], .4, (0, -1, 0), 0, 'metal', .6), 1))
keep(D.sweep([V((CX, 1.10, Z3 - .02)), V((CX, 1.13, Z3 + .20)), HB - FN * .05], [.085, .062, .075], 'bone', (0, 1, 0), .3, 7, 1.1, 30, 5), 1.6)
for s in (-1, 1): keep(D.sweep([V((CX + s * .27, 1.33, Z3 - .02)), V((CX + s * .25, 1.40, Z3 + .22)), RY[4 + s * 2](.42) - FN * .05], [.046, .038, .022], 'bone', (0, 1, 0), .3, 6, .9, 30, 6), 1.4)
for z, r in ((Z3, .125), (Z3 + .05, .105)): T(loft([ring((CX, 1.10, z + q), r * k, None, 8) for q, k in ((0, 1), (.045, .96))], (True, True), 0), 'own' if z == Z3 else 'metal', .8)
# ------------------------------------------------------------------ javelins
def javelin(b, d, L, k=1., deep=0., rag=False):
    """A Sunspear's spear from its butt b along d; deep: how much of its head has gone into something."""
    b, d = V(b), V(d).normalized(); t = b + d * L; X = d.cross(V((0, 0, 1) if abs(d.z) < .9 else (0, 1, 0))).normalized(); keep(T(tube([b, t], [.013 * k, .012 * k], 5, 2, smooth=0), 'wood', .6), 1.5)
    keep(leaf([t - d * .02, t + d * .05 * k, t + d * (.17 * k - deep)], [.012, .034 * k, 0 if not deep else .012], .45, (0, -1, .3) if abs(d.y) < .9 else (1, 0, .3), 0, 'metal', .7), 3); detail(T(ball(.024 * k, t - d * .025, 1, 5, 3, 0), 'metal', .5))
    if deep: detail(F.new[-2:])
    if rag: keep(leaf([t - d * .06, t - d * .10 + WIND.normalized() * .10 - UP * .01, t - d * .13 + WIND.normalized() * .24 - UP * .05], [.030, .034, 0], .25, (0, -1, .3), 4, 'field', .7), 2)
for s in (-1, 1):         # a rack on the second terrace either side
    x = CX + s * .335; ya, yb = .12, .46
    for y in (ya, yb): beam((x, y, Z2), (x, y, Z2 + .24), .020, 'wood', .7, 5)
    beam((x, ya - .04, Z2 + .22), (x, yb + .04, Z2 + .22), .016, 'wood', .7, 5)
    for i in range(3): y = mix(ya + .04, yb - .04, i / 2); javelin((x - s * .05, y, Z2), (s * .10, rg.uniform(-.06, .06), 1), .42 + .05 * (i % 2), 1., 0., i == (0 if s < 0 else 2))
JB = V((CX + .32, -.62, Z1)); T(loft([ring(JB + UP * z, r, None, 7) for z, r in ((0, .055), (.08, .085), (.17, .075), (.19, .085))], (True, True), 0), 'own', .9, back=('ink', lambda p: p.normal.z > .8))         # a jar of them on the first
for i, (dx, dy, L) in enumerate(((-.12, .05, .42), (.10, -.02, .50), (.02, .16, .46))): javelin(JB + UP * .05, (dx, dy, 1), L, 1., 0., i == 1)
# ------------------------------------------------------------------ the range: straw targets, a sail behind them that stops what misses
def target(c, n, r, legs=True):
    n = V(n).normalized(); M = frame(c, UP, n); on(M, keep(T(loft([ring((0, y, 0), q, q, 11, 2, XX, UP) for y, q in ((.07, r * .90), (.05, r), (-.035, r), (-.055, r * .90))], (True, True), 0), 'hair', 1.1), 2)); q = lambda k, y: [V((S(2 * pi * i / 11) * r * k, -y, C(2 * pi * i / 11) * r * k)) for i in range(11)]
    for k, y, pal in ((.74, .058, 'field'), (.46, .062, 'hide'), (.20, .066, 'metal')): on(M, raw(q(k, y), [tuple(range(11))], pal, 0., 0., (0, -1, 0)))
    if legs:
        for s in (-1, 1): a = M @ V((s * r * .55, .06, r * .55)); e = M @ V((s * r * .95, .02, 0)); beam((e.x, e.y, 0), a, .020, 'wood', .7, 5)
        a = M @ V((0, .08, r * .5)); e = M @ V((0, .34, 0)); beam((e.x, e.y, 0), a, .018, 'wood', .7, 5)
    return M
A1, A2 = V((.70, -.98, .33)), V((.30, -.74, .27)); N1, N2 = V((-.62, -.72, .28)), V((-.30, -.90, .30)); M1 = target(A1, N1, .235); M2 = target(A2, N2, .165)
for M, x, z, dx, dz, L in ((M1, .02, .03, .10, .25, .34), (M1, -.10, -.09, -.14, .16, .30), (M1, .13, .10, .22, .36, .32), (M2, -.02, .02, -.10, .30, .32), (M2, .08, -.07, .16, .2, .28)): t = M @ V((x, -.05, z)); d = (M.to_3x3() @ V((dx, -1, dz))).normalized(); javelin(t + d * L, -d, L - .045, 1., .09)
javelin((.40, -1.28, .30), (.35, .10, -1), .24, 1., .09)          # one that fell short
for x, y, h in ((.07, -.56, .90), (.95, -.56, .87)): keep(D.sweep([(x, y, 0), (x + .02, y + .01, h * .6), (x, y - .03, h)], [.032, .028, .010], 'bone', (0, -1, 0), .3, 6, .9, 30), 1.4)
bk = spline([V((.07, -.57, .80)), V((.32, -.55, .70)), V((.51, -.55, .82)), V((.72, -.55, .69)), V((.95, -.57, .77))], 13)
def aw(u, v): q = u * 12; i = min(11, int(q)); p = bk[i].lerp(bk[i + 1], q - i); return p + V((.05 * v * v, -.045 * v + .022 * S(u * 9 + v * 2) * v, -(.62 - .16 * abs(S(u * pi * 2.)) ) * v * (p.z / .8)))
aws = keep(sheet(aw, 12, 4, .014, 'skin', 'skin', 1.4, 40, ref=(.5, 3, .4)), 3); hem_(aws, 'field', .74); aws['freev'] = [0.] * len(aws.data.vertices)
beam((.51, -.518, 0), (.51, -.530, .88), .024, 'wood', .8, 5)
# ------------------------------------------------------------------ odds
for x, y, rx, ry, h, sd in ((-.10, .30, .05, .16, .04, 3), (.12, -1.0, .06, .09, .04, 6), (-.93, .30, .03, .12, .04, 7)): drift(x, y, rx, ry, h, 0, 7, sd)
for x, y, L, a in ((.20, -1.20, .10, .4), (.62, -1.30, .12, 1.1), (.48, -.98, .09, 2.2), (.85, -1.12, .10, .1)): detail(leaf([V((x - C(a) * L, y - S(a) * L, .012)), V((x, y, .018)), V((x + C(a) * L, y + S(a) * L, .012))], [.004, .012, .004], .5, UP, 0, 'hair', .4))
# ------------------------------------------------------------------ worn
U.use('worn')
for i, u in ((2, .5), (5, .4)): c = WEB[i][1](u, .62); d = (RY[i](1) - HB).normalized(); [leaf([c + FN * y + d * .13, c + FN * y + XX * .02, c + FN * y - d * .12], [0, .040, 0], .1, FN * (1 if y > 0 else -1), 0, 'ink', 0) for y in (.020, -.028)]
for tr, side, a in ((TA, 'l', .2), (TB, 'l', 1.0), (TA, 'r', .35), (TA, 'f', .33)): M = tr.M(side, a, tr.q[3] + .02); rib([(M @ V((x, -.006, z)), M.to_3x3() @ V((0, -1, 0))) for x, z in ((0, 0), (.03, .06), (-.01, .11), (.03, .19))], .014, 'ink')
U.use('base')
# ------------------------------------------------------------------ kits; its own light runs out along the thorns
BC = {'M': frame(HB + FN * .11 - FU * .10, FU + FN * .35, FN + UP * .2) @ Matrix.Diagonal((.66, .66, .66, 1))}
KIT = dict(spires={'M': frame(HB - FN * .03, FU, FN) @ Matrix.Diagonal((.62, .62, .62, 1)), 'r': .30}, ridges=[{'pts': [V((CX + s * .40, y, Z2)) for y in (.75, 1.0, 1.28)], 'k': .45, 'yaw': 1.57} for s in (-1, 1)],
      horns=[{'at': (CX + s * .24, -.44, Z1 + .10), 's': s, 'k': .6} for s in (-1, 1)], sign={'M': frame(aw(.27, .40) + V((0, -.02, 0)), UP, (0, -1, .1)) @ Matrix.Diagonal((.34, .34, .34, 1)), 'on': [aws]}, no_feet=[(CX, -1.45), (.88, -1.38)])
if U.element != 'Light' or 'INK_QUICK' not in os.environ: U.kit(beacons=BC, skip=('Light',), **KIT)
U.kit(only=['Light'], **KIT)          # its light is no fan in the dish: a ring of rays lies round it, flat on the frill, and the thorns go on as rays
for g, n, r0, L, w, a in (('E_Light_0', 16, .225, .17, .032, 0.), ('E_Light_1', 16, .235, .29, .028, pi / 16)): U.use(g); kits.sun(HB + FN * .045, n, r0, L, w, FN, FU, a, a + 2 * pi, .60, full=True)
for i, a in enumerate(RA):
    d = (RY[i](1) - RY[i](.8)).normalized()
    if i % 2 == 0: U.use('E_Light_0'); keep(kits.wedge(RY[i](.78) + FN * .02, d, .30 if 1 < i < 7 else .20, .042, FN), 2)
    else: U.use('E_Light_1'); keep(kits.wedge(RY[i](.78) + FN * .02, d, .30 if 1 < i < 7 else .20, .038, FN), 2)
press(U)
weigh_(1580); U.finish(light=1580)
