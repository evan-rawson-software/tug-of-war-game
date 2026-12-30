"""The Masked House, Ink Legend: a tall crooked town house got up as its master. A giant gold half mask hangs over the door, both its eyes lit; the black roof is edged with gold like his hat;
a cloak is thrown over the roof's right shoulder and blows out behind; a sash is knotted round the waist, and from the left shoulder a rapier as long as the house is wide salutes over the wing.
Every shutter is closed but one. A sword holds an invitation to the door."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_humans import *
U = InkBuilding('n_corvin'); U.guard = 1.1; U.door_r = .15; U.use('base')
U.palette(own=('#5b5468', '#332d40', '#14101b'), ownD=('#4a3c44', '#281f2a', '#100b12'), wood=('#6f4b3d', '#452e2d', '#1f1419'), stone=('#cfc6cf', '#8f86a0', '#3c3452'))
U.door = V((.17, -1.12, 0)); FR_ = V((0, -1, 0))
class Floor:
    """A storey: a leaning box from (x0, x1, y0, y1) at z0 to the same at z1. Faces: 0 front, 1 right, 2 back, 3 left; u runs to the right as one looks at the face, t up."""
    def __init__(s, z0, a, z1, b): s.z0, s.z1, s.a, s.b = z0, z1, a, b
    def c(s, i, t): q = [mix(p, r, t) for p, r in zip(s.a, s.b)]; x, y = ((0, 2), (1, 2), (1, 3), (0, 3))[i % 4]; return V((q[x], q[y], mix(s.z0, s.z1, t)))
    def n(s, f): return (s.c(f + 1, 0) - s.c(f, 0)).cross(s.c(f, 1) - s.c(f, 0)).normalized()
    def p(s, f, u, t, o=0.): return s.c(f, t).lerp(s.c(f + 1, t), u) + s.n(f) * o
    def M(s, f, u, t): n = s.n(f); return frame(s.p(f, u, t), UP - n * n.z, n)
    def skin(s, pal='plate', ink=1.3, foot=0.):
        rs = [[s.c(i, t) for i in range(4)] for t in (0, 1)]
        if foot: k = [V((-1, -1, 0)), V((1, -1, 0)), V((1, 1, 0)), V((-1, 1, 0))]; rs = [[p + d * foot for p, d in zip(rs[0], k)], [s.c(i, .28) for i in range(4)], rs[1]]
        return keep(T(loft(rs, (True, True), 0), pal, ink), 3)
    def bd(s, f, a, b, w=.026, pal='wood', ink=.5):       # a timber; the light copy has only its two seen sides
        a, b = s.p(f, *a, .012), s.p(f, *b, .012); n = s.n(f); c = (b - a).cross(n).normalized() * w; h = n * w * .5; raw([a - c, a + h, a + c, b - c, b + h, b + c], [(0, 1, 4, 3), (1, 2, 5, 4)], pal, 0., 0., n); return detail(board(a, b, w, n, pal, ink, .55))
    def jetty(s, h=.075, o=.03, faces=(0, 1, 2, 3)):       # the beam its floor lies on, heads of joists under it
        rs = [[s.c(i, 0) + d * k + UP * z for i, d in enumerate((V((-1, -1, 0)), V((1, -1, 0)), V((1, 1, 0)), V((-1, 1, 0))))] for z, k in ((-.045, .004), (-.035, o), (h - .035, o), (h - .02, .004))]
        return T(loft(rs, (True, True), 0), 'wood', .9)
def shutters(M, w, h, lit=False, pal='ownD', strap='metal'):
    """A pair of closed shutters in a black reveal. lit: they stand a hand's breadth open on the light."""
    n = M.to_3x3() @ FR_; dec(M, [(-w - .028, -.03), (w + .028, -.03), (w + .028, h + .035), (-w - .028, h + .035)], 'ink', .006)
    if lit: dec(M, [(-w, 0), (w, 0), (w, h), (-w, h)], 'glow', .010, [.6, .6, 1, 1])
    for s in (-1, 1):
        g = (.032 if lit else .005); a, b = (g, w); f = lambda x, y, z: M @ V((s * x, y - (.030 * (1 - (x - a) / (b - a)) if lit else 0), z))
        raw([f(x, -.022, z) for x, z in ((a, 0), (b, 0), (b, h), (a, h))], [(0, 1, 2, 3)], pal, 0., 0., n); detail(T(loft([[f(x, y, z) for x, z in ((a, 0), (b, 0), (b, h), (a, h))] for y in (-.012, -.030)], (True, True), 0), pal, .6))      # the light copy keeps the flat one
        for z in (.20, .76): leaf([f(b, -.036, h * z), f(mix(a, b, .1), -.036, h * z)], [.013, .009], .35, n, 0, strap, .3)
        if lit: [raw([f(x, -.034, z) for x, z in ((mix(a, b, .28), h * z0), (mix(a, b, .72), h * z0), (mix(a, b, .72), h * (z0 + .07)), (mix(a, b, .28), h * (z0 + .07)))], [(0, 1, 2, 3)], 'glow', 0., 1., n) for z0 in (.36, .50, .62)]
        else: dec(M @ Matrix.Translation((s * (a + b) / 2, -.026, h * .50)), [(0, -.030), (.012, 0), (0, .030), (-.012, 0)], 'ink', .008)
