"""Chimera Pit, Ink Legend: a hood of stolen horns over a hole that is still hungry. The next Chimera is half sewn and will not wait: the lion has its paws over the rim and hauls, it has broken the front bars
of the cage, the goat bellows behind it, the serpent is out already; over them a fan of great horns and ribs with hides in the side's colour stretched and stitched between them. The needle it was sewn with stands
in the ground, thread still in it. Behind, two frames with fresh pelts; in front, the fire bowl of the three masks (Silver). Heads, thread and patches are the Chimera's own (units/chimera.py)."""
import os, sys; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_h, '..'), os.path.join(_h, '..', 'units')]
from build_demons import *
import chimera as CH
from race_beastkin_ink import grown, paw, tuft, leg as _leg, paint
U = InkBuilding('c_chimera', shape=['##.', '.##'], tier=1, element='Fire', ground='ownD'); [keep(o, 20) for o in F.groups['base']]; U.use('base')
U.palette(**{**CH.SKINS, 'stone': ('#7d7192', '#4a4061', '#191421'), 'wood': ('#7c5a52', '#4a3338', '#1f1519'), 'hide': ('#b9a48f', '#7a6365', '#33252f')})
U.door = V((-1.04, .37, .055)); U.guard = .62; U.door_r = .15
rg = random.Random(5)
class far:
    """with far(k): what the light copy does with the parts made inside: small cuts and threads go, the big shapes are cut k times less."""
    def __init__(s, k): s.k = k
    def __enter__(s): s.n = len(F.new)
    def __exit__(s, *a):
        for o in F.new[s.n:]:
            t = sum(len(p.vertices) - 2 for p in o.data.polygons); c = int(o.data.uv_layers['UV'].data[0].uv[0] * NPAL)
            if t <= 22 and c in [PAL[q] for q in ('ink', 'ownD', 'flesh', 'skinD', 'skin')]: detail(o)
            else: keep(o, s.k * (2. if t > 95 else 1.))       # the faces themselves

# ------------------------------------------------------------------ the pit: a crooked mouth of black rock that runs from corner to corner of the zigzag
PC = V((0, .03, 0)); A1 = V((-.36, .93, 0)).normalized(); A2 = V((A1.y, -A1.x, 0)); RL, RS = .80, .47       # its long axis (toward the back), its short one
def rim(a, k=1., z=0.): return PC - A1 * C(a) * RL * k + A2 * S(a) * RS * k + UP * z                     # a = 0: the front end; grows toward his left (right in the picture)
N0 = len(F.new); NP = 20; jr = [rg.uniform(.94, 1.05) for _ in range(NP)]; bh = [.15 * rg.uniform(.75, 1.25) * (1 - .55 * math.exp(-((min(i, NP - i)) / 1.7) ** 2)) for i in range(NP)]
keep(T(loft([[rim(2 * pi * i / NP, k * (jr[i] if k > .7 else 1), zf(bh[i])) for i in range(NP)] for k, zf in ((1.02, lambda h: 0.), (.99, lambda h: h * .7), (.90, lambda h: h), (.80, lambda h: h * .8), (.72, lambda h: .012))], (False, True), 0), 'stone', 1.4, back=('ink', lambda p: p.index >= 3 * NP)), 2)
G = [((.62 if i % 2 else .36) * rg.uniform(.9, 1.1)) for i in range(16)]
raw([V((PC.x, PC.y, .020))] + [rim(2 * pi * i / 16, g, .020) for i, g in enumerate(G)], [(0, i + 1, (i + 1) % 16 + 1) for i in range(16)], 'glow', 0., [1.] + [0. if i % 2 else .4 for i in range(16)], UP)      # the embers at the bottom
for a, k, h, t in ((1.05, 1.0, .24, .5), (1.75, .96, .20, .6), (2.6, .98, .22, .5), (3.5, .97, .24, .5), (4.4, .96, .20, .6), (5.2, 1.0, .26, .5)): p = rim(a, k * .93); d = (p - PC).normalized(); keep(slab(p - UP * .05, UP + d * t * .5, h, h * .62, h * .34, d, int(a * 17), 'stone', 1., top=.5), 1.5)

