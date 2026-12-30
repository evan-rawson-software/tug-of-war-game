"""Aurum, Ink Legend: a hero. A temple door that walks. A tall, calm guardian of cream enamel over dark works: a gate of a shield on one arm, one great fist on the other, two arched doors in its chest with a
light burning behind them, a long quiet mask of gold, and a halo that broke once and was never closed again. Whatever broke was mended with gold, and the light shows in the seams.
Bones of its own: `door_R`, `door_L` (hinged on the chest, turn about z), `core` (the light behind them), `beam` (rays out of the chest, nothing until a clip scales it up), `halo`; it falls apart along its joints."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_automata_ink import *
SDS = ((-1, '_R'), (1, '_L'))
B_ = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, 0, 1.20)), 'spine': ('hips', (0, 0, 1.38)), 'chest': ('spine', (0, 0, 1.56)), 'head': ('chest', (0, -.02, 2.26)), 'halo': ('head', (0, .16, 2.58)),
      'core': ('chest', (0, -.30, 1.82)), 'beam': ('chest', (0, -.34, 1.84)), 'door_R': ('chest', (-.335, -.285, 1.80)), 'door_L': ('chest', (.335, -.285, 1.80)),
      'pad_R': ('chest', (-.56, 0, 2.10)), 'arm_R': ('chest', (-.60, .01, 2.02)), 'fore_R': ('arm_R', (-.71, .05, 1.56)), 'hand_R': ('fore_R', (-.745, -.08, 1.02)),
      'pad_L': ('chest', (.56, 0, 2.10)), 'arm_L': ('chest', (.60, .01, 2.02)), 'fore_L': ('arm_L', (.71, .05, 1.60)), 'hand_L': ('fore_L', (.72, -.14, 1.20)), 'shield': ('hand_L', (.72, -.14, 1.20)),
      'thigh_R': ('hips', (-.205, 0, 1.14)), 'shin_R': ('thigh_R', (-.225, -.03, .66)), 'foot_R': ('shin_R', (-.235, .02, .17)), 'thigh_L': ('hips', (.205, 0, 1.14)), 'shin_L': ('thigh_L', (.225, -.03, .66)), 'foot_L': ('shin_L', (.235, .02, .17)),
      'cape': ('chest', (-.34, .30, 2.08)), 'cape2': ('cape', (-.36, .42, 1.50)), 'cape3': ('cape2', (-.37, .50, .92)), 'tab': ('hips', (0, -.27, 1.20)), 'tab2': ('tab', (0, -.33, .78)), 'tabB': ('hips', (0, .25, 1.20)), 'tabB2': ('tabB', (0, .32, .80))}
U = InkUnit('aurum', lambda B: dict(B_), old='winterguard_knight'); H = {k: V(v) for k, v in U.H.items()}
U.palette(own=('#6d6884', '#413c58', '#1d1930'), ownD=('#4d4864', '#2f2a45', '#151222'), iron=('#5d5975', '#37334d', '#181526'))
FY = {-1: -.20, 1: .20}

def mend(part, c, n, up, pts, w=.020, core=.42, bone=None):
    """Where it broke: a seam of gold on a part, the light showing through it. pts in (x, z) round c, seen along -n."""
    c = V(c) - V(n).normalized() * .35; a = crack(part, c, n, up, pts, w, 'metal', .010); T(a, 'metal', .35); f = crack(part, c, n, up, pts, w * core, 'glow', .010 + w * .42); return a, f

# ------------------------------------------------------------------ trunk: dark works, a cream yoke, the doorway
U.use('base', 'chest')
B = Hull([(1.50, .24, .19, .20, 0, 0), (1.60, .33, .245, .24, .0, 0), (1.76, .405, .285, .27, .0, 0), (1.96, .455, .295, .285, .0, 0), (2.10, .43, .26, .27, 0, 0), (2.19, .30, .18, .21, 0, .01), (2.235, .15, .11, .13, 0, .01)], p=3.2, n=20)
trunk = B.body('ownD', 1.3, smooth=40)
U.use('base', 'spine'); T(loft([kr((0, 0, z), rx, yf, yb, 0, 14, 0, 2.6) for z, rx, yf, yb in ((1.30, .24, .19, .20), (1.385, .215, .175, .185), (1.395, .255, .205, .215), (1.465, .255, .205, .215), (1.475, .215, .175, .185), (1.56, .24, .19, .20))], smooth=30), 'iron', .9)
U.use('base', 'chest')
arch = lambda q, z0=2.035, h=.165: z0 - h * abs(q) ** 2.4
AH = 1.02          # the doorway's half width, as an angle
B.plate(-AH - .06, AH + .06, lambda q: arch(q, 2.06), 1.59, .004, 'ink', 'ink', .4, 8, 2, .010)          # the dark inside
g = B.plate(-AH * .93, AH * .93, lambda q: arch(q, 2.03), 1.62, .012, 'glow', 'glow', 0, 8, 3, .008); paint_free(g, lambda p: 1.15 - math.hypot(p.x / .42, (p.z - 1.82) / .34))
P = [(-AH - .09, 1.58)] + [(mix(-AH - .09, AH + .09, i / 12), arch(i / 6 - 1, 2.07)) for i in range(13)] + [(AH + .09, 1.58)]
keep(rail([B.at(a, z, .020) for a, z in P], [B.nrm(a, z) for a, z in P], .030, .034, 'metal', 1.), 1.4)          # its gold frame
for s in (-1, 1):          # cream flanks, and the ribs at the sides
    B.plate(s * 1.28, s * 1.95, lambda q: 2.06, lambda q: 1.62 + .06 * q * s, .022, 'plate', 'ink', 1., 3, 3, .02, .0)
    B.plate(s * 2.02, s * 3.10, lambda q: 2.08, lambda q: 1.60 - .05 * q * s, .026, 'plate', 'ink', 1.1, 5, 3, .022, .0)
def yoke(u, v):          # a lintel over the shoulders: it stands off the neck, low in front
    a = 2 * pi * u; s, c = S(a), C(a); k = (abs(s) ** 3 + abs(c) ** 3) ** (-1 / 3); r = mix(.60, 1., v ** .8); z = 2.285 - .11 * v ** 1.6 - (.055 * max(0, c) ** 2 + .03 * abs(s)) * (.4 + .6 * v)
    return V((s * k * .505 * r, -c * k * (.300 if c > 0 else .315) * r + .01, z))
keep(sheet(yoke, 16, 3, .026, 'plate', 'ink', 1.3, 32, True), 1.3)
def collar(u, v): a = 2 * pi * u; return V((S(a) * mix(.325, .215, v), -C(a) * mix(.205, .150, v) + .01, 2.205 + .085 * v + .012 * C(a)))
keep(sheet(collar, 14, 1, .03, 'ownD', 'ink', .9, 30, True), 1.3)
C1 = [collar(i / 14, 1.) for i in range(14)]; rail(C1, [(V((p.x, p.y, 0)).normalized() + UP) for p in C1], .018, .018, 'metal', .7, closed=True)
Y1 = [yoke(i / 16, 1.) for i in range(16)]; rail([p + V((0, 0, -.006)) for p in Y1], [(V((p.x, p.y * 1.4, 0)).normalized() + UP * .25) for p in Y1], .024, .022, 'metal', .8, closed=True)
T(loft([kr((0, .0, 2.20), .12, .11, .12, 0, 10), kr((0, -.01, 2.30), .095, .09, .10, 0, 10), kr((0, -.02, 2.42), .085, .08, .09, 0, 10)], smooth=40), 'ink', .6)

# ------------------------------------------------------------------ the two doors: they turn on their outer edge
def door(s):
    U.use('base', 'door_R' if s < 0 else 'door_L'); a0, a1 = s * .085, s * AH
    top = lambda q: arch(mix(a0, a1, (q + 1) / 2) / AH, 2.035); d = B.plate(a0, a1, top, 1.605, .034, 'own', 'metal', 1.1, 6, 5, .022, .0, 30)
    P = [(a0, 1.615), (a0, 1.80), (a0, 2.012)] + [(mix(a0, a1, t), arch(mix(a0, a1, t) / AH, 2.028)) for t in (.25, .5, .75, .93)] + [(a1 * .985, 1.80), (a1 * .985, 1.615)]
    rail([B.at(a, z, .042) for a, z in P], [B.nrm(a, z) for a, z in P], .017, .020, 'metal', .6, closed=True)
    a = s * .28; ring_ = [B.at(a + .075 * C(t), 1.80 + .034 * S(t) * 1.2, .062) for t in [2 * pi * i / 8 for i in range(8)]]; detail(rail(ring_, [B.nrm(a, 1.8)] * 8, .010, .012, 'metal', .5, closed=True))          # a knocker
    for z in (1.70, 1.94): leaf([B.at(s * .94, z, .062), B.at(s * .72, z, .062), B.at(s * .50, z, .060)], [.024, .022, 0], .4, B.nrm(s * .7, z), 0, 'metal', .5) if z > 1.8 else None          # hinges
    return d
dR, dL = door(-1), door(1)
U.use('base', 'door_L'); n_ = B.nrm(.5, 1.85); c_ = B.at(.55, 1.84, .05); mend(dL, c_, n_, UP, [(.12, .16), (.06, .09), (.08, .04), (-.02, -.05), (.01, -.11), (-.07, -.22)], .026); mend(dR, B.at(-.55, 1.84, .05), B.nrm(-.5, 1.85), UP, [(.10, -.22), (.03, -.12), (.05, -.05), (-.05, .04), (-.10, .05)], .022); mend(dL, c_, n_, UP, [(.07, .03), (.13, -.02), (.12, -.09), (.17, -.14)], .020)
U.use('base', 'core')
for i in range(8): a = 2 * pi * i / 8; wedge(V((0, -.300, 1.83)) + V((S(a), 0, C(a))) * .035, (S(a), 0, C(a)), (.19, .13)[i % 2], .030, (0, -1, 0), 'mark', 0)

# ------------------------------------------------------------------ head: a long gold mask before a cream hood
U.use('base', 'head')
Q = Hull([(2.285, .050, .055, .05, .012, -.075), (2.325, .092, .105, .10, .010, -.05), (2.40, .124, .135, .135, .006, -.03), (2.52, .140, .145, .155, .004, -.02), (2.64, .142, .142, .160, 0, -.02), (2.73, .115, .115, .135, 0, -.015), (2.775, .05, .05, .06, 0, -.01)], p=2.2, n=18)
hood = Q.body('ownD', 1.1, smooth=50, back=('ink', lambda p: p.center.z < 2.36))
keep(hood, 2.2)
keep(Q.body('metal', .9, .014, 40, zs=[2.60, 2.64, 2.70, 2.735, 2.782]), 2.)          # a gold crown: what one sees of it from above
def mask(u, v):
    a = (u * 2 - 1) * 1.42; z = mix(2.70 - .05 * abs(u * 2 - 1) ** 2, 2.275 + .15 * abs(u * 2 - 1) ** 1.6, v); return Q.at(a, z, .016 + .010 * (1 - v))
m = keep(sheet(mask, 12, 8, .016, 'metal', 'ink', 1., 60, ref=(0, .1, 2.5)), 3.)
q = lambda a, z, o=.024: Q.at(a, z, o)
P = [mask(i / 12, 0) for i in range(13)] + [mask(1, j / 5) for j in range(1, 6)][:4] + [mask(1 - i / 12, 1) for i in range(13)] + [mask(0, 1 - j / 5) for j in range(1, 5)]
for s in (-1, 1):
    leaf([q(s * .10, 2.545), q(s * .38, 2.560, .030), q(s * .72, 2.555, .030), q(s * 1.00, 2.520, .022)], [.008, .022, .020, 0], .3, (s * .5, -1, 0), 8, 'ink', 0, 50)          # the lowered eyes: long and level
    leaf([q(s * .20, 2.546, .034), q(s * .45, 2.553, .038), q(s * .72, 2.548, .038)], [.002, .0105, .001], .5, (s * .5, -1, 0), 0, 'glow', 0)
    leaf([q(s * .06, 2.575, .030), q(s * .36, 2.598, .036), q(s * .78, 2.604, .034), q(s * 1.10, 2.565, .022)], [.010, .014, .012, 0], .8, (s * .4, -1, .3), 8, 'metal', .5, 50)          # brows in one line with the nose
    detail(leaf([q(s * .62, 2.47, .022), q(s * .74, 2.42, .022), q(s * .66, 2.36, .020)], [.002, .009, 0], .3, (s * .6, -1, 0), 0, 'ink', 0))          # a cheek
leaf([q(0, 2.595, .026), q(0, 2.50, .046), q(0, 2.435, .062), q(0, 2.418, .040)], [.016, .015, .026, .010], .8, (0, -1, 0), 0, 'metal', .5, 40)
detail(leaf([q(-.32, 2.372, .024), q(0, 2.364, .030), q(.32, 2.372, .024)], [.001, .010, .001], .4, (0, -1, 0), 0, 'ink', 0))
detail(leaf([q(0, 2.735, .020), q(0, 2.685, .032), q(0, 2.625, .030)], [.006, .024, 0], .4, (0, -1, .1), 0, 'mark', .4))
c_ = q(.55, 2.55, .04); mend(m, c_, Q.nrm(.55, 2.55), UP, [(-.045, .165), (.005, .10), (-.015, .055), (.03, -.02), (.0, -.075), (.03, -.13)], .013, .55)          # one old break, through the left eye
for s in (-1, 1): leaf([Q.at(s * 1.70, 2.62, .02), Q.at(s * 1.78, 2.52, .036), Q.at(s * 1.62, 2.38, .024)], [.030, .046, .018], .6, (s, 0, 0), 0, 'plate', .9)          # what holds the mask
# the halo: a broad gold ring leaning back, broken high on its left; the piece that fell out hangs beside the gap
U.use('base', 'halo'); HO = Matrix.Translation(H['halo']) @ Euler((-.80, 0, 0)).to_matrix().to_4x4()
def arc(a0, a1, r, w, h, n, off=(0, 0, 0), ends=.35):
    hv = HO.to_3x3() @ V((0, -1, 0)); P = [HO @ (V((S(a), 0, C(a))) * r + V(off)) for a in [mix(a0, a1, i / n) for i in range(n + 1)]]
    ws = [ends if i in (0, n) else 1. for i in range(n + 1)]; return keep(rail(P, [hv] * (n + 1), w, h, 'metal', 1.2, ws=ws), 2)
arc(1.12, 1.12 + 2 * pi - .98, .385, .056, .036, 17); arc(.32, .90, .475, .048, .032, 3)
for a in (1.60, 2.35, 3.93, 4.68, 5.43): d = HO.to_3x3() @ V((S(a), 0, C(a))); leaf([HO @ (V((S(a), 0, C(a))) * .36), HO @ (V((S(a), 0, C(a))) * .26), HO @ (V((S(a), 0, C(a))) * .17)], [.030, .020, .012], .6, HO.to_3x3() @ V((0, -1, 0)), 0, 'metal', .5) if a in (2.35, 3.93) else leaf([HO @ (V((S(a), 0, C(a))) * .42), HO @ (V((S(a), 0, C(a))) * .50), HO @ (V((S(a), 0, C(a))) * .58)], [.034, .028, 0], .6, HO.to_3x3() @ V((0, -1, 0)), 0, 'metal', .8)

# ------------------------------------------------------------------ hips, tassets, the long cloths
U.use('base', 'hips')
HB = Hull([(1.02, .16, .14, .15, 0, 0), (1.10, .27, .205, .21, 0, 0), (1.24, .285, .215, .22, 0, 0), (1.32, .22, .185, .19, 0, 0)], p=2.8, n=16); HB.body('ownD', 1.1)
HB.band(1.265, .040, .026, .010, 'metal', .9, 16)
for s in (-1, 1):
    for j, (dz, w_) in enumerate(((0, .50), (.10, .56))):          # two plates over the hip
        def tas(u, v, s=s, dz=dz, w_=w_, j=j):
            a = s * 1.45 + (u * 2 - 1) * w_ * 1.45; r = 1 + .10 * j + .16 * v; return V((S(a) * .305 * r, -C(a) * .235 * r, 1.245 - dz - (.17 + .10 * (1 - abs(u * 2 - 1))) * v))
        o = keep(sheet(tas, 6, 2, .020, 'plate', 'ink', 1.1, 28), 1.3); sd = 'thigh_L' if s > 0 else 'thigh_R'; U.soft(o, lambda c, sd=sd: (lambda t: {'hips': 1 - t, sd: t})(.55 * sm(1.22, .92, c.z)))
        if j: o = rail([tas(i / 6, 1.) for i in range(7)], [V((tas(i / 6, 1.).x, tas(i / 6, 1.).y, 0)) for i in range(7)], .017, .018, 'metal', .7); U.soft(o, lambda c, sd=sd: (lambda t: {'hips': 1 - t, sd: t})(.55 * sm(1.22, .92, c.z)))
U.use('base', 'tab'); keep(flag(('tab', 'tab2'), [(0, -.245, 1.255), (0, -.325, .98), (0, -.355, .64), (0, -.375, .30)], lambda t: .150 + .075 * t, 8, 7, .026, 'team', .18, 1.4, U, -1), 1.6)
U.use('base', 'tabB'); keep(flag(('tabB', 'tabB2'), [(0, .235, 1.255), (0, .315, .98), (0, .355, .66), (0, .385, .36)], lambda t: .175 + .085 * t, 8, 6, .03, 'team', .16, 1.3, U, 1), 1.4)
U.use('base', 'hips')
T(move(plate([(-.13, .055), (-.07, .085), (.07, .085), (.13, .055), (.115, -.03), (0, -.115), (-.115, -.03)], .036, crown=.02, smooth=20), (0, -.262, 1.255)), 'metal', .9)
detail(cut(star(.055, .022, 6, .5, 0, 1.250), -.284, 'glow', 0, .012))

# ------------------------------------------------------------------ legs: pillars on stepped plinths
for s, sd in SDS:
    A, K, FT = H['thigh' + sd], H['shin' + sd], H['foot' + sd]; y = FY[s]; f = V((S(y), -C(y), 0)); X = V((C(y), S(y), 0))
    U.use('base', 'thigh' + sd); T(tube([A + V((0, 0, .06)), A.lerp(K, .5), K], [.115, .10, .085], 10, 5), 'ownD', .9)
    keep(T(loft([kr(A.lerp(K, t), rx, yf, yb, kl, 12, y, 2.6) for t, rx, yf, yb, kl in ((.06, .125, .13, .135, 0), (.12, .150, .150, .150, .010), (.55, .130, .135, .132, .014), (.74, .118, .124, .118, .012), (.76, .095, .10, .095, 0))], smooth=38), 'plate', 1.2), 1.2)
    U.use('base', 'shin' + sd); T(ball(.112, K, (1, 1, 1), 10, 6), 'iron', .8)
    keep(leaf([K + f * .105 + UP * .115, K + f * .135 + UP * .02, K + f * .115 - UP * .10], [.055, .078, .040], .45, f + UP * .1, 0, 'metal', .9), 1.2)
    keep(T(loft([kr(K.lerp(FT, t), rx, yf, yb, kl, 12, y, 2.8) for t, rx, yf, yb, kl in ((.14, .10, .105, .10, 0), (.15, .128, .132, .125, .016), (.30, .125, .128, .125, .018), (.62, .148, .146, .150, .020), (.92, .178, .172, .180, .020), (.94, .15, .15, .155, 0))], smooth=36), 'plate', 1.3), 1.3)
    GH = Hull([(FT.z + .035, .180, .174, .182, .020, FT.y, FT.x), (FT.z + .105, .172, .167, .174, .020, FT.y + .0, FT.x)], Matrix.Translation(V((FT.x, FT.y, 0))) @ Matrix.Rotation(y, 4, 'Z') @ Matrix.Translation(-V((FT.x, FT.y, 0))), 2.8, 12); GH.band(FT.z + .068, .034, .022, .002, 'metal', .8, 12)
    U.use('base', 'foot' + sd); b = V((FT.x, FT.y, 0)); T(ball(.10, FT + UP * .02, 1, 8, 5), 'ink', .4)
    def step_(z0, z1, w, a, e, pal, ink=1.1, tap=.92): return T(loft([[b + X * (x * w * k) + f * (yy * k if yy > 0 else yy) + UP * z for x, yy in ((-1, -a), (-1, e * .55), (-.45, e * .93), (0, e), (.45, e * .93), (1, e * .55), (1, -a))] for z, k in ((z0, 1.), (z1, tap))], smooth=20), pal, ink)
    keep(step_(.0, .082, .185, .195, .345, 'plate', 1.3), 1.4); step_(.082, .150, .145, .150, .245, 'ownD', .9)
    rail([b + X * (x * .185) + f * e + UP * .070 for x, e in ((-1, .10), (-1, .19), (-.45, .322), (0, .346), (.45, .322), (1, .19), (1, .10))], [(-X), (-X + f).normalized(), f, f, f, (X + f).normalized(), X], .018, .016, 'metal', .7)

# ------------------------------------------------------------------ arms
def dome(c, s, r, a0, a1, zk, pal, wide=1.9, nu=10, nv=3, tilt=0., ink=1.2, off=(0, 0, 0)):
    """A shell over a shoulder: from a0 to a1 (0 the top, pi/2 level), open toward the neck, a keel outward."""
    c = V(c) + V(off); Mt = Matrix.Rotation(-s * tilt, 3, 'Y')
    def fn(u, v): b = (u * 2 - 1) * wide; a = mix(a0, a1, v); k = 1 + .16 * math.exp(-(b / .4) ** 2) * v; return c + Mt @ V((s * C(b) * S(a) * r * k, -S(b) * S(a) * r * 1.10, C(a) * r * zk))
    keep(sheet(fn, nu, nv, .022, pal, 'ink', ink, 30, ref=c - V((s * .1, 0, .15))), 1.3); return fn
for s, sd in SDS:
    A, E, W = H['arm' + sd], H['fore' + sd], H['hand' + sd]; c = H['pad' + sd] + V((-s * .02, 0, -.04))
    U.use('base', 'arm' + sd); T(ball(.13, A, 1, 10, 6), 'ink', .5); T(tube([A, A.lerp(E, .5), E], [.10, .092, .080], 10, 4), 'iron', .8)
    limb(A, E, [(.30, .105), (.33, .135), (.72, .118), (.76, .09)], 'plate', 10, 1.1, .12, (s, -.4, 0), 32)
    U.use('base', 'pad' + sd)
    f2 = dome(c, s, .285, 1.15, 1.90, 1.0, 'plate', 1.75, 10, 2, .0); f1 = dome(c, s, .30, .10, 1.32, 1.02, 'field' if s < 0 else 'plate', 1.95, 12, 3, .0, 1.4)
    for f_, w, pal in ((f2, .015, 'metal'), (f1, .028, 'metal')): (detail if f_ is f2 else keep)(rail([f_(i / 10, 1) for i in range(11)], [(f_(i / 10, 1) - c + UP * .1) for i in range(11)], w, w, pal, .8))
    if s > 0:          # its shield shoulder: a standing guard for the neck
        P = [c + V((-.16, -.23, .20)), c + V((-.13, -.10, .30)), c + V((-.12, .08, .32)), c + V((-.15, .24, .22))]
        def gd(u, v): p = spline(P, 9)[int(round(u * 8))]; lo = c + V((.0, (p.y - c.y) * 1.0, .24 - .55 * (p.y - c.y) ** 2 * 2)); return lo.lerp(p + UP * .14 * S(pi * (.15 + .7 * u)), v)
        keep(sheet(gd, 8, 2, .024, 'field', 'ink', 1.2, 30, ref=(0, 0, 2.3)), 1.4); rail([gd(i / 8, 1) for i in range(9)], [(1, 0, .4)] * 9, .022, .020, 'metal', .8)
    else:
        leaf([f1(.5, .05), f1(.5, .5) + UP * .015, f1(.5, 1.0) + V((s * .02, 0, 0)), f1(.5, 1.0) + V((s * .12, 0, .015))], [.018, .045, .050, 0], .7, (0, 0, 1), 0, 'metal', .8, 30)
# the right: a forearm like a bell, and the great fist
s, sd = -1, '_R'; E, W = H['fore_R'], H['hand_R']
U.use('base', 'fore_R'); T(ball(.115, E, 1, 10, 6), 'iron', .8); fr_ = limb(E, W, [(.10, .10), (.12, .138), (.30, .150), (.62, .188), (.86, .222), (.90, .19)], 'plate', 14, 1.4, .10, (s, -.3, 0), 36); keep(fr_, 1.3)
rs = [limb(E, W, [(t - .055, r - .02), (t - .045, r + .012), (t, r + .030), (t + .045, r + .016), (t + .055, r - .02)], 'metal', 14, 1., .10, (s, -.3, 0), 25) for t, r in ((.80, .218), (.15, .138))]
d = (W - E).normalized(); n_ = V((-1, -.15, 0)); mend(fr_, E.lerp(W, .48), n_, -d, [(.10, .16), (.04, .08), (.07, .02), (-.03, -.06), (.00, -.13)], .020); mend(fr_, E.lerp(W, .48), n_, -d, [(-.02, -.05), (-.09, -.01), (-.11, .07)], .015)
U.use('base', 'hand_R'); FC = W + d * .10; FMR = Matrix.Translation(FC) @ frame((0, 0, 0), (0, -1, 0), (-1, 0, 0))          # local z ahead, local -y out
T(ball(.155, W + d * .02, 1, 10, 6), 'ink', .5)
def bx(x0, x1, y0, y1, z0, z1, pal, ink=1., bev=.035, k=.86, sm_=28):
    """A chiselled block in the fist's space: x across the palm (toward the body +), y out, z ahead."""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2; rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    R_ = lambda z, q: [W + V((mx + sx * rx * q * (1 if a else .72), z, my + sy * ry * q * (.72 if a else 1))) for sx, sy, a in ((-1, -1, 1), (-1, 1, 1), (-1, 1, 0), (1, 1, 0), (1, 1, 1), (1, -1, 1), (1, -1, 0), (-1, -1, 0))]
    return T(loft([R_(z0, k), R_(z0 + bev, 1), R_(z1 - bev, 1), R_(z1, k)], smooth=sm_), pal, ink)
