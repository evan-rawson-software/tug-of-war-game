"""Paladin, Ink Legend: an old lion with a halo. Bare-headed, a gold mane and beard; a wedge of a breastplate under shoulders ribbed like sun shells, greaves like bells,
a round shield with rays for a rim and a great maul. Silver: a stole down the chest, a long cloak, hem lines and rims of silver."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_humans_ink import *
HIP, KNEE, ANK = {s: V((s * .125, 0, .97)) for s in (-1, 1)}, {s: V((s * .150, -.025, .54)) for s in (-1, 1)}, {s: V((s * .165, .02, .11)) for s in (-1, 1)}
SH, ELB, HND = {s: V((s * .315, .01, 1.55)) for s in (-1, 1)}, {s: V((s * .385, .02, 1.245)) for s in (-1, 1)}, {s: V((s * .420, -.02, .965)) for s in (-1, 1)}
FY = {-1: -.26, 1: .26}; GR_ = V((0, -.02, -.08)); G = HND[-1] + GR_; HD = G + V((0, 0, 1.0)); HC = V((0, -.045, 1.80)); SO = V((.545, -.02, 1.10)); HA = V((0, .125, 1.895)); GL = V((0, -1.15, 0))
U = InkUnit('paladin', {'hips': (0, 0, 1.01), 'spine': (0, 0, 1.13), 'chest': (0, 0, 1.34), 'head': (0, 0, 1.64), 'halo': HA, 'arm_R': SH[-1], 'fore_R': ELB[-1], 'hand_R': HND[-1], 'arm_L': SH[1], 'fore_L': ELB[1], 'hand_L': HND[1],
    'shield': SO, 'thigh_R': HIP[-1], 'shin_R': KNEE[-1], 'foot_R': ANK[-1], 'thigh_L': HIP[1], 'shin_L': KNEE[1], 'foot_L': ANK[1], 'cape': (0, .16, 1.56), 'cape2': (0, .27, 1.10), 'cape3': (0, .35, .66), 'tab': (0, -.15, 1.06), 'tabB': (0, .15, 1.06), 'book': (.235, -.10, 1.00)})
U.old.update(HR=HND[-1], HL=HND[1], GR=G)
U.palette(hair=('#eab850', '#a8692c', '#46261f'), iron=('#7c829c', '#474b63', '#1f1d2c'))

# ------------------------------------------------------------------ body: a wedge from broad shoulders to a tight belt
U.use('base', 'chest')
def tor(z, rx, yf, yb, keel=0., y=0.): return kr((0, y, z), rx, yf, yb, keel, 16, 0, 2.5)
torso = T(loft([tor(.95, .175, .125, .13), tor(1.04, .165, .118, .125), tor(1.11, .152, .112, .115), tor(1.17, .160, .120, .120, .012), tor(1.30, .215, .152, .138, .030), tor(1.42, .262, .172, .150, .040), tor(1.50, .272, .160, .150, .030), tor(1.565, .220, .125, .135, .012), tor(1.62, .110, .095, .10), tor(1.68, .080, .078, .082)], smooth=32), 'plate', 1.3, back=('ink', lambda p: 1.085 < p.center.z < 1.165))
bw = lambda c: {'hips': 1 - sm(1.0, 1.11, c.z), 'spine': sm(1.0, 1.11, c.z) * (1 - sm(1.18, 1.34, c.z)), 'chest': sm(1.18, 1.34, c.z)}
U.soft(torso, bw); on = wrap_at([torso]); od = lambda a, z, l=.006: on(a, z, l)[0]
for k, (z0, r) in enumerate(((1.115, .010), (1.165, .016))):        # two lames at the waist, pointed in front
    rs = []
    for i in range(16): a = 2 * pi * i / 16; dz = -.040 * math.exp(-min(a, 2 * pi - a) ** 2 / .5); rs.append([od(a, z0 + .034) + V((0, 0, dz)), od(a, z0 + .030, r + .008) + V((0, 0, dz)), od(a, z0 - .026, r + .014) + V((0, 0, dz)), od(a, z0 - .030, 0) + V((0, 0, dz))])
    U.soft(T(loft(rs, smooth=30, closed=True), 'plate', .9), bw)
def stole(u, v):        # the broad stole down the breast, with a silver edge on each side
    x = (u * 2 - 1); z = mix(1.60, 1.10, v); a = x * mix(.62, .52, v); return od(a, z, .012)
U.soft(sheet(stole, 6, 7, .008, 'field', 'ink', .9, 32), bw)
for s in (-1, 1): U.soft(T(loft([[stole(.5 + s * .5, v) + V((s * x, y, 0)) for x, y in ((-.010, -.004), (.0, -.014), (.012, -.004), (.0, .008))] for v in [i / 7 for i in range(8)]], smooth=30), 'metal', .5), bw)
U.use('base', 'hips')
T(loft([[od(2 * pi * i / 16, z, l) for i in range(16)] for z, l in ((1.045, .0), (1.050, .026), (1.105, .026), (1.110, .0))], smooth=30), 'leather', .9)
BKL = [(C(2 * pi * i / 8 + pi / 8) * .052, S(2 * pi * i / 8 + pi / 8) * .052) for i in range(8)]; T(move(plate(BKL, .024, crown=.02, smooth=0), (0, -.158, 1.078)), 'metal', .8); T(ball(.022, (0, -.186, 1.078), (1, .6, 1), 6, 4, 0), 'glow', .3)
def skirt(u, v):        # a pleated skirt to the middle of the thighs
    a = u * 2 * pi; f = abs(S(a * 4)); q_ = 1.02 + (.26 + .16 * f) * v ** .7; return V((S(a) * .182 * q_, -C(a) * .132 * q_, 1.055 - (.275 + .055 * (1 - f)) * v))
sk = keep(sheet(skirt, 24, 2, .010, 'team', 'lining', 1.1, 50, True), 1.4)
def skw(c): t = sm(1.03, .76, c.z) * .85; s = clamp(c.x / .12, -1, 1); side = t * (.35 + .65 * abs(s)); return {'hips': 1 - side, 'thigh_L': side * (s + 1) / 2, 'thigh_R': side * (1 - s) / 2}
U.soft(sk, skw)
def tasset(s, j):
    z0 = 1.070 - .085 * j
    def fn(u, v): q = u * 2 - 1; b = s * (1.25 + q * .62); r = .200 + .030 * j; return V((S(b) * r * (1 + .16 * v), -C(b) * r * .80 * (1 + .16 * v), z0 - (.085 + .060 * (1 - abs(q)) ** .9) * v))
    sheet(fn, 6, 1, .012, 'plate', 'ink', 1., 25)
    detail(T(loft([[fn(i / 6, 1) + V((S(s * 1.2) * x, -C(s * 1.2) * x, z)) for x, z in ((.012, .002), (.004, -.012), (-.012, .0), (.004, .018))] for i in range(7)], smooth=30), 'metal', .5))
for s in (-1, 1):
    for j in (0, 1): tasset(s, j)
for s, sd in ((-1, '_R'), (1, '_L')):
    yw = FY[s] * .6; D = dirv(yw); X = V((C(yw), S(yw), 0)); k_, a_ = KNEE[s], ANK[s]; lp = k_.lerp
    U.use('base', 'thigh' + sd); h = HIP[s]; hp = h.lerp
    T(loft([kr(hp(k_, -.05), .098, .098, .108, 0, 12, yw), kr(hp(k_, .30), .098, .102, .106, .014, 12, yw), kr(hp(k_, .80), .072, .080, .072, .022, 12, yw), kr(hp(k_, .82), .056, .062, .058, .0, 12, yw), kr(hp(k_, 1.08), .050, .055, .054, 0, 12, yw)], smooth=40), 'plate', 1.1, back=('ink', lambda p: p.center.z < hp(k_, .81).z or p.normal.dot(D) < -.75))
    U.use('base', 'shin' + sd)          # a greave like a bell, its top a tall point over the knee
    T(loft([kr(lp(a_, -.02), .056, .060, .058, .010, 12, yw), kr(lp(a_, .14), .064, .064, .076, .018, 12, yw), kr(lp(a_, .40), .062, .060, .076, .018, 12, yw), kr(lp(a_, .66), .060, .060, .064, .016, 12, yw), kr(lp(a_, .88), .080, .088, .078, .018, 12, yw), kr(lp(a_, 1.02), .092, .112, .088, .026, 12, yw)], smooth=38), 'plate', 1.2, back=('ink', lambda p: p.normal.dot(D) < -.80))
    T(loft([kr(lp(a_, .98), .094, .114, .090, .026, 12, yw), kr(lp(a_, 1.0), .102, .124, .098, .028, 12, yw), kr(lp(a_, 1.05), .102, .124, .098, .028, 12, yw), kr(lp(a_, 1.06), .090, .110, .086, .024, 12, yw)], smooth=30), 'metal', .7)
    leaf([lp(a_, .34) + D * .080, lp(a_, .06) + D * .088, k_ + D * .092 + V((0, 0, .045)), k_ + D * .086 + V((0, 0, .150))], [0, .040, .058, 0], .34, D, 9, 'metal', .9, 45)
    for q in (-1, 1): leaf([k_ + X * q * .050 + D * .03, k_ + X * q * .088 - D * .02 + V((0, 0, .02)), k_ + X * q * .108 - D * .085 + V((0, 0, .065))], [.034, .030, 0], .3, X * q, 0, 'metal', .7)
    U.use('base', 'foot' + sd); shoe(a_, FY[s], 1.22, 1.0, 'plate')
    sh, el, hn = SH[s], ELB[s], HND[s]; fc = hn + GR_; d = (el - hn).normalized()
    U.use('base', 'hand' + sd); fist(grip_frame(fc, (0, 0, 1), el), s, 'metal', 1.14)
    U.use('base', 'arm' + sd); T(tube([sh, sh.lerp(el, .5), el], [.078, .070, .056], 10, 4), 'ink', .8); limb(sh.lerp(el, .10), sh.lerp(el, .92), [(0, .080), (.20, .092), (.6, .084), (1, .060)], 'field', 10, 1., .2)
    U.use('base', 'fore' + sd); T(ball(.060, el, (1, 1.05, .95), 8, 6), 'metal', .7); leaf([el + V((0, .02, .03)), el + V((s * .012, .085, .02)), el + V((s * .02, .185, .055))], [.046, .040, 0], .7, (0, 0, 1), 0, 'metal', .8)
    limb(hn + d * .055, el - d * .035, [(0, .043), (.10, .050), (.50, .064), (.82, .088), (.90, .088), (.86, .064)], 'plate', 12, 1.1, .30, (s * .8, -.4, .3), 38)
    limb(hn + d * .20, hn + d * .235, [(0, .080), (.15, .096), (.85, .100), (1, .086)], 'metal', 12, .6, .28, (s * .8, -.4, .3), 30)
    # shoulders: two shells of sun rays, the upper cream, the lower silver
    U.use('base', 'arm' + sd)
    for a in (-1.35, -.72, 0, .72, 1.35):       # the rays: broad silver blades fanned under the dome
        q = V((s * C(a), S(a) * .90, 0)); b = sh + V((-s * .070, 0, 0)); L = .335 + .045 * C(a); leaf([b + q * .10 + V((0, 0, .075)), b + q * .20 + V((0, 0, .050)), b + q * .285 + V((0, 0, -.035)), b + q * L + V((0, 0, -.135))], [.050, .074, .062, 0], .26, q + V((0, 0, 1.)), 0, 'metal', 1., 30)
    def dome(u, v):
        a = (u * 2 - 1) * 1.70; out = max(0., C(a)); e = math.exp(-(a / .30) ** 2); r = mix(.02, .235, v) * (1 + .20 * e * v); return sh + V((-s * .080 + s * r * C(a) * 1.05, r * S(a) * .92, .128 + .060 * out * S(min(1., v * 1.15) * pi * .8) - .145 * v ** 1.8 + .022 * e * v))
    keep(sheet(dome, 14, 4, .012, 'plate', 'ink', 1.3, 34, ref=sh - V((0, 0, .4))), 1.3)
    T(loft([[p + e * .012, p + V((0, 0, .014)), p - e * .022, p - V((0, 0, .012))] for p, e in [(dome(i / 14, 1), (dome(i / 14, 1) - dome(i / 14, .85)).normalized()) for i in range(15)]], smooth=30), 'metal', .6)
    leaf([sh + V((-s * .055, -.085, .105)), sh + V((-s * .080, -.075, .190)), sh + V((-s * .055, -.02, .285))], [.060, .058, 0], .22, (-s * .55, -.7, .2), 0, 'metal', .9)      # the plate that stands up beside the neck
    leaf([sh + V((-s * .050, .06, .105)), sh + V((-s * .075, .07, .180)), sh + V((-s * .050, .08, .265))], [.060, .058, 0], .22, (-s * .6, .7, .2), 0, 'metal', .9)

# ------------------------------------------------------------------ cloth: the tabards, the cloak
def panel(path, w0, w1, pt, fold=.026):
    P = spline(path, 41)
    def fn(u, v): a = u * 2 - 1; t = v * (1 - pt * abs(a)); i = min(int(t * 40), 39); c = P[i].lerp(P[i + 1], t * 40 - i); return c + V((a * mix(w0, w1, t), -fold * abs(S(a * 2.6)) * (.4 + t) * (1 if P[-1].y < 0 else -1), 0))
    return fn
U.use('base', 'tab'); tab = sheet(panel([(0, -.150, 1.055), (0, -.205, .90), (0, -.225, .68), (0, -.245, .42)], .098, .155, .22), 8, 6, .012, 'team', 'lining', 1.3, 45)
U.use('base', 'tabB'); sheet(panel([(0, .150, 1.055), (0, .185, .90), (0, .205, .68), (0, .225, .46)], .10, .15, .2), 6, 5, .012, 'team', 'lining', 1.1, 45)
U.use('base', 'chest'); U.chain(cape([(0, .145, 1.60), (0, .245, 1.28), (0, .31, .92), (0, .37, .55), (0, .45, .20)], lambda t: .270 + .255 * t + .05 * S(t * pi), 5.5, .115, 20, 8, twist=0), 'cape', 'cape2', 'cape3')
rs = []
for i in range(14):     # a rolled cowl of the same cloth round the neck
    a = 2 * pi * i / 14; c, s_ = C(a), S(a); f = .012 * (i % 2); m = V((s_ * .165, -c * (.105 if c > 0 else .135) + .012, 1.615 - .055 * max(0, c) + .025 * max(0, -c))); d = V((s_, -c, 0)); rs.append([m + d * (.052 + f), m + V((0, 0, .046 + f)), m - d * .045 + V((0, 0, .01)), m - V((0, 0, .045))])
T(loft(rs, smooth=50, closed=True), 'field', 1.1)
for s in (-1, 1): T(ball(.040, (s * .185, -.105, 1.585), (1, .5, 1), 8, 4, 0), 'metal', .7)
T(loft([kr((0, -.005, 1.60), .078, .076, .080, .01, 12), kr((0, -.012, 1.665), .070, .074, .074, .01, 12), kr((0, -.012, 1.690), .080, .088, .082, .012, 12), kr((0, -.012, 1.695), .062, .066, .066, 0, 12)], smooth=30), 'metal', .8)
U.use('base', 'book'); B = V((.235, -.10, 1.00)); T(tube([B + V((-.01, 0, .055)), B + V((.01, 0, -.02))], [.010, .010], 5, 2), 'metal', .4)
for sz, pal in (((.030, .066, .084), 'leather'), ((.022, .070, .074), 'mark')): T(loft([[B + V((.022 + x * sz[0], -.02 + y * sz[1], -.10 + z * sz[2])) for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x in (-1, 1)], smooth=0), pal, .7)
T(ball(.020, B + V((.054, -.02, -.10)), (.5, 1, 1), 6, 4, 0), 'metal', .4)

# ------------------------------------------------------------------ head: the mane, the beard, the halo behind it
U.use('base', 'head'); face(Matrix.Translation(HC), beard='long', k=1.05); T(loft([kr((0, 0, 1.60), .062, .058, .064, 0, 10), kr((0, -.01, 1.75), .056, .056, .064, 0, 10)]), 'ink', .4)
h_ = lambda x, y, z: HC + V((x, y, z)) * 1.05
T(loft([kr(h_(0, .030, .020), .084, .030, .096, 0, 14), kr(h_(0, .018, .070), .086, .070, .106, .0, 14), kr(h_(0, .012, .110), .078, .074, .104, .0, 14), kr(h_(0, .014, .148), .056, .052, .084, 0, 14), kr(h_(0, .020, .168), .016, .014, .03, 0, 14)], smooth=40), 'hair', .9)
for s in (-1, 1):
    for i, (p, w) in enumerate(((((.012, -.066, .118), (.040, -.030, .176), (.070, .060, .160), (.085, .150, .085)), .034), (((.045, -.066, .096), (.088, -.020, .128), (.112, .070, .080), (.120, .150, -.030)), .034),
                                (((.072, -.048, .062), (.104, .010, .060), (.120, .085, -.020), (.118, .135, -.140)), .034), (((.080, -.020, .010), (.106, .030, -.020), (.112, .070, -.110), (.128, .095, -.215)), .032),
                                (((.030, .070, .150), (.050, .135, .080), (.060, .165, -.060), (.055, .175, -.220)), .046))):
        leaf([h_(s * x, y, z) for x, y, z in p], [w * .45, w, w * .86, 0], .50, (s * .8, .25, .5) if i < 4 else (s * .2, 1, .3), 8, 'hair', .8, 60)
for x in (-.036, .0, .036): leaf([h_(x, -.090, -.100), h_(x * 1.3, -.112, -.175), h_(x * .6, -.085, -.285 + abs(x) * 1.2)], [.026, .032, 0], .55, (x * 6, -1, .1), 6, 'hair', .7, 60)
U.use('base', 'halo'); nh = V((0, -1, .12)).normalized(); uh = V((0, .12, 1)).normalized()
rg = lambda r, y, n=18: [HA + V((S(2 * pi * i / n) * r, 0, 0)) + uh * C(2 * pi * i / n) * r + nh * y for i in range(n)]
T(loft([rg(.200, 0), rg(.214, .012), rg(.232, 0), rg(.214, -.012)], smooth=30, closed=True), 'metal', .8)
for i in range(12):
    a = 2 * pi * i / 12; d = V((S(a), 0, 0)) + uh * C(a)
    if abs(a - pi) > .9: detail(leaf([HA + d * .226, HA + d * .245, HA + d * (.310 if i % 3 == 0 else .275)], [.014, .022, 0], .5, nh, 0, 'metal', .5))

# ------------------------------------------------------------------ the maul: along the hammer bone, its faces toward -y and +y
U.use('base', 'hammer'); keep(T(tube([G + V((0, 0, -.32)), G, G + V((0, 0, .90))], [.024, .026, .024], 8, 3), 'leather', 1.), 1.5)
T(loft([kr(G + V((0, 0, z)), r, r, None, 0, 6) for z, r in ((-.42, .002), (-.36, .040), (-.32, .044), (-.29, .022))], smooth=0), 'metal', .8)
for z in (.17, .50, .74): T(loft([kr(G + V((0, 0, z + h)), r, r, None, 0, 8) for h, r in ((-.024, .026), (-.018, .040), (.018, .040), (.024, .026))], smooth=30), 'metal', .5)
def block(ys, pal, ink=1.2, smooth=0):     # rings (y, half width x, half height z) along the maul's head: an eight-sided beam
    return keep(T(loft([[HD + V((x * w, y, zz * h)) for x, zz in ((-1, -.55), (-.55, -1), (.55, -1), (1, -.55), (1, .55), (.55, 1), (-.55, 1), (-1, .55))] for y, w, h in ys], smooth=smooth), pal, ink), 1.6)
block([(-.24, .085, .115), (-.10, .072, .096), (.10, .072, .096), (.24, .085, .115)], 'iron', 1.4)
for q in (-1, 1): block([(q * y, w, h) for y, w, h in ((.200, .080, .108), (.206, .100, .136), (.262, .106, .146), (.300, .080, .112))], 'metal', 1.2)
block([(-.052, .076, .100), (-.046, .092, .122), (.046, .092, .122), (.052, .076, .100)], 'metal', .9)
leaf([HD + V((0, 0, .10)), HD + V((0, 0, .17)), HD + V((0, 0, .34))], [.040, .046, 0], .7, (1, 0, 0), 0, 'metal', 1.); T(loft([kr(HD + V((0, 0, z)), r, r, None, 0, 8) for z, r in ((-.21, .028), (-.17, .046), (-.095, .060))], smooth=20), 'metal', .8)
for q in (-1, 1):
    T(ball(.034, HD + V((q * .090, 0, 0)), (.5, 1, 1), 8, 5, 0), 'glow', .5)
    for y in (-.135, .135): leaf([HD + V((q * .076, y - .040, 0)), HD + V((q * .079, y, 0)), HD + V((q * .080, y + .040, 0))], [0, .038, 0], .22, (q, 0, 0), 0, 'el', .5)
U.use('base', 'burst'); sun(HD, 10, .24, .42, .055, (1, 0, 0), a0=0, a1=2 * pi, alt=.6, full=True, ink=.7)
U.use('base', 'glory'); sun(GL + UP * .125, 12, .42, .52, .080, (0, .02, 1), (0, -1, 0), a0=0, a1=2 * pi, alt=.6, full=True, ink=.7)
T(loft([[GL + V((S(2 * pi * i / 16) * r, C(2 * pi * i / 16) * r, z)) for i in range(16)] for r, z in ((.34, .120), (.37, .135), (.40, .120), (.37, .105))], smooth=30, closed=True), 'el', .7)

# ------------------------------------------------------------------ the sun shield
U.use('base', 'shield'); MB = frame(SO + V((.03, 0, 0)), (0, 0, 1), (1, 0, 0)); disc = lambda r, y, n=18: [MB @ V((S(2 * pi * i / n) * r, y, C(2 * pi * i / n) * r)) for i in range(n)]
bf = T(loft([disc(.29, .045), disc(.315, .020), disc(.30, -.005), disc(.16, -.042), disc(.05, -.055)], smooth=45), 'field', 1.3); keep(bf, 1.3)
keep(T(loft([disc(.345, .018), disc(.332, -.020), disc(.288, -.028), disc(.292, .030)], smooth=30, closed=True), 'metal', 1.), 1.3)
for i in range(10): a = 2 * pi * i / 10; d = MB.to_3x3() @ V((S(a), 0, C(a))); p = SO + V((.022, 0, 0)); leaf([p + d * .320, p + d * .345, p + d * .470], [.096, .088, 0], .4, (1, 0, 0), 0, 'metal', 1.)
detail(T(loft([disc(.243, -.024), disc(.238, -.032), disc(.226, -.034), disc(.226, -.022)], smooth=30, closed=True), 'mark', .2))
T(tube([SO + V((.01, 0, 0)), (ELB[1] + HND[1]) / 2], [.04, .04], 6, 2), 'leather', .4)

# ------------------------------------------------------------------ worn: cracks in shield and breastplate, a broken ray, a bandage
U.use('W_0', 'shield')
for pts in ([(-.26, .10), (-.17, .07), (-.13, .13), (-.05, .09)], [(.05, -.28), (.09, -.18), (.04, -.14), (.10, -.05)], [(.20, .20), (.15, .13), (.17, .09)]): leaf([MB @ V((x, -.012 - .042 * (1 - (x * x + z * z) / .09), z)) for x, z in pts], [.014, .011, .009, 0][-len(pts):], .5, (1, 0, 0), 0, 'ink', 0)
p = MB @ V((-.10, -.03, -.12)); d = (MB.to_3x3() @ V((-.25, -1, .3))).normalized(); T(tube([p - d * .02, p + d * .28], [.0085, .0085], 5, 2), 'leather', .6)
for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .17, p + d * .22, p + d * .31], [.004, .030, .022], .12, n, 0, 'fur', .5)
U.use('W_0', 'chest')
for pts in ([(-.95, 1.46), (-.80, 1.40), (-.86, 1.35), (-.72, 1.27)], [(.80, 1.36), (.92, 1.30), (.84, 1.25)]): leaf([od(a, z, .003) for a, z in pts], [.012, .010, .008, 0][-len(pts):], .5, dirv(pts[0][0]), 0, 'ink', 0)
U.use('W_0', 'arm_R'); band(SH[-1].lerp(ELB[-1], .72), SH[-1] - ELB[-1], .082, .034, 'mark', .6)

# ------------------------------------------------------------------ his own light, and the element kits
U.use('E_Light_0', 'hammer')
detail(made(lambda: [sun(HD + V((q * .092, 0, 0)), 8, .036, .085, .016, (q, 0, 0), a0=0, a1=2 * pi, alt=.7, full=True, ink=.4) for q in (-1, 1)]))
U.use('E_Light_1', 'hammer'); sun(HD, 9, .15, .30, .036, (1, 0, 0), a0=-1.9, a1=1.9, alt=.62, ink=.7)
MH = frame(HD + V((0, .36, .06)), (0, -1, 0), (1, 0, 0)) @ Matrix.Diagonal((1.6, 1.6, .60, 1))
U.kit(crest={'at': HC + V((0, .0, .050)), 'k': (1.15, 1.12, 1.15)}, shoulders=[{'at': SH[s] + V((s * .045, .0, .130)), 's': s, 'k': 1.05, 'bone': b} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      weapon=[{'M': Matrix.Translation(G) @ Matrix.Diagonal((1.3, 1.3, .80, 1)), 'bone': 'hammer', 'blade': False}, {'M': MH, 'bone': 'hammer', 'blade': False}],
      sign=[{'M': MB @ Matrix.Diagonal((.74, 1, .74, 1)), 'bone': 'shield', 'on': [bf]}, {'at': (0, 0, .70), 'k': (.40, 1, .45), 'bone': 'tab', 'on': [tab]}],
      rim={'bone': 'shield', 'points': [(MB @ V((S(a) * .335, 0, C(a) * .335)), MB.to_3x3() @ V((S(a), 0, C(a))), 1.) for a in (.3, 1.3, 2.4, 3.7, 5.2)]}, back={'at': (0, .20, 1.52), 'k': 1.04}, feet={'k': 1.08})
small(.16, ('head',))
O = U.old; O['STANCE']['aims']['hammer'] = (.34, -.50, 0); O['HIDE']['glory'] = {'s': (.01, .01, .01), 'l': (0, 0, -.08)}; O['CLOTH_FALL'][:] = [c[:4] + ((.10 if 'cape' in c[0] else .8),) for c in O['CLOTH']]       # the maul leans away from his face; the light on the ground waits under it; in the fall his cloak stays on his back
def lean(fn):
    def g(u):
        k = u.key; u.key = lambda f, P: k(f, {**P, 'aims': {**P['aims'], 'hammer': (P['aims']['hammer'][0] - .06, P['aims']['hammer'][1] - .38, 0)}}); fn(u); del u.key
    return g
U.finish(actions=[(n, lean(O['act_' + n]) if n in ('idle', 'walk') else O['act_' + n], n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die')])
