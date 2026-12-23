"""Clansman, Ink Legend: a wolf stood up on its hind legs with an axe. A whole pelt worn as it came off: the muzzle over his brow, ears up, the forelegs knotted on his bare chest, the
back and the tail behind him over a plaid in his side's colour; a pleated kilt, wrapped legs, storm paint on his arms, a small hide shield with the clan's tent on it. Bronze."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_orcs_ink import *
SH, ELB, HND = {s: V((s * .385, .015, 1.505)) for s in (-1, 1)}, {s: V((s * .485, .03, 1.19)) for s in (-1, 1)}, {s: V((s * .51, -.05, .925)) for s in (-1, 1)}
HIP, KNEE, ANK = {s: V((s * .15, 0, .90)) for s in (-1, 1)}, {s: V((s * .205, -.04, .50)) for s in (-1, 1)}, {s: V((s * .215, .035, .12)) for s in (-1, 1)}
AX, SD = HND[-1] + V((0, -.02, -.09)), HND[1] + V((0, -.02, -.09)); HC, HK = V((0, -.17, 1.735)), 1.18
U = InkUnit('clansman', {'hips': (0, 0, .93), 'spine': (0, 0, 1.05), 'chest': (0, 0, 1.26), 'head': (0, -.09, 1.59), 'jaw': (0, -.15, 1.69), 'hair': (0, -.22, 1.70), 'cloak': (0, .24, 1.52), 'arm_R': SH[-1], 'fore_R': ELB[-1], 'hand_R': HND[-1], 'axe': AX,
    'arm_L': SH[1], 'fore_L': ELB[1], 'hand_L': HND[1], 'shield': SD, 'tabard': (0, -.20, 1.0), 'tabardB': (0, .18, 1.0), 'thigh_R': HIP[-1], 'shin_R': KNEE[-1], 'foot_R': ANK[-1], 'thigh_L': HIP[1], 'shin_L': KNEE[1], 'foot_L': ANK[1]})
U.palette(skin=('#93a552', '#5a6c33', '#29331f'), skinD=SKIN['skinD'], hair=SKIN['hair'], own=('#c4b8a8', '#7f7268', '#33292c'), ownD=('#6a5f5c', '#443b3e', '#1f1a1f'))        # own, ownD: the wolf, its flanks and its black back
FY = {-1: -.24, 1: .24}

# ------------------------------------------------------------------ body: a wrestler, not a wall
U.use('base', 'chest')
def tor(z, y, rx, yf, yb, keel=0.): return kr((0, y, z), rx, yf, yb, keel, 16, 0, 2.3)
torso = T(loft([tor(.92, 0, .185, .14, .15), tor(1.03, -.005, .178, .145, .14), tor(1.14, -.01, .195, .165, .155, .01), tor(1.28, -.005, .255, .195, .185, .02), tor(1.41, .0, .325, .205, .215, .022), tor(1.52, .015, .325, .17, .225, .012), tor(1.61, .03, .235, .11, .19), tor(1.68, .03, .12, .06, .12)], smooth=46), 'skin', 1.3)
U.soft(torso, lambda c: {'hips': 1 - sm(.95, 1.07, c.z), 'spine': sm(.95, 1.07, c.z) * (1 - sm(1.12, 1.30, c.z)), 'chest': sm(1.12, 1.30, c.z)})
front = ray([torso]); T(loft([kr((0, -.02, 1.56), .15, .12, .12, 0, 10), kr((0, -.10, 1.66), .12, .11, .11, 0, 10), kr((0, -.14, 1.72), .09, .08, .09, 0, 10)], smooth=50), 'skinD', .7)
for s in (-1, 1):
    leaf([front((s * .012, 0, 1.415)) + V((0, .022, 0)), front((s * .125, 0, 1.425)) + V((0, .006, 0)), front((s * .25, 0, 1.475)) + V((0, .022, 0))], [.060, .088, .036], .40, (s * .18, -1, .05), 5, 'skin', .8, 40)
    line(front, [(s * .008, 0, 1.335), (s * .11, 0, 1.320), (s * .20, 0, 1.345), (s * .27, 0, 1.40)], [.003, .015, .012, 0], 7); line(front, [(s * .155, 0, 1.24), (s * .14, 0, 1.13), (s * .16, 0, 1.05)], [0, .010, 0], 5)
    for j in (0, 1): line(front, [(s * .008, 0, 1.235 - .078 * j), (s * .055, 0, 1.228 - .078 * j), (s * .10, 0, 1.24 - .078 * j)], [.002, .009, 0], 4)
line(front, [(0, 0, 1.46), (0, 0, 1.28), (0, 0, 1.08)], [0, .010, 0], 5)
f_ = ray(list(F.groups['base']), (0, 1, 0), .024); P = [(.27, 0, 1.56), (.16, 0, 1.44), (.03, 0, 1.31), (-.09, 0, 1.18), (-.17, 0, 1.06)]       # the plaid across his chest
line(f_, P, [.075, .078, .072, .068, .062], 9, 'field', .8, (.1, -1, 0), .16, False)

# ------------------------------------------------------------------ head: his own face under the wolf's
HM = place(HC, HK, (.03, 0, 0)); A = lambda o: on(HM, o)
orc_head(U, HM, tusk=1.12, ears=0, brow=.90, chin=1.02); U.use('base', 'head')
WS = [(.265, -.02, .100, .125, .16), (.150, .030, .165, .170, .17), (.030, .060, .172, .158, .14), (-.070, .085, .146, .122, .050), (-.135, .115, .092, .072, .030), (-.220, .112, .058, .050, .026), (-.300, .098, .044, .036, .022), (-.330, .088, .022, .018, .014)]
rs = []
for y, zc, w, h, lo in WS:
    r = []
    for i in range(14): a = 2 * pi * i / 14; c_, s_ = C(a), S(a); q = (abs(s_) ** 2.3 + abs(c_) ** 2.3) ** (-1 / 2.3); r.append(V((s_ * q * w, y, zc + c_ * q * (h if c_ > 0 else lo) + (.012 if i == 0 else 0))))
    rs.append(r)
wolf = A(keep(T(loft(rs, smooth=38), 'own', 1.3, back=('ink', lambda p: p.normal.z < -.75)), 1.8))
A(leaf([(0, -.325, .110), (0, -.215, .166), (0, -.135, .192), (0, -.060, .214), (0, .040, .224), (0, .160, .205), (0, .270, .110)], [.012, .024, .030, .066, .090, .100, .050], .22, (0, -.1, 1), 0, 'ownD', .7, 40))        # the black stripe down its nose and skull
A(T(ball(.024, (0, -.330, .100), (1.15, .8, .85), 6, 4), 'ink', .5))
for s in (-1, 1):
    A(leaf([(s * .060, -.165, .142), (s * .088, -.120, .158), (s * .128, -.068, .186)], [.006, .017, 0], .5, (s * .7, -.6, .6), 0, 'ink', 0)); A(leaf([(s * .070, -.158, .150), (s * .092, -.122, .160), (s * .114, -.090, .174)], [.002, .0065, 0], .5, (s * .75, -.7, .6), 0, 'glow', 0))
    e = [V((s * .092, .030, .185)), V((s * .135, .022, .260)), V((s * .150, .050, .395))]
    A(keep(leaf([e[0], e[1], e[2]], [.056, .062, 0], .30, (s * .25, -1, .1), 0, 'ownD', 1.1, 20), 2)); A(leaf([e[0] + V((0, -.022, .012)), e[1] + V((0, -.024, .0)), e[2] + V((0, -.012, -.055))], [.026, .034, 0], .22, (s * .25, -1, .1), 0, 'ink', .3))
    A(leaf([(s * .040, -.292, .086), (s * .044, -.306, .045), (s * .040, -.296, -.002)], [.015, .013, 0], .7, (s * .4, -1, 0), 0, 'bone', .7))        # its fangs over his brow
    for j in range(3): detail(A(leaf([(s * (.050 + .013 * j), -.245 + .045 * j, .092), (s * (.052 + .013 * j), -.248 + .045 * j, .056)], [.012, 0], .7, (s, -.4, 0), 0, 'bone', .4)))
    for j, (y, z_, L) in enumerate(((-.075, .055, .20), (.010, .010, .26), (.100, -.030, .28))):       # its cheeks fall beside his
        b = V((s * (.142 + .012 * j), y, z_)); A(leaf([b, b + V((s * .040, -.012, -L * .40)), b + V((s * .012, -.020, -L))], [.045, .058, 0], .34, (s, -.5, .1), 5, 'own' if j != 1 else 'ownD', .9, 50))
U.use('base', 'hair')
for s in (-1, 1):       # two plaits with copper beads
    b = HM @ V((s * .118, -.110, -.070)); P = [b, b + V((s * .025, -.020, -.10)), b + V((s * .030, -.010, -.21)), b + V((s * .020, -.005, -.33))]
    T(tube(P, [.030, .036, .028, 0], 5, 7, smooth=20), 'hair', .8); T(tube([P[2] + V((0, 0, .016)), P[2] - V((0, 0, .022))], [.036, .034], 6, 2), 'metal', .5)

# ------------------------------------------------------------------ arms: bare, painted, wrapped
GD = {-1: (-.42, -.88, -.12), 1: (-.74, -.64, .20)}
for s, sd in ((-1, '_R'), (1, '_L')):
    sh, el, hn = SH[s], ELB[s], HND[s]; d = (hn - el).normalized(); fp = AX if s < 0 else SD
    U.use('base', 'arm' + sd); T(ball(.095, sh + V((-s * .04, 0, -.01)), (1, 1, 1.1), 8, 6), 'ink', 0); arm_up(sh, el, .118, s, sh_ball=1.12)
    U.use('base', 'fore' + sd); arm_low(el, hn, .108, s)
    U.use('base', 'hand' + sd); orc_fist(grip_frame(fp, GD[s], hn + (hn - fp) * 2), s, 1.48, bar=.026)
    U.use('base', 'fore' + sd); limb(el.lerp(hn, .34), el.lerp(hn, .97), [(0, .112), (.08, .122), (.5, .108), (.93, .080), (1, .088)], 'hide', 9, 1., .24, (s * .85, -.35, 0), 45); straps(el, hn, .126, .088, 3, .013, 'leather', .30, .46, .90)
    U.use('base', 'arm' + sd); X = V((s * .8, -.6, 0)).normalized(); a, b = sh.lerp(el, .30), sh.lerp(el, .86); n_ = X.cross(UP)
    leaf([a + X * .134 + n_ * .03, a.lerp(b, .38) + X * .128 - n_ * .035, a.lerp(b, .46) + X * .124 + n_ * .030, b + X * .116 - n_ * .010], [.010, .024, .022, 0], .4, X, 0, 'glow', 0)     # a bolt of paint in his element's colour
for s, sd in ((-1, '_R'), (1, '_L')):       # the plaid drawn over both shoulders
    U.use('base', 'arm' + sd); sh = SH[s] + V((-s * .015, 0, .01))
    keep(slabplate(sh, s, .172, .165, .07, -.75, 1.45, 'team', 'team', 8, 4, 0, .008, .30, 1.3, .015, 21 + s) and F.new[-2], 1.6)
U.use('base', 'arm_R'); a = SH[-1].lerp(ELB[-1], .74); d = (ELB[-1] - SH[-1]).normalized(); T(tube([a - d * .034, a + d * .034], [.122, .114], 9, 2), 'field', .8)
for L, y in ((.20, .03), (.15, -.02)): b = a + V((-.10, .05 + y, 0)); leaf([b, b + V((-.045, .03 + y * .3, -L * .5)), b + V((-.035, .045 + y, -L))], [.020, .032, 0], .16, (-1, .3, .2), 0, 'team', .7)

# ------------------------------------------------------------------ legs: shaggy to the knee
for s, sd in ((-1, '_R'), (1, '_L')):
    hp, kn, an = HIP[s], KNEE[s], ANK[s]; D = V((S(FY[s]), -C(FY[s]), 0))
    U.use('base', 'thigh' + sd); limb(hp + V((0, .005, .06)), kn - V((0, 0, .02)), [(0, .050), (.12, .080), (.34, .112), (.62, .114), (.88, .088), (1, .072)], 'skin', 9, 1.2, .20, D)
    U.use('base', 'shin' + sd); boot(kn, an, FY[s], .98, cuff=0, pal='ownD')
    for j in range(8): a = 2 * pi * j / 8 + .2; q = V((S(a), -C(a), 0)); b = kn - V((0, 0, .055)) + q * .075; l = .24 + .05 * (j % 2); leaf([b + V((0, 0, .02)), b + q * .035 - V((0, 0, l * .45)), b + q * .012 - V((0, 0, l))], [.036, .048, 0], .4, q + V((0, 0, .3)), 5, 'own', .8, 50)
    straps(kn, an, .108, .092, 2, .014, 'leather', .30, .42, .72, .6); U.use('base', 'foot' + sd); foot(an, FY[s], 1.0, 'leather', h=.125, ln=1.06)

# ------------------------------------------------------------------ the kilt, a belt, the sporran
U.use('base', 'hips')
def kilt(u, v):
    a = u * 2 * pi; f = abs(S(a * 6.5)); r = mix(1.03, 1.50 + .12 * f, v ** .7); x, y = S(a) * .195 * r, -C(a) * (.152 if C(a) > 0 else .160) * r; q = V((x, y, 1.0 - (.385 + .035 * (1 - f)) * v)); rad = V((x, y, 0)).normalized()
    for s in (-1, 1):
        t = (HIP[s].z - q.z) / (HIP[s].z - KNEE[s].z); K_ = HIP[s].lerp(KNEE[s], t)
        for _ in range(20):
            if t > -.05 and (V((q.x, q.y, 0)) - V((K_.x, K_.y, 0))).length < .172 + .012 * f: q += rad * .008
    return q
o = sheet(kilt, 26, 3, .012, 'team', 'lining', 1.3, 60, True)
def kw_(c): t = sm(.98, .68, c.z) * .88; s = clamp(c.x / .13, -1, 1); side = t * (.35 + .65 * abs(s)); return {'hips': 1 - side, 'thigh_L': side * (s + 1) / 2, 'thigh_R': side * (1 - s) / 2}
U.soft(o, kw_)
def bl(z, k): return kr((0, -.004, z), .202 * k, .162 * k, .165 * k, 0, 16, 0, 2.3)
T(loft([bl(.965, .97), bl(.975, 1.08), bl(1.035, 1.08), bl(1.045, .98)], smooth=30), 'leather', .9); T(move(plate([(-.055, 0), (-.03, .048), (.03, .048), (.055, 0), (0, -.060)], .024, crown=.016, smooth=20), (0, -.185, 1.005)), 'metal', .7)
for a in (1.15, -1.25): skull(place((S(a) * .235, -C(a) * .19, .93), .78, (0, 0, a)))
U.use('base', 'tabard')
for x, L, w, pal in ((-.05, .30, .044, 'own'), (.05, .31, .044, 'own'), (0, .39, .052, 'ownD')): b = V((x, -.198 - (.02 if x == 0 else 0), .975)); leaf([b, b + V((x * .3, -.052, -L * .45)), b + V((x * .15, -.060, -L))], [w * .7, w, 0], .38, (x * 4, -1, .1), 6, pal, .9, 50)

# ------------------------------------------------------------------ the plaid down his back, the wolf over it
U.use('base', 'cloak'); cw = lambda c: (lambda t: {'chest': 1 - t, 'cloak': t})(sm(1.52, 1.30, c.z) * sm(.12, .22, c.y))
pl = cloth([(0, .17, 1.60), (0, .245, 1.46), (0, .29, 1.18), (0, .33, .86), (0, .40, .52)], lambda t: .30 + .06 * t, 16, 8, .055, .20, 6.2, 'team', 1.6, (0, 1, 0), .02, 5, .012, -.06, .07); U.soft(pl, cw)
PT = [(0, .20, 1.64), (0, .315, 1.48), (0, .375, 1.22), (0, .405, .98), (0, .43, .80)]; pw = lambda t: .215 - .06 * t
pt = cloth(PT, pw, 12, 6, .018, .34, 3.0, 'own', 1.6, (0, 1, 0), .05, 9, .016, -.10, .10); U.soft(pt, cw)
Q = spline(PT, 31)
for r, (t0, n, L) in enumerate(((.12, 5, .22), (.36, 4, .22), (.60, 3, .21))):      # tufts down it, dark along the spine
    for i in range(n):
        x = (i - (n - 1) / 2) / max(1, (n - 1) / 2) * (pw(t0) * .74); b = Q[int(t0 * 30)] + V((x, .062 - .10 * (x / .3) ** 2, 0)); mid = abs(x) < .09
        o = leaf([b - V((0, .012, -.03)), b + V((x * .15, .058, -L * .35)), b + V((x * .25, .040, -L))], [.050, .064, 0], .42, (x * 1.2, 1, .4), 5, 'ownD' if mid else 'own', .8, 60); U.soft(o, cw)
o = leaf([Q[27] + V((0, .03, 0)), Q[30] + V((.01, .09, -.10)), Q[30] + V((.04, .12, -.27)), Q[30] + V((.08, .10, -.46))], [.040, .072, .066, 0], .8, (0, 1, 0), 8, 'ownD', 1.1, 60)          # its tail
U.use('base', 'chest')
for i in range(11):     # the mane round his neck
    a = (i / 10 * 2 - 1) * 2.35; d = V((S(a), C(a), 0)); b = V((S(a) * .175, .02 + C(a) * .125, 1.625)); l = .155 + .04 * (i % 2) + .015 * abs(S(a)); leaf([b, b + d * l * .45 + V((0, 0, .035)), b + d * l * .95 - V((0, 0, .035)), b + d * l * 1.12 - V((0, 0, .15))], [.050, .072, .054, 0], .42, d + V((0, 0, .9)), 5, 'own' if i % 2 else 'ownD', .9, 60)
for s in (-1, 1):       # its forelegs hang down his chest
    p0 = V((s * .235, -.10, 1.60)); P = [p0, front((s * .20, 0, 1.50)) - V((0, .045, 0)), front((s * .13, 0, 1.37)) - V((0, .040, 0)), front((s * .125, 0, 1.25)) - V((0, .035, 0))]
    leaf(P, [.050, .046, .034, .042], .45, (s * .2, -1, .2), 7, 'own', .9, 50)
    for j in (-1, 0, 1): q = P[3] + V((j * .022, -.010, -.004)); detail(leaf([q, q + V((j * .006, -.008, -.050))], [.013, 0], .8, (0, -1, 0), 0, 'ink', .3))

# ------------------------------------------------------------------ the axe: a hooked hand axe wound with copper. Local x runs to the edge
CM = Matrix((V((0, -1, 0)), V((1, 0, 0)), V((0, 0, 1)))).transposed().to_4x4(); CM.translation = AX; W = lambda o: on(CM, o); HZ = .50
U.use('base', 'axe'); W(T(tube([(.015, 0, -.24), (-.012, 0, -.02), (.010, 0, .26), (.0, 0, .66)], [.024, .031, .029, .026], 7, 7), 'wood', .8)); W(spike((.015, 0, -.22), (0, 0, -1), .12, .034, 'metal', .7)); W(T(tube([(-.010, 0, -.075), (-.008, 0, .075)], [.037, .037], 7, 2), 'leather', .4))
for zz in (.17, .225, .28): detail(W(T(tube([(.006, 0, zz - .013), (.006, 0, zz + .013)], [.040, .040], 7, 2), 'metal', .4)))
W(T(plate([(-.055, HZ + .095), (.06, HZ + .10), (.17, HZ + .155), (.305, HZ + .30), (.365, HZ + .12), (.36, HZ - .08), (.29, HZ - .24), (.18, HZ - .33), (.185, HZ - .16), (.09, HZ - .085), (-.055, HZ - .09)], .046, smooth=20), 'iron', 1.4))
W(T(plate([(.265, HZ + .28), (.315, HZ + .405), (.415, HZ + .15), (.415, HZ - .09), (.335, HZ - .27), (.165, HZ - .42), (.215, HZ - .30), (.295, HZ - .18), (.335, HZ - .04), (.335, HZ + .12)], .022, smooth=20), 'steel', 1.1))
W(T(plate([(-.075, HZ + .12), (.055, HZ + .125), (.07, HZ), (.055, HZ - .115), (-.075, HZ - .115)], .076, smooth=20), 'metal', .8)); W(spike((-.05, 0, HZ + .01), (-1, 0, .25), .19, .044, 'steel', .8, (0, 0, .03), 5, 20))
for y in (-1, 1): W(leaf([(.20, y * .026, HZ + .17), (.155, y * .026, HZ + .02), (.225, y * .026, HZ + .03), (.215, y * .026, HZ - .18)], [.006, .024, .022, 0], .4, (0, y, 0), 0, 'glow', 0))
for L, x, pal in ((.22, .05, 'mark'), (.17, .10, 'ownD')): W(leaf([(.0, .02, .10), (-.05 - x * .3, .03, .10 - L * .5), (-.03 - x, .04, .10 - L)], [.006, .026, 0], .14, (0, 1, 0), 5, pal, .5))

# ------------------------------------------------------------------ the shield: hide laced on a bent hoop. Local x across, z up, faces -y
SM_ = Matrix.Translation(SD + V((0, -.085, .02))); G = lambda o: on(SM_, o); R_ = .355; U.use('base', 'shield'); n_ = 14
RR_ = [R_ * (1 + (.045, -.03, .02, .05, -.02, .01, -.04, .035, -.01, .04, -.035, .02, .05, -.025)[i]) for i in range(n_)]; dome = lambda r: -.075 + .55 * r * r
pt_ = lambda i, k: V((S(2 * pi * i / n_) * RR_[i % n_] * k, dome(RR_[i % n_] * k), C(2 * pi * i / n_) * RR_[i % n_] * k))
face = G(keep(T(loft([[pt_(i, k) for i in range(n_)] for k in (1., .66, .32, .02)] , (False, True), 40), 'field', 1.5), 2)); G(T(loft([[pt_(i, k) + V((0, .016, 0)) for i in range(n_)] for k in (1., .5, .02)], (False, True), 40), 'hide', 0))
rs = []
for i in range(n_): p = pt_(i, 1.); o_ = V((p.x, 0, p.z)).normalized(); rs.append([p + o_ * .030 + V((0, .006, 0)), p + V((0, -.030, 0)), p - o_ * .030 + V((0, -.006, 0)), p + V((0, .026, 0))])
G(T(loft(rs, smooth=30, closed=True), 'metal', 1.2))
for i in range(0, n_, 2): p, q = pt_(i, .84), pt_(i, 1.07); detail(G(T(tube([p + V((0, -.010, 0)), pt_(i, .98) + V((0, -.034, 0)), q + V((0, .004, 0))], [.012, .014, .012], 5, 4), 'leather', .4)))
for s in (-1, 1): G(leaf([(s * x, dome((x * x + z_ * z_) ** .5) - .010, z_) for x, z_ in ((-.035, .285), (.045, .195), (.125, .070), (.205, -.080), (.235, -.155))], [.010, .017, .019, .017, 0], .5, (0, -1, 0), 0, 'mark', .3))         # the clan's tent
G(T(tube([(0, .05, .15), (0, .085, 0), (0, .05, -.15)], [.020, .024, .020], 6, 5), 'leather', .5))
for x, L, pal in ((-.12, .20, 'mark'), (-.055, .25, 'ownD'), (.10, .22, 'mark')): b = V((x, -.012, -(R_ ** 2 - x * x) ** .5 + .01)); G(leaf([b, b + V((x * .15, -.012, -L * .5)), b + V((x * .30, .0, -L))], [.006, .032, 0], .14, (0, -1, 0), 5, pal, .6))

# ------------------------------------------------------------------ worn: arrows in the shield, a crack, a rag on the leg
U.use('W_0', 'shield')
for x, z_, r in ((-.13, .10, .5), (.16, -.05, -.4)):
    p = V((x, dome((x * x + z_ * z_) ** .5), z_)); d = V((r * .4, -1, .3)).normalized(); G(T(tube([p - d * .02, p + d * .30], [.0095, .0095], 5, 2), 'wood', .6))
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); G(leaf([p + d * .18, p + d * .23, p + d * .33], [.004, .030, .022], .12, n, 0, 'fur', .5))
G(leaf([(x, dome((x * x + z_ * z_) ** .5) - .008, z_) for x, z_ in ((.26, .22), (.18, .14), (.20, .08), (.09, .01))], [.004, .013, .010, 0], .5, (0, -1, 0), 0, 'ink', 0))
U.use('W_0', 'thigh_L'); straps(HIP[1], KNEE[1], .118, .106, 2, .030, 'mark', .2, .66, .82)

# ------------------------------------------------------------------ elements; his own: sparks from the wolf's ears and the axe's horn
edge = lambda i: (SM_ @ pt_(i, 1.03), V((S(2 * pi * i / n_), 0, C(2 * pi * i / n_))), 1.05)
U.kit(crest={'at': HM @ V((0, .045, .085)), 'k': HK * 1.0, 'rot': (-.05, 0, 0)}, shoulders=[{'at': SH[s] + V((s * .085, .03, .150)), 's': s, 'k': .98, 'bone': b} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      weapon={'M': CM @ Matrix.Translation((.0, 0, .06)) @ Matrix.Diagonal((1.25, 1.6, .52, 1)), 'bone': 'axe', 'blade': False}, sign={'M': SM_ @ Matrix.Translation((0, 0, -.080)) @ Matrix.Diagonal((.54, .54, .54, 1)), 'bone': 'shield', 'on': [face]}, rim={'bone': 'shield', 'points': [edge(i) for i in (1, 4, 6, 11, 13)]},
      back={'at': (0, .26, 1.50), 'k': 1.0}, feet={'k': 1.05})
U.use('E_Storm_1', 'head')
for s in (-1, 1): A(bolt((s * .148, .045, .36), (s * .5, .1, 1), (-s, 0, .3), .24, .030, (s * .2, -1, 0), 2, .20))
U.use('E_Storm_2', 'axe'); W(bolt((.31, 0, HZ + .34), (.35, 0, 1), (1, 0, 0), .46, .040, (0, -1, 0), 3, .16)); W(bolt((.36, 0, HZ - .05), (1, 0, .25), (0, 0, 1), .34, .034, (0, -1, 0), 2, .18)); W(bolt((.20, 0, HZ - .36), (.4, 0, -1), (1, 0, 0), .30, .032, (0, -1, 0), 2, .18))
def act_die(u):     # the old fall, but the shield arm drops to the ground at the end instead of holding the shield up
    U.old['act_die'](u); scn = u.scn; pb = u.ao.pose.bones; upd = bpy.context.view_layer.update
    for f in (20, 23, 27, 46):
        scn.frame_set(f); upd(); a, h, sd = pb['arm_L'], pb['hand_L'], pb['shield']; A0, H0 = a.matrix.translation.copy(), h.matrix.translation.copy(); d = H0 - A0; L = d.length; drop = clamp(A0.z - .15, -L * .8, L * .8)
        w = V((d.x, d.y, 0)).normalized() * (L * L - drop * drop) ** .5 - V((0, 0, drop)); q = d.rotation_difference(w); e0, s0 = a.rotation_euler.copy(), sd.rotation_euler.copy(); flat = Matrix.Rotation(-pi / 2, 3, 'X') @ Matrix.Rotation(.5, 3, 'Z')
        a.matrix = Matrix.Translation(A0) @ (q.to_matrix() @ a.matrix.to_3x3()).to_4x4(); upd(); e = a.rotation_euler.copy(); e.make_compatible(e0); a.rotation_euler = e; a.location = (0, 0, 0); a.keyframe_insert('rotation_euler', frame=f); upd()
        sd.matrix = Matrix.Translation(sd.matrix.translation) @ flat.to_4x4(); upd(); e = sd.rotation_euler.copy(); e.make_compatible(s0); sd.rotation_euler = e; sd.location = (0, 0, 0); sd.keyframe_insert('rotation_euler', frame=f); upd()
U.finish(actions=[(n, U.old['act_' + n], n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability')] + [('die', act_die, False)])
grips(U, 'hand_R', 'axe'); grips(U, 'hand_L', 'shield')
