"""Wight, Ink Legend: the barrow king, a crowned spire of black iron. Everything on him is tall and narrow and ends in a point: the crown of tines, the collar that stands up
behind the skull like a crypt's doors, shoulders like gables, a cloak down to the ground. White hair, ribs bare round a storm heart, a coffin lid for a shield, a blade as long
as he is, and a left hand of bone with lit talons (Life drain). Bronze: copper edges on black iron, no more."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
from race_undead_ink import *
SD = ((-1, '_R'), (1, '_L'))
HIP, KNEE, ANK = {s: V((s * .125, .01, 1.0)) for s in (-1, 1)}, {s: V((s * .165, -.03, .555)) for s in (-1, 1)}, {s: V((s * .17, .03, .11)) for s in (-1, 1)}
SH, ELB, WR = {s: V((s * .345, -.01, 1.655)) for s in (-1, 1)}, {s: V((s * .455, .04, 1.27)) for s in (-1, 1)}, {s: V((s * .49, -.01, .93)) for s in (-1, 1)}
GR = V((-.49, -.035, .845)); SK = V((0, -.165, 1.915))
U = InkUnit('wight', {'hips': (0, .01, 1.05), 'spine': (0, .03, 1.16), 'chest': (0, .02, 1.36), 'heart': (0, -.09, 1.35), 'head': (0, -.08, 1.75), 'jaw': (0, -.14, 1.86), 'eyes': (0, -.29, 1.91), 'crown': (0, -.13, 2.02), 'hair': (0, -.05, 1.95),
    'arm_R': SH[-1], 'fore_R': ELB[-1], 'hand_R': WR[-1], 'sword': GR, 'arm_L': SH[1], 'fore_L': ELB[1], 'hand_L': WR[1], 'claw_L': (.49, -.015, .86), 'shield': (.545, .01, 1.12),
    'thigh_R': HIP[-1], 'shin_R': KNEE[-1], 'foot_R': ANK[-1], 'thigh_L': HIP[1], 'shin_L': KNEE[1], 'foot_L': ANK[1],
    'tabard': (0, -.155, 1.07), 'tabard2': (0, -.19, .72), 'chain': (.17, -.12, 1.03), 'cape': (0, .15, 1.62), 'cape2': (0, .27, 1.12), 'cape3': (0, .35, .62)})
U.palette(own=('#5a5b76', '#363750', '#14121e'), clothD=GRAVE, hair=('#eeeaf0', '#a7a2bd', '#413a5a'))
IR = 'own'         # flat black iron: the slot 'iron' shines too much for areas this large

# ------------------------------------------------------------------ bones and the dark inside
def sb(p): return 'spine' if p.z < 1.33 else 'chest' if p.z < 1.72 else 'head'
U.use('base', 'spine'); spine_([(0, .05, 1.06), (0, .075, 1.20), (0, .10, 1.36), (0, .08, 1.52)], .046, 5, bone=sb, core=False)
co = T(tube([(0, .02, 1.02), (0, .045, 1.18), (0, .05, 1.36), (0, .02, 1.60), (0, -.03, 1.76)], [.075, .062, .07, .09, .055], 8, 9), 'ink', 0); U.chain(co, 'hips', 'spine', 'chest')
U.use('base', 'head'); T(tube([(0, -.02, 1.70), (0, -.06, 1.80), (0, -.11, 1.88)], [.050, .056, .055], 8, 3), 'ink', 0)       # the skull comes off when he falls: nothing may join the two
U.use('base', 'chest'); ribs((0, -.01, 1.40), .195, .138, .40, 5, .0185, back=.04, drop=.26, taper=.42)
U.use('base', 'heart'); T(ball(.066, (0, -.095, 1.315), (1.1, .75, 1.6), 6, 4, 0), 'glow', 0)
for a in (.5, 2.2, 3.9, 5.4): d = V((S(a), -.35, C(a))); leaf([V((0, -.10, 1.33)) + d * .05, V((0, -.105, 1.33)) + d * .13], [.016, 0], .4, (0, -1, 0), 0, 'glow', 0)

# ------------------------------------------------------------------ the breastplate: high, keeled, cut to a point over the ribs
U.use('base', 'chest')
def tor(z, rx, yf, yb, k): return kr((0, 0, z), rx, yf, yb, k, 14, 0, 2.4)
bp = T(loft([tor(1.455, .222, .158, .130, .012), tor(1.475, .234, .170, .138, .024), tor(1.57, .256, .186, .140, .040), tor(1.655, .232, .150, .130, .024), tor(1.715, .140, .098, .104, .010), tor(1.735, .100, .075, .085, 0)], smooth=22), IR, 1.2)
dip = lambda v: V((v.x, v.y - .02 * (v.y < 0) * sm(1.60, 1.46, v.z), v.z - .095 * max(0, 1 - abs(v.x) / .235) * sm(1.62, 1.46, v.z) * (1 if v.y < 0 else .2)))
warp(bp, dip)
rs = []
for i in range(17): a = mix(-1.62, 1.62, i / 16); p = dip(V((S(a) * .236, -C(a) * (.172 + .02 * (i == 8)), 1.462))); o_ = V((S(a), -C(a), 0)); rs.append([p + o_ * .013, p + V((0, 0, .020)), p - o_ * .012, p + V((0, 0, -.024 - .02 * (i == 8)))])
T(loft(rs, smooth=20), 'metal', .7)
for s, sd in SD:            # two black cuts beside the keel
    paint([bp], frame((0, 0, 1.58), (0, 0, 1), (s * .55, -1, .1)), [(s * .012, -.085), (s * .040, .0), (s * .094, .068), (s * .070, -.004)], 'ink', .005)
# the collar: the crypt's doors standing open behind his head
def collar(u, v):
    a = mix(-2.25, 2.25, u); j = 1 - abs(((u * 7) % 1) - .5) * 2; h = mix(.10, .285, sm(2.4, .5, abs(a))) * (1 if v < .99 else (.52 + .62 * j)); r = .150 + .120 * v ** 1.2
    return V((S(a) * r * 1.12, .035 + C(a) * r * .92, 1.665 + h * v))
sheet(collar, 14, 2, .016, IR, 'clothD', 1.3, 15, ref=(0, .02, 1.7))
for i in range(7):
    u = (i + .5) / 7; a = mix(-2.25, 2.25, u); d = V((S(a), C(a), 0)); leaf([collar(u, .12) + d * .012, collar(u, .55) + d * .012, collar(u, 1) + d * .010 + V((0, 0, .05))], [.007, .013, 0], .8, d, 0, 'metal', .5)

# ------------------------------------------------------------------ skull, crown, hair
HM = frame(SK, (0, .05, 1), (0, -1, 0)); cr, hp = skull(U, HM, 1.17, long=1.14)
U.use('base', 'crown'); CR = lambda a, r, z: hp((S(a) * .100 * r, .006 - C(a) * .134 * r, z))
rs = []
for i in range(16): a = 2 * pi * i / 16; z = .060 + .010 * C(a); rs.append([CR(a, 1.05, z + .030), CR(a, 1.17, z + .006), CR(a, 1.03, z - .024), CR(a, .90, z)])
T(loft(rs, smooth=20, closed=True), 'metal', .9)
for i in range(7):
    a = (i - 3) * .82; L = (.34, .27, .22, .19)[abs(i - 3)]; b = CR(a, 1.05, .070); d = V((S(a), -C(a), 0)); leaf([b - V((0, 0, .02)), b + d * L * .16 + V((0, 0, L * .42)), b + d * L * .17 + V((0, 0, L))], [.032, .025, 0], .45, d, 0, 'metal', .9)
g = CR(0, 1.18, .075); leaf([g + V((0, -.004, -.045)), g + V((0, -.012, 0)), g + V((0, -.008, .050))], [0, .020, 0], .6, (0, -1, 0), 0, 'glow', .4)
U.use('base', 'hair')
for i, (a, L, w, sp) in enumerate(((1.35, .46, .026, .10), (1.95, .58, .034, .12), (2.55, .66, .040, .06), (-3.05, .72, .044, .0), (-2.45, .64, .038, -.06), (-1.85, .56, .034, -.12), (-1.3, .44, .026, -.10))):
    b = CR(a, .98, .035); d = V((S(a), -C(a), 0)); k = 1 if i % 2 else .85
    leaf([b, b + d * .05 + V((0, .015, -L * .25)), b + d * .055 + V((sp * .4, .035 * k, -L * .62)), b + d * .02 + V((sp * .9, .075, -L))], [w * .7, w, w * .8, 0], .35, d, 6, 'hair', .7, 40)

# ------------------------------------------------------------------ arms: gables on the shoulders, thin black sleeves, a gauntlet and a claw
def gable(at, s, top, ln, w, out, seed=0, edge=True):
    """A long plate hanging from the shoulder: a keel down its outside, a point below."""
    at = V(at)
    def fn(u, v):
        a = u * 2 - 1; L = ln * (1 - .52 * abs(a) ** 1.2) ; t = v * L; b = 1 - abs(a) ** 1.5
        return at + V((s * (out * (.30 + .70 * S(min(1, v * 1.25) * pi / 2)) - .115 * abs(a) ** 1.4), a * w * (1 - .34 * v * v) , top - t))
    sheet(fn, 6, 4, .013, IR, 'ink', 1.2, 18, ref=at - V((s * .12, 0, ln * .4)))
    if edge:
        rs = []
        for i in range(7): p = fn(i / 6, 1); q = fn(i / 6, .88); d = (p - q).normalized(); n = V((s, 0, .2)); rs.append([p + d * .016, p + n * .016 - d * .010, p - d * .030 + n * .006, p - n * .014])
        T(loft(rs, smooth=15), 'metal', .7)
for s, sd in SD:
    sh, el, w = SH[s], ELB[s], WR[s]
    U.use('base', 'arm' + sd); limb(sh, el, [(-.02, .066), (.2, .064), (.6, .050), (1., .044)], 'clothD', 8, .8, .15, (s, -.5, 0), 30)
    gable(sh + V((s * .015, .01, 0)), s, .035, .335, .118, .135, edge=True); gable(sh + V((s * .005, .01, 0)), s, .095, .235, .152, .165)
    a = sh + V((-s * .02, .01, .075)); T(loft([[a + V((s * (.10 + x) , y * w_, z)) for x, y in ((.055, 0), (0, -1), (-.05, 0), (0, 1))] for z, x, w_ in ((-.03, 0, .13), (.02, 0, .10), (.055, 0, .03))], smooth=0), IR, 1.)
    for j, (y, L, wd) in enumerate(((0, .33, .040), (-.075, .20, .028), (.075, .22, .030))): b = sh + V((s * .070, y, .08)); keep(leaf([b, b + V((s * L * .30, y * .3, L * .42)), b + V((s * L * .36, y * .5, L))], [wd, wd * .85, 0], .55, (s * .3, -1, 0), 0, IR if j == 0 else 'metal', 1.), 2)
    U.use('base', 'fore' + sd); T(ball(.042, el, 1, 6, 4), 'ink', .4)
    if s < 0: limb(el, w, [(-.10, .040), (.0, .066), (.30, .070), (.34, .058), (.92, .058), (.98, .074), (1.06, .060)], IR, 10, 1.1, .32, (s, -.5, 0), 22); limb(el.lerp(w, .93), el.lerp(w, 1.06), [(0, .060), (.3, .080), (.7, .080), (1, .060)], 'metal', 10, .6, .32, (s, -.5, 0), 22)
    else: limb(el, el.lerp(w, .52), [(-.10, .040), (.0, .066), (.4, .070), (.95, .062), (1.0, .046)], IR, 10, 1.1, .32, (s, -.5, 0), 22); forearm(el.lerp(w, .4), w, .032, (.5, 1, 0))
    leaf([el + V((0, .02, -.07)), el + V((s * .015, .085, .0)), el + V((s * .02, .115, .13))], [.034, .034, 0], .6, (1, 0, 0), 0, IR, .9)
U.use('base', 'hand_R'); fist(grip_frame(GR, (0, -1, 0), ELB[-1]), -1, IR, 1.15, .029)
for i in range(3): p = GR + V((-.046, .032 - .034 * i, -.012)); detail(leaf([p, p + V((-.045, -.004, -.02))], [.013, 0], .8, (0, 0, 1), 0, 'metal', .5))
U.use('base', 'hand_L'); w = WR[1]; T(loft([kr(w + V((0, 0, z)), rx, y, y, .004, 8) for z, rx, y in ((.04, .030, .036), (.0, .030, .040), (-.05, .026, .050), (-.085, .024, .046))], smooth=25), 'bone', .8)
U.use('base', 'claw_L'); claws(frame(V((.49, -.015, .885)), (0, -.10, -1), (1, 0, 0)) , 1, 1.25, 4, .215, .0145, .36, .75, 'bone', 'glow', True, False)

# ------------------------------------------------------------------ hips and legs: a pointed fauld, black legs behind blade-shaped plates, long shoes
U.use('base', 'hips')
o = T(loft([kr((0, .0, z), rx, yf, yb, k, 14, 0, 2.3) for z, rx, yf, yb, k in ((1.175, .110, .095, .095, 0), (1.13, .150, .120, .115, .008), (1.07, .172, .138, .130, .014), (1.065, .150, .12, .11, 0))], smooth=25), IR, 1.)
T(loft([kr((0, .0, z), rx, y, y * .95, 0, 14, 0, 2.3) for z, rx, y in ((1.045, .155, .125), (1.052, .176, .146), (1.088, .174, .144), (1.095, .150, .12))], smooth=30), 'leather', .7)
T(move(plate([(-.062, .0), (-.034, .040), (.034, .040), (.062, 0), (0, -.080)], .022, crown=.020, smooth=0), (0, -.152, 1.072)), 'metal', .8)
for s, sd in SD:            # tassets: two long points over each hip
    for j, (a, ln, wd) in enumerate(((1.62, .40, .105), (.92, .33, .085), (2.30, .34, .09))):
        def fn(u, v, a=a, ln=ln, wd=wd): q = u * 2 - 1; b = a + q * wd / .17; r = .178 + .075 * v; L = ln * (1 - .46 * abs(q)); return V((s * S(b) * r, -C(b) * r * .86, 1.085 - L * v)) + V((s * S(a), -C(a), 0)) * (.020 * (1 - abs(q)))
        sheet(fn, 2, 3, .013, IR, 'ink', 1.1, 10, ref=(0, 0, .9)); leaf([fn(.5, .10) + V((s * S(a), -C(a), 0)) * .006, fn(.5, .55) + V((s * S(a), -C(a), 0)) * .006, fn(.5, 1.0) + V((0, 0, -.012))], [.010, .014, .012], .7, (s * S(a), -C(a), 0), 0, 'metal', .5)
    ragsheet(lambda u: V((s * (.165 - .015 * (2 * u - 1) ** 2), mix(-.10, .12, u), 1.05)), lambda u: V((s, 0, 0)), .62, 3, 4, .40, .10, 1.2, .015, 21 + s, pal='clothD', inner='clothD', ref=(0, 0, .9))
    h, k, a = HIP[s], KNEE[s], ANK[s]
    U.use('base', 'thigh' + sd); limb(h, k, [(-.06, .07), (.05, .092), (.5, .074), (.9, .056), (1.05, .05)], 'clothD', 9, 1., .12, (0, -1, 0), 35)
    leaf([h.lerp(k, .16) + V((s * .012, -.072, 0)), h.lerp(k, .42) + V((s * .012, -.088, 0)), h.lerp(k, .82) + V((s * .006, -.070, 0))], [.066, .078, .030], .42, (s * .35, -1, .1), 0, IR, 1.)
    U.use('base', 'shin' + sd); limb(k, a, [(-.04, .050), (.06, .056), (.3, .066), (.9, .044), (1.02, .042)], 'clothD', 9, 1., .1, (0, -1, 0), 35)
    keep(leaf([k + V((s * .004, -.070, .165)), k + V((0, -.095, .045)), k + V((0, -.078, -.10)), a + V((0, -.062, .10)), a + V((0, -.076, -.035))], [0, .072, .078, .052, .030], .55, (s * .22, -1, 0), 0, IR, 1.2), 1.5)
    leaf([k + V((0, -.128, .062)), k + V((0, -.128, .0)), k + V((0, -.102, -.075))], [.028, .040, 0], .6, (0, -1, .2), 0, 'metal', .8)
    for z in (.25, .50): p = k.lerp(a, z + .1); T(loft([kr(p + V((0, .0, dz)), r, r, r * 1.05, 0, 9) for dz, r in ((-.022, .056 - z * .02), (-.018, .068 - z * .02), (.018, .070 - z * .02), (.022, .058 - z * .02))], smooth=25), 'leather', .5)
    U.use('base', 'foot' + sd); shoe(a, s * .16, 1.08, 1.12, IR, .33)

# ------------------------------------------------------------------ cloth: the long cloak, the tabard, a tail of grave rags
U.use('base', 'cape')
def ct(u): a = mix(-1.42, 1.42, u); return V((S(a) * .300, .015 + C(a) * .150, 1.705 - .05 * abs(S(a)) ** 2))
n0 = len(F.new); ragsheet(ct, lambda u: V((S(mix(-1.2, 1.2, u)) * .62, 1, 0)), 1.60, 6, 8, .24, .34, 1.15, .060, 3, lens=[.80, .94, .88, 1.0, .90, .78], ink=1.6, pleat=.026, floor=.05); U.chain(F.new[n0:], 'cape', 'cape2', 'cape3')
n0 = len(F.new); U.use('base', 'tabard'); ragsheet(lambda u: V((mix(-.125, .125, u), -.158 + .03 * (2 * u - 1) ** 2, 1.075)), lambda u: V((0, -1, 0)), .82, 3, 7, .26, .085, 1.0, .016, 5, lens=[.84, 1.0, .72], ref=(0, 1, .9), ink=1.3); U.chain(F.new[n0:], 'tabard', 'tabard2')
U.use('base', 'chain'); C0 = V((.17, -.12, 1.03))
for i in range(4): p = C0 + V((.012 * i, -.012, -.03 - .062 * i)); q = (1, 0, 0) if i % 2 else (0, 1, 0); detail(leaf([p + V((0, 0, .040)), p, p + V((0, 0, -.040))], [.010, .021, .010], .5, q, 0, 'metal', .6))
leaf([C0 + V((.05, -.012, -.25)), C0 + V((.05, -.02, -.31)), C0 + V((.05, -.012, -.42))], [.012, .034, 0], .6, (.4, -1, 0), 0, 'glow', .6)      # a bound soul at its end

# ------------------------------------------------------------------ the blade
SM = frame(GR, (0, -1, 0), (-1, 0, 0))
def W(o): o.data.transform(SM); o.data.update(); return o
U.use('base', 'sword'); W(T(tube([(0, 0, -.19), (0, 0, -.05), (0, 0, .085)], [.018, .022, .019], 8, 5), 'leather', .5)); leaf([(0, 0, -.18), (0, 0, -.225), (0, 0, -.30)], [.022, .038, 0], .7, (0, -1, 0), 0, 'metal', .8, 0, SM)
for s in (-1, 1): leaf([(0, 0, .090), (s * .10, 0, .100), (s * .165, 0, .165), (s * .175, 0, .27)], [.030, .024, .022, 0], .7, (0, -1, 0), 0, IR, .9, 0, SM)
leaf([(0, 0, .05), (0, 0, .11), (0, 0, .20)], [0, .032, 0], 1., (0, -1, 0), 0, 'metal', .7, 0, SM)
def bl(zl, wr, wl):
    W(T(loft([[V((a, 0, z)), V((0, -.012, z)), V((-b, 0, z)), V((0, .012, z))] for z, a, b in zip(zl, wr, wl)], smooth=0), 'steel', 1.2))
    leaf([(0, 0, .14), (0, 0, .30), (0, 0, 1.02), (0, 0, 1.22)], [.012, .017, .014, 0], 1.15, (0, -1, 0), 0, IR, 0, 0, SM, .015)
U.use('blade_good', 'sword'); bl([.11, .20, .30, .34, .38, .80, 1.18, 1.22, 1.26, 1.36, 1.54], [.040, .044, .060, .034, .046, .054, .060, .038, .056, .044, 0], [.040, .044, .060, .034, .046, .054, .060, .060, .052, .040, 0])
U.use('blade_worn', 'sword'); bl([.11, .20, .30, .34, .38, .55, .59, .63, .80, .93, .97, 1.01, 1.18, 1.22, 1.26, 1.36, 1.40], [.040, .044, .060, .034, .046, .049, .022, .050, .054, .055, .056, .057, .060, .038, .056, .044, .010], [.040, .044, .060, .034, .046, .049, .050, .050, .054, .055, .026, .057, .060, .060, .052, .020, -.004])

# ------------------------------------------------------------------ the shield: a coffin lid
U.use('base', 'shield'); SF = frame((.605, -.005, 1.085), (.0, .04, 1), (1, -.0, .02))
def G(o): o.data.transform(SF); o.data.update(); return o
OUT = [(-.115, .385), (0, .43), (.115, .385), (.225, .165), (.165, -.17), (.095, -.45), (0, -.50), (-.095, -.45), (-.165, -.17), (-.225, .165)]
sy = lambda x, z: -.055 + .34 * abs(x) ** 1.25 + .04 * (z / .5) ** 2
def pl(k, dy=0.): return [V((x * k, sy(x * k, z * k) + dy, z * k)) for x, z in OUT]
fc = G(T(loft([pl(.02), pl(.35), pl(.70), pl(1.)] + [[p + V((0, .022, 0)) for p in pl(1.)], pl(.5, .03), pl(.02, .03)], smooth=12), 'field', 1.4)); keep(fc, 2)
rs = []; P = pl(1.); n = len(P)
for i, p in enumerate(P):
    t = (P[(i + 1) % n] - P[i - 1]).normalized(); o_ = V((-t.z, 0, t.x)); o_ = o_ if o_.dot(V((p.x, 0, p.z))) > 0 else -o_; rs.append([p + o_ * .020, p + V((0, -.024, 0)) - o_ * .006, p - o_ * .040 + V((0, -.006, 0)), p + V((0, .030, 0))])
G(T(loft(rs, closed=True, smooth=15), IR, 1.3))
for x, z in ((0, .435), (.225, .17), (-.225, .17), (0, -.50)):
    d = V((x, 0, z)).normalized(); d = V((d.x, 0, 0)).normalized() if abs(x) > .1 else d; b = V((x, sy(x, z) - .012, z)) - d * .03; G(leaf([b - d * .035, b + d * .02, b + d * (.11 if z != -.50 else .15)], [.012, .030, 0], .6, (0, -1, 0), 0, 'metal', .8))
g0 = SF.inverted() @ ELB[1].lerp(WR[1], .45); G(T(tube([(0, .04, .14), (0, .06, 0), (0, .04, -.14)], [.03, .022, .03], 5, 3), 'leather', .4))

# ------------------------------------------------------------------ worn
U.use('W_0', 'shield')
for pts in ([(-.19, .24), (-.10, .17), (-.12, .10), (-.03, -.02)], [(.14, -.10), (.08, -.17), (.10, -.24), (.03, -.36)]): G(leaf([V((x, sy(x, z) - .006, z)) for x, z in pts], [.017, .012, .010, 0], .5, (0, -1, 0), 0, 'ink', 0))
U.use('W_0', 'chest'); paint([bp], frame((0, 0, 1.58), (0, 0, 1), (.55, -1, .1)), [(.10, .08), (.12, .05), (.07, .00), (.085, -.03), (.03, -.09), (.055, -.02), (.04, .01)], 'ink', .007)
p, d = V((-.10, .13, 1.56)), V((-.35, 1, .45)).normalized(); T(tube([p - d * .05, p + d * .30], [.0095] * 2, 5, 2), 'leather', .6)
for a in (0, 1): n_ = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .19, p + d * .24, p + d * .33], [.004, .032, .024], .12, n_, 0, 'fur', .5)

# ------------------------------------------------------------------ element: runes on the blade, and the kits. His own storm: rods on the collar, a bolt from the claw
U.use('base', 'sword')
for i in range(5): z = .36 + .17 * i; q = .010 * (1 if i % 2 else -1); detail(leaf([(q, 0, z), (-q, 0, z + .045), (q, 0, z + .065), (-q * .5, 0, z + .115)], [.002, .0075, .0065, 0], 1.6, (0, -1, 0), 0, 'glow', 0, 0, SM, .0185))
U.use('E_Storm_1', 'chest')
for s in (-1, 1): p = collar(.5 + s * .215, 1.); kits_rod = rod(p - V((0, 0, .06)), (s * .35, .35, 1), .24)
U.use('E_Storm_2', 'hand_L')
for a, L in ((0, .34), (2.1, .28), (4.2, .30)): bolt(WR[1] + V((C(a) * .03, S(a) * .03, .10)), (C(a) * .55, S(a) * .55, -1), (-S(a), C(a), 0), L, .030, (C(a), S(a), 0), 3, .20)
U.kit(crest={'at': hp((0, .012, .055)), 'k': 1.0, 'rot': (.08, 0, 0)}, shoulders=[{'at': SH[s] + V((s * .115, .025, .10)), 's': s, 'k': 1.1, 'bone': 'arm' + sd} for s, sd in SD],
      weapon={'M': SM @ Matrix.Diagonal((1.35, 1.3, 1.22, 1)), 'bone': 'sword'}, sign={'M': SF @ Matrix.Translation((0, 0, .01)) @ Matrix.Diagonal((.74, 1, .86, 1)), 'bone': 'shield', 'on': [fc]},
      rim={'bone': 'shield', 'points': [(SF @ V((x, sy(x, z), z)), SF.to_3x3() @ V((x, 0, z * .3)), 1.) for x, z in ((.20, .05), (.14, -.27), (-.20, .05), (-.14, -.27))]},
      back={'at': (0, .19, 1.60), 'k': 1.0}, feet={'k': 1.0})
def die(u):         # the old fall, but the arm with the coffin lid comes to lie flat
    U.old['act_die'](u); rekey(u, 'fore_L', {f: (-.08, 0, .10) for f in (27, 31, 35, 48)})
A = U.old; U.finish([('idle', A['act_idle'], True), ('walk', A['act_walk'], True), ('attack', A['act_attack'], False), ('ability', A['act_ability'], False), ('die', die, False)])