keep(bx(-.165, .150, -.315, .020, -.205, .165, 'plate', 1.4, .05), 1.6)          # the back of the hand and the palm
for i in range(4): y0 = -.232 + .098 * i; keep(bx(-.178, .060, -.365 - .012 * (i in (1, 2)), -.170, y0, y0 + .090, 'ownD', .9, .020, .84), 1.2)          # fingers, folded under
for i in range(4): y0 = -.187 + .098 * i; p = W + V((-.172, y0, -.175)); leaf([p + V((.02, 0, .09)), p + V((-.030, 0, .02)), p + V((-.012, 0, -.10))], [.034, .042, .026], .7, (-1, 0, .1), 0, 'metal', .7, 25)          # gold over each knuckle
detail(bx(-.05, .10, -.30, -.10, -.270, -.190, 'ownD', .8, .02))          # the thumb, across the front
# the left: behind the gate
s, sd = 1, '_L'; E, W = H['fore_L'], H['hand_L']
U.use('base', 'fore_L'); T(ball(.105, E, 1, 10, 6), 'iron', .8); limb(E, W, [(.08, .10), (.10, .130), (.45, .135), (.80, .112), (.84, .08)], 'plate', 12, 1.1, .10, (s, -.3, 0), 34); limb(E, W, [(.66, .10), (.69, .138), (.80, .134), (.83, .10)], 'metal', 12, .8, .10, (s, -.3, 0), 25)
U.use('base', 'hand_L'); T(ball(.07, W.lerp(E, .12), 1, 8, 5), 'ink', .4); n0 = len(F.new); fist(grip_frame(W, (0, 0, 1), E), 1, 'ownD', 1.75, .030, 3); detail(F.new[n0 + 1:n0 + 4])