# ------------------------------------------------------------------ the cage: horns and ribs planted round it, bent over it to one side like a hood
NB = 7
def bar(i): return mix(1.32, 4.96, i / (NB - 1))
def curve(i):
    a = bar(i); b = rim(a, 1.0); w = 1 - abs(i / (NB - 1) * 2 - 1); H_ = mix(.92, 1.74, w ** .85) + (.0, .07)[i % 2]; d = PC - b; d.z = 0; e = V((-d.x, -d.y, 0)).normalized(); f = V((0, -1, 0))
    return [b - UP * .06, b + e * mix(.10, .05, w) + UP * H_ * .34, b + e * mix(.15, .04, w) + UP * H_ * .66, b + e * mix(.10, -.10, w) + f * .10 * w + UP * H_ * .91, b + d * mix(.10, .52, w) + f * .18 * w + UP * H_]
CV = [spline(curve(i), 41) for i in range(NB)]; bt = lambda i, t: CV[i][int(round(clamp(t) * 40))]
for i in range(NB):
    P = [CV[i][j] for j in range(0, 41, 5)]; up = lambda q: V((q.x - PC.x, q.y - PC.y, .15)); L = 1.12 if i % 2 == 0 else 1.
    if i % 2 == 0:          # a horn, in rings
        rs = []; rr = []
        for j in range(0, 41, 4): r = .078 * (1 - (j / 40) ** 1.6 * .93); rs.append(CV[i][j]); rr.append((r, r, r))
        o = sweep(rs, rr[:-1] + [0], 'bone', up, .35, 6, 1.4, 25)
        for t, k in ((.20, 1.),) if i % 4 == 2 else ((.20, 1.), (.55, .8)): j = int(t * 40); r = .078 * (1 - t ** 1.6 * .93); sweep([CV[i][j - 1], CV[i][j - 1].lerp(CV[i][j], .3), CV[i][j + 1], CV[i][j + 1].lerp(CV[i][j + 2], .3)], [r * 1.02, r * 1.34, r * 1.30, r * 1.0], 'metal', up, .3, 6, .7, 20)
    else:                   # a rib: flat, wide at the root
        o = leaf(P, [.062, .066, .062, .056, .052, .046, .038, .026, 0], .50, up(P[4]), 0, 'bone', 1.3, 25)
    keep(o, 1.7)
# the hides between them. Most in the side's colour; one is the lion's, one the goat's
def panel(i, t0, t1, pal, scal=.10, bulge=.07, edge=True):
    def fn(u, v):
        q = S(u * pi); tt = mix(t0 + scal * q, t1 - scal * .55 * q, v); a, b = bt(i, tt), bt(i + 1, tt); p = a.lerp(b, u); o = p - PC - UP * .45; return p + o.normalized() * bulge * q * S(v * pi) * .8 - UP * .02 * q
    c = fn(.5, .5); o = keep(sheet(fn, 4, 3, .014, pal, pal, 1.4, 35, ref=PC + UP * .45), 1.8); o['freev'] = [0.] * len(o.data.vertices)
    for u, sg in ((.02, 1), (.98, -1)):          # the lacing: short strokes from the bar into the hide, inside and out
        for k in range(3):
            v = .16 + .30 * k; q = [fn(u, v), fn(u + sg * .15, v + .02), fn(u + sg * .27, v + .04)]; n = (q[1] - PC - UP * .45).normalized()
            for g, h in ((1, .014), (-1, .030)): T_ = [(x + n * g * h, n * g) for x in q]; detail(rib(T_, .020, 'bone', 0., n * g, (.9, .6)))
    return o, fn
PAN = [panel(0, .20, .93, 'field', .08), panel(1, .20, .95, 'skin', .06), panel(2, .16, .96, 'field', .05), panel(3, .16, .96, 'field', .05), panel(4, .20, .95, 'own', .06), panel(5, .20, .93, 'field', .08)]
# the front bars, burst outward
for a, d, h, r in ((.56, (.55, -.42, 1), .56, .070), (5.76, (-.42, -.30, 1), .50, .066)):
    b = rim(a, .98); d = V(d).normalized(); e = b + d * h; o = sweep([b - UP * .05, b + d * h * .35 + V((d.x, d.y, 0)) * -.05, b + d * h * .75, e], [r * 1.05, r, r * .84, r * .74], 'bone', (d.x, d.y - .3, 0), .3, 6, 1.3, 25); keep(o, 2)
    for j in range(3): q = 2.1 * j + a; x = V((C(q), S(q), 0)); leaf([e + x * r * .36 - d * .04, e + x * r * .42 + d * .05, e + x * r * .2 + d * (.12 + .05 * (j % 2))], [r * .42, r * .36, 0], .8, x, 0, 'bone', .6); detail(F.new[-1]) if j else 0       # splinters

