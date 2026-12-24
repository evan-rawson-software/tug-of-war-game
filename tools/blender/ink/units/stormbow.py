"""Stormbow, Ink Legend: a swallow on two long legs behind a bow as tall as itself. A silver leaf visor, a long braid, leaves stacked on the bow shoulder, a swallowtail cloak; the string is drawn lightning."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_elves_ink import *
HC = V((0, -.025, 1.845)); KNOT, T2 = V((0, .115, 1.90)), V((0, .31, 1.60))
HAND = {s: V((s * .33, -.01, .99)) for s in (-1, 1)}; GR = V((0, -.01, -.08)); G, NK = HAND[-1] + GR, HAND[1] + GR; BR, BT, AL = .27, .92, .98       # the old bow's grip, brace and reach: the clips aim by them
SH, EL = {s: V((s * .215, .0, 1.555)) for s in (-1, 1)}, {s: V((s * .285, .005, 1.265)) for s in (-1, 1)}
HIP, KNEE, ANK = {s: V((s * .095, 0, 1.02)) for s in (-1, 1)}, {s: V((s * .115, -.015, .56)) for s in (-1, 1)}, {s: V((s * .135, .01, .10)) for s in (-1, 1)}
U = InkUnit('stormbow', {'hips': (0, 0, 1.05), 'spine': (0, 0, 1.16), 'chest': (0, 0, 1.38), 'head': (0, 0, 1.665), 'hair': tuple(KNOT), 'hair2': tuple(T2), 'cape': (0, .13, 1.58), 'cape2': (0, .25, 1.06), 'tab_F': (0, -.12, 1.09), 'tab_B': (0, .12, 1.09),
    **{k + sd: tuple(p[s]) for s, sd in ((-1, '_R'), (1, '_L')) for k, p in (('arm', SH), ('fore', EL), ('hand', HAND), ('thigh', HIP), ('shin', KNEE), ('foot', ANK))},
    'bow': tuple(G), 'limbU': tuple(G), 'limbD': tuple(G), 'strU': tuple(G + V((0, BR, BT))), 'strD': tuple(G + V((0, BR, -BT))), 'arrow': tuple(NK), 'spark': tuple(NK + V((0, 0, AL + .04)))})
elf_palette(U, hair=('#6f57a8', '#42307a', '#1a1136'))       # hair as dark as a storm: the silver visor stands off it

# ------------------------------------------------------------------ legs: long, violet, in tall pale boots
for s, sd in ((-1, '_R'), (1, '_L')):
    th, shn = elf_leg(HIP[s], KNEE[s], ANK[s], s * .16, 'cloth', 'own', 'metal', 1.12, .05); U.use('base', 'thigh' + sd); th()
    d = (KNEE[s] - HIP[s]); leafplate(HIP[s] + d * .02 + V((s * .080, -.010, .03)), d + V((s * .02, 0, 0)), .39, .088, (s, -.35, .1), 'field', 'metal', .38, .07, .22, 1., .6)
    U.use('base', 'shin' + sd); shn(); leaf([KNEE[s].lerp(ANK[s], .20) + V((0, -.070, 0)), KNEE[s].lerp(ANK[s], .50) + V((0, -.070, 0)), KNEE[s].lerp(ANK[s], .90) + V((0, -.046, 0))], [.008, .016, 0], .7, (0, -1, 0), 5, 'metal', .5, 40)
    U.use('base', 'foot' + sd); shoe(ANK[s], s * .20, .88, 1.0, 'own')

# ------------------------------------------------------------------ hips: a kilt of leaves and two long tails of the team's cloth
U.use('base', 'hips')
def kilt(u, v):
    a = u * 2 * pi; f = tri(u * 8 + .5); r = mix(.130, .205, v ** .8) + .012 * f; return V((S(a) * r * 1.04, -C(a) * r * .86, 1.115 - v * (.13 + .15 * f)))
def kw(c): t = .75 * sm(1.08, .84, c.z); s = clamp(c.x / .10, -1, 1); return {'hips': 1 - t, 'thigh_L': t * (1 + s) / 2, 'thigh_R': t * (1 - s) / 2}
U.soft(sheet(kilt, 32, 3, .010, 'team', 'lining', 1.1, 50, True), kw)
T(loft([kr((0, .0, z), rx, yf, yb, k, 16, 0, 2.2) for z, rx, yf, yb, k in ((1.085, .128, .110, .112, .0), (1.095, .142, .122, .122, .010), (1.140, .130, .114, .114, .016), (1.150, .114, .098, .1, .0))], smooth=30), 'leather', .8)
leaf([(0, -.118, 1.205), (0, -.144, 1.125), (0, -.130, 1.030)], [0, .042, 0], .35, (0, -1, 0), 7, 'metal', .8, 40); detail(leaf([(0, -.152, 1.160), (0, -.165, 1.125), (0, -.150, 1.080)], [0, .018, 0], .6, (0, -1, 0), 0, 'glow', .4))
def tab(P, w0, w1, y):
    P = spline(P, 41)
    def fn(u, v): a = u * 2 - 1; t = v * (1 - .26 * abs(a)); i = min(int(t * 40), 39); c = P[i].lerp(P[i + 1], t * 40 - i); return c + V((a * mix(w0, w1, S(t * pi * .75)), y * (.03 * a * a + .02 * S(a * 4 + 3 * t) * t), 0))
    return fn
U.use('base', 'tab_F'); tf = sheet(tab([(0, -.128, 1.10), (0, -.175, .92), (.0, -.185, .72), (0, -.215, .50)], .050, .105, 1), 8, 8, .010, 'team', 'lining', 1.2, 45)
U.use('base', 'tab_B'); sheet(tab([(0, .120, 1.10), (0, .180, .92), (0, .200, .70), (0, .25, .48)], .060, .120, -1), 8, 7, .010, 'team', 'lining', 1.2, 45)

# ------------------------------------------------------------------ torso: the team's colour, a moon-silver breast of two leaves
U.use('base', 'chest')
to = elf_torso([(1.08, .118, .100, .102, 0, 0), (1.16, .104, .090, .094, .006, 0), (1.25, .116, .104, .100, .012, 0), (1.36, .150, .134, .112, .020, 0), (1.45, .172, .140, .114, .020, 0), (1.52, .172, .112, .108, .010, .005), (1.575, .110, .078, .086, 0, .01), (1.61, .066, .058, .064, 0, .01), (1.64, .052, .050, .054, 0, .0)], 'field')
U.soft(to, lambda c: {'hips': 1 - sm(1.10, 1.20, c.z), 'spine': sm(1.10, 1.20, c.z) * (1 - sm(1.20, 1.38, c.z)), 'chest': sm(1.20, 1.38, c.z)})
T(loft([kr((0, y, z), r, r, r, 0, 10) for z, r, y in ((1.60, .048, .004), (1.65, .042, -.002), (1.73, .042, -.012), (1.77, .044, -.015))]), 'skin', .7)
for s in (-1, 1):
    leaf([(s * .008, -.160, 1.27), (s * .075, -.168, 1.40), (s * .135, -.135, 1.50), (s * .170, -.070, 1.590)], [.004, .052, .044, 0], .20, (s * .4, -1, .25), 8, 'own', .9, 50)
    leaf([(s * .012, -.075, 1.655), (s * .060, -.062, 1.650), (s * .085, .0, 1.665), (s * .050, .070, 1.690)], [.020, .026, .030, .016], .30, (s, -.6, .1), 7, 'cloth', .7, 50)         # the collar
strap = [V(p) for p in ((.165, -.075, 1.575), (.09, -.172, 1.44), (0, -.190, 1.33), (-.085, -.150, 1.20), (-.135, -.02, 1.13))]
loop(spline(strap, 12), .020, .010, 'leather', .6, nrm=lambda i, p: (p.x * .5, -1, .2)); detail(leaf([(.035, -.190, 1.385), (.0, -.200, 1.335), (-.035, -.186, 1.285)], [0, .024, 0], .4, (0, -1, 0), 0, 'metal', .5))

# ------------------------------------------------------------------ the swallowtail cloak
CPW = spline([(0, .105, 1.60), (0, .185, 1.36), (0, .225, 1.05), (0, .27, .74), (0, .37, .36)], 61)
def cloak(u, v):
    a = u * 2 - 1; f = tri(u * 3 + .5); L = .40 + .60 * sm(.0, .72, abs(a)) - .30 * sm(.78, 1., abs(a)); t = v * L * 60; i = min(int(t), 59); c = CPW[i].lerp(CPW[i + 1], t - i); t /= 60
    w = .205 + .15 * t; return c + V((a * w + .03 * a * t, .065 * (f - .5) * t ** .7 - .17 * abs(a) ** 2.2 * (1 - t) ** .7, -.045 * a * a * (1 - t)))
U.use('base', 'chest'); keep(U.chain(sheet(cloak, 24, 9, .012, 'team', 'lining', 1.6, 55), 'cape', 'cape2'), 1.4)

# ------------------------------------------------------------------ the quiver on the back, its feathers in the element
QT, QB = V((.24, .35, 1.74)), V((-.05, .32, 1.10)); qa_ = (QT - QB).normalized(); qs = qa_.cross(YY).normalized(); qb = qa_.cross(qs); qb = qb if qb.y > 0 else -qb
limb(QB - qa_ * .06, QT, [(0, .004), (.10, .052), (.35, .066), (.80, .072), (.97, .078), (1., .074)], 'field', 8, 1., .3, (0, 1, 0), 40)
for t in (.30, .92): limb(QB.lerp(QT, t) - qa_ * .02, QB.lerp(QT, t) + qa_ * .02, [(0, .066), (.2, .084), (.8, .084), (1, .066)], 'metal', 8, .6, .3, (0, 1, 0), 30)
leaf([QB.lerp(QT, .36) + qb * .075, QB.lerp(QT, .58) + qb * .090, QB.lerp(QT, .88) + qb * .085], [0, .034, 0], .3, qb, 6, 'own', .6, 40)
for k, (ds, db, ln) in enumerate(((-.045, .0, .20), (.0, .035, .27), (.045, .0, .23), (.0, -.035, .18))):
    b = QT + qs * ds + qb * db; tp = b + qa_ * ln + qs * ds * .5; T(tube([b - qa_ * .05, tp], [.0085, .0085], 5, 2), 'leather', .5)
    n = (qs * (1 if k % 2 else -.4) + qb).normalized(); leaf([tp - qa_ * .15, tp - qa_ * .06, tp + qa_ * .035], [.006, .044, .010], .14, n, 0, 'el' if k != 1 else 'own', .7)

# ------------------------------------------------------------------ head: visor, braid
HM = at(HC); U.use('base', 'head')
with within(HM):
    elf_face(stern=.6)
    for s in (-1, 1): elf_ear(s, .33, .66, .60, .74, .037, ring_='metal')
    elf_cap(lambda a: mix(mix(.085, .030, sm(.15, .95, abs(a))), -.120, sm(1.35, 2.4, abs(a))) - .02 * max(0, 1 - abs(abs(a) - 1.1) / .22))
    for s in (-1, 1):
        # the visor: a leaf from the bridge of the nose over the brow, past the temple to a point behind the crown; a second under it guards the cheek
        keep(leaf([(s * .004, -.112, .004), (s * .046, -.110, .052), (s * .094, -.040, .078), (s * .108, .060, .110), (s * .100, .200, .180)], [.006, .024, .034, .032, 0], .26, (s * .8, -.75, .35), 12, 'metal', .9, 45), 1.6)
        leaf([(s * .090, -.020, .040), (s * .093, -.052, -.020), (s * .078, -.082, -.080), (s * .052, -.100, -.118)], [.012, .024, .017, 0], .25, (s, -.6, 0), 8, 'metal', .7, 45)
        lock([(s * .088, .010, .030), (s * .096, .070, .020), (s * .055, .125, .050), (s * .008, .150, .060)], [.016, .034, .034, .014], (s, .3, .0), spl=7)
        lock([(s * .080, -.050, .020), (s * .098, -.030, -.060), (s * .090, -.020, -.150), (s * .110, -.040, -.230)], [.010, .016, .013, 0], (s, -.6, 0), spl=8)
    leaf([(0, -.118, -.012), (0, -.126, .040), (0, -.110, .100), (0, -.070, .160)], [0, .015, .020, 0], .6, (0, -1, .3), 8, 'metal', .7, 45); detail(leaf([(0, -.124, .040), (0, -.134, .062), (0, -.124, .088)], [0, .009, 0], .7, (0, -1, .2), 0, 'glow', 0))
U.use('base', 'hair'); BRD = spline([KNOT + V((0, -.02, .0)), KNOT + V((0, .09, .0)), (.0, .27, 1.74), (.0, .315, 1.54), (.0, .30, 1.34), (0, .335, 1.18)], 13)
T(ball(.038, KNOT, (1, 1, .85), 8, 6), 'metal', .5)
for i in range(0, 10):      # a braid: plaits crossing left and right, black between them
    a, b = BRD[i], BRD[i + 2]; s = 1 if i % 2 else -1; w = .052 - .0026 * i; m = a.lerp(b, .45) + V((s * w * .55, .012, 0)); U.chain(leaf([a - V((s * w * .5, 0, 0)), m, b + V((s * w * .1, 0, 0))], [.012, w * .72, .006], .7, V((s * .5, .5, .2)) if i < 2 else V((s * .4, 1, .1)), 5, 'hair', .8, 50), 'hair', 'hair2')
U.chain(leaf(BRD, [.030] * 13, 1., (0, 1, .1), 0, 'ink', 0), 'hair', 'hair2')
e_ = BRD[11]; U.chain(limb(e_ + V((0, 0, .025)), e_ - V((0, -.004, .025)), [(0, .022), (.2, .036), (.8, .036), (1, .022)], 'metal', 8, .5), 'hair', 'hair2'); U.chain(lock([e_ - V((0, 0, .02)), e_ + V((0, .02, -.10)), e_ + V((0, .09, -.19))], [.016, .034, 0], (1, .3, 0), spl=7), 'hair', 'hair2')

# ------------------------------------------------------------------ arms: stacked leaves on the bow shoulder, one on the other
for s, sd in ((-1, '_R'), (1, '_L')):
    sh, el, hn = SH[s], EL[s], HAND[s]; dn = (hn - el).normalized(); da = (el - sh).normalized()
    U.use('base', 'arm' + sd); limb(sh + V((0, 0, .02)), el, [(-.05, .042), (.08, .062), (.40, .052), (.80, .046), (1.05, .046), (1.12, .03)], 'cloth', 10, .9)
    for (lx, z, dz, L, w, o_) in (((.02, .015, -1.1, .27, .080, 0), (.0, .050, -.38, .30, .086, .01), (-.045, .085, .26, .34, .082, .02)) if s < 0 else ((.0, .040, -.95, .24, .074, 0), (-.035, .070, -.10, .24, .076, .01))):
        keep(leafplate(sh + V((s * lx, .0, z)), (s, .06, dz), L, w, (-s * dz * .8, -.10, 1), 'own', 'metal', .42, .15, .26, 1.1, .55), 1.3)
    U.use('base', 'fore' + sd); limb(el - dn * .02, hn, [(0, .048), (.3, .046), (.75, .037), (1.02, .033)], 'cloth' if s < 0 else 'skin', 10, .8)
    if s < 0:
        leafplate(el + V((-.040, -.020, .055)), dn, .335, .062, (-1, -.55, 0), 'own', 'metal', .45, .05, .30, 1., .4); limb(el + dn * .20, el + dn * .235, [(0, .04), (.1, .050), (.9, .047), (1, .038)], 'metal', 10, .5)
    else:
        limb(el + dn * .10, hn + dn * .01, [(0, .044), (0, .052), (1, .044), (1, .034)], 'leather', 10, .8, .2)
        for t in (.12, .24): limb(el + dn * t, el + dn * (t + .022), [(0, .046), (.1, .056), (.9, .054), (1, .044)], 'metal', 10, .5)
    U.use('base', 'hand' + sd); g = hn + GR; fist(grip_frame(g, (0, 1, 0), el), s, 'leather' if s > 0 else 'skin', .90, .028); limb(hn + V((0, 0, .03)), g + V((0, .0, .03)), [(0, .028), (1, .029)], 'leather' if s > 0 else 'skin', 8, .5)

# ------------------------------------------------------------------ the bow: two great leaves, blades at their ears; the string glows
P2 = lambda y, z, s: G + V((0, y, s * z))
U.use('base', 'bow'); T(loft([kr(P2(0, z, 1), .016 * k, .024 * k, .022 * k, 0, 8) for z, k in ((-.13, .8), (-.10, 1.15), (0, 1.), (.10, 1.15), (.13, .8))], smooth=50), 'leather', .8)
for s in (-1, 1): leaf([P2(-.006, .085, s), P2(-.040, .130, s), P2(-.105, .235, s)], [.024, .032, 0], .5, (1, 0, 0), 5, 'metal', .8, 40)
for s, lb in ((1, 'limbU'), (-1, 'limbD')):
    U.use('base', lb); LP = [(.0, .08), (-.035, .22), (-.022, .40), (.055, .60), (.165, .76), (.262, .905), (.255, 1.02), (.185, 1.11)]
    keep(leaf([P2(y, z, s) for y, z in LP], [.026, .040, .038, .033, .027, .023, .019, .010], .42, (1, 0, 0), 18, 'own', 1.3, 50), 2.2)
    leaf([P2(y - .004, z, s) + V((0, 0, 0)) for y, z in LP[:5]], [.004, .012, .013, .011, 0], 1.75, (1, 0, 0), 12, 'glow', 0, 60, tmin=.0165)          # the rune along its middle
    keep(leaf([P2(.262, .90, s), P2(.300, 1.00, s), P2(.235, 1.115, s), P2(.075, 1.190, s), P2(-.09, 1.17, s)], [.012, .032, .046, .036, 0], .24, (1, 0, 0), 12, 'metal', 1.2, 40), 2)
    leaf([P2(.215, .800, s), P2(.300, .865, s), P2(.400, .980, s)], [.016, .026, 0], .3, (1, 0, 0), 6, 'metal', .8, 40)
    leaf([P2(-.050, .235, s), P2(-.075, .310, s), P2(-.070, .42, s)], [0, .018, 0], .5, (1, 0, 0), 5, 'metal', .6, 40)
MID = G + V((0, BR, 0))
for s, sb in ((1, 'strU'), (-1, 'strD')): U.use('base', sb); T(tube([P2(BR, BT, s), MID], [.0070, .0070], 5, 2, smooth=60), 'glow', .45)

# ------------------------------------------------------------------ the arrow (along +z from the nock) and the spark on its head
U.use('base', 'arrow'); T(tube([NK, NK + V((0, 0, AL - .05))], [.0095, .0095], 6, 2), 'own', .7)
for a in (0, pi / 2): leaf([NK + V((0, 0, AL - .08)), NK + V((0, 0, AL - .035)), NK + V((0, 0, AL + .10))], [.012, .036, 0], .25, (C(a), S(a), 0), 0, 'metal', .8)
for a in (0, 2.1, 4.2): d = V((C(a), S(a), 0)); leaf([NK + d * .008 + V((0, 0, .26)), NK + d * .035 + V((0, 0, .10)), NK + d * .050 + V((0, 0, .03))], [0, .028, .010], .2, d.cross(UP), 0, 'el', .6)
U.use('base', 'spark'); sp = NK + V((0, 0, AL + .04))
for a in (.4, .4 + pi / 2): leaf([sp - V((0, 0, .07)), sp, sp + V((0, 0, .15))], [0, .030, 0], .5, (C(a), S(a), 0), 0, 'glow', .5)
for i in range(4): a = i * pi / 2 + .1; d = V((C(a), S(a), 0)); leaf([sp + d * .02, sp + d * .06 - UP * .02, sp + d * .145 - UP * .07], [.010, .018, 0], .5, UP + d * .3, 0, 'el', .5)

# ------------------------------------------------------------------ its own element: the bow arcs
for s, lb in ((1, 'limbU'), (-1, 'limbD')):
    U.use('E_Storm_0', lb); bolt(P2(.02, 1.14, s), V((0, -1, s * .15)), V((0, 0, s)), .26, .026, (1, 0, 0), 3, .20); bolt(P2(-.05, .40, s), V((0, -.8, s * .9)), V((0, .9, s * .8)), .24, .028, (1, 0, 0), 2, .20)
    U.use('E_Storm_1', lb); bolt(P2(-.03, .22, s), V((0, -1, s * .55)), V((0, .5, s)), .30, .032, (1, 0, 0), 3, .18); bolt(P2(.24, .92, s), V((0, .7, s * 1.)), V((0, -1, s * .6)), .30, .030, (1, 0, 0), 3, .18)
    U.use('E_Storm_2', lb); bolt(P2(-.0, 1.17, s), V((0, -1, s * .75)), V((0, .7, s)), .46, .044, (1, 0, 0), 4, .16); bolt(P2(-.02, .52, s), V((0, -1, s * .8)), V((0, .8, s)), .42, .040, (1, 0, 0), 4, .16)
U.use('E_Storm_1', 'chest')
for ds, L in ((-.045, .20), (.045, .24)): rod(QT + qs * ds, qa_, L + .06)

# ------------------------------------------------------------------ worn
U.use('W_0', 'arm_R'); leaf([SH[-1] + V((-.05, -.05, .135)), SH[-1] + V((-.10, -.02, .160)), SH[-1] + V((-.13, -.035, .160)), SH[-1] + V((-.20, .01, .165))], [.010, .009, .008, 0], .6, (0, -.2, 1), 0, 'ink', 0)
U.use('W_0', 'thigh_L')
for i in range(3): a = HIP[1].lerp(KNEE[1], .50 + .09 * i); limb(a, a - V((0, 0, .035)), [(0, .080), (.5, .087), (1, .078)], 'bone', 8, .5, up=(.3 * i, -1, .2))
U.use('W_0', 'chest'); p = V((-.12, .10, 1.44)); d = V((-.45, .85, .35)).normalized(); T(tube([p, p + d * .26], [.0085, .0085], 5, 2), 'leather', .6)
for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .16, p + d * .21, p + d * .29], [.004, .030, .022], .12, n, 0, 'fur', .5)

def limbM(s): return Matrix.Translation(P2(-.022, .11, s)) @ Matrix(((0, s, 0, 0), (-1, 0, 0, 0), (0, 0, s, 0), (0, 0, 0, 1))) @ Matrix.Diagonal((1.7, 1.7, .46, 1))
U.kit(crest={'at': HC + V((0, .03, .020)), 'k': .84}, shoulders=[{'at': SH[s] + V((s * .05, .03, .115 if s < 0 else .10)), 's': s, 'bone': b, 'k': .88, 'first': s < 0} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      weapon=[{'M': limbM(1), 'bone': 'limbU', 'blade': False}, {'M': limbM(-1), 'bone': 'limbD', 'blade': False}], sign={'at': (0, -.17, .74), 'k': .40, 'bone': 'tab_F', 'on': [tf]}, back={'at': (0, .16, 1.50), 'k': .92}, feet={})
U.finish()
