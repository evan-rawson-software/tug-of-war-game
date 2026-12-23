"""Thunder Rider, Ink Legend: a lancer on a horse the colour of a thundercloud. The horse is a wedge: a prow of a chest, a deep arched neck, a long dry head, long black legs;
its cloth hangs in points to the knees. The rider is slight, his sallet drawn out behind into a tail and a streaming plume, his lance striped like a pole, a copper coil under its head. Bronze."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_humans_ink import *
BZ = 1.10
FL_ = {s: (V((s * .165, -.47, 1.06)), V((s * .175, -.50, .575)), V((s * .175, -.48, .205))) for s in (-1, 1)}      # shoulder, knee, fetlock
HL_ = {s: (V((s * .165, .55, 1.08)), V((s * .180, .735, .585)), V((s * .180, .665, .205))) for s in (-1, 1)}         # hip, hock, fetlock
SH, ELB, HND = {s: V((s * .245, .035, 1.950)) for s in (-1, 1)}, {s: V((s * .305, .045, 1.680)) for s in (-1, 1)}, {s: V((s * .330, .010, 1.430)) for s in (-1, 1)}
GR_ = V((0, -.02, -.08)); L = HND[-1] + GR_; NAG = V((0, -.90, 1.825)); HC = V((0, -.060, 2.205)); SO = V((.420, .0, 1.560)); TOP = 2.62
B = {'body': (0, .08, BZ), 'neck': (0, -.56, 1.33), 'mane': (0, -.62, 1.66), 'nag': NAG, 'htail': (0, .84, 1.315), 'htail2': (0, 1.10, 1.02), 'rider': (0, .06, 1.50), 'rchest': (0, .045, 1.70), 'head': (0, -.010, 2.045), 'plume': (0, .10, 2.40),
    'kcape': (0, .155, 1.955), 'rarm_R': SH[-1], 'rfore_R': ELB[-1], 'rhand_R': HND[-1], 'lance': L, 'rarm_L': SH[1], 'rfore_L': ELB[1], 'rhand_L': HND[1], 'shield': SO}
for s, sd in ((-1, '_R'), (1, '_L')): B.update({'fleg' + sd: FL_[s][0], 'fshin' + sd: FL_[s][1], 'foot' + sd: FL_[s][2], 'hleg' + sd: HL_[s][0], 'hshin' + sd: HL_[s][1], 'hfoot' + sd: HL_[s][2]})
U = InkUnit('thunder_rider', B)
U.palette(hide=('#a7a1b4', '#676079', '#221d30'), bone=('#e6dcc4', '#9c8d86', '#3b3140'), wood=('#b07a48', '#6d4129', '#2a1920'))

# ------------------------------------------------------------------ the horse: body
U.use('base', 'body')
def br(y, zc, rx, up, dn, kb=0., n=14, p=2.25):
    out = []
    for i in range(n): a = 2 * pi * i / n; s, c = S(a), C(a); k = (abs(s) ** p + abs(c) ** p) ** (-1 / p); out.append(V((s * k * rx, y, zc - c * k * (dn if c > 0 else up) - (kb if i == 0 else 0))))
    return out
BODY = [(-.735, 1.20, .040, .06, .10, .02), (-.66, 1.20, .110, .15, .19, .03), (-.50, 1.17, .200, .23, .27, .03), (-.30, 1.15, .232, .275, .28, .02), (-.08, 1.15, .232, .245, .27, .01), (.16, 1.16, .228, .200, .24, 0.), (.36, 1.18, .222, .205, .185, 0.), (.56, 1.18, .235, .230, .170, 0.), (.72, 1.16, .195, .205, .15, 0.), (.84, 1.18, .110, .125, .11, 0.), (.885, 1.20, .03, .04, .04, 0.)]
hb = T(loft([br(*r) for r in BODY], smooth=38), 'hide', 1.4)
def at(y, m):       # a measure of the body at y
    for a, b in zip(BODY, BODY[1:]):
        if y <= b[0]: return mix(a[m], b[m], clamp((y - a[0]) / (b[0] - a[0])))
    return BODY[-1][m]
for s, sd in ((-1, '_R'), (1, '_L')):
    a, k, f = FL_[s]; x = a.x
    U.use('base', 'fleg' + sd); T(loft([kr((s * .130, -.44, 1.26), .040, .07, .07, 0, 10), kr((s * .148, -.45, 1.18), .070, .12, .12, .0, 10), kr((s * .162, -.465, 1.03), .074, .115, .110, .01, 10), kr((s * .175, -.485, .86), .056, .080, .070, .012, 10), kr((s * .175, -.495, .70), .043, .054, .050, .010, 10), kr((s * .175, -.50, .60), .046, .056, .050, .008, 10), kr((s * .175, -.50, .54), .036, .044, .040, 0, 10)], smooth=42), 'hide', 1.2, back=('ink', lambda p: p.center.z < .70))
    U.use('base', 'fshin' + sd); T(loft([kr((s * .175, -.50, .625), .040, .050, .044, .0, 10), kr((s * .175, -.505, .575), .048, .062, .050, .008, 10), kr((s * .175, -.50, .505), .038, .046, .042, .006, 10), kr((s * .175, -.495, .38), .028, .034, .040, .004, 10), kr((s * .175, -.485, .26), .031, .037, .044, .004, 10), kr((s * .175, -.48, .19), .032, .036, .042, 0, 10)], smooth=42), 'ink', 1.)
    def hoof(c, bone):
        U.use('base', bone); y0 = c.y
        T(loft([kr((c.x, y0, .250), .030, .034, .040, 0, 10), kr((c.x, y0, .205), .041, .046, .054, .004, 10), kr((c.x, y0 - .020, .140), .034, .042, .046, .006, 10), kr((c.x, y0 - .035, .095), .044, .058, .050, .008, 10)], smooth=42), 'ink', .9)
        T(loft([kr((c.x, y0 - .034, .102), .046, .060, .052, .008, 10), kr((c.x, y0 - .044, .0), .064, .092, .060, .012, 10)], smooth=30), 'bone', 1.)
        for q in (-1, 1): leaf([(c.x + q * .010, y0 + .046, .225), (c.x + q * .022, y0 + .072, .165), (c.x + q * .020, y0 + .078, .085)], [.018, .022, 0], .5, (q * .5, 1, .2), 0, 'ink', .6)
    hoof(f, 'foot' + sd)
    U.use('base', 'hleg' + sd); T(loft([kr((s * .120, .52, 1.28), .040, .10, .11, 0, 10), kr((s * .140, .53, 1.17), .082, .160, .165, 0, 10), kr((s * .150, .530, 1.00), .084, .155, .155, .012, 10), kr((s * .168, .565, .84), .066, .105, .115, .014, 10), kr((s * .180, .650, .69), .046, .058, .070, .010, 10), kr((s * .180, .720, .61), .042, .048, .062, .004, 10), kr((s * .180, .735, .555), .034, .040, .046, 0, 10)], smooth=42), 'hide', 1.2, back=('ink', lambda p: p.center.z < .70))
    U.use('base', 'hshin' + sd); T(loft([kr((s * .180, .725, .640), .036, .042, .060, 0, 10), kr((s * .180, .735, .585), .045, .050, .074, .004, 10), kr((s * .180, .728, .50), .035, .040, .050, .004, 10), kr((s * .180, .700, .36), .029, .034, .040, .004, 10), kr((s * .180, .670, .19), .033, .036, .042, 0, 10)], smooth=42), 'ink', 1.)
    hoof(HL_[s][2], 'hfoot' + sd)

# ------------------------------------------------------------------ neck and head
def path_loft(P, prof, n=12, spl=9, smooth=40, p=2.2, side=(1, 0, 0)):     # sections square to a curve in the plane x = 0: prof = (t, half width, toward the crest, toward the throat, sharp crest)
    Q = spline(P, 41); rs = []
    for t, w, up, dn, kc in prof:
        i = t * 40; j = min(int(i), 39); c = Q[j].lerp(Q[j + 1], i - j); d = (Q[j + 1] - Q[j]).normalized(); u_ = d.cross(V((1, 0, 0))).normalized(); r = []
        u_ = u_ if u_.y > 0 or u_.z > .2 else -u_
        for m in range(n): a = 2 * pi * m / n; s, c_ = S(a), C(a); k = (abs(s) ** p + abs(c_) ** p) ** (-1 / p); r.append(c + V((1, 0, 0)) * s * k * w + u_ * (c_ * k * (up if c_ > 0 else dn) + (kc if m == 0 else 0)))
        rs.append(r)
    return loft(rs, smooth=smooth), Q
NP = [(0, -.36, 1.23), (0, -.56, 1.37), (0, -.74, 1.60), (0, -.86, 1.82)]
U.use('base', 'neck'); nk, NQ = path_loft(NP, [(0, .150, .16, .22, 0), (.28, .145, .165, .225, .02), (.55, .110, .140, .165, .03), (.80, .082, .115, .120, .03), (1, .070, .085, .105, .01)]); T(nk, 'hide', 1.4)
U.soft(nk, lambda c: (lambda t: {'body': 1 - t, 'neck': t})(sm(1.22, 1.50, c.z - .5 * (c.y + .56))))
for s in (-1, 1): U.soft(leaf([(s * .150, -.46, 1.42), (s * .128, -.66, 1.52), (s * .092, -.80, 1.68)], [.002, .013, .001], .4, (s, -.2, 0), 7, 'ink', 0), lambda c: (lambda t: {'body': 1 - t, 'neck': t})(sm(1.22, 1.50, c.z - .5 * (c.y + .56))))
U.use('base', 'nag'); HP = [NAG + V((0, .045, .010)), NAG + V((0, -.16, -.115)), NAG + V((0, -.385, -.325))]
hd, HQ = path_loft(HP, [(0, .052, .060, .085, 0), (.16, .080, .078, .125, 0), (.34, .082, .074, .150, 0), (.52, .060, .062, .110, 0), (.72, .044, .052, .070, 0), (.88, .050, .054, .066, 0), (.97, .044, .040, .056, 0), (1.03, .022, .018, .03, 0)], 12, 9, 34, 2.9); T(hd, 'hide', 1.2, back=('ink', lambda p: p.center.y < NAG.y - .330))
hq = lambda t, side, up: (lambda c, d: c + V((side, 0, 0)) + d.cross(V((1, 0, 0))).normalized() * up * (1 if d.cross(V((1, 0, 0))).normalized().y > 0 or d.cross(V((1, 0, 0))).normalized().z > .2 else -1))(HQ[int(t * 40)], (HQ[min(40, int(t * 40) + 1)] - HQ[min(39, int(t * 40))]).normalized())
for s in (-1, 1):
    leaf([hq(.18, s * .080, .022), hq(.27, s * .091, .030), hq(.38, s * .080, .018)], [.004, .022, .003], .35, (s, -.3, .3), 0, 'ink', 0); leaf([hq(.21, s * .090, .022), hq(.27, s * .099, .026), hq(.34, s * .089, .018)], [.001, .0105, .001], .5, (s, -.3, .3), 0, 'glow', 0)
    leaf([hq(.14, s * .072, .050), hq(.26, s * .090, .060), hq(.42, s * .070, .044)], [.006, .017, .002], .6, (s, -.2, .8), 0, 'hide', .6)            # the brow over it
    leaf([hq(.20, s * .083, -.085), hq(.34, s * .087, -.120), hq(.46, s * .068, -.085), hq(.52, s * .060, -.040)], [.002, .012, .010, .001], .4, (s, 0, 0), 8, 'ink', 0)       # the edge of the cheek
    leaf([hq(.84, s * .048, .012), hq(.91, s * .055, .022), hq(.96, s * .045, .008)], [.002, .013, .003], .5, (s, -.6, 0), 0, 'glow', .2); leaf([hq(.70, s * .046, -.040), hq(.84, s * .050, -.034), hq(.98, s * .036, -.022)], [.001, .007, .003], .5, (s, 0, 0), 0, 'mark', 0)
    b = NAG + V((s * .042, .045, .060)); leaf([b, b + V((s * .020, -.010, .075)), b + V((s * .012, -.030, .185))], [.026, .034, 0], .5, (s * .5, -1, .2), 0, 'hide', .8); leaf([b + V((s * .004, -.016, .02)), b + V((s * .022, -.026, .078)), b + V((s * .013, -.038, .15))], [.010, .016, 0], .4, (s * .5, -1, .2), 0, 'ink', 0)
    strap([hq(.06, s * .066, .045), hq(.10, s * .080, -.02), hq(.16, s * .080, -.10)], .013, (s, 0, 0), 'leather', .4); strap([hq(.66, s * .052, .048), hq(.67, s * .056, 0), hq(.68, s * .046, -.066)], .013, (s, 0, 0), 'leather', .4); strap([hq(.12, s * .087, -.03), hq(.40, s * .082, -.03), hq(.67, s * .057, -.02)], .010, (s, 0, 0), 'leather', .3)
    detail(T(ball(.020, hq(.67, s * .060, -.015), (.5, 1, 1), 6, 4, 0), 'metal', .4))
def chan(u, v):         # a half chanfron with a ridge
    a = u * 2 - 1; t = mix(.05, .66, v); w = mix(.068, .036, v) * (1 + .25 * S(clamp(v * 1.4) * pi) * .5); return hq(t, a * w, mix(.082, .064, v) + .012 + .020 * (1 - abs(a)) - .016 * abs(a) ** 2)
sheet(chan, 6, 6, .010, 'plate', 'ink', 1., 22, ref=NAG + V((0, 0, -.2)))
leaf([hq(.10, 0, .118), hq(.30, 0, .118), hq(.48, 0, .108), hq(.70, 0, .082)], [.010, .020, .016, 0], .8, (0, -.6, .8), 7, 'metal', .7)
def crestpt(t): i = min(int(t * 40), 39); d = (NQ[i + 1] - NQ[i]).normalized(); u_ = d.cross(V((1, 0, 0))).normalized(); u_ = u_ if u_.y > 0 else -u_; return NQ[i] + u_ * mix(.165, .095, t), u_, d
for i in range(8):          # the mane: long black strokes blown back
    t = .10 + .122 * i; p, u_, d = crestpt(t); s = 1 if i % 2 else -1; Lm = .30 + .09 * S(t * pi)
    o = leaf([p - u_ * .05, p + u_ * Lm * .30 + d * .05 + V((s * .03, 0, 0)), p + u_ * Lm * .72 + d * .01 + V((s * .055, .02, 0)), p + u_ * Lm * 1.1 - d * .13 + V((s * .06, .04, 0))], [.055, .068, .045, 0], .32, (1, 0, 0), 7, 'ink', .8, 60)
    U.soft(o, lambda c, p=p, t=t: (lambda k: {'mane': k * .8, 'neck': (1 - k * .8) * sm(0, .25, t + .1), 'body': (1 - k * .8) * (1 - sm(0, .25, t + .1))})(sm(.06, .34, (c - p).length)))
for s in (-1, 1): leaf([NAG + V((s * .010, .03, .085)), NAG + V((s * .022, -.040, .115)), NAG + V((s * .026, -.135, .070))], [.018, .024, 0], .5, (s * .3, -.6, 1), 6, 'ink', .6, 60)
TL = [V((0, .83, 1.330)), V((0, 1.00, 1.300)), V((0, 1.13, 1.05)), V((0, 1.17, .74)), V((0, 1.24, .40))]
for dx, dy, k, w in ((0, .02, 1., .075), (.055, -.01, .90, .060), (-.055, -.01, .94, .060), (.02, .06, .78, .05)):
    U.use('base', 'htail'); U.chain(leaf([TL[0]] + [q + V((dx * j / 2, dy * j, (1 - k) * j * .16)) for j, q in enumerate(TL) if j], [.035, w * .8, w, w * .75, 0], .5, (1, .15, 0), 11, 'ink', 1., 60), 'htail', 'htail2', axis=(0, .5, -1))

# ------------------------------------------------------------------ the horse's cloth, breastplate and saddle
U.use('base', 'body'); cloths = {}
def capn(s):
    def fn(u, v):
        y = mix(-.31, .90, u); d = abs(((u * 6) % 1) * 2 - 1); e = sm(.80, 1., u)       # drawn in round the rump
        yb = min(y, .80); rx, up, zc = at(yb, 2) + .030, at(yb, 3) + .020, at(yb, 1); q = min(1., v / .45); a = q * pi / 2; pz, px = zc + up * C(a) ** .88 if a < pi / 2 - 1e-3 else zc, rx * S(a) ** .88
        h = max(0., (v - .45) / .55); hem = .70 + .050 * S(u * pi) * 0 + .125 * d - .06 * u; f = .018 * C(u * 12 * pi)
        return V((s * (px * (1 - .32 * e * (y > .8)) + h * (.058 + f)), y + .03 * h * u + (.05 * e * h), mix(pz, hem, h) if h > 0 else pz))
    return fn
for s in (-1, 1): cloths[s] = keep(sheet(capn(s), 24, 7, .012, 'team', 'lining', 1.5, 42, ref=(0, .3, 1.05)), 1.3)
for s in (-1, 1):       # a cream line above the points
    c = capn(s); T(loft([[c(i / 24, .845) + V((s * x, 0, z)) for x, z in ((.004, -.011), (.012, 0), (.004, .011), (-.008, 0))] for i in range(25)], smooth=30), 'mark', .25)
def peyt(u, v):         # a prow of plate round the breast
    a = (u * 2 - 1); y = -.850 + .55 * abs(a) ** 1.35; zc = at(max(y, -.70), 1); e = 1 - abs(a); top = zc + .17 + .03 * e; bot = zc - .07 - .30 * e ** 1.25; z = mix(top, bot, v); bulge = S(clamp(v * .9 + .1) * pi) ** .7
    return V((math.copysign(min(1., abs(a) ** .80), a) * (at(-.32, 2) + .036) * (.80 + .20 * bulge), y - .050 * bulge * e - .02, z))
py = sheet(peyt, 14, 4, .014, 'plate', 'ink', 1.4, 28, ref=(0, -.2, 1.1))
for v, k in ((1, -1), (0, 1)): T(loft([[p + V((0, 0, .013 * k)), p + d * .014, p - V((0, 0, .022 * k)) + d * .003, p - d * .012] for p, d in [(peyt(i / 14, v), V((peyt(i / 14, v).x, -.25, 0)).normalized()) for i in range(15)]], smooth=30), 'metal', .7)
leaf([peyt(.5, v) + V((0, -.004, 0)) for v in (.02, .3, .65, 1.)], [.020, .034, .026, .004], .55, (0, -1, 0), 0, 'metal', .7)
sad = [(-.235, 1.475, .105, .030, .05), (-.215, 1.545, .120, .030, .10), (-.170, 1.545, .120, .030, .10), (-.13, 1.462, .150, .03, .08), (.05, 1.440, .190, .03, .07), (.20, 1.455, .195, .03, .08), (.255, 1.560, .200, .03, .16), (.300, 1.590, .195, .03, .18), (.310, 1.48, .17, .03, .06)]
T(loft([br(y, z, rx, up, dn, 0, 12, 2.6) for y, z, rx, up, dn in sad], smooth=34), 'leather', 1.)
T(loft([[V((S(a) * .205 * r, .292 + y, 1.475 + C(a) * .150 * r)) for y, r in ((-.014, 1.0), (0, 1.08), (.014, 1.0), (0, .92))] for a in [mix(-1.5, 1.5, i / 12) for i in range(13)]], smooth=30), 'metal', .6)

# ------------------------------------------------------------------ the rider
U.use('base', 'rider')
for s in (-1, 1):
    h, k, a = V((s * .105, .03, 1.520)), V((s * .295, -.235, 1.330)), V((s * .325, -.120, .930)); d = (a - k).normalized()
    limb(h, k, [(-.1, .085), (.2, .098), (.62, .084), (1.05, .062)], 'plate', 10, 1.1, .2, (0, -.2, 1), 40); T(ball(.062, k, 1, 8, 6), 'ink', .4)
    leaf([k + V((s * .02, .03, .065)), k + V((s * .03, -.055, .030)), k + V((s * .02, -.090, -.055)), k + V((0, -.05, -.15))], [.045, .068, .048, 0], .55, (s * .35, -1, .35), 7, 'metal', .9, 45)
    limb(k, a, [(.04, .058), (.12, .064), (.40, .062), (.80, .044), (1.02, .052)], 'leather', 10, 1.1, .2, (0, -1, 0), 40)
    ft = a + V((0, 0, .0)); D = V((s * .12, -1, .10)).normalized(); T(loft([[ft + D * q + V((x * w, 0, z * hh - .055)) for x, z in ((-1, 0), (-.8, .6), (0, 1), (.8, .6), (1, 0), (0, -.1))] for q, w, hh in ((-.075, .025, .06), (-.05, .042, .10), (.02, .045, .10), (.10, .042, .065), (.18, .028, .04), (.235, .003, .015))], smooth=35), 'leather', 1.)
    T(tube([ft + D * .06 + V((0, 0, -.068)), ft + D * .06 + V((s * .055, 0, .0)), ft + D * .05 + V((0, 0, .085))], [.010, .010, .010], 5, 5), 'metal', .4); strap([ft + D * .05 + V((0, 0, .085)), k + V((-s * .03, .09, .02)), V((s * .22, -.02, 1.46))], .014, (s, 0, 0), 'leather', .4)
def tor(z, rx, yf, yb, keel=0., y=0.): return kr((0, y, z), rx, yf, yb, keel, 14, 0, 2.4)
to = T(loft([tor(1.46, .140, .10, .12, 0, .06), tor(1.55, .138, .10, .115, 0, .055), tor(1.63, .112, .088, .096, .0, .05), tor(1.70, .128, .100, .102, .012, .045), tor(1.82, .182, .138, .122, .030, .035), tor(1.91, .206, .138, .122, .026, .025), tor(1.975, .160, .102, .110, .01, .02), tor(2.02, .085, .07, .08, 0, .01), tor(2.07, .062, .058, .064, 0, .0)], smooth=34), 'plate', 1.2, back=('field', lambda p: p.center.z < 1.68))
bw = lambda c: {'rider': 1 - sm(1.60, 1.76, c.z), 'rchest': sm(1.60, 1.76, c.z)}; U.soft(to, bw); on = wrap_at([to], (0, .04)); od = lambda a, z, l=.006: on(a, z, l)[0]
U.soft(T(loft([[od(2 * pi * i / 14, z, l) for i in range(14)] for z, l in ((1.605, 0), (1.612, .018), (1.655, .018), (1.662, 0))], smooth=30), 'leather', .7), bw); T(move(plate([(-.036, 0), (0, .034), (.036, 0), (0, -.034)], .02, crown=.012, smooth=0), (0, -.075, 1.632)), 'metal', .6)
def skirt(u, v):        # his coat, spread over the saddle
    a = u * 2 * pi; f = abs(S(a * 3.5)); q = 1.02 + (.50 + .14 * f) * v ** .8; return V((S(a) * .135 * q * (1 + .25 * abs(S(a)) * v), .055 - C(a) * .108 * q, 1.620 - (.150 + .045 * (1 - f) + .05 * abs(S(a))) * v))
sheet(skirt, 21, 2, .010, 'team', 'lining', 1.1, 50, True)
for s, sd in ((-1, '_R'), (1, '_L')):
    sh, el, hn = SH[s], ELB[s], HND[s]; fc = hn + GR_; d = (el - hn).normalized()
    U.use('base', 'rhand' + sd); fist(grip_frame(fc, (0, 0, 1), el), s, 'leather', 1.02)
    U.use('base', 'rarm' + sd); T(ball(.058, sh, 1, 8, 6), 'field', .5); sleeve(sh, el, .072, .050, 'field', .2, puff=1.08)
    for j, (r0, z0, ln, pal) in enumerate(((.112, -.035, .165, 'plate'), (.098, .030, .185, 'plate'))):       # two long feathered plates, the upper runs out in a point
        def fn(u, v): a = (u * 2 - 1) * 1.55; t = v * (1 - .42 * abs(u * 2 - 1)); r = r0 * (.35 + .75 * min(1., t * 1.6)); return sh + V((s * (r * C(a) * (1.05 + .25 * t) - .045), r * S(a), .080 + z0 - ln * t ** 1.5 + .010 * (1 - abs(u * 2 - 1))))
        sheet(fn, 10, 4, .010, pal, 'ink', 1.1, 32, ref=sh - V((s * .03, 0, .4)))
        if j: leaf([fn(.5, t) + V((s * .006, 0, .008)) for t in (.06, .4, .75, 1.)], [.012, .024, .020, 0], .5, (s * .5, 0, 1), 0, 'metal', .7)
    U.use('base', 'rfore' + sd); T(ball(.050, el, 1, 8, 6), 'ink', .4); leaf([el + V((0, -.01, .03)), el + V((s * .010, .065, .010)), el + V((s * .015, .145, .035))], [.036, .032, 0], .7, (0, 0, 1), 0, 'metal', .7)
    limb(hn + d * .035, el - d * .015, [(0, .038), (.12, .042), (.55, .056), (.86, .066), (.96, .050)], 'plate', 10, 1., .3, (s * .8, -.4, .3), 38)
U.use('base', 'rchest'); CP = spline([(0, .150, 1.985), (0, .250, 1.80), (0, .345, 1.60), (0, .460, 1.40)], 41)
def cap2(u, v):
    a = u * 2 - 1; Lq = 1 - .30 * (1 - abs(a)) ** 1.2 * (abs(a) < .5) - .22 * max(0, abs(a) - .6) / .4; t = v * Lq * 40; i = min(int(t), 39); c = CP[i].lerp(CP[i + 1], t - i); t /= 40; f = abs(S(a * 2.5 * pi + .3)); return c + V((a * (.185 + .14 * t), .085 * t ** .7 * (f - .5) - .09 * abs(a) ** 2.2 * (1 - t), -.035 * a * a * (1 - t)))
U.soft(sheet(cap2, 14, 6, .010, 'team', 'lining', 1.4, 40), lambda c: (lambda k: {'rchest': 1 - k, 'kcape': k})(sm(1.99, 1.86, c.z)))
T(loft([[V((S(a) * (.120 + x), .005 - C(a) * (.110 + x), 1.985 + z - .035 * max(0, C(a)))) for a in [2 * pi * i / 14 for i in range(14)]] for x, z in ((.0, -.04), (.045, -.01), (.030, .040), (-.02, .045), (-.03, .0))], smooth=45, closed=True), 'field', .9)     # his scarf

# ------------------------------------------------------------------ his head: a bare jaw under a long sallet, a plume
U.use('base', 'head'); face(Matrix.Translation(HC), k=.98, ears=False, shade=True, eyes='glow'); T(loft([kr((0, -.0, 1.98), .055, .052, .058, 0, 10), kr((0, -.02, 2.14), .050, .050, .056, 0, 10)]), 'ink', .4)
def sal(u, v):
    a = u * 2 * pi; a_ = abs((a + pi) % (2 * pi) - pi); bk = sm(1.4, pi, a_); fr = math.exp(-(a_ / .42) ** 2); k = [1.16, 1.08, 1.02, .84, .50, .02]; zz = [0, .22, .48, .76, .94, 1.]; j = v * 5; i = min(4, int(j)); r = mix(k[i], k[i + 1], j - i); zq = mix(zz[i], zz[i + 1], j - i)
    zb = .018 - .010 * fr - .075 * bk; zt = .165; y = -C(a) * (.118 if C(a) > 0 else .130) * r - .032 * fr * r + (.19 * bk ** 2 * (1 - v) ** 2); return HC + V((S(a) * .100 * r * (1 - .42 * bk * (1 - v)), y + .012 + .012 * v, mix(zb, zt, zq)))
keep(sheet(sal, 20, 6, .011, 'plate', 'ink', 1.3, 36, True, ref=HC + V((0, .02, .02))), 1.4)
T(loft([[p + o_ * .010, p + V((0, 0, .013)), p - o_ * .012, p - V((0, 0, .012))] for p, o_ in [(sal(i / 20, .0), (sal(i / 20, 0) - HC).normalized()) for i in range(20)]], smooth=30, closed=True), 'metal', .7)
leaf([sal(0, .20) + V((0, -.002, .0)), sal(0, .55) + V((0, -.002, .004)), HC + V((0, .010, .186)), sal(.5, .55) + V((0, .004, .008)), sal(.5, .12) + V((0, .004, .006))], [.008, .018, .022, .020, .004], .9, (1, 0, 0), 10, 'metal', .7, 40)
for s in (-1, 1): detail(T(ball(.018, sal(.5 + s * .24, .22), (.6, 1, 1), 6, 4, 0), 'metal', .4))
U.use('base', 'plume'); PB = HC + V((0, .085, .150)); T(loft([kr(PB + V((0, y, z)), r, r, None, 0, 8) for y, z, r in ((0, -.02, .020), (.008, .02, .024), (.014, .045, .016))], smooth=20), 'metal', .5)
for dx, L_, w, up in ((0, .62, .070, .10), (.035, .52, .055, .02), (-.035, .54, .055, .05), (.0, .40, .05, -.06)):
    leaf([PB + V((0, .010, .030)), PB + V((dx, .10, .115 + up * .6)), PB + V((dx * 1.8, .10 + L_ * .45, .10 + up)), PB + V((dx * 2.6, .08 + L_, -.12 + up * .8))], [.018, w, w * .9, 0], .40, (1, 0, .1), 9, 'team', 1., 60)

# ------------------------------------------------------------------ the lance
U.use('base', 'lance'); keep(T(tube([L + V((0, 0, -.76)), L + V((0, 0, -.25)), L], [.030, .034, .026], 8, 4), 'leather', 1.), 1.4); T(loft([kr(L + V((0, 0, z)), r, r, None, 0, 8) for z, r in ((-.82, .012), (-.79, .040), (-.73, .040), (-.71, .028))], smooth=20), 'metal', .7)
T(loft([kr(L + V((0, 0, z)), r, r, None, 0, 12) for z, r in ((.095, .028), (.100, .122), (.112, .130), (.150, .100), (.25, .058), (.34, .046))], smooth=34), 'metal', 1.)
rs = []
for i in range(23): t = i / 22; z = .30 + 2.13 * t; r = mix(.046, .024, t); rs.append([L + V((C(2 * pi * j / 6 + t * 7.5) * r, S(2 * pi * j / 6 + t * 7.5) * r, z)) for j in range(6)])
keep(T(loft(rs, smooth=50), 'plate', 1.1, back=('field', lambda p: p.index < 22 * 6 and p.index % 6 < 3)), 2.4)
T(loft([kr(L + V((0, 0, z)), r, r, None, 0, 8) for z, r in ((2.40, .026), (2.42, .036), (2.44, .026), (2.465, .040), (2.49, .026), (2.515, .044), (2.54, .028), (2.57, .050), (2.61, .050), (2.63, .034))], smooth=24), 'dark', .8)       # the coil
keep(leaf([L + V((0, 0, z)) for z in (2.60, 2.75, 3.02)], [.016, .014, 0], 1.4, (0, -1, 0), 0, 'iron', .6), 2)
U.use('blade_good', 'lance'); BL = [(2.62, .024), (2.70, .066), (2.78, .060), (3.02, .036), (3.26, 0)]; keep(leaf([L + V((0, 0, z)) for z, w in BL], [w for z, w in BL], .30, (0, -1, 0), 0, 'steel', 1.1), 2)
U.use('blade_worn', 'lance'); T(loft([[L + V((a, 0, z)), L + V((0, -.3 * a - .002, z)), L + V((-b, 0, z)), L + V((0, .3 * a + .002, z))] for z, a, b in ((2.62, .024, .024), (2.70, .066, .064), (2.78, .060, .060), (2.84, .034, .052), (2.88, .050, .048), (3.02, .034, .036), (3.06, .032, .014), (3.10, .026, .026), (3.17, .010, .006))], smooth=0), 'steel', 1.1)
U.use('base', 'pennon'); PP = L + V((0, 0, 2.30))
def pen(u, v): k = abs(v - .5) * 2; ln = .50 + .20 * k - .24 * (1 - k) ** 1.2; return PP + V((.040 * S(u * 6 + v) * (.2 + u), .018 + u * ln, .085 - .235 * v + .04 * u * (v - .5) * 2))
o = shell(pen, 7, 4, .010, 40); o['freev'] = [clamp((v.co.y - PP.y) / .7) for v in o.data.vertices]; T(o, 'team', 1.3)

# ------------------------------------------------------------------ the jousting shield on his left arm
MB = frame(SO + V((.045, 0, -.03)), (0, 0, 1), (1, 0, 0)); U.use('base', 'shield')
SW = lambda t: [.150, .172, .176, .168, .140, .085, .006][min(6, int(t * 6 + 1e-6))] if t in (0, 1) else mix([.150, .172, .176, .168, .140, .085, .006][int(t * 6)], [.150, .172, .176, .168, .140, .085, .006][int(t * 6) + 1], t * 6 - int(t * 6))
def tar(u, v): a = u * 2 - 1; z = .215 - .52 * v + .040 * (1 - v) * (abs(a) ** 2.5 - .55 * math.exp(-((a - .62) / .24) ** 2)); return V((a * SW(v) * 1.12, .050 * abs(a) ** 1.4 * 1.5 - .055 - .03 * S(v * pi), z))
fc_ = xf(MB, keep(sheet(tar, 10, 6, .018, 'field', 'leather', 1.3, 40, ref=(0, 1, 0)), 1.5))
OL = [tar(i / 8, 0) for i in range(9)] + [tar(1, j / 6) for j in range(1, 7)] + [tar(0, j / 6) for j in range(5, 0, -1)]; rs = []; cc = V((0, 0, .02))
for i, p in enumerate(OL): t = (OL[(i + 1) % len(OL)] - OL[i - 1]).normalized(); o_ = V((-t.z, 0, t.x)); o_ = o_ if o_.dot(V((p.x, 0, p.z - .02))) > 0 else -o_; rs.append([p + o_ * .014, p + V((0, -.014, 0)), p - o_ * .016 + V((0, -.004, 0)), p + V((0, .024, 0))])
keep(xf(MB, T(loft(rs, smooth=30, closed=True), 'metal', .8)), 1.4); T(tube([SO + V((.02, 0, -.02)), (ELB[1] + HND[1]) / 2], [.03, .03], 6, 2), 'leather', .4)

# ------------------------------------------------------------------ worn: cracks, an arrow in the shield, a bandaged foreleg
U.use('W_0', 'shield')
for pts in ([(-.15, .12), (-.09, .06), (-.10, .01), (-.02, -.06)], [(.12, -.02), (.06, -.07), (.08, -.12)]): xf(MB, leaf([V((x, -.075 + .06 * abs(x / .17) ** 1.4 - .012, z)) for x, z in pts], [.012, .010, .008, 0][-len(pts):], .5, (0, -1, 0), 0, 'ink', 0))
p = MB @ V((.05, -.07, .04)); d = (MB.to_3x3() @ V((.2, -1, .4))).normalized(); T(tube([p - d * .02, p + d * .26], [.0085, .0085], 5, 2), 'wood', .6)
for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .15, p + d * .20, p + d * .29], [.004, .030, .022], .12, n, 0, 'fur', .5)
U.use('W_0', 'fshin_L'); band((FL_[1][1] + FL_[1][2]) / 2 + V((0, -.002, 0)), (0, 0, 1), .044, .055, 'mark', .7)
U.use('W_0', 'body')
for pts in ([(.40, .10), (.33, .30), (.37, .45), (.28, .75)], [(.70, .20), (.64, .42), (.69, .60)]): leaf([peyt(u, v) + V((0, -.006, 0)) for u, v in pts], [.012, .010, .008, 0][-len(pts):], .5, (0, -1, 0), 0, 'ink', 0)

# ------------------------------------------------------------------ his own storm, and the element kits
U.use('E_Storm_0', 'neck')
for t, Ls in ((.45, .34), (.82, .30)): p, u_, d = crestpt(t); bolt(p, u_ + d * .5, d - u_ * .4, Ls, .036, XX, 3, .18)
U.use('E_Storm_0', 'lance'); bolt(L + V((.03, 0, 2.52)), (.55, 0, -1), (1, 0, .5), .34, .026, NB, 3, .20); bolt(L + V((-.03, 0, 2.60)), (-.6, .1, .7), (1, 0, .6), .26, .024, NB, 2, .22)
for sd, q in (('_R', FL_[-1][2]), ('_L', FL_[1][2])): U.use('E_Storm_1', 'foot' + sd); s = -1 if sd == '_R' else 1; bolt(q + V((s * .03, 0, -.08)), (s * .8, .4, .7), (0, -.6, 1), .34, .032, (0, -1, .3), 3, .2)
for sd, q in (('_R', HL_[-1][2]), ('_L', HL_[1][2])): U.use('E_Storm_1', 'hfoot' + sd); s = -1 if sd == '_R' else 1; bolt(q + V((s * .03, 0, -.08)), (s * .8, .5, .7), (0, -.6, 1), .34, .032, (0, -1, .3), 3, .2)
FM = lambda s: frame(V((s * .30, .46, .985)), (0, 0, 1), (s, 0, 0)) @ Matrix.Diagonal((.62, 1, .62, 1))
U.kit(crest=[{'at': HC + V((0, .015, .045)), 'k': (.92, .98, .95)}, {'at': NAG + V((0, .03, -.02)), 'k': (.62, .8, .72), 'bone': 'nag'}], shoulders=[{'at': SH[s] + V((s * .035, .005, .095)), 's': s, 'k': .92, 'bone': b} for s, b in ((-1, 'rarm_R'), (1, 'rarm_L'))] + [{'at': (s * .17, .66, 1.36), 's': s, 'k': 1.1, 'bone': 'body', 'first': False} for s in (-1, 1)],
      weapon={'M': Matrix.Translation(L + V((0, 0, 2.02))) @ Matrix.Diagonal((1.45, 1.45, 1.0, 1)), 'bone': 'lance'}, sign=[{'M': FM(s), 'bone': 'body', 'on': [cloths[s]]} for s in (-1, 1)] + [{'M': MB @ Matrix.Translation((0, 0, .0)) @ Matrix.Diagonal((.60, 1, .60, 1)), 'bone': 'shield', 'on': [fc_]}],
      back={'at': (0, .16, 1.90), 'k': .92, 'bone': 'rchest'}, feet={'k': (1.25, 1.9, 1.15)})
small(.15, ('nag',))
O = U.old
def trail(fn):      # the pennon streams back whichever way the lance points; an upright lance leans clear of his face
    def g(u):
        k = u.key
        def key(f, P):
            A = dict(P['aims']); x, y, z = A['lance']; w = sm(.55, 1.3, x); A['lance'] = (x, y - .20 * (1 - w) * sm(-.3, .2, x), z); A['pennon'] = (mix(-.10, -.55, w), 0, 0); k(f, {**P, 'aims': A})
        u.key = key; fn(u); del u.key
    return g
O['CLOTH'][:] = [c if c[0] != 'pennon' else ('pennon', (0, .5, 0), .30, .30) for c in O['CLOTH']]; O['CLOTH_FALL'][:] = [c[:4] + (.6,) for c in O['CLOTH']]
U.finish(light=3500, actions=[(n, trail(O['act_' + n]), n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die')])
