"""The Parley Stone (a Unique), Ink Legend: one standing stone split in two by an old war; each half was carved into the enemy it stood for, a human king and an orc warlord, and the two lean together
over the crack and clasp hands. Their two cloaks are one cloth, sewn together behind them with gold, as gold mends every crack in the stone; their sword and axe stand tied to each other in front (Unique, built as Gold)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_orcs import *
from build_humans import lay, lay_pt, small, standard, weigh
from build_commanders import within, TR
from race_orcs_ink import beaten_edge
LK, LT = .55, 1740
U = InkBuilding('q_parley', ground='leaf'); keep(F.new[:], 9); U.use('base'); U.door_r = 0
U.palette(stone=('#c3bcc0', '#857c8e', '#383146'), own=('#87917f', '#525c58', '#20262c'), ownD=('#666f66', '#40484a', '#1a1e25'), skin=('#fff3dc', '#c9b3a4', '#5c4a58'), hair=('#d3c3ab', '#96848a', '#443a4c'), leaf=('#a4b07c', '#6c7a56', '#2c3832'), hide=('#b79a74', '#7c6250', '#33262c'))
YK, YO = .72, -.52          # which way they face: half to each other, half to whoever comes
def rot(yaw, c): R = Matrix.Rotation(yaw, 3, 'Z'); return lambda x, y, z: V(c) + R @ V((x, y, z))
# ------------------------------------------------------------------ the two bodies: raw rock at the foot, carved from the knee up
def body(rows, pal, yaw, pleat=0., n=12, ink=1.4, p=2.3, sm_=18):
    """rows = (z, x, y, half wide, front, back)."""
    rs = []
    for z, x, y, rx, f, b in rows:
        r = kr((x, y, z), rx, f, b, 0, n, yaw, p); w = pleat * (1 - sm(.80, 1.05, z)); rs.append([V((x, y, z)) + (q - V((x, y, z))) * (1 - w * (i % 2)) for i, q in enumerate(r)])
    return keep(T(loft(rs, smooth=sm_), pal, ink), 2.5)
KB = body([(.10, -.62, .02, .31, .28, .30), (.55, -.625, .03, .275, .25, .27), (1.00, -.62, .05, .225, .19, .20), (1.08, -.615, .045, .23, .20, .20), (1.38, -.585, .03, .305, .235, .22), (1.60, -.56, .02, .32, .19, .19), (1.72, -.53, .00, .19, .15, .15), (1.86, -.49, -.03, .12, .12, .12)], 'plate', YK, .16, 16)
OB = body([(.10, .60, .02, .30, .30, .30), (.42, .60, .02, .295, .32, .28), (.80, .60, .02, .305, .34, .27), (1.02, .60, .03, .315, .29, .27), (1.32, .585, .03, .34, .28, .26), (1.50, .57, .04, .31, .22, .20), (1.66, .57, .06, .22, .16, .16), (1.80, .56, .05, .14, .13, .13)], 'ownD', YO, 0., 12)
def base(cx, cy, hx, hy, h, seed, pal):
    """The raw foot of a half: broken, highest at the crack."""
    rg = random.Random(seed); P = [(-1, -.75), (-.55, -1), (.25, -1), (.95, -.8), (1, .1), (.85, .9), (.1, 1), (-.8, .9), (-1, .15)]; j = [rg.uniform(.90, 1.) for _ in P]; t = [rg.uniform(.7, 1.15) for _ in P]
    return keep(T(loft([[V((cx + x * hx * q * k, cy + y * hy * q * k, z * h * (1 if z == 0 else tt))) for (x, y), q, tt in zip(P, j, t)] for z, k in ((0, 1), (.55, .95), (1, .80), (1.12, .45))], (False, True), 0), pal, 1.2), 3)
base(-.61, -.01, .325, .44, .24, 3, 'stone'); base(.585, .02, .27, .40, .22, 8, 'ownD')
# ------------------------------------------------------------------ the boundary stone between them, split from top to foot
YB = -.17
def half(s, seed):
    rg = random.Random(seed); f = lambda x, y, z: V((s * x, YB + y, z)); rs = []
    for z, xi, xo, y0, y1, tl in ((0, .015, .335, -.24, .24, 0), (.20, .035, .325, -.225, .23, 0), (.42, .060, .305, -.205, .22, 0), (.62, .105, .285, -.18, .20, .02), (.80 if s < 0 else .73, .165, .245, -.11, .14, .05)):
        o = [(xi, y0 * .80), (xi + (xo - xi) * .55, y0), (xo, y0 * .55), (xo, y1 * .6), (xi + (xo - xi) * .5, y1), (xi, y1 * .75)]; rs.append([f(x + rg.uniform(-.014, .014) * (z > 0), y + rg.uniform(-.014, .014), z + tl * (x - xi) / max(.01, xo - xi)) for x, y in o])
    return keep(T(loft(rs, (True, True), 0), 'stone', 1.3), 3)
HL, HR = half(-1, 5), half(1, 6)
raw([V((x, YB + y, .56)) for x, y in ((-.10, -.15), (.10, -.15), (.10, .15), (-.10, .15))], [(0, 1, 2, 3)], 'glow', 0., 1., UP); raw([V((x, YB + .02, z)) for x, z in ((-.03, .0), (.03, .0), (.11, .56), (-.11, .56))], [(0, 1, 2, 3)], 'ink', 0., 0., (0, 1, 0))
raw([V((x, YB + y, z)) for x, y, z in ((-.012, -.17, .02), (.012, -.17, .02), (.034, -.165, .22), (.058, -.155, .42), (.095, -.15, .57), (-.095, -.15, .57), (-.058, -.155, .42), (-.034, -.165, .22))], [(0, 1, 2, 7), (7, 2, 3, 6), (6, 3, 4, 5)], 'glow', 0., [.1, .1, .4, .7, 1, 1, .7, .4], (0, -1, 0))
# ------------------------------------------------------------------ the clasp: a cream hand and a dark one, as big as shields
CL_ = V((0, -.36, 1.44)); HK_ = 1.06
def clasp(s, pal, side):
    """s = which side it comes from; side = -1: this palm lies toward the viewer. Its fingers go over the edge and lie on the other hand's back."""
    u = V((-s * .80, 0, .60)); p = V((s * .60, 0, .80)); N = V((0, side, 0)); q = lambda a, b, c: CL_ + (u * a + p * b + N * c) * HK_; out = []
    out.append(keep(T(loft([[q(a, b * w, c0 + (c1 - c0) * d) for b, d in ((-1, .2), (-.75, 1), (.6, 1), (1, .55), (1, 0), (-1, 0))] for a, w, c0, c1 in ((-.25, .070, .000, .100), (-.15, .105, .0, .115), (-.02, .130, .0, .118), (.10, .135, .0, .105), (.145, .125, .0, .07))], smooth=20), pal, 1.2), 3))
    for i, (b, L) in enumerate(((-.108, .82), (-.037, .97), (.034, 1.), (.103, .92))):
        P = [q(.10, b, .06), q(.185, b, .045), q(.225, b, -.03), q(.185, b * 1.02, -.125), q(.09, b * 1.04, -.150), q(.185 - .24 * L, b * 1.04, -.135)]
        out.append(keep(T(tube(P, [.036, .041, .041, .040, .036, .022], 6, 7, up=p, smooth=30), pal, .9), 3))
    P = [q(-.12, .10, .05), q(-.04, .175, .02), q(.05, .185, -.05), q(.10, .150, -.12)]; out.append(keep(T(tube(P, [.045, .046, .040, .022], 6, 6, up=u, smooth=30), pal, .9), 3)); return q(-.22, 0, .05)
