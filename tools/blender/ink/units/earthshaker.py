"""Earthshaker, Ink Legend: a landslide with two fists. A dwarf champion three metres high and nearly as wide, his small crowned head sunk between shoulder plates like roofs, all his
weight in two granite gauntlets bound in gold; a rune heart burning in his breast between two great plaits; the team on his shoulder plates, mantle, loincloth and cuffs."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
from race_dwarves_ink import *
K_ = 1.95; HC = V((0, -.60, 2.55)); HM = Matrix.Translation(HC) @ Euler((.10, 0, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((1.72, 1.72, 1.72, 1))
U = InkUnit('earthshaker', {'head': (0, -.42, 2.42), 'beard': (0, -.80, 2.36), 'core': (0, -.70, 1.66), 'banner': (0, .46, 2.52), 'banner2': (0, .86, 1.75), 'cloth': (0, -.56, 1.30), 'clothB': (0, .50, 1.28), 'tab_R': (-.52, -.36, 1.28), 'tab_L': (.52, -.36, 1.28)})
H = U.H
U.palette(hair=('#a96b4c', '#6c3e36', '#2a181f'), skin=('#d99a78', '#94533f', '#3c1f28'), stone=('#a29a9f', '#68606f', '#2b2534'), ownD=('#565870', '#34344a', '#171522'), own=('#7d5a4a', '#4d3533', '#21171e'), bone=('#f3e8c9', '#b9a68c', '#594a55'))

# ------------------------------------------------------------------ legs like piers, a barrel of scale, a belt of gold
for s, sd in SDS: grp(K_, lambda: leg(U, s, sd, H['thigh' + sd] / K_, H['shin' + sd] / K_, H['foot' + sd] / K_, cloth='own', greave_='stone', yaw=s * .20, w=1.12))
U.use('base', 'chest')
trunk_ = barrel([(1.02, .46, .38, .38, 0), (1.18, .56, .50, .44, .02), (1.40, .62, .58, .47, .03), (1.68, .70, .62, .50, .04), (1.98, .80, .60, .54, .04), (2.26, .80, .50, .56, .03), (2.44, .60, .42, .50, 0), (2.60, .32, .40, .34, 0, -.08)], 'ownD', 1.6, n=20, U=U, hips=1.2, chest=1.95)
for i, (z, w) in enumerate(((1.48, .40), (1.62, .44))):          # three lames over the belly
    def lm(u, v, z=z, w=w): a = (u * 2 - 1) * 1.15; r = 1 + .035 * v; return V((S(a) * .72 * r * (z / 1.75) ** .35, -C(a) * .665 * r - .05 * math.exp(-(a / .25) ** 2), z + .09 - .15 * v + .05 * a * a))
    o = sheet(lm, 10, 1, .02, 'stone', 'ink', 1., 32); trunk(U, o, 1.2, 1.95)
U.use('base', 'hips')
T(loft([kr((0, .02, z), rx, yf, yb, k, 20, 0, 2.5) for z, rx, yf, yb, k in ((1.175, .575, .54, .455, .02), (1.19, .63, .60, .50, .03), (1.38, .655, .625, .52, .03), (1.395, .60, .57, .47, .02))], smooth=30), 'metal', 1.3)
T(loft([kr((0, .02, z), rx, yf, yb, .032, 20, 0, 2.5) for z, rx, yf, yb in ((1.235, .645, .615, .512), (1.24, .66, .63, .525), (1.33, .668, .638, .533), (1.335, .655, .625, .522))], smooth=30), 'ink', .4)
T(move(plate([(-.17, .02), (-.10, .15), (.10, .15), (.17, .02), (.0, -.17)], .06, crown=.05, smooth=20), (0, -.68, 1.30)), 'metal', 1.)
# ------------------------------------------------------------------ cloth: loincloth, mantle, rune tablets
def tab(y0, y1, w0, w1, ln, z0, s, nf=3.2):
    def fn(u, v):
        a = u * 2 - 1; pt = 1 - .20 * abs(a) + .12 * max(0, abs(a) - .55); t = v * pt; f = abs(S(a * nf + 1.2 * t)); return V((a * mix(w0, w1, t), mix(y0, y1, t ** .8) - s * .07 * f * (.3 + t) + s * .10 * a * a, z0 - ln * t))
    return fn
U.use('base', 'cloth'); sheet(tab(-.57, -.74, .33, .43, 1.00, 1.26, 1), 10, 5, .02, 'team', 'lining', 1.5, 45)
U.use('base', 'clothB'); sheet(tab(.50, .68, .40, .50, .98, 1.26, -1), 10, 5, .02, 'team', 'lining', 1.5, 45)
for s, sd in SDS:
    U.use('base', 'tab' + sd); p = H['tab' + sd]
    for j, (dx, dy, L) in enumerate(((0, 0, .46), (.13, .20, .40))):
        c = p + V((s * dx, dy + -.02, -.02)); M = Matrix.Translation(c) @ Matrix.Rotation(s * (.95 + .5 * j), 4, 'Z') @ Matrix.Rotation(-.10, 4, 'X')
        onM(M, T(plate([(-.12, 0), (.12, 0), (.14, -L * .8), (.0, -L), (-.14, -L * .8)], .05, crown=.03, smooth=20), 'stone', 1.)); onM(M, T(move(plate([(-.13, -.03), (-.13, .03), (.13, .03), (.13, -.03)], .07, crown=.02, smooth=20), (0, 0, -.03)), 'metal', .7))
        for pts in ([(0, -.10), (.0, -.32)], [(-.055, -.17), (.055, -.24)]): detail(onM(M, leaf([(x, -.058, z * L / .46) for x, z in pts], [.016, .010], .5, (0, -1, 0), 0, 'glow', 0)))
U.use('base', 'chest')
U.chain(cape([(0, .40, 2.56), (0, .74, 2.28), (0, .88, 1.80), (0, 1.02, 1.30), (0, 1.18, .82)], lambda t: .66 + .26 * t, 4.5, .15, 22, 9, twist=0, zig=.18, wrap=.34, ink=1.8), 'banner', 'banner2')
grp(Matrix.Translation((0, .02, 2.50)) @ Matrix.Diagonal((1.9, 1.6, 1.7, 1)), lambda: (tuft_ring((0, 0, 0), 15, .20, .12, .06, 'fur', .12, .07, .06, .03), tuft_ring((0, .0, .035), 10, .07, .15, .075, 'fur', .07, .0, .03, .0)))

# ------------------------------------------------------------------ shoulders: the team's plates with gold lips over blocks of granite
for s, sd in SDS:
    U.use('base', 'pad' + sd); sh = H['pad' + sd]
    for j, (x, z, wx, wy, h, rot) in enumerate(((.16, -.22, .25, .36, .30, .30), (.36, -.12, .20, .30, .30, .62))):
        M = Matrix.Translation(sh + V((s * x, 0, z))) @ Matrix.Rotation(s * rot, 4, 'Y')
        onM(M, T(loft([kr((0, 0, zz * h), wx * k, wy * k, wy * k, 0, 8, .39, 5) for zz, k in ((-.62, .80), (-.55, .95), (.30, 1.0), (.50, .90))], smooth=20), 'stone', 1.3))
    def pl():
        pauldron((0, 0, 0), s, .43, .285, .035, .185, 'field', nu=8, nv=4, edge='metal', spine=True, hook=.09, ink=1.5)
        for a in (-.55, .55): T(ball(.022, V((s * .15, a * .27, .055)), (1, 1, .7), 6, 3, 0), 'metal', .5)
    grp(Matrix.Translation(sh + V((s * .02, 0, .08))) @ Matrix.Diagonal((K_, K_, K_, 1)), pl)

# ------------------------------------------------------------------ head: a crown helm with bull's horns, chestnut mane, two plaits either side of the heart
U.use('base', 'head'); face(HM, angry=1., nose=1.15, ears=False); A = lambda o: onM(HM, o)
T(loft([kr((0, -.25, 2.36), .30, .24, .24, 0, 12), kr((0, -.50, 2.48), .24, .22, .22, 0, 12)]), 'ink', .5)
def dome(u, v):
    a = u * 2 * pi; bk = sm(.7, 1.7, abs((a + pi) % (2 * pi) - pi)); j = min(3, int(v * 4)); k = (1.0, .98, .84, .52, .03)[int(round(v * 4))]; z0 = .105 - .17 * bk; return V((S(a) * .178 * k, -C(a) * .182 * k, mix(z0, .235, (0, .30, .68, .92, 1.)[int(round(v * 4))])))
A(sheet(dome, 16, 4, .012, 'ownD', 'ink', 1.1, 45, True))
rs = []
for i in range(20):         # the crown's band, a point over the brow
    a = 2 * pi * i / 20; c = (a + pi) % (2 * pi) - pi; up = .035 * math.exp(-(c / .3) ** 2); r = V((S(a), -C(a), 0)); p = V((S(a) * .186, -C(a) * .190, .115)); rs.append([p + V((0, 0, .034 + up)), p + r * .016, p - V((0, 0, .026)), p - r * .02])
A(T(loft(rs, smooth=25, closed=True), 'metal', .9))
for a, L in ((-.95, .10), (-.48, .125), (0, .18), (.48, .125), (.95, .10)): d = V((S(a), -C(a), 0)); b = V((S(a) * .194, -C(a) * .198, .135)); A(leaf([b, b + d * .018 + V((0, 0, L * .5)), b + d * .004 + V((0, 0, L))], [.028, .024, 0], .4, d, 0, 'metal', .7))
for s in (-1, 1):
    A(T(tube([(s * .15, .01, .13), (s * .205, .005, .15)], [.058, .054], 8, 2), 'metal', .8))
    keep(A(leaf([(s * .18, .01, .14), (s * .28, -.0, .165), (s * .355, -.03, .25), (s * .345, -.075, .37)], [.052, .052, .036, 0], .85, (0, -1, .2), 9, 'bone', 1.1, 50)), 2)
    for i, (z, L) in enumerate(((.03, .20), (-.06, .22))): A(lock([(s * .155, -.04, z), (s * .19, .06, z - .03), (s * .20, .15, z - .10), (s * .17, L, z - .22)], .055, 'hair', (s, .1, .2), 6, .8))
moustache(HM, 1.15, .03, curl=.03, full=1.25)
A(T(loft([kr((0, -.055, z), rx, ry, .11, k, 12) for z, rx, ry, k in ((-.075, .142, .10, 0), (-.13, .165, .13, .01), (-.20, .15, .12, .01), (-.27, .08, .07, 0))], smooth=50), 'hair', .9))
U.use('base', 'beard')
lock([(0, -.80, 2.36), (0, -.98, 2.22), (0, -.97, 2.06), (0, -.90, 1.98)], .13, n=7, ink=1.1)
for s in (-1, 1):
    lock([(s * .08, -.80, 2.36), (s * .19, -.97, 2.20), (s * .26, -.98, 2.04), (s * .30, -.94, 1.90)], .125, n=8, ink=1.1)
    lock([(s * .18, -.74, 2.36), (s * .36, -.88, 2.22), (s * .46, -.86, 2.06), (s * .52, -.78, 1.92)], .10, nrm=(s * .3, -1, .15), n=8)
    braid([(s * .27, -.985, 2.03), (s * .315, -.99, 1.82), (s * .335, -.96, 1.60), (s * .33, -.90, 1.40)], .115, k=3, nrm=(s * .15, -1, 0), tuft=.26)
    T(tube([(s * .272, -.99, 2.02), (s * .28, -.995, 1.95)], [.13, .125], 10, 2, flat=.8, up=(0, -1, 0)), 'metal', .9)

for x, z0, z1, d in ((.10, 2.30, 2.10, .03), (.21, 2.27, 2.08, .02), (.36, 2.22, 2.06, .05)):
    for s in (-1, 1): detail(leaf([(s * x, -.99 + x * .12, z0), (s * (x + d * .5), -1.055 + x * .12, (z0 + z1) / 2), (s * (x + d), -1.05 + x * .16, z1)], [.004, .018, 0], .8, (0, -1, .2), 6, 'ink', 0, 60))

# ------------------------------------------------------------------ the heart
U.use('base', 'core'); c = H['core']; Q = Matrix.Translation(c) @ Matrix.Rotation(pi / 2 - .02, 4, 'X')
onM(Q, T(ball(.105, (0, 0, .02), (1, 1, .55), 10, 5), 'glow', 0))
U.use('base', 'chest')
onM(Q, T(loft([ring((C(q) * .16, S(q) * .16, 0), .045, .06, 6, 2, (C(q), S(q), 0), (0, 0, 1)) for q in [2 * pi * i / 14 for i in range(14)]], closed=True, smooth=30), 'metal', 1.))
for i in range(6): a = 2 * pi * i / 6 + pi / 6; d = V((C(a), S(a), 0)); onM(Q, leaf([d * .185, d * .24, d * .33], [.045, .04, 0], .5, (0, 0, 1), 0, 'metal', .7))

# ------------------------------------------------------------------ arms: bare to the elbow, then granite
cuffs = {}
for s, sd in SDS:
    sh, el, hn = H['arm' + sd], H['fore' + sd], H['hand' + sd]
    U.use('base', 'arm' + sd); limb(sh, el, [(-.1, .18), (.12, .255), (.45, .26), (.78, .205), (1.04, .165)], 'skin', 14, 1.4, .10, (s * .6, -1, 0), 60); limb(sh, el, [(.60, .225), (.62, .262), (.76, .245), (.78, .20)], 'metal', 14, .9, .10, (s * .6, -1, 0), 25)
    U.use('base', 'fore' + sd); limb(el, hn, [(-.12, .13), (.10, .19)], 'ink', 12, .8)
    cuffs[s] = limb(el, hn, [(-.02, .24), (-.05, .335), (.02, .345), (.45, .275), (.80, .235), (.92, .25), (1.0, .20)], 'stone', 14, 1.5, .12, (s, -.25, 0), 32)
    for t0, t1, r0, r1 in ((-.075, .055, .355, .352), (.76, .92, .262, .270)): limb(el, hn, [(t0 - .01, r0 * .90), (t0, r0), (t1, r1), (t1 + .01, r1 * .90)], 'metal', 14, .9, .12, (s, -.25, 0), 25)
    def shp(u, v): a = (u * 2 - 1) * .95 * (1 - .22 * v); t = mix(.09, .73, v + .10 * (1 - abs(u * 2 - 1)) * (v - .5)); r = mix(.345, .245, t / .8) + .045 * math.exp(-(a / .3) ** 2) + .010; q = el.lerp(hn, t); w = s * pi / 2 + a - s * .25; return V((q.x + S(w) * r, q.y - C(w) * r, q.z))
    pl_ = sheet(shp, 6, 2, .02, 'field', 'ink', 1., 32, ref=el.lerp(hn, .4)); cuffs[s] = pl_
    U.use('base', 'hand' + sd); G = hn + V((0, -.08, -.26)); T(ball(.17, hn, 1, 8, 5), 'ink', .5)
    T(loft([kr(G + V((s * x, y, z)), rx, ry, ry, 0, 12, 0, 4) for z, rx, ry, x, y in ((.27, .13, .15, 0, .04), (.20, .185, .24, .01, .03), (.0, .20, .275, .03, .0), (-.13, .17, .265, .05, 0), (-.17, .12, .22, .04, 0))], smooth=32), 'stone', 1.4)
    for i in range(4):
        y = -.205 + .137 * i; k = (1, 1.04, 1, .9)[i]
        T(tube([G + V((s * .16, y, -.02)), G + V((s * .215, y, -.13)) , G + V((s * .10, y, -.245 * k)), G + V((-s * .10, y, -.245 * k)), G + V((-s * .215, y, -.12)), G + V((-s * .17, y, .02))], [.055, .070, .072, .068, .064, .045], 8, 9, flat=.92, p=3.2, up=(0, 1, 0), smooth=35), 'stone', .9)
        b = G + V((s * .215, y, -.165)); d = V((s * .75, 0, -.66)).normalized(); X = V((0, 1, 0)); Y = d.cross(X)
        T(loft([ring(b - d * .01, .066, .066, 4, 2, X, Y, pi / 4), ring(b + d * .05, .058, .058, 4, 2, X, Y, pi / 4), ring(b + d * .15, .004, .004, 4, 2, X, Y, pi / 4)], smooth=0), 'metal', .8)
    T(tube([G + V((s * .06, -.24, .14)), G + V((-s * .02, -.345, .02)), G + V((-s * .10, -.345, -.10)), G + V((-s * .19, -.27, -.16))], [.07, .085, .078, .05], 8, 7, p=3, smooth=35), 'stone', 1.)

# ------------------------------------------------------------------ the rings that burst out of the ground
for b, R_, n in (('quake', .80, 11), ('stomp', .46, 8)):
    U.use('base', b); Q = H[b]
    for i in range(n):
        a = 2 * pi * i / n + .2; d = V((S(a), -C(a), 0)); f = d.cross(UP) * (1 if i % 2 else -1)
        leaf([Q + d * R_ * .30, Q + d * R_ * .62 + f * .07, Q + d * R_ * .90 - f * .05, Q + d * R_ * (1.30 + .14 * (i % 3))], [.03, .075, .06, 0], .25, UP, 0, 'glow', .7)
        k = R_ * (.40, .62, .48)[i % 3]; shard(Q + d * R_ * .88 - UP * .08, d * .60 + UP + f * .15, k, k * .30, d, 'el', 1., belly=.35, th=.75)

# ------------------------------------------------------------------ worn
U.use('W_0', 'pad_L'); sh = H['pad_L'] + V((.02, 0, .08))
for pts in ([(.25, -.30, .20), (.32, -.12, .20), (.28, .0, .21), (.42, .16, .20)],): leaf([sh + V(p) for p in pts], [.035, .025, .022, 0], .5, (.1, -.1, 1), 0, 'ink', 0)
U.use('W_0', 'hand_R'); G = H['hand_R'] + V((0, -.08, -.26))
for pts in ([(-.215, -.18, .18), (-.235, -.05, .08), (-.235, -.10, .0), (-.24, .06, -.09)], [(-.22, .20, .10), (-.235, .10, .03), (-.235, .15, -.05)]): leaf([G + V(p) for p in pts], [.026, .020, .016, 0][-len(pts):], .4, (-1, 0, 0), 0, 'ink', 0)
U.use('W_0', 'arm_L'); a, b = H['arm_L'], H['fore_L']; limb(a, b, [(.16, .262), (.18, .274), (.44, .276), (.46, .262)], 'mark', 12, .8, .10, (.6, -1, 0), 30)

# ------------------------------------------------------------------ element kits; and moss and granite of its own
sg = [{'M': Matrix.Translation(H['fore' + sd].lerp(H['hand' + sd], .38) + V((s * .5, -.02 - .06, 0))) @ Matrix.Rotation(s * (pi / 2 - .22), 4, 'Z') @ Matrix.Diagonal((.72, 1, .66, 1)), 'bone': 'fore' + sd, 'on': [cuffs[s]]} for s, sd in SDS]
rp = lambda s, sd: [(H['fore' + sd] + V((s * S(a) * .35, -C(a) * .35, .03)), V((s * S(a), -C(a), .3)), 2.0) for a in (.5, 1.5, 2.4)]
U.kit(crest={'M': HM @ Matrix.Translation((0, .02, .085)) @ Matrix.Diagonal((1.1, 1.15, 1.1, 1))}, shoulders=[{'at': H['pad' + sd] + V((s * .30, .06, .22)), 's': s, 'k': 1.85, 'bone': 'pad' + sd} for s, sd in SDS],
      sign=sg, rim=[{'bone': 'fore' + sd, 'points': rp(s, sd)} for s, sd in SDS], back={'at': (0, .52, 2.45), 'k': 1.45}, feet={'k': 1.75})
for lv, L in ((0, ((-.30, .30, .22, 1), (.26, .34, .20, 2))), (1, ((-.02, .48, .34, 3), (.42, .20, .22, 4), (-.46, .16, .22, 5)))):
    U.use('E_Earth_%d' % lv, 'chest')
    for x, y, k, sd_ in L: slab((x, y, 2.40), (x * .8, .55, 1), k * 1.5, k * .8, k * .55, (0, -1, .2), sd_)
o = U.old; act = lambda n, f=None: gripped(f or o['act_' + n], None, limit={'banner': -.22, 'banner2': -.10} if n != 'die' else {'banner': -.48, 'banner2': -.25}, sink=('quake', 'stomp'))
U.finish(actions=[(n, act(n), n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability')] + [('die', act('die', hold(o['act_die'], ('head', 'pad_L'), 41)), False)], light=3700)