# ------------------------------------------------------------------ the house: stone below, two storeys of plaster and black timber, each pushed out over the last and leaning its own way
F0 = Floor(0, (.10, .86, -.46, .74), .74, (.14, .86, -.44, .72)); F1 = Floor(.74, (.09, .89, -.53, .77), 1.36, (-.03, .78, -.55, .78)); F2 = Floor(1.36, (-.06, .80, -.62, .82), 2.03, (.07, .93, -.60, .80))
F0.skin(foot=.035); F1.skin(); F2.skin(); F1.jetty(.05, .012); F2.jetty(.07, .03)
for f, rows in ((0, [(.06, .26, .30), (.74, .95, .55)]), (1, [(.05, .24, .62), (.42, .66, .26), (.76, .95, .70)]), (3, [(.70, .93, .5)])):
    for u0, u1, t in rows: q = lambda u, t_, f=f: (F0.p(f, u, t_, .005), F0.n(f)); rib([q(u0, t), q((u0 + u1) / 2, t + .02), q(u1, t)], .007, 'joint', .5); rib([q(mix(u0, u1, .35), t), q(mix(u0, u1, .37), t - .14)], .006, 'joint', .5, ends=(1, .2)); rib([q(mix(u0, u1, .7), t + .01), q(mix(u0, u1, .69), t + .15)], .006, 'joint', .5, ends=(1, .2))
for x, y, d in ((.86, -.45, (1, -.6, 0)), (.86, .70, (1, .2, 0))): fin3((x, y, 0), d, .085, .66, .055)
for Fl in (F1, F2):
    for f in (0, 1, 2, 3):
        for u in (.02, .98): Fl.bd(f, (u, 0), (u, 1), .034)
        Fl.bd(f, (0, .96), (1, .96), .030)
# front: under the short side of the mask the other half of his mouth: a smile up at one end
SM_ = [F1.p(0, u, t, .014) for u, t in ((.045, .86), (.13, .58), (.30, .40), (.52, .36))]; keep(leaf(SM_, [.006, .050, .052, .03], .3, F1.n(0), 11, 'ink', .4), 9); leaf([p + V((0, -.012, .004)) for p in SM_], [.0, .016, .020, .012], .3, F1.n(0), 11, 'mark', 0)
leaf([F1.p(0, u, t, .014) for u, t in ((.09, .98), (.03, .84), (.055, .66))], [.0, .015, 0], .4, F1.n(0), 7, 'ink', 0)
# right side, mostly under the cloak
for Fl in (F1, F2): [Fl.bd(1, (u, 0), (u, 1), .024) for u in (.26, .50, .74)]; Fl.bd(1, (.04, .08), (.24, .92), .022); Fl.bd(1, (.96, .08), (.76, .92), .022)
shutters(F0.M(1, .30, .34), .085, .26); shutters(F0.M(1, .68, .34), .085, .26); shutters(F1.M(1, .62, .20), .085, .30); shutters(F1.M(1, .14, .2), .075, .30)
# left side above the wing, and the back
for u in (.30, .70): F2.bd(3, (u, 0), (u, 1), .024); F2.bd(2, (u, 0), (u, 1), .024)
shutters(F2.M(3, .50, .26), .10, .34); shutters(F2.M(3, .84, .30), .075, .30); shutters(F2.M(2, .5, .30), .12, .34); F2.bd(3, (.04, .92), (.28, .08), .022)
# ------------------------------------------------------------------ the roof: black, a blade with a bent back, its corners turned up like the brim of a hat, edged with gold
Y0, Y1, EZ, RZ = -.66, .88, 1.93, 2.66
def RP(sd, t, v, dn=0.):
    # lopsided: a steep hollow slope on the left, a longer, flatter one on the right, so that the cloak on it catches the light
    e = 2 * t - 1; w = abs(e) ** 4; hw = .515 + .040 * w; cx = .470 + (.050 * S(t * 5.2 - .2) - .13 - .09 * max(0, -e) ** 3) * (1 - v); y = mix(Y0, Y1, t) + (-.10 if e < 0 else .06) * abs(e) ** 3 * (1 - v) - (.07 if e < 0 else -.03) * w * v ** 2
    return V((cx + sd * hw * v ** .92, y, mix(RZ + (.40 if e < 0 else .10) * abs(e) ** 2.0, EZ + (.135 - .06 * (sd > 0)) * w + (.15 if sd > 0 else -.05), v ** (1.02 if sd > 0 else .70)) - dn))