n1 = len(F.new); WK, WO = clasp(-1, 'plate', -1), clasp(1, 'own', 1); FINE = F.new[n1:]
SK, EK = V((-.77, -.10, 1.50)), V((-.64, -.44, 1.08)); SO, EO = V((.50, -.12, 1.46)), V((.53, -.43, 1.05))
# the king's sleeve and vambrace, the orc's bare arm
UK = limb(SK, EK, [(-.05, .10), (.15, .135), (.55, .125), (.95, .10)], 'plate', 9, 1.2, .1, (-.5, -1, .3), 30); keep(UK, 2)
VK = keep(limb(EK - (WK - EK) * .10, WK, [(0, .085), (.10, .118), (.40, .128), (.78, .092), (.80, .118), (.97, .125), (.98, .09)], 'plate', 9, 1.3, .15, (0, -1, .2), 25), 2.5)
UO = keep(limb(SO, EO, [(-.1, .12), (.15, .165), (.45, .170), (.85, .135), (1.05, .10)], 'own', 9, 1.2, .1, (.5, -1, .3), 30), 2)
VO = keep(limb(EO - (WO - EO) * .12, WO, [(0, .08), (.12, .135), (.38, .160), (.75, .108), (1, .085)], 'own', 9, 1.3, .15, (0, -1, .2), 30), 2.5)
def cuff(a, b, t, r, w, pal='metal', th=.022, ink=.8): d = (b - a).normalized(); c = a.lerp(b, t); return keep(hoop(c, d.orthogonal().normalized() * r, d.cross(d.orthogonal().normalized()) * r, w, th, 9, pal, ink), 2)
cuff(EK, WK, .96, .108, .028); cuff(EO, WO, .80, .112, .050, 'iron', .026); cuff(EO, WO, .62, .130, .020, 'metal', .018)
keep(T(ball(.115, EK, 1, 7, 5, 30), 'metal', 1.), 1.5)
# ------------------------------------------------------------------ the king's head
HK = 2.02; KM = TR((-.46, -.10, 2.05), .10, .05, YK - .10, k=HK)
with within(KM):
    FC = keep(T(loft([kr((0, y, z), rx, f, b, kl, 12, 0, 2.3) for z, y, rx, f, b, kl in ((-.125, -.04, .035, .045, .05, .006), (-.095, -.03, .060, .062, .07, .006), (-.045, -.015, .078, .080, .09, 0), (-.004, 0, .084, .080, .10, 0), (.030, 0, .086, .094, .10, 0), (.075, 0, .088, .092, .105, 0), (.110, .0, .084, .085, .10, 0))], smooth=30), 'skin', 1.1), 2.5)
    on_ = on_parts([FC]); P = lambda x, z, o=.006: V((x, on_(x, z) - o + .008, z))
    keep(leaf([P(0, .060, .006), P(0, .020, .026), P(0, -.030, .052), P(0, -.044, .008)], [.014, .015, .026, .010], .85, (0, -1, .1), 0, 'skin', .6), 2)
    for s in (-1, 1):
        keep(leaf([P(s * .012, .010, .005), P(s * .042, .008, .007), P(s * .080, .018, .004)], [.012, .024, .006], .3, (s * .4, -1, 0), 0, 'ink', 0), 4)
        keep(leaf([P(s * .022, .000, .014), P(s * .044, -.001, .014), P(s * .066, .008, .012)], [.002, .0095, .002], .4, (s * .4, -1, 0), 0, 'glow', 0), 5)
        keep(leaf([P(s * .004, .040, .018), P(s * .046, .042, .022), P(s * .094, .012, .010)], [.012, .019, .004], .7, (s * .3, -1, .3), 0, 'hair', .6), 2)
        keep(leaf([(s * .002, -.112, -.050), (s * .036, -.108, -.060), (s * .070, -.082, -.095), (s * .076, -.070, -.150)], [.012, .020, .017, 0], .6, (s * .4, -1, .1), 0, 'hair', .7), 2)       # moustache
        for j, (x, y, z0, z1, w) in enumerate(((.088, .010, .06, -.20, .034), (.080, .070, .06, -.24, .042), (.040, .105, .06, -.27, .045))): keep(leaf([(s * x, y, z0), (s * (x + .022), y + .012, mix(z0, z1, .55)), (s * (x + .004), y - .006, z1)], [w, w * 1.05, 0], .5, (s, (y - .03) * 14, 0), 0, 'hair', .9), 1.6)
    for x, z1, w in ((-.050, -.235, .030), (.050, -.235, .030), (0, -.315, .040)): keep(leaf([(x, -.066, -.080), (x * 1.15, -.098, -.150), (x * .8, -.082, z1)], [w * .9, w * 1.1, 0], .7, (x * 6, -1, 0), 0, 'hair', .9), 2)
    leaf([(-.030, -.112, -.076), (0, -.118, -.072), (.030, -.112, -.076)], [.002, .009, .002], .4, (0, -1, 0), 0, 'ink', 0)
    keep(T(loft([kr((0, .005, z), rx, f, b, 0, 12, 0, 2.2) for z, rx, f, b in ((.050, .094, .100, .110), (.100, .092, .096, .108))], smooth=30), 'hair', .9), 1.5)
    keep(T(loft([kr((0, .005, z), rx, f, b, 0, 10, 0, 2.2) for z, rx, f, b in ((.085, .100, .108, .108), (.135, .102, .110, .112), (.178, .062, .066, .072), (.190, .010, .010, .010))], smooth=0), 'field', 1.), 5)      # the velvet in the crown
    cq = lambda a, r, z: V((S(a) * .096 * r, .005 - C(a) * .104 * r, z))
    keep(T(loft([[cq(2 * pi * i / 14, r, z) for i in range(14)] for r, z in ((.97, .050), (1.13, .054), (1.17, .078), (1.13, .102), (.97, .104))], (False, False), 20), 'metal', 1.), 3)
    for i in range(7):
        U.use('whole' if i in (2, 5) else 'base'); a = 2 * pi * i / 7; h = .165 if i == 0 else .125; keep(leaf([cq(a, 1.05, .080), cq(a, 1.16, .080 + h * .55), cq(a, 1.30, .080 + h * 1.15)], [.034, .031, 0], .42, V((S(a), -C(a), 0)), 0, 'metal', .9), 3)
    U.use('worn')
    for i in (2, 5): a = 2 * pi * i / 7; keep(leaf([cq(a, 1.05, .080), cq(a - .06, 1.14, .115), cq(a + .10, 1.16, .150)], [.034, .032, .004], .42, V((S(a), -C(a), 0)), 0, 'metal', .9), 3)
    U.use('base'); prismo((0, -.122, .080), UP, .050, .017, 'glow', .4)
