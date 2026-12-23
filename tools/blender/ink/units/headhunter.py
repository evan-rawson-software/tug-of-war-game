"""Headhunter, Ink Legend: a horned skull stalking under a ragged hood. The lean one among the orcs: long arms, a narrow waist, a beast's skull for a face, a cowl and a torn
cloak in his side's colour, the heads he has taken at his belt, and the great bone bow. Silver: two layers, points, a long cloak."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_orcs_ink import *
SH, ELB, HND = {s: V((s * .315, .015, 1.485)) for s in (-1, 1)}, {s: V((s * .395, .04, 1.18)) for s in (-1, 1)}, {s: V((s * .39, -.03, .885)) for s in (-1, 1)}
HIP, KNEE, ANK = {s: V((s * .125, 0, .92)) for s in (-1, 1)}, {s: V((s * .175, -.045, .52)) for s in (-1, 1)}, {s: V((s * .185, .035, .11)) for s in (-1, 1)}
GR = V((0, -.01, -.085)); G = HND[-1] + GR; NK = HND[1] + GR; BR, TIP = .27, .92; HC, HK = V((0, -.17, 1.70)), 1.16
def bones(B):
    new = {'hips': (0, 0, .95), 'spine': (0, .01, 1.07), 'chest': (0, .02, 1.28), 'head': (0, -.05, 1.56), 'arm_R': SH[-1], 'fore_R': ELB[-1], 'hand_R': HND[-1], 'arm_L': SH[1], 'fore_L': ELB[1], 'hand_L': HND[1],
           'bow': G, 'limbU': G, 'limbD': G, 'strU': G + V((0, BR, TIP)), 'strD': G + V((0, BR, -TIP)), 'arrow': NK, 'thigh_R': HIP[-1], 'shin_R': KNEE[-1], 'foot_R': ANK[-1], 'thigh_L': HIP[1], 'shin_L': KNEE[1], 'foot_L': ANK[1],
           'flap': (0, -.16, 1.0), 'flapB': (0, .15, 1.0), 'plume': (0, .02, 1.88), 'hang_L': (.40, .01, 1.42)}
    out = {k: (p, tuple(new.get(k, h))) for k, (p, h) in B.items()}; out['cape'] = ('chest', (0, .20, 1.36)); out['cape2'] = ('cape', (0, .27, .92)); return out
U = InkUnit('headhunter', bones)
U.palette(skin=('#86994d', '#4e6031', '#232c1f'), skinD=SKIN['skinD'], hair=SKIN['hair'])
o_ = U.old; hang = o_['hang']; _cl = o_['CLOTH']       # the old clips read these places: the hands, the cheek he draws to, the quiver's mouth
QT, QB = V((.20, .30, 1.62)), V((-.06, .28, 1.02))
o_.update(HAND_R=HND[-1], HAND_L=HND[1], G=G, NOCK=NK, MID=G + V((0, BR, 0)), QTOP=QT, QBOT=QB, ANCHOR=V((.09, -.26, 1.60)), CLOTH=lambda: _cl() + [hang('cape', (0, .12, -1), .5, k=.26, damp=.28, grav=.45), hang('cape2', (0, .15, -1), .5, k=.20, damp=.24, grav=.40)])
FY = {-1: -.22, 1: .22}

# ------------------------------------------------------------------ body: lean and stooped
U.use('base', 'chest')
def tor(z, y, rx, yf, yb, keel=0.): return kr((0, y, z), rx, yf, yb, keel, 16, 0, 2.3)
torso = T(loft([tor(.93, 0, .150, .115, .125), tor(1.04, .0, .132, .110, .110), tor(1.14, .0, .150, .125, .125, .01), tor(1.28, .0, .205, .155, .155, .02), tor(1.41, .01, .255, .165, .175, .022), tor(1.50, .02, .245, .135, .180, .01), tor(1.58, .03, .155, .085, .150), tor(1.64, .03, .08, .05, .10)], smooth=46), 'skin', 1.2)
U.soft(torso, lambda c: {'hips': 1 - sm(.96, 1.08, c.z), 'spine': sm(.96, 1.08, c.z) * (1 - sm(1.12, 1.30, c.z)), 'chest': sm(1.12, 1.30, c.z)})
front = ray([torso])
T(loft([kr((0, -.02, 1.54), .10, .09, .08, 0, 10), kr((0, -.10, 1.62), .08, .08, .08, 0, 10), kr((0, -.14, 1.68), .06, .06, .06, 0, 10)], smooth=50), 'ink', .6)
for s in (-1, 1):
    leaf([front((s * .012, 0, 1.40)) + V((0, .02, 0)), front((s * .10, 0, 1.41)) + V((0, .006, 0)), front((s * .20, 0, 1.45)) + V((0, .02, 0))], [.045, .068, .03], .38, (s * .2, -1, .05), 4, 'skin', .7, 40)
    line(front, [(s * .008, 0, 1.335), (s * .09, 0, 1.325), (s * .19, 0, 1.37)], [.003, .013, 0], 5)
    for j in range(3): line(front, [(s * (.10 - .01 * j), 0, 1.275 - .055 * j), (s * (.145 - .012 * j), 0, 1.255 - .055 * j), (s * (.185 - .02 * j), 0, 1.275 - .055 * j)], [0, .010, 0], 4)      # his ribs
line(front, [(0, 0, 1.44), (0, 0, 1.24), (0, 0, 1.06)], [0, .010, 0], 5)

# ------------------------------------------------------------------ the head: his own jaw under a beast's skull, a cowl over both
HM = place(HC, HK, (.12, 0, 0)); A = lambda o: on(HM, o)
orc_head(U, HM, 'head', 'head', tusk=1.0, nose=False, ears=0, eyes='ink', face=False, chin=.96, wide=.94)
U.use('base', 'head')
PM = [((0, -.030, .158), .040, .020), ((0, -.105, .125), .086, .036), ((0, -.150, .055), .112, .050), ((0, -.196, -.015), .068, .044), ((0, -.248, -.078), .044, .036), ((0, -.300, -.150), .010, .010)]
def sec(i):
    c, w, h = PM[i]; c = V(c); t = (V(PM[min(i + 1, 5)][0]) - V(PM[max(i - 1, 0)][0])).normalized(); n = XX.cross(t).normalized(); n = n if n.y < 0 else -n
    return [c + n * h, c + XX * w * .55 + n * h * .55, c + XX * w - n * .004, c + XX * w * .8 - n * .035, c - XX * w * .8 - n * .035, c - XX * w - n * .004, c - XX * w * .55 + n * h * .55]
mask = A(keep(T(loft([sec(i) for i in range(6)], smooth=24), 'bone', 1.2), 2))
for s in (-1, 1):
    A(leaf([(s * .022, -.184, .062), (s * .064, -.172, .064), (s * .110, -.128, .082)], [.012, .030, .004], .5, (s * .55, -1, .5), 0, 'ink', 0)); A(leaf([(s * .034, -.200, .060), (s * .064, -.190, .064), (s * .094, -.162, .078)], [.004, .013, .001], .5, (s * .55, -1, .5), 0, 'glow', 0))
    A(leaf([(s * .018, -.250, -.050), (s * .024, -.278, -.092)], [.011, .003], .5, (s * .7, -1, .6), 0, 'ink', 0))       # the nose holes
    A(leaf([(s * .055, -.160, .020), (s * .125, -.105, .022), (s * .150, -.035, .050)], [.030, .032, 0], .4, (s * .8, -1, .2), 0, 'bone', .7))        # the cheekbones run back to a point
    for j in range(3): detail(A(leaf([(s * (.060 - .012 * j), -.180 - .030 * j, -.020 - .034 * j), (s * (.062 - .012 * j), -.186 - .030 * j, -.074 - .030 * j)], [.012, 0], .7, (s, -.6, 0), 0, 'bone', .4)))
    A(T(tube([(s * .070, -.085, .115), (s * .150, -.055, .175), (s * .225, .020, .235), (s * .250, .120, .330), (s * .205, .190, .430)], [.034, .035, .028, .018, 0], 6, 9, smooth=40), 'bone', 1.))      # the horns
    for t_, r in ((.150, .040), (.200, .034)): detail(A(T(tube([(s * (t_ - .010), -.058 + (t_ - .15) * 1.4, t_ * .82 + .045), (s * (t_ + .010), -.040 + (t_ - .15) * 1.4, t_ * .82 + .066)], [r, r], 6, 2), 'leather', .4)))
A(leaf([(0, -.182, .122), (.014, -.196, .085), (-.004, -.232, .035)], [.004, .009, 0], .5, (0, -1, .6), 0, 'ink', 0))
def cowl(u, v):
    th = (u * 2 - 1) * 2.25; R = [.150, .176, .178, .150, .085, .012]; cz = [.0, .005, .0, -.03, -.085, -.15]; yy = [-.095, -.02, .07, .16, .235, .31]; j = v * 5; i = min(4, int(j)); q = lambda a: mix(a[i], a[i + 1], j - i)
    r = q(R); c = C(th); lo = 1.55 if c < 0 else 1.; return V((S(th) * r * (.98 + .12 * (c < 0)), q(yy) - .045 * max(0, c) * (1 - v) + .05 * (c < 0) * -c * (1 - v), q(cz) + c * r * lo + .018 * max(0, 1 - abs(th) * 4) * (1 - v)))
keep(A(sheet(cowl, 12, 5, .012, 'team', 'ink', 1.4, 42, ref=(0, .05, -.02))), 1.5)
U.use('base', 'plume')
for i, (x, L, z0) in enumerate(((-.05, .40, .0), (.045, .50, .01))):       # two long feathers of whatever he is made of
    b = V((x, .0, .150)); A(leaf([b, b + V((x * .5, .15, .10 + z0)), b + V((x * 1.2, .15 + L * .55, .06 + z0)), b + V((x * 1.8, .12 + L, -.10))], [.010, .040, .046, 0], .16, (x * 4, -.2, 1), 8, 'el', .8, 40))

# ------------------------------------------------------------------ arms
GD = {-1: (0, -1, .1), 1: (.1, -1, 0)}
for s, sd in ((-1, '_R'), (1, '_L')):
    sh, el, hn = SH[s], ELB[s], HND[s]; d = (hn - el).normalized(); fp = hn + GR
    U.use('base', 'arm' + sd); T(ball(.08, sh + V((-s * .03, 0, -.01)), (1, 1, 1.1), 8, 6), 'ink', 0); arm_up(sh, el, .096, s, n=9, sh_ball=1.12)
    U.use('base', 'fore' + sd); arm_low(el, hn, .090, s, n=9)
    U.use('base', 'hand' + sd); orc_fist(grip_frame(fp, GD[s], hn + (hn - fp) * 2), s, 1.32, bar=.026)
    U.use('base', 'fore' + sd)
    if s < 0:       # a splint of bones on the bow arm
        limb(el.lerp(hn, .20), el.lerp(hn, .98), [(0, .098), (.08, .104), (.55, .088), (1, .068)], 'leather', 8, 1., .22, (s * .85, -.35, 0), 40)
        for j in range(3): a = (-.5, .1, .7)[j]; X = V((s * C(a), -S(a), 0)); leaf([el.lerp(hn, .10) + X * .112 - V((0, 0, -.03)), el.lerp(hn, .35) + X * .112, el.lerp(hn, 1.02) + X * .078], [.012, .026, .006], .55, X, 0, 'bone', .6)
    else: limb(el.lerp(hn, .52), el.lerp(hn, .98), [(0, .088), (.08, .096), (.9, .070), (1, .078)], 'metal', 8, .9, .24, (s * .85, -.35, 0), 40); straps(el, hn, .092, .080, 2, .014, 'leather', .3, .28, .42)
    U.use('base', 'arm' + sd); straps(sh, el, .098, .086, 2, .013, 'leather' if s < 0 else 'bone', .22, .66, .80)

# ------------------------------------------------------------------ legs
for s, sd in ((-1, '_R'), (1, '_L')):
    hp, kn, an = HIP[s], KNEE[s], ANK[s]; D = (S(FY[s]), -C(FY[s]), 0)
    U.use('base', 'thigh' + sd); limb(hp + V((0, .005, .06)), kn - V((0, 0, .02)), [(0, .085), (.22, .115), (.6, .098), (.9, .074), (1, .06)], 'hide', 9, 1.1, .20, D)
    U.use('base', 'shin' + sd); limb(kn + V((0, 0, .03)), an - V((0, 0, .02)), [(0, .062), (.22, .084), (.5, .074), (.85, .050), (1, .052)], 'skin', 9, 1.1, .20, D); straps(kn, an, .082, .056, 4, .015, 'leather', .32, .28, .88)
    leaf([kn + V((0, -.055, .10)), kn + V((s * .012, -.105, .0)), kn + V((s * .016, -.075, -.15))], [.036, .052, 0], .4, (s * .25, -1, .1), 0, 'bone', .8)
    U.use('base', 'foot' + sd); foot(an, FY[s], .92, 'skin', ln=1.12)

# ------------------------------------------------------------------ belt, flaps, the heads he has taken
U.use('base', 'hips')
def bl(z, k): return kr((0, 0, z), .165 * k, .128 * k, .135 * k, 0, 14, 0, 2.3)
T(loft([bl(.955, .96), bl(.965, 1.06), bl(1.015, 1.06), bl(1.025, .97)], smooth=30), 'leather', .8)
for i, (a, L) in enumerate(((1.05, .30), (1.75, .34), (2.5, .28), (-1.05, .30), (-1.75, .34), (-2.5, .28))):
    d = V((S(a), -C(a), 0)); b = V((S(a) * .165, -C(a) * .13, .98)); s = 1 if a > 0 else -1
    o = leaf([b, b + d * .05 - V((0, 0, L * .5)), b + d * .07 - V((0, 0, L))], [.058, .066, 0], .16, d, 0, 'leather' if i % 2 else 'hide', .9); U.soft(o, lambda c, s=s: {'hips': 1 - .75 * sm(.97, .72, c.z), 'thigh_L' if s > 0 else 'thigh_R': .75 * sm(.97, .72, c.z)})
for x, y, zz, k, yaw in ((-.215, -.075, .865, .98, -.9), (.225, -.050, .875, .92, 1.0), (.19, .105, .84, .86, 2.2)):
    b = V((x * .82, y * .82, .99)); T(tube([b, V((x, y, zz + .05))], [.010, .010], 5, 2), 'leather', .4); skull(place((x, y, zz), k, (0, 0, yaw)))
T(move(plate([(-.05, .03), (.05, .03), (.062, 0), (0, -.075), (-.062, 0)], .022, crown=.014, smooth=20), (0, -.145, .995)), 'metal', .7)
U.use('base', 'flap'); fl = cloth([(0, -.140, .985), (0, -.20, .82), (0, -.225, .60), (0, -.24, .36)], lambda t: .095 + .035 * t, 6, 5, .018, .30, 2.2, curl=.03, point=.22, seed=5)
U.use('base', 'flapB'); cloth([(0, .130, .985), (0, .19, .82), (0, .22, .62), (0, .24, .44)], lambda t: .10 + .04 * t, 6, 4, .018, .3, 2.2, nrm=(0, 1, 0), curl=.03, seed=8)

# ------------------------------------------------------------------ the mantle over the shoulders and the long torn cloak
U.use('base', 'chest')
rg = random.Random(4); JG = [rg.uniform(0, 1) for _ in range(20)]
def mantle(u, v):
    a = (u * 2 - 1) * 2.55; s_, c_ = S(a), C(a); i = int(round(u * 18)); L = 1 - (.26 * (i % 2) + .14 * JG[i]) * (v > .6); t = v * L        # a = 0 at the back
    r = mix(.10, .385, t ** .8); return V((s_ * r * 1.06, .02 + c_ * r * (.62 if c_ > 0 else .55), 1.675 - .19 * t ** 1.6 - .10 * t * abs(s_) - .10 * t * max(0, c_) + .012 * (i % 2) * v))
mt = sheet(mantle, 18, 3, .012, 'team', 'lining', 1.3, 45, ref=(0, .02, 1.3))
U.soft(mt, lambda c: {'chest': 1 - .72 * sm(.18, .38, abs(c.x)), 'arm_L' if c.x > 0 else 'arm_R': .72 * sm(.18, .38, abs(c.x))})
U.use('base', 'cape'); ck = cloth([(0, .12, 1.58), (0, .205, 1.40), (0, .27, 1.08), (0, .34, .72), (0, .46, .34)], lambda t: .19 + .10 * t, 14, 9, .055, .30, 5.2, 'team', 1.6, (0, 1, 0), .03, 12, .012, -.06, .05)
U.soft(ck, lambda c: (lambda t, q: {'chest': 1 - t, 'cape': t * (1 - q), 'cape2': t * q})(sm(1.46, 1.26, c.z), sm(1.04, .74, c.z)))
U.use('base', 'chest'); T(tube([front((-.17, 0, 1.50)) - V((0, .012, 0)), front((-.02, 0, 1.33)) - V((0, .014, 0)), front((.12, 0, 1.13)) - V((0, .012, 0))], [.022, .024, .022], 6, 6, flat=.5, up=(0, -1, 0)), 'leather', .7)
for i in range(7):       # teeth on a cord
    a = (i - 3) / 3; p = V((a * .150, -.155 + .05 * a * a, 1.475 + .055 * a * a)); leaf([p + V((0, 0, .012)), p + V((0, -.014, -.022)), p + V((0, -.004, -.075 + .02 * abs(a)))], [.012, .015, 0], .7, (a * .4, -1, .2), 0, 'bone', .5)

# ------------------------------------------------------------------ shoulders: a pointed plate over a lame on the drawing arm
U.use('base', 'arm_L'); sl = SH[1] + V((-.015, 0, .03))
slabplate(sl, 1, .165, .145, .07, .25, 1.70, 'metal', 'metal', 6, 3, 0, .010, .06, 1., -.015, 5); fn = slabplate(sl, 1, .190, .165, .08, -.45, 1.15, 'field', 'metal', 6, 4, 0, .014, .08, 1.3, .015, 2)
for u, v, L, r in ((.5, .50, .24, .034), (.5, .92, .20, .030)): p, n = out_of(fn, u, v, sl); spike(p - n * .02, n + V((.1, 0, .5)), L, r, 'bone', .7, (-.05, 0, .05), 5)
U.use('base', 'arm_R'); sr = SH[-1] + V((.015, 0, .03)); slabplate(sr, -1, .172, .150, .07, .10, 1.45, 'leather', 'metal', 6, 3, 0, .012, .08, 1.1, .0, 7)
U.use('base', 'hang_L')
for i, (y, L) in enumerate(((-.075, .24), (.0, .30), (.08, .25))): b = V((.445, y, 1.445)); leaf([b, b + V((.050, y * .2, -L * .5)), b + V((.040, y * .4, -L))], [.038, .046, 0], .14, (1, y, .1), 0, 'team', .9)

# ------------------------------------------------------------------ quiver over the cloak
U.use('base', 'chest'); ax = (QT - QB).normalized(); T(loft([ring(QB + ax * t, r, r, 8, 2, ax.orthogonal().normalized(), ax.cross(ax.orthogonal()).normalized()) for t, r in ((0, .040), (.02, .060), (.30, .070), (.60, .078), (.62, .062))], smooth=40), 'leather', 1.)
for t, pal in ((.05, 'metal'), (.57, 'metal')): T(loft([ring(QB + ax * (t + dz), r, r, 8, 2, ax.orthogonal().normalized(), ax.cross(ax.orthogonal()).normalized()) for dz, r in ((-.018, .070), (-.012, .086), (.012, .088), (.018, .072))], smooth=30), pal, .7)
sx = ax.cross(YY).normalized()
for k, (a, b, L) in enumerate(((-.038, .0, .20), (.0, .025, .27), (.036, -.01, .23), (.008, -.035, .17))):
    p = QT + sx * a + YY * b; T(tube([p - ax * .06, p + ax * L], [.009, .009], 5, 2), 'wood', .5)
    for q in (0, 1): n = YY if q else sx; (detail if k > 1 else (lambda o: o))(leaf([p + ax * (L - .15), p + ax * (L - .12), p + ax * (L + .01)], [.003, .034, .026], .12, n, 0, 'mark' if k % 2 else 'fur', .5))

# ------------------------------------------------------------------ the bow: two great ribs lashed to a skull-headed grip (front = -y)
U.use('base', 'bow'); T(tube([G + V((0, 0, -.13)), G, G + V((0, 0, .13))], [.030, .033, .030], 7, 3), 'leather', .7); skull(place(G + V((0, -.060, .150)), .90))
LN = [(0, .10), (-.045, .22), (-.030, .38), (.035, .56), (.14, .72), (BR, TIP), (BR + .045, TIP + .10)]
def bow(s, notch=None):
    pts = [G + V((0, y, s * z)) for y, z in LN]; P = spline(pts, 15); R = spline([.046, .056, .050, .043, .034, .022, 0], 15)
    if notch: P, R = P[:notch] + [P[notch].lerp(P[notch - 1], .5) + V((.0, -.02, 0))], R[:notch] + [.002]
    return leaf(P, R, .62, (1, 0, 0), 0, 'bone', 1.2, 30)
U.use('blade_good', 'limbU'); keep(bow(1), 2); U.use('blade_worn', 'limbU'); bow(1, 13)
for s, lb in ((1, 'limbU'), (-1, 'limbD')):
    U.use('base', lb)
    if s < 0: keep(bow(-1), 2)
    for (y, zz), L in (((-.075, .27), .20), ((-.045, .46), .25), ((.045, .65), .20)): b = G + V((0, y + .015, s * zz)); leaf([b, b + V((0, -L * .55, s * L * .22)), b + V((0, -L * .85, s * L * .75))], [.034, .026, 0], .6, (1, 0, 0), 0, 'bone', .8)
    for y, zz in ((-.02, .15), (.10, .665)): q = G + V((0, y, s * zz)); T(tube([q - V((0, 0, .026)), q + V((0, 0, .026))], [.050 if zz < .3 else .040] * 2, 7, 2), 'metal' if zz > .3 else 'leather', .5)
    leaf([G + V((0, -.055, s * .20)), G + V((0, -.052, s * .36)), G + V((0, .02, s * .55))], [.004, .012, 0], 5.2, (1, 0, 0), 5, 'glow', 0)
    U.use('base', 'strU' if s > 0 else 'strD'); T(tube([G + V((0, BR, s * TIP)), G + V((0, BR, 0))], [.0085, .0085], 4, 2), 'mark', .5)
U.use('base', 'arrow'); T(tube([NK, NK + V((0, 0, .80))], [.011, .011], 5, 2), 'wood', .6); leaf([NK + V((0, 0, .76)), NK + V((0, 0, .81)), NK + V((0, 0, .98))], [.012, .046, 0], .5, (1, 0, 0), 0, 'glow', .6)
for q in (XX, YY): leaf([NK + V((0, 0, .03)), NK + V((0, 0, .07)), NK + V((0, 0, .20))], [.030, .042, .003], .12, q, 0, 'mark', .5)

# ------------------------------------------------------------------ worn: the mask cracked, a bandage on the thigh, an arrow in the pauldron
U.use('W_0', 'head'); m_ = ray([mask], (0, 1, -.35), .006)
for P, W_ in (([(.030, -.2, .150), (.052, -.2, .110), (.034, -.2, .080), (.058, -.2, .030)], [.003, .011, .009, 0]), ([(-.02, -.2, -.02), (-.040, -.2, -.05), (-.022, -.2, -.08)], [.003, .010, 0])): leaf([m_(HM @ V(p)) for p in P], W_, .5, (0, -1, .4), 0, 'ink', 0)
U.use('W_0', 'thigh_R'); straps(HIP[-1], KNEE[-1], .122, .110, 2, .034, 'own', .2, .42, .56)
U.use('W_0', 'arm_L'); p, n = out_of(fn, .25, .6, sl); d = (n + V((0, -.4, .3))).normalized(); T(tube([p - d * .03, p + d * .28], [.0095, .0095], 5, 2), 'wood', .6)
for a in (0, 1): q = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .16, p + d * .21, p + d * .30], [.004, .030, .022], .12, q, 0, 'mark', .5)

# ------------------------------------------------------------------ elements
def limbM(s):
    a, b = G + V((0, -.060, s * .10)), G + V((0, .085, s * .66)); return frame(a, b - a, (-1, 0, 0)) @ Matrix.Diagonal((1.3, 1.8, .66, 1))
U.kit(crest={'at': HM @ V((0, .035, .035)), 'k': HK * 1.08, 'rot': (-.05, 0, 0)}, shoulders=[{'at': SH[s] + V((s * .085, .04, .150)), 's': s, 'k': .86, 'bone': b} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      weapon=[{'M': limbM(1), 'bone': 'limbU', 'blade': False}, {'M': limbM(-1), 'bone': 'limbD', 'blade': False}], sign={'at': (0, -.30, .735), 'k': .36, 'bone': 'flap', 'on': [fl]},
      back={'at': (0, .24, 1.50), 'k': .92}, feet={'k': .95})
lift_sign('flap', (0, -.016, 0))
U.finish()
grips(U, 'hand_R', 'bow', ('idle', 'walk', 'attack')); grips(U, 'hand_L', 'arrow', ('attack',))