NT = 8; VV = (0, .22, .52, .82, 1.)
keep(T(loft([[RP(-1, t, v) for v in VV[::-1]] + [RP(1, t, v) for v in VV[1:]] + [RP(1, t, v, th) for v, th in ((1, .04), (.5, .07), (0, .10))] + [RP(-1, t, v, th) for v, th in ((.5, .07), (1, .04))] for t in [i / NT for i in range(NT + 1)]], (True, True), 32), 'own', 1.7, back=('ink', lambda p: p.normal.z < -.05 or len(p.vertices) > 4)), 9)
def RS(sd):
    def fn(t, v):
        p = RP(sd, t, v); a = RP(sd, min(t + .02, 1), v) - RP(sd, max(t - .02, 0), v); b = RP(sd, t, min(v + .05, 1)) - RP(sd, t, max(v - .05, 0)); n = a.cross(b); return p, (n if n.z > 0 else -n).normalized()
    return fn
for t, yy in ((0, -1), (1, 1)):         # the gables, plaster between timbers, and the gold edge
    G = [RP(-1, t, v) for v in (.90, .5, .2)] + [RP(1, t, v) for v in (0, .2, .5, .90)]; y = (-.60 if t == 0 else .80); g = [V((mix(.465, p.x, .95), y, p.z - .10)) for p in G]; keep(raw(g, [tuple(range(len(g)))], 'plate', .8, 0., V((0, yy, 0))), 9)
    for sd in (-1, 1): keep(leaf([RP(sd, t, v) + V((0, yy * .012, .004)) for v in (0, .22, .52, .82, 1.)], [.030, .036, .034, .032, .024], .8, V((sd * -.25, yy, .5)), 0, 'metal', .9), 3); leaf([RP(sd, i / 8, 1.) + V((sd * .010, 0, -.012)) for i in range(9)], [.024] * 9, .8, (sd, 0, .5), 0, 'metal', .6)
leaf([RP(1, i / 10, 0) + UP * .012 for i in range(11)], [.024] * 11, 1., UP, 0, 'metal', .8)
GM = lambda x, z: V((.40 + x - .16 * (z - 2.12) / .7, -.612, z)); board(GM(-.38, 2.10), GM(.48, 2.15), .030, FR_); board(GM(0, 2.12), GM(0, 2.80), .024, FR_); shutters(frame(GM(0, 2.20) + V((0, -.012, 0)), UP, FR_), .080, .27)
for s in (-1, 1): board(GM(s * .32 + .02, 2.14), GM(s * .13, 2.52), .024, FR_)
pk = RP(1, 0, 0); keep(T(loft([ring(pk + V((0, .03, .0)) + V((0, -.20, 1)) * z, r, None, 6) for z, r in ((-.06, .035), (-.01, .055), (.03, .05), (.06, .025), (.09, .036), (.25, .0))], (True, True), 20), 'metal', .9), 3)
tiles(RS(-1), [(.10, .40), (.20, .68), (.33, .30), (.45, .58), (.58, .34), (.70, .66), (.82, .40), (.92, .66)], .009, .20); tiles(RS(1), [(.93, .45), (.96, .7)], .009, .2)
# ------------------------------------------------------------------ the mask: a brow, two slits, a nose; on his left it goes down to the jaw
MX = Matrix.Translation((.445, -.665, 1.68)) @ Euler((-.13, -.09, 0)).to_matrix().to_4x4(); KX, KY, KZ = 5.35, 2.35, 5.7
def mr(a, z):
    e = math.exp(-(a / .20) ** 2); j = 1 - .34 * sm(-.045, -.135, z); ns = .062 * e * sm(.040, -.034, z) * (1 - .9 * sm(-.042, -.075, z)); bw = .012 * math.exp(-((z - .040) / .014) ** 2) * (1 - e); return MX @ V((S(a) * .094 * j * KX, (-C(a) * .104 * (1 - .10 * sm(-.045, -.135, z)) - ns - bw) * KY, z * KZ))
MB = lambda a: mix(mix(-.036, -.026, sm(-.5, -1.2, a)), mix(-.066, -.124, sm(.25, .75, a)), sm(.02, .30, a)) + .075 * sm(.85, 1.45, a)
MT = lambda a: .058 + .020 * abs(a) ** 1.5 - .010 * math.exp(-(a / .25) ** 2)
def msk(u, v): a = mix(-1.52, 1.52, u); return mr(a, mix(MT(a), MB(a), v))
MN = lambda a: (MX.to_3x3() @ V((S(a) * .8, -C(a), 0))).normalized()
keep(sheet(msk, 26, 6, .035, 'metal', 'ink', 1.7, 34, ref=MX @ V((0, .3, -.1))), 1.9)
em = lambda a, z, l=.02: mr(a, z) + MN(a) * l
for s in (-1, 1):
    N = MN(s * .5); keep(leaf([em(s * .17, -.016), em(s * .50, -.004, .03), em(s * 1.08, .032)], [.02, .125, .004], .16, N, 9, 'ink', 0), 9); keep(leaf([em(s * .27, -.010, .045), em(s * .53, -.002, .055), em(s * .90, .019, .05)], [.004, .064, .004], .2, N, 9, 'glow', 0), 9)
    keep(leaf([em(s * .07, .008, .03), em(s * .45, .034, .05), em(s * 1.02, .066, .04), em(s * 1.46, .100, .03)], [.02, .055, .055, 0], .6, N, 7, 'metal', .7, 40), 9)