# ------------------------------------------------------------------ the warlord's head, thrust forward out of his hump
OM = TR((.57, -.11, 1.83), -.13, -.04, YO + .02, k=1.95)
n0 = len(F.new)
with within(OM):
    OH = orc_head(U, Matrix.Identity(4), jaw='head', tusk=1.25, wide=1.05, ears=.75, brow=1.12, chin=1.0, skin='own')
    OHX = F.new[n0 + 1:]
    for h, s in enumerate((-1, 1)):       # not angry any more: the brows and the eyes sink outward
        q = F.new[n0 + 1 + 6 * h:]; f = lambda x, t: next(mix(a[1], b[1], (x - a[0]) / (b[0] - a[0])) for a, b in zip(t, t[1:]) if x <= b[0]); x_ = lambda v: clamp(abs(v.x), 0, .49)
        warp(q[2], lambda v: V((v.x, v.y + .010, v.z + .006 + f(x_(v), ((0, .024), (.05, .010), (.105, -.018), (.15, -.055), (.5, -.055)))))); [warp(o, lambda v, k=k, m=m: V((v.x, v.y - .006 - m, -.013 + (v.z + .013 - .30 * (x_(v) - .06)) * k))) for o, k, m in ((q[0], 1.05, 0), (q[1], 1.5, .008))]
    for s in (-1, 1):
        keep(tusk((s * .085, .015, .085), [(s * .175, .02, .115), (s * .225, .0, .185), (s * .210, -.045, .270)], .046, 'bone', 7, 1.1, 7), 3)
        d = V((s, .05, .35)); hoop(V((s * .135, .018, .104)), V((-.35 * s, 0, 1)).normalized() * .046, V((0, 1, 0)) * .046, .014, .010, 8, 'metal', .6)
    for i in range(4): t = i / 3; y, z = mix(-.075, .13, t), .125 + .02 * S(t * pi) - .05 * t; keep(leaf([(0, y, z - .02), (0, y + .035, z + .045), (0, y + .10, z + .085 - .05 * t)], [.030, .024, 0], .45, XX, 0, 'hair', .7), 1.5)
