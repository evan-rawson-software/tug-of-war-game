"""Hoardguard Hall, Ink Legend: a strongbox as big as a house. A squat vault of thick sandstone lies under one great barrel of lapping scales, the Hoardguard's own shell drawn huge; its gate is the largest coin ever struck, as high as the wall,
rolled half aside on a gold rail, gold gleaming in the dark behind it. A tower with a hat of scales stands at the end, and from its arm hangs a merchant's balance over the counting yard: gold in one pan, the element in the other."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_dragonkin_ink import *
from ink_build import *
from race_automata_ink import rail
U = InkBuilding('dr_earth', ground='own'); U.use('base')
for o in F.new: keep(o, 9)
U.palette(leaf=('#7e9158', '#4d5d3a', '#232c22'), stone=('#dfc397', '#a48562', '#4d3b38'), own=('#b39a80', '#7a6258', '#33272c'), ownD=('#6d5f58', '#443a3b', '#1b161c'), dirt=('#dc9c2c', '#a3661c', '#4a2a18'), bone=('#eadcbe', '#b09a7c', '#55413f'), cloth=('#7d3d4c', '#512637', '#24111b'), hide=('#8b7f86', '#5a4f5c', '#2a222d'))      # hide: slate, between the gold and the golden roofs of the faction
GX = -1.13                                           # the middle of the gate
U.door = V((GX - .03, -.80, .07)); U.guard = .86; U.door_r = .10
rg = random.Random(7)

# ------------------------------------------------------------------ the vault's plan: a long rounded box, measured along its outline (s = 0 the middle of the front, growing to the right)
VC = V((-.62, .150, 0)); RX, RY, PP = 1.315, .795, 3.6; WALL = .90
def _se(a): s, c = S(a), C(a); k = (abs(s) ** PP + abs(c) ** PP) ** (-1 / PP); return V((s * k * RX, -c * k * RY, 0))
_P = [_se(2 * pi * i / 480) for i in range(481)]; _L = [0.]
for a_, b_ in zip(_P, _P[1:]): _L.append(_L[-1] + (b_ - a_).length)
import bisect
def Q(s):
    l = (s % 1.) * _L[-1]; i = min(479, max(0, bisect.bisect_right(_L, l) - 1)); return _P[i].lerp(_P[i + 1], (l - _L[i]) / (_L[i + 1] - _L[i]))
def Qn(s): t = Q(s + .004) - Q(s - .004); return V((t.y, -t.x, 0)).normalized()
def s_at(x, front=True): return min((i / 960 for i in range(960)), key=lambda s: abs(VC.x + Q(s).x - x) + (9 if (Q(s).y < 0) != front else 0))
BAT = ((0, 1.035), (.10, 1.030), (.12, 1.0), (.50, .975), (WALL, .965))
def wk(z):
    for (a, k), (b, l) in zip(BAT, BAT[1:]):
        if z <= b: return mix(k, l, (z - a) / (b - a))
    return BAT[-1][1]
def W(s, z, o=0.): n = Qn(s); return VC + Q(s) * wk(z) + n * o + UP * z
NW = 28
wall = keep(T(loft([[W(i / NW, z) for i in range(NW)] for z, _ in BAT], (True, True), 14), 'stone', 1.6), 2)
T(loft([[W(i / NW, WALL + z, o) for i in range(NW)] for z, o in ((-.11, -.02), (-.075, .050), (.0, .060), (.03, .0))], (True, True), 20), 'stone', 1.1)
keep(T(loft([[W(i / NW, WALL + z, o) for i in range(NW)] for z, o in ((-.165, -.02), (-.160, .030), (-.110, .030), (-.105, -.02))], (True, True), 20), 'metal', .8), 1.5)

# ------------------------------------------------------------------ the shell. s: round it, t: 0 on the ridge, 1 at the eave
HX = lambda x: .74 + .15 * math.exp(-((x + .55) / .62) ** 2) - .08 * sm(.3, 1.2, x)          # it humps over the gate and sinks toward the tower
def dm(s, t, o=0.):
    q = Q(s) * 1.075; sp = V((clamp(q.x, -.68, .74), 0, 0)); a = t * pi / 2; k = max(S(a), 0) ** .86; p = sp + (q - sp) * k
    return VC + p + UP * (WALL + .03 + HX(p.x) * C(a)) + (dn(s, t) * o if o else V((0, 0, 0)))
def dn(s, t):
    a = dm(s + .006, max(t, .03)) - dm(s - .006, max(t, .03)); b = dm(s, max(t, .03) + .03) - dm(s, max(t, .03) - .03); n = b.cross(a).normalized() if a.length > 1e-6 else UP; q = Qn(s) + UP * .5; return n if n.dot(q) > 0 else -n
keep(T(loft([[dm(i / 20, t, -.07) for i in range(20)] for t in (.10, .40, .70, 1.0)], (True, True), 50), 'ink', 1.), 1.5)
SG = s_at(GX)
def great_scale(s0, w, t0, t1, pal, lift, base, hem=False, ridge=.075, nu=4, nv=3, ink=1.4):
    def fn(u, v):
        b = u * 2 - 1; pt = 1 - .30 * abs(b) ** 1.6; t = t0 + (t1 - t0) * v * pt; q = .80 + .28 * S(clamp(v * 1.25) * pi * .62); return dm(s0 + b * w * q, t, base + lift * v * pt + ridge * (1 - abs(b)) * (.3 + .7 * v) - .05 * b * b)
    c = dm(s0, .5, -.5); o = keep(sheet(fn, nu, nv, .030, pal, pal, ink, 24, ref=c), 1.6)
    if hem: E = [fn(i / 6, 1.) for i in range(7)]; keep(rail([p + (p - c).normalized() * .010 for p in E], [p - c for p in E], .027, .030, 'metal', .8), 1.5)
    for x, v0, v1 in ((.5, .42, .84), (.30, .52, .72), (.70, .56, .74)): rib([(fn(x, mix(v0, v1, i / 2)) + dn(s0, mix(t0, t1, .6)) * .012, dn(s0, mix(t0, t1, .6))) for i in range(3)], .0085 if x == .5 else .006, 'ink')
    return fn
SCALES = []
for n, t0, t1, ph, lift, base, hem in ((13, .58, 1.15, .5, .17, -.02, True), (11, .28, .84, .0, .19, .0, False), (9, .0, .54, .5, .15, .04, False)):
    for i in range(n):
        s = (i + ph) / n
        if hem and abs(((s - SG + .5) % 1) - .5) < .055: continue
        SCALES.append(great_scale(s, .5 / n * 1.10, t0, t1, {13: 'field', 11: 'hide', 9: 'leaf'}[n], lift, base, hem))
# its crown: gold scales that lap toward the tower, each with its point up
RID = [(-1.42, .30), (-1.12, .33), (-.80, .34), (-.46, .33), (-.12, .31), (.20, .28)]
def top(x): return V((x, VC.y, WALL + .03 + HX(x - VC.x)))
for i, (x, w) in enumerate(RID):
    def gs(u, v, x=x, w=w, i=i):
        b = u * 2 - 1; pt = 1 - .42 * abs(b) ** 1.5; q = .74 + .34 * S(clamp(v * 1.25) * pi * .62); X = x - .06 + .50 * v * pt; y = b * w * q; e = 1 - max(0, (-1.12 - X)) * .9
        return V((X, VC.y + y, top(max(X, -1.30)).z * 1. - max(0, -1.30 - X) * 1.1 + .075 + .150 * v * pt + .07 * (1 - abs(b)) - .62 * y * y / .8 - .02 * b * b))
    keep(sheet(gs, 4, 3, .034, 'metal', 'metal', 1.5, 24, ref=(x + .2, VC.y, .9)), 3.)

# two straps hold the lid down, as on any strongbox: they end in claws dug into the wall
def strap_(x, w=.062):
    for front in (True, False):
        s = s_at(x, front); n = Qn(s); T_ = V((1, 0, 0)); P = [dm(s, t, o) for t, o in ((.0, .22), (.22, .235), (.42, .235), (.62, .235), (.80, .235), (.96, .235), (1.08, .215))]; N = [dn(s, max(t, .1)) for t in (.05, .22, .42, .62, .80, .96, 1.05)]
        if front and x < 0: P, N = P[:4], N[:4]          # above the coin it stops short
        keep(T(loft([[p - T_ * w + m * -.05, p - T_ * w * .9 + m * .012, p + m * .034, p + T_ * w * .9 + m * .012, p + T_ * w + m * -.05] for p, m in zip(P, N)], (True, True), 18), 'ownD', 1.1), 3)
        if front and x < 0: keep(leaf([P[-1] - N[-1] * .01, dm(s, .72, .27), dm(s, .84, .25)], [.075, .070, 0], .7, N[-1], 0, 'metal', 1.), 3); [T(ball(.030, P[i] + N[i] * .035, 1, 6, 3, 0), 'metal', .6) for i in (1, 3)]; continue
        e = P[-1]; q = W(s, WALL - .30, .05); keep(D.sweep([e + UP * .05 - n * .02, e.lerp(q, .35) + n * .06 - UP * .02, e.lerp(q, .75) + n * .07, q + n * .0 - UP * .06], [.075, .070, .052, 0], 'ownD', n, .4, 7, 1.0, 28, 7), 3)
        for i in (1, 3, 5): T(ball(.030, P[i] + N[i] * .035, 1, 6, 3, 0), 'metal', .6)
for x in (-.40, .22): strap_(x)

# ------------------------------------------------------------------ the gate: a ring of stone under a brow of scales, the dark, the gold in it
GZ, GR = .53, .49; GY = W(SG, .5).y; ga = lambda a, r, y=0.: V((GX + S(a) * r, y, max(GZ + C(a) * r, .0)))
AR = [-2.45 + 4.9 * i / 16 for i in range(17)]
keep(T(loft([[ga(a, r, y) for a in AR] for r, y in ((GR + .16, -.10), (GR + .175, GY - .10), (GR + .13, GY - .16), (GR + .02, GY - .16), (GR - .01, GY - .13), (GR - .01, GY + .02))], (False, False), 24), 'stone', 1.5), 2)
keep(rail([ga(a, GR + .010, GY - .155) for a in AR], [(S(a) * -.2, -1, C(a) * -.2) for a in AR], .030, .028, 'metal', .8), 2)
raw([ga(2 * pi * i / 20, GR, GY - .030) for i in range(20)], [tuple(range(20))], 'ink', 0., None, (0, -1, 0))
IM = Matrix.Translation((GX, GY - .036, 0))
for x, z, r in ((-.33, .12, .075), (-.20, .10, .080), (-.40, .24, .060), (-.26, .23, .070), (-.12, .20, .06), (.18, .13, .08), (.33, .15, .075), (.25, .27, .065), (.38, .30, .055), (-.37, .36, .05), (.02, .12, .08), (.10, .24, .06)):
    q = [(x + S(2 * pi * i / 8) * r, z + C(2 * pi * i / 8) * r) for i in range(8)]; dec(IM, q, 'metal', .0 + .002 * (x > 0) + .004 * z); dec(IM, [(x - r * .26, z), (x, z - r * .26), (x + r * .26, z), (x, z + r * .26)], 'ink', .006 + .004 * z)
for x, z, r in ((-.30, .62, .030), (.27, .56, .026), (.08, .74, .022), (-.12, .80, .018)): dec(IM, [(x - r * .3, z), (x, z - r), (x + r * .3, z), (x, z + r)], 'glow', .004); dec(IM, [(x - r, z), (x, z - r * .3), (x + r, z), (x, z + r * .3)], 'glow', .005)
for i, (a, w, dp) in enumerate(((-.78, .40, .30), (.78, .40, .30), (0, .42, .37))):          # the brow: three scales of the shell that grew out over it
    def bf(u, v, a=a, w=w, dp=dp, i=i):
        b = u * 2 - 1; pt = 1 - .34 * abs(b) ** 1.5; q = .84 + .22 * S(clamp(v * 1.2) * pi * .6); an = a + b * w * q; r = GR + .20 + .05 * (1 - abs(b)) + (.045 if i == 2 else 0) + .07 * v * pt; return ga(an, r, mix(-.45, GY - .22 - dp * .30, v * pt)) + UP * (.18 * (1 - v))
    keep(sheet(bf, 4, 3, .030, 'field', 'ink', 1.4, 24, ref=(GX, -.3, GZ)), 2.2); E = [bf(k / 6, 1.) for k in range(7)]; keep(rail([p + V((0, -.010, .006)) for p in E], [p - V((GX, 0, GZ)) + V((0, -.4, 0)) for p in E], .028, .030, 'metal', .8), 1.6)
for s in (-1, 1):          # his horns, worn down to stubs, one capped in gold
    q = [V((GX + s * .44, GY - .02, .96)), V((GX + s * .62, GY - .16, 1.10)), V((GX + s * .72, GY - .24, 1.32)), V((GX + s * .66, GY - .25, 1.54))]; keep(D.sweep(q, [.135, .125, .100, .055], 'bone', (s * .3, -1, .2), .25, 8, 1.3, 28), 2)
    D.sweep([q[1].lerp(q[2], t) for t in (.10, .16, .52, .58)], [.105, .142, .130, .09], 'metal', (s * .3, -1, .2), .2, 8, .8, 25)

# ------------------------------------------------------------------ the coin that is its door, on its rail
CX, CR = -.33, .505; CY = GY - .245
box((-.62, CY, 0), (2.50, .19, .055), 'stone', 1.0); keep(box((-.62, CY, .05), (2.46, .075, .022), 'metal', .7), 3)
for x in (-1.88, .64): keep(box((x, CY, 0), (.10, .20, .17), 'stone', 1.0, top=(.8, .8)), 2)
CM = place((CX, CY, .075 + CR), 1., (-.03, .30, 0)); cr = lambda r, y, n=22: [V((S(2 * pi * i / n) * r, y, C(2 * pi * i / n) * r)) for i in range(n)]
on(CM, keep(T(loft([cr(CR * .5, .060), cr(CR * .94, .060), cr(CR, .040), cr(CR, -.040), cr(CR * .955, -.075), cr(CR * .83, -.075), cr(CR * .79, -.030), cr(CR * .5, -.030)], (True, True), 24), 'metal', 1.6), 4))
on(CM, raw(cr(CR * .795, -.033) + cr(CR * .745, -.033), [(i, (i + 1) % 22, 22 + (i + 1) % 22, 22 + i) for i in range(22)], 'ink', 0., None, (0, -1, 0)))
sq = lambda r, y: [V((x * r, y, z * r)) for x, z in ((-1, 0), (0, 1), (1, 0), (0, -1))]
on(CM, keep(T(loft([sq(.235, -.028), sq(.225, -.082), sq(.160, -.082), sq(.150, -.028)], (False, False), 0), 'metal', 1.1), 4)); on(CM, raw(sq(.155, -.036), [(0, 1, 2, 3)], 'ink', 0., None, (0, -1, 0)))
on(CM, raw(cr(CR * .740, -.0335, 11) + cr(CR * .47, -.0335, 11), [(i, (i + 1) % 11, 11 + (i + 1) % 11, 11 + i) for i in range(11)], 'ownD', 0., None, (0, -1, 0)))      # its face is dark with age
for i in range(4):          # a claw's three strokes in each quarter
    a = pi / 4 + i * pi / 2; X_, Z_ = V((C(a), -S(a))), V((S(a), C(a)))
    for k, r0, r1, w in ((-1, .235, .345, .015), (0, .215, .370, .021), (1, .235, .345, .015)): on(CM, dec(Matrix.Identity(4), [tuple(X_ * x + Z_ * z) for x, z in ((k * .062, r0), (k * .072 + w, (r0 + r1) / 2), (k * .095, r1), (k * .072 - w, (r0 + r1) / 2))], 'metal', .0365))
for i in range(12): a = 2 * pi * i / 12; d = V((S(a), 0, C(a))); on(CM, dec(Matrix.Identity(4), [(d.x * k + d.z * q, d.z * k - d.x * q) for k, q in ((.440, 0), (.452, .010), (.464, 0), (.452, -.010))], 'ink', .0775))          # studs round its rim
on(CM, raw([V((p.x, .064, p.z)) for p in sq(.16, 0)], [(0, 1, 2, 3)], 'ink', 0., None, (0, 1, 0)))
on(CM, keep(T(ball(.034, (0, -.020, 0), (1, .5, 1), 6, 4, 0), 'glow', .4), 9))

# ------------------------------------------------------------------ its walls: piers, barred lights, coins set between
def pier(s, w=.085, h=WALL - .15):
    n = Qn(s); t = V((-n.y, n.x, 0)); q = VC + Q(s); rs = []
    for z, o, k in ((0, .115, 1.15), (.12, .100, 1.12), (.14, .070, .95), (h * .7, .035, .85), (h, .030, .80)): b = q * 1 + n * (o - .035 * z) + UP * z; c = q - n * .10 + UP * z; rs.append([c - t * w * k, b - t * w * k * .8, b + n * .018, b + t * w * k * .8, c + t * w * k])
    return T(loft(rs, (True, True), 0), 'stone', 1.1)
MW = lambda s, z: frame(W(s, z), UP, Qn(s))
def light(s, z=.30, w=.050, h=.24):
    M = MW(s, z); window(M, w, h, True, 'stone')
S0 = [s_at(x) for x in (.08, .52)]; SB = [s_at(x, False) for x in (.42, -.10, -.62, -1.14, -1.66)]; SL = .75; SR = .25
for s in (S0[0] - .01, S0[1] + .018, *[(a + b) / 2 for a, b in zip(SB, SB[1:])], SB[0] - .062, SB[-1] + .058, SL - .058, SL + .052): pier(s)
light((S0[0] + S0[1]) / 2 + .004, .30, .060, .26)
for i, s in enumerate(SB):
    if i % 2 == 0: light(s)
    else: coin(W(s, .42, .012), Qn(s), .135, ink=.9)
light(SL + .0, .30, .055)
for s, rows in ((S0[0] + .045, 0), (SB[1], 1), (SB[3], 2), (SL + .09, 3), (SL - .09, 4)): wallstones(MW(s, 0), [(-.12, .10, .24), (-.06, .13, .62)] if rows % 2 else [(-.10, .12, .20)], rows + 3)

# ------------------------------------------------------------------ the tower, its crown, its hat
KX, KY = .98, .60
tw = Tw([(0, .375, KX, KY), (.12, .335, KX, KY), (.90, .275, KX - .01, KY + .01), (1.86, .265, KX, KY)]); keep(tw.skin('stone', 1.6), 9)
gl = Tw([(1.72, .270, KX, KY), (1.86, .350, KX, KY), (2.00, .350, KX, KY)]); gl.skin('stone', 1.2)
keep(T(loft([[V((KX + r * C(gl.ph + 2 * pi * i / 6), KY + r * S(gl.ph + 2 * pi * i / 6), z)) for r, z in ((.325, 1.815), (.380, 1.835), (.380, 1.885), (.325, 1.90))] for i in range(6)], closed=True, smooth=0), 'metal', .9), 2)
for i, rows in ((0, [(.26, .1, .6), (1.36, .3, .9)]), (5, [(1.22, .1, .7), (1.45, .4, .95)]), (1, [(.44, .1, .7), (1.05, .3, .9)]), (4, [(1.30, .1, .6)]), (3, [(.40, .2, .8), (1.10, .1, .6)]), (2, [(.55, .2, .8), (1.25, .3, .9)])): stones(tw, i, rows, i)
for i, z in ((1, 1.02), (2, .62), (3, 1.12), (4, 1.44), (5, 1.42)): window(tw.M(i, .5, z), .045, .22, True, 'stone')
HAT = prof(.45, .98, 1.35); tip, SK = scale_roof((KX, KY, 0), 2.02, HAT, 5, 8, 'field', (.06, .05), ink=1.4); [keep(o, 9) for o in SK]
he = [V((KX + S(a) * (.45 * 1.24 + .014 * (i % 2)), KY - C(a) * (.45 * 1.24 + .014 * (i % 2)), 2.02 + .98 / 5 * (.06 - .55 * (i % 2)))) for i in range(16) for a in (2 * pi * i / 16,)]; keep(rail(he, [p - V((KX, KY, 2.0)) for p in he], .024, .030, 'metal', .8, closed=True, smooth=0), 2)
c1 = V((KX, KY, 0)) + V((.06, .05, 0)); T(loft([ring((tip.x - .012, tip.y - .010, z), r, r, 8) for z, r in ((tip.z - .20, .085), (tip.z - .185, .108), (tip.z - .13, .095), (tip.z - .12, .06))], (True, True), 20), 'metal', .7); keep(finial(tip - UP * .05, .30, .032, 2) or F.new[-3], 2)
hang(tw, 0, .42, 1.62, .130, .86, .06, .03, (4, 6)); ban = [o for o in F.new[-2:] if o.get('freev')][0]
door_ = tw.M(1, .5, .0)

# ------------------------------------------------------------------ the balance: gold against the element
PV = V((1.56, .40, 1.94)); A0 = V((KX + .20, KY - .10, 1.56))
keep(D.sweep([A0, A0 + V((.16, -.05, .10)), PV + V((-.13, .05, -.03)), PV + V((.0, .0, .03)), PV + V((.09, -.03, .13)), PV + V((.06, -.02, .23))], [.070, .062, .050, .046, .036, 0], 'metal', (-.2, -.3, 1), .3, 8, 1.2, 28, 9), 3)
bd = V((.80, .60, 0)); HB = .365; TL = .115; Bz = PV.z - .16
D.sweep([PV + UP * .0, PV - UP * .15], [.018, .018], 'metal', (0, -1, 0), .1, 5, .6)
E0, E1 = PV - bd * HB + V((0, 0, -.16 - TL)), PV + bd * HB + V((0, 0, -.16 + TL)); mid = PV - UP * .15
keep(D.sweep([E0 + V((0, 0, .035)), E0.lerp(mid, .30), mid + UP * .02, E1.lerp(mid, .30), E1 + V((0, 0, .035))], [.018, .036, .056, .036, .018], 'metal', (bd.y, -bd.x, 0), .3, 7, 1.1, 30, 9), 3)
keep(leaf([mid - UP * .02, mid + UP * .10, mid + UP * .24], [.030, .024, 0], .7, (bd.y, -bd.x, 0), 0, 'metal', .7), 3)
PAN = []
for e, L, r in ((E0, .46, .205), (E1, .46, .195)):
    c = e - UP * L; PAN.append(c)
    keep(T(loft([ring(c + UP * z, q, q, 10) for z, q in ((-.085, .05), (-.055, r * .72), (.0, r), (.012, r * .96), (-.02, r * .62))], (True, True), 25), 'metal', 1.0, back=('ink', lambda p: p.index >= 1000)), 3)
    for i in range(3): a = 2 * pi * i / 3 + .5; keep(leaf([e + UP * .01, c + V((S(a), -C(a), 0)) * r * .97], [.010, .012], .9, (S(a), -C(a), .1), 0, 'metal', .5), 9)
    keep(T(ball(.030, e + UP * .015, 1, 6, 4, 0), 'metal', .6), 3)
def stack(x, y, z, r, n, h=.044, seed=0, tilt=None):
    """A pillar of old coins, no two quite above each other."""
    q = random.Random(seed); rs = []; c = V((x, y, z)); g = lambda c, k: [c + V((S(2 * pi * j / 8 + seed), C(2 * pi * j / 8 + seed), 0)) * k for j in range(8)]
    for i in range(n): c = c + V((q.uniform(-1, 1), q.uniform(-1, 1), 0)) * r * .13; k = r * q.uniform(.95, 1.03); rs += [g(c + UP * h * .06, k * .84), g(c + UP * h * .18, k), g(c + UP * h, k)] if i else [g(c, k), g(c + UP * h, k)]; c = c + UP * h
    keep(T(loft(rs, (False, True), 0), 'metal', .7), 1.2)
    dec(Matrix.Translation(c + UP * .002) @ Matrix.Rotation(-pi / 2, 4, 'X') @ Matrix.Rotation(seed, 4, 'Y'), [(-.28 * r, 0), (0, -.28 * r), (.28 * r, 0), (0, .28 * r)], 'ink', .003); return c
c = PAN[1]; stack(c.x - .055, c.y - .03, c.z - .02, .075, 3, .036, 1); stack(c.x + .070, c.y + .035, c.z - .02, .070, 4, .036, 2); stack(c.x - .02, c.y + .10, c.z - .02, .060, 2, .036, 3)

# ------------------------------------------------------------------ the counting yard
yw = [((1.17, .055), (1.945, .055)), ((1.945, .055), (1.945, .945)), ((1.945, .945), (1.20, .945))]
for (x0, y0), (x1, y1) in yw:
    d = V((x1 - x0, y1 - y0, 0)); L = d.length; yaw = math.atan2(d.y, d.x); m = V(((x0 + x1) / 2, (y0 + y1) / 2, 0)); box(m, (L, .105, .23), 'stone', 1.2, yaw, (1, .82)); box(m + UP * .225, (L + .04, .125, .05), 'stone', .9, yaw, (1, .8))
for x, y, h in ((1.935, .065, .40), (1.935, .935, .34), (1.20, .065, .36)): keep(box((x, y, 0), (.13, .13, h), 'stone', 1.0, top=(.84, .84)), 2); keep(T(ball(.055, (x, y, h + .035), 1, 6, 4, 0), 'metal', .7), 2)
coin((1.56, -.004, .145), (0, -1, 0), .085, ink=.7)
hp = [V((1.60 + S(2 * pi * i / 11) * .27 * rg.uniform(.9, 1.1), .56 - C(2 * pi * i / 11) * .27 * rg.uniform(.9, 1.1), 0)) for i in range(11)]; keep(T(loft([hp, [V((1.61, .57, 0)).lerp(p, .62) + UP * .13 for p in hp], [V((1.62, .58, .21))] * 11], (False, True), 0), 'dirt', 1.), 2)
for x, y, z, r, n, sd in ((1.80, .78, 0, .104, 7, 11), (1.56, .82, 0, .098, 5, 12), (1.82, .52, 0, .096, 4, 13), (1.38, .30, 0, .096, 3, 14), (1.80, .24, 0, .094, 3, 15), (1.62, .55, .15, .090, 3, 16)): stack(x, y, z, r, n, .062, sd)
# in front of the tower: a chest too small for what is in it, coins that rolled off
stack(.90, -.18, 0, .108, 4, .062, 21); stack(.66, -.84, 0, .085, 1, .062, 22)
q = coin((.80, .10, .185), (.35, -1, .30), .185, ink=1.)
for x, y, r in ((.88, -.42, .062), (.46, -.90, .055), (-1.72, -.92, .058)): on(place((x, y, .012), 1., (.06, .08, 0)), T(loft([ring((0, 0, z), r, r, 8) for z in (-.014, .014)], (True, True), 0), 'metal', .6)); dec(place((x, y, .028)) @ Matrix.Rotation(-pi / 2, 4, 'X'), [(-.26 * r, 0), (0, -.26 * r), (.26 * r, 0), (0, .26 * r)], 'ink', .004)
# a bowl on a pillar at the vault's corner
BP = V((.76, -.56, 0)); keep(box(BP, (.24, .24, .07), 'stone', 1.0, .3), 2); keep(T(loft([ring(BP + UP * z, q, q, 6) for z, q in ((.06, .095), (.12, .065), (.30, .060), (.36, .10))], (True, True), 0), 'stone', 1.1), 2); keep(bowl(BP + UP * .34, .185, .13, 'metal', 8, 1.1), 3)
for x, y, rx, ry, h, sd in ((-1.90, .90, .08, .05, .06, 5), (-.40, .985, .14, .03, .05, 6), (1.05, .20, .08, .05, .05, 8), (.55, -.62, .10, .05, .04, 3)): drift(x, y, rx, ry, h, 0, 7, sd)

# ------------------------------------------------------------------ worn
U.use('worn')
crack(tw, 0, [(.75, .10), (.70, .22), (.80, .34), (.72, .46)], .014); crack(tw, 5, [(.2, 1.02), (.3, 1.16), (.22, 1.30)], .014)
nw = D.near([wall]); D.crack([wall], [VC + V((.86, -.8, .12)), VC + V((.92, -.8, .30)), VC + V((.84, -.8, .46)), VC + V((.90, -.8, .66))], .018, 'ink', .008)
for s, t in ((.03, .55), (.93, .35), (.47, .6)): arrow(dm(s, t, .10), dn(s, t), (.1, 0, .4))
U.use('base')

U.kit(beacons=[{'at': PAN[0] + UP * .045, 'k': .68}, {'at': BP + UP * .46, 'k': .74}], embers=[{'at': (x, .935 if y else .065, h + .06), 'k': .8} for x, y, h in ((1.935, 0, .40), (1.935, 1, .34))], spires={'at': (KX, KY, 2.08), 'r': .34, 'k': .74}, crowns=[{'at': (GX + .02, .10, 1.72), 'r': .30, 'k': .85}],
      ridges=[{'pts': [top(x) + UP * .10 for x in (-.72, -.30, .12, .46)], 'k': .62}], horns=[{'at': (GX + s * .66, GY - .10, .86), 's': s, 'k': .75} for s in (-1, 1)],
      sign={'M': tw.M(0, .42, 1.26) @ Matrix.Diagonal((.40, .4, .40, 1)), 'on': [ban]}, arcs=[(tip, PV + UP * .2), (tip, top(-.6) + UP * .2)], no_feet=[(GX, -.95), (CX, -.95)])
for o in F.groups['base']:          # what a battle does not show
    d = [max(v.co[k] for v in o.data.vertices) - min(v.co[k] for v in o.data.vertices) for k in range(3)]; n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if max(d) < .13 or n < 7 and max(d) < .29 and o not in F.groups['base'][:12]: detail(o)
for g in ('base', 'blade_good', 'W_0'):
    for o in F.groups.get(g, []): warp(o, lambda v: U.home(v, .010 + .140 * sm(.43, .55, v.z)))
U.finish(light=1600)