for o in F.new[N0:]: warp(o, lambda p: U.home(p, 0. if p.z < .43 else min(.15, (p.z - .43) * .6)))          # it leans out over the corners only above
# ------------------------------------------------------------------ what is in it
K = .70; nb = CH.none
# the lion: head and mane over the rim, both arms out, one paw at the very edge
LH = V((.10, -.50, .60)); LM = frame(LH, (.02, .10, 1), (.10, -1, .06)) @ Matrix.Diagonal((K * 1.10, K * 1.10, K * 1.10, 1)); 
with far(1.5): CH.lion(LM, nb, .42, full=False)
T(loft([kr(p, r, r * .9, r * .9, .02, 10, 0, 2., 0, q) for p, r, q in ((V((.06, -.12, .02)), .27, -.2), (V((.07, -.20, .24)), .27, -.5), (V((.09, -.34, .46)), .20, -1.)) ], smooth=35), 'skin', 1.2)
for i in range(7):          # the mane runs down into the pit
    a = (i - 3) / 3 * 1.75; d = V((S(a), 0, C(a))); tuft(V((.08, -.26, .40)) + d * .16, d * .8 + BK * .6 , (0, 0, -.6), .30, .088, d - BK * .4, 'hair', 1., 4, .36)
def lpaw(sh, el, wr, yaw, s):
    sh, el, wr = V(sh), V(el), V(wr); f = V((s * .5, -.6, .6)); o = sweep([sh, sh.lerp(el, .5) + UP * .01, el, el.lerp(wr, .45), wr], [.125, .118, .098, .092, .072], 'skin', f, .2, 8, 1.3, 32); keep(o, 1.6)
    d = (wr - el).normalized(); sweep([el.lerp(wr, .60), el.lerp(wr, .66), el.lerp(wr, .88), el.lerp(wr, .94)], [.080, .100, .096, .074], 'metal', f, .2, 8, .7, 20)
    with grown(Matrix.Translation((0, 0, wr.z - .085))), far(1.1): paw(V((wr.x, wr.y - .015, .09)), .108, .105, .190, 'skinD', 4, 'bone', cl=.075, yaw=yaw)
lpaw((-.10, -.40, .26), (-.27, -.56, .33), (-.30, -.745, .085), -.15, -1); lpaw((.28, -.40, .28), (.41, -.60, .36), (.40, -.700, .085), .20, 1)
# the goat, bellowing at the sky it has just seen
GH = V((-.25, -.03, 1.12)); g = sweep([V((-.10, .10, .02)), V((-.14, .10, .42)), V((-.20, .07, .76)), V((-.24, .02, 1.07))], [(.17, .16, .16), (.145, .14, .14), (.11, .115, .11), (.075, .08, .08)], 'own', (0, -1, 0), .12, 10, 1.3, 35); keep(g, 1.5)
f = near([g]); P, N = [], []
for i in range(12): a = 2 * pi * i / 12; p, n = f(V((-.17 + S(a) * .3, .09 - C(a) * .3, .60 + .03 * S(a)))); P.append(p); N.append(n)

for q in CH.seam(P, N, 9, .105, .016, True, skip=(4, 5))[2:]: detail(q)
tuft((-.235, -.075, .92), (0, -.2, -1), (0, .4, 0), .26, .065, (0, -1, .1), 'own', .8)
with far(1.3): CH.goat(frame(GH, (-.04, .28, 1), (-.42, -1, .22)) @ Matrix.Diagonal((K * 1.26, K * 1.26, K * 1.26, 1)), nb, .40, .95)
# the serpent, up through everything and out over the right side
SN = [(.06, .30, .02), (.20, .34, .42), (.32, .36, .80), (.38, .28, 1.16), (.42, .10, 1.36), (.46, -.09, 1.36), (.48, -.18, 1.31)]; at, sb = CH.serpent(SN, (.105, .098, .090, .080, .070, .060, .050), 13); h = CH.hood(at, .56, .985, .205); SH = V((.495, -.225, 1.285))
with far(1.4): CH.snake(frame(SH, (0, -.22, 1), (.30, -1, -.20)) @ Matrix.Diagonal((K * 1.42, K * 1.42, K * 1.42, 1)), nb, .45)
def fh(a, b): q, d, u, r = at(.78 + .085 * b); x = d.cross(u); return q + x * a * .105 * (1 - .10 * b * b) + u * (.042 - .018 * abs(a)), (u + x * a * .15).normalized()
for q in CH.patch(fh, 1, 'field', .048, .011, .05, 5, .014, 2): detail(q)
keep(CH.patch(fh, 1, 'field', .048, .011, .05, 5, .012, 0)[0], 9)
for t in (.36, .46): p, d, u, r = at(t); x = d.cross(u); detail(leaf([p + x * r * .95 + u * r * .35, p + u * r * 1.20 + d * .04, p - x * r * .95 + u * r * .35], [.004, .024, .004], .25, u, 0, 'skinD', 0, 60))

