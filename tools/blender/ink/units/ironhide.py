"""Ironhide, Ink Legend: a hill of plates with knives growing out of it. His back is a shell of painted lames, higher than his head, seven blades standing on it (they rise in
Bristle); a small helmed head hangs in front of it over a bare green belly, on legs like posts. Bronze: iron and a little copper. Light: a sun beaten into his breastplate."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_orcs_ink import *
SH, ELB, HND = {s: V((s * .96, -.02, 2.30)) for s in (-1, 1)}, {s: V((s * 1.13, -.06, 1.68)) for s in (-1, 1)}, {s: V((s * 1.18, -.15, 1.13)) for s in (-1, 1)}
HIP, KNEE, ANK = {s: V((s * .36, 0, 1.10)) for s in (-1, 1)}, {s: V((s * .44, -.07, .62)) for s in (-1, 1)}, {s: V((s * .46, .03, .19)) for s in (-1, 1)}
AX = V((HND[-1].x, HND[-1].y - .02, HND[-1].z - .15)); HC, HK = V((0, -.77, 2.36)), 1.72
SPK = [('spk_1', (0, .62, 2.62), (0, .30, .95), .98, .125), ('spk_2', (0, .82, 2.28), (0, .58, .81), .92, .120), ('spk_3', (0, .80, 1.90), (0, .82, .57), .72, .105), ('spk_4R', (-.42, .56, 2.52), (-.42, .32, .85), .84, .112), ('spk_4L', (.42, .56, 2.52), (.42, .32, .85), .84, .112),
       ('spk_5R', (-.50, .66, 2.08), (-.60, .60, .53), .70, .100), ('spk_5L', (.50, .66, 2.08), (.60, .60, .53), .70, .100)]
U = InkUnit('ironhide', {'hips': (0, 0, 1.14), 'spine': (0, 0, 1.38), 'chest': (0, .02, 1.82), 'head': (0, -.48, 2.28), 'jaw': (0, -.66, 2.28), 'arm_R': SH[-1], 'fore_R': ELB[-1], 'hand_R': HND[-1], 'axe': AX, 'arm_L': SH[1], 'fore_L': ELB[1], 'hand_L': HND[1], 'hang_L': (1.30, 0, 2.05),
    'thigh_R': HIP[-1], 'shin_R': KNEE[-1], 'foot_R': ANK[-1], 'thigh_L': HIP[1], 'shin_L': KNEE[1], 'foot_L': ANK[1], 'flap': (0, -.50, 1.27), 'flapB': (0, .40, 1.27), **{n: p for n, p, d, L, r in SPK}})
U.palette(skin=('#84964a', '#4d602f', '#242e1f'), skinD=SKIN['skinD'], hair=SKIN['hair'], ownD=('#686d82', '#434659', '#1f1d2c'))      # ownD: his beaten plates, without the flash of 'iron'
FY = {-1: -.24, 1: .24}

# ------------------------------------------------------------------ body
TZ = [(1.08, 0, .40, .32, .32), (1.30, -.05, .53, .45, .38), (1.52, -.08, .59, .53, .42), (1.76, -.05, .63, .52, .52), (2.02, .02, .74, .48, .62), (2.26, .07, .79, .42, .69), (2.46, .14, .66, .30, .64), (2.62, .22, .46, .19, .48), (2.72, .28, .20, .07, .22)]
def at(z):      # the body's ring at any height
    for a, b in zip(TZ, TZ[1:]):
        if z <= b[0]: t = clamp((z - a[0]) / (b[0] - a[0])); return [mix(p, q, t) for p, q in zip(a, b)]
    return list(TZ[-1])
def skin_at(a, z, off=0., n=2.3):       # a point on it, a = 0 at the back, turning to his left
    _, y, rx, yf, yb = at(z); s_, c_ = S(a), C(a); k = (abs(s_) ** n + abs(c_) ** n) ** (-1 / n); return V((s_ * k * (rx + off), y + c_ * k * ((yb if c_ > 0 else yf) + off), z))
U.use('base', 'chest'); torso = T(loft([kr((0, y, z), rx, yf, yb, .02, 18, 0, 2.3) for z, y, rx, yf, yb in TZ], smooth=46), 'skin', 1.5)
U.soft(torso, lambda c: {'hips': 1 - sm(1.16, 1.40, c.z), 'spine': sm(1.16, 1.40, c.z) * (1 - sm(1.55, 1.90, c.z)), 'chest': sm(1.55, 1.90, c.z)})
front = ray([torso]); T(loft([kr((0, -.18, 2.24), .34, .24, .2, 0, 12), kr((0, -.44, 2.28), .27, .20, .2, 0, 12), kr((0, -.60, 2.34), .20, .15, .18, 0, 12)], smooth=50), 'ink', .6)
for g in [U.use('base', 'spine')]:
    line(front, [(-.40, 0, 1.66), (-.18, 0, 1.60), (0, 0, 1.59), (.18, 0, 1.60), (.40, 0, 1.66)], [0, .020, .012, .020, 0], 9)
    line(front, [(0, 0, 1.58), (0, 0, 1.46), (0, 0, 1.40)], [0, .016, .022], 4); line(front, [(-.30, 0, 1.40), (-.14, 0, 1.345), (0, 0, 1.335), (.14, 0, 1.345), (.30, 0, 1.40)], [0, .018, .012, .018, 0], 7)
    for a, b in (((.18, 1.56), (.37, 1.43)), ((.15, 1.49), (.31, 1.37))): line(front, [(a[0], 0, a[1]), (.5 * (a[0] + b[0]), 0, .5 * (a[1] + b[1]) + .012), (b[0], 0, b[1])], [0, .016, 0], 5, 'skinD')      # an old scar

# ------------------------------------------------------------------ the breastplate, one sheet of iron with a hard keel
U.use('base', 'chest')
def breast(u, v):
    b = u * 2 - 1; z = mix(2.30 - .10 * (1 - abs(b)), 1.72 + .16 * abs(b) ** 1.3 - .05 * (1 - abs(b)), v); p = skin_at(pi - b * 1.42, z, .035 + .02 * v); p.y -= .10 * (1 - abs(b)) ** 1.5 * S(pi * clamp(.25 + .7 * v)); return p
bp = keep(sheet(breast, 10, 4, .02, 'ownD', 'ink', 1.3, 34, ref=(0, .1, 2.0)), 1.5); beaten_edge(breast, 10, (0, 0, 2.0), .030, 'metal'); beaten_edge(breast, 10, (0, 0, 2.0), .024, 'metal', v=0.)
for b in (-.80, .80):
    for v in (.30, .72): p = breast((b + 1) / 2, v); detail(T(ball(.034, p, (1, 1, 1), 6, 4), 'metal', .4))
for s in (-1, 1): T(tube([breast(.5 + .40 * s, .1), skin_at(pi - s * 1.75, 2.28, .07), skin_at(pi - s * 2.2, 2.42, .06)], [.045, .050, .045], 6, 5, flat=.5), 'leather', .7)

# ------------------------------------------------------------------ the shell: three lames over the back, each edge torn into points
def lame(z0, z1, A_, off, pal, nu, seed, edge='metal', flare=.07):
    rg = random.Random(seed); J = [rg.uniform(0, 1) for _ in range(nu + 1)]
    def fn(u, v):
        b = u * 2 - 1; i = int(round(u * nu)); a = b * A_; e = (z0 - z1) * (.16 * (i % 2) + .16 * J[i]); z = mix(z0, z1 + e + .20 * abs(b) ** 2 * (z0 - z1), v) + .05 * abs(b) * (1 - v); p = skin_at(a, z, off + flare * v ** 1.5); p += V((S(a), C(a), 0)) * .035 * (1 - abs(b)); return p
    keep(sheet(fn, nu, 3, .02, pal, 'ink', 1.5, 36, ref=(0, .1, z0 - .3)), 1.5); beaten_edge(fn, nu, (0, .1, z0 - .3), .026, edge, .8); return fn
lame(1.98, 1.50, 1.62, .040, 'field', 12, 3, 'iron'); lame(2.32, 1.84, 1.78, 0.055, 'ownD', 12, 4, 'metal'); lame(2.70, 2.18, 1.98, .065, 'field', 12, 5, 'metal', .09)
for i, (n, p, d, L, r) in enumerate(SPK):       # the seven blades of the shell, each on its own bone
    U.use('base', n); p, d = V(p), V(d).normalized(); M = frame(p, d, (0, -1, .3)); on(M, T(loft([ring((0, 0, z_), q, q, 7) for z_, q in ((-.10, r * 1.55), (.03, r * 1.62), (.10, r * 1.15), (.13, r * .9))], smooth=35), 'metal', .8))
    X = V((1, 0, 0)) if abs(p.x) < .1 else V((d.x, 0, d.z)).normalized().cross(d).normalized(); keep(spike(p + d * .06, d, L * .94, r, 'steel', 1.2, V((0, .02, .06)) * L, 5, 20), 2)

U.use('base', 'chest')
for i in range(13):     # a mane between the shell and the helm
    a = i / 12 * 2 - 1; b = V((a * .60, .10 + .02 * abs(a) - .10 * (1 - a * a), 2.60 - .10 * a * a)); b.z = 2.655 - .20 * a * a; d = V((a * .45, -.9, 0)).normalized(); l = .30 + .07 * (i % 2)
    leaf([b - d * .10, b + d * l * .35 + V((0, 0, .03)), b + d * l * .85 - V((0, 0, .09)), b + d * l * 1.10 - V((0, 0, .26))], [.085, .115, .085, 0], .42, d + V((0, 0, 1.1)), 5, 'fur', 1., 60)

# ------------------------------------------------------------------ the head: small under a helm, the jaw behind a guard of iron teeth
HM = place(HC, HK, (.08, 0, 0)); A = lambda o: on(HM, o)
orc_head(U, HM, tusk=1.35, ears=0, brow=.80, chin=1.10, teeth=False, wide=1.05)
U.use('base', 'head')
def helm(u, v):
    a = u * 2 * pi; c_ = C(a); f_ = max(0, c_); K_ = [1.14, 1.12, 1.02, .80, .46, .03]; zz = [0, .14, .46, .76, .94, 1.]; j = v * 5; i = min(4, int(j)); k = mix(K_[i], K_[i + 1], j - i); zb = .046 - .018 * math.exp(-(((a + pi) % (2 * pi) - pi) / .30) ** 2) - .095 * sm(.1, -.7, c_) + .020 * abs(S(a)) * (c_ > 0)
    return V((S(a) * .128 * k, -c_ * (.134 if c_ > 0 else .140) * k - .030 * math.exp(-(((a + pi) % (2 * pi) - pi) / .32) ** 2) * k * (1 - .5 * v) + .006, mix(zb, .178, mix(zz[i], zz[i + 1], j - i))))
A(keep(sheet(helm, 16, 5, .010, 'iron', 'ink', 1.2, 40, True, ref=(0, 0, .06)), 1.5))
rs = []
for i in range(18): u = i / 18; p = helm(u, 0); d = V((p.x, p.y, 0)).normalized(); rs.append([p + V((0, 0, .016)) + d * .004, p + d * .017, p - V((0, 0, .012)) + d * .004, p - d * .012])
A(T(loft(rs, smooth=30, closed=True), 'metal', .7))
A(leaf([(0, -.168, .050), (0, -.196, .010), (0, -.198, -.030)], [.020, .017, .010], .6, (0, -1, 0), 0, 'iron', .7))       # the nose guard
for s in (-1, 1):
    A(leaf([(s * .128, -.055, .050), (s * .138, -.075, -.010), (s * .122, -.110, -.062)], [.046, .040, .008], .30, (s, -.45, 0), 0, 'iron', .8)); A(spike((s * .118, .020, .085), (s * .9, .15, .55), .13, .032, 'steel', .8, (0, 0, .03)))
U.use('base', 'jaw')
def guard(u, v): a = (u * 2 - 1) * 1.45; i = int(round(u * 8)); return V((S(a) * (.142 - .030 * v), -.045 - C(a) * (.170 - .035 * v), mix(-.098 + .022 * (i % 2 == 0), -.176, v)))
A(sheet(guard, 8, 2, .010, 'iron', 'ink', 1., 34, ref=(0, -.02, -.12)))
for s in (-1, 1): detail(A(T(ball(.012, guard(.5 + .32 * s, .55), (1, 1, 1), 5, 3), 'metal', .3)))

# ------------------------------------------------------------------ arms
GD = {-1: (.45, -.80, .36), 1: (.2, -.95, 0)}
for s, sd in ((-1, '_R'), (1, '_L')):
    sh, el, hn = SH[s], ELB[s], HND[s]; fp = AX if s < 0 else hn + V((0, -.04, -.16))
    U.use('base', 'arm' + sd); T(ball(.24, sh + V((-s * .10, 0, -.02)), (1, 1, 1.1), 8, 6), 'ink', 0); arm_up(sh, el, .270, s, sh_ball=1.05)
    U.use('base', 'fore' + sd); arm_low(el, hn, .262, s)
    U.use('base', 'hand' + sd); orc_fist(grip_frame(fp, GD[s], hn + (hn - fp) * 2), s, 3.05, bar=.029)
    U.use('base', 'fore' + sd); limb(el.lerp(hn, .16), el.lerp(hn, .97), [(0, .305), (.06, .322), (.45, .280), (.94, .205), (1, .222)], 'ownD', 10, 1.3, .22, (s * .85, -.35, 0), 70); limb(el.lerp(hn, .13), el.lerp(hn, .25), [(0, .318), (.3, .344), (.7, .340), (1, .312)], 'metal', 10, .8, .22, (s * .85, -.35, 0), 30)
    for t, r, L in ((.36, .30, .30), (.60, .25, .27), (.84, .21, .22)): spike(el.lerp(hn, t) + V((s * r * .92, -r * .45, 0)), (s, -.45, .55), L, .058, 'steel', .8)
    U.use('base', 'arm' + sd); straps(sh, el, .275, .25, 2, .026, 'leather', .20, .72, .84)
    # two lames and a painted crown plate over the shoulder, blades on the crown
    sl = sh + V((-s * .04, .0, .05)); slabplate(sl, s, .470, .40, .20, .70, 1.72, 'ownD', 'iron', 6, 2, 0, .022, .10, 1.2, -.10, 11 + s); slabplate(sl, s, .505, .43, .21, .15, 1.42, 'ownD', 'metal', 6, 3, 0, .026, .10, 1.3, -.03, 14 + s)
    fn = slabplate(sl, s, .540, .47, .22, -.60, 1.00, 'field', 'metal', 7, 4, 0, .034, .12, 1.6, .05, 17 + s)
    for u, v, L, r in ((.5, .58, .56, .092), (.16, .66, .40, .072), (.84, .66, .40, .072)):
        p, n = out_of(fn, u, v, sl); on(frame(p, n, (0, -1, .2)), T(loft([ring((0, 0, z_), q, q, 6) for z_, q in ((-.03, r * 1.45), (.03, r * 1.45), (.07, r * 1.0))], smooth=30), 'metal', .6)); spike(p, n + V((0, 0, .45)), L, r, 'steel', 1., V((-s * .06, 0, .06)), 5, 20)
U.use('base', 'hang_L')
P0 = [(1.36, 0, 2.10), (1.44, 0, 1.92), (1.46, 0, 1.70), (1.47, 0, 1.44)]; cloth(P0, lambda t: .24 + .05 * t, 7, 4, .030, .26, 3.2, nrm=(1, 0, 0), curl=.05, seed=4)

# ------------------------------------------------------------------ legs: posts
for s, sd in ((-1, '_R'), (1, '_L')):
    hp, kn, an = HIP[s], KNEE[s], ANK[s]; D = V((S(FY[s]), -C(FY[s]), 0))
    U.use('base', 'thigh' + sd); limb(hp + V((0, .01, .12)), kn - V((0, 0, .03)), [(0, .22), (.25, .27), (.6, .25), (.9, .20), (1, .16)], 'hide', 10, 1.3, .18, D)
    U.use('base', 'shin' + sd); boot(kn, an, FY[s], 2.05, cuff=0)
    limb(kn + V((0, 0, .02)), an + V((0, 0, .03)), [(0, .195), (.08, .215), (.5, .205), (.9, .180), (1, .195)], 'ownD', 10, 1.2, .22, D, 60, back=('leather', lambda p, D=D: p.normal.dot(D) < -.45)); tuft_ring(an + V((0, 0, .12)), 9, .17, .06, .075, 'fur', .15, .0, .02, 0)
    q = kn + D * .17; T(ball(.135, q + V((0, 0, .03)), (1, .72, 1.1), 7, 5, 30), 'metal', .9); spike(q + D * .07 + V((0, 0, .03)), D + V((0, 0, .45)), .26, .062, 'steel', .8)
    U.use('base', 'foot' + sd); foot(an, FY[s], 1.92, 'leather', h=.135); a_ = V((an.x, an.y, 0)); f_ = a_ + D * .24 + V((0, 0, .175)); leaf([f_ - D * .10 + V((0, 0, .06)), f_ + D * .04, f_ + D * .16 - V((0, 0, .08))], [.13, .16, .11], .22, D * .6 + V((0, 0, 1)), 0, 'iron', .8)

# ------------------------------------------------------------------ belt, kilt, flaps
U.use('base', 'hips')
def bl(z, k): return kr((0, -.03, z), .50 * k, .435 * k, .37 * k, 0, 16, 0, 2.3)
T(loft([bl(1.16, .97), bl(1.18, 1.06), bl(1.30, 1.08), bl(1.32, .99)], smooth=30), 'leather', 1.)
for i, a in enumerate((.95, 1.45, 1.95, 2.45, -.95, -1.45, -1.95, -2.45)):
    d = V((S(a), -C(a), 0)); b = V((S(a) * .50, -.03 - C(a) * (.43 if C(a) > 0 else .37), 1.20)); L = .44 + .06 * (i % 2); s = 1 if a > 0 else -1
    o = leaf([b, b + d * .10 - V((0, 0, L * .5)), b + d * .14 - V((0, 0, L))], [.135, .155, 0], .14, d, 0, 'hide' if i % 2 else 'leather', 1.); U.soft(o, lambda c, s=s: {'hips': 1 - .7 * sm(1.2, .8, c.z), 'thigh_L' if s > 0 else 'thigh_R': .7 * sm(1.2, .8, c.z)})
T(move(plate([(-.17, .07), (-.07, .13), (.07, .13), (.17, .07), (.14, -.08), (0, -.17), (-.14, -.08)], .05, crown=.03, smooth=20), (0, -.505, 1.25)), 'metal', 1.); skull(place((0, -.575, 1.245), 1.35))
U.use('base', 'flap'); fl = cloth([(0, -.475, 1.20), (0, -.55, .98), (0, -.575, .72), (0, -.585, .42)], lambda t: .27 + .07 * t, 9, 5, .032, .24, 3.4, curl=.08, point=.18, seed=6, thick=.016)
U.use('base', 'flapB'); cloth([(0, .345, 1.20), (0, .43, .98), (0, .46, .74), (0, .48, .46)], lambda t: .30 + .06 * t, 9, 5, .032, .24, 3.4, nrm=(0, 1, 0), curl=.08, seed=9, thick=.016)

# ------------------------------------------------------------------ the axe: a crescent as tall as a man's chest
CM = Matrix((V((0, -1, 0)), V((1, 0, 0)), V((0, 0, 1)))).transposed().to_4x4(); CM.translation = AX; W = lambda o: on(CM, o); HZ = 1.72
U.use('base', 'axe'); W(T(tube([(0, 0, -.62), (.012, 0, .3), (0, 0, 1.2), (0, 0, HZ + .42)], [.056, .066, .064, .058], 8, 7), 'wood', .9)); W(T(ball(.105, (0, 0, -.68), (1, .8, 1.15), 6, 4, 0), 'metal', .8))
for zz in (-.34, .32, 1.02): W(T(tube([(0, 0, zz - .05), (0, 0, zz + .05)], [.082, .082], 8, 2), 'leather', .6))
BL = [(-.10, .22), (.10, .30), (.34, .38), (.62, .66), (.82, .46), (.90, .12), (.88, -.26), (.76, -.60), (.52, -.92), (.46, -.56), (.30, -.30), (.10, -.22), (-.10, -.20)]
W(T(plate([(x, z_ + HZ) for x, z_ in BL], .085, smooth=20), 'iron', 1.6))
W(T(plate([(x, z_ + HZ) for x, z_ in [(.54, .60), (.60, .86), (.90, .54), (1.01, .13), (.985, -.30), (.85, -.68), (.50, -1.10), (.57, -.80), (.735, -.56), (.83, -.24), (.85, .12), (.77, .42)]], .034, smooth=20), 'steel', 1.3))
W(T(plate([(-.14, HZ + .30), (.13, HZ + .33), (.17, HZ + .05), (.13, HZ - .27), (-.14, HZ - .26)], .16, bev=0, smooth=20), 'metal', 1.)); W(spike((-.10, 0, HZ + .02), (-1, 0, .12), .50, .10, 'steel', 1., (0, 0, .06), 5, 20)); W(spike((0, 0, HZ + .38), (0, 0, 1), .34, .072, 'steel', .9))
for y in (-1, 1):
    for i, r_ in enumerate((-.95, -.45, .05, .55, 1.05)): c = V((.44, y * .044, HZ + .06)); d = V((C(r_), 0, S(r_))); W(leaf([c + d * .10, c + d * .19, c + d * (.30 if i % 2 == 0 else .24)], [.010, .024, 0], .3, (0, y, 0), 0, 'glow', 0))
    W(T(tube([(.44, y * .040, HZ + .06), (.44, y * .050, HZ + .06)], [.062, .062], 8, 2), 'glow', 0))

# ------------------------------------------------------------------ worn: arrows in the shell, cracks across it, a bandaged arm
sh_ = ray([o for o in F.groups['base'] if o['bone'] == 'chest'], (0, -1, 0), .01); U.use('W_0', 'chest')
for x, z_, r in ((-.24, 2.40, -.3), (.22, 1.72, .4), (.02, 2.10, .1)):
    p = sh_((x, 0, z_)); d = V((r, 1, .4)).normalized(); T(tube([p - d * .05, p + d * .48], [.016, .016], 5, 2), 'wood', .6)
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .30, p + d * .37, p + d * .52], [.006, .050, .038], .12, n, 0, 'mark', .5)
for P, w in (([(.36, 2.56), (.24, 2.46), (.28, 2.38), (.12, 2.26)], .026), ([(-.40, 1.94), (-.30, 1.84), (-.34, 1.76), (-.22, 1.64)], .024)): line(sh_, [(x, 0, z_) for x, z_ in P], [.006, w, w * .8, 0], 0, 'ink', 0, (0, 1, 0), .4, False)
f_ = ray([bp]); line(f_, [(-.34, 0, 2.12), (-.24, 0, 2.02), (-.28, 0, 1.95), (-.15, 0, 1.83)], [.004, .020, .016, 0], 0, 'ink', 0, (0, -1, 0), .4, False)
U.use('W_0', 'arm_L'); straps(SH[1], ELB[1], .30, .275, 2, .05, 'own', .2, .52, .64)

# ------------------------------------------------------------------ elements; his own: rays of light between the blades, which rise with them in Bristle
U.kit(crest={'at': HM @ V((0, .01, .030)), 'k': HK * 1.05, 'rot': (.08, 0, 0)}, shoulders=[{'at': SH[s] + V((s * .22, .10, .50)), 's': s, 'k': 1.75, 'bone': b} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      weapon={'M': CM @ Matrix.Translation((0, 0, .25)) @ Matrix.Diagonal((1.7, 2.0, 1.20, 1)), 'bone': 'axe', 'blade': False}, sign={'at': (0, -.62, 1.955), 'k': .72, 'bone': 'chest', 'on': [bp]},
      back={'at': (0, .52, 2.44), 'k': 1.62}, feet={'k': 1.95})
for i, (n, p, d, L, r) in enumerate(SPK):
    p, d = V(p), V(d).normalized(); o_ = V((S(i * 2.4), 0, C(i * 2.4)))
    U.use('E_Light_1', n); sd_ = XX * (1 if p.x >= 0 else -1); wedge(p + d * .02, d + sd_ * .55, L * .70, r * .75, (0, -1, .4))
    U.use('E_Light_2', n); wedge(p + d * .02, d - sd_ * .55, L * .85, r * .80, (0, -1, .4)); wedge(p + d * .05, d + sd_ * .22, L * 1.25, r * .75, (0, -1, .4))
U.finish(light=3450)
grips(U, 'hand_R', 'axe')
