"""The Gilded Vault, Ink Legend: a round vault door as high as the house, a sun of gold on the crack of a broken colossal shield. It stands ajar on its crane hinge and light pours out of the gap.
The two halves of the shield, mended with gold like Aurum himself, lean on the marble porches either side and are the roofs of the front; behind them the strongroom lies like a barrel under enamel plates."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_automata import *
U = InkBuilding('n_aurum'); U.palette(iron=IRON, stone=('#b9b2c6', '#7f7893', '#332c44')); U.use('base'); U.door = V((.93, -.70, 0)); U.door_r = .17; U.guard = 1.20
TA = .36; FY = -.33; FM = frame((0, FY, 0), (0, S(TA), C(TA)), (0, -C(TA), S(TA)))        # the front: one plane that leans back; x along, h up it, o out of it
FP = lambda x, h, o=0.: FM @ V((x, -o, h)); FN = FM.to_3x3() @ V((0, -1, 0)); FU = FM.to_3x3() @ UP
HC, R0, R1 = .97, .70, .93                  # the middle of the hole, its radius, the frame's
def circ(r, o, n=20, ph=0., M=FM @ Matrix.Translation((0, 0, HC))): return [M @ V((S(2 * pi * i / n + ph) * r, -o, C(2 * pi * i / n + ph) * r)) for i in range(n)]
def far(fn, *a, **k):
    """What the light copy leaves out, all its parts."""
    n = len(F.new); fn(*a, **k); detail(F.new[n:])
def pen(P, w, pal='metal', core='glow', n=FN, k=.42, th=.5):
    """A mended crack: a jagged bead of gold with light in its middle. P = [point], n the way out."""
    m = len(P); W_ = [w * (.75 if i % 2 else 1.1) for i in range(m)]; W_[-1] = 0; keep(leaf(P, W_, th, n, 0, pal, .7), 2)
    if core: d = V(n).normalized(); leaf([p + d * w * th * .75 for p in P[:-1]] + [P[-2].lerp(P[-1], .6) + d * w * th * .5], [q * k for q in W_[:-1]] + [0], .5, n, 0, core, 0)['own_detail'] = 1
# ------------------------------------------------------------------ the strongroom: a barrel, marble below, lapped enamel above
B0 = [FM @ V((S(2 * pi * i / 20) * .84, .02, C(2 * pi * i / 20) * .84 + HC)) for i in range(20)]; ZC = HC * C(TA); BY = .93
def bar(t, r=.84):
    """The ring at t = 0 (behind the frame) .. 1 (the back wall)."""
    a = 2 * pi / 20; q = r / .84; c0 = FM @ V((0, .02, HC)); return [(c0 + (B0[i] - c0) * q).lerp(V((S(a * i) * r, BY, ZC + C(a * i) * r)), t) for i in range(20)]
T(loft([[V((p.x, p.y, max(p.z, 0.))) for p in bar(t, .80)] for t in (0, 1)], (True, True), 25), 'plate', 1.4)
IDX = [i % 20 for i in range(-6, 7)]        # the upper half and a little more
def bplate(t0, t1, r0, r1, pal='field', ink=1.4):
    a, b, c, d = bar(t0, r0), bar(t1, r1), bar(t1, r1 - .05), bar(t0, r0 - .05); rs = [[a[i], b[i], c[i], d[i]] for i in IDX]; return keep(T(loft(rs, (True, True), 25), pal, ink), 2)
for j in range(3): bplate(.02 + .31 * j, .36 + .31 * j, .90, .855, 'plate', 1.2)
for t in (.33, .64, .965):
    r = .925 if t > .9 else .915; a, b, c, d = bar(t - .02, r - .06), bar(t - .012, r), bar(t + .035, r), bar(t + .045, r - .06); keep(T(loft([[a[i], b[i], c[i], d[i]] for i in IDX], (True, True), 25), 'metal', .9), 2)
# its back wall: a gold ring with eight studs, a barred round light
BM = frame((0, BY, ZC), UP, (0, 1, 0)); disc_ = lambda r, n=16: [(S(2 * pi * i / n) * r, C(2 * pi * i / n) * r) for i in range(n)]
dec(BM, disc_(.60), 'ink', .006); dec(BM, disc_(.50), 'glow', .012, [clamp(.6 + z * .9 - x * .5) for x, z in disc_(.50)])
rail([BM @ V((x, -.01, z)) for x, z in disc_(.60)], [(0, 1, 0)] * 16, .055, .045, 'metal', .9, closed=True)
for i in range(8): a = 2 * pi * (i + .5) / 8; rivet(BM @ V((S(a) * .735, 0, C(a) * .735)), (0, 1, 0), .042) if C(a) * .735 + ZC > .3 else None
wheel(frame((-.10, BY + .05, ZC + .10), (0, 1, 0), UP), .36, 12, .030, 'metal', 5, 1.); far(cog, frame((.24, BY + .04, ZC - .18), (0, 1, 0), UP), .19, 9, .028, 'iron', .8); far(cog, frame((.30, BY + .04, ZC + .17), (0, 1, 0), UP), .13, 8, .026, 'metal', .7)
# ------------------------------------------------------------------ the porches: marble, two columns each, an entablature that carries the shield
def porch(s):
    xs = sorted((s * .74, s * 1.36)); W = wall4(xs[0], xs[1], -.20, .86, .70, 'plate', .04, .0); so = 1 if s > 0 else 3
    SH_ = Matrix.Translation((0, -.014, 0))
    for u in (.36, .74): window(W(so, u, .16) @ SH_, .070, .36, sill='metal')
    window(W(2, .32 if s > 0 else .68, .16) @ SH_, .070, .36, sill='metal'); wallstones(W(so, .5, 0), [(-.42, -.24, .36), (.02, .16, .14)], 3 + s)
    M_ = W(so, .5, 0); M = W(0, .5, 0); dec(M, [(-.29, .05), (.29, .05), (.29, .62), (-.29, .62)], 'ink', .006); window(M @ Matrix.Translation((0, -.004, .12)), .085, .42)
    pen([M_ @ V((x, -.012, z)) for x, z in (((-.40, .60), (-.26, .46), (-.29, .38), (-.12, .22), (-.10, .08)) if s > 0 else ((.40, .62), (.24, .50), (.28, .40), (.10, .30), (.04, .12)))], .030, n=(s, 0, 0))
    # floor step, columns, entablature
    T(loft([[V((x, y, z)) for x, y in ((min(s * .80, s * 1.46), y0), (max(s * .80, s * 1.46), y0), (max(s * .80, s * 1.46), -.15), (min(s * .80, s * 1.46), -.15))] for z, y0 in ((0, -.50), (.07, -.50), (.075, -.485))], (False, True), 0), 'plate', 1.)
    for x in (1.00, 1.34):
        c = V((s * x, -.385, 0)); R = lambda r, z, n=8: [c + V((r * S(2 * pi * i / n + pi / n), -r * C(2 * pi * i / n + pi / n), z)) for i in range(n)]
        T(loft([R(.082, .10), R(.060, .60)], (False, False), 0), 'plate', 1.1); T(loft([R(.105, .07), R(.110, .10), R(.084, .135)], (False, True), 0), 'metal', .8); T(loft([R(.062, .555), R(.110, .62), R(.110, .66)], (True, True), 0), 'metal', .8)
    e0, e1 = sorted((s * .84, s * 1.44)); T(loft([[V((x, y, z)) for x, y in ((e0, -.47 - o), (e1 + o * (s > 0), -.47 - o), (e1 + o * (s > 0), .90), (e0 - o * (s < 0), .90))] for z, o in ((.655, -.02), (.67, .02), (.80, .02), (.82, .045), (.86, .045))], (True, True), 0), 'plate', 1.2)
    P = [V((s * .86, -.495, .735)), V((s * 1.465, -.495, .735)), V((s * 1.465, .88, .735))]; rail(P, [(0, -1, 0), (s, -1, 0), (s, 0, 0)], .030, .026, 'metal', .7)
    # its own low gable, and the roof behind the shield
    cx = s * 1.14; T(loft([[V((x, y, z)) for x, z in ((cx - .31, .85), (cx + .31, .85), (cx, 1.09))] for y in (-.455, -.02)], (True, True), 0), 'plate', 1.)
    G = hroof(cx, -.47, .02, .865, 1.13, .38, ov=.05, prow=(.03, 0), rise=(.03, 0), nt=2, ink=1.3); keep(F.new[-1], 3); ridge(G, .022, k=2); tiles(G(s), [(.30, .50), (.55, .25), (.78, .55)]); tiles(G(-s), [(.35, .3), (.65, .5)]); leaf([V((cx, -.50, 1.12)), V((cx, -.55, 1.20)), V((cx, -.555, 1.36))], [.034, .044, 0], .6, (0, -1, 0), 0, 'metal', .8)
    for q in (-1, 1): p0, p1 = G.P(q, 0, 0), G.P(q, 0, 1); keep(leaf([p0 + V((0, -.012, -.01)), p1 + V((0, -.012, -.01))], [.034, .034], .7, (0, -1, 0), 0, 'metal', .7), 2)
    dec(frame((cx, -.456, .87), UP, (0, -1, 0)), [(S(2 * pi * i / 8) * .062, .085 + C(2 * pi * i / 8) * .062) for i in range(8)], 'ink', .004); dec(frame((cx, -.456, .87), UP, (0, -1, 0)), [(S(2 * pi * i / 8) * .042, .085 + C(2 * pi * i / 8) * .042) for i in range(8)], 'glow', .008, .9)
    def f(u, v): z = mix(1.34, .84, v ** .8); y0 = FY + z * S(TA) / C(TA) + .10; return V((s * mix(.62, 1.50, v), mix(y0, .97, u), z))
    lap(f, 4, 3, .04, w=.028, spine=False, hemk=(1, 1, 1), ref=(s * .5, .4, .2), strokes=((.6, .3, .3), (.82, .5, .25)))
for s in (-1, 1): porch(s)
MASTS = V((-1.02, .70, .9)); T(tube([MASTS, MASTS + UP * 1.98], [.034, .020], 6, 2, smooth=0), 'iron', .8); finial(MASTS + UP * 1.98, .22, .030, 2); pennant(MASTS + UP * 1.80, 1.05, .17, (.93, .36, 0), .08, .07, 12)
# ------------------------------------------------------------------ the shield, broken in two
XO, HT, RC = 1.40, 2.52, .34         # half its width, the height of its arched top, the round of its corners
def top_(x): return HT - .13 * (x / XO) ** 2
def out_(t):
    """Its outline from the break along the top (0) round the corner and down the side (1)."""
    P = [(.10, top_(.10)), (.55, top_(.55)), (XO - RC, top_(XO - RC)), (XO - RC * .42, HT - .20), (XO - .03, HT - .40), (XO, HT - .62), (XO, 1.45), (XO, .84)]; return P
BRK = {-1: [(.86, .30), (1.86, .20), (1.99, .06), (2.12, .17), (2.26, .02), (2.39, .13), (2.53, .04)], 1: [(.86, .30), (1.86, .20), (1.98, .07), (2.12, .20), (2.25, .06), (2.37, .18), (2.51, .11)]}
SLIP = {-1: (.055, .0), 1: (.075, -.07)}          # how far each half has leaned out, and sunk
bow = lambda x: -.02 - .17 * (abs(x) / 1.45) ** 2
SP = lambda s, x, h, o=0.: FP(s * (x + (h - .85) * SLIP[s][0]), h + SLIP[s][1] - x * SLIP[s][0], bow(x) + o); SN = lambda s, x: (FN + V((s * .25 * x / 1.45, 0, 0))).normalized()
def brk(s, h):
    q = BRK[s]
    for a, b in zip(q, q[1:]):
        if h <= b[0]: return mix(a[1], b[1], clamp((h - a[0]) / (b[0] - a[0])))
    return q[-1][1]
def half(s):
    HS = [q[0] for q in BRK[s]][::-1]; nv = len(HS) - 1; O_ = out_(0)
    side = [(XO - RC, top_(XO - RC)), (XO - RC * .42, HT - .20), (XO - .03, HT - .40), (XO, HT - .62), (XO, 1.75), (XO, 1.4), (XO, .84)]
    def fn(u, v):
        j = int(round(v * nv)); h0 = HS[j]; x0 = brk(s, h0); x1, h1 = side[j]; x = mix(x0, x1, u); h = mix(h0, h1, u) if j else top_(x); return SP(s, x, h)
    keep(sheet(fn, 5, nv, .08, 'field', 'field', 1.7, 24, ref=(0, 1.6, .9)), 3)
    P = [(brk(s, HS[0]), top_(.05)), (.40, top_(.40)), (.75, top_(.75))] + side[:3] + side[3:4] + [(XO, 1.5), (XO, .84)]; m = len(P)
    keep(rail([SP(s, x, h) for x, h in P], [SN(s, x) for x, h in P], .070, .060, 'metal', 1.2), 3)
    q = [(.24, top_(.3) - .15), (.70, top_(.70) - .15), (XO - RC - .04, top_(XO - RC) - .15), (XO - .27, HT - .34), (XO - .165, HT - .50), (XO - .15, HT - .66), (XO - .15, .90)]; leaf([SP(s, x, h, .010) for x, h in q], [.016] * len(q), .5, SN(s, .8), 0, 'mark', .3)
    for x, h in ((XO - RC * .55, HT - .20),): rivet(SP(s, x, h, .05), SN(s, x), .06)
    E = [SP(s, x, h, .006) for h, x in BRK[s][1:]]; keep(rail(E, [SN(s, .2)] * len(E), .034, .050, 'metal', .9, ws=[1, 1.2, .8, 1.2, .8, 1]), 3)
    # behind: two bands of steel, and the strut that holds it up
    for h in (1.55, 2.12): keep(rail([SP(s, x, h, -.09) for x in (.22, .6, 1.0, XO - .08)], [-SN(s, x) for x in (.22, .6, 1.0, XO - .08)], .040, .035, 'steel', .8), 1.5)
    a = SP(s, .95, 2.05, -.10); beam(a, V((s * .95, .88, .95)), .040, 'iron', .8, 6); beam(SP(s, .95, 2.32, -.10), SP(s, .95, 1.4, -.10), .045, 'iron', .8, 6)
half(-1); half(1)
for s, x0, h0, x1, h1 in ((-1, .98, 2.20, .80, 2.12), (-1, 1.10, 2.06, .96, 1.98), (-1, .30, 1.98, .40, 2.06), (1, 1.12, 2.24, .94, 2.18), (1, 1.18, 2.10, 1.08, 2.04), (1, .95, 1.44, 1.04, 1.56), (1, .92, 1.34, .98, 1.42)): detail(rib([(SP(s, x, h, .012), SN(s, x)) for x, h in ((x0, h0), ((x0 + x1) / 2 + .01, (h0 + h1) / 2 - .008), (x1, h1))], .011, 'ink'))
SEAM = lambda o, n: raw([FP(-.42, 1.5, o), FP(.42, 1.5, o), FP(.42, 2.24, o), FP(.10, 2.30, o), FP(-.02, 2.22, o), FP(-.30, 2.28, o)], [(0, 1, 2, 3, 4, 5)], 'glow', 0., [1, 1, .8, .5, .5, .8], n)
SEAM(-.055, FN); SEAM(-.060, -FN)
V1 = lambda s, w, *q: pen([SP(s, x, h, .016) for x, h in q], w, n=SN(s, q[len(q) // 2][0]))
V1(-1, .042, (.13, 2.39), (.34, 2.20), (.44, 2.24), (.64, 1.98), (.78, 2.01), (1.06, 1.72), (1.10, 1.54), (1.24, 1.42)); V1(-1, .030, (.64, 1.99), (.70, 2.18), (.86, 2.22), (.92, 2.32))
V1(1, .042, (1.36, 1.98), (1.16, 1.86), (1.10, 1.70), (.94, 1.66)); V1(1, .038, (.20, 2.12), (.42, 2.18), (.54, 2.05), (.76, 2.13), (.90, 2.02), (1.02, 2.07)); V1(1, .028, (.54, 2.05), (.60, 1.90), (.74, 1.84)); V1(1, .030, (1.10, 1.70), (1.18, 1.52), (1.12, 1.40), (1.20, 1.26))
# ------------------------------------------------------------------ the frame of the door
FRZ = [(R0 - .03, -.10), (R0 - .02, .10), (R0 + .035, .145), (R1 - .07, .145), (R1, .08), (R1, -.08)]
keep(T(loft([circ(r, o, 24) for r, o in FRZ], (False, False), 20), 'metal', 1.6), 3)
fr = T(loft([circ(r, o, 24) for r, o in ((R0 + .045, .146), (R0 + .060, .158), (R1 - .095, .158), (R1 - .080, .146))], (False, False), 20), 'plate', .8); keep(fr, 2)
for i in range(12): a = 2 * pi * (i + .5) / 12; rivet(FP(S(a) * (R0 + R1 - .035) / 2, HC + C(a) * (R0 + R1 - .035) / 2, .158), FN, .042)
for i in range(-4, 5):          # its points, as on the halo he lost
    a = i * .44; d = FP(S(a), C(a)) - FP(0, 0); keep(leaf([FP(0, HC, .04) + d * (R1 - .02), FP(0, HC, .06) + d * (R1 + .07), FP(0, HC, .03) + d * (R1 + (.24 if i % 2 == 0 else .15))], [.085, .062, 0], .5, FN, 0, 'metal', .9), 2.5) if i else None
# the hole: black reveal, light in hard steps
T(loft([circ(R0 - .02, .06, 24), circ(R0 - .06, -.02, 24)], (False, False), 20), 'ink', 0, )
raw(circ(R0 - .02, .004, 24), [tuple(range(24))], 'ink', 0., 0., FN)
LC = HC + .02; hx = .13          # the middle of the light: it stands off the hole's own, where the door leaves it open
def blaze(n, r0, r1, o, pal, fr, seed=3, k=1.):
    rg = random.Random(seed); P = []
    for i in range(2 * n):
        a = 2 * pi * i / (2 * n); r = r1 * rg.uniform(.80, 1.) if i % 2 == 0 else r0 * rg.uniform(.9, 1.1); q = V((hx + S(a) * r, LC + C(a) * r)); d = V((q.x, q.y - HC, 0)); m = R0 - .035; q = q if d.length < m else V((d.x * m / d.length, HC + d.y * m / d.length)); P.append(FP(q.x, q.y, o))
    c = FP(hx, LC, o); return raw([c] + P, [(0, 1 + i, 1 + (i + 1) % (2 * n)) for i in range(2 * n)], pal, 0., [fr[0]] + [fr[1] if i % 2 == 0 else fr[2] for i in range(2 * n)], FN)
for r, x in ((.60, .02), (.49, .05)): T(loft([[FP(x + S(2 * pi * i / 20) * q, HC + .01 + C(2 * pi * i / 20) * q, o) for i in range(20)] for q, o in ((r, .010), (r - .035, .016))], (False, False), 20), 'metal', 0)['own_detail'] = 1
keep(blaze(11, .36, .74, .022, 'glow', (.25, .0, .15), 5), 9); keep(blaze(9, .25, .50, .030, 'glow', (1.3, .8, 1.), 8), 9)
# ------------------------------------------------------------------ the door itself
TH = math.radians(-23); DM = FM @ Matrix.Translation((-.34, -.43, HC)) @ Matrix.Rotation(TH, 4, 'Z'); DN = DM.to_3x3() @ V((0, -1, 0)); dq = lambda r, a, o=0.: DM @ V((S(a) * r, -o, C(a) * r)); DR = .69
dc = lambda r, o, n=24: circ(r, o, n, 0., DM)
T(loft([dc(r, o) for r, o in ((.50, -.17), (.58, -.15), (.60, -.03), (.60, .0))], (True, False), 20), 'steel', 1.)
keep(T(loft([dc(r, o) for r, o in ((.60, -.035), (DR, -.02), (DR, .055), (DR - .035, .090), (DR - .110, .090), (DR - .125, .045))], (True, False), 20), 'metal', 1.7), 4)
raw(dc(DR - .11, .046), [tuple(range(24))], 'ink', 0., 0., DN); keep(T(loft([dc(DR - .150, .046), dc(DR - .165, .072), dc(.33, .072), dc(.32, .045)], (False, False), 20), 'plate', .9), 3)
keep(T(loft([dc(r, o, 16) for r, o in ((.33, .040), (.29, .040), (.27, .085), (.10, .11), (.08, .11))], (True, True), 20), 'iron', 1.), 3); raw(dc(.335, .046, 16), [tuple(range(16))], 'ink', 0., 0., DN)
for i in range(8): a = 2 * pi * (i + .5) / 8; rivet(dq(.425, a, .066), DN, .050)
for i in range(8):      # its bolts, shot out of the rim into the air
    a = 2 * pi * i / 8 + .2; ax = (dq(1, a) - dq(0, a)); tn = DN.cross(ax); keep(T(loft([ring(dq(r, a, .018), k, None, 6, 2, DN, tn) for r, k in ((.62, .058), (.785, .058), (.80, .040))], (False, True), 0), 'steel', .9), 2)
# the wheel
WR = .27; wo = .20
T(loft([ring(dq(0, 0, o), r, None, 8, 2, DM.to_3x3() @ XX, DM.to_3x3() @ UP) for o, r in ((.10, .075), (wo - .03, .06), (wo - .03, .095), (wo + .035, .085), (wo + .075, .03))], (False, True), 0), 'metal', .9)
keep(rail([dq(WR, 2 * pi * i / 12, wo) for i in range(12)], [DN] * 12, .034, .036, 'metal', 1.1, closed=True), 9)
for i in range(5):
    a = 2 * pi * i / 5 + .35; keep(leaf([dq(.04, a, wo), dq(.20, a, wo), dq(.37, a, wo), dq(.43, a, wo)], [.040, .026, .036, .012], .8, DN, 0, 'metal', .9), 9)
for i in range(8): a = 2 * pi * i / 8 + .2; T(loft([[dq(r, a, o) + (dq(1, a + pi / 2) - dq(0, 0)) * w for w in (-.035, .035)] + [dq(r, a, o - .04) + (dq(1, a + pi / 2) - dq(0, 0)) * w for w in (.035, -.035)] for r, o in ((.20, -.165), (.56, -.165))], (True, True), 0), 'metal', .7)['own_detail'] = 1          # behind: the rods of its bolts
T(loft([dc(r, o, 12) for r, o in ((.24, -.16), (.21, -.22), (.08, -.23))], (False, True), 0), 'metal', .9)
# the crane hinge: a post, two arms, and the cog that swings it
HX = -1.08; hp = lambda h, o=.20: FP(HX, h, o)
T(tube([hp(.02), hp(1.62)], [.060, .060], 8, 2, smooth=0), 'iron', 1.)
for h in (.62, 1.36):
    M = frame(hp(h), FU, FN); T(loft([[M @ q for q in ring((0, 0, z), r, None, 8)] for z, r in ((-.10, .075), (-.085, .108), (.085, .108), (.10, .075))], (True, True), 0), 'metal', 1.)
    e = DM @ V((-.36, .06, h - HC)); keep(leaf([hp(h, .16), hp(h, .16).lerp(e, .45) + UP * .02, e], [.070, .055, .040], .8, FU, 0, 'metal', 1.), 2)
M = frame(hp(1.64), FU, FN); T(loft([[M @ q for q in ring((0, 0, z), r, None, 6)] for z, r in ((-.02, .085), (.03, .085), (.16, .004))], (True, True), 0), 'metal', .9)
M_top = hp(1.80); CG = V((-1.04, -.68, .18)); k0 = len(F.new); wheel(frame(CG, (.0, -.25, 1), (0, -1, 0)), .30, 10, .034, 'metal', 5, 1.1); keep(F.new[k0], 9); T(tube([(CG.x, CG.y, 0), CG], [.10, .07], 6, 2, smooth=0), 'iron', .8)
far(cog, frame((-.70, -.83, .13), (0, -.25, 1), (0, -1, 0)), .15, 9, .03, 'iron', .8)
# ------------------------------------------------------------------ the threshold: round steps, and the light that falls out of the gap
for k, (r, z0, z1) in enumerate(((.70, 0, .07), (.53, .07, .14))):
    rg = lambda q, z: [V((S(a) * (r + q) * .95, -.14 - C(a) * (r + q), z)) for a in [mix(-1.45, 1.45, i / 10) for i in range(11)]] + [V((.5, .1, z)), V((-.5, .1, z))]
    T(loft([rg(.0, z0), rg(.0, z1)], (False, True), 0), 'stone', 1.1); detail(rail(rg(-.035, z1 + .002)[:11], [UP] * 11, .020, .010, 'metal', .3))
def spill(c, a0, a1, n, r0, r1, z, fr, seed):
    """Light on the floor: a fan from c with a drawn, jagged edge."""
    rg = random.Random(seed); m = 2 * n; A = [mix(a0, a1, i / m) for i in range(m + 1)]; pt = lambda a, r: V((c[0] + S(a) * r, c[1] - C(a) * r, z)); In = [pt(a, r0) for a in A]; Out = [pt(a, r1 * (rg.uniform(.92, 1.) if i % 2 else rg.uniform(.60, .72))) for i, a in enumerate(A)]
    raw(In + Out, [(i, i + 1, m + 2 + i, m + 1 + i) for i in range(m)], 'glow', 0., [fr[0]] * (m + 1) + [fr[1]] * (m + 1), UP)
spill((.16, -.20), -.62, 1.15, 4, .0, .46, .148, (1.2, .6), 4); spill((.16, -.20), -.50, 1.02, 4, .52, .84, .010, (.45, .10), 7)
pen([V((-.34, -.62, .150)), V((-.24, -.56, .150)), V((-.20, -.60, .150)), V((-.06, -.50, .150)), V((.00, -.42, .150))], .026, n=UP)
for a in ((-1.42, .93, .06, .05, .04, 0), (1.38, .94, .08, .04, .05, 0)): heap(*a, seed=int(abs(a[0] * 77 + a[1] * 31)))
# ------------------------------------------------------------------ worn
U.use('worn')
arrow(SP(-1, 1.05, 2.2, .01), SN(-1, 1.), (.1, -.1, .4)); arrow(SP(1, 1.10, 1.75, .01), SN(1, 1.), (-.1, -.1, .4))
leaf([SP(1, x, h, .012) for x, h in ((1.02, 2.40), (.95, 2.26), (1.05, 2.16), (.96, 2.02))], [.03, .02, .018, 0], .3, SN(1, 1.), 0, 'ink', 0)
U.use('base')
# ------------------------------------------------------------------ the elements
BC = FP(0, HC + R1 - .02, .05); bowl(BC, .17, .13, 'metal', 8)
TOPS = [SP(s_, x, top_(x) + .03, -.02) for s_, x in ((-1, .50), (-1, .98), (1, .46), (1, .94))]
U.kit(beacons={'at': BC + UP * .13, 'k': .62}, embers=[{'at': M_top, 'k': .75}], spires={'at': FP(0, 2.02, -.16), 'r': .24, 'k': .80}, crowns=[{'at': V((s * 1.14, -.42, 1.10)), 'r': .16, 'k': .50} for s in (-1, 1)], ridges=[{'pts': TOPS[:2], 'k': .55}, {'pts': TOPS[2:], 'k': .55}],
      horns=[{'at': FP(s * .80, .42, .20), 's': s, 'k': .7} for s in (-1, 1)], sign=[], arcs=[(FP(0, 2.5), FP(-1.3, 2.2, -.1)), (FP(0, 2.5), FP(1.3, 2.1, -.1))], no_feet=[(.55, -.95), (-1.04, -.68)])
# the light copy: what is too small to see goes, the round things are cut a little more
for o in F.groups['base']:
    vs = [v.co for v in o.data.vertices]; d = V([max(v[k] for v in vs) - min(v[k] for v in vs) for k in range(3)]).length
    if d < .14 or o.get('own_detail'): detail(o)
    elif 1.6 < o.get('keep', 1.) < 9: keep(o, (2.5 if o['keep'] >= 3 else 1.) if len(vs) > 40 else 3.)
done(U, light=1850)