# ------------------------------------------------------------------ the needle, and the thread that runs from it into the seam
NB_ = V((.70, -.80, 0)); ND = V((.10, .16, 1)).normalized(); nd = lambda t: NB_ - UP * .05 + ND * t; slab(NB_ + V((.03, .02, -.05)), UP, .10, .13, .09, (0, -1, 0), 3, 'stone', .8)
NN = V((.25, -1, 0)).normalized(); X = ND.cross(NN).normalized()
keep(leaf([nd(0), nd(.45), nd(.84)], [.024, .040, .042], .9, NN, 0, 'steel', 1.2, 20), 3)
for s in (-1, 1): keep(leaf([nd(.82) + X * s * .014, nd(.93) + X * s * .062, nd(1.08) + X * s * .054, nd(1.20)], [.034, .026, .024, .010], .9, NN, 0, 'steel', 1., 20), 3)
E = nd(1.0); TH_ = [E + V((.05, .06, -.05)), E, E + V((-.06, -.05, -.07)), E + V((-.12, -.02, -.34)), V((.50, -.60, .50)), V((.40, -.42, .50)), V((.30, -.30, .56))]
keep(T(tube(TH_, [.013] + [.017] * 6, 4, 14, smooth=30), 'bone', .8), 3)

# ------------------------------------------------------------------ two frames with pelts
def pelt(M, w, h, pal, seed, flat=False):
    """A hide stretched in a frame: four legs, a neck and a tail pulled out to the poles. M: its middle, -y the way it faces."""
    O = [(0, .52), (.17, .45), (.47, .52), (.42, .24), (.39, -.02), (.42, -.28), (.49, -.52), (.18, -.44), (0, -.53)]; O = O + [(-x, z) for x, z in O[-2:0:-1]]; r = random.Random(seed); O = [(x * w * r.uniform(.95, 1.05), z * h * r.uniform(.95, 1.05)) for x, z in O]; n = len(O)
    f_ = [M @ V((x, -.012, z)) for x, z in O]; m = [M @ V((x * .55, .035, z * .55)) for x, z in O]; b = [M @ V((x, .012, z)) for x, z in O]; m2 = [M @ V((x * .55, .055, z * .55)) for x, z in O]; c = [M @ V((0, .045, 0)), M @ V((0, .065, 0))]
    vs = f_ + m + b + m2 + c; fs = []
    for i in range(n): j = (i + 1) % n; fs += [(i, j, n + j, n + i), (n + i, n + j, 4 * n), (2 * n + j, 2 * n + i, 3 * n + i, 3 * n + j), (3 * n + j, 3 * n + i, 4 * n + 1), (j, i, 2 * n + i, 2 * n + j)]
    if flat:           # on the ground: one side, a little raised in the middle
        vs = [M @ V((x, 0, z)) for x, z in O] + [M @ V((x * .5, -.022, z * .5)) for x, z in O] + [M @ V((0, -.014, 0))] + [M @ V((x, .024, z)) for x, z in O]
        return keep(raw(vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)] + [(2 * n + 1 + i, 2 * n + 1 + (i + 1) % n, (i + 1) % n, i) for i in range(n)], pal, 1.3, 0., lambda q: UP + (q - M.translation) * .5), 3), O
    return keep(raw(vs, fs, pal, 1.3, 0., lambda q: (M.to_3x3() @ (V((0, -1, 0)) if (M.inverted() @ q).y < .030 + .02 * (1 - max(abs((M.inverted() @ q).x) / w, abs((M.inverted() @ q).z) / h) * 2) else V((0, 1, 0))))), 3), O
