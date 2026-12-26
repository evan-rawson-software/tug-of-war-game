"""The Beggar King's Hall, Ink Legend: a huge fat orc king sits on the ground like a child, his cheek on his fist, a crown of forks, spoons and broken swords askew on his head, and pushes a begging bowl
at whoever comes by. His cloak of a hundred patches, thrown over two crooked tent poles (one beside him, one a step in front of his fist), is the roof of the hall; his poor look out from under its hem and hold out bowls of their own (Unique, built as Gold)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_orcs import *
from build_humans import small, standard, weigh, lay
from race_orcs_ink import foot, beaten_edge, arm_up, arm_low, straps, grip_frame
U = InkBuilding('q_beggar', ground='dirt'); keep(F.new[:], 9); U.use('base'); U.door = V((-1.23, -.80, 0))
U.palette(**WOOD, **SKIN, clothD=('#7a5a78', '#4d3a55', '#241b2e'))
HX, HY = max(x for x, y in U.tiles) + .5, max(y for x, y in U.tiles) + .5       # half its width and depth
KY = .32                 # the king's spine, and the ridge of the hall
PY = {-1: -.30, 1: KY}  # where the ridge ends: there is no tile behind the king's right hand, so on that side it swings forward
def spine(s, x): return mix(KY, PY[s], sm(.15, .75, x))
# ------------------------------------------------------------------ the cloak: a skin between a ridge (shoulders to pole, pole to shoulders) and a hem that lifts in doorways
PX, PZ = {-1: HX - .50, 1: HX - .46}, {-1: 1.32, 1: 1.20}                      # the two poles
SD, BD = {-1: -.30, 1: .22}, {-1: (.95, -.055), 1: (HX - .72, HY - .055)}      # the doorways: y of those in the sides, (x, y) of those in the back
def half(s):
    """The stations of one side, from the front edge round to the middle of the back: (hem point, ridge point, how the cloth falls: < 1 hollow like a tent, > 1 round like a shoulder)."""
    X, Y, z1 = HX - .035, HY - .035, {-1: .70, 1: .66}[s]; fr = -HY + {-1: .41, 1: .36}[s]; out = []; p = V((s * PX[s], PY[s], PZ[s]))
    door = lambda c, w, t: [(c - w * 1.25, .06), (c - w * .72, z1 * .78), (c, z1), (c + w * .72, z1 * .78), (c + w * 1.25, .06)]
    rz = lambda x, w: V((s * x, spine(s, x) + w * (1 - sm(.35, PX[s], x)), mix(1.44, PZ[s], sm(.30, PX[s], x)) - {-1: .22, 1: .13}[s] * S(pi * clamp((x - .42) / (PX[s] - .42)))))
    out.append((V((s * .74, fr + .08, .05)), rz(.40, -.22), 1.05))
    for i, (x, z) in enumerate(door(HX - .37, .19, 0)): out.append((V((s * x, fr - .02 * S(pi * i / 4), z)), rz(mix(.52, PX[s], i / 4), -.22), (1., .9, .8, .75, .72)[i]))
    out.append((V((s * X, fr + {-1: .05, 1: .16}[s], .04)), p, .70))
    for i, (y, z) in enumerate(door(SD[s], {-1: .17, 1: .21}[s], 0)): out.append((V((s * X, y, z)), p, .72))
    Y = {-1: 0, 1: HY}[s] - .035; out.append((V((s * X, Y - {-1: .01, 1: .135}[s], .04)), p, .70)); out.append((V((s * (X - .16), Y, .04)), p, .72))
    for i, (x, z) in enumerate(door(BD[s][0], .20, 0)[::-1]): out.append((V((s * x, Y, z)), rz(mix(PX[s], .46, i / 4), {-1: .10, 1: .20}[s]), (.75, .8, .9, 1.05, 1.2)[i]))
    if s > 0: out.append((V((s * .24, Y, .04)), rz(.26, .20), 1.4))
    else:       # round the inner corner and along the king's side to the back
        for h, q, e in (((-.47, Y), (-.42, .12, 1.36), 1.2), ((-.48, .30), (-.40, .30, 1.40), 1.4), ((-.455, .58), (-.40, .42, 1.42), 1.4), ((-.45, .84), (-.36, .50, 1.44), 1.4), ((-.26, HY - .035), (-.24, .52, 1.46), 1.4)): out.append((V((*h, .04)), V(q), e))
    return out
ST = half(1) + [(V((0, HY - .035, .10)), V((0, KY + .20, 1.52)), 1.5)] + half(-1)[::-1]; NU, NV = len(ST) - 1, 5
VS = [0, .16, .36, .60, .82, 1.]
def node(i, j):
    h, r, e = ST[i]; v = VS[j]; q = r.lerp(h, v); q.z = mix(r.z, h.z, v ** e); f = (1 if i % 2 else -1) * .022 * S(pi * min(v * 1.1, 1)); d = V((h.x - r.x, h.y - r.y, 0)).normalized(); return q + d * f + UP * f * .6
GR = [[node(i, j) for j in range(NV + 1)] for i in range(NU + 1)]
def cl(i, j):
    """The cloak at station i, row j (both may be broken numbers), just as its sheet lies."""
    i, j = clamp(i, 0, NU), clamp(j, 0, NV); a, b = min(int(i), NU - 1), min(int(j), NV - 1); p, q = i - a, j - b; return GR[a][b].lerp(GR[a + 1][b], p).lerp(GR[a][b + 1].lerp(GR[a + 1][b + 1], p), q)
def cn(i, j):
    e = .3; a = cl(i + e, j) - cl(i - e, j); b = cl(i, j + e) - cl(i, j - e); n = a.cross(b); q = ST[int(round(clamp(i, 0, NU)))][1]; n = n if n.dot(cl(i, j) - V((q.x, q.y, .2))) > 0 else -n; return n.normalized()
CL = keep(sheet(lambda u, v: GR[int(round(u * NU))][int(round(v * NV))], NU, NV, .022, 'field', 'ink', 1.6, 20, ref=(0, KY, .3)), 9); CL['freev'] = [0.] * len(CL.data.vertices)
def patch(i0, i1, j0, j1, pal, sd=0, off=.013, stitch=True):
    """A piece sewn on, crooked; it follows every fold."""
    rg = random.Random(sd); k = [[rg.uniform(-.16, .16) for _ in range(2)] for _ in range(4)]; C_ = [V((i0 + k[0][0], j0 + k[0][1], 0)), V((i1 + k[1][0], j0 + k[1][1], 0)), V((i1 + k[2][0], j1 + k[2][1], 0)), V((i0 + k[3][0], j1 + k[3][1], 0))]
    at = lambda p, q: C_[0].lerp(C_[1], p).lerp(C_[3].lerp(C_[2], p), q); nu, nv = max(2, int(math.ceil((i1 - i0) * 2))), max(2, int(math.ceil((j1 - j0) * 2))); vs = []
    for a in range(nu + 1):
        for b in range(nv + 1): c = at(a / nu, b / nv); vs.append(cl(c.x, c.y) + cn(c.x, c.y) * off * (1 if 0 < a < nu and 0 < b < nv else .9))
    keep(raw(vs, [(a * (nv + 1) + b, (a + 1) * (nv + 1) + b, (a + 1) * (nv + 1) + b + 1, a * (nv + 1) + b + 1) for a in range(nu) for b in range(nv)], pal, .7, 0., cn((i0 + i1) / 2, (j0 + j1) / 2)), 1.5)
    if stitch:
        for (p0, q0), (p1, q1) in (((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0))):
            for t in (.2, .5, .8):
                p, q = mix(p0, p1, t), mix(q0, q1, t); A, B = at(.5 + (p - .5) * .80, .5 + (q - .5) * .80), at(.5 + (p - .5) * 1.16, .5 + (q - .5) * 1.16); A, B = ((cl(c.x, c.y) + cn(c.x, c.y) * (off + .012), cn(c.x, c.y)) for c in (A, B)); detail(rib([A, ((A[0] + B[0]) / 2, A[1]), B], .010, 'ink', ends=(.7, .7)))
N_ = NU          # the left half counts back from the end
patch(.4, 2.0, 1.3, 2.7, 'hide', 1); patch(6.5, 8.5, 1.7, 3.0, 'mark', 3); patch(9.6, 12.2, 2.4, 3.8, 'hide', 4); patch(14.6, 16.6, 1.7, 3.1, 'mark', 5); patch(17.4, 19.2, 2.9, 4.3, 'leather', 6)
patch(N_ - 2.6, N_ - .8, 2.1, 3.3, 'mark', 7, .026); patch(N_ - 5.4, N_ - 3.6, 1.2, 2.7, 'hide', 8); patch(N_ - 9.2, N_ - 7.0, 1.7, 3.2, 'hide', 9); patch(N_ - 12.4, N_ - 10.2, 2.6, 3.9, 'leather', 10); patch(N_ - 16.2, N_ - 14.4, 1.5, 3.1, 'leather', 11); patch(N_ - 18.6, N_ - 17.0, 2.7, 4.2, 'hide', 12); patch(N_ - 22.4, N_ - 20.5, 2.5, 3.8, 'mark', 13)
for i in (1, 6, 12, 14, N_ - 1, N_ - 6, N_ - 12, N_ - 14): detail(rib([(cl(i, j) + cn(i, j) * .008, cn(i, j)) for j in (3.6, 4.2, 4.9)], .011, 'ink'))
def knee(o, c, d, w, h, pal='hide'):
    """A patch on a trouser leg, thrown on it along d."""
    f_ = ray([o], d, .014); d = V(d).normalized(); M = frame(c, UP, -d); P = [M @ V((x * w, 0, z * h)) for x, z in ((-1, -.9), (0, -1.05), (1, -.8), (1.05, .1), (.9, 1), (0, .9), (-.95, 1.05), (-1.05, 0))]; keep(raw([f_(p) for p in P] + [f_(M.translation)], [(i, (i + 1) % 8, 8) for i in range(8)], pal, .7, 0., -d), 9)
    for i in (0, 2, 4, 6): a, b = P[i], P[(i + 1) % 8]; m = a.lerp(b, .5); detail(rib([(f_(M.translation.lerp(m, k)) - d * .012, -d) for k in (.8, 1.0, 1.22)], .010, 'ink', ends=(.7, .7)))
# under it: black, and the poor, who look out
IX = [i for i in range(NU + 1) if i % 2 == 0 or i == NU - 19]; IN = [[(lambda d: V((*(h.xy + d * min(k / d.length, .75)), z)))((r_ - h).xy) for h, r_, e in (ST[i] for i in IX)] for k, z in ((.055, .010), (.18, .014), (.18, .28))] + [[(lambda q: V((q.x, q.y, q.z - .16)))(node(i, 2)) for i in IX], [ST[i][1] - UP * .22 for i in IX]]
keep(T(loft(IN, (True, True), 0), 'ink', 0.), 9)
def eyes(M, spots):
    for x, z, k in spots:
        for s in (-1, 1): keep(dec(M, [(x + s * .018 * k, z), (x + s * .068 * k, z + .030 * k), (x + s * .078 * k, z + .004 * k), (x + s * .045 * k, z - .018 * k)], 'glow', .0, [.2, 1., 1., .3]), 9)
def doorway(c, out, w, h, seed, sp):
    """Two crooked tusks hold the hem up; eyes in the dark behind them."""
    c, out = V(c), V(out); M = frame(c, UP, out); t = M.to_3x3() @ XX
    for s in (-1, 1): L = h * (1.10 if (seed + (s > 0)) % 2 else 1.0); keep(tusk(c + t * s * w * 1.05 - out * .02, [t * s * .05 + out * .02 + UP * L * .42, t * -s * .03 + out * .045 + UP * L * .86, t * -s * .13 + out * .05 + UP * L * 1.12], .050, 'bone', 5, .9, 5), 2)
    eyes(frame(c - out * .135, UP - out * -.25, out), sp); return M
DR = {}
for s in (-1, 1):
    DR['f', s] = doorway((s * (HX - .37), -HY + {-1: .425, 1: .375}[s], 0), (0, -1, 0), .20, .66, 1, ((-.07, .30, 1.1), (.08, .17, .9)) if s > 0 else ((.06, .32, 1.1), (-.08, .18, .9)))
    DR['s', s] = doorway((s * (HX - .055), SD[s], 0), (s, 0, 0), {-1: .17, 1: .21}[s], .66, 2, ((-.06, .18, 1.), (.09, .33, 1.1)))
    DR['b', s] = doorway((s * BD[s][0], BD[s][1], 0), (0, 1, 0), .20, .66, 1, ((-.08, .32, 1.1), (.07, .18, 1.)))
# the poles come out through the cloth, tied with rope
PT = {}
for s in (-1, 1):
    p = V((s * PX[s], PY[s], PZ[s]))
    for (dx, dy, L, r) in ((s * .16, -.05, .46, .040), (-s * .13, .04, .40, .036), (s * .0, .12, .30, .032)): d = V((dx, dy, L)); keep(stake(p - d * .35, p + d, r, 'wood', 'hide', .9, 5, dx * 9), 1.5)
    n0 = len(F.new); lash(p - UP * .02, p + UP * .12, .075, 2, 'hide', .7, .030); keep(F.new[n0:], 1); PT[s] = p + V((s * .16, -.05, .46))
# ------------------------------------------------------------------ the king: a belly like a hill
KX = 0.
BL = keep(T(loft([kr((KX, KY + dy, z), rx, f, b, kl, 12, 0, 2.2) for dy, z, rx, f, b, kl in ((-.10, .0, .46, .42, .30, 0), (-.12, .16, .56, .54, .34, .01), (-.12, .42, .60, .60, .34, .015), (-.04, .98, .50, .40, .28, 0), (.0, 1.24, .52, .30, .26, 0), (.0, 1.42, .40, .22, .22, 0), (-.04, 1.56, .22, .18, .18, 0))], smooth=50), 'skin', 1.5), 2)
warp(BL, lambda p: V((mix(p.x, max(p.x, -.34), sm(-.32, -.02, p.y)), p.y, p.z)))       # his right side stays under the cloak where the hall has its corner
f = ray([BL]); line(f, [(-.035, -1, .60), (0, -1, .575), (.035, -1, .60)], [.004, .022, .004]); line(f, [(-.30, -1, .30), (0, -1, .235), (.30, -1, .30)], [.002, .012, .002], 7)
for s in (-1, 1): line(f, [(s * .06, -1, 1.02), (s * .22, -1, .96), (s * .38, -1, 1.04)], [.002, .013, .002], 7)
# legs: one knee up to lean on, one stretched out, its sole toward whoever comes
SR, SL = V((-.43, KY - .10, 1.20)), V((.46, KY - .10, 1.20))
KN = V((-.60, -.40, .60)); AN = V((-.58, -.66, .12))
keep(limb((-.32, -.02, .22), KN, [(0, .20), (.35, .23), (.75, .19), (1.05, .13)], 'field', 9, 1.3, .1, (0, -.5, 1), 40), 1.6); SH = keep(limb(KN + V((0, .02, .04)), AN, [(0, .13), (.2, .17), (.55, .14), (.86, .190), (.87, .10)], 'field', 9, 1.2, .1, (0, -1, .2), 40), 1.6)
n0 = len(F.new); foot((AN.x, AN.y + .01, AN.z), -.12, 1.35, 'skin', 'bone', 3, .13, .82); keep(F.new[n0:], 2)
keep(limb((.32, -.02, .20), (.665, -.70, .20), [(0, .20), (.35, .22), (.72, .165), (.87, .175), (.88, .11)], 'field', 9, 1.3, .1, UP, 40), 1.6); knee(SH, KN + V((0, 0, -.13)), (0, 1, -.25), .10, .12)
T(limb((.60, -.52, .19), (.675, -.70, .14), [(0, .10), (1, .095)], 'skin', 8, .9), 'skin', .9)
FM = frame((.68, -.74, .03), (.10, .42, 1), (.10, -1, .42)) @ Matrix.Diagonal((1.12, 1.12, 1.12, 1))          # the sole: z to the toes, -y toward the eye
def ol(k, y, z0=.0): return [FM @ V((x * k, y, .21 + (z - .21) * k)) for x, z in ((-.055, .02), (.055, .02), (.085, .09), (.085, .20), (.125, .30), (.110, .365), (-.120, .350), (-.120, .27), (-.080, .18), (-.085, .09))]
keep(T(loft([ol(.80, .09), ol(1, .05), ol(1, -.02), ol(.84, -.045)], (True, True), 30), 'skin', 1.2), 2)
raw([FM @ V((x, -.048, z)) for x, z in ((-.05, .05), (.05, .05), (.05, .13), (-.05, .13))], [(0, 1, 2, 3)], 'skinD', 0., 0., FM.to_3x3() @ V((0, -1, 0))); raw([FM @ V((x, -.048, z)) for x, z in ((-.085, .25), (.085, .27), (.080, .325), (-.085, .31))], [(0, 1, 2, 3)], 'skinD', 0., 0., FM.to_3x3() @ V((0, -1, 0)))
for x, z, r in ((-.092, .400, .056), (-.012, .415, .046), (.054, .412, .040), (.108, .392, .034)): keep(T(ball(r, FM @ V((x, -.005, z)), (1, .9, 1.25), 7, 5), 'skin', .8), 2)
# ------------------------------------------------------------------ the begging bowl, a tub of patched wood and iron, full of coins
BW = V((.06, -.66, 0)); BR = .315; BH = .40
keep(T(loft([ring(BW + UP * z * BH, BR * k, None, 11, 2, XX, YY, .1) for z, k in ((0, .55), (.10, .62), (.45, .90), (.86, 1.0), (1, 1.03), (1, .88), (.80, .84))], (True, True), 0), 'wood', 1.4, back=('ink', lambda p: p.normal.z > .8)), 4)
for z, k in ((.30, .82), (.90, 1.02)): keep(hoop(BW + UP * z * BH, (BR * k, 0, 0), (0, BR * k, 0), .024, .018, 11, 'iron' if z < .5 else 'metal', .7), 3)
HP_ = keep(T(loft([ring(BW + UP * z, r, None, 9, 2, XX, YY, .3) for z, r in ((BH * .92, .275), (BH + .05, .22), (BH + .095, .10))], (False, True), 0), 'metal', .7), 2)
def coin(p, n, r=.060, ink=.6): p, n = V(p), V(n).normalized(); X = n.orthogonal().normalized(); Y = n.cross(X); return T(loft([ring(p - n * .010, r, None, 8, 2, X, Y), ring(p + n * .010, r, None, 8, 2, X, Y)], (True, True), 0), 'metal', ink)
rg = random.Random(5)
for i in range(8): a = 2.4 * i; q = .24 * (i / 8) ** .5 + .03; coin(BW + V((q * C(a), q * S(a), BH + .105 - q * .30)), (C(a) * .5 + rg.uniform(-.4, .4), S(a) * .5 - .3, 1), .062)
for x, y, t in ((-.30, -.93, 0), (.34, -.95, 0), (.42, -.90, .3), (.92, -.90, 0)): detail(coin((x, y, .018 + t * .1), (t, -t, 1), .052))
# ------------------------------------------------------------------ his arms: a fist under his cheek, a hand on the bowl
HK = 2.75; HC = V((-.05, .02, 1.95)); HM = place(HC, HK, (-.42, -.20, .10))
FR = V((-.41, -.27, 1.53)); ER = KN + V((.0, .03, .17)); ER.z = .78
arm_up(SR, ER, .160, -1); arm_low(ER, FR, .165, -1); n0 = len(F.new); orc_fist(grip_frame(FR + V((.02, .0, .06)), (.25, -.1, 1), ER), -1, 3.0); keep(F.new[n0:], 1.6)
EL = V((.60, -.22, .82)); HL = BW + V((BR * .80, BR * .42, BH + .02)); arm_up(SL, EL, .175, 1); arm_low(EL, HL + V((.02, .02, .05)), .160, 1); n0 = len(F.new); orc_fist(grip_frame(HL, V((-.55, .85, 0)), EL), 1, 2.9); keep(F.new[n0:], 1.6)
def cuff(a, b, t, r, pal, w=.034, out=.022): a, b = V(a), V(b); d = (b - a).normalized(); X = d.orthogonal().normalized(); return keep(hoop(a.lerp(b, t), X * r, d.cross(X) * r, w, out, 9, pal, .8), 2.4)
cuff(ER, FR, .80, .118, 'metal', .036, .030); detail(cuff(EL, HL + V((.02, .02, .05)), .72, .142, 'leather', .046, .022))
# a second, shorter cape over his shoulders, a pan's lid for a brooch
def mant(u, v): a = mix(.50, 2 * pi - .50, u); i = int(round(u * 16)); w = v * (1 - (.20 if i % 2 else 0) * (v > .9)); k = mix(1, squarish(a, 3.2), w); return V((S(a) * k * mix(.24, .86, w ** .72), KY - .06 - C(a) * k * mix(.20, .50 + .10 * (C(a) > 0), w ** .8), 1.63 - (.54 + .12 * S(a) * (S(a) < 0)) * w ** 2.1 + (.02 if i % 2 else -.01) * v))
MT = keep(sheet(mant, 16, 4, .020, 'field', 'ink', 1.5, 25, ref=(0, KY, 1.1)), 9); MT['freev'] = [0.] * len(MT.data.vertices); keep(beaten_edge(mant, 16, (0, KY, 1.1), .021), 1.5)
def mpatch(i0, i1, v0, v1, pal, sd):
    rg = random.Random(sd); P = [(i0, v0), (i1, v0), (i1, v1), (i0, v1)]; P = [(i + rg.uniform(-.12, .12), v + rg.uniform(-.03, .03)) for i, v in P]; bl = lambda p, q: tuple(mix(mix(P[0][k], P[1][k], p), mix(P[3][k], P[2][k], p), q) for k in (0, 1))
    def pt(i, v): a = min(int(i), 15); b = min(int(v * 4), 3); g = lambda x, y: mant(x / 16, y / 4); return g(a, b).lerp(g(a + 1, b), i - a).lerp(g(a, b + 1).lerp(g(a + 1, b + 1), i - a), v * 4 - b)
    def nr(i, v): n = (pt(i + .3, v) - pt(i - .3, v)).cross(pt(i, min(v + .08, .99)) - pt(i, v - .08)).normalized(); return n if n.dot(pt(i, v) - V((0, KY, 1.0))) > 0 else -n
    o = lambda c, d: (pt(*c) + nr(*c) * d, nr(*c)); m, n = 4, 3; keep(raw([o(bl(a / m, b / n), .016)[0] for a in range(m + 1) for b in range(n + 1)], [(a * (n + 1) + b, (a + 1) * (n + 1) + b, (a + 1) * (n + 1) + b + 1, a * (n + 1) + b + 1) for a in range(m) for b in range(n)], pal, .7, 0., lambda c: c - V((0, KY, 1.0))), 1.5)
    for (p0, q0), (p1, q1) in (((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0))):
        for t in (.25, .75): p, q = mix(p0, p1, t), mix(q0, q1, t); A, B = (o(bl(.5 + (p - .5) * k, .5 + (q - .5) * k), .028) for k in (.78, 1.2)); detail(rib([A, ((A[0] + B[0]) / 2, A[1]), B], .010, 'ink', ends=(.7, .7)))
mpatch(1.4, 2.9, .42, .82, 'mark', 1); mpatch(12.6, 13.9, .45, .85, 'hide', 2); mpatch(8.3, 9.7, .42, .80, 'leather', 3)
for i in range(13):
    a = 2 * pi * (i + .5) / 13; d = V((S(a) * 1.25, -C(a), 0)); c = V((0, KY - .06, 1.60)); keep(leaf([c + d * .20 + UP * .06, c + d * .36 + UP * .06, c + d * .50 - UP * .06, c + d * .58 - UP * .22], [.075, .105, .085, 0], .4, d + UP * .8, 0, 'fur', 1., 0), 1.4)
# ------------------------------------------------------------------ the head
T(loft([ring((mix(0, HC.x, t), mix(KY - .06, HC.y + .10, t), mix(1.46, 1.84, t)), r, None, 8) for t, r in ((0, .22), (1, .24))]), 'ink', 0)
n0 = len(F.new); sk = orc_head(U, HM, None, None, .86, face=False, nose=False); T(sk, 'skin', 1.2); T(F.new[n0 + 6], 'metal', .8); keep(F.new[n0:], 2); H_ = lambda *q: V(q)
A = lambda o, k=2.: keep(on(HM, o), k)
for s in (-1, 1):        # eyes like a dog's at a table, brows that beg
    A(leaf([H_(s * .012, -.112, -.004), H_(s * .056, -.118, .000), H_(s * .108, -.082, -.010)], [.030, .050, .020], .35, (s * .3, -1, .1), 0, 'ink', 0)); e = H_(s * .058, -.112, .002); d = V((s * .10 - .02, -1, .34)).normalized(); A(T(ball(.0385, e, (1, .72, 1), 9, 6), 'mark', .5))
    X = d.cross(UP).normalized(); Y = X.cross(d); q = lambda x, y, o: e + d * (.0385 * .80 + o) + X * x + Y * y
    A(raw([q(.0235 * C(a), .0255 * S(a), .004) for a in [2 * pi * i / 8 for i in range(8)]], [tuple(range(8))], 'ink', 0., 0., d), 9); A(raw([q(-.008 + .0095 * C(a), .010 + .0105 * S(a), .007) for a in [2 * pi * i / 5 for i in range(5)]], [tuple(range(5))], 'glow', 0., 1., d), 9)
    A(leaf([H_(s * .010, -.128, .060), H_(s * .052, -.142, .052), H_(s * .100, -.108, .018), H_(s * .126, -.060, -.018)], [.016, .021, .019, 0], .9, (s * .3, -1, .35), 0, 'skin', .9, 30)); A(leaf([H_(s * .004, -.142, .092), H_(s * .050, -.160, .076), H_(s * .104, -.126, .038), H_(s * .146, -.080, -.012)], [.012, .025, .022, 0], .8, (s * .3, -1, .6), 0, 'hair', .8))
    A(leaf([H_(s * .040, -.138, -.048), H_(s * .088, -.118, -.046), H_(s * .122, -.050, -.010)], [.016, .026, .004], .6, (s * .5, -1, .2), 0, 'skin', .6, 30))
    E = [H_(s * .108, .0, -.004), H_(s * .185, .030, .012), H_(s * .270, .045, -.004), H_(s * .345, .045, -.050)]; A(leaf(E, [.028, .044, .028, 0], .35, (s * .30, -1, .25), 6, 'skin', .9, 40)); on(HM, leaf([E[0].lerp(E[1], .4) + V((0, -.013, .003)), E[1] + V((s * .012, -.017, .004)), E[2] + V((0, -.012, .003))], [.006, .020, 0], .3, (s * .30, -1, .25), 0, 'ink', 0))
A(T(tube([(0, -.112, .040), (0, -.140, .012), (.002, -.168, -.022), (.004, -.160, -.050)], [.014, .022, .040, .018], 8, 6, up=(0, -1, 0), smooth=40), 'skin', .9))
for s in (-1, 1): on(HM, leaf([(s * .010, -.192, -.050), (s * .030, -.170, -.052)], [.008, .004], .5, (0, -1, -.5), 0, 'ink', 0))
for s in (-1, 1):      # lank hair under the crown
    for x, y, L, w in ((.108, .02, .13, .030), (.098, .075, .17, .034), (.050, .115, .20, .038)): on(HM, keep(leaf([(s * x, y, .085), (s * x * 1.25, y * 1.10 + .01, .02), (s * x * 1.28, y * 1.15 + .02, .085 - L)], [w, w, 0], .4, (s * x, y - .02, .02), 0, 'hair', .9), 1.5))

# ------------------------------------------------------------------ the crown: a bent hoop with the kitchen and the scrap heap stuck in it
CM = HM @ Matrix.Translation((.004, .018, .092)) @ Euler((.10, .10, 0)).to_matrix().to_4x4(); CR = .124; cp = lambda a, r=CR, z=0.: CM @ V((S(a) * r * .98, -C(a) * r, z))
keep(T(loft([[cp(2 * pi * i / 12, CR + dr, z + .006 * (i % 2)) for dr, z in ((-.008, -.022), (.006, -.022), (.012, 0), (.008, .026), (-.008, .026))] for i in range(12)], closed=True, smooth=0), 'metal', 1.), 2)
def flat(M, P, th, pal, ink=.8): return keep(T(loft([[M @ V((x, y, z)) for x, z in P] for y in (-th, th)], (True, True), 0), pal, ink), 2.5)
def bit(kind, a, k=1., tilt=0., out=.36):
    """One thing stuck in the hoop: z up along it, flat side out."""
    o = (cp(a, 1.) - cp(a, 0.)).normalized(); up = (CM.to_3x3() @ UP).normalized(); t = up.cross(o).normalized(); M = frame(cp(a, CR + .004, -.010), up + o * out + t * tilt, o) @ Matrix.Diagonal((k, k, k, 1)); R = M.to_3x3()
    if kind == 'fork':
        flat(M, [(-.022, 0), (.022, 0), (.020, .17), (.085, .22), (.092, .42), (.066, .42), (.050, .27), (.018, .27), (.013, .44), (-.013, .44), (-.018, .27), (-.050, .27), (-.066, .42), (-.092, .42), (-.085, .22), (-.020, .17)], .014, 'steel')
    if kind == 'spoon':
        flat(M, [(-.020, 0), (.020, 0), (.018, .17), (.062, .23), (.078, .31), (.055, .40), (0, .44), (-.055, .40), (-.078, .31), (-.062, .23), (-.018, .17)], .016, 'steel'); keep(raw([M @ V((x, -.018, z)) for x, z in ((0, .22), (.040, .25), (.052, .31), (.036, .375), (0, .40), (-.036, .375), (-.052, .31), (-.040, .25))], [tuple(range(8))], 'iron', 0., 0., R @ V((0, -1, 0))), 9)
    if kind == 'sword':
        flat(M, [(-.060, .10), (.060, .10), (.058, .27), (.024, .31), (.030, .38), (-.012, .40), (-.030, .47), (-.056, .44)], .016, 'steel'); flat(M, [(-.110, .075), (.110, .075), (.095, .125), (-.095, .125)], .028, 'metal', .7); T(tube([M @ V((0, 0, -.02)), M @ V((0, 0, .09))], [.020 * k * 1., .020 * k], 5, 2, smooth=0), 'leather', .5); keep(raw([M @ V((x, -.019, z)) for x, z in ((-.016, .125), (.012, .125), (.006, .30), (-.020, .34))], [(0, 1, 2, 3)], 'iron', 0., 0., R @ V((0, -1, 0))), 9)
for i, (kind, a, k, tl) in enumerate((('fork', 0., 1.12, .0), ('sword', .80, 1., .12), ('spoon', 1.62, 1.0, .12), ('fork', 2.45, .95, .10), ('sword', 3.3, .95, .0), ('spoon', -2.3, .95, -.1), ('fork', -1.55, 1., -.16), ('spoon', -.78, 1.02, -.08))): U.use('whole' if i in (2, 5) else 'base'); bit(kind, a, k, tl)
U.use('base')
U.use('whole'); pennant(PT[-1] - UP * .08, .62, .13, V((.9, .35, 0)), .10, .05, 7); U.use('base')
# ------------------------------------------------------------------ small beggars' hands with bowls
CUPS = []
def cup(M, x, z, L, k=1.):
    """An arm out of the dark, a bowl in its hand. M: the doorway."""
    a, h = M @ V((x, .10, z * .75)), M @ V((x * 1.15, -L, z)); keep(limb(a, h, [(0, .034 * k), (.7, .038 * k), (1, .030 * k)], 'skin', 6, .8, 0, UP, 40), 1.5); c = h + (h - a).normalized() * .06 * k + UP * .035 * k
    keep(T(loft([ring(c + UP * z_ * k, r * k, None, 7) for z_, r in ((-.055, .040), (-.01, .085), (.035, .098), (.035, .078))], (True, True), 0), 'brass', .9, back=('ink', lambda p: p.normal.z > .8)), 1.6); detail(T(ball(.042 * k, h, (1.1, 1, .8), 6, 4), 'skin', .7)); keep(coin(c + UP * .036 * k, (.15, -.2, 1), .062 * k, .4), 9); CUPS.append(c + UP * .03 * k)
cup(DR['f', 1], .02, .30, .12); cup(DR['f', -1], .10, .28, .02, .9); cup(DR['s', 1], -.05, .30, -.03); cup(DR['s', -1], .06, .28, -.03); cup(DR['b', 1], .05, .30, -.03); cup(DR['b', -1], -.05, .28, -.03)
# ------------------------------------------------------------------ the ground
for x, y, rx, ry, h, a, sd in ((-1.38, -.44, .08, .12, .10, 0, 1), (.0, .90, .20, .06, .08, 0, 2), (1.36, -.40, .07, .10, .09, 0, 3)): mound(x, y, rx, ry, h, a, 8, sd)
for a in ((-.90, -.90, .12, .06, .05, 0), (1.05, -.88, .10, .06, .04, 0)): drift(*a, seed=int(abs(a[0] * 77)))
bones(-.86, -.70, 1., .3); pebbles(((-.25, -.93, .025), (1.16, -.74, .03), (.98, -.93, .02)))
U.use('worn')
for i, j in ((4.3, 1.4), (N_ - 6.4, 2.6), (15.5, 1.2)): arrow(cl(i, j), cn(i, j), (.1, -.1, .3))
for i, j in ((5.6, 2.9), (N_ - 3.0, 3.8), (18.2, 1.8)): hole(lambda t, v: (cl(t * NU, v * NV), cn(t * NU, v * NV)), i / NU, j / NV, .022, .09, False)
U.use('base')
B1 = frame(cl(19.5, 3.2), cl(19.5, 2.4) - cl(19.5, 4.0), cn(19.5, 3.2)) @ Matrix.Diagonal((1.05, 1.05, 1.05, 1))
SF = frame(cl(3.1, 2.7), cl(3.1, 2.0) - cl(3.1, 3.5), cn(3.1, 2.7)) @ Matrix.Diagonal((.85, .85, .85, 1))
U.kit(sign=[{'M': B1, 'on': [CL]}, {'M': SF, 'on': [CL]}], beacons={'at': BW + UP * (BH + .10), 'k': 1.25}, embers=[{'at': CUPS[i], 'k': .8} for i in (0, 3)], spires={'at': (0, KY + .10, 1.62), 'r': .42, 'k': .74},
      crowns=[{'at': (s * PX[s], PY[s], PZ[s] + .02), 'r': .12, 'k': .66} for s in (-1, 1)], ridges=[{'pts': [V((s * x, spine(s, x), z)) for x, z in ((.62, 1.30), (.82, 1.18))], 'k': .5, 'yaw': 0} for s in (-1, 1)],
      horns=[{'at': DR['f', s] @ V((s * .24, -.02, .30)), 's': s, 'k': .7} for s in (-1, 1)], arcs=[((-.2, 0, 2.5), PT[-1]), ((.2, 0, 2.5), PT[1]), (PT[1], BW + UP * .95)], no_feet=[(.68, -.8), (-.58, -.8), (.06, -.95)])
small(.14); standard(U); count(U)
if os.environ.get('TRIS'): weigh(24)
settle(U)
for g in F.groups:       # the copper coils under the bolts may be cut, the bolts not
    if 'Storm' in g:
        for o in F.groups[g]: keep(o, 1.5) if len(o.data.polygons) > 75 else None
U.finish(light=2400)