keep(leaf([em(.24, -.080, .03), em(.48, -.088, .035), em(.86, -.108, .03)], [.004, .034, .004], .3, MN(.5), 7, 'ink', 0), 9)       # the gold half's own mouth, turned down
leaf([em(.44, -.036, .03), em(.60, -.056, .03), em(.58, -.074, .03)], [.004, .022, 0], .3, MN(.6), 6, 'ink', 0)
# ------------------------------------------------------------------ the cloak: over the ridge, down the right slope and the wall, one long corner blown back
def ck(u, v):
    """u: front .. back; v: 0 on the left slope over the ridge, .12 the ridge, .46 the eave, 1 the hem."""
    t = mix(.16 + .10 * max(0, .46 - v), .97, u); fold = S(u * pi * 3.6 + .9 + .9 * v)
    if v < .12: k = 1 - v / .12; q, n = RS(-1)(t, .30 * k * (1 + .40 * S(u * 9))); return q + n * .045 + UP * .03 * (1 - k)
    if v < .46: k = (v - .12) / .34; q, n = RS(1)(t, k * 1.0); return q + n * (.045 + .040 * fold * k) + UP * .03 * max(0, 1 - 6 * k)
    k = (v - .46) / .54; q, n = RS(1)(t, 1.0); L = mix(.42, 1.36, sm(.0, .80, u)) - .34 * sm(.72, 1., u) + .05 * fold; o = .070 + .052 * fold * (.55 + .45 * k)
    return V((min(q.x + o - .03 * k, 1.15), q.y + (.10 + .52 * u * u) * k ** 1.5 + .03 * fold * k, q.z - L * k + .10 * u * S(k * pi)))
VS = [0, .06, .12, .18, .32, .46, .54, .68, .84, 1.]
vv = lambda v: VS[min(len(VS) - 1, int(round(v * (len(VS) - 1))))]
cloak = keep(sheet(lambda u, v: ck(u, vv(v)), 14, len(VS) - 1, .020, 'field', 'ink', 1.7, 36, ref=(.2, .3, 1.2)), 9)
for i in range(4): u = (.08, .34, .62, .88)[i]; lay([cloak], [ck(clamp(u - .02 * v), v) for v in ((.24, .34, .46, .66) if i % 2 else (.40, .56, .74, .88))], .012, n=7); keep(F.new[-1], 9)
for v0, v1 in ((.80, .865), (.90, .925)):
    n = 20; P = [[lay_pt([cloak], ck(i / n, v), .012) for v in (v0, v1)] for i in range(n + 1)]; raw([p for q in P for p in q], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], 'metal', 0., 0., XX); keep(F.new[-1], 9)
keep(leaf([ck(0, v) + V((.0, -.012, .004)) for v in (.06, .12, .28, .46, .66, .86, 1.)], [.022] * 7, .7, (.3, -1, .2), 0, 'metal', .6), 9)
q = ck(.0, .46) + V((-.03, -.05, .03)); MQ = frame(q, (0, .35, 1), (.55, -1, .25)); keep(T(loft([[MQ @ V((S(2 * pi * i / 10) * r, -y, C(2 * pi * i / 10) * r)) for i in range(10)] for r, y in ((.085, -.03), (.105, .02), (.075, .045), (.06, .03), (.03, .055))], (True, True), 25), 'metal', 1.), 9)
# ------------------------------------------------------------------ the sash round his waist, knotted beside the door
def sr(z, o): return [F1.c(i, 0) + d * o + UP * (z + .02 * S(i * 1.7)) for i, d in enumerate((V((-1, -1, 0)), V((1, -1, 0)), V((1, 1, 0)), V((-1, 1, 0))))]
SASH = keep(T(loft([sr(z, o) for z, o in ((-.070, .01), (-.060, .050), (-.012, .058), (-.004, .040), (.008, .060), (.056, .050), (.066, .01))], (False, False), 0), 'team', 1.), 9)
kn = V((.955, -.36, .735)); T(ball(.070, kn, (.8, 1, 1.1), 8, 6, 30), 'team', .8); keep(leaf([kn + V((.065, 0, .085)), kn + V((.080, 0, 0)), kn + V((.065, 0, -.085))], [.02, .05, .02], .5, XX, 5, 'metal', .7, 30), 3)
for dy, L, w, sl in ((-.045, .40, .060, -.05), (.065, .52, .066, .07)):
    def end(u, v, dy=dy, L=L, w=w, sl=sl): a = u * 2 - 1; t = v * (1 - .18 * (1 - abs(a))); return kn + V((.030 + .022 * S(a * 3 + 2 * v) - .035 * t, dy + sl * t + a * w * (.45 + .7 * t), -.02 - L * t))
    keep(sheet(end, 3, 4, .012, 'team', 'lining', .9, 45, ref=(0, kn.y, .5)), 9)
