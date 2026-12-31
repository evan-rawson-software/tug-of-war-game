"""Abyssal Shrine, Ink Legend: the monkfish at prayer. An idol of dark stone sits up in a pointed hood of its own ribbed fins, jaw thrust out, needle teeth crossed, one great pearl eye that never shuts; the tip of
the hood runs out into the rod of its lure, and the lure's lamp hangs over an offering bowl between its two fin hands, in the middle of a second eye laid in the floor. Whoever comes past is stared still
(Shadow, Silver, an aura: nobody stands at its door)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink_build import *
from ink import detail
from race_tidefolk_ink import *
import race_tidefolk_ink as RT, ink_build as IB
from build_humans import lay
box = IB.box; rib = IB.rib
U = InkBuilding('t_shadow', ground='stone'); keep(F.new[:], 3); U.use('base'); U.guard = 0; U.door_r = 0
U.palette(**{k: v for k, v in RT.TIDE.items() if k not in ('cloth', 'clothD', 'skin', 'hair', 'hide')}, stone=('#8f8aa6', '#575270', '#201c33'), hide=('#5b4680', '#33244f', '#0f0a1c'))
B, A = (V((*U.at(0, r), 0)) for r in (0, 1))          # the tile of the idol, the tile of the bowl
rg = random.Random(4); YZ = lambda *v: V(v).normalized()

# ------------------------------------------------------------------ the floor: worn slabs, and an eye laid in them round the bowl
FZ = .055
def slab_(pts, z0, z1, pal='stone', ink=1., k=.97): c = sum((V((*p, 0)) for p in pts), V()) / len(pts); return keep(T(loft([[c + (V((*p, 0)) - c) * q + UP * z for p in pts] for z, q in ((z0, 1), (z1 - .015, 1), (z1, k))], (True, True), 0), pal, ink), 2)
slab_([(-.46, -.955), (.40, -.965), (.465, -.90), (.46, .0), (-.465, .0)], 0, FZ)
def flat(P, z, pal, free=0.): return raw([V((*p, z)) for p in P], [tuple(range(len(P)))], pal, 0., free, UP)
O = V((A.x, A.y - .02, 0)); al = lambda w, h, n=9: [(O.x + w * (1 - 2 * i / n), O.y - h * S(pi * i / n) ** .8) for i in range(n)] + [(O.x - w * (1 - 2 * i / n), O.y + h * S(pi * i / n) ** .8) for i in range(n)]
flat(al(.455, .345), FZ + .003, 'ink'); flat(al(.415, .305), FZ + .006, 'own'); C_ = lambda r, n=16: [(O.x + r * C(2 * pi * i / n), O.y + r * S(2 * pi * i / n)) for i in range(n)]
flat(C_(.292), FZ + .009, 'ink'); flat(C_(.268), FZ + .012, 'hide')
for i in range(10): a = 2 * pi * i / 10; d = V((C(a), S(a), 0)); detail(leaf([O + d * .16 + UP * (FZ + .013), O + d * .20 + UP * (FZ + .016), O + d * .262 + UP * (FZ + .013)], [.010, .020, 0], .15, UP, 0, 'ownD', 0))

for P, w in (([(.455, -.30), (.40, -.31), (.37, -.29)], .007), ([(-.455, -.24), (-.37, -.25), (-.33, -.13)], .008), ([(.22, -.13), (.25, -.21), (.40, -.22)], .007)): rib([(V((*q, FZ + .004)), UP) for q in P], w, 'joint', .5, ends=(1, .2))
# ------------------------------------------------------------------ the steps it sits on
for w, y0, y1, z in ((.475, .97, -.10, .11), (.44, .97, .0, .19)): slab_([(-w, y0), (-w, y1 + .05), (-w + .06, y1), (w - .06, y1), (w, y1 + .05), (w, y0)], .0, z, k=.975)

# ------------------------------------------------------------------ the fish: a jaw like a bowl of needles, a brow, one eye
CY = B.y - .04
def hr(z, rx, f, b, drop=0., cy=CY - .15, n=16, key=.03):
    f -= .15; b = min(b, .18)
    out = []
    for i in range(n):
        a = 2 * pi * i / n; s, c = S(a), C(a); k = (abs(s) ** 2.3 + abs(c) ** 2.3) ** (-1 / 2.3); out.append(V((s * k * rx, cy - c * k * (f if c > 0 else b) - (key if i == 0 else 0), z - drop * (1 - max(c, 0)))))
    return out
jaw = keep(T(loft([hr(.14, .36, .40, .20), hr(.30, .400, .49, .20), hr(.47, .425, .56, .20, .04), hr(.585, .435, .60, .20, .10), hr(.625, .420, .59, .20, .11), hr(.620, .375, .53, .20, .10), hr(.52, .33, .44, .18, .06)], (True, True), 0), 'hide', 1.5, back=('ink', lambda p: p.index >= 16 * 5)), 2)
paint_ = lambda o, fn: [setattr(o.data.uv_layers['UV'].data[l], 'uv', ((PAL[k] + .5) / NPAL, o.data.uv_layers['UV'].data[l].uv[1])) for p in o.data.polygons for k in (fn(p),) if k for l in p.loop_indices]
paint_(jaw, lambda p: 'skinD' if 16 * 3 <= p.index < 16 * 5 else None)          # lips
keep(T(loft([hr(.48, .33, .20, .16), hr(1.0, .33, .26, .14)], (True, True), 0), 'ink', 0), 3)          # the deep in it
head = keep(T(loft([hr(.76, .345, .32, .20, .20), hr(.775, .40, .40, .22, .20), hr(.835, .42, .43, .22, .20), hr(.96, .405, .425, .22, .12), hr(1.10, .355, .37, .20, .04), hr(1.25, .22, .25, .12), hr(1.32, .10, .12, .05)], (True, True), 0), 'hide', 1.5, back=('ink', lambda p: p.index < 16 or len(p.vertices) == 16 and p.normal.z < 0)), 2)
paint_(head, lambda p: 'skinD' if 16 <= p.index < 32 else None)
def needle_(b, d, L, w, bend=(0, 0, 0)): b, d = V(b), V(d).normalized(); return keep(leaf([b - d * .03, b + d * L * .5 + V(bend) * .5, b + d * L + V(bend)], [w, w * .72, 0], .8, (d.cross(XX)), 0, 'bone', .8), 2)
for i, L in enumerate((.17, .26, .20, .33, .22, .22, .34, .19, .27, .16)):
    a = (i - 4.5) / 4.5 * 1.30; p = V((S(a) * .40, CY - C(a) * .565, .615 - .10 * (1 - C(a)))); needle_(p, (S(a) * .10, .22, 1), L, .030, (S(a) * .02, .035, 0))
for i, L in enumerate((.14, .20, .15, .24, .16, .23, .15, .20, .14)):
    a = (i - 4) / 4 * 1.12; p = V((S(a) * .375, CY - C(a) * .365, .790 - .20 * (1 - C(a)))); needle_(p, (S(a) * .06, -.22, -1), L, .026)
# the eye: wide open
EN = YZ(.0, -1, .52); ER = .205; EC = V((0, CY - .290, 1.040)); EX = EN.cross(UP).normalized() * -1; EY = EN.cross(EX).normalized(); EY = EY if EY.z > 0 else -EY
def cap_(t0, t1, k, pal, ink=0., n=14, sq=1., free=0.):
    """A band of the eyeball between two angles off its gaze."""
    rs = [[EC + (EN * C(t) + (EX * C(2 * pi * i / n) * sq + EY * S(2 * pi * i / n)) * S(t)).normalized() * ER * k for i in range(n)] for t in (t0, (t0 + t1) / 2, t1)]; o = keep(T(loft(rs, (True, False), 40), pal, ink), 4); o['freev'] = [free] * len(o.data.vertices); return o
o = keep(T(ball(ER, EC, 1, 14, 9), 'own', 1.2), 3); o['freev'] = [0.] * len(o.data.vertices)
cap_(.02, .74, 1.015, 'ink'); cap_(.02, .62, 1.03, 'glow', free=1.); cap_(.02, .40, 1.045, 'el', free=.3); cap_(.02, .27, 1.06, 'ink')
for x, y, r in ((-.36, .34, .058), (.30, -.32, .026)): p = EC + (EN + EX * x + EY * y).normalized() * ER * 1.07; n_ = (p - EC).normalized(); raw([p + (EX * C(2 * pi * i / 7) + EY * S(2 * pi * i / 7)) * r for i in range(7)], [tuple(range(7))], 'mark', 0., 0., n_)
RL = [EC + (EN * .25 + EX * C(a) + EY * S(a)).normalized() * ER * 1.09 for a in [2 * pi * i / 18 for i in range(18)]]; keep(loop(RL, .036, .030, 'metal', 1., True, nrm=lambda i, p: (p - EC) + EN * .1), 2)
for s in (-1, 1):          # the frown over it
    keep(leaf([(s * -.015, CY - .455, 1.240), (s * .12, CY - .425, 1.295), (s * .25, CY - .330, 1.330), (s * .36, CY - .20, 1.43)], [.030, .050, .046, 0], .75, (s * .25, -1, .6), 7, 'hide', 1.2, 40), 2)
    lay([head], [(s * .19, .0, 1.02), (s * .27, .02, .96), (s * .34, .08, .88)], .010); lay([jaw], [(s * .14, -.12, .50), (s * .26, -.08, .42), (s * .36, .06, .40)], .010); lay([jaw], [(s * .12, -.08, .38), (s * .22, -.04, .31), (s * .31, .08, .29)], .008)
    for x, L, w in ((.05, .30, .030), (.145, .24, .030), (.235, .17, .026)): y = CY - .57 * C(x * 2.2); b_ = V((s * x, y, .47 - .15 * x)); keep(leaf([b_, b_ + V((s * .012, -.055, -L * .45)), b_ + V((s * .035, -.030, -L * .85)), b_ + V((s * .065, -.075, -L))], [w * .8, w, w * .7, 0], .7, (s * .3, -1, .2), 6, 'skinD', .9), 3); (detail(F.new[-1]) if x < .1 else 0)          # the beard

# ------------------------------------------------------------------ the hood: one great fin from the brow over the back to the ground, ribbed, its tip drawn out into the rod
PK = V((0, .055, 1.60)); NR = 9; NV = 7
EV = [PK, V((.135, .085, 1.385)), V((.305, .115, 1.18)), V((.430, .135, .88)), V((.468, .15, .56)), V((.462, .17, .27))]
BV = [PK, V((0, .27, 1.435)), V((0, .58, 1.28)), V((0, .78, .96)), V((0, .875, .57)), V((0, .94, .17))]
def hood(u, v, off=0.):
    a = u * 2 - 1; i = round(u * 2 * NR); hi = i % 2 == 0; q = abs(a) * pi / 2; t = v * (1.045 if hi else .955 + .045 * (1 - v)) if v > .8 else v; t5 = clamp(t, 0, 1.05)
    e, b = spline(EV, 41), spline(BV, 41); f = min(t5, 1) * 40; j = min(39, int(f)); e = e[j].lerp(e[j + 1], f - j) + (e[40] - e[39]) * max(0, t5 - 1) * 40; b = b[j].lerp(b[j + 1], f - j) + (b[40] - b[39]) * max(0, t5 - 1) * 40
    bul = 1 + .04 * S(q * 2); p = V(((1 if a > 0 else -1) * e.x * S(q) ** .92 * bul, e.y + (b.y - e.y) * C(q) * bul, b.z + (e.z - b.z) * (1 - C(q)))); n = V((p.x, (p.y - CY) * .9, max(0., p.z - .85))).normalized()
    return p + n * ((.020 if hi else -.026) * sm(0, .35, v) + off)
H_ = keep(sheet(hood, 2 * NR, NV, .022, 'field', 'ink', 1.6, 0, ref=(0, CY - .1, .8)), 9); H_['freev'] = [0.] * len(H_.data.vertices)
for i in range(0, 2 * NR + 1, 2):          # its rays: shell, running past the hem to a point
    if i in (0, 2 * NR): continue
    u = i / (2 * NR); P = [hood(u, v, .008) for v in (.10, .32, .55, .78, 1.0)]; n = V((P[-1].x, P[-1].y - CY, .1)); tip = P[-1] + (P[-1] - P[-2]).normalized() * .05 + n.normalized() * .03; tip.z = max(tip.z, .03); tip.y = min(tip.y, .985); tip.x = clamp(tip.x, -.49, .49); keep(leaf(P + [tip], [.004, .013, .017, .019, .019, 0], .8, n, 0, 'own', .7, 0), 1.6)
for s in (0, 1): keep(loop([hood(s, v / 10) for v in range(11)], lambda t: mix(.020, .034, t), .034, 'metal', 1., nrm=lambda i, p, s=s: V(((1 if s else -1) * .7, -1, .2))), 2.2)          # silver along the opening
DP = [hood(.5, v, -.02) for v in (.14, .27, .40, .53, .67, .82)]; DT = []          # the fin down its back
for i, (q, L) in enumerate(zip(DP, (.20, .27, .29, .26, .21, .13))): t = (hood(.5, (.14, .27, .40, .53, .67, .82)[i] + .05) - q).normalized(); n = XX.cross(t).normalized(); n = n if n.y > 0 or n.z > .5 else -n; e = q + n * L + t * L * .55; e.y = min(e.y, 1.10); DT.append(e)
fin(DP, DT, 'field', 'own', XX, 1.2, .10, .020, .014)
for s, k in ((-1, 0), (1, 1)):          # and the frill it opens in, ear upon ear
    vv = (.13, .27, .41, .55, .69, .81); P = [hood(k, v, .0) + YY * .02 for v in vv]; Tp = []
    for q, L, up in zip(P, (.17, .24, .27, .25, .20, .13), (1.3, .95, .62, .35, .14, .0)): e = q + V((s, .55, up)).normalized() * L; e.x = clamp(e.x, -.635, .635); Tp.append(e)
    fin(P, Tp, 'field', 'own', V((s * .45, -1, .35)), 1.3, .10, .021, .014)

# ------------------------------------------------------------------ the rod and the lamp
RD = [PK + V((0, .10, -.06)), PK + V((0, -.03, .08)), V((-.03, -.10, 1.77)), V((-.10, -.28, 1.79)), V((-.20, -.44, 1.68)), V((-.265, -.52, 1.50)), V((-.26, -.51, 1.36))]
tentacle(RD, [.075, .056, .043, .036, .030, .025, .020], XX, 16, 6, 'hide', 'hide', None, ink=1.4, k=2.6)
for t, w in ((.17, .062), (.50, .046), (.80, .036)): Q = spline(RD, 21); p = Q[int(t * 20)]; d = (Q[int(t * 20) + 1] - p).normalized(); M = frame(p, d, XX); keep(T(loft([[M @ q for q in ring((0, 0, dz), w * k, None, 7)] for dz, k in ((-.025, .8), (-.012, 1.05), (.012, 1.05), (.025, .8))], smooth=20), 'metal', .7), 1.6)
LC = V((-.255, -.50, 1.195)); o = keep(T(ball(.095, LC, (1, 1, 1.12), 10, 7), 'glow', 1.), 3); o['freev'] = [.9] * len(o.data.vertices)
for i in range(4): a = 2 * pi * i / 4 + pi / 4; d = V((C(a), S(a), 0)); keep(leaf([LC + UP * .165, LC + d * .070 + UP * .105, LC + d * .118 + UP * .0, LC + d * .070 - UP * .095, LC + d * .035 - UP * .165], [.018, .024, .020, .015, 0], .6, d, 0, 'metal', .8, 40), 1.8)

# ------------------------------------------------------------------ the bowl, and the two hands it is held between
BW = V((O.x, O.y, FZ + .26)); keep(T(loft([ring((O.x, O.y, z), r, None, 7) for z, r in ((FZ, .125), (FZ + .035, .125), (FZ + .06, .07), (FZ + .15, .052), (FZ + .19, .09))], (True, True), 0), 'stone', 1.1), 2); keep(bowl(BW - UP * .08, .195, .11, 'metal', 9, 1.2), 2)
for s in (-1, 1):
    W = V((s * .375, -.165, .155)); keep(T(tube([(s * .36, .16, .40), (s * .420, -.0, .33), W + UP * .02], [.10, .080, .060], 7, 7, smooth=0), 'hide', 1.3), 2)
    tp = [V((s * .475, -.40, FZ + .03)), V((s * .47, -.56, FZ + .03)), V((s * .375, -.635, FZ + .035)), V((s * .275, -.585, FZ + .035)), V((s * .215, -.45, FZ + .035))]
    kn = [W.lerp(q, .45) + UP * .075 for q in tp]
    for j in range(4): m = tp[j].lerp(tp[j + 1], .5).lerp(W, .13) + UP * .012; vs = [W + UP * .03, kn[j], tp[j].lerp(kn[j], .12), m, tp[j + 1].lerp(kn[j + 1], .12), kn[j + 1]]; lo = [V((q.x, q.y, FZ + .002)) for q in vs]; keep(raw(vs + lo, [(0, 1, 2, 3), (0, 3, 4, 5), (2, 8, 9, 3), (3, 9, 10, 4), (0, 6, 7, 1), (1, 7, 8, 2), (5, 11, 6, 0), (4, 10, 11, 5)], 'field', 1.1, 0., lambda c, W=W: c - V((W.x, W.y - .15, -.1))), 9)
    for j in range(5): keep(leaf([W + UP * .035, kn[j] + UP * .012, tp[j] + UP * .012, tp[j] + (tp[j] - W).normalized() * .05 - UP * .015], [.013, .014, .012, 0], .8, UP, 0, 'own', .8, 0), 1.8)
    keep(T(loft([ring(W + UP * .02 + V((0, dy, dy * -.7)), r, r, 8, X=XX, Y=YZ(0, .55, .83)) for dy, r in ((.045, .068), (.02, .086), (-.02, .084), (-.045, .062))], smooth=0), 'metal', .9), 1.8)

# ------------------------------------------------------------------ offerings
def whelk(c, r, h, lean, a0=0., wick=True):
    """A whelk on its side of the floor with a candle's light in its mouth."""
    c = V(c); n = 15; P = []; R = []
    for i in range(n): t = i / (n - 1); a = a0 + 2 * pi * 2. * t; q = (1 - t) ** .9; P.append(c + V((C(a) * r * .5 * q, S(a) * r * .5 * q, r * .4 + h * t ** .85)) + V((*lean, 0)) * t); R.append(max(.004, r * .55 * (1 - t) ** .9))
    tentacle(P, R, UP, n - 1, 6, 'own', 'ownD', None, ink=1., k=1.8)