# ------------------------------------------------------------------ the gate: a shield as tall as a door (local x across, z up, faces -y)
U.use('base', 'shield'); SW, ZT, ZB = .585, .915, -1.165
SHM = Matrix.Translation(H['shield'] + V((0, -.215, 0))); G = lambda o: apply_m(o, SHM)
shy = lambda x, z=0: .55 * x * x
def shp(a, v, k=1.): zt = ZT + .195 * math.sqrt(max(0, 1 - abs(a) ** 2.2)); zb = ZB + .075 * abs(a) ** 1.3; x = a * SW * k * (1 - .045 * sm(.4, -1.1, mix(zt, zb, v))); return V((x, shy(x), mix(zt, zb, v)))
face = G(keep(sheet(lambda u, v: shp(u * 2 - 1, v), 12, 8, .030, 'field', 'field', 1.6, 45, ref=(0, 1, 0)), 1.6))
def loop_(k=0.):          # its outline, k metres in from the edge
    P = [shp(-1 + i / 6, 0) for i in range(13)] + [shp(1, j / 6) for j in range(1, 7)] + [shp(1 - i / 4, 1) for i in range(1, 9)] + [shp(-1, 1 - j / 6) for j in range(1, 6)]
    if not k: return P
    n = len(P); out = []
    for i, p in enumerate(P): t = (P[(i + 1) % n] - P[i - 1]).normalized(); o_ = V((t.z, 0, -t.x)); o_ = o_ if o_.dot(p) < 0 else -o_; q_ = p + o_ * k; out.append(V((q_.x, shy(q_.x), q_.z)))
    return out