# ------------------------------------------------------------------ the rapier: from the left shoulder, up and out over the wing
RB, RD = V((-.10, -.44, 1.36)), V((-.50, -.04, .86)).normalized(); RM = frame(RB, RD, (.1, -1, .35)); rq = lambda x, y, z: RM @ V((x, y, z)); RL = 1.56
T(tube([rq(.02, .02, -.18), rq(0, 0, .36)], [.034, .032], 8, 4), 'leather', .7); [T(loft([[rq(C(a) * r, S(a) * r, z) for a in [2 * pi * i / 8 for i in range(8)]] for z, r in ((z0, .034), (z0 + .012, .044), (z0 + .024, .034))], smooth=20), 'metal', .3) for z0 in (.06, .13, .20)]
def basket(u, v): a = mix(-2.6, 2.6, u); K = [(.045, .405), (.150, .382), (.215, .300), (.212, .160)]; j = v * 3; i = min(2, int(j)); r = mix(K[i][0], K[i + 1][0], j - i); z = mix(K[i][1], K[i + 1][1], j - i); return rq(S(a) * r, -C(a) * r, z - .04 * C(a) * v)
keep(sheet(basket, 14, 3, .018, 'metal', 'ink', 1.3, 35, ref=rq(0, 0, .22)), 2)
for s in (-1, 1): keep(leaf([rq(s * .02, 0, .39), rq(s * .22, .02, .41), rq(s * .31, .05, .53)], [.032, .040, 0], .7, RM.to_3x3() @ FR_, 6, 'metal', .8, 40), 9)
keep(leaf([rq(0, 0, .36), rq(0, 0, .55), rq(0, 0, 1.2), rq(0, 0, RL)], [.062, .056, .042, 0], .5, RM.to_3x3() @ FR_, 0, 'steel', 1.3, 0), 9)
# ------------------------------------------------------------------ the wing: a low garret on the left tile with the balcony and the one window that is lit
W0 = Floor(0, (-.90, .12, -.06, .42), .66, (-.88, .12, -.04, .41)); W1 = Floor(.66, (-.94, .06, -.10, .45), 1.12, (-.97, .06, -.09, .46)); W0.skin(foot=.03); W1.skin(); W1.jetty(.05, .012)
for f in (0, 2, 3): W1.bd(f, (.02, 0), (.02, 1), .030); W1.bd(f, (.98, 0), (.98, 1), .030); W1.bd(f, (0, .95), (1, .95), .028)
W1.bd(0, (.30, .05), (.04, .85), .020); W1.bd(0, (.33, 0), (.33, 1), .022); W1.bd(0, (.80, 0), (.80, 1), .022); W1.bd(2, (.33, 0), (.33, 1), .024); W1.bd(2, (.66, 0), (.66, 1), .024); W1.bd(2, (.04, .08), (.30, .92), .020); shutters(W1.M(2, .5, .16), .085, .28); W1.bd(3, (.06, .08), (.42, .92), .020); W1.bd(3, (.94, .08), (.58, .92), .020)
wr = hroof(.18, -.98, .16, 1.07, 1.60, .385, .05, (.10, 0), (.14, .0), 'x', 1.5, nt=5, th=.035); keep(F.new[-1], 9); ridge(wr, .020)
for sd in (-1, 1): keep(leaf([wr.P(sd, 0, v) + V((-.010, 0, .004)) for v in (0, .45, 1.)], [.028, .026, .020], .8, (-1, 0, .3), 0, 'metal', .7), 9)
g = [wr.P(-1, 0, v) for v in (.92, .45)] + [wr.P(1, 0, v) for v in (0, .45, .92)]; keep(raw([V((-.970, p.y, p.z - .04)) for p in g], [tuple(range(5))], 'plate', .6, 0., V((-1, 0, 0))), 9)
shutters(frame((-.978, .18, 1.13), UP, (-1, 0, 0)), .070, .22); tiles(wr(1), [(.14, .55), (.36, .66), (.55, .45), (.72, .68)], .008); tiles(wr(-1), [(.10, .60), (.26, .40), (.44, .70), (.62, .5), (.78, .72)], .008)
shutters(W0.M(3, .5, .32), .085, .26); shutters(W0.M(2, .3, .36), .08, .24)
W0.bd(2, (.62, 0), (.62, 1), .03) if 0 else None
# the lit window and the balcony under it
shutters(W1.M(0, .565, .12), .115, .36, True)
BZ = .665
T(loft([[V((x, y, z)) for x, y in ((-.70, -.08), (-.70, -.40), (-.37, -.50), (-.04, -.40), (-.04, -.08))] for z in (BZ - .05, BZ)], (True, True), 0), 'wood', 1.1)
for x in (-.66, -.37, -.08): y = -.37 - .07 * (x == -.37); board((x, y + .02, BZ - .03), (x, -.05, .36), .026, XX, 'wood', .7, 1.)
rail = [V((-.69, -.08, BZ + .20)), V((-.69, -.39, BZ + .20)), V((-.37, -.49, BZ + .215)), V((-.05, -.39, BZ + .20)), V((-.05, -.10, BZ + .20))]; keep(leaf(rail, [.022] * 5, .9, UP, 0, 'metal', .8), 9)
for a, b, n in ((0, 1, 2), (1, 2, 4), (2, 3, 4), (3, 4, 2)):
    for i in range(n): p = rail[a].lerp(rail[b], i / n); o = V((p.x + .37, p.y + .02, 0)).normalized(); keep(leaf([p - UP * .20, p - UP * .13 + o * .035, p - UP * .05 + o * .01, p], [.013, .016, .012, .012], .9, o, 0, 'metal' if i == 0 else 'iron', .6), 1 if i else 9)