for o in F.new[n0:]:
    if not o.get('detail'): keep(o, max(2., o.get('keep', 1)))
# ------------------------------------------------------------------ one cloth on two backs: stations (collar, shoulder, middle, hem)
def ST(*r): return [V(q) for q in r]
ZH = .05
STN = [ST((-.60, -.22, 1.70), (-.88, -.36, 1.50), (-.97, -.43, .95), (-.93, -.45, ZH)), ST((-.70, -.10, 1.76), (-1.0, -.15, 1.60), (-1.02, -.23, .92), (-.965, -.25, ZH)), ST((-.72, .02, 1.78), (-1.0, .08, 1.60), (-1.0, .02, .90), (-.965, .0, ZH)), ST((-.70, .11, 1.80), (-.94, .26, 1.60), (-.98, .26, .90), (-.965, .27, ZH)),
       ST((-.62, .16, 1.81), (-.80, .36, 1.60), (-.88, .41, .90), (-.90, .455, ZH)), ST((-.52, .15, 1.81), (-.60, .37, 1.58), (-.66, .43, .90), (-.68, .462, ZH)), ST((-.40, .12, 1.76), (-.41, .35, 1.50), (-.44, .42, .85), (-.46, .462, ZH)), ST((-.28, .11, 1.55), (-.27, .31, 1.28), (-.28, .39, .75), (-.28, .462, ZH + .03)),
       ST((-.14, .15, 1.28), (-.14, .29, 1.06), (-.13, .38, .66), (-.13, .46, ZH + .05)), ST((0, .18, 1.17), (0, .30, .97), (0, .39, .60), (0, .46, ZH + .07)), ST((.15, .12, 1.32), (.14, .32, 1.10), (.13, .39, .66), (.13, .46, .16)),
       ST((.28, .04, 1.62), (.27, .35, 1.40), (.28, .42, .75), (.29, .462, .05)), ST((.40, .09, 1.80), (.42, .42, 1.58), (.45, .43, .85), (.46, .462, .17)), ST((.53, .13, 1.92), (.60, .42, 1.64), (.65, .45, .90), (.66, .462, .04)), ST((.64, .13, 1.93), (.82, .38, 1.62), (.88, .43, .90), (.88, .455, .18)),
       ST((.72, .09, 1.88), (.98, .22, 1.54), (1.0, .27, .85), (.965, .29, .05)), ST((.75, .0, 1.80), (1.02, .02, 1.48), (1.01, .03, .85), (.965, .03, .20)), ST((.73, -.10, 1.70), (.97, -.17, 1.42), (.97, -.18, .85), (.95, -.20, .05)), ST((.67, -.19, 1.60), (.79, -.31, 1.34), (.77, -.31, .85), (.78, -.27, .22)), ST((.60, -.24, 1.54), (.72, -.42, 1.28), (.74, -.42, .85), (.70, -.43, .10))]
