"""Drogath Stonejaw, Ink Legend: a stone grin on a mountain that stands up straight. An old champion of the pits: his whole lower jaw is a carved block of stone with two great tusks,
bolted on with gold; one eye is dead, his topknot is grey, he wears his side's colour as a heavy cloak thrown over one shoulder, and the helmets of those he beat on his belt.
The cleaver is as long as he is tall. Chest out, chin up: the other orcs hunch, he never has. Gold: hinges, clasp, champion's belt, the back of the blade."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_orcs_ink import *
from race_dwarves_ink import rest_fist
SH, ELB, HND = {s: V((s * .68, .03, 2.15)) for s in (-1, 1)}, {s: V((s * .86, .07, 1.66)) for s in (-1, 1)}, {s: V((s * .91, -.05, 1.20)) for s in (-1, 1)}
HIP, KNEE, ANK = {s: V((s * .21, 0, 1.24)) for s in (-1, 1)}, {s: V((s * .285, -.05, .71)) for s in (-1, 1)}, {s: V((s * .31, .04, .17)) for s in (-1, 1)}
HC, HK = V((0, -.25, 2.60)), 1.58; HM = place(HC, HK, (.0, 0, 0)); JH = HM @ V((0, .015, -.050))
NEW = {'hips': (0, 0, 1.30), 'spine': (0, 0, 1.48), 'chest': (0, .0, 1.78), 'head': (0, -.08, 2.36), 'jaw': JH, 'hair': HM @ V((0, .07, .13)), 'cape': (.10, .36, 2.20),
    'arm_R': SH[-1], 'fore_R': ELB[-1], 'hand_R': HND[-1], 'cleaver': HND[-1], 'arm_L': SH[1], 'fore_L': ELB[1], 'hand_L': HND[1], 'tabard': (0, -.27, 1.30), 'tabardB': (0, .24, 1.30),
    'thigh_R': HIP[-1], 'shin_R': KNEE[-1], 'foot_R': ANK[-1], 'thigh_L': HIP[1], 'shin_L': KNEE[1], 'foot_L': ANK[1]}
MORE = {'hair2': ('hair', HM @ V((0, .27, .10))), 'cape2': ('cape', (.08, .52, 1.60)), 'cape3': ('cape2', (.05, .60, 1.02)), 'sash': ('hips', (-.33, -.10, 1.38)), 'trophy': ('hips', (.36, -.10, 1.36)), 'pad_L': ('chest', SH[1]), 'pad_R': ('chest', SH[-1])}
def bones(B): return {**{k: (p, tuple(NEW.get(k, h))) for k, (p, h) in B.items()}, **{k: (p, tuple(h)) for k, (p, h) in MORE.items()}}
U = InkUnit('drogath_stonejaw', bones, old='grunt')
U.palette(skin=('#8c9a63', '#56643f', '#272e24'), skinD=('#68754a', '#404c31', '#1e251c'), hair=('#a7a1b0', '#645d72', '#2a2536'), stone=('#d6cab4', '#92867a', '#3f373a'), flesh=('#cdb98f', '#8f7a5a', '#4a3a30'),
          cloth=('#5b4650', '#3a2b37', '#1d1520'), hide=('#a27a52', '#6b4833', '#2e1c1c'), ownD=('#6b7088', '#44475c', '#1f1d2c'))        # an old orc's skin, gone grey; jaw stone; pale scars; dark breeches
FY = {-1: -.32, 1: .32}

# ------------------------------------------------------------------ body: a V that stands up straight, the breastbone its foremost point
U.use('base', 'chest')
def tor(z, y, rx, yf, yb, keel=0.): return kr((0, y, z), rx, yf, yb, keel, 18, 0, 2.35)
torso = T(loft([tor(1.22, .01, .29, .22, .23), tor(1.36, .0, .30, .24, .22), tor(1.50, -.02, .315, .27, .22, .008), tor(1.66, -.04, .36, .30, .26, .012), tor(1.84, -.05, .47, .335, .32, .018), tor(2.02, -.04, .575, .35, .36, .02), tor(2.16, .0, .60, .30, .36, .015), tor(2.28, .04, .47, .21, .31, .01), tor(2.37, .06, .28, .13, .22), tor(2.43, .07, .13, .07, .12)], smooth=46), 'skin', 1.5)
def tw(c): return {'hips': 1 - sm(1.34, 1.50, c.z), 'spine': sm(1.34, 1.50, c.z) * (1 - sm(1.60, 1.84, c.z)), 'chest': sm(1.60, 1.84, c.z)}
U.soft(torso, tw); front = ray([torso]); back = ray([torso], (0, -1, 0))
T(loft([kr((0, .02, 2.22), .27, .20, .20, 0, 12), kr((0, -.06, 2.38), .205, .17, .19, 0, 12), kr((0, -.17, 2.54), .165, .14, .18, 0, 12), kr((0, -.20, 2.60), .15, .12, .16, 0, 12)], smooth=50), 'skin', 1.)       # a bull's neck, held up
for s in (-1, 1):
    leaf([(s * .10, .02, 2.52), (s * .27, .06, 2.42), (s * .52, .06, 2.29)], [.10, .13, .05], .55, (s * .4, -.35, 1), 5, 'skin', .8, 45)
    leaf([front((s * .015, 0, 2.00)) + V((0, .04, 0)), front((s * .20, 0, 2.02)) + V((0, .01, 0)), front((s * .42, 0, 2.10)) + V((0, .05, 0))], [.115, .165, .07], .42, (s * .18, -1, .05), 5, 'skin', .9, 40)       # the chest: two slabs
    line(front, [(s * .015, 0, 1.865), (s * .17, 0, 1.835), (s * .33, 0, 1.87), (s * .45, 0, 1.97)], [.005, .026, .020, 0], 7)
    line(front, [(s * .29, 0, 1.76), (s * .25, 0, 1.62), (s * .27, 0, 1.52)], [0, .015, 0], 5)
    for j in (0, 1): line(front, [(s * .015, 0, 1.745 - .115 * j), (s * .10, 0, 1.73 - .115 * j), (s * .17, 0, 1.75 - .115 * j)], [.002, .013, 0], 4)
line(front, [(0, 0, 2.12), (0, 0, 1.84), (0, 0, 1.50)], [0, .015, 0], 5)
chestf = ray(list(F.groups['base']), (0, 1, 0), .008)
for P, w in (([(-.44, 0, 2.14), (-.30, 0, 2.02), (-.15, 0, 1.94)], .017), ([(-.36, 0, 2.16), (-.24, 0, 2.06), (-.11, 0, 1.99)], .012)): line(chestf, P, [0, w, 0], 6, 'flesh', .3, (0, -1, 0), .3, False)      # old scars

# ------------------------------------------------------------------ the head: his own, down to the lip
A = lambda o: on(HM, o)
U.use('base', 'head')
A(T(loft([kr((0, .03, -.075), .090, .10, .08, 0, 14), kr((0, .0, -.050), .118, .128, .115, .010, 14), kr((0, -.002, -.005), .122, .120, .127, .008, 14), kr((0, 0, .045), .116, .106, .130, .006, 14), kr((0, .015, .090), .096, .078, .116, .004, 14), kr((0, .035, .122), .064, .050, .085, .002, 14), kr((0, .045, .135), .015, .015, .02, 0, 14)], smooth=48), 'skin', 1.1))
for s in (-1, 1):
    A(leaf([(s * .018, -.128, -.010), (s * .060, -.128, -.004), (s * .112, -.092, .022)], [.020, .034, .006], .35, (s * .35, -1, 0), 0, 'ink', 0))       # the socket
    dead = s > 0
    A(leaf([(s * .026, -.141, -.009), (s * .058, -.141, -.004), (s * .096, -.112, .014)], [.008, .019, .001], .4, (s * .35, -1, .1), 0, 'mark' if dead else 'glow', 0))
    A(leaf([(s * .002, -.150, .012), (s * .050, -.160, .034), (s * .105, -.118, .068), (s * .140, -.045, .100)], [.022, .030, .024, 0], .85, (s * .3, -1, .35), 0, 'skin', .9, 30))        # the brow
    b = [(s * .012, -.172, .020), (s * .056, -.178, .044), (s * .112, -.132, .078), (s * (.175 if not dead else .150), -.080, .122)]; A(leaf(b, [.012, .024, .020, 0], .6, (s * .35, -1, .3), 0, 'hair', .7, 30))      # grey brows that stand off his face
    A(leaf([(s * .055, -.128, -.040), (s * .100, -.104, -.022), (s * .128, -.035, .014)], [.026, .030, .004], .5, (s * .6, -1, .15), 0, 'skin', .6, 30))
    e = [V(q) for q in ((s * .112, .0, .0), (s * .185, .030, .030), (s * .265, .040, .062), (s * .335, .030, .100))]; e = e if s < 0 else e[:2] + [V((.225, .035, .030))]        # his left ear was bitten off
    A(leaf(e, [.028, .042, .025, 0] if s < 0 else [.028, .042, .022], .35, (s * .35, -1, .1), 0, 'skin', .8, 40)); detail(A(leaf([e[0].lerp(e[1], .4) + V((0, -.012, 0)), e[1] + V((s * .012, -.015, 0)), e[2] + V((-s * .01, -.012, 0))], [.006, .017, 0], .3, (s * .35, -1, .1), 0, 'ink', 0)))
A(leaf([(.040, -.128, .115), (.052, -.172, .040), (.066, -.150, -.010), (.092, -.142, -.052)], [0, .010, .011, 0], .5, (.3, -1, 0), 0, 'flesh', .3))        # the scar over the dead eye
q4 = lambda w, y0, y1, z: [V((-w, y0, z)), V((0, y1, z + .004)), V((w, y0, z)), V((0, -.10, z))]
A(T(loft([q4(.017, -.122, -.150, .020), q4(.028, -.128, -.184, -.012), q4(.050, -.130, -.190, -.032), q4(.034, -.132, -.164, -.046)], smooth=20), 'skin', .7))       # a nose broken flat
A(T(loft([kr((0, -.02, -.045), .122, .132, .06, 0, 12, 0, 2.4), kr((0, -.02, -.098), .130, .140, .06, 0, 12, 0, 2.4)]), 'ink', 0))
for x in (-.062, -.022, .022, .062): detail(A(leaf([(x, -.128 + abs(x) * .3, -.044), (x, -.126 + abs(x) * .3, -.078)], [.014, .003], .6, (0, -1, 0), 0, 'bone', .3)))

# ------------------------------------------------------------------ the jaw: one block of stone, wider than his skull, cut with a chisel
U.use('base', 'jaw')
JZ = [(-.066, .156, .164, .055), (-.092, .184, .196, .062), (-.160, .186, .208, .062), (-.222, .170, .206, .056), (-.254, .136, .172, .045)]
def jr(z):
    z = clamp(z, JZ[-1][0], JZ[0][0])
    for a, b in zip(JZ, JZ[1:]):
        if z >= b[0]: t = (z - a[0]) / (b[0] - a[0]); return [mix(p, q, t) for p, q in zip(a[1:], b[1:])]
def jp(a, z, off=0., n=3.6):     # a point on it: a = 0 in front, + to his left
    rx, yf, yb = jr(z); s_, c_ = S(a), C(a); k = (abs(s_) ** n + abs(c_) ** n) ** (-1 / n); return V((s_ * k * (rx + off), -.040 - c_ * k * ((yf if c_ > 0 else yb) + off), z))
jaw = A(keep(T(loft([[jp(2 * pi * i / 16, z) - V((0, .014 if i == 0 else 0, 0)) for i in range(16)] for z, *_ in JZ], smooth=22), 'stone', 1.5, back=('ink', lambda p: p.normal.z > .8)), 2))
for i, a in enumerate((-.86, -.50, -.165, .165, .50, .86)):       # square teeth, left standing when it was cut
    c, d = jp(a, -.076, -.022), V((C(a), S(a) * .8, 0)); A(T(plate([(-.024, 0), (-.021, .040 - .008 * (i % 2)), (.021, .040 - .008 * ((i + 1) % 2)), (.024, 0)], .036, smooth=0), 'stone', .6)); o = F.new[-1]; on(HM @ frame(c, UP, (S(a), -C(a), 0)), on(HM.inverted(), o))
def g(P, w): return A(leaf([jp(a, z, .004) for a, z in P], w, .5, (S(P[1][0]), -C(P[1][0]), 0), 0, 'ink', 0))
g([(0, -.150), (0, -.200), (0, -.250)], [0, .015, .004])                                      # the chisel's lines: a cleft chin, a grin
for s in (-1, 1):
    g([(s * .30, -.250), (s * .34, -.212), (s * .52, -.196), (s * .60, -.158)], [.004, .010, .008, 0])
    g([(s * .06, -.150), (s * .30, -.152), (s * .52, -.128)], [0, .012, 0])
    b = V((s * .136, -.180, -.130)); P = [b, b + V((s * .058, -.070, .024)), b + V((s * .088, -.082, .130)), b + V((s * .086, -.050, .255)), b + V((s * .064, -.010, .375))]         # the tusks: up past his eyes
    A(keep(T(tube(P, [.062, .068, .056, .036, 0], 6, 8, up=(0, -1, 0), smooth=30), 'stone', 1.4), 2)); d = (P[1] - P[0]).normalized()
    c = P[1] + V((s * .012, -.006, .030)); t = V((s * .25, -.10, 1)).normalized(); A(T(loft([ring(c + t * h, r, r, 9, 2, t.orthogonal().normalized(), t.cross(t.orthogonal()).normalized()) for h, r in ((-.026, .062), (-.022, .079), (.022, .075), (.026, .058))], smooth=30), 'metal', .8))       # a gold collar on each
    bd = lambda u, v: jp(s * mix(1.22, 1.92, u), mix(-.104, -.150, v) + .012 * S(u * pi), .010); A(sheet(bd, 6, 1, .012, 'metal', 'metal', .8, 30, ref=(0, -.05, -.12)))       # the strap that holds it, and its hinge
    h = V((s * .172, .012, -.064)); A(T(loft([ring(h + XX * s * x, r, r, 8, 2, YY, UP) for x, r in ((-.03, .058), (.012, .062), (.022, .050))], smooth=25), 'metal', 1.)); A(T(ball(.026, h + XX * s * .024, (1, 1, 1), 6, 4, 0), 'metal', .7))
    detail(A(T(ball(.017, jp(s * 1.34, -.127, .014), (1, 1, 1), 5, 3, 0), 'metal', .5)))
    U.use('base', 'head'); A(leaf([(s * .130, .010, -.060), (s * .138, .006, -.005), (s * .122, .010, .062)], [.034, .038, 0], .30, (s, -.2, 0), 0, 'metal', .8)); U.use('base', 'jaw')

# ------------------------------------------------------------------ the topknot
U.use('base', 'hair'); kn = V((0, .070, .128))
A(T(loft([ring(kn + V((0, .010, z)), r, r * .95, 9) for z, r in ((-.012, .040), (.0, .052), (.034, .048), (.044, .036))], smooth=30), 'metal', .8))
for x, dz, L, w, k in ((0, .125, 1.0, .055, 0), (-.045, .095, .86, .045, 1), (.045, .10, .90, .045, 2), (.0, .075, .70, .05, 3)):
    o = A(leaf([kn + V((x * .3, .01, .030)), kn + V((x * .8, .035, .030 + dz)), kn + V((x * 1.2, .19 * L, .030 + dz * .75)), kn + V((x * 1.5, .33 * L, -.09 * L)), kn + V((x * 1.3, .37 * L, -.29 * L)), kn + V((x, .34 * L, -.44 * L))], [.022, w * .85, w, w * .95, w * .7, 0], .55, (x * 14, .4, 1), 9, 'hair', .9, 50)); U.chain(o, 'hair', 'hair2', axis=(0, 1, -.35))

# ------------------------------------------------------------------ arms: bare; a gold ring on the right one, wrapped wrists
for s, sd in ((-1, '_R'), (1, '_L')):
    sh, el, hn = SH[s], ELB[s], HND[s]
    U.use('base', 'arm' + sd); arm_up(sh, el, .215, s, sh_ball=1.12)
    X = V((s * .80, -.60, 0)).normalized(); f = ray([F.new[-1]], (-s * .75, .66, 0), .004)
    line(f, [sh.lerp(el, .50) + V((s * .02, -.12, 0)), sh.lerp(el, .60) + V((s * .10, -.06, 0)), sh.lerp(el, .54) + V((s * .16, .02, 0))], [0, .013, 0], 5, nrm=X)
    U.use('base', 'pad' + sd); T(ball(.215, sh + V((-s * .07, .0, .0)), (1.05, 1, 1.05), 9, 6), 'skin', .9)
    U.use('base', 'fore' + sd); arm_low(el, hn, .195, s); straps(el, hn, .195, .128, 3, .024, 'leather', .22, .58, .94)
    U.use('base', 'hand' + sd); orc_fist(rest_fist(hn, s), s, 2.35)
    if s < 0:
        U.use('base', 'arm_R'); limb(sh.lerp(el, .60), sh.lerp(el, .84), [(0, .196), (.12, .222), (.5, .228), (.88, .214), (1, .186)], 'metal', 10, 1., .20, (s * .75, -.65, 0), 35)
        for k, (a, b) in enumerate(((.10, .34), (.20, .44))): line(f, [sh.lerp(el, a) + V((-.02 - .05 * k, -.18, 0)), sh.lerp(el, (a + b) / 2) + V((-.10 - .03 * k, -.12, 0)), sh.lerp(el, b) + V((-.17, -.03, 0))], [0, .015, 0], 5, 'flesh', .3, X, .3, False)
    else:
        U.use('base', 'fore_L'); limb(el.lerp(hn, .06), el.lerp(hn, .60), [(0, .225), (.10, .240), (.5, .224), (.92, .178), (1, .168)], 'iron', 10, 1.2, .24, (s * .85, -.35, 0), 60); limb(el.lerp(hn, .55), el.lerp(hn, .66), [(0, .180), (.3, .192), (.7, .188), (1, .172)], 'metal', 9, .7, .22, (s * .85, -.35, 0), 30)

# ------------------------------------------------------------------ legs: long, in dark breeches; one shin in iron
for s, sd in ((-1, '_R'), (1, '_L')):
    hp, kn_, an = HIP[s], KNEE[s], ANK[s]; D = V((S(FY[s]), -C(FY[s]), 0))
    U.use('base', 'thigh' + sd); limb(hp + V((0, .01, .10)), kn_ - V((0, 0, .03)), [(0, .16), (.22, .205), (.55, .190), (.85, .140), (1, .115)], 'cloth', 10, 1.3, .20, D)
    U.use('base', 'shin' + sd); boot(kn_, an, FY[s], 1.50, cuff=0, pal='leather', shin='hide' if s < 0 else 'leather')
    if s < 0: straps(kn_, an, .158, .128, 4, .020, 'leather', .32, .18, .86, .6)
    else: limb(kn_ + V((0, 0, .0)), an + V((0, 0, .05)), [(0, .150), (.10, .172), (.5, .160), (.9, .132), (1, .142)], 'iron', 10, 1.2, .24, D, 60, back=('leather', lambda p, D=D: p.normal.dot(D) < -.45)); limb(kn_ + V((0, 0, .03)), kn_ - V((0, 0, .055)), [(0, .150), (.3, .186), (.7, .182), (1, .160)], 'metal', 10, .8, .24, D, 30, back=('leather', lambda p, D=D: p.normal.dot(D) < -.45))
    if s < 0: leaf([kn_ + V((0, -.13, .12)) + D * .02, kn_ + D * .19, kn_ + D * .15 - V((0, 0, .14))], [.075, .105, 0], .35, D + V((0, 0, .1)), 0, 'hide', .9)
    U.use('base', 'foot' + sd); foot(an, FY[s], 1.52, 'leather', h=.14)

# ------------------------------------------------------------------ the girdle, the champion's plate, the cloths
U.use('base', 'hips')
def bl(z, k): return kr((0, -.005, z), .315 * k, .255 * k, .245 * k, 0, 18, 0, 2.35)
T(loft([bl(1.245, .97), bl(1.26, 1.07), bl(1.36, 1.08), bl(1.375, .99)], smooth=30), 'leather', 1.)
for i, (z0, z1, k) in enumerate(((1.355, 1.475, 1.10), (1.455, 1.56, 1.06), (1.545, 1.635, 1.03))): U.soft(T(loft([bl(z0, k * .96), bl(z0 + .018, k + .035), bl(z1 - .03, k + .03), bl(z1, k * .95)], smooth=30), 'field', 1.), tw)       # his side's cloth wound three times round the waist
PL = [(-.205, .02), (-.150, .105), (-.055, .130), (0, .115), (.055, .130), (.150, .105), (.205, .02), (.140, -.075), (.050, -.105), (0, -.150), (-.050, -.105), (-.140, -.075)]
T(move(plate(PL, .045, crown=.040, smooth=25), (0, -.310, 1.345)), 'metal', 1.2); pf = ray([F.new[-1]])
for s in (-1, 1): line(pf, [(s * .018, 0, 1.290), (s * .080, 0, 1.302), (s * .118, 0, 1.352), (s * .092, 0, 1.425)], [.008, .022, .016, 0], 7, 'ink', 0, (0, -1, 0), .3, False)       # two tusks on it
def flap(a, L, w, pal):
    d = V((S(a), -C(a), 0)); b = V((S(a) * .32, -C(a) * .25, 1.28)); s = 1 if a > 0 else -1; o = leaf([b, b + d * .085 - V((0, 0, L * .5)), b + d * .115 - V((0, 0, L))], [w * .9, w, w * .72], .13, d, 0, pal, 1.)
    U.soft(o, lambda c, s=s: {'hips': 1 - .75 * sm(1.28, .85, c.z), 'thigh_L' if s > 0 else 'thigh_R': .75 * sm(1.28, .85, c.z)})
for a, L, w, pal in ((1.05, .42, .125, 'hide'), (1.62, .46, .135, 'leather'), (2.2, .42, .125, 'hide'), (-1.05, .42, .125, 'hide'), (-1.62, .46, .135, 'leather'), (-2.2, .42, .125, 'hide')): flap(a, L, w, pal)
U.use('base', 'tabard'); lo = cloth([(0, -.275, 1.29), (0, -.36, 1.05), (0, -.385, .74), (0, -.40, .36)], lambda t: .185 + .085 * t, 8, 6, .030, .20, 1.8, curl=.06, point=.20, seed=2, thick=.015)
U.use('base', 'tabardB'); cloth([(0, .245, 1.29), (0, .33, 1.06), (0, .36, .80), (0, .38, .55)], lambda t: .22 + .05 * t, 8, 4, .030, .22, 2.4, nrm=(0, 1, 0), curl=.06, seed=9, thick=.015)
U.use('base', 'sash'); K0 = V((-.350, -.115, 1.365)); T(ball(.100, K0, (.75, 1, 1.05), 7, 5, 25), 'field', 1.)          # the sash's knot on his right hip, two long tails
for dy, dx, L, w, sd_ in ((-.055, -.05, .74, .120, 5), (.065, -.03, .60, .105, 6)): cloth([K0 + V((-.01, dy * .4, -.02)), K0 + V((-.09 + dx * .3, dy, -L * .35)), K0 + V((-.115 + dx, dy * 1.6, -L * .7)), K0 + V((-.11 + dx, dy * 2.0, -L))], lambda t, w=w: w * (.55 + .75 * t), 4, 4, .022, .30, 1.6, nrm=(-1, -.15, 0), seed=sd_, thick=.014)

# ------------------------------------------------------------------ trophies: what is left of three champions
def helm_a(M):      # a tall knight's helm with a black slit and a dent
    a = [kr((0, 0, z), r, r * 1.05, r, .022 * (z < .12), 10) for z, r in ((-.095, .078), (-.03, .088), (.055, .086), (.115, .058), (.150, .012))]
    return on(M, [T(loft(a, smooth=45), 'plate', .9), leaf([(-.075, -.050, .020), (-.03, -.098, .010), (.03, -.098, .010), (.075, -.050, .020)], [.006, .014, .014, .006], .4, (0, -1, 0), 0, 'ink', 0), leaf([(0, -.114, .012), (0, -.110, -.080)], [.010, .008], .5, (0, -1, 0), 0, 'brass', .4)])
def helm_b(M):      # a round cap with one horn left
    a = [kr((0, 0, z), r, r, r, 0, 10) for z, r in ((-.050, .098), (-.015, .104), (.05, .086), (.095, .046), (.110, .008))]
    return on(M, [T(loft(a, smooth=45), 'iron', .9), T(loft([ring((0, 0, z), r, r, 10) for z, r in ((-.060, .098), (-.054, .114), (-.022, .114), (-.016, .10))], smooth=30), 'brass', .6), spike((.085, 0, .03), (1, 0, .4), .17, .034, 'bone', .7, (-.03, 0, .07))])
U.use('base', 'trophy')
helm_a(place((.415, -.130, 1.145), 1.18, (.10, .10, .75))); helm_b(place((.43, .100, 1.10), 1.10, (-.10, .15, 1.5)))
for p, q in (((.355, -.115, 1.36), (.41, -.130, 1.30)), ((.35, .08, 1.36), (.42, .10, 1.20))): T(tube([p, q], [.016, .016], 5, 2), 'leather', .4)
U.use('base', 'hips')
SW = frame((-.375, .10, 1.30), (-.16, .20, -1), (-1, -.25, 0)); on(SW, [leaf([(0, 0, -.10), (0, 0, .26), (.035, 0, .34)], [.045, .042, .0], .2, (0, -1, 0), 0, 'steel', .8), T(tube([(0, 0, -.12), (0, 0, -.26)], [.022, .024], 6, 2), 'leather', .4), leaf([(-.10, 0, -.11), (.10, 0, -.11)], [.022, .022], .9, (0, -1, 0), 0, 'brass', .5)])      # a sword snapped in half

# ------------------------------------------------------------------ the cloak: across the chest, over the left shoulder, down to his calves
U.use('base', 'chest'); body_f = ray(list(F.groups['base'][:0]) + [o for o in F.groups['base'] if o['bone'] == 'chest'], (0, 1, 0), .022)
CL_ = spline([(.50, 0, 2.30), (.27, 0, 2.10), (.03, 0, 1.83), (-.16, 0, 1.58), (-.27, 0, 1.40)], 13)
def swath(u, v):
    i = v * 12; k = min(11, int(i)); c = CL_[k].lerp(CL_[k + 1], i - k); d = (CL_[k + 1] - CL_[k]).normalized(); n = V((-d.z, 0, d.x)); b = u * 2 - 1; w = mix(.215, .135, sm(0, 1, v)); p = body_f(c + n * b * w); return p + V((0, -.030 * abs(S(b * 3.6 + v * 1.5)) - .012, 0))
o = keep(sheet(swath, 8, 10, .014, 'field', 'lining', 1.3, 55, ref=(0, .3, 1.8)), 1.6); U.soft(o, tw)
TOP = [V(p) for p in ((.70, .06, 2.38), (.52, .27, 2.42), (.24, .38, 2.40), (-.06, .43, 2.30), (-.34, .43, 2.14), (-.57, .27, 1.98))]; HEM = [V(p) for p in ((.82, .52, .52), (.58, .78, .42), (.24, .90, .36), (-.08, .92, .36), (-.40, .85, .42), (-.74, .58, .54))]; MID = [V(p) for p in ((.82, .34, 1.45), (.58, .60, 1.45), (.24, .72, 1.45), (-.08, .74, 1.42), (-.38, .68, 1.36), (-.69, .40, 1.34))]
T1, M1, H1 = (spline(q, 41) for q in (TOP, MID, HEM)); rgc = random.Random(5); jag = [rgc.uniform(0, 1) for _ in range(23)]
def ck(u, v):
    i = u * 40; k = min(39, int(i)); f = lambda q: q[k].lerp(q[k + 1], i - k); a, m, h = f(T1), f(M1), f(H1); j = jag[int(round(u * 22))]; t = v * (1 - (.16 * j + .05 * (int(round(u * 22)) % 2)) * sm(.6, 1, v)); m2 = m * 2 - (a + h) * .5
    p = a * (1 - t) ** 2 + m2 * 2 * t * (1 - t) + h * t * t; out = V(((u - .5) * -1.0, .9, 0)).normalized(); return p + out * (.085 * (.15 + t) ** .8 * (abs(S(u * pi * 5.5 + .3 * t)) * 2 - 1))
cp_ = keep(sheet(ck, 22, 10, .016, 'team', 'lining', 1.8, 55, ref=(0, -1, 1.4)), 1.6)
def cw(c):
    t = sm(2.22, 1.98, c.z) * sm(.16, .34, c.y); a, b = sm(1.98, 1.52, c.z), sm(1.40, .85, c.z); return {'chest': 1 - t, 'cape': t * (1 - a), 'cape2': t * a * (1 - b), 'cape3': t * a * b}
U.soft(cp_, cw)
U.use('base', 'pad_L'); sl = SH[1]; jg2 = [rgc.uniform(0, 1) for _ in range(13)]
def drape_(u, v):       # the part that lies over the shoulder and hangs over the arm
    b = u * 2 - 1; i = int(round(u * 12)); L = 1.02 - .10 * abs(b) - .16 * jg2[i] - .05 * (i % 2); q = v * L; r = .300; arc = 1.95 * r; f = .032 * (abs(S(u * pi * 3.5)) * 2 - 1) * sm(.2, .8, v)
    if q < arc: a = -.75 + q / r * (1.95 / 1.95); x, z = (r + f) * S(a), (r + f) * C(a) * .88 - .06 * max(0, C(a))
    else: a = -.75 + 1.95; x, z = (r + f) * S(a) + (q - arc) * .10, r * C(a) * .88 - (q - arc)
    return sl + V((x + .02, b * (.330 + .06 * v) * (1 - .18 * (1 - v)), z + .02 - .10 * abs(b) ** 1.8))
keep(sheet(drape_, 12, 8, .016, 'team', 'lining', 1.6, 50, ref=sl - V((.1, 0, .3))), 1.6)
sp_ = slabplate(sl + V((-.01, .01, .01)), 1, .355, .300, .15, -.62, 1.16, 'ownD', 'metal', 6, 4, 0, .034, .16, 1.6, .0, 6)      # one shoulder in dark iron, rimmed with gold
for u, v0, v1 in ((.50, .22, .80),): leaf([sp_(u, mix(v0, v1, t)) + (sp_(u, mix(v0, v1, t)) - sl).normalized() * .010 for t in (0, .5, 1)], [.004, .020, 0], .4, (.6, 0, .8), 0, 'ink', 0)
U.use('base', 'chest'); c0 = body_f((.40, 0, 2.20)) + V((0, -.055, 0)); nn = V((.35, -1, .30)).normalized(); Mb = frame(c0, V((0, .3, 1)), nn)
on(Mb, T(loft([ring((0, y, 0), r, r, 12, 2, XX, UP) for y, r in ((.04, .125), (-.004, .148), (-.026, .138), (-.034, .100))], smooth=25), 'metal', 1.1)); on(Mb, T(ball(.080, (0, -.034, 0), (1, .5, 1), 8, 5, 0), 'stone', .8))

# ------------------------------------------------------------------ the cleaver. Local x runs to the edge, z up the blade, the right fist at the origin
CM = Matrix((V((0, -1, 0)), V((1, 0, 0)), V((0, 0, 1)))).transposed().to_4x4(); CM.translation = HND[-1]
W = lambda o: on(CM, o)
U.use('base', 'cleaver'); W(T(tube([(0, 0, -.46), (.008, 0, 0), (0, 0, .40), (0, 0, .80)], [.046, .054, .052, .056], 8, 6), 'leather', .8))
W(slab((0, 0, -.42), (0, 0, -1), .20, .095, .085, (0, -1, 0), 12, 'stone', 1., .7, .08)); W(T(tube([(0, 0, -.44), (0, 0, -.38)], [.076, .076], 8, 2), 'metal', .6))
for zz in (-.22, .26, .46): detail(W(T(tube([(0, 0, zz - .018), (0, 0, zz + .018)], [.066, .066], 8, 2), 'hide', .4)))
BK_ = [(-.085, .66), (-.10, 1.10), (-.11, 1.60), (-.11, 2.10), (-.13, 2.42)]; ED = [(.20, 2.50), (.50, 2.44), (.565, 2.10), (.555, 1.70), (.505, 1.32), (.43, 1.02), (.36, .84), (.33, .70), (.10, .62)]
W(keep(T(plate(BK_ + ED, .070, smooth=20), 'ownD', 1.6), 2))
OUTER = [(.40, 2.555), (.635, 2.53), (.665, 2.10), (.655, 1.70), (.595, 1.29), (.515, .98), (.44, .78), (.40, .62)]; INNER = [(.325, .76), (.35, .87), (.42, 1.04), (.495, 1.33), (.540, 1.70), (.548, 2.09), (.485, 2.42)]
BITE = [(.657, 1.80), (.575, 1.765), (.570, 1.71), (.648, 1.66)]; BITE2 = [(.660, 2.29), (.575, 2.255), (.605, 2.215), (.663, 2.20)]; BITE3 = [(.565, 1.17), (.480, 1.15), (.475, 1.10), (.545, 1.06)]
for g_, add in (('blade_good', 0), ('blade_worn', 1)):
    U.use(g_, 'cleaver'); P = OUTER[:3] + BITE + OUTER[4:] if not add else OUTER[:2] + BITE2 + OUTER[2:3] + BITE + OUTER[4:5] + BITE3 + OUTER[5:]; W(T(plate(P + INNER, .026, smooth=20), 'steel', 1.2))
    if add: W(leaf([(.55, 0, 1.44), (.42, 0, 1.50), (.40, 0, 1.60), (.24, 0, 1.66)], [.013, .012, .009, 0], 6., (0, -1, 0), 0, 'ink', 0))
U.use('base', 'cleaver')
W(keep(T(plate([(-.125, .80), (-.145, 1.12), (-.160, 1.70), (-.165, 2.16), (-.300, 2.40), (-.215, 2.56), (.045, 2.56), (.050, 2.44), (-.040, 2.20), (-.050, 1.70), (-.035, 1.12), (-.020, .80)], .098, smooth=20), 'metal', 1.), 2))        # the gold back, with a hook
W(T(plate([(-.12, .58), (-.125, .78), (.06, .88), (.345, .90), (.365, .74), (.30, .64), (.12, .58)], .112, smooth=20), 'metal', 1.))
for y in (-1, 1): W(leaf([(.12, y * .038, 1.02), (.235, y * .038, 1.36), (.150, y * .038, 1.70), (.300, y * .038, 2.22)], [.008, .032, .030, 0], .35, (0, y, 0), 0, 'glow', 0))

# ------------------------------------------------------------------ worn: arrows in his back that he hasn't noticed, a rag round the arm, a crack in the jaw
U.use('W_0', 'chest'); ckf = ray([cp_], (0, -1, 0), .01)
for x, z_, r in ((-.20, 2.02, -.3), (.18, 1.98, .3)):
    p = ckf((x, 0, z_)); d = V((r, 1, .5)).normalized(); T(tube([p - d * .05, p + d * .42], [.014, .014], 5, 2), 'wood', .6)
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .26, p + d * .32, p + d * .46], [.005, .044, .032], .12, n, 0, 'mark', .5)
U.use('W_0', 'jaw'); A(leaf([jp(-.10, -.070, .006), jp(-.24, -.115, .006), jp(-.14, -.160, .006), jp(-.30, -.215, .006)], [.012, .012, .010, 0], .5, (-.2, -1, 0), 0, 'ink', 0))
U.use('W_0', 'fore_R'); straps(ELB[-1], HND[-1], .225, .205, 2, .045, 'own', .22, .22, .38)

# ------------------------------------------------------------------ elements; his own, Earth: the stone goes on growing, from the jaw to the shoulder to the blade
import kits; _crest = kits.crest
def crest_(e, lv):      # Earth needs nothing on his skull: the jaw is it; two stones behind the topknot when it takes him over
    if e != 'Earth': _crest(e, lv)
    elif lv: slab(V((-.07, .10, .06)), (-.7, .8, .8), .15, .065, .05, XX, 4); slab(V((.07, .10, .05)), (.7, .9, .6), .13, .060, .05, XX, 8)
kits.crest = crest_
U.kit(crest={'at': HM @ V((0, -.01, .0)), 'k': HK * .92, 'rot': (-.28, 0, 0)}, shoulders=[{'at': SH[s] + V((s * .09, .05, .17 if s < 0 else .34)), 's': s, 'k': 1.55, 'bone': b, 'first': s < 0} for s, b in ((-1, 'pad_R'), (1, 'pad_L'))],
      weapon={'M': CM @ Matrix.Translation((-.05, 0, .70)) @ Matrix.Diagonal((2.1, 3.6, 1.50, 1)), 'bone': 'cleaver', 'blade': False}, sign={'at': (0, -.42, .86), 'k': .66, 'bone': 'tabard', 'on': [lo]},
      back={'at': (0, .34, 2.16), 'k': 1.40}, feet={'k': 1.60})
U.use('E_Earth_0', 'pad_R'); slab(SH[-1] + V((.06, .10, .10)), (.10, .25, 1), .30, .13, .10, (-.3, -1, 0), 41); slab(SH[-1] + V((-.20, -.02, .02)), (-1, .05, .5), .24, .12, .10, (-.3, -1, .3), 44)
U.use('E_Earth_1', 'cleaver')
for i, (z_, L, w) in enumerate(((1.02, .16, .13), (1.52, .20, .16))): W(slab((-.06, 0, z_), (-1, 0, .5), L, w, .09, (0, -1, 0), 210 + i))
U.use('E_Earth_1', 'jaw')
for s in (-1, 1): A(slab(jp(s * .55, -.215, -.02), (s * .5, -.5, -.75), .085, .070, .05, (0, -1, 0), 230 + s))
U.use('E_Earth_2', 'cleaver')
for i, (x, z_, d, L, w) in enumerate(((-.08, 1.90, (-1, 0, .6), .26, .18), (.05, 2.36, (-.3, 0, 1), .28, .18), (.30, 2.26, (.4, 0, 1), .24, .16))): W(slab((x, 0, z_), d, L, w, .10, (0, -1, 0), 220 + i))
U.finish(actions=[(n, U.old['act_' + n], n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'die')])