def candle(p, h, r=.030):
    p = V(p); g = [ring(p + UP * z * h + V((.006 * S(z * 9), 0, 0)), r * k, None, 6) for z, k in ((0, 1.35), (.2, 1.), (1, .85))]; keep(T(loft(g, smooth=0), 'bone', .8), 1.5); leaf([p + UP * h, p + UP * (h + .045), p + UP * (h + .115) + WIND * .02], [.012, .026, 0], .8, (0, -1, 0), 0, 'glow', .5)
whelk((-.36, -.80, FZ), .10, .19, (-.02, .03), 1.); candle((-.215, -.875, FZ), .13); candle((-.37, -.665, FZ - .0), .08, .026)
whelk((.385, -.665, FZ), .075, .14, (.02, .02), 2.4)
def fishskull(M):
    with within(M):
        keep(leaf([(0, .12, .05), (0, .03, .07), (0, -.10, .045), (0, -.17, .025)], [.03, .065, .045, 0], .85, UP, 0, 'bone', .9), 2)
        for s in (-1, 1): leaf([(s * .038, .055, .098), (s * .046, .015, .098), (s * .036, -.02, .085)], [.004, .022, .004], .4, (s * .6, 0, 1), 0, 'ink', 0)
        P = [V((0, .12 + .055 * i, .05 - .006 * i)) for i in range(5)]; T(tube(P, [.012, .008], 4, 4), 'bone', .5)
        for i in range(1, 4):
            for s in (-1, 1): detail(leaf([P[i], P[i] + V((s * (.075 - .014 * i), .02, .02)), P[i] + V((s * (.10 - .018 * i), .05, -.02))], [.010, .009, 0], .7, UP, 0, 'bone', .4))
