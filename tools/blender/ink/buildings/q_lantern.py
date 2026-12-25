"""Widow's Lantern, Ink Legend: a widow in mourning, tall as a grave statue and bent like a shepherd's crook, holds out a great gilded lantern on its chain to light the dead home.
Her gown is the roof of a small crypt, lifted in a pointed arch on every side; her veil falls down her back under a mourning comb like a halo (Unique, built as Gold)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_undead import *
from build_humans import lay, lay_pt, small, standard, weigh
U = InkBuilding('q_lantern', ground='dirt', shape=['#', '#'], tier=2, element='Light'); keep(F.new[:], 3); U.use('base')
U.palette(stone=GRAVEST, dirt=SOIL, skin=('#f4ecdc', '#b9a9bf', '#54465f'), skinD=('#a08da8', '#6f5f7c', '#3a2e47'), clothD=('#46384f', '#2a2036', '#110c19'), hair=('#2d2436', '#1b1524', '#0c0911')); U.door_r = 0
def tab(q, x):
    """A smooth curve through a table [(x, y ...)], x falling."""
    n = len(q)
    for i in range(n - 1):
        a, b = q[i], q[i + 1]
        if x >= b[0] or i == n - 2: t = clamp((x - a[0]) / (b[0] - a[0])); return [mix(p, r, t) for p, r in zip(a[1:], b[1:])] if len(a) > 2 else mix(a[1], b[1], t)
CX, CY = 0., .50        # the middle of the crypt
# ------------------------------------------------------------------ the crypt: leaning grave stone, a lit arch in each side
FP = [(-.37, .115), (.37, .115), (.37, .885), (-.37, .885)]
mass([(-.42, .045), (.42, .045), (.42, .94), (-.42, .94)], [(0, 0), (.045, .0), (.06, .02)], ink=1.)
mass(FP, [(.05, 0), (.10, .015), (.46, .045), (.74, .13)])
WM = [wmat(FP[i], FP[(i + 1) % 4], .5, 0) for i in range(4)]
def wall(i, z, off=0.): M = WM[i]; o = M.to_3x3() @ V((0, 1, 0)); return frame(M.translation + UP * z + o * (.015 + (z - .10) * .083 - off), UP - o * 0 + V((0, 0, 0)), -o)
for i in (1, 2, 3): n0 = len(F.new); window(wall(i, .10), .075, .27, True, 'metal'); keep(F.new[n0:n0 + 2])
DM = wall(0, .06, .012); dec(DM, lancet(.165, .50), 'metal', .004); dec(DM, lancet(.135, .455), 'ink', .009); dec(DM, lancet(.105, .38), 'glow', .013, [1., .9, .3, 0., .4])
for x in (-.052, 0, .052): leaf([DM @ V((x, -.018, 0)), DM @ V((x, -.024, .22)), DM @ V((x, -.018, .36 - abs(x) * 1.6))], [.008, .010, 0], .6, (0, -1, 0), 0, 'metal', .4)
# ------------------------------------------------------------------ the gown: hollow like a bell, square on its tile, each side drawn up like a curtain
ZW = 1.20
GR_ = [(1.20, .115), (1.05, .165), (.85, .235), (.60, .320), (.35, .390), (.12, .440), (0, .455)]
HEM = {0: (.68, .56, .24, .035), 1: (.50, .40, .17, .03), 2: (.50, .40, .17, .03), 3: (.50, .40, .17, .03)}
def gown(a, v):
    k = a / (2 * pi) * 24; s = lambda i: (lambda j: HEM[((i + 3) // 6) % 4][min(j, 6 - j)])(i % 6); i = int(math.floor(k + 1e-6)); f = k - i; hem = mix(s(i % 24), s((i + 1) % 24), f) if f > 1e-4 else s(i % 24)
    fold = lambda i: (.0, .030, -.030, .035, -.030, .030)[i % 6]; fo = mix(fold(i), fold(i + 1), f); z = mix(ZW, hem, v); r = tab(GR_, z); q = clamp((ZW - z) / .8); p = 2 + 2.6 * q; k_ = (abs(S(a)) ** p + abs(C(a)) ** p) ** (-1 / p); r = r * k_ + fo * (.25 + .75 * q)
    return V((CX + S(a) * r, CY - .06 * (1 - q) - C(a) * r, z))
GW = keep(sheet(lambda u, v: gown(u * 2 * pi, v), 24, 4, .016, 'field', 'ink', 1.5, 25, True, ref=(CX, CY, .5)), 9)
def hemline(P, c, w=.014, pal='metal', closed=True, ink=.7):
    rs = []; n = len(P)
    for i, p in enumerate(P):
        t = (P[(i + 1) % n] - P[i - 1]) if closed or 0 < i < n - 1 else (P[1] - P[0] if i == 0 else P[-1] - P[-2]); o = V((p.x - c[0], p.y - c[1], 0)).normalized(); t.normalize(); o = (o - t * o.dot(t)).normalized(); m = o.cross(t).normalized(); rs.append([p + o * w * 1.1, p + m * w * 1.5, p - o * w, p - m * w * 1.5])
    return keep(T(loft(rs, (True, True), 0, closed=closed), pal, ink), .8)
hemline([gown(2 * pi * i / 24, 1) for i in range(24)], (CX, CY), .015)
for i in range(24):      # folds with the pen, a gold line above the hem
    a = 2 * pi * i / 24
    if i % 6 in (2, 4): lay([GW], [gown(a, v) for v in (.25, .6, .97)], .012, n=5)
for i in range(4):
    a = pi / 4 + i * pi / 2; keep(leaf([gown(a, v) + V((S(a), -C(a), .3)) * .006 for v in (.10, .40, .70, .97)], [.006, .013, .016, .020], .8, (S(a), -C(a), .3), 0, 'metal', .5), 1.5)
    p = gown(a, 1); d = V((S(a), -C(a), 0)); T(ball(.030, V((p.x, p.y, .045)) - d * .01, 1, 6, 4, 0), 'metal', .6)
# ------------------------------------------------------------------ her body: the crook
SP = [V(p) for p in ((0, .46, 1.10), (0, .49, 1.28), (0, .46, 1.52), (0, .33, 1.73), (0, .13, 1.85), (0, -.02, 1.91), (0, -.12, 1.96))]
SEC = [(.125, .115, .115), (.108, .092, .095), (.165, .125, .115), (.205, .130, .120), (.175, .10, .10), (.062, .062, .062), (.055, .055, .055)]
rs = []
for i, (c, (rx, f, b)) in enumerate(zip(SP, SEC)): t = (SP[min(i + 1, 6)] - SP[max(i - 1, 0)]).normalized(); M = frame(c, t, (0, -t.z, t.y)); rs.append([M @ q for q in kr((0, 0, 0), rx, f, b, .012, 10)])
BD = T(loft(rs, smooth=25), 'clothD', 1.3)
T(loft([kr((0, .455, z), rx, rx * .95, rx * .95, .015, 12) for z, rx in ((1.15, .125), (1.165, .150), (1.225, .140), (1.24, .115))], smooth=0), 'metal', .8)
# ------------------------------------------------------------------ her head: a face of grave marble, eyes closed, her tears alight
HC = V((0, -.20, 2.02)); HK = 1.30
HM = Matrix.Translation(HC) @ Euler((.02, .12, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((HK, HK, HK, 1))
with within(HM):
    FC = keep(T(loft([kr((0, -.030, -.205), .026, .082, .04, .008, 12), kr((0, -.022, -.165), .058, .100, .06, .008, 12), kr((0, -.010, -.095), .086, .112, .09, .004, 12), kr((0, 0, -.022), .106, .116, .11, 0, 12), kr((0, 0, .030), .108, .108, .12, 0, 12), kr((0, 0, .075), .109, .122, .12, 0, 12), kr((0, .005, .150), .092, .105, .115, 0, 12), kr((0, .01, .20), .05, .06, .07, 0, 12)], smooth=30), 'skin', 1.1), 2.2)
    on = on_parts([FC]); P = lambda x, z, o=.006: V((x, on(x, z) - o + .008, z))
    leaf([P(0, .085, .004), P(0, .03, .028), P(0, -.030, .046), P(0, -.044, .008)], [.012, .013, .023, .010], .8, (0, -1, .1), 0, 'skin', .5)
    for s in (-1, 1):
        keep(paint([FC], frame((0, 0, 0), UP, (s * .5, -1, 0)), [(s * -.030, .050), (s * .0, .066), (s * .045, .050), (s * .050, .010), (s * .022, -.020), (s * -.016, -.010)], 'skinD', .004), 1)
        keep(leaf([P(s * .020, .034, .012), P(s * .050, .006, .014), P(s * .078, .008, .012), P(s * .100, .032, .006)], [.003, .013, .013, .002], .4, (s * .4, -1, 0), 0, 'ink', 0), 4)
        leaf([P(s * .014, .104, .010), P(s * .052, .098, .012), P(s * .098, .060, .006)], [.002, .010, .003], .4, (s * .4, -1, .1), 0, 'hair', 0)
        leaf([P(s * .054, .0, .008), P(s * .058, -.060, .009), P(s * .052, -.120, .009), P(s * .046, -.182, .006)], [.010, .018, .023, 0], .3, (s * .4, -1, 0), 0, 'ink', 0)
        keep(leaf([P(s * .054, -.004, .014), P(s * .058, -.060, .018), P(s * .052, -.120, .018), P(s * .046, -.168, .012)], [.004, .010, .014, 0], .5, (s * .4, -1, 0), 0, 'glow', 0), 4)
    keep(leaf([P(-.034, -.112, .008), P(0, -.102, .012), P(.034, -.112, .008)], [.002, .011, .002], .4, (0, -1, 0), 0, 'ink', 0))
    leaf([P(-.018, -.132, .006), P(.018, -.132, .006)], [.004, .004], .4, (0, -1, 0), 0, 'skinD', 0)
    # black hair, parted, with a widow's peak
    for s in (-1, 1): leaf([(s * -.004, -.092, .188), (s * .056, -.092, .182), (s * .094, -.056, .108), (s * .112, -.036, .0), (s * .106, -.036, -.14)], [.016, .026, .024, .024, 0], .5, (s * .8, -1, .5), 0, 'hair', .6)
    T(loft([kr((0, .035, -.10), .100, .04, .10, 0, 10), kr((0, .030, .03), .112, .07, .11, 0, 10), kr((0, .025, .12), .100, .098, .10, 0, 10), kr((0, .015, .180), .074, .095, .07, 0, 10), kr((0, .01, .204), .03, .05, .04, 0, 10)], smooth=30), 'hair', .8)
    leaf([(0, -.100, .205), (0, -.128, .165), (0, -.130, .118)], [.020, .024, 0], .6, (0, -1, .2), 0, 'metal', .6)
    for s in (-1, 1): leaf([(0, -.108, .195), (s * .060, -.100, .176), (s * .098, -.058, .125), (s * .108, -.02, .10)], [.012, .011, .011, .010], .8, (s * .5, -1, .5), 0, 'metal', .5)
# ------------------------------------------------------------------ the veil
VT = 2.39; A0 = .76; NV = 20
VY = [(2.39, -.31), (2.33, -.20), (2.16, -.09), (2.02, .03), (1.86, .25), (1.62, .42), (1.25, .455), (.75, .50), (.30, .51)]
VR = [(2.39, .0), (2.36, .12), (2.22, .212), (2.02, .245), (1.86, .262), (1.62, .265), (1.25, .235), (.75, .36), (.40, .45), (.30, .46)]
def veil(u, v):
    a = mix(A0, 2 * pi - A0, u); b = abs(u * 2 - 1); i = int(round(u * NV)); j = 1 if i % 2 else -1; hem = mix(.44, 1.50, b ** .95) + (-.075 if j > 0 else .055); z = mix(VT, hem, v ** 1.12)
    w = sm(.20, .75, (1 - C(a)) / 2); y = mix(-.31 + .15 * sm(2.39, 2.10, z) + .24 * sm(2.24, 1.60, z), tab(VY, z), w); r = tab(VR, z); side = abs(S(a)); r = mix(mix(.0, .275, sm(VT + .09, 2.06, z)) if z > 2.04 else mix(.275, .285, sm(2.04, 1.6, z)), r, w); r += j * .022 * sm(.12, .7, v)
    return V((S(a) * r * (1.0 + .06 * w), y - C(a) * r, z))
VL = keep(sheet(veil, NV, 8, .013, 'field', 'ink', 1.6, 28, ref=(0, .1, 1.5)), 9)
hemline([veil(0, v) for v in [k / 7 for k in range(7)]] + [veil(i / NV, 1) for i in range(NV + 1)] + [veil(1, v) for v in [k / 7 for k in range(6, -1, -1)]], (0, .1), .014, closed=False)
for i in range(2, NV, 2): lay([VL], [veil(i / NV, v) for v in (.42, .7, .985)], .011, n=6)
detail(lay([VL], [veil(i / NV, .915) for i in range(1, NV)], .007, 'metal', .012, 37))
for v, I in ((.40, (4, 7, 10, 13, 16)), (.68, (4, 7, 13, 16))):       # tears sewn on it in gold
    for i in I: q = [lay_pt([VL], veil(i / NV, v + d), .006) for d in (-.055, .0, .035, .060)]; n = (q[3] - q[0]).cross(veil(i / NV + .05, v) - veil(i / NV - .05, v)); n = n if n.dot(q[1] - V((0, .25, q[1].z))) > 0 else -n; leaf(q, [0, .020, .030, .012], .3, n, 0, 'metal', .4)
# ------------------------------------------------------------------ the comb: a gilded fan behind her head, like a halo
CB = frame((0, -.06, 2.13), V((0, .50, .87)), (0, -.87, .50)); cp = lambda a, r, y=0.: CB @ V((S(a) * r, y, C(a) * r)); CN = CB.to_3x3() @ V((0, -1, 0)); NC = 12; AC = 1.72
T(loft([[cp(mix(-AC, AC, i / NC), r, y) for r, y in ((.06, .012), (.06, -.012), (.285, -.012), (.285, .012))] for i in range(NC + 1)], (True, True), 0), 'clothD', 1.1)
T(loft([[cp(mix(-AC, AC, i / NC), .295 + dr, y) for dr, y in ((-.026, 0), (0, -.030), (.022, 0), (0, .030))] for i in range(NC + 1)], (True, True), 0), 'metal', .7)
for i in range(7):       # pierced arches, black with a light behind them
    a = (i - 3) * .47
    for y, n in ((-.016, CN), (.016, -CN)):
        q = lambda t, r: cp(a + t, r, y); keep(raw([q(-.14, .115), q(.14, .115), q(.165, .20), q(0, .262), q(-.165, .20)], [(0, 1, 2, 3, 4)], 'metal', 0., 0., n)); q = lambda t, r: cp(a + t, r, y * 1.4); keep(raw([q(-.07, .135), q(.07, .135), q(.09, .19), q(0, .235), q(-.09, .19)], [(0, 1, 2, 3, 4)], 'glow', 0., [.8, .8, .5, 0, .5], n))
for i in range(9):
    a = (i - 4) * .40; L = (.24, .11, .18, .10, .14)[abs(i - 4)]; U.use('whole' if i in (2, 5, 8) else 'base'); keep(leaf([cp(a, .29), cp(a, .29 + L * .42), cp(a, .29 + L)], [.030, .036 if i % 2 == 0 else .026, 0], .55, CN, 0, 'metal', .8), 2.5)
U.use('base')
# ------------------------------------------------------------------ the arm that holds the lantern, long as a gallows
LX, LY = -.07, -.65; SHR = V((-.18, .15, 1.80)); ELR = V((-.35, -.16, 1.72)); WRR = V((-.15, -.52, 1.86))
sleeve(SHR + V((.04, .04, 0)), ELR + (WRR - ELR) * .30, .10, .165, 'clothD', 'ink', 'metal', 5, .13, 5, 1.3)
limb(ELR, WRR, [(0, .046), (.12, .040), (.55, .030), (.9, .040), (1, .034)], 'bone', 7, 1., .3, UP, 0)
n0 = len(F.new); hand(frame(WRR, (.10, -.17, -.02), (-.1, 0, 1)), -1, 1.62, ln=.165, w=.0165, curl=1.25, spread=.30); keep(F.new[n0:], 2)
# the other lies on her heart
SHL = V((.15, .12, 1.78)); ELL = V((.19, -.05, 1.49)); WRL = V((.055, -.10, 1.60))
sleeve(SHL - V((.03, -.02, 0)), ELL + V((0, -.02, -.02)), .08, .092, 'clothD', 'ink', 'metal', 4, .12, 6, 1.2); limb(ELL + V((-.01, 0, .02)), WRL, [(0, .038), (.5, .026), (1, .034)], 'bone', 6, .9, .3, (0, -1, .3), 0)
hand(frame(WRL, (-.20, .0, .10), (0, -1, .1)), 1, 1.15, ln=.17, w=.015, curl=.5, spread=.36)
# ------------------------------------------------------------------ the great lantern
Z0, Z1 = .74, 1.23; hx = lambda r, z, n=6, p=.768: [V((LX + S(2 * pi * i / n + p) * r, LY - C(2 * pi * i / n + p) * r, z)) for i in range(n)]
keep(T(loft([hx(r, z) for r, z in ((.002, .50), (.030, .575), (.022, .60), (.10, .635), (.215, .70), (.285, .725), (.285, .765), (.225, .765), (.18, .735))], smooth=0), 'metal', 1.3, back=('ink', lambda p: len(p.vertices) == 6)), 1.6)
for i in range(6):
    a = 2 * pi * i / 6 + .768; d = V((S(a), -C(a), 0)); c = V((LX, LY, 0)); keep(leaf([c + d * .265 + UP * .75, c + d * .325 + UP * .93, c + d * .285 + UP * 1.12, c + d * .165 + UP * 1.245], [.020, .024, .022, .018], .9, d, 6, 'metal', .9), 1.2)
    keep(leaf([c + d * .275 + UP * .745, c + d * .335 + UP * .72, c + d * .355 + UP * .80], [.026, .022, 0], .6, d.cross(UP), 0, 'metal', .7), 1.2)
keep(T(loft([hx(r, z) for r, z in ((.13, 1.20), (.205, 1.215), (.215, 1.25), (.15, 1.285), (.085, 1.36), (.040, 1.44), (.030, 1.45), (.045, 1.475), (.0, 1.51))], smooth=0), 'clothD', 1.2), 1.8)
for i in range(6):
    a = 2 * pi * i / 6 + .768; d = V((S(a), -C(a), 0)); c = V((LX, LY, 0)); leaf([c + d * r + UP * z for r, z in ((.215, 1.25), (.152, 1.288), (.087, 1.363), (.042, 1.445))], [.012, .012, .011, .010], .8, d + UP * .8, 0, 'metal', .4)
    keep(leaf([V((LX, LY, 1.235)) + d * .185, V((LX, LY, 1.27)) + d * .26, V((LX, LY, 1.35)) + d * .275], [.026, .024, 0], .6, d, 0, 'metal', .6), 1.2)
keep(T(loft([hx(r, z) for r, z in ((.19, 1.205), (.222, 1.215), (.226, 1.245), (.20, 1.258))], (False, False), 0), 'metal', .8), 2); T(ball(.045, (LX, LY, 1.475), 1, 6, 4, 0), 'metal', .5)
raw(hx(.232, .772), [tuple(range(6))], 'ink', 0., 0., UP); raw(hx(.195, .780), [tuple(range(6))], 'glow', 0., 1., UP); T(ball(.075, (LX, LY, .79), (1, 1, .9), 8, 5), 'glow', .5)
n0 = len(F.new); chainlink((LX, LY, 1.50), (LX, LY - .005, 1.87), 4, .034, 'metal'); keep(F.new[n0:], 1)
# ------------------------------------------------------------------ the front tile: a round step, a stone with the sign, candles, small souls
keep(T(loft([[V((LX + S(2 * pi * i / 8 + pi / 8) * r, LY + .02 - C(2 * pi * i / 8 + pi / 8) * r * .92, z)) for i in range(8)] for r, z in ((.36, 0), (.35, .05), (.30, .06), (.285, .11), (.25, .115))], (False, True), 0), 'stone', 1.1), 2)
box((0, -.055, 0), (.40, .22, .055), 'stone', .9); box((0, -.005, .05), (.32, .13, .05), 'stone', .8)
def candle(x, y, z, h, r=.026):
    big = keep if h > .15 else lambda o, k: detail(o)
    big(T(loft([ring(V((x, y, z + t * h)), r * k, None, 6) for t, k in ((0, 1.35), (.12, 1.05), (.9, .92), (1, .75))], (False, True), 0), 'mark', .7), 1); p = V((x, y, z + h)); big(leaf([p, p + UP * .035, p + UP * .095 + V((.012, .008, 0))], [.008, .020, 0], .9, (.3, -1, 0), 0, 'glow', .3), 3); return p
CD = [candle(*q) for q in ((-.40, -.86, 0, .20), (-.32, -.90, 0, .12), (-.42, -.77, 0, .11), (.40, -.30, 0, .22), (.31, -.27, 0, .13), (-.41, -.10, 0, .16), (.41, -.23, 0, .10), (-.34, -.19, 0, .09))]
def soul(c, r, f, k=1):
    """A little soul, loose in the air: a drop of light with two dark eyes, its point and its tail blown the same way."""
    c = V(c); f = V(f).normalized(); X = f.cross(UP).normalized() * k
    keep(T(tube([c - UP * r * 3.0 - X * r * 1.5, c - UP * r * 1.9 - X * r * .4, c - UP * r * .7, c + UP * r * .5, c + UP * r * 1.7 + X * r * .1, c + UP * r * 3.3 + X * r * 1.2], [0, r * .42, r * 1.02, r * 1.05, r * .55, 0], 7, 9, smooth=40), 'glow', .7), 1.1)
    M = frame(c, UP, f)
    for s in (-1, 1): keep(raw([M @ V((s * r * x, -r * y, r * z)) for x, y, z in ((.44, 1.02, .58), (.24, 1.14, .16), (.44, 1.10, -.30), (.68, 1.0, .14))], [(0, 1, 2, 3)], 'ink', 0., 0., f))
soul((.37, -.56, .52), .066, (.35, -1, .5)); soul((-.40, -.34, .56), .056, (-.2, -1, .5), -1); soul((.42, -.15, .80), .044, (.4, -1, .5), -1)
grave(frame((.40, -.56, 0), (.10, .06, 1), (.35, -1, 0)), .075, .25, .035, 0); grave(frame((-.395, -.38, 0), (-.05, .05, 1), (-.35, -1, 0)), .070, .26, .035, 1); grave(frame((-.42, -.58, 0), (-.12, -.05, 1), (-.5, -1, 0)), .055, .17, .03, 0)
keep(T(loft([[V((LX + S(2 * pi * (i + .5) / 8) * r, LY + .02 - C(2 * pi * (i + .5) / 8) * r * .92, z)) for i in range(8)] for r, z in ((.345, .028), (.362, .044), (.355, .062), (.325, .068))], (False, False), 0), 'metal', .6), 2)
for a, r0, r1 in ((1.2, .17, .27), (2.1, .15, .26), (4.6, .16, .27), (-.95, .17, .27)): q = lambda r, a=a: V((LX + S(a) * r, LY + .02 - C(a) * r * .92, .121)); rib([(q(r0), UP), (q((r0 + r1) / 2) + V((.01, 0, 0)), UP), (q(r1 - .03), UP)], .008, 'joint', .4)
SG = frame((LX, -.945, .035), V((0, .62, .78)), (0, -.78, .62)); SIGN = shield(SG @ place((0, 0, .27), (.44, .40, .30)), 2)
for a in ((.30, -.70, .07, .05, .04, 0), (-.46, .30, .03, .12, .05, 0), (.46, .62, .03, .13, .05, 0), (-.10, .965, .16, .03, .05, 0)): drift(*a, seed=int(abs(a[0] * 77)))
U.use('worn')
for i in (2, 5, 8): a = (i - 4) * .40; leaf([cp(a, .29), cp(a - .03, .345), cp(a + .05, .365)], [.030, .026, .004], .55, CN, 0, 'metal', .6)       # points lost from the comb, a crack in the marble and in the step
lay([FC], [HM @ V(p) for p in ((.030, -.125, .13), (.052, -.122, .085), (.030, -.124, .05), (.075, -.105, -.03), (.060, -.105, -.07))], .010, off=.012, n=9)
ST = lambda a, r: (V((LX + S(a) * r, LY + .02 - C(a) * r * .92, .122)), UP); rib([ST(1.0, .27), ST(1.25, .20), ST(1.0, .13), ST(1.9, .08), ST(2.6, .16), ST(2.4, .26)], .012, 'ink')
hole(lambda t, v: (veil(t, v), (veil(t, v) - V((0, .3, veil(t, v).z - .1))).normalized()), .62, .62, .05, .06, False); arrow(gown(1.9, .6), (1, .2, .4), (0, 0, .2)); arrow(veil(.30, .6), (.9, .5, .4), (0, 0, .2))
U.use('base')
BKS = {'M': frame(veil(.5, .72) + V((0, .03, 0)), veil(.5, .6) - veil(.5, .85), (0, 1, .25)) @ Matrix.Diagonal((.60, .60, .60, 1)), 'on': [VL]}
U.kit(sign=[SIGN, BKS], beacons={'at': (LX, LY, .80), 'k': .60}, embers=[{'at': CD[0] + UP * .0, 'k': .6}, {'at': CD[3], 'k': .6}], spires={'at': (0, -.02, 2.12), 'r': .36, 'k': .58}, crowns=[{'at': (0, .46, 1.14), 'r': .20, 'k': .62}],
      ridges=[{'pts': [veil(.5, v) for v in (.20, .36, .52)], 'k': .45}], horns=[{'at': DM @ V((s * .19, -.03, .30)), 's': s, 'k': .6} for s in (-1, 1)], arcs=[((LX, LY, 1.3), (0, -.1, 2.4)), ((0, .4, 1.8), (.4, .9, .3))], no_feet=[(.38, -.88)])
small(.16); standard(U)
U.finish(light=2300)