# under it: a dark arch into the cellar, two barrels
AM = W0.M(0, .53, 0); dec(AM, [(-.20, .02), (.20, .02), (.20, .30), (.11, .42), (-.11, .42), (-.20, .30)], 'stone', .008); dec(AM, [(-.155, .02), (.155, .02), (.155, .28), (.085, .37), (-.085, .37), (-.155, .28)], 'ink', .012)
def barrel(c, r, h, tilt=0.):
    M = Matrix.Translation(V(c)) @ Matrix.Rotation(tilt, 4, 'Y'); R = lambda z, k: [M @ V((C(2 * pi * i / 9) * r * k, S(2 * pi * i / 9) * r * k, z * h)) for i in range(9)]; keep(T(loft([R(0, .82), R(.5, 1.05), R(1, .82)], (True, True), 25), 'wood', .9), 3)
    for z in (.18, .76): T(loft([R(z, .97), R(z + .01, 1.03), R(z + .09, 1.04), R(z + .10, .97)], (False, False), 25), 'iron', .3)
barrel((-.13, -.26, 0), .115, .27)
# ------------------------------------------------------------------ behind: the back stair under a roof of its own, two crooked chimneys
B0 = Floor(0, (.12, .88, .70, 1.40), 1.20, (.10, .84, .70, 1.38)); B0.skin(foot=.03)
for f in (1, 2, 3): B0.bd(f, (.03, .45), (.03, 1), .030); B0.bd(f, (.97, .45), (.97, 1), .030); B0.bd(f, (0, .46), (1, .46), .030); B0.bd(f, (0, .97), (1, .97), .028)
shutters(B0.M(2, .28, .55), .080, .30); door(B0.M(2, .68, .0) @ Matrix.Translation((0, -.035, 0)), .11, .44, 'ownD', 'metal', 2); shutters(B0.M(1, .5, .56), .08, .28); shutters(B0.M(3, .5, .56), .08, .28)
def lean(u, v): e = abs(2 * u - 1); return V((mix(.0, .94, u), mix(.76, 1.52, v), 1.90 - .74 * v ** .72 + .06 * e ** 3 * v))
keep(T(loft([[lean(i / 5, v) for v in (0, .35, .7, 1.)] + [lean(i / 5, 1.) - UP * .04, lean(i / 5, .3) - UP * .16, lean(i / 5, 0) - UP * .3] for i in range(6)], (True, True), 25), 'field', 1.4, back=('ink', lambda p: p.normal.z < -.05)), 9)
for u in (.18, .42, .70): v0 = .3 + .2 * (u == .42); rib([(lean(u, v) + UP * .010, V((0, .6, .8))) for v in (v0, v0 + .15, v0 + .3)], .008, 'ink')
keep(leaf([lean(i / 5, 1.) + V((0, .010, -.01)) for i in range(6)], [.022] * 6, .8, (0, 1, .4), 0, 'metal', .6), 9)
CH = []
for x, y, h, r, dx in ((.20, 1.10, 2.84, .105, -.13), (.62, 1.22, 2.34, .095, .11)):
    s4 = lambda z, k, d: [V((x + d + a * r * k, y + b * r * k, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    keep(T(loft([s4(1.2, 1.15, 0), s4(mix(1.2, h, .45), 1., dx), s4(h - .15, .88, dx * .3), s4(h - .13, 1.18, dx * .3), s4(h - .05, 1.18, dx * .3), s4(h - .0, .85, dx * .3)], (True, True), 0), 'stone', 1.1, back=('ink', lambda p: p.normal.z > .9)), 9); CH.append(V((x + dx * .3, y, h)))
# ------------------------------------------------------------------ the court: the stoop, the door with the invitation, a low wall, a stone hat turned up with the night burning in it
DX = .555
P0 = Floor(0, (.29, .82, -.80, -.40), .70, (.31, .80, -.78, -.40)); P0.skin(foot=.03)
for y0, h, w in ((-1.16, .07, .235), (-1.06, .14, .225), (-.96, .21, .215)): T(loft([[V((DX + a * w * k, y, z)) for a, y in ((-1, y0), (1, y0), (1.0, -.74), (-1.0, -.74))] for z, k in ((0, 1.03), (h, 1.))], (False, True), 0), 'plate' if h == .14 else 'stone', .9)
def eave(u, v): e = abs(2 * u - 1); return V((mix(.25, .86, u) + .03 * (2 * u - 1) * v, mix(-.50, -.90, v), .90 - .17 * v ** .8 + .07 * e ** 3 * v))       # a lid over the door, turned up at both corners
keep(T(loft([[eave(i / 6, v) for v in (0, .5, 1.)] + [eave(i / 6, 1.) - UP * .035, eave(i / 6, .3) - UP * .16, eave(i / 6, 0) - UP * .2] for i in range(7)], (True, True), 25), 'own', 1.2, back=('ink', lambda p: p.normal.z < -.05)), 9)
keep(leaf([eave(i / 8, 1.) + V((0, -.012, -.01)) for i in range(9)], [.024] * 9, .8, (0, -1, .4), 0, 'metal', .8), 9)
for s in (0, 1): leaf([eave(s, v) + UP * .006 for v in (0, .5, 1.)], [.022] * 3, .8, UP, 0, 'metal', .5)
DM = frame((DX, -.806, .21), V((0, .02, 1)), FR_); door(DM, .150, .46, 'ownD', 'metal', 2)
ip = lambda x, z, o: DM @ V((x, -o, z)); raw([ip(x, z, o) for x, z, o in ((-.085, .14, .055), (.055, .10, .060), (.085, .335, .030), (-.050, .365, .030))], [(0, 1, 2, 3)], 'mark', .6, 0., FR_); keep(F.new[-1], 9)
for z in (.20, .235, .27): rib([(ip(-.045 + (z - .2) * .12, z, .056), FR_), (ip(.045 + (z - .2) * .12, z - .012, .056), FR_)], .006, 'ink', 0., ends=(1, 1))
SB, SD_ = ip(-.02, .345, .0), V((-.42, -1, .50)).normalized(); SM = frame(SB, SD_, (0, -.4, 1)); sq = lambda x, y, z: SM @ V((x, y, z))      # it stands out of the wood toward him who comes up the steps
keep(leaf([sq(0, 0, 0), sq(0, 0, .30)], [.022, .026], .5, SM.to_3x3() @ FR_, 0, 'steel', .8), 9); keep(T(loft([[sq(C(a) * r, S(a) * r, z) for a in [2 * pi * i / 10 for i in range(10)]] for z, r in ((.27, .02), (.285, .062), (.33, .085), (.36, .082), (.33, .05))], (True, True), 30), 'metal', .9), 9)
for s in (-1, 1): keep(leaf([sq(0, s * .02, .29), sq(0, s * .10, .28), sq(0, s * .14, .235)], [.016, .018, 0], .7, SM.to_3x3() @ XX, 0, 'metal', .6), 9)
keep(T(tube([sq(0, 0, .33), sq(0, 0, .46)], [.017, .016], 6, 3), 'leather', .5), 9); keep(T(ball(.030, sq(0, 0, .475), 1, 7, 5, 0), 'metal', .6), 9)
# walls
wall([(.045, -.50, 0), (.045, -.90, 0), (.05, -1.30, 0)], .040, .032, [.36, .30, .34]); coping([(.045, -.50, .355), (.045, -.90, .295), (.05, -1.30, .335)], .044, .045, 'stone')
wall([(.95, -.46, 0), (.955, -.80, 0), (.95, -1.10, 0)], .040, .032, [.36, .31, .34]); coping([(.95, -.46, .355), (.955, -.80, .305), (.95, -1.12, .335)], .045, .045, 'stone')
box((.935, -1.16, 0), (.12, .12, .44), 'stone', .9, 0, (.86, .86)); finial((.935, -1.16, .45), .20, .026, 0); box((.065, -1.40, 0), (.12, .12, .46), 'stone', .9, 0, (.86, .86)); finial((.065, -1.40, .47), .20, .026, 0)
HB = V((-.77, -.325, .50)); T(loft([ring((HB.x, HB.y, z), r, None, 6, phase=.5) for z, r in ((0, .170), (.08, .150), (.13, .095), (.36, .080), (.44, .11))], (True, True), 0), 'stone', 1.)
HC3 = lambda a: max(math.exp(-(((a - c + pi) % (2 * pi) - pi) / .45) ** 2) for c in (.15, 2.25, -1.95))
def hat(u, v): a = u * 2 * pi; k = HC3(a); r = [.075, .125, .135, .140 + .105 * k][min(3, int(v * 3 + .001))]; z = [-.11, -.07, .015, .065 + .050 * k][min(3, int(v * 3 + .001))]; return HB + V((S(a) * r, -C(a) * r, z))
keep(sheet(hat, 24, 3, .014, 'own', 'ink', 1.3, 36, True, ref=HB), 1.6); keep(T(loft([[hat(i / 24, 1) + (hat(i / 24, 1) - HB).normalized() * o + UP * z for o, z in ((.012, .0), (0, .016), (-.020, .0), (0, -.014))] for i in range(24)], smooth=30, closed=True), 'metal', .8), 2)
T(loft([[HB + V((S(2 * pi * i / 10) * r, -C(2 * pi * i / 10) * r, z)) for i in range(10)] for z, r in ((-.035, .137), (.005, .144))], (False, False), 30), 'field', .5)
# ------------------------------------------------------------------ what lies about
for x, y, rx, ry, h, a in ((.55, 1.40, .14, .05, .04, 0), (-.55, .47, .16, .03, .05, 0), (.93, .15, .03, .16, .05, 0), (-.94, .10, .03, .12, .05, 0)): drift(x, y, rx, ry, h, a, seed=int(abs(x * 77 + y * 31)))
drape(wr(-1), zig(3, .06, .52, .10, .26, 9), 'snow', .014, 3); drape(wr(1), zig(3, .10, .60, .10, .28, 10), 'snow', .014, 3)
# ------------------------------------------------------------------ worn
U.use('worn'); hole(RS(-1), .55, .55, .07, .12); arrow(ck(.35, .30), RS(1)(.3, .5)[1], (.1, -.2, .3)); arrow(wr(-1)(.5, .5)[0], wr(-1)(.5, .5)[1], (0, -.2, .3)); lay([F.groups['base'][0]], [ck(.5, .5)] * 2, .001) if 0 else None
rib([(em(a, z, .03), MN(a)) for a, z in ((-1.0, .058), (-.82, .030), (-.88, .012), (-.70, -.020))], .022, 'ink', ends=(1, 0)); rib([(em(a, z, .03), MN(a)) for a, z in ((.95, -.03), (.80, -.052), (.90, -.072), (.78, -.10))], .020, 'ink', ends=(1, 0))
for u, v in ((.30, .74), (.72, .66)): raw([lay_pt([cloak], ck(u + a, v + b), .018) for a, b in ((-.03, -.05), (.012, -.03), (.03, .06), (0, .04), (-.02, .08))], [tuple(range(5))], 'ink', 0., 0., XX)
U.use('base')
# ------------------------------------------------------------------ his own element: the hem of the cloak goes up in smoke
def hems(g, items, w):
    U.use(g)
    for u, L in items: p = ck(u, .97); hook([p + UP * .06, p + V((.02, .10, -.10)) * (L / .3), p + V((.03, .26, -.08)) * (L / .3), p + V((.0, .30, .10)) * (L / .3)], w, (1, 0, .3), 8)
hems('E_Shadow_0', [(.95, .30), (.62, .26)], .050); hems('E_Shadow_1', [(.80, .34), (.40, .28)], .055); hems('E_Shadow_2', [(.98, .46), (.52, .40)], .070); U.use('base')
SIGN = {'M': frame(ck(.42, .30), RS(1)(.40, .72)[1].cross(YY) * -1, RS(1)(.40, .72)[1]) @ Matrix.Diagonal((.95, .6, .85, 1)), 'on': [cloak]}
U.kit(beacons={'at': HB + UP * .07, 'k': .74}, embers=[{'at': c, 'k': 1.05} for c in CH], spires={'at': RP(1, .16, 0) - UP * .16, 'r': .15, 'k': .55}, crowns=[{'at': c - UP * .06, 'r': .13, 'k': .5} for c in CH],
      ridges=[{'pts': [RP(1, t, 0) for t in (.40, .60, .80)], 'k': .55}, {'pts': [wr.P(1, t, 0) for t in (.2, .45, .7)], 'k': .5}], horns=[{'at': (DX + s * .20, -.82, .46), 's': s, 'k': .55} for s in (-1, 1)], sign=SIGN,
      arcs=[(rq(0, 0, RL), pk + UP * .25), (pk + UP * .25, CH[0] + UP * .1)], no_feet=[(.25, -1.42), (-.8, -.4), (DX, -1.4)])
small(.14); standard(U)
for g in F.groups:
    if g[0] == 'E': keep(F.groups[g], 2)         # the light copy keeps the points of what burns
if os.environ.get('WEIGH'): weigh(26)
U.finish(light=2200)