NU, NV = (len(STN) - 1) * 2, 4; ROW = (0, .17, .35, .64, 1.); COL = [[spline(s, 101)[int(r * 100)] for r in ROW] for s in STN]
def node(i, j):
    k = i // 2; p = COL[k][j]
    if i % 2:
        a, b = COL[max(0, k - 1)][j], COL[min(len(STN) - 1, k + 2)][j]; p = (COL[k][j] + COL[k + 1][j]) * .5625 - (a + b) * .0625; c = V((-.55, .05, p.z)) if p.x < -.3 else V((.55, .05, p.z)) if p.x > .3 else V((p.x, -.3, p.z)); d = (c - p); d.z = 0; t = ROW[j]; p = p + d.normalized() * .055 * sm(.10, .75, t)
        if j == NV: p.z = .07 if i < 18 else .10 + .12 * (k % 2)
    return p
GR = [[node(i, j) for j in range(NV + 1)] for i in range(NU + 1)]
CK = keep(sheet(lambda u, v: GR[int(round(u * NU))][int(round(v * NV))], NU, NV, .020, 'field', 'ink', 1.7, 22, ref=(0, -.1, .7)), 9); CK['freev'] = [0.] * len(CK.data.vertices)
def ct(i, j):
    """The cloth at station i, j from 0 at the collar to 5 at the hem."""
    v = clamp(j / 5); j = next(k + (v - ROW[k]) / (ROW[k + 1] - ROW[k]) for k in range(NV) if v <= ROW[k + 1]); i = clamp(i, 0, NU); a, b = min(int(i), NU - 1), min(int(j), NV - 1); p, q = i - a, j - b; return GR[a][b].lerp(GR[a + 1][b], p).lerp(GR[a][b + 1].lerp(GR[a + 1][b + 1], p), q)
