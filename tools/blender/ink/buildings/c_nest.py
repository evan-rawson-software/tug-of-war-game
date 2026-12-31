"""Coinwyrm Nest, Ink Legend: a wishing well that gives something back. A round shaft as wide as two tiles, its rim one giant silver coin; out of the square hole a rope of old coins as thick as an arm is drawn up over a bent rib
of bone, and swings across to a windlass on the money changer's booth. Every purse Veyra spends goes in at the slots; what comes up is a Coinwyrm. A hat of lapping scales stands on three ribs behind the hole, coins hang in strings everywhere,
sorted piles wait on the steps, and moss, roots and stone teeth hold on to the shaft."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_dragonkin_ink import *
from ink_build import *
import kits
U = InkBuilding('c_nest', ground='dirt'); U.use('base')
for o in F.new: keep(o, 9)
U.palette(stone=('#c8bb98', '#877b68', '#3c3639'), dirt=('#a08a68', '#74614c', '#372a2a'), own=('#6f9a86', '#3a6157', '#1a2a2e'), brass=('#c98450', '#7c412c', '#361b1e'), iron=('#4a5966', '#2e3a48', '#171c28'), leaf=('#93ae3e', '#56762f', '#23371f'), flesh=('#7fdca0', '#1f8f63', '#0e3b36'),
          skinD=('#39424a', '#232731', '#111218'), bone=('#f6ead0', '#c3a582', '#5d4440'), hide=('#f0ddae', '#b8976f', '#574038'), wood=('#8f5f42', '#5a3729', '#271820'), cloth=('#7d3d4c', '#512637', '#24111b'))
rg = random.Random(7); GREEN, TARN, COP = 'own', 'iron', 'brass'
WX, WY, WR_ = -.50, .0, .80            # the shaft
U.door = V((-1.16, -.84, .30)); U.guard = 1.10; U.door_r = .10
pw = lambda a, r, z: V((WX + S(a) * r, WY - C(a) * r, z))          # a = 0 is the front, + to its right

# ------------------------------------------------------------------ coins
def ccoin(M, r, face='metal', rim='metal', n=9, ink=.7, th=.20):
    """A coin of the rope, seen from its front: a rim, a face, a square hole."""
    h = r * th; R_ = lambda k, y: [V((S(2 * pi * (i + .5) / n) * k * r, y, C(2 * pi * (i + .5) / n) * k * r)) for i in range(n)]
    o = [T(loft([R_(1., h * .4), R_(1., -h), R_(.80, -h * 1.02)], (False, True), 25), rim, ink, back=(face, lambda p: len(p.vertices) == n)), quad(M, .25 * r, -h * 1.12, 'ink')]; on(M, o[0]); return o
def quad(M, k, y, pal, s=1): return raw([M @ V((a * k, y, b * k)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], pal, 0., None, M.to_3x3() @ V((0, -s, 0)))
def disc(M, r, pal='metal', n=8, ink=.6, th=.22):
    """A plain coin, both sides."""
    h = r * th; o = on(M, T(loft([[V((S(2 * pi * i / n) * r, y, C(2 * pi * i / n) * r)) for i in range(n)] for y in (h, -h)], smooth=0), pal, ink)); quad(M, r * .34, -h - .003, 'ink'); detail(quad(M, r * .34, h + .003, 'ink', -1)); return o
KIND = lambda i: (('field', 'metal'), ('metal', 'metal'), ('field', 'metal'), (GREEN, 'metal'), ('field', 'metal'), ('metal', 'metal'), (GREEN, COP))[i % 7]
def garland(P, r=.062, gap=.150, seed=0, face=None):
    """Coins on a cord that hangs between two points."""
    C_ = spline([V(p) for p in P], 25); detail(T(tube(C_[::4], [.011] * 7, 3, 6), 'leather', .4)); L = sum((b - a).length for a, b in zip(C_, C_[1:])); m = max(2, int(L / gap))
    for i in range(m):
        q = (i + .5) / m * 24; j = min(23, int(q)); c = C_[j].lerp(C_[j + 1], q - j); t = (C_[j + 1] - C_[j]).normalized(); side = t.cross(UP); side = side.normalized() if side.length > .1 else V((0, -1, 0)); n = V(face) if face else side * (1 if side.y < 0 else -1); n = (n + V((rg.uniform(-.3, .3), 0, rg.uniform(.0, .35)))).normalized()
        o = disc(frame(c - UP * r * .75, UP + t * rg.uniform(-.3, .3), n), r * (1.15 if i % 3 == 1 else 1), ('metal', 'field', 'metal', COP, 'metal')[(i + seed) % 5], 6); keep(o, 1.) if (i + seed) % 3 == 0 and c.y < .3 else [detail(q_) for q_ in F.new[-3:]]
def pile(x, y, r, n, k=0, lean=(0, 0), pal='metal', z0=0.):
    """A pile of coins, all of a size."""
    h = r * .46; rs = []; tot = V((0, 0, 0))
    for i in range(n):
        c = V((x + lean[0] * (i / max(1, n)) ** 2 + .10 * r * S(i * 2.3 + k), y + lean[1] * (i / max(1, n)) ** 2 + .10 * r * C(i * 1.7 + k), z0 + h * i)); rs += [ring(c + UP * h * .30, r * (1 if i == 0 else .86), None, 7), ring(c + UP * h * .92, r, None, 7)]
    o = T(loft(rs, (False, True), 25), pal, .9); keep(o, 4) if y < -.8 and x > .5 else detail(o); M = frame(c + UP * h * .97, (S(k), C(k), 0), UP)
    for q, p_, e in ((.72, 'field' if k % 3 == 0 else GREEN if k % 3 == 1 else TARN, .002), (.36, pal, .005), (.24, 'ink', .008)):
        if q > .5: raw([c + UP * (h * .95 + e) + V((S(2 * pi * i / 7) * r * q, C(2 * pi * i / 7) * r * q, 0)) for i in range(7)], [tuple(range(7))], p_, 0., None, UP)
        else: raw([M @ V((a * q * r, -e, b * q * r)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], p_, 0., None, UP)

# ------------------------------------------------------------------ the shaft: two round steps, a battered drum of stone, corbels, a star of silver and the coin
def drum(secs, n=14, pal='stone', ink=1.4, ph=0., cap=(False, True), jit=0.): return keep(T(loft([[pw(2 * pi * (i + ph) / n, r * (1 + jit * rg.uniform(-1, 1)), z) for i in range(n)] for z, r in secs], cap, 0), pal, ink), 2)
drum([(0, .985), (.075, .965), (.085, .94)], 12, ink=1.2); drum([(.08, .915), (.155, .895), (.165, .87)], 12, ink=1.1, ph=.5)
N_ = 12; shaft = drum([(.16, .845), (.26, .775), (.60, .715), (.68, .77), (.72, .77)], N_, ink=1.5, cap=(False, False))
st = Tw([(.16, .845, WX, WY), (.26, .775, WX, WY), (.60, .715, WX, WY)], N_); st.ph = -pi / 2
for i, rows in ((0, [(.30, .1, .7)]), (1, [(.42, .3, .95), (.27, .1, .5)]), (2, [(.34, .1, .8)]), (4, [(.40, .2, .9)]), (5, [(.30, .1, .7)]), (7, [(.38, .2, .8)]), (8, [(.29, .3, .9)]), (10, [(.40, .1, .7)]), (11, [(.33, .3, .9)])): stones(st, i, rows, i)
for a, w in ((-.02, .050), (.64, .055), (1.30, .055), (2.02, .06), (2.98, .06), (-2.62, .06), (-1.95, .06), (-1.08, .055)):          # piers, leaning on it like fingers
    d = V((S(a), -C(a), 0)); t = V((C(a), S(a), 0)); b = V((WX, WY, 0)); keep(T(loft([[b + d * (q - .10) - t * w * k + UP * z, b + d * q - t * w * k * .55 + UP * z, b + d * (q + .012) + UP * z, b + d * q + t * w * k * .55 + UP * z, b + d * (q - .10) + t * w * k + UP * z] for z, q, k in ((.10, .945, 1.35), (.24, .845, 1.), (.52, .770, .9), (.70, .835, 1.2))], (False, True), 0), 'stone', 1.2), 1.4)
T(loft([[pw(2 * pi * i / 12, q, z) for q, z in ((.76, .225), (.812, .235), (.800, .285), (.75, .295))] for i in range(12)], closed=True, smooth=0), 'metal', .9)
CM = Matrix.Translation((WX, WY, .775)) @ Matrix.Rotation(.075, 4, 'X')          # the coin lies a little toward the front
cp_ = lambda a, r, z: CM @ V((S(a) * r, -C(a) * r, z)); NR = 16
for k, (nn, r0, r1, z, ph) in enumerate(((8, .965, .72, -.058, .5), (8, .925, .72, -.030, 0.))):          # two silver stars under it, thorn between thorn
    P = [cp_(2 * pi * (i / 2 + ph) / nn, r0 if i % 2 == 0 else r1, z) for i in range(nn * 2)]; n = len(P); Q = [cp_(2 * pi * (i / 2 + ph) / nn, .50, z) for i in range(n)]; vs = P + [p - UP * .026 for p in P] + Q
    keep(raw(vs, [(i, (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 'metal', 1., None, lambda c: UP * 9 + V((c.x - WX, c.y - WY, 0)))  , 3); detail(raw(vs[n:2 * n] + Q, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 'ink', 0, None, -UP))
def sq(i, k, n=NR): a = 2 * pi * i / n; x, y = S(a), -C(a); m = max(abs(x), abs(y)); return x / m * k, y / m * k
RG = lambda r, z: [cp_(2 * pi * i / NR, r, z) for i in range(NR)]; SG = lambda k, z: [CM @ V((*sq(i, k), z)) for i in range(NR)]
keep(T(loft([RG(.675, .022), RG(.700, .066), RG(.790, .066), RG(.835, .030), RG(.835, -.028), RG(.76, -.05)], (False, False), 30), 'metal', 1.4), 3)
keep(T(loft([RG(.69, .024), SG(.32, .024)], (False, False), 0), GREEN, 0), 3)          # silver gone green in the hollow
keep(T(loft([SG(.345, .020), SG(.335, .075), SG(.262, .075), SG(.250, .0)], (False, False), 0), 'metal', 1.1), 3)
q_ = SG(.256, .05)[2::4] + SG(.236, -.42)[2::4]; keep(raw(q_, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4, 5, 6, 7)], 'ink', 0, None, lambda c: V((WX, WY, .70)) - c), 3)
for i in range(4):          # the mint's mark: three strokes of a claw, on every side
    a = pi / 2 * i; M = frame(cp_(a, .52, .026), CM.to_3x3() @ V((S(a), -C(a), 0)), CM.to_3x3() @ UP)
    for x, L in ((-.105, .09), (0, .125), (.105, .09)): on(M, leaf([(x * 1.15, 0, L), (x, 0, 0), (x * .75, 0, -L)], [0, .026, 0], .3, (0, -1, 0), 0, 'metal', .5))
gl = cp_(0, 0, -.30); raw([gl + V((x * .20, y * .20, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], 'glow', 0., [0, 0, .4, .4], UP)          # something down there still shines
# slots to put money in: a silver plate, a black slit, the edge of a coin just going in
SLOT = []
for a, k in ((-.70, 1.), (.20, 1.15), (1.55, .9), (2.62, 1.), (-2.35, 1.), (-1.42, .9)):
    r_ = .745; n = V((S(a), -C(a), .10)).normalized(); M = frame(pw(a, r_, .42), UP, n) @ Matrix.Scale(k, 4); SLOT.append(M)
    on(M, T(plate([(-.075, -.13), (0, -.18), (.075, -.13), (.085, .09), (0, .16), (-.085, .09)], .035, smooth=0), 'metal', .9)); on(M, dec(Matrix(), [(-.016, -.10), (.016, -.10), (.016, .09), (-.016, .09)], 'ink', .021))
    disc(M @ Matrix.Translation((0, -.045, .0)) @ Matrix.Rotation(pi / 2, 4, 'Z'), .066, COP if k == 1 else 'metal', 6); [detail(o) for o in F.new[-3 if abs(a) < .8 else -5:]]

# ------------------------------------------------------------------ the hat of scales on three ribs behind the hole
HX, HY, HZ = -.76, .50, 1.42
for a, x, y in ((-2.05, -.36, -.12), (3.02, .02, .30), (2.35, .36, .06)):
    b = pw(a, .79, .16); e = V((HX + x, HY + y, HZ + .06)); o_ = V((S(a), -C(a), 0)); D.sweep([b - UP * .02, b + o_ * .06 + UP * .42, (b + o_ * .02).lerp(e, .62) + UP * .20, e], [.058, .050, .042, .030], 'bone', (0, -1, .1), .3, 6, 1.1, 30, 5); keep(F.new[-1], 1.4)
def scalehat(c, r0, H, rows, n, bend, hollow=1.25, flare=.36, lap=.80):
    """A steep hat of lapping scales, each row a closed skirt of one step: dark below, its n points turned by half a scale from the row beneath."""
    pr = prof(r0, H, hollow); at = lambda t: V(c) + V((bend[0] * t ** 1.6, bend[1] * t ** 1.6, H * t))
    low = None          # the surface of the row below: radius at a height
    for i in range(rows):
        t0, t1 = i / rows, min(1., (i + 1.10) / rows); A, B, D_, E1, E2 = [], [], [], [], []; r0_ = pr(t0) * (1 + flare) if low is None else low(t0) + .034
        for j in range(n * 2):
            d = V((S(pi * j / n), -C(pi * j / n), 0)); k = (j + i) % 2; tb = t0 - lap * k / rows * (.40 if low is None else .62); rb = r0_ + .02 * k if low is None else low(tb) + .034
            A.append(at(t1) + d * max(pr(t1), .004)); B.append(at(t0) + d * rb + UP * H * (tb - t0)); D_.append(at(t0) + d * (rb - .030) + UP * (H * (tb - t0) + .010))
            if low:
                for Q, q in ((E1, .02), (E2, -.026 - .012 * k)): te = max(tb + q, -.10); Q.append(at(t0) + d * (low(te) + .020) + UP * H * (te - t0))
        if low: m = n * 2; keep(raw(E1 + E2, [(j, (j + 1) % m, m + (j + 1) % m, m + j) for j in range(m)], 'ink', 0, None, lambda c: V((c.x - HX, c.y - HY, .3))), 9)          # the shadow under its points, drawn with a brush
        low = lambda t, a=r0_, b=max(pr(t1), .004), u=t0, v=t1: mix(a, b, (t - u) / (v - u))
        keep(T(loft([D_, B, A], (False, i == rows - 1), 22), 'field' if i == 0 else 'leaf', 1.5, back=('ink', lambda p, m=n * 2: p.index < m)), 6)
    return at(1)
tip = scalehat((HX, HY, HZ), .47, .60, 4, 8, (.05, .02))
T(loft([[V((HX + r * S(2 * pi * i / 8), HY - r * C(2 * pi * i / 8), z)) for r, z in ((.40, HZ + .00), (.455, HZ + .02), (.455, HZ + .05), (.40, HZ + .07))] for i in range(8)], closed=True, smooth=0), 'metal', .7)
for i in range(8):          # silver leaves between the scales of the eave
    a = 2 * pi * (i + .5) / 8 ; d = V((S(a), -C(a), 0)); p = V((HX, HY, HZ)) + d * .44; keep(leaf([p + UP * .04, p + d * .055 - UP * .06, p + d * .045 - UP * .20], [.040, .055, 0], .4, d, 0, 'metal', .7), 1.5)
def lance(p, h, r):          # a finial in three layers, each sharper than the one below
    p = V(p); keep(T(loft([ring(p + UP * z * h, r * q, None, 4) for z, q in ((-.25, .9), (0, 1.1), (.10, 2.3), (.16, 2.3), (.24, .8), (.36, .7), (.44, 1.6), (.50, .6), (1, .02))], (True, True), 0), 'metal', .8), 3)
    for i in range(4): a = pi / 2 * i + pi / 4; d = V((S(a), C(a), 0)); detail(leaf([p + d * r * 1.2 + UP * h * .10, p + d * r * 3.6 + UP * h * .20, p + d * r * 3.4 + UP * h * .46], [r * .9, r * .8, 0], .5, d, 0, 'metal', .6)) if i % 2 else 0
lance(tip - UP * .05, .30, .024)

# ------------------------------------------------------------------ the crane: one rib of something very big, a wheel in its claw
CR_ = [(.40, .72, .0), (.485, .66, .46), (.44, .50, .98), (.20, .26, 1.42), (-.16, .06, 1.60), (-.46, -.02, 1.50)]
crane = keep(D.sweep([V(p) for p in CR_], [.100, .088, .076, .064, .054, .040], 'bone', (-.6, -.5, .3), .35, 7, 1.5, 40, 12), 2); CS_ = spline([V(p) for p in CR_], 61)
for t_ in (10, 24, 38): c = CS_[t_]; d = (CS_[t_ + 1] - CS_[t_ - 1]).normalized(); k = (.112, .098, .080)[(10, 24, 38).index(t_)]; X = d.orthogonal().normalized(); Y = d.cross(X); T(loft([[c + d * z + (X * S(2 * pi * i / 7) + Y * C(2 * pi * i / 7)) * k * q for i in range(7)] for z, q in ((-.05, .9), (-.04, 1.05), (.04, 1.05), (.05, .9))], smooth=25), 'metal', .9)
for t_, L in ((16, .20), (30, .24), (44, .20)): c = CS_[t_]; d = (CS_[t_ + 1] - CS_[t_ - 1]).normalized(); u = V((.5, .6, .6)); u = (u - d * u.dot(d)).normalized(); keep(leaf([c + u * .05, c + u * L * .6 - d * .02, c + u * L - d * .10], [.055, .045, 0], .55, d.cross(u), 0, 'bone', .9), 1.6)          # thorns on its back
for s in (-1, 1): D.sweep([CS_[56] + YY * s * .045, V((-.50, s * .080 - .02, 1.52)), V((-.53, s * .070 - .02, 1.36)), V((-.44, s * .040 - .02, 1.30))], [.034, .030, .022, 0], 'metal', (0, s, 0), .3, 6, .9, 30, 6)
WM = V((-.44, -.02, 1.44)); T(loft([ring(WM + YY * y, r, None, 10, 2, XX, UP) for y, r in ((-.060, .100), (-.045, .100), (-.030, .068), (.030, .068), (.045, .100), (.060, .100))], smooth=0), 'metal', .9)
box((.41, .73, 0), (.22, .24, .20), 'stone', 1.2, .3, (.85, .85))

# ------------------------------------------------------------------ the money changer's booth, and the windlass on it
BX, BY = .985, -.17; BW = .74
bt = box((BX, BY, 0), (BW, .22, .74), 'stone', 1.4, top=(.95, .82)); keep(bt, 2); box((BX, BY, .735), (BW + .05, .25, .045), 'metal', .9)
fM = lambda x, z, s=-1: frame((BX + x, BY + s * (.112 - .012 * z / .7), z), UP, (0, s, 0))
wallstones(fM(0, 0, 1), [(-.32, -.12, .52), (.05, .30, .30), (-.28, .02, .16)], 3); wallstones(fM(0, 0), [(-.33, -.14, .18), (.16, .33, .42)], 4)
window(fM(-.20, .30, 1), .055, .22, True, 'stone'); window(fM(.20, .30, 1), .055, .22, True, 'stone'); window(frame((BX + BW / 2 - .008, BY, .32), UP, XX), .045, .20, True, 'stone')
for i in range(3):         # pigeonholes, each full of its own coin
    x = -.21 + .21 * i; dec(fM(x, .20), lancet(.078, .27), 'ink', .008)
    for j in range(3 - i % 2): M = fM(x, .20) @ V((-.022 + .02 * j, -.02, .040 + .058 * j)); detail(T(loft([ring(M + UP * z, r, None, 7) for z, r in ((-.022, .046), (.022, .046))], smooth=25), ('metal', COP, 'metal')[(i + j) % 3], .5))
DZ, DY = .955, BY - .0; DX0, DX1 = BX - .30, BX + .30
for x in (DX0 - .045, DX1 + .045):          # two forks of bone carry the drum
    for s in (-1, 1): D.sweep([(x, DY + s * .100, .74), (x, DY + s * .125, .90), (x, DY + s * .080, 1.10 + .06 * (s > 0))], [.034, .028, 0], 'bone', (0, s, 0), .3, 5, .9, 30, 4)
rl = lambda x, r, n=10: ring((x, DY, DZ), r, None, n, 2, YY, UP)
T(loft([rl(x, r) for x, r in ((DX0 - .09, .035), (DX0 - .02, .035), (DX0 - .02, .150), (DX0 + .02, .150), (DX0 + .02, .085), (DX1 - .02, .085), (DX1 - .02, .150), (DX1 + .02, .150), (DX1 + .02, .035), (DX1 + .10, .035))], smooth=0), 'wood', 1.)
for x in (DX0, DX1): T(loft([rl(x - .025, .150), rl(x - .025, .168), rl(x + .025, .168), rl(x + .025, .150)], (False, False), 0), 'metal', .8)
for o in F.new[-2:]: keep(o, 1)
CRK = V((DX1 + .09, DY, DZ)); beam(CRK, CRK + V((.0, -.10, -.10)), .020, 'metal', .7); beam(CRK + V((-.005, -.10, -.10)), CRK + V((.10, -.10, -.10)), .024, 'wood', .7, 6); detail(F.new[-2:])

# ------------------------------------------------------------------ the rope of coins: out of the dark, over the wheel, across to the windlass, three times round it
PR = [(-.47, -.02, .40), (-.435, -.05, .74), (-.53, .00, 1.02), (-.545, -.02, 1.30), (-.49, -.02, 1.545), (-.36, -.045, 1.585), (-.20, -.08, 1.46), (.02, -.14, 1.18), (.28, -.20, 1.02), (.50, -.21, 1.03), (.68, -.20, 1.085)]
RP = spline([V(p) for p in PR], 121); keep(T(tube(RP[::8], [.052] * 16, 5, 15, smooth=50), 'skinD', 1.1), 1); detail(F.new[-1])
Ls = [0.]
for a, b in zip(RP, RP[1:]): Ls.append(Ls[-1] + (b - a).length)
q = .12; k = 0; ROPE_ = []
while q < Ls[-1] - .02:
    i = min(119, max(j for j in range(121) if Ls[j] <= q)); c = RP[i]; d = (RP[i + 1] - RP[max(0, i - 1)]).normalized(); side = V((0, -1, 0)) if abs(d.y) < .8 else XX; side = (side + UP * .6 * (1 - abs(d.z))); side = (side - d * side.dot(d)).normalized(); side = Matrix.Rotation(.45 * S(k * .55), 3, d) @ side; r = .142 if k % 2 == 0 else .132
    for s in (1, -1):
        n = side * s; os_ = ccoin(frame(c + n * .052, d, (n + d * .34)), r, *KIND(k + (3 if s < 0 else 0)), 8, .8); [keep(o, 9) for o in os_] if s > 0 else [detail(o) for o in os_]
    ROPE_.append((c, d, side)); q += .168; k += 1
for j in range(3):          # its turns on the drum
    x0 = mix(.78, 1.16, j / 2)
    for i in range(3): a = -.60 + .95 * i; n = V((0, -C(a), S(a))); os_ = ccoin(frame(V((x0 + .02 * i, DY, DZ)) + n * .100, V((.15, S(a), C(a))), n), .098, *KIND(i + 2 * j), 8, .6); [keep(o, 9) for o in os_] if i == 1 else [detail(o) for o in os_]

# ------------------------------------------------------------------ the awning over the desk: scales on the slope, thorned hem
AW = lambda u, v: V((mix(.565, 1.415, u), mix(-.30, -.70, v), .80 - .27 * v ** .8 - .025 * S(u * pi)))
AWS = []
for i in range(3):
    v0, v1 = i / 3, (i + 1.15) / 3; n = 6; off = .5 * (i % 2)
    A = [AW(u, v0) + UP * (.004 + .010 * i) for u in [q / 12 for q in range(13)]]; B = []
    for q in range(13): j = ((q + (i % 2)) % 2); p = AW(q / 12, v1); B.append(p + V((0, -.055 * j, -.045 * j + .040 + .004 * i)))
    C1 = [p + V((0, .03, -.030)) for p in B]; C2 = [p - UP * .035 for p in A]; k = 13
    AWS.append(keep(raw(A + B + C1 + C2, [(q, q + 1, k + q + 1, k + q) for q in range(12)] + [(k + q, k + q + 1, 2 * k + q + 1, 2 * k + q) for q in range(12)], 'field' if i == 2 else 'leaf', 1.2, None, V((0, -.5, 1)), 28), 9)); keep(raw(C1 + C2, [(q, q + 1, k + q + 1, k + q) for q in range(12)], 'ink', 0, None, -UP), 2)
keep(T(loft([[V((x, y, z)) for y, z in ((-.285, .775), (-.33, .79), (-.32, .835), (-.28, .83))] for x in (.55, 1.43)], smooth=0), 'metal', .9), 1.5)
for x in (.60, 1.38): D.sweep([(x, -.66, .0), (x + (.03 if x > 1 else -.03), -.70, .28), (x, -.655, .55)], [.036, .030, .026], 'bone', (0, -1, 0), .3, 6, 1., 30, 6)
# the desk, the ledger, a scale to weigh with
box((.965, -.80, 0), (.42, .16, .30), 'wood', 1.2, top=(1.04, .9)); DM = frame((.965, -.80, .335), (0, .97, .24), (0, -.24, .97)); on(DM, T(plate([(-.24, -.11), (.24, -.11), (.24, .11), (-.24, .11)], .035, smooth=0), 'wood', .9))
on(DM, T(plate([(-.15, -.080), (0, -.090), (.15, -.080), (.15, .080), (0, .070), (-.15, .080)], .030, loc=(0, -.03, 0), smooth=0), 'mark', .8)); on(DM, dec(Matrix(), [(-.005, -.088), (.005, -.088), (.005, .070), (-.005, .070)], 'ink', .048))
for s in (-1, 1):
    for j in range(3): detail(on(DM, dec(Matrix(), [(s * .075 - .05, .040 - .04 * j), (s * .075 + .05 - .02 * j, .040 - .04 * j), (s * .075 + .05 - .02 * j, .050 - .04 * j), (s * .075 - .05, .050 - .04 * j)], 'ink', .049)))
detail(leaf([(1.13, -.80, .36), (1.15, -.79, .46), (1.20, -.78, .56)], [.006, .030, 0], .3, (0, -1, 0), 0, 'field', .7))
dec(frame((.965, -.882, .15), UP, (0, -1, 0)), [(0, -.06), (.06, 0), (0, .06), (-.06, 0)], 'metal', .012)

# ------------------------------------------------------------------ the dish for the well's own share, piles sorted by size
BC_ = V((.335, -.735, 0)); T(loft([ring(BC_ + UP * z, r, None, 7) for z, r in ((0, .135), (.05, .125), (.09, .060), (.24, .055), (.29, .10))], smooth=0), 'stone', 1.1); keep(bowl(BC_ + UP * .27, .195, .13, 'metal', 10, 1.2), 2); 
for i in range(5): a = 2 * pi * i / 5 + .3; d = V((S(a), -C(a), 0)); keep(leaf([BC_ + d * .15 + UP * .31, BC_ + d * .235 + UP * .37, BC_ + d * .225 + UP * .50], [.040, .034, 0], .5, d, 0, 'metal', .7), 1.5 if i % 2 else 1); detail(F.new[-1]) if i in (1, 3) else 0
for x, y, r, n, k, pal in ((.62, -.88, .095, 4, 0, 'metal'), (.62, -.60, .082, 8, 1, 'metal'), (.10, -.90, .072, 2, 4, COP), (-1.36, .84, .110, 5, 1, 'metal'), (-1.14, .92, .072, 3, 2, COP), (.12, .89, .095, 6, 0, 'metal'), (1.40, -.30, .075, 3, 2, 'metal')): pile(x, y, r, n, k, (rg.uniform(-.03, .03), rg.uniform(-.02, .03)), pal)
for x, y, r, n in ((-.12, -.95, .052, (.2, -.1, 1)), (-.98, -.86, .050, (-.2, 0, 1)), (.80, -.955, .036, (0, 0, 1)), (.93, .06, .045, (0, 0, 1))): disc(frame((x, y, .10 if (x - WX) ** 2 + y * y < .95 else .02), (1, .4, 0), n), r)

# ------------------------------------------------------------------ strings of coins, from the hat to the crane, down the shaft, along the booth
E_ = lambda a: V((HX + S(a) * .47, HY - C(a) * .47, HZ + .02))
garland([E_(2.0), (-.12, .72, 1.10), (.20, .70, 1.04), CS_[26] + V((0, .06, 0))], .050, .110, 0)
garland([E_(-1.1), (-1.32, .10, 1.10), (-1.33, -.12, .90), cp_(-1.25, .83, .03)], .050, .110, 3)
for a0, a1, dz, sd in ((-1.20, -.42, .17, 0), (.62, 1.40, .16, 2), (1.75, 2.45, .16, 5), (-2.95, -2.50, .13, 1), (-2.20, -1.60, .15, 6)): garland([pw(mix(a0, a1, t), .845 - .05 * S(t * pi), .70 - dz * S(t * pi)) for t in (0, .25, .5, .75, 1)], .056, .140, sd)
garland([(.62, -.735, .53), (.80, -.76, .43), (1.0, -.775, .41), (1.2, -.76, .43), (1.38, -.735, .53)], .046, .125, 2, (0, -1, .1))

# ------------------------------------------------------------------ money banners: long strips with a square hole
def strip(top, out, w, L, pal='team', seed=0, sw=.10):
    """A long cloth with a square hole in it, hung from a silver bar; the wind takes its hem."""
    top, out = V(top), V(out).normalized(); X = UP.cross(out).normalized(); sd = 1 if X.dot(WIND) > 0 else -1
    def fn(u, v): q = u * 2 - 1; t = v * (1 + .13 * (1 - abs(q))); return top + X * (q * w * (1 - .10 * t) + sd * sw * t * t) + out * (.02 + .05 * t * t + .018 * S(4 * t + q * 2 + seed)) - UP * (L * t - .04 * t * t)
    o = keep(sheet(fn, 2, 5, .011, pal, 'lining' if pal == 'team' else pal, 1.1, 45, ref=top - out * 5), 2.5)
    if pal != 'team': o['freev'] = [0.] * len(o.data.vertices)
    for z0 in (.30,) if L < .55 else (.24, .62):
        for k, p_, e in ((.62, 'metal', .010), (.36, 'ink', .014)): dz = k * w / L; P = [fn(.5 - k / 2, z0 - dz), fn(.5 + k / 2, z0 - dz), fn(.5 + k / 2, z0 + dz), fn(.5 - k / 2, z0 + dz)]; [keep(o_, 9) if s > 0 and pal == 'team' else detail(o_) for s in (1, -1) for o_ in [raw([p + out * e * s for p in P], [(0, 1, 2, 3)], p_, 0., .5 * z0 if pal == 'team' else 0., out * s)]]
    keep(leaf([top + out * .02 - X * (w + .045), top + out * .02 + X * (w + .045)], [.018, .018], .9, out, 0, 'metal', .7), 1.5); return o
FB = -.25; ban = strip(cp_(FB, .85, .03), (S(FB), -C(FB), 0), .135, .60, 'team', 0, .05)
b2 = strip((BX - .02, BY + .135, .70), (0, 1, 0), .10, .50, 'field', 1, .05)
detail(b2); b3 = strip(E_(-1.57) + V((-.015, 0, -.02)), (-1, 0, 0), .095, .66, 'field', 2, .05)
b4 = strip(E_(3.14) + V((0, .015, -.02)), (0, 1, 0), .105, .70, 'field', 3, .05)

# ------------------------------------------------------------------ what lies on it: moss for Earth, snow for Frost
for x, y, rx, ry, h, sd in ((-1.36, -.93, .10, .05, .04, 2), (.42, .28, .07, .14, .05, 3), (.18, -.60, .10, .05, .05, 4), (-1.40, .40, .07, .12, .05, 6), (1.24, -.50, .12, .07, .04, 7)): o = drift(x, y, rx, ry, h, 0, 7, sd); detail(o) if sd != 2 else 0
def capd(a0, a1, m=5): drape(lambda u, w: (pw(mix(a0, a1, u), mix(.80, .85, w), mix(.80 - .055 * C(mix(a0, a1, u)), .70, w)), V((S(mix(a0, a1, u)), -C(mix(a0, a1, u)), .5)).normalized()), [(i / (m * 2), 0., (.95 if i % 2 else .35)) for i in range(m * 2 + 1)], 'snow', .010, 2)
capd(-2.2, -1.55, 4); capd(.55, 1.05, 3)

# ------------------------------------------------------------------ its own element, Earth: the ground has it by the foot
def stonecoin(c, n, r, seed, up=UP):
    """A great coin turned to stone, moss on its edge."""
    M = frame(c, up, n); q = random.Random(seed); m = 10; k = [1 + q.uniform(-.07, .06) for _ in range(m)]; R_ = lambda s, y: [M @ V((S(2 * pi * j / m) * s * k[j] * r, y, C(2 * pi * j / m) * s * k[j] * r)) for j in range(m)]; h = r * .22; I = M.inverted()
    keep(T(loft([R_(.92, h), R_(1., -h * .5), R_(.86, -h), R_(.68, -h), R_(.62, -h * .5)], smooth=0), 'el', 1.1, back=('stone', lambda p: (lambda c: math.hypot(c.x, c.z))(I @ p.center) < .5 * r)), 2)
    for s_, pal, e in ((.38, 'el', .7), (.25, 'ink', .8)): raw([M @ V((x * s_ * r, -h * e, z * s_ * r)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], pal, 0., None, n)
def gem(b, d, L, w, nrm): b, d = V(b), V(d).normalized(); return keep(leaf([b, b + d * L * .62, b + d * L], [w * .75, w, 0], .75, nrm, 0, 'flesh', .8, 0), 1.6)
def root(P, r): return keep(D.sweep([V(p) for p in P], [r, r * .9, r * .66, r * .4, 0][:len(P) - 1] + [0], 'wood', UP, .25, 6, 1., 30, 10), 1.6)
U.use('E_Earth_0')
for i, (a, L, w) in enumerate(((-.72, .30, .15), (-.52, .20, .11), (1.02, .34, .16), (1.24, .24, .12), (2.20, .32, .16), (3.0, .26, .15), (-2.60, .34, .17), (-1.75, .28, .14))): d = V((S(a), -C(a), 0)); slab(pw(a, .84, .08), UP + d * .22, L, w, w * .75, d, 400 + i, top=.55)          # stone teeth round the foot
for a, s in ((-1.05, 1), (.80, -1), (1.90, 1), (-2.1, -1)): root([pw(a, .93, .02), pw(a + s * .10, .86, .22), pw(a + s * .30, .78, .40), pw(a + s * .46, .77, .56), pw(a + s * .62, .82, .72)], .040)
stonecoin(pw(-.62, .90, .23) + V((-.02, -.04, .03)), (-.5, -1, .35), .17, 5); stonecoin(V((.13, .74, .16)), (.35, .6, .5), .16, 8)
for a, L in ((-.40, .26), (1.12, .30), (2.32, .26)): d = V((S(a), -C(a), 0)); gem(pw(a, .84, .10), UP + d * .45, L, .045, d)
for p, d, L, w in (((.20, .28, 1.46), (-.2, -.3, 1), .20, .036), ((.27, .33, 1.38), (.4, -.1, 1), .16, .032)): gem(p, d, L, w, (0, -1, .2))
for i, (p, L) in enumerate(((CS_[34], .20), (CS_[40], .26), (CS_[47], .18))): b = p - UP * .05; keep(leaf([b, b + V((.01, -.01, -L * .5)), b + V((-.02, 0, -L))], [.034, .030, 0], .4, (0, -1, 0), 0, 'leaf', .8), 1.6)          # moss hangs from the rib
U.use('E_Earth_1')
for a, L in ((-.12, .34), (.28, .30), (1.50, .36), (2.80, .34), (-2.35, .38), (-1.35, .34)): d = V((S(a), -C(a), 0)); gem(pw(a, .88, .10), UP + d * .30, L, .055, d)
stonecoin(V((1.36, .015, .13)), (.5, .5, .5), .13, 11)
U.use('E_Earth_2')
for i, (a, L) in enumerate(((-2.0, .60), (-2.35, .74), (2.75, .62), (1.65, .50))): d = V((S(a), -C(a), 0)); gem(cp_(a, .78, .0), UP + d * .16, L, .085, d)

# ------------------------------------------------------------------ worn
U.use('worn')
rib([(cp_(-.5 + .05 * (-1) ** i, .38 + .080 * i, .030 if i < 4 else .068), UP) for i in range(6)], .024, 'ink'); rib([(cp_(.95 + .06 * (-1) ** i, .40 + .075 * i, .030 if i < 4 else .068), UP) for i in range(5)], .018, 'ink')
crack(st, 11, [(.75, .48), (.60, .40), (.72, .32), (.62, .22)], .014); arrow(AW(.3, .4) + UP * .02, (0, -.6, .8), (.2, 0, .2)); arrow((HX - .10, HY - .33, HZ + .18), (0, -.8, .5), (-.2, 0, .3))
U.use('base')

# ------------------------------------------------------------------ the seven kits
U.kit(beacons={'at': BC_ + UP * .37, 'k': .80}, embers=[{'at': (.585, -.17, .775), 'k': .8}], spires={'at': (HX, HY, HZ + .10), 'r': .30, 'k': .54}, crowns=[{'at': CS_[33] + UP * .02, 'r': .10, 'k': .55}],
      ridges=[{'pts': [cp_(a, .80, .05) for a in (-2.3, -1.9, 1.7, 2.2)], 'k': .5}], horns=[{'at': (.50, -.32, .82), 's': -1, 'k': .6}, {'at': (1.46, -.32, .82), 's': 1, 'k': .6}],
      sign={'M': frame(AW(.5, .56) + V((0, -.02, .045)), (0, .40, .27), (0, -.27, .40)) @ Matrix.Diagonal((.50, .5, .46, 1)), 'on': AWS}, arcs=[(tip, CS_[40]), (CS_[40], V((DX1, DY, 1.1)))], no_feet=[(-1.2, -.9), (.335, -.95)])
for g in ('base', 'blade_good', 'W_0'):
    for o in F.groups.get(g, []): warp(o, lambda v: U.home(v, .010 + .140 * sm(.43, .55, v.z)))
for g in F.groups:
    if g[0] == 'E':
        for o in F.groups[g]: keep(o, 9 if 'Storm' in g else 1.8 if 'Earth' not in g or sum(len(p.vertices) - 2 for p in o.data.polygons) < 24 else 1.)
        for o in F.groups[g]:
            c = sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices)
            if abs(c.x - .98) < .2 and abs(c.y + .52) < .16 and .58 < c.z < .80: keep(o, 9)
for g in ('base', 'E_Earth_0', 'E_Earth_1', 'E_Earth_2'):         # what is smaller than a hand's breadth isn't worth drawing in a battle
    for o in F.groups[g]:
        c = [v.co for v in o.data.vertices]; w = max(max(q[i] for q in c) - min(q[i] for q in c) for i in range(3))
        if w < (.17 if o.get('keep', 1) <= 1 else .10) and o.get('keep') != 9: o['detail'] = 1
        elif 2 <= o.get('keep', 1) < 9 and w < .45: o['keep'] = 1.3
        if o.get('keep') == 9: o.pop('detail', None) if hasattr(o, 'pop') and 'detail' in o.keys() else 0
U.finish(light=2300)