nr = lambda p: V((p.x * 1.1, -1, 0)).normalized()
P = loop_(); G(keep(rail(P, [nr(p) for p in P], .062, .046, 'metal', 1.5, closed=True, smooth=30), 1.8))
P = loop_(.115); detail(G(rail(P, [nr(p) for p in P], .010, .016, 'mark', .3, closed=True)))
sf = lambda x, z, o=.0: V((x, shy(x) - o, z))
G(keep(T(loft([[sf(-w, z0, h), sf(-w * .5, z0 + .015, h + .030), sf(0, z0 + .03, h + .045), sf(w * .5, z0 + .015, h + .030), sf(w, z0, h), sf(w, z0, -.05), sf(-w, z0, -.05)] for w, z0, h in ((.40, -.99, .02), (.565, -1.02, .035), (.565, -1.11, .045), (.44, -1.185, .035), (.30, -1.20, .02))], smooth=24), 'metal', 1.3), 1.5))          # the foot it stands on
for s in (-1, 1): G(leaf([sf(s * .56, .915, .02), sf(s * .47, .83, .035), sf(s * .36, .69, .02)], [.085, .070, 0], .35, (s * .3, -1, 0), 0, 'metal', .9)); G(leaf([sf(s * .575, .10, .02), sf(s * .47, .04, .030), sf(s * .39, .04, .012)], [.10, .055, 0], .35, (s * .4, -1, 0), 0, 'metal', .8))
G(keep(leaf([sf(0, 1.14, .045), sf(0, 1.05, .06), sf(0, .87, .02)], [.10, .085, 0], .4, (0, -1, .1), 0, 'metal', 1.), 1.5))
MC = SHM @ V((0, 0, 0)); fN = V((0, -1, 0))          # where it broke, and was mended: one great seam from its shoulder to its foot
for pts, w in (([(.52, .62), (.36, .47), (.40, .35), (.20, .16), (.24, .04), (.06, -.16), (.11, -.30), (-.08, -.52), (-.05, -.66), (-.20, -.98)], .034), ([(.22, .12), (.36, .02), (.35, -.10), (.50, -.24)], .025), ([(.07, -.18), (-.10, -.22), (-.18, -.34), (-.36, -.40), (-.50, -.55)], .027), ([(-.06, -.62), (.08, -.72), (.13, -.88)], .022)): mend(face, MC, fN, UP, pts, w, .44)
for z in (.52, -.62): detail(G(T(loft([[sf(x, z + e, o) for e, o in ((-.045, -.030), (0, -.075), (.045, -.030))] for x in (-.50, -.25, 0, .25, .50)], smooth=20), 'iron', .8)))          # inside: two bars and the grip
G(leaf([sf(0, .95, -.05), sf(0, .5, -.06), sf(0, -.6, -.06), sf(0, -1.05, -.05)], [.05, .035, .035, .05], .6, (0, 1, 0), 0, 'metal', .8))
detail(G(T(tube([(0, .215, -.17), (0, .215, .17)], [.030, .030], 8, 2), 'leather', .6)))
for z in (-.17, .17): detail(G(T(tube([(0, .225, z), (0, .02, z)], [.032, .036], 6, 2), 'iron', .6)))