fishskull(place((.12, -.875, FZ), .95, (0, 0, 1.25)))
for p, n, r in (((-.30, .02, .245), (-.4, -1, .2), .030), ((-.24, -.045, .29), (-.3, -1, 0), .022), ((.33, .0, .33), (.6, -1, .1), .028), ((-.17, .115, 1.22), (-.3, -1, .8), .020), ((.36, -.09, .11), (0, 0, 1), .026), ((-.39, -.08, .11), (0, 0, 1), .022)): barnacle(p, n, r, ink=.6)
SG = shield(place((0, -.735, .215), (.27, .34, .215), (-.30, 0, 0)), 0)

U.use('worn')
for P in ([(-.10, -.105, .60), (-.13, -.125, .50), (-.08, -.10, .40), (-.12, -.04, .30)],): lay([jaw], P, .014)
lay([head], [(.22, .02, 1.22), (.27, .03, 1.10), (.24, .02, 1.02), (.30, .04, .94)], .014); arrow(hood(.72, .45), (.8, .4, .3), (.2, 0, .3))
U.use('base')
U.kit(beacons={'at': tuple(BW + UP * .035), 'k': .60}, embers=[{'at': (-.36, -.80, FZ + .17), 'k': .6}], spires={'at': (0, .33, 1.33), 'r': .24, 'k': .52}, crowns=[{'at': (s * .30, .55, 1.05), 'r': .12, 'k': .42} for s in (-1, 1)],
      ridges=[{'pts': [tuple(hood(.5, v)) for v in (.42, .62, .82)], 'k': .45}], horns=[{'at': (s * .40, .06, .80), 's': s, 'k': .55} for s in (-1, 1)], sign=SG, arcs=[((-.25, -.5, 1.3), (0, .3, 1.5))], no_feet=[])
U.finish(light=1700)
