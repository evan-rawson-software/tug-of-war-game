"""Ember Archer, Ink Legend: a peaked hood behind a bow taller than he is. Lean and long-legged, no plate at all: a dagged mantle, a cloak cut in two tails,
a leather jerkin, cream sleeves and a coal lantern at the hip from which he lights his arrows. Bronze: horn tips, buckles and bands of copper."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_humans_ink import *
HIP, KNEE, ANK = {s: V((s * .100, 0, .98)) for s in (-1, 1)}, {s: V((s * .115, -.02, .54)) for s in (-1, 1)}, {s: V((s * .125, .02, .10)) for s in (-1, 1)}
SH, ELB, HND = {s: V((s * .235, .01, 1.50)) for s in (-1, 1)}, {s: V((s * .285, .02, 1.225)) for s in (-1, 1)}, {s: V((s * .315, -.01, .965)) for s in (-1, 1)}
FY = {-1: -.22, 1: .25}; GR = V((0, -.02, -.08)); BRACE, TIP = .27, .96
G, NOCK = HND[-1] + GR, HND[1] + GR; QT, QB = V((.20, .27, 1.62)), V((-.06, .20, 1.02)); BRZ = V((.285, -.11, .80)); HC = V((0, -.045, 1.73))
U = InkUnit('ember_archer', {'hips': (0, 0, .99), 'spine': (0, 0, 1.09), 'chest': (0, 0, 1.28), 'head': (0, 0, 1.58), 'hood': (0, .13, 1.80), 'cape': (0, .12, 1.52), 'cape2': (0, .23, 1.00),
    'arm_R': SH[-1], 'fore_R': ELB[-1], 'hand_R': HND[-1], 'arm_L': SH[1], 'fore_L': ELB[1], 'hand_L': HND[1], 'brazier': BRZ + V((0, 0, .2)), 'tab': (0, -.12, 1.03),
    'thigh_R': HIP[-1], 'shin_R': KNEE[-1], 'foot_R': ANK[-1], 'thigh_L': HIP[1], 'shin_L': KNEE[1], 'foot_L': ANK[1]})
U.old.update(HAND_R=HND[-1], HAND_L=HND[1], G=G, NOCK=NOCK, MID=G + V((0, BRACE, 0)), QTOP=QT, QBOT=QB, HEADC=HC, BRZ=BRZ, ANCHOR=V((.075, -.13, 1.665)))
U.palette(cloth=('#f2e6cc', '#b8a596', '#4b3b48'), wood=('#b8763c', '#74402a', '#2a1920'))

# ------------------------------------------------------------------ body
U.use('base', 'chest')
def tor(z, rx, yf, yb, keel=0., y=0.): return kr((0, y, z), rx, yf, yb, keel, 16, 0, 2.3)
torso = T(loft([tor(.95, .142, .10, .108), tor(1.03, .136, .10, .105), tor(1.10, .118, .092, .094), tor(1.20, .130, .103, .098, .012), tor(1.32, .172, .130, .112, .022), tor(1.43, .196, .132, .120, .02), tor(1.51, .165, .105, .11, .01), tor(1.57, .09, .078, .085), tor(1.62, .066, .06, .068)], smooth=50), 'leather', 1.2)
U.soft(torso, lambda c: {'hips': 1 - sm(.98, 1.09, c.z), 'spine': sm(.98, 1.09, c.z) * (1 - sm(1.13, 1.29, c.z)), 'chest': sm(1.13, 1.29, c.z)}); on = wrap_at([torso])
for i in range(3):      # the lacing down the jerkin
    z = 1.135 + .058 * i
    for s in (-1, 1): U.use('base', 'spine' if i < 2 else 'chest'); detail(leaf([on(-s * .26, z)[0], on(0, z + .018, .010)[0], on(s * .26, z + .036)[0]], [.003, .0075, .003], .6, (0, -1, 0), 0, 'mark', .3))
U.use('base', 'hips')
belt = T(loft([[on(2 * pi * i / 16, z, l)[0] for i in range(16)] for z, l in ((1.030, .0), (1.034, .014), (1.078, .014), (1.082, .0))], smooth=30), 'ink', .7)
T(move(plate([(-.042, .0), (-.030, .030), (.030, .030), (.042, 0), (.030, -.030), (-.030, -.030)], .02, crown=.014, smooth=20), (0, -.128, 1.056)), 'metal', .7)
for s, sd in ((-1, '_R'), (1, '_L')):
    U.use('base', 'thigh' + sd); leg(HIP[s], KNEE[s], FY[s] * .6)
    U.use('base', 'shin' + sd); boot(KNEE[s], ANK[s], FY[s] * .6, 1.04, top=-.10, flare=1.5); limb(KNEE[s] + V((0, 0, .05)), KNEE[s] - V((0, 0, .05)), [(0, .050), (1, .055)], 'ink', 10, .5)
    band(KNEE[s].lerp(ANK[s], .42), KNEE[s] - ANK[s], .060, .014, 'metal', .5)
    U.use('base', 'foot' + sd); shoe(ANK[s], FY[s], 1., .98, 'leather')
    sh, el, hn = SH[s], ELB[s], HND[s]; fc = hn + GR
    U.use('base', 'hand' + sd); fist(grip_frame(fc, (0, 0, 1) if s < 0 else (0, -.25, 1), el), s, 'leather', .98)
    U.use('base', 'arm' + sd); T(ball(.052, sh, (1, 1, 1), 8, 6), 'plate', .4); sleeve(sh, el, .066, .044, 'plate', .22, puff=1.08)
    U.use('base', 'fore' + sd); d = (el - hn).normalized(); T(ball(.043, el, (1, 1, 1), 8, 6), 'plate', .5)
    if s < 0:           # the bow arm's long bracer: a keeled guard with a point over the elbow
        limb(hn + d * .01, el + d * .02, [(0, .040), (.06, .046), (.40, .055), (.85, .066), (1, .056)], 'leather', 12, 1.1, .3, (s, -.5, .2), 40)
        leaf([hn + V((s * .046, -.012, .03)), hn.lerp(el, .5) + V((s * .060, -.02, 0)), el + V((s * .062, -.01, .02)), el + V((s * .050, .03, .14))], [.026, .034, .032, 0], .28, (s, -.35, 0), 7, 'metal', .8, 50)
        for t in (.16, .52): band(hn.lerp(el, t), d, (.047, .058)[t > .2], .010, 'ink', .3)
    else:
        sleeve(el, hn, .050, .040, 'plate', .2, puff=1.05); limb(hn + d * .0, el, [(0, .044), (.08, .050), (.42, .055), (.46, .048)], 'leather', 10, .9, .2, (s, -.5, 0), 30)

# ------------------------------------------------------------------ skirts of the gambeson, the long tab, the cloak in two tails
U.use('base', 'hips')
def skirt(u, v):
    a = u * 2 * pi; f = abs(S(a * 3)); r = mix(1.03, 1.42 + .22 * f, v ** .6); x, y = S(a) * .140 * r, -C(a) * (.106 if C(a) > 0 else .112) * r; q = V((x, y, 1.045 - (.235 + .085 * (1 - f)) * v)); rad = V((x, y, 0)).normalized()
    for s in (-1, 1):
        t = (HIP[s].z - q.z) / (HIP[s].z - KNEE[s].z); A = HIP[s].lerp(KNEE[s], t)
        for _ in range(20):
            if t > -.05 and (V((q.x, q.y, 0)) - V((A.x, A.y, 0))).length < .126 + .012 * f: q += rad * .008
    return q
o = sheet(skirt, 24, 2, .010, 'cloth', 'ink', 1.1, 55, True)
def skw(c): t = sm(1.03, .74, c.z) * .85; s = clamp(c.x / .10, -1, 1); side = t * (.35 + .65 * abs(s)); return {'hips': 1 - side, 'thigh_L': side * (s + 1) / 2, 'thigh_R': side * (1 - s) / 2}
U.soft(keep(o, 1.7), skw)
def panel(path, w0, w1, pt, fold=.02):
    P = spline(path, 41)
    def fn(u, v):
        a = u * 2 - 1; t = v * (1 - pt * abs(a)); i = min(int(t * 40), 39); c = P[i].lerp(P[i + 1], t * 40 - i); w = mix(w0, w1, t); return c + V((a * w, -fold * abs(S(a * 2.6)) * (.4 + t), 0))
    return fn
U.use('base', 'tab'); sheet(panel([(0, -.112, 1.045), (0, -.178, .92), (.0, -.205, .74), (.02, -.225, .50)], .080, .125, .30), 6, 5, .010, 'team', 'lining', 1.3, 45)
U.use('base', 'chest'); CP = spline([(0, .105, 1.55), (0, .19, 1.30), (0, .245, 1.00), (0, .30, .70), (0, .40, .34)], 61)
def cloak(u, v):        # two long points with a deep cut between them
    a = u * 2 - 1; L = 1 - .42 * (1 - abs(a)) ** 1.3 * (1 if abs(a) < .55 else .5) - .30 * max(0, abs(a) - .62) / .38; t = v * L * 60; i = min(int(t), 59); c = CP[i].lerp(CP[i + 1], t - i); t /= 60
    w = .20 + .20 * t + .06 * S(t * pi); f = abs(S(a * 2.5 * pi + .3)); return c + V((a * w, .125 * t ** .7 * (f - .5) * 1.4 - .13 * abs(a) ** 2.2 * (1 - t), -.04 * a * a * (1 - t)))
U.chain(sheet(cloak, 20, 8, .012, 'team', 'lining', 1.7, 38), 'cape', 'cape2')
def mantle(u, v):       # over the shoulders, in deep folds, cut in long points
    a = u * 2 * pi; z = [1.660, 1.610, 1.590, 1.500, 1.340]; rx = [.082, .150, .262, .345, .385]; ry = [.082, .112, .140, .172, .205]; j = v * 4; i = min(3, int(j)); q = lambda l: mix(l[i], l[i + 1], j - i)
    d = abs(((u * 9 + .5) % 1) * 2 - 1); p = 2.4; s, c = S(a), C(a); k = (abs(s) ** p + abs(c) ** p) ** (-1 / p) * (1 + .17 * (.45 - d) * sm(.25, 1, v)); zz = q(z) - .125 * (1 - d) * sm(.55, 1, v) + .02 * d * sm(.7, 1, v) - .05 * max(0, c) * v - (1 - abs(s)) * .045 * sm(.2, .6, v)
    return V((s * k * q(rx), -c * k * q(ry), zz))
o = sheet(mantle, 36, 5, .012, 'team', 'lining', 1.4, 38, True)
def armw(c): w = sm(.15, .32, abs(c.x)) * .55; return {'chest': 1 - w, 'arm_L' if c.x > 0 else 'arm_R': w}
U.soft(keep(o, 1.4), armw); off = lambda u, v, l: mantle(u, v) + (mantle(u, v) - V((0, 0, mantle(u, v).z))).normalized() * l
rs = []
for i in range(36):     # a cream line sewn along the hem
    u = i / 36; t = (mantle(u + .004, .84) - mantle(u - .004, .84)).normalized(); p = off(u, .85, .006); n = (mantle(u, .87) - mantle(u, .81)).normalized(); d = (p - V((0, 0, p.z))).normalized(); rs.append([p - n * .012, p + d * .006, p + n * .012, p - d * .012])
U.soft(keep(T(loft(rs, smooth=30, closed=True), 'mark', .25), 1.4), armw)
for i in range(9):      # pen strokes down the folds
    u = (i + .0) / 9 % 1; k = .30 + .16 * (i * 7 % 3) / 2; U.soft(leaf([off(u, v, .005) for v in (k, .62, .80)], [.001, .0085, .002], .5, (S(u * 2 * pi), -C(u * 2 * pi), .2), 0, 'ink', 0), armw)

# ------------------------------------------------------------------ the hood: a peak over the brow, a black hollow, a tail behind
U.use('base', 'head'); face(Matrix.Translation(HC), eyes='glow', shade=True, brow='hair', ears=False); T(loft([kr((0, -.005, 1.55), .058, .055, .06, 0, 10), kr((0, -.015, 1.66), .052, .052, .058, 0, 10)]), 'ink', .4)
HR = [(-.085, .112, .152, .205, .135), (-.030, .140, .182, .205, .060), (.055, .150, .190, .200, .015), (.135, .122, .172, .180, .0), (.195, .070, .115, .120, .0), (.232, .012, .020, .02, .0)]       # y, half width, up, down, peak
def hood(u, v):
    a = u * 2 * pi; j = v * 5; i = min(4, int(j)); y, w, up, dn, pk = (mix(HR[i][m], HR[i + 1][m], j - i) for m in range(5)); c = C(a); s = S(a); p = 1.7 if c > 0 else 2.4; k = (abs(s) ** p + abs(c) ** p) ** (-1 / p); e = math.exp(-((a + pi) % (2 * pi) - pi) ** 2 / .10)
    return HC + V((s * k * w, y + .045 - pk * e * 1.15 - .045 * max(0, -c) * (1 - v) + .02 * abs(s) * (1 - v), c * k * (up if c > 0 else dn) + e * pk * .10 + .02 - .05 * v * v))
hd = keep(sheet(hood, 20, 6, .014, 'field', 'ink', 1.5, 38, True, ref=HC + V((0, .05, -.01))), 1.6)
rs = []
for i in range(20):     # the turned edge of the hood
    p = hood(i / 20, 0); o_ = (p - HC - V((0, p.y - HC.y, 0))).normalized(); rs.append([p + o_ * .013 + V((0, .016, 0)), p + o_ * .010 + V((0, -.014, 0)), p - o_ * .014 + V((0, -.006, 0)), p - o_ * .006 + V((0, .018, 0))])
T(loft(rs, smooth=30, closed=True), 'lining', .7)
U.use('base', 'hood'); leaf([HC + V((0, .17, .07)), HC + V((0, .28, .03)), HC + V((.02, .37, -.09)), HC + V((.05, .40, -.27))], [.085, .070, .045, 0], .6, (0, .4, 1), 8, 'team', 1.2, 60)

# ------------------------------------------------------------------ quiver and lantern
U.use('base', 'chest'); ax = (QT - QB).normalized(); MQ = frame(QB, ax, (0, 1, 0)); Lq = (QT - QB).length
T(loft([[MQ @ q for q in kr((0, 0, z * Lq), r, r * .8, r * .8, 0, 10)] for z, r in ((-.02, .045), (.04, .068), (.75, .080), (.97, .092), (.98, .074), (.80, .05))], smooth=35), 'leather', 1.2)
for z, r in ((.22, .071), (.90, .088)): T(loft([[MQ @ q for q in kr((0, 0, z * Lq + h), r + e, (r + e) * .8, None, 0, 10)] for h, e in ((-.016, 0), (-.012, .010), (.012, .010), (.016, 0))], smooth=30), 'metal', .6)
for i, (x, y, l, tl) in enumerate(((-.040, .0, .15, -.22), (.0, .03, .23, .04), (.042, -.005, .17, .30), (.005, -.03, .13, -.05))):
    d = V((tl, 0, 1)).normalized(); b = V((x, y, Lq * .92)); T(tube([MQ @ b, MQ @ (b + d * (.07 + l))], [.010, .010], 5, 2), 'wood', .5)
    for q in ((1, .35, 0), (-.35, 1, 0)): n = V(q); leaf([MQ @ (b + d * (.05 + l * .35)), MQ @ (b + d * (.05 + l * .62)), MQ @ (b + d * (.08 + l * 1.05))], [.006, .036, .024], .14, MQ.to_3x3() @ n, 0, 'mark', .6)
U.use('base', 'chest'); T(ball(.036, (0, -.128, 1.535), (1, .5, 1), 6, 4, 0), 'metal', .7)
strap([on(a, z, .012)[0] for a, z in ((-.95, 1.47), (-.55, 1.38), (0, 1.27), (.50, 1.16), (.95, 1.08))], .024, (0, -1, .1), 'ink', .5)
U.use('base', 'hips'); T(tube([BRZ + V((-.055, .02, .25)), BRZ + V((0, 0, .20))], [.010, .010], 5, 2), 'iron', .4)
U.use('base', 'brazier')
Bz = lambda r, z, n=6: [BRZ + V((C(2 * pi * i / n + .5) * r, S(2 * pi * i / n + .5) * r, z)) for i in range(n)]
T(loft([Bz(.012, -.175), Bz(.050, -.150), Bz(.078, -.075), Bz(.084, .0), Bz(.070, .0), Bz(.055, -.03)], smooth=0), 'iron', 1.); T(loft([Bz(.088, -.010), Bz(.094, .004), Bz(.082, .018), Bz(.072, .004)], smooth=0, closed=True), 'metal', .6)
T(loft([Bz(.074, -.035), Bz(.060, .010), Bz(.012, .035)], smooth=0), 'glow', 0)
for i in range(3): a = 2 * pi * i / 3 + .5; b = V((C(a), S(a), 0)); leaf([BRZ + b * .080, BRZ + b * .075 + V((0, 0, .09)), BRZ + V((0, 0, .20))], [.010, .009, .006], 1., b, 0, 'iron', .5)
U.use('base', 'flame'); leaf([BRZ, BRZ + V((.012, 0, .045)), BRZ + V((-.004, 0, .12))], [.020, .034, 0], .8, (0, -1, 0), 0, 'el', .5)

# ------------------------------------------------------------------ the great bow, its string of two halves, the arrow
LINE = [(0., .06), (-.030, .20), (-.012, .40), (.055, .60), (.150, .78), (.235, .90), (BRACE, TIP), (.255, 1.05), (.165, 1.13)]; LW = [.034, .044, .042, .038, .032, .026, .022, .020, 0]
for s, b in ((1, 'limbU'), (-1, 'limbD')):
    U.use('base', b); keep(leaf([G + V((0, y, s * z)) for y, z in LINE], LW, .52, (1, 0, 0), 17, 'wood', 1.3, 60), 2)
    keep(leaf([G + V((0, y, s * z)) for y, z in ((.222, .872), (BRACE - .006, TIP), (.255, 1.055), (.150, 1.145))], [.034, .032, .026, 0], .75, (1, 0, 0), 9, 'metal', .8, 60), 1.5)
    for z0, y0, r in ((.27, -.028, .049), (.52, .026, .044)): leaf([G + V((0, y0 - .003, s * (z0 - .028))), G + V((0, y0 + .006, s * (z0 + .028)))], [r, r * .97], .70, (1, 0, 0), 0, 'ink', .4)
    U.use('base', 'strU' if s > 0 else 'strD'); T(tube([G + V((0, BRACE, s * TIP)), G + V((0, BRACE, 0))], [.0085, .0085], 5, 2), 'mark', .5)
U.use('base', 'bow'); T(tube([G + V((0, 0, -.11)), G, G + V((0, 0, .11))], [.028, .026, .028], 8, 4), 'leather', .7)
leaf([G + V((0, -.030, .07)), G + V((0, -.052, .115)), G + V((0, -.030, .165))], [.014, .024, .006], .8, (1, 0, 0), 0, 'glow', .5)
U.use('base', 'arrow'); T(tube([NOCK, NOCK + V((0, 0, .84))], [.011, .011], 6, 2), 'wood', .5)
for q in ((1, 0, 0), (0, 1, 0)): leaf([NOCK + V((0, 0, .02)), NOCK + V((0, 0, .06)), NOCK + V((0, 0, .20))], [.030, .038, .004], .14, q, 0, 'mark', .5)
leaf([NOCK + V((0, 0, .79)), NOCK + V((0, 0, .84)), NOCK + V((0, 0, .98))], [.012, .036, 0], .5, (1, 0, 0), 0, 'metal', .7)
U.use('base', 'fire'); T(loft([kr(NOCK + V((0, 0, .72)), .012, .012, None, 0, 6), kr(NOCK + V((0, 0, .77)), .030, .030, None, 0, 6), kr(NOCK + V((0, 0, .82)), .012, .012, None, 0, 6)], smooth=0), 'glow', .4)
for i in range(4): a = i * pi / 2 + .4; d = V((C(a), S(a), 0)); p = NOCK + V((0, 0, .80)); leaf([p, p + d * .045 + V((0, 0, -.05)), p + d * .055 + V((0, 0, -.18 - .05 * (i % 2)))], [.018, .024, 0], .5, d, 0, 'el', .6)

# ------------------------------------------------------------------ worn
U.use('W_0', 'head'); 
U.use('W_0', 'chest'); p = V((-.12, .20, 1.36)); d = V((-.25, .85, .45)).normalized(); T(tube([p - d * .05, p + d * .26], [.0085, .0085], 5, 2), 'leather', .6)
for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .15, p + d * .20, p + d * .29], [.004, .030, .022], .12, n, 0, 'fur', .5)
U.use('W_0', 'arm_L'); band(SH[1].lerp(ELB[1], .55), SH[1] - ELB[1], .069, .032, 'mark', .6); leaf([SH[1].lerp(ELB[1], .55) + V((.05, -.05, .0)), SH[1].lerp(ELB[1], .7) + V((.075, -.075, -.02)), SH[1].lerp(ELB[1], 1.) + V((.09, -.08, -.03))], [.012, .018, 0], .2, (0, -1, 0), 0, 'mark', .5)
U.use('W_0', 'limbU'); band(G + V((0, .05, .60)), (0, .3, 1), .044, .035, 'mark', .5)

# ------------------------------------------------------------------ the unit's own fire, and the element kits
for lv, ks in ((0, ((0, .19, .042), (2.1, .15, .034), (4.2, .13, .034))), (1, ((.6, .24, .050), (2.7, .30, .050), (4.8, .20, .04)))):
    U.use('E_Fire_%d' % lv, 'flame')
    for a, L, w in ks: d = V((S(a), -C(a), 0)); flame(BRZ + d * .028, d * .2 + UP, d.cross(UP), L, w, d)
    U.use('E_Fire_%d' % lv, 'fire')
    for i in range(2): d = V((0, 1, 0)) if i else V((1, 0, 0)); flame(NOCK + V((0, 0, .86)) + d * .01, -UP + d * .22, d, .34 + .16 * lv, .050, (1, .2, 0) if i else (0, 1, 0))
U.use('E_Fire_0', 'chest')
for x, L in ((-.03, .20), (.035, .16)): flame(MQ @ V((x, .015, Lq * .95)), ax + BK * .2, V((1, 0, 0)), L, .034, (0, -1, 0))
bow = [{'M': Matrix.Translation(G) @ Matrix.Diagonal((1.5, 1.5, .95 * s, 1)), 'bone': b, 'blade': False} for s, b in ((1, 'limbU'), (-1, 'limbD'))]
U.kit(crest={'at': HC + V((0, .045, .045)), 'k': (1, 1.12, 1.10)}, shoulders=[{'at': SH[s] + V((s * .035, .0, .055)), 's': s, 'k': .92, 'bone': b, 'first': s < 0} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      weapon=bow, sign={'at': (0, 0, .77), 'k': (.36, 1, .42), 'bone': 'tab', 'on': [F.groups['base'][[o['bone'] for o in F.groups['base']].index('tab')]]}, back={'at': (0, .17, 1.45), 'k': .92}, feet={})
BZ, BY = spline([p[1] for p in LINE], 40), spline([p[0] for p in LINE], 40)
def onbow(b, v):
    z = abs(v.z - G.z); i = min(range(40), key=lambda i: abs(BZ[i] - z)); return V((v.x, v.y + BY[i], v.z))
bend_kits(('limbU', 'limbD'), onbow)
U.finish()