# ------------------------------------------------------------------ half a cloak, from the right shoulder
U.use('base', 'chest')
Pth = spline([(-.36, .285, 2.155), (-.375, .43, 1.70), (-.38, .53, 1.10), (-.38, .60, .42)], 61)
def cloak(u, v):
    a = u * 2 - 1; f = abs(S((u * 3.5 + .16 * v) * pi)); L = .90 + .10 * (1 - f) - .10 * u; t = v * L; i = min(int(t * 60), 59); c = Pth[i].lerp(Pth[i + 1], t * 60 - i); w = .335 + .10 * t
    p = c + V((a * w, .075 * t ** .7 * (f - .5) * 1.5 - .20 * max(0, -a) ** 2.2 * (1 - .35 * t) - .06 * max(0, a) ** 2, .05 * -a * (1 - t))); return p
U.chain(keep(sheet(cloak, 16, 9, .014, 'team', 'lining', 1.6, 55), 1.6), 'cape', 'cape2', 'cape3')
for x, y in ((-.62, .24), (-.10, .30)): T(move(lathe([(.045, -.012), (.055, .0), (.042, .024), (.001, .032)], 8, smooth=28), (x, y + .02, 2.135), (-pi / 2 - .2, 0, 0)), 'metal', .7)

# ------------------------------------------------------------------ the light let out: only clips show it
U.use('base', 'beam'); c = H['beam']
for i in range(12): a = 2 * pi * i / 12; dd = V((S(a), -.35, C(a) * .95)).normalized(); wedge(c + dd * .10 + V((0, .02, 0)), dd, (1.25, .85)[i % 2] * (.62 if i == 0 else 1.), .105, (0, -1, .15), 'el', .5)
for i in range(5): a = 2 * pi * i / 5 + .3; dd = V((S(a) * .38, -1, C(a) * .38)).normalized(); wedge(c + dd * .05, dd, 1.2, .10, V((C(a), 0, -S(a))), 'el', .5)