def cn(i, j): e = .4; a = ct(i + e, j) - ct(i - e, j); b = ct(i, j + e) - ct(i, j - e); n = a.cross(b); n = n if n.dot(ct(i, j) - V((clamp(ct(i, j).x, -.5, .5), -.1, 1.0))) > 0 else -n; return n.normalized()
SEAM = 18; SH_ = 1.15          # SH_: the row that runs over the shoulders
def hem(i0, i1, j, w, pal='metal'):
    rs = []
    for i in range(i0, i1 + 1): p = GR[i][j]; n = cn(i, 4.8); rs.append([p + UP * w * 1.6 + n * .016, p + n * .032, p - UP * w * .3 + n * .012, p - n * .02])
    return keep(T(loft(rs, (True, True), 0), pal, .7), 2)
hem(0, SEAM, NV, .024)
keep(rib([(ct(SEAM + (.10 if j % 2 else -.10), j * .5) + cn(SEAM, j * .5) * .018, cn(SEAM, j * .5)) for j in range(11)], .017, 'metal', ends=(1, 1)), 9)          # the seam, and its stitches
for j in (.6, 1.25, 1.9, 2.55, 3.2, 3.85, 4.5): keep(leaf([ct(SEAM - 1.0, j - .12) + cn(SEAM - 1, j) * .022, ct(SEAM, j) + cn(SEAM, j) * .030, ct(SEAM + 1.0, j + .12) + cn(SEAM + 1, j) * .022], [.012, .020, .012], .7, (0, 1, .2), 0, 'metal', .5), 2)
for i in list(range(3, 18, 2)) + list(range(21, 36, 2)): detail(rib([(ct(i, j) + cn(i, j) * .008, cn(i, j)) for j in (2.1, 3.3, 4.6)], .012, 'ink'))
# ------------------------------------------------------------------ sword and axe, driven into the crack together and tied: a V that opens on the beacon
SG_ = V((0, -.455, .17)); PL_ = V((0, -1, .15))
SD_ = V((.80, 0, -1)).normalized(); s0 = SG_ - SD_ * .60
keep(leaf([s0 + SD_ * .12, s0 + SD_ * .22, s0 + SD_ * .60, s0 + SD_ * .82], [.052, .060, .050, .030], .28, PL_, 0, 'steel', 1.1), 4); X_ = SD_.cross(V((0, -1, 0))).normalized()
keep(leaf([s0 + SD_ * .07 + X_ * .16, s0 + SD_ * .115, s0 + SD_ * .07 - X_ * .16], [.018, .034, .018], .8, PL_, 0, 'metal', .8), 3); keep(beam(s0 - SD_ * .09, s0 + SD_ * .10, .024, 'leather', .7, 6), 2); keep(T(ball(.042, s0 - SD_ * .11, 1, 6, 4, 0), 'metal', .7), 1)
AD = V((-.80, 0, -1)).normalized(); a0 = SG_ - AD * .66 + V((0, .035, 0)); keep(beam(a0 - AD * .06, a0 + AD * .84, .027, 'wood', .8, 6), 3)
AM = frame(a0 + AD * .10, -AD, (0, -1, 0)); o = [(-.03, .08), (.08, .09), (.20, .19), (.255, .0), (.21, -.18), (.09, -.09), (-.03, -.08)]
keep(T(loft([[AM @ V((.09 + (x - .09) * k, y, z * k)) for x, z in o] for k, y in ((.82, -.028), (1, 0), (.82, .028))], (True, True), 0), 'iron', 1.1), 4)
for y, n in ((-.031, -1), (.031, 1)): keep(raw([AM @ V((x, y, z)) for x, z in ((.170, .150), (.226, 0), (.182, -.140), (.150, 0))], [(0, 1, 2, 3)], 'steel', 0., 0., AM.to_3x3() @ V((0, n, 0))), 9)
bz = SG_ + V((0, -.035, .03))
for s, L in ((1, .15), (-1, .13)):
    keep(leaf([bz, bz + V((s * .07, .0, .085)), bz + V((s * .16, .01, .065)), bz + V((s * .09, .0, -.005)), bz], [.012, .036, .040, .026, .010], .3, (0, -1, .3), 0, 'field', .8), 3); keep(leaf([bz, bz + V((s * .06, .0, -.08)), bz + V((s * .13, .01, -L))], [.018, .032, .026], .3, (0, -1, 0), 0, 'field', .8), 3)