def rack(M, w, h, pal, seed):
    """Two crooked poles and two bars, a hide laced into them."""
    q = lambda x, z, y=0.: M @ V((x, y, z)); r = random.Random(seed)
    for s in (-1, 1): keep(T(tube([q(s * w * .56, -.02), q(s * w * .60, h * .55, .02), q(s * w * .54, h * 1.10, 0), q(s * w * .50, h * 1.20, -.03)], [.036, .034, .028, .010], 5, 5, smooth=0), 'wood', 1.1), 1.4)
    B = [(.10, .98), (1.03, .94)]
    for z, k in B: keep(beam(q(-w * .66, h * z + .02), q(w * .64, h * z - .02), .028, 'wood', 1., 5, .020), 1.4)
    pl, O = pelt(M @ Matrix.Translation((0, 0, h * .56)), w * .98, h * .84, pal, seed); n = len(O)
    for i, (x, z) in enumerate(O):
        if i in (0, 2, 6, 8, 10, 14): e = q(x * 1.0, h * .56 + z); g_ = V((clamp(x * 1.25, -w * .57, w * .57), 0, clamp(h * .56 + z * 1.2, h * .10, h * 1.03))); T(tube([e, M @ g_], [.010, .010], 4, 2, smooth=0), 'bone', .5); detail(F.new[-1])
    return pl
R1 = rack(frame((-.985, .845, 0), (0, .06, 1), (.08, -1, 0)), .78, .98, 'field', 3)
R2 = rack(frame((-1.385, .42, 0), (-.05, .0, 1), (1, -.10, 0)), .56, .72, 'field', 8)
def p1(u, v, M=frame((-.985, .845, 0), (0, .06, 1), (.08, -1, 0))): return M @ V((.12 + .075 * u, .000, .40 + .070 * v)), M.to_3x3() @ V((0, -1, 0))
for q in CH.patch(p1, 1, 'skin', .055, .011, .15, 4, .016, 2)[1:]: detail(q)
PM = frame((-1.02, .42, .030), (.16, 1, 0), (0, 0, 1)); pelt(PM, .74, .66, 'field', 12, True)          # one more, pegged to the ground where the finished one stands
for x, z in ((-.49, .52), (.49, .52), (-.49, -.52), (.49, -.52)): q = PM @ V((x * .76, 0, z * .68)); T(loft([ring(q - UP * .02, .016, None, 4), ring(q + UP * .075, .022, None, 4), ring(q + UP * .085, .014, None, 4)], smooth=0), 'bone', .6)
for i, (pal, a, z, k) in enumerate((('own', .2, .0, 1.), ('field', -.1, .062, .96), ('skin', .25, .124, .88), ('field', .05, .180, .90))):          # and a heap of what is still to be sewn on
    R_ = Matrix.Rotation(a, 3, 'Z'); c = V((.285, .800, z)); T(loft([[c + R_ @ V((x * k * j, y * k * j, h)) for x, y in ((-.165, -.125), (0, -.150), (.165, -.120), (.180, 0), (.160, .130), (0, .140), (-.165, .125), (-.180, 0))] for h, j in ((.004, .93), (.030, 1.03), (.062, .95))], smooth=20), pal, 1.)
# a pole between them and the cage: a goat's hide thrown over it, and what the serpent grew out of
A, B = V((-.60, .86, .96)), bt(4, .50); beam(A, B, .022, 'wood', .9, 5)