# ------------------------------------------------------------------ its own light: rays on the halo
def ray(a, L, w=.040, r=.42, tl=.0): d = HO.to_3x3() @ V((S(a), tl, C(a))); return wedge(HO @ (V((S(a), 0, C(a))) * r), d, L, w, HO.to_3x3() @ V((0, -1, 0)))
U.use('E_Light_0', 'halo'); [keep(ray(a, L, w, r_), 1.5) for a, L, w, r_ in ((.22, .30, .042, .36), (.61, .36, .050, .52), (1.02, .30, .042, .36))]          # what is missing of the halo is made of light
U.use('E_Light_1', 'halo'); [ray(a, L) for a, L in ((1.97, .20), (4.30, .20), (5.05, .26), (5.80, .22))]
U.use('E_Light_2', 'halo'); [ray(a, L, .052) for a, L in ((1.25, .42), (1.80, .36), (4.50, .36), (5.05, .50), (5.62, .56), (6.10, .50))]

# ------------------------------------------------------------------ worn
U.use('W_0', 'shield')
for x, zz, r in ((-.22, .62, .4), (.30, -.42, -.3), (-.34, .10, .2)):
    p = sf(x, zz); d = V((r * .35, -1, .30)).normalized(); G(T(tube([p + d * -.02, p + d * .34], [.012, .012], 5, 2), 'wood', .6))
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); G(leaf([p + d * .22, p + d * .27, p + d * .38], [.004, .036, .028], .12, n, 0, 'fur', .5))
G(leaf([sf(x, z, .004) for x, z in ((-.50, .50), (-.38, .42), (-.40, .34), (-.26, .24))], [.022, .016, .013, 0], .4, (0, -1, 0), 0, 'ink', 0))
U.use('W_0', 'pad_R'); q_ = H['pad_R'] + V((-.19, -.18, .10)); leaf([q_ + V((.05, -.02, .10)), q_ + V((.0, -.03, .03)), q_ + V((.02, -.05, -.03)), q_ + V((-.05, -.04, -.12))], [.018, .013, .011, 0], .4, (-.6, -1, .5), 0, 'ink', 0)