T(ball(.034, bz + V((0, -.012, 0)), 1, 6, 4, 0), 'metal', .6)
# ------------------------------------------------------------------ belts, tabard
KQ = rot(YK, (-.62, .05, 0)); OQ = rot(YO, (.60, .02, 0))
keep(T(loft([kr((-.618, .047, z), rx, f, b, 0, 12, YK, 2.3) for z, rx, f, b in ((1.00, .24, .205, .205), (1.01, .262, .228, .22), (1.075, .262, .23, .22), (1.085, .24, .21, .20))], (False, False), 20), 'metal', .9), 2)
TB = keep(sheet(lambda u, v: KQ((u * 2 - 1) * mix(.105, .150, v), -mix(.225, .345, v ** .8) - .012 * S(u * 9), mix(1.01, .20, v * (1 - .16 * abs(u * 2 - 1)))), 4, 4, .014, 'field', 'lining', 1., 40, ref=KQ(0, 1, .6)), 5)
OBT = keep(T(loft([kr((.60, .02, z), rx, f, b, 0, 12, YO, 2.3) for z, rx, f, b in ((.74, .305, .34, .27), (.75, .325, .362, .285), (.86, .325, .358, .285), (.87, .305, .335, .27))], (False, False), 20), 'hide', 1.), 2)
LC = keep(sheet(lambda u, v: OQ((u * 2 - 1) * mix(.15, .19, v), -mix(.385, .40, v ** .8) - .015 * S(u * 9), mix(.80, .16, v * (1 - .22 * (int(round(u * 4)) % 2)))), 4, 4, .014, 'field', 'lining', 1., 40, ref=OQ(0, 1, .6)), 5)
# ------------------------------------------------------------------ his collar: gold and a clasp; the warlord's: grey fur
keep(leaf([GR[i][0] + V((0, 0, .012)) for i in range(0, 15)], [.016] + [.022] * 13 + [.010], .9, (0, 0, 1), 0, 'metal', .7), 3); keep(leaf([GR[0][j] + cn(0, ROW[j] * 5) * .012 for j in range(NV + 1)], [.020] * (NV + 1), .9, (-.4, -1, .1), 0, 'metal', .6), 3)
for i in range(24, NU + 1, 2):
    p = GR[i][0]; d = (p - V((.57, -.02, p.z))); d.z = 0; d.normalize(); L = .15 + .05 * (i // 2 % 2); keep(leaf([p - d * .07 + UP * .03, p + d * L * .5 + UP * .045, p + d * L - UP * L * .75], [.060, .080, 0], .42, d + UP * .8, 0, 'fur', .9), 2)
# ------------------------------------------------------------------ gold in the cracks
def vein(o, d, pts, w=.020, far=False):
    """A crack mended with gold: thrown on the parts o along d, black at its edges."""
    f, d = ray(o, d, .006), V(d).normalized(); P = [f(p) for p in spline(pts, 2 * len(pts) - 1)]; q = [keep(rib([(p - d * k, -d) for p in P], w * m, pal), 9) for k, m, pal in ((0, 1.7, 'ink'), (.008, 1., 'metal'))]; return detail(q) if far else q
FR_ = (0, 1, 0)
vein([KB], FR_, [(-.36, 0, 1.62), (-.44, 0, 1.50), (-.37, 0, 1.38), (-.46, 0, 1.22)]); vein([OB], FR_, [(.74, 0, 1.44), (.66, 0, 1.30), (.75, 0, 1.18), (.66, 0, .98), (.72, 0, .90)])
vein([HL], FR_, [(-.10, 0, .64), (-.18, 0, .52), (-.14, 0, .38), (-.27, 0, .22), (-.24, 0, .08)]); vein([HR], FR_, [(.10, 0, .60), (.19, 0, .46), (.15, 0, .34), (.27, 0, .16), (.24, 0, .06)])
vein([VK], (.1, 1, -.2), [EK.lerp(WK, t) + UP * h for t, h in ((-.02, .02), (.16, .05), (.30, -.05), (.48, .05), (.62, .0), (.72, .05))])
vein([UO, VO], (.1, 1, -.1), [(.46, 0, 1.52), (.55, 0, 1.40), (.46, 0, 1.29), (.60, 0, 1.17), (.50, 0, 1.04), (.56, 0, .97)], .024)
def pen(o, d, pts, w=.009, pal='joint'):
    """A joint in the stone, thrown on it along d."""
    f = ray([o], d, .008); detail(rib([(f(p), -V(d).normalized()) for p in spline(pts, 2 * len(pts) - 1)], w, pal, .3))
for x, z0, z1 in ((-.84, .98, .40), (-.74, .95, .30), (-.62, .90, .34)): pen(KB, (.3, 1, 0), [(x, 0, z0), (x + .02, 0, mix(z0, z1, .5)), (x + .01, 0, z1)], .012, 'ink')
vein([OH], (.1, .8, -.6), [OM @ V(q) for q in ((.030, -.14, .055), (.052, -.10, .09), (.026, -.05, .13), (.056, .0, .14), (.030, .06, .14), (.052, .13, .10))], .022)
vein([FC], V((S(YK), -C(YK), 0)) * -1, [KM @ V(q) for q in ((-.050, -.12, .045), (-.066, -.11, .0), (-.052, -.12, -.035), (-.070, -.11, -.07))], .011)
FINE += [OH, FC] + OHX
cuff(SK, EK, .46, .128, .020, 'metal', .016)
for h in (HL, HR):
    q = max((v.co for v in h.data.vertices), key=lambda p: p.z); m = sorted((v.co.copy() for v in h.data.vertices), key=lambda p: -p.z)[:6]; c = sum(m, V()) / 6; P_ = sorted((c + (p - c) * 1.10 + UP * .012 for p in m), key=lambda p: math.atan2(p.y - c.y, p.x - c.x)); keep(T(loft([[p - UP * (.02 + .05 * (i % 2)) for i, p in enumerate(P_)], P_, [c + (p - c) * .5 + UP * .022 for p in P_]], (False, True), 0), 'snow', .7), 3)
for i, a in enumerate(((-.42, -.40, .14, .07, .05, .2), (.36, -.43, .10, .05, .04, 0), (-.93, -.30, .05, .13, .05, 0), (.93, .36, .05, .10, .05, 0))): drift(*a, seed=i + 3)
U.use('worn'); arrow(ct(33, 1.9), (1, 0, .2), (0, -.2, .4)); arrow(ct(7, 1.7), (-.3, 1, .3), (0, 0, .3)); pen(OB, (0, 1, 0), [(.52, 0, 1.0), (.62, 0, .86), (.56, 0, .70), (.66, 0, .5)], .018, 'ink'); hole(lambda t, v: (ct(t * NU, v * 5), cn(t * NU, v * 5)), .24, .55, .03, .08, False)
U.use('base')
def bsign(i, j, k): n = cn(i, j); return {'M': frame(ct(i, j) + n * .02, UP - n * n.z, n) @ Matrix.Diagonal((k, k, k, 1)), 'on': [CK]}
SG = [bsign(33, 2.5, .85), bsign(4, 2.6, .85), bsign(10, 2.7, 1.0), bsign(26, 2.7, 1.0)]
U.kit(beacons={'at': (0, YB, .62), 'k': .84}, spires={'at': (-.03, .16, 1.16), 'k': .82, 'r': .15}, crowns=[], ridges=[{'pts': [ct(3, SH_), ct(7, SH_), ct(11, SH_)], 'k': .55, 'yaw': 1.57}, {'pts': [ct(24.5, SH_), ct(28, SH_), ct(32, SH_)], 'k': .55, 'yaw': 1.57}], horns=[{'at': (s * .30, YB - .16, .30), 's': s, 'k': .8} for s in (-1, 1)], sign=SG)
small(.10)
for g in F.groups:                    # what the light copy may cut harder: big round parts keep their shape anyway
    for o in F.groups[g]:
        if o.get('keep') and o['keep'] < 8.5 and g[0] != 'E': o['keep'] = max(1., o['keep'] * LK)
[keep(o, 2.6) for o in FINE if not o.get('detail')]          # hands and faces need theirs more than the cloth does
if os.environ.get('TRIS'):
    q = [(o, sum(len(p.vertices) - 2 for p in o.data.polygons)) for g in ('base', 'blade_good') for o in F.groups[g] if not o.get('detail')]; t = sum(b for a, b in q); r = LT / t; e = sorted(((int(b * clamp(r * (1.25 if b < 60 else 1) * a.get('keep', 1.), .12, 1.)), b, a.get('keep', 1.), a.name) for a, b in q), key=lambda x: -x[0]); print('INK LT', len(q), t, sum(x[0] for x in e), e[:45])
settle(U); standard(U); weigh()
U.finish(light=LT)
