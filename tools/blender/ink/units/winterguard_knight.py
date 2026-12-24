"""Winterguard Knight, Ink Legend: the sample Evan picked (2026-12-23), standing in his skeleton's rest pose so that he can move. Tall and lean, a great helm,
a tower shield, one long S of plume, cloak and tabard. All three rarities are built (R_0..R_2): the sample showed them; in the game he is Gold."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
Z = 1.045          # everything is drawn a little shorter and stretched at the end
HIP, KNEE, ANK = {s: V((s * .105, 0, 1.03)) for s in (-1, 1)}, {s: V((s * .125, -.02, .57)) for s in (-1, 1)}, {s: V((s * .135, .02, .10)) for s in (-1, 1)}
SH, ELB, HND = {s: V((s * .265, 0, 1.55)) for s in (-1, 1)}, {s: V((s * .325, .015, 1.27)) for s in (-1, 1)}, {s: V((s * .345, -.05, 1.02)) for s in (-1, 1)}
FY = {-1: -.22, 1: .22}
z = lambda p: (p[0], p[1], p[2] * Z)
U = InkUnit('winterguard_knight', {'hips': z((0, 0, 1.05)), 'spine': z((0, 0, 1.13)), 'chest': z((0, 0, 1.30)), 'head': z((0, -.01, 1.62)), 'crest': z((0, 0, 2.0)),
    'arm_R': z(SH[-1]), 'fore_R': z(ELB[-1]), 'hand_R': z(HND[-1]), 'sword': z(HND[-1]), 'arm_L': z(SH[1]), 'fore_L': z(ELB[1]), 'hand_L': z(HND[1]), 'shield': z((.36, -.13, 1.0)), 'flare': z((.36, -.13, 1.5)),
    'thigh_R': z(HIP[-1]), 'shin_R': z(KNEE[-1]), 'foot_R': z(ANK[-1]), 'thigh_L': z(HIP[1]), 'shin_L': z(KNEE[1]), 'foot_L': z(ANK[1]),
    'cape': z((0, .115, 1.60)), 'cape2': z((0, .24, 1.14)), 'cape3': z((0, .32, .66)), 'tab': z((0, -.10, 1.10)), 'tabB': z((0, .11, 1.10))})
SM = frame(HND[-1], (0, 0, 1), (0, -1, 0))
HMAT = Matrix.Translation((0, -.02, 1.64)) @ Matrix.Diagonal((.90, .88, .86, 1)) @ Matrix.Translation((0, 0, -1.64))
def H(o): o.data.transform(HMAT); o.data.update(); return o
def onH(p): return HMAT @ V(p)

# ------------------------------------------------------------------ body
U.use('base', 'chest')
def tor(z, rx, yf, yb, keel=0., y=0.): return kr((0, y, z), rx, yf, yb, keel, 16, 0, 2.3)
torso = T(loft([tor(.98, .15, .10, .11), tor(1.07, .143, .10, .11), tor(1.15, .118, .09, .092), tor(1.24, .135, .105, .098, .012), tor(1.36, .188, .135, .115, .026), tor(1.47, .222, .145, .125, .03), tor(1.545, .185, .112, .115, .015), tor(1.60, .11, .085, .09), tor(1.66, .075, .065, .07)], smooth=50), 'field', 1.2)
U.soft(torso, lambda c: {'hips': 1 - sm(1.02, 1.12, c.z), 'spine': sm(1.02, 1.12, c.z) * (1 - sm(1.16, 1.32, c.z)), 'chest': sm(1.16, 1.32, c.z)})
T(loft([kr((.0, -.015, 1.60), .085, .075, .08), kr((.0, -.03, 1.72), .07, .07, .075)]), 'ink', .6)
st = star(.088, .026, 6, .42, 0, 1.425); st[13] = (0, 1.425 - .145); cut(st, -.002, 'mark', .45, .014, on_parts([torso]))
U.use('base', 'hips')
def bl(z, rx, yf, yb): return kr((0, 0, z), rx, yf, yb, 0, 16, 0, 2.3)
T(loft([bl(1.088, .14, .106, .116), bl(1.095, .15, .115, .122), bl(1.135, .142, .11, .115), bl(1.142, .125, .1, .1)], smooth=30), 'leather', .8)
T(move(plate([(-.045, 0), (-.022, .038), (.022, .038), (.045, 0), (0, -.055)], .02, crown=.012, smooth=20), (0, -.122, 1.115)), 'metal', .7)
for s, sd in ((-1, '_R'), (1, '_L')):
    U.use('base', 'thigh' + sd); thigh(HIP[s], KNEE[s], FY[s] * .6)
    U.use('base', 'shin' + sd); poleyn(KNEE[s], FY[s] * .6); greave(KNEE[s], ANK[s], FY[s] * .6)
    U.use('base', 'foot' + sd); shoe(ANK[s], FY[s])
    sh, el, hn = SH[s], ELB[s], HND[s]
    U.use('base', 'hand' + sd); fist(grip_frame(hn, (0, 0, 1), el), s)
    U.use('base', 'arm' + sd); T(tube([sh, sh.lerp(el, .5), el], [.062, .056, .045], 10, 5), 'ink', .8)
    limb(sh.lerp(el, .30), sh.lerp(el, .86), [(0, .058), (.06, .066), (.6, .06), (1, .05)], 'plate', keel=.25)
    U.use('base', 'fore' + sd); d = (el - hn).normalized()
    limb(el + d * .055, el - d * .06, [(0, .035), (.25, .058), (.5, .066), (.78, .055), (1, .038)], 'metal', 8, .9, .9, (s * .6, .8, 0), 25)
    limb(hn + d * .085, el.lerp(hn, .12), [(0, .036), (.12, .038), (.55, .056), (.80, .076), (.86, .074), (.84, .058)], 'plate', 12, 1.1, .30, (s * .8, -.4, .3), 40)
U.use('base', 'chest'); tuft_ring((0, 0, 1.625), 15, .105, .085)

# ------------------------------------------------------------------ helm
U.use('base', 'head')
def hr(a, k, z, lean=0., keel=.036):
    a = (a + pi) % (2 * pi) - pi; e = math.exp(-(a / .36) ** 2); y = -C(a) * (.135 if C(a) > 0 else .128) * k - keel * e * k + lean; return V((S(a) * .106 * k, y, z))
def slit(a): a = abs((a + pi) % (2 * pi) - pi); return min(1., a / .95), sm(1.12, 1.35, a)
def mask(u, v):
    a = u * 2 * pi; q, bk = slit(a); ztop = 1.838 + .028 * q + .06 * bk; k = [1., .985, .93, .80, .60]; j = v * 4; i = min(3, int(j)); r = mix(k[i], k[i + 1], j - i); return hr(a, r, mix(ztop, 1.668 + .016 * (1 - C(a)), v))
def dome(u, v):
    a = u * 2 * pi; q, bk = slit(a); zb = 1.872 + .040 * q - .03 * bk; k = [1.10, 1.07, 1.01, .86, .60, .02]; zz = [0, .13, .42, .74, .93, 1.0]; j = v * 5; i = min(4, int(j)); r = mix(k[i], k[i + 1], j - i); return hr(a, r, mix(zb, 2.075, mix(zz[i], zz[i + 1], j - i)), .022 * v)
H(sheet(mask, 20, 4, .012, 'plate', 'ink', .8, 45, True)); H(sheet(dome, 20, 5, .012, 'plate', 'ink', 1., 45, True)); H(T(ball(1, (0, 0, 1.86), (.088, .108, .14), 12, 8), 'ink', 0))
o = shell(lambda u, v: hr((u - .5) * 2.3, .93, 1.825 + .10 * v), 10, 6, .004, 60); paint_free(o, lambda p: 1 - abs(p.z - 1.872) / .036); H(T(o, 'glow', 0))
H(leaf([(0, -.180, 1.892), (0, -.192, 1.855), (0, -.183, 1.78), (0, -.125, 1.668)], [.013, .014, .018, .004], .5, (0, -1, .1), 0, 'plate', .6))
H(leaf([hr(0, 1.10, 1.915) + V((0, .006, 0)), hr(0, 1.03, 1.985) + V((0, .010, 0)), (0, -.085, 2.066), (0, .02, 2.092), (0, .10, 2.045), (0, .145, 1.95)], [.017, .021, .024, .026, .022, .010], .75, (0, 0, 1), 10, 'plate', .8, 40))
for s in (-1, 1):
    for i in range(3): detail(H(leaf([hr(s * (.40 + .03 * i), 1.03 - .055 * i, 1.800 - .027 * i) + V((0, -.003, 0)), hr(s * (.60 + .03 * i), 1.04 - .055 * i, 1.804 - .027 * i) + V((0, -.003, 0)), hr(s * .84, 1.03 - .055 * i, 1.814 - .027 * i) + V((0, -.003, 0))], [.002, .0062, .001], .5, (s * .6, -1, 0), 0, 'ink', 0)))

for s in (-1, 1):       # the black eye slot, its light, and the cut down the cheek beside the nose
    q = lambda a, z, k=1.03: hr(s * a, k, z) + V((0, -.002, 0))
    H(leaf([q(.10, 1.838, 1.0), q(.42, 1.848), q(.86, 1.872)], [.012, .024, .004], .3, (s * .5, -1, 0), 0, 'ink', 0)); H(leaf([q(.20, 1.842, 1.045), q(.45, 1.850, 1.055), q(.74, 1.866, 1.05)], [.002, .0085, .001], .4, (s * .5, -1, 0), 0, 'glow', 0))
    H(leaf([q(.17, 1.835, 1.0), q(.20, 1.775), q(.24, 1.700, .95)], [.013, .015, .002], .3, (s * .3, -1, 0), 0, 'ink', 0))

# ------------------------------------------------------------------ skirt, the long front panel
U.use('base', 'hips'); wind = V((-.05, .05, 0))
def skirt(u, v):
    a = u * 2 * pi; f = abs(S(a * 4.5)); r = mix(1.06, 1.52 + .22 * f, v ** .55); x, y = S(a) * .146 * r, -C(a) * (.112 if C(a) > 0 else .12) * r; ln = .27 + .08 * (1 - f) + .03 * S(a * 2)
    q = V((x, y, 1.10 - ln * v)) + wind * v * v * .35; rad = V((x, y, 0)).normalized()
    for s in (-1, 1):       # hangs over the thighs, not through them
        t = (HIP[s].z - q.z) / (HIP[s].z - KNEE[s].z); A = HIP[s].lerp(KNEE[s], t)
        for _ in range(20):
            if t > -.05 and (V((q.x, q.y, 0)) - V((A.x, A.y, 0))).length < .134 + .012 * f: q += rad * .008
    return q
o = sheet(skirt, 27, 3, .01, 'team', 'lining', 1.1, 60, True)
def skw(c):         # the hem follows the thighs a little, front and back the tabards
    t = sm(1.08, .80, c.z) * .85; s = clamp(c.x / .10, -1, 1); fr = sm(.0, .10, abs(c.y)) ; side = t * (.35 + .65 * abs(s)); return {'hips': 1 - side, 'thigh_L': side * (s + 1) / 2, 'thigh_R': side * (1 - s) / 2}
U.soft(o, skw)
PANEL = spline([(0, -.098, 1.115), (0, -.185, .94), (0, -.205, .72), (-.01, -.215, .52), (-.04, -.235, .34)], 41)
def panel(u, v):
    a = u * 2 - 1; pt = 1 - .16 * abs(a) + .10 * (abs(a) - .5 if abs(a) > .5 else 0); t = v * pt; i = min(int(t * 40), 39); c = PANEL[i].lerp(PANEL[i + 1], t * 40 - i); w = .098 + .075 * t
    return c + V((a * w * (1 - .12 * t), -.028 * abs(S(a * 2.4 + 1.8 * t)) * (.3 + t) + .035 * a * a * (1 - t) + a * .05 * t, a * .03 * t))
U.use('base', 'tab'); sheet(panel, 10, 8, .010, 'team', 'lining', 1.3, 45)

# ------------------------------------------------------------------ shield (local x across, z up, faces -y), then set in place
U.use('base', 'shield')
SHW = lambda z: .29 * (1 - sm(.35, -.85, z) ** 1.25 * .985) * (1 - .10 * sm(.25, .62, z)) + .004
def shy(x, z): return -.075 + .30 * abs(x) ** 1.35 + .05 * (z / .7) ** 2
ztop = lambda a: .60 + .075 * (1 - abs(a)) ** 1.4 + .055 * abs(a) ** 3; ZB = -.80
def shp(a, v): z = mix(ztop(a), ZB, v); x = a * SHW(z); return V((x, shy(x, z), z))
SHM = Matrix.Translation((.38, -.205, .80)) @ Euler((.0, 0, .12)).to_matrix().to_4x4()
def G(o): o.data.transform(SHM); o.data.update(); return o
face = sheet(lambda u, v: shp((u * 2 - 1), v), 8, 10, .022, 'field', 'field', 1.5, 45, ref=(0, 1, 0)); G(face)
def outline_pts(inset=0., n=11):
    P = [shp(-1 + 2 * i / 6, 0) for i in range(7)]; R = [shp(1, (i + 1) / n) for i in range(n)]; L = [shp(-1, (i + 1) / n) for i in range(n - 1)][::-1]; P = P + R + L
    if inset: P = [V((p.x * (1 - inset / max(.05, SHW(p.z))) if SHW(p.z) > inset else 0, 0, p.z - inset * sm(.3, .6, p.z) + inset * 2.2 * sm(-.4, -.8, p.z))) for p in P]; P = [V((p.x, shy(p.x, p.z), p.z)) for p in P]
    return P
def rimloop(w, d, pal, ink, inset=0., lift=0., grow=lambda i, p: 1.):
    P = outline_pts(inset); n = len(P); rs = []
    for i, p in enumerate(P):
        t = (P[(i + 1) % n] - P[i - 1]).normalized(); o_ = V((-t.z, 0, t.x)); o_ = o_ if o_.dot(p - V((0, p.y, .0))) > 0 else -o_; g = grow(i, p)
        rs.append([p + o_ * w * g + V((0, -lift, 0)), p + V((0, -d - lift, 0)), p - o_ * w * .8 + V((0, -d * .4 - lift, 0)), p + V((0, .024, 0))])
    return G(T(loft(rs, closed=True, smooth=30), pal, ink))
P_ = outline_pts(.055); n_ = len(P_); rs = []
for i, p in enumerate(P_):
    t = (P_[(i + 1) % n_] - P_[i - 1]).normalized(); o_ = V((-t.z, 0, t.x)); o_ = o_ if o_.dot(V((p.x, 0, p.z))) > 0 else -o_
    rs.append([p + o_ * .008 + V((0, -.002, 0)), p + V((0, -.010, 0)), p - o_ * .008 + V((0, -.002, 0)), p + V((0, .01, 0))])
G(T(loft(rs, closed=True, smooth=60), 'mark', .25))
g0 = SHM.inverted() @ HND[1]; G(T(tube([(g0.x, g0.y, g0.z + .13), g0, (g0.x, g0.y, g0.z - .13)], [.014, .014, .014], 6, 3), 'leather', .4))
for dz in (.13, -.13): detail(G(T(tube([(g0.x, g0.y, g0.z + dz), (g0.x, -.04, g0.z + dz)], [.014, .016], 6, 2), 'leather', .4)))

# ------------------------------------------------------------------ sword
def W(o): o.data.transform(SM); o.data.update(); return o
U.use('base', 'sword'); W(T(tube([(0, 0, -.10), (0, 0, 0), (0, 0, .075)], [.0145, .0175, .0155], 8, 5), 'leather', .5))
U.use('blade_good'); leaf([(0, 0, .08), (0, 0, .16), (0, 0, .85), (0, 0, 1.08), (0, 0, 1.19)], [.034, .030, .025, .022, 0], .26, (0, -1, 0), 0, 'steel', 1., 0, SM)
U.use('blade_worn'); zl = [.08, .16, .34, .37, .40, .60, .74, .765, .79, .95, .98, 1.01, 1.10, 1.14]; wr = [.034, .030, .028, .015, .028, .0265, .026, .026, .026, .0245, .012, .024, .021, .010]; wl = [.034, .030, .028, .028, .028, .0265, .0255, .011, .0255, .0245, .0245, .024, .021, .004]
W(T(loft([[V((a, 0, z)), V((0, -.0075, z)), V((-b, 0, z)), V((0, .0075, z))] for z, a, b in zip(zl, wr, wl)], smooth=0), 'steel', 1.))

# ------------------------------------------------------------------ rarity
CP = {0: ([(0, .115, 1.60), (0, .20, 1.36), (0, .26, 1.10), (0, .30, .86), (0, .34, .70)], lambda t: .235 + .12 * t, 3.5, .07, 14, 8), 1: ([(0, .115, 1.60), (0, .22, 1.28), (0, .29, .92), (0, .34, .55), (0, .40, .26)], lambda t: .245 + .24 * t, 4.5, .085, 20, 11),
      2: ([(0, .115, 1.61), (0, .24, 1.28), (0, .31, .90), (0, .38, .50), (0, .48, .16)], lambda t: .255 + .30 * t + .05 * S(t * pi), 5.5, .10, 24, 13)}
def brow(k):
    ws = [.013, .016, .02][k]; rs = []
    for i in range(20):
        a = 2 * pi * i / 20; q, bk = slit(a); p = hr(a, 1.115, 1.878 + .040 * q - .03 * bk); rs.append([p + V((0, -.002, ws)), p + V((S(a) * .013, -C(a) * .013, .002)), p + V((0, 0, -ws * .45)), p - V((S(a) * .02, -C(a) * .02, 0))])
    H(T(loft(rs, smooth=25, closed=True), 'metal', .7))
def fin(s, k):
    for j in range(k):
        L = (.20, .30)[k > 2] * (1 - .22 * j); b = V((s * .108, .0 + .015 * j, 1.905 - .034 * j)); H(leaf([b + V((0, -.05, -.01)), b + V((s * .035, .06, .035)), b + V((s * .055, .06 + L * .55, .10 + L * .30)), b + V((s * .045, .05 + L * .85, .13 + L * .75))], [.012, .034, .026, 0], .3, (s, -.15, .25), 6, 'metal', .7, 0))
def guard(k):
    r, up, w = [(.10, .0, .016), (.135, .045, .018), (.155, .075, .023)][k]
    for s in (-1, 1): leaf([(0, 0, .078), (s * r * .55, 0, .078 + up * .12), (s * r, 0, .078 + up)], [w, w * .8, 0 if k else w * .7], .7, (0, -1, 0), 0, 'metal', .8, 0, SM)
    if k == 2:
        for s in (-1, 1): leaf([(s * .02, 0, .085), (s * .045, 0, .15), (s * .032, 0, .25)], [.015, .015, 0], .6, (0, -1, 0), 0, 'metal', .7, 0, SM)
    W(T(ball(.026 + .005 * k, (0, 0, -.125 - .004 * k), (1, .7, 1.25), 6, 4, 0), 'metal', .7))
def tasset(s, n, ln, pal):
    for j in range(n):
        a = s * 1.0; z0 = 1.085 - .062 * j; w = .085 + .012 * j; r = .175 + .024 * j
        def fn(u, v): q = u * 2 - 1; b = a + q * w / .15; return V((S(b) * r * (1 + .10 * v), -C(b) * r * .82 * (1 + .1 * v), z0 - (ln + .055 * (1 - abs(q)) ** 1.0) * v))
        sheet(fn, 4, 1, .010, pal if j < n - 1 else 'metal', 'ink', .9, 25)
for k in (0, 1, 2):
    U.use('R_%d' % k, 'head'); brow(k); U.use(None, 'sword'); guard(k); U.use(None, 'chest'); pts, hw, nf, amp, nu, nv = CP[k]; U.chain(cape(pts, hw, nf, amp, nu, nv, twist=0), 'cape', 'cape2', 'cape3')
    U.use(None, 'shield'); rimloop([.018, .026, .036][k], [.014, .018, .024][k], 'metal', 1.4, grow=(lambda i, p: 1.) if k < 2 else (lambda i, p: 1.9 if i in (0, 3, 6) else 1.))
for s, sd in ((-1, '_R'), (1, '_L')):
    U.use('R_0', 'arm' + sd); pauldron(SH[s], s, .225, .115, .02, .115)
    U.use('R_1', 'arm' + sd); pauldron(SH[s], s, .245, .12, -.04, .12, tz=-.055, nu=6, nv=3); pauldron(SH[s], s, .305, .135, .10, .12, hook=.03, spine=True)
    U.use('R_2', 'arm' + sd); pauldron(SH[s], s, .25, .125, -.10, .13, tz=-.105, nu=6, nv=3); pauldron(SH[s], s, .315, .145, .02, .13, tz=-.045, nu=6, nv=3, spine=True); pauldron(SH[s], s, .385, .155, .15, .12, hook=.10, pal='metal')
    for k in (1, 2): U.use('R_%d' % k, 'head'); fin(s, 1 if k == 1 else 3); U.use(None, 'hips'); tasset(s, k + 1, .05 + .006 * k, 'plate')
    U.use('R_2', 'chest')
    leaf([SH[s] + V((-s * .13, -.10, .06)), SH[s] + V((-s * .145, -.085, .13)), SH[s] + V((-s * .10, -.055, .215))], [.05, .05, 0], .2, (-s * .25, -1, .3), 0, 'metal', .9)
    leaf([SH[s] + V((-s * .10, .05, .06)), SH[s] + V((-s * .10, .07, .15)), SH[s] + V((-s * .04, .085, .27))], [.06, .06, 0], .2, (s * .5, 1, .3), 0, 'metal', .9)
    U.use(None, 'shield')
    for i in (0, 1): G(leaf([V((s * .24, -.01, .54)), V((s * (.33 + .02 * i), .0, .62 - .16 * i)), V((s * (.37 + .035 * i), .02, .76 - .20 * i))], [.045, .035, 0], .35, (0, -1, 0), 0, 'metal', 1.))
    U.use('base', 'chest'); T(ball(.03, SH[s] + V((-s * .115, -.095, .035)), (1, .55, 1), 6, 4, 0), 'metal', .6)
U.use('R_2', 'head')
for i, a in enumerate((-.85, -.42, 0, .42, .85)):
    q, _ = slit(a); p = hr(a, 1.12, 1.885 + .04 * q); d = V((S(a), -C(a), 0)); L = (.135, .16, .21, .16, .135)[i]; H(leaf([p - V((0, 0, .006)), p + d * .022 + V((0, 0, L * .45)), p + d * .005 + V((0, .02, L))], [.024, .020, 0], .35, d, 0, 'metal', .6))

# ------------------------------------------------------------------ worn: two arrows left in the shield, black cracks across it
U.use('W_0', 'shield')
for x, zz, r in ((-.10, .30, .5), (.09, -.10, -.35)):
    p = V((x, shy(x, zz), zz)); d = V((r * .35, -1, .30)).normalized(); G(T(tube([p + d * -.02, p + d * .30], [.0085, .0085], 5, 2), 'leather', .6))
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); G(leaf([p + d * .19, p + d * .24, p + d * .33], [.004, .030, .022], .12, n, 0, 'fur', .5))
for pts in ([(-.24, .47), (-.15, .40), (-.17, .33), (-.06, .22), (-.075, .15)], [(.20, .12), (.13, .02), (.15, -.04), (.05, -.20)], [(-.16, -.12), (-.10, -.20), (-.11, -.26), (-.04, -.36)]):
    G(leaf([V((x, shy(x, zz) - .004, zz)) for x, zz in pts], [.016, .011, .010, .006, 0][-len(pts):], .5, (0, -1, 0), 0, 'ink', 0))

# ------------------------------------------------------------------ element kits
edge = lambda v, s: (SHM @ shp(s, v), SHM.to_3x3() @ V((s, 0, .0)), 1.)
U.kit(crest={'at': onH((0, 0, 1.915)), 'k': .89}, shoulders=[{'at': SH[s] + V((s * .07, .01, .075)), 's': s, 'bone': b, 'first': s < 0} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      weapon={'M': SM, 'bone': 'sword'}, sign={'M': SHM @ Matrix.Translation((0, 0, .08)), 'bone': 'shield', 'on': [face]}, rim={'bone': 'shield', 'points': [edge(v, s) for v, s in ((.03, -1), (.03, 1), (.30, 1), (.55, 1), (.30, -1))]},
      back={'at': (0, .17, 1.50)}, feet={})
for os_ in F.groups.values():
    for o in os_:
        if o.name in F.wts: F.wts[o.name] = (lambda fn: lambda c: fn(V((c.x, c.y, c.z / Z))))(F.wts[o.name])
        warp(o, lambda v: V((v.x, v.y, v.z * Z)))
for g in ('R_0', 'R_1', 'R_2'): pass
U.finish(occluders={'base': ['base', 'R_2'], 'R_0': ['base', 'R_0'], 'R_1': ['base', 'R_1'], 'R_2': ['base', 'R_2']})