# ------------------------------------------------------------------ element kits
edge = lambda v, s: (SHM @ shp(s, v), V((s, 0, .1)), 1.5)
KMR = Matrix.Translation(H['hand_R'] + V((-.02, .10, -.17))) @ frame((0, 0, 0), (0, -1, .05), (-1, 0, 0)) @ Matrix.Diagonal((3.2, 4.0, .46, 1))
if not QUICK: U.kit(crest={'at': (0, -.01, 2.60), 'k': (.92, .95, .90)}, only=[e for e in ELEMENTS if e != 'Light'])          # its own light needs no crest: it mends the halo
U.kit(shoulders=[{'at': H['pad_R'] + V((-.10, .06, .20)), 's': -1, 'k': 1.25, 'bone': 'pad_R'}, {'at': H['pad_L'] + V((.10, .08, .20)), 's': 1, 'k': 1.15, 'bone': 'pad_L', 'first': False}],
      weapon={'M': KMR, 'bone': 'hand_R', 'blade': False}, sign={'M': SHM @ Matrix.Translation((-.02, 0, .44)) @ Matrix.Diagonal((1.05, 1, 1.05, 1)), 'bone': 'shield', 'on': [face]}, rim={'bone': 'shield', 'points': [edge(v, s) for v, s in ((.05, -1), (.05, 1), (.35, 1), (.65, 1), (.35, -1))]},
      back={'at': (0, .26, 2.02), 'k': 1.12}, feet={'k': 1.25})
U.finish(actions=[(n, U.old['act_' + n], n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'die')])