# ------------------------------------------------------------------ the bowl of the three masks
FC = V((1.10, -.36, .48)); BR = .275
T(loft([ring(V((FC.x, FC.y, z)), r, r, 7, phase=.3) for z, r in ((0, .30), (.07, .28), (.09, .19), (.26, .13), (.34, .15))], (False, True), 0), 'stone', 1.3)
keep(T(loft([ring(V((FC.x, FC.y, FC.z + z)), BR * k, None, 9) for z, k in ((-.20, .42), (-.09, .88), (0, 1.05), (.012, .96), (-.05, .70))], (True, True), 25), 'metal', 1.3, back=('ink', lambda p: p.normal.z > .8)), 2)
def mask(kind, a, k=1.):
    d = V((S(a), -C(a), 0)); M = frame(V((FC.x, FC.y, .27)) + d * .235, (d * .30 + UP), d - UP * .22) @ Matrix.Diagonal((k, k, k, 1))
    with grown(M):
        L = lambda pts, ws, pal, ink=.8, th=.5, n=(0, -1, 0): leaf(pts, ws, th, n, 0, pal, ink, 25)
        if kind == 'lion':
            for i in range(9): b = (i - 4) / 4 * 2.5; r = V((S(b), 0, C(b))); L([r * .07 + YY * .02, r * .14 + YY * .01, r * .215 + YY * .04], [.030, .042, 0], 'metal', .8)
            T(loft([kr((0, 0, z), x, y, .05, .01, 8) for z, x, y in ((-.115, .035, .07), (-.06, .075, .105), (.0, .085, .075), (.06, .085, .085), (.105, .045, .04))], smooth=25), 'metal', 1.)
        if kind == 'goat':
            T(loft([kr((0, 0, z), x, y, .05, .012, 8) for z, x, y in ((-.16, .022, .075), (-.10, .042, .085), (-.0, .060, .065), (.06, .072, .075), (.105, .04, .04))], smooth=25), 'metal', 1.)
            for s in (-1, 1): keep(sweep([V((s * q[0], q[1], q[2])) for q in ((.035, 0, .08), (.11, .03, .16), (.20, .03, .11), (.205, -.01, .0), (.135, -.03, -.02))], [.038, .036, .029, .020, 0], 'bone', (0, -1, 0), .3, 6, .9, 25), 2); L([(s * .06, .01, .03), (s * .125, .02, .0)], [.022, 0], 'metal')
        if kind == 'snake':
            L([(0, .03, -.17), (0, .02, -.02), (0, .02, .11), (0, .03, .19)], [.03, .135, .125, .0], 'metal', 1., .18); T(loft([kr((0, -.01, z), x, y, .03, .01, 8) for z, x, y in ((-.14, .02, .09), (-.07, .062, .095), (.01, .066, .06), (.07, .03, .035))], smooth=25), 'metal', 1.)
        for s in (-1, 1): z = .012 if kind != 'snake' else -.035; L([(s * .014, -.090, z - .008), (s * .040, -.088, z + .006), (s * .070, -.066, z + .026)], [.004, .019, .002], 'ink', 0, .5, (s * .4, -1, 0)); L([(s * .024, -.097, z - .003), (s * .042, -.094, z + .008), (s * .060, -.080, z + .020)], [.002, .009, .001], 'glow', 0, .5, (s * .4, -1, 0))
        L([(-.035, -.108, -.072), (0, -.125, -.068), (.035, -.108, -.072)], [.003, .014, .003], 'ink', 0)
with far(1.): mask('lion', -.40, 1.15); mask('goat', 1.70, 1.05); mask('snake', -2.45, 1.15)

# ------------------------------------------------------------------ odds and ends: a skull that did not make the cut, thread ends, ash
detail(drift(-.72, .20, .14, .10, .05, .6, seed=6)); detail(drift(1.34, -.14, .09, .12, .06, 0, seed=9)); detail(drift(-.60, .93, .14, .05, .06, 0, seed=2))
U.use('worn'); shafts([PAN[1][0], PAN[4][0]], [PAN[4][1](.5, .5) + UP * .1, PAN[1][1](.4, .6)]); split([PAN[3][0]], [PAN[3][1](u, v) + UP * .1 for u, v in ((.3, .3), (.5, .42), (.42, .55), (.62, .75))], .020); split([R1], [V((-1.18, .7, .70)), V((-1.08, .7, .60)), V((-1.14, .7, .50)), V((-1.02, .7, .40))], .018)
U.use('base')
# ------------------------------------------------------------------ the seven kits
U.kit(beacons={'at': FC - UP * .02, 'k': .95}, embers=[{'at': rim(1.2, .60, .10), 'k': .95}, {'at': rim(4.7, .55, .10), 'k': 1.05}, {'at': rim(3.0, .62, .10), 'k': 1.1}], spires={'at': bt(3, .84) - UP * .06, 'r': .16, 'k': .62}, crowns=[{'at': V((-1.02, .845, .98)), 'r': .20, 'k': .55}],
      ridges=[{'pts': [bt(i, .62) for i in (1, 2, 5, 6)], 'k': .50}], horns=[{'at': rim(.56, .98) + V((.12, -.10, .22)), 's': 1, 'k': .7}, {'at': rim(5.76, .98) + V((-.08, -.06, .22)), 's': -1, 'k': .7}],
      sign={'M': frame((-.985, .845, 0), (0, .06, 1), (.08, -1, 0)) @ Matrix.Translation((-.02, 0, .62)) @ Matrix.Diagonal((.56, 1, .56, 1)), 'on': [R1]}, arcs=[(V((-1.40, .85, 1.05)), bt(4, 1.)), (bt(3, 1.), FC + UP * .45)], no_feet=[(.10, -.95), (-.35, -.95), (.45, -.95), (-1.04, .06)])
U.finish(light=2150)
