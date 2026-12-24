"""Flame Adept, Ink Legend: a candle in a robe. One tall flame shape from the train on the ground to the tail of her hair, long bell sleeves drawn to points, a moon-crescent staff with the fire in its horns."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_elves_ink import *
HC = V((0, -.025, 1.80)); KNOT, T2, T3 = V((0, .13, 1.90)), V((0, .33, 1.64)), V((0, .37, 1.22))
S0 = V((-.31, -.03, .87)); F0 = V((-.31, -.03, 2.10))
SH, EL, HN = {s: V((s * .205, .0, 1.50)) for s in (-1, 1)}, {s: V((s * .265, .0, 1.215)) for s in (-1, 1)}, {s: V((s * .30, -.01, .945)) for s in (-1, 1)}
HIP, KNEE, ANK = {s: V((s * .085, 0, 1.0)) for s in (-1, 1)}, {s: V((s * .09, -.01, .55)) for s in (-1, 1)}, {s: V((s * .095, .015, .10)) for s in (-1, 1)}
U = InkUnit('flame_adept', {'hips': (0, 0, 1.04), 'spine': (0, 0, 1.14), 'chest': (0, 0, 1.34), 'head': (0, 0, 1.61), 'hair': tuple(KNOT), 'hair2': tuple(T2), 'staff': tuple(S0), 'flame': tuple(F0), 'tip': tuple(F0 + V((0, 0, .1))),
    **{k + sd: tuple(p[s]) for s, sd in ((-1, '_R'), (1, '_L')) for k, p in (('arm', SH), ('fore', EL), ('hand', HN), ('thigh', HIP), ('shin', KNEE), ('foot', ANK))},
    'skirt_R': (-.06, 0, 1.08), 'skirt_L': (.06, 0, 1.08), 'panel_F': (0, -.13, 1.08), 'panel_B': (0, .12, 1.08)})
elf_palette(U)

# ------------------------------------------------------------------ robe: a sheath to the knee, then it opens like a lily; slit up to the hip over her left leg
U.use('base', 'hips'); SLIT = .52
def robe(u, v):
    gap = .03 + .34 * v ** 1.2; a = SLIT + gap + u * (2 * pi - 2 * gap); f = tri(u * 7); k = v
    r = mix(mix(.128, .170, sm(0, .22, k)), mix(.20, .40, sm(.45, 1., k) ** 1.1), sm(.15, .95, k)) + .055 * (f - .5) * k ** .8; bk = max(0, -C(a))
    ln = 1.095 - .20 * (1 - f) * k; zz = 1.135 - ln * k * (1 + .0 * bk); y = -C(a) * r * (.86 + .22 * k * bk) + (.02 + .15 * k * k) * (.35 + .65 * bk)
    return V((S(a) * r * (1 + .06 * S(3 * k)), y, max(zz, .022)))
rb = sheet(robe, 28, 7, .010, 'team', 'lining', 1.5, 55, ref=(0, .05, .6))
def rw(c): t = sm(1.10, .74, c.z); s = clamp(c.x / .16, -1, 1); return {'hips': 1 - t, 'skirt_L': t * (1 + s) / 2, 'skirt_R': t * (1 - s) / 2}
U.soft(rb, rw)
# a second, shorter layer over the hips, cut in leaves
def over(u, v):
    a = u * 2 * pi; f = tri(u * 6 + .5); r = mix(.122, .205, sm(0, 1, v)) + .02 * f * v; return V((S(a) * r, -C(a) * r * .84 + .02 * v, 1.150 - v * (.13 + .21 * f + .05 * max(0, -C(a)))))
U.soft(sheet(over, 24, 3, .010, 'cloth', 'clothD', 1., 55, True), lambda c: {k: x for k, x in (('hips', 1 - .6 * sm(1.05, .82, c.z)), ('skirt_L', .6 * sm(1.05, .82, c.z) * (1 + clamp(c.x / .12, -1, 1)) / 2), ('skirt_R', .6 * sm(1.05, .82, c.z) * (1 - clamp(c.x / .12, -1, 1)) / 2))})
T(loft([kr((0, .0, z), rx, yf, yb, k, 16, 0, 2.2) for z, rx, yf, yb, k in ((1.105, .124, .105, .108, .0), (1.115, .136, .116, .118, .012), (1.165, .124, .108, .108, .020), (1.175, .110, .092, .095, .0))], smooth=30), 'metal', .8)
leaf([(0, -.118, 1.225), (0, -.140, 1.145), (0, -.126, 1.02)], [0, .050, 0], .35, (0, -1, 0), 7, 'metal', .8, 40); detail(leaf([(0, -.150, 1.180), (0, -.162, 1.145), (0, -.146, 1.095)], [0, .022, 0], .6, (0, -1, 0), 0, 'glow', .4))
# the long front panel
PF = spline([(0, -.125, 1.12), (0, -.205, .92), (0, -.225, .68), (-.01, -.265, .42), (-.03, -.31, .20)], 41)
def panel(u, v):
    a = u * 2 - 1; t = v * (1 - .22 * abs(a) ** 1.1); i = min(int(t * 40), 39); c = PF[i].lerp(PF[i + 1], t * 40 - i); w = .070 + .055 * S(t * pi * .8); return c + V((a * w, .030 * a * a + .012 * S(a * 5 + 4 * t) * t, 0))
U.use('base', 'panel_F'); pf = sheet(panel, 8, 9, .010, 'own', 'hide', 1.2, 45)
loop([panel(u, 1) + V((0, -.004, .012)) for u in [i / 8 for i in range(9)]], .010, .008, 'metal', .5, nrm=lambda i, p: (0, -1, .2))
# the train
PB = spline([(0, .115, 1.14), (0, .20, .90), (0, .26, .60), (0, .36, .28), (0, .56, .05)], 41)
def train(u, v):
    a = u * 2 - 1; f = abs(S(u * 3 * pi)); t = v * (1 - .16 * abs(a) - .10 * (1 - f)); i = min(int(t * 40), 39); c = PB[i].lerp(PB[i + 1], t * 40 - i); w = .085 + .20 * t; return V((c.x + a * w, c.y - .05 * abs(a) ** 2 * (1 - t) + .045 * (f - .5) * t, max(c.z + .02 * f * t, .03)))
U.use('base', 'panel_B'); sheet(train, 14, 9, .010, 'team', 'lining', 1.5, 55)

# ------------------------------------------------------------------ legs, only seen in the slit and at the hem
for s, sd in ((-1, '_R'), (1, '_L')):
    th, shn = elf_leg(HIP[s], KNEE[s], ANK[s], s * .12, cuff=.03); U.use('base', 'thigh' + sd); th(); U.use('base', 'shin' + sd); shn(); U.use('base', 'foot' + sd); shoe(ANK[s], s * .16, .82, .95, 'own')

# ------------------------------------------------------------------ torso: violet bodice, a mantle of the team's cloth, collar leaves
U.use('base', 'chest')
to = elf_torso([(1.10, .112, .094, .098, 0, 0), (1.17, .100, .086, .090, .004, 0), (1.25, .112, .100, .094, .010, 0), (1.34, .136, .134, .104, .012, 0), (1.40, .148, .140, .108, .010, 0), (1.47, .160, .110, .105, .008, 0), (1.525, .130, .080, .085, 0, .005), (1.56, .070, .058, .066, 0, .01), (1.60, .050, .048, .052, 0, 0)])
U.soft(to, lambda c: {'hips': 1 - sm(1.10, 1.18, c.z), 'spine': sm(1.10, 1.18, c.z) * (1 - sm(1.18, 1.34, c.z)), 'chest': sm(1.18, 1.34, c.z)})
T(loft([kr((0, y, z), r, r, r, 0, 10) for z, r, y in ((1.545, .046, .004), (1.60, .040, -.002), (1.68, .040, -.012), (1.72, .042, -.015))]), 'skin', .7)
leaf([(0, -.142, 1.17), (0, -.158, 1.33), (0, -.135, 1.47), (0, -.075, 1.555)], [.012, .034, .030, .004], .3, (0, -1, .1), 8, 'own', .7, 50)
for z in (1.27, 1.34, 1.41): detail(leaf([(-.026, -.150, z), (0, -.172, z - .012), (.026, -.150, z)], [0, .006, 0], .6, (0, -1, 0), 0, 'metal', .3))
def mantle(u, v):
    a = u * 2 * pi; f = tri(u * 8 + .5); sd = abs(S(a)); r = mix(.060, .185 + .095 * sd, v ** .8); x, y = S(a) * r * (1.02 + .06 * v * sd), -C(a) * r * (.80 + (.02 if C(a) > 0 else .12)); z = 1.585 - (.022 * v + (.135 + .11 * f) * v ** 2.1) + .02 * sd * S(v * pi); return V((x, y - (.02 * v if C(a) > 0 else -.01), z))
U.soft(sheet(mantle, 32, 4, .010, 'team', 'lining', 1.2, 50, True), lambda c: {'chest': 1 - .55 * sm(.17, .26, abs(c.x)), 'arm_L': .55 * sm(.17, .26, c.x), 'arm_R': .55 * sm(.17, .26, -c.x)})
for s in (-1, 1):       # the collar: two leaves standing up behind the ears, and two small ones at the throat
    leafplate((s * .045, .055, 1.545), (s * .55, .42, 1), .36, .066, (-s * .85, -.55, .2), 'own', 'metal', .50, -.10, .14, 1.1, .7)
    leafplate((s * .050, -.030, 1.545), (s * .75, -.10, 1), .155, .040, (s * .3, -1, .3), 'own', None, .45, .06, .2, .8, .7)
detail(T(ball(.022, (0, -.086, 1.545), (1, .6, 1.3), 6, 4, 0), 'metal', .5))

# ------------------------------------------------------------------ head: hair swept back from the brow in one long tail that licks up at its end
HM = at(HC, (0, 0, 0), 1.0); U.use('base', 'head')
with within(HM):
    elf_face()
    for s in (-1, 1): elf_ear(s, .34, .60, .74, .70, .038)
    elf_cap()
    for s in (-1, 1):       # locks before the ears, and the waves over them into the knot
        lock([(s * .055, -.075, .100), (s * .095, -.055, .030), (s * .100, -.040, -.070), (s * .078, -.050, -.165), (s * .092, -.075, -.235)], [.012, .024, .021, .015, 0], (s, -.7, 0), spl=10)
        lock([(s * .030, -.085, .098), (s * .085, -.030, .105), (s * .090, .070, .100), (s * .030, .150, .100)], [.012, .034, .036, .016], (s, -.1, .5), spl=8)
        lock([(s * .088, .010, .040), (s * .098, .070, .030), (s * .060, .135, .060), (s * .010, .165, .090)], [.016, .034, .034, .014], (s, .3, .0), spl=7)
    # circlet: a thin band and a flame of metal on the brow
    cp_ = [V((S(a) * .101, -C(a) * .110 + .002, .070 - .018 * C(a) + .02 * abs(S(a)))) for a in [(-1.35 + 2.7 * i / 10) for i in range(11)]]
    loop(cp_, .0075, .008, 'metal', .5, nrm=lambda i, p: (p.x, p.y, 0)); leaf([(0, -.112, .030), (0, -.124, .062), (0, -.118, .120)], [0, .017, 0], .45, (0, -1, .1), 5, 'metal', .6, 40); detail(leaf([(0, -.125, .046), (0, -.133, .062), (0, -.128, .082)], [0, .008, 0], .7, (0, -1, 0), 0, 'glow', 0))
U.use('base', 'hair')
def tail(pts, ws, n, pal='hair', ink=1.1, spl=16): return U.chain(leaf(pts, ws, .40, n, spl, pal, ink, 60), 'hair', 'hair2')
T(ball(.045, KNOT, (1, 1, .8), 8, 6), 'metal', .6)
tail([KNOT + V((0, -.03, -.01)), KNOT + V((0, .13, .035)), (.01, .36, 1.72), (.0, .375, 1.42), (-.02, .33, 1.15), (.01, .46, .97)], [.030, .070, .088, .080, .055, 0], (1, .1, .1), ink=1.3)
tail([KNOT + V((.02, -.02, 0)), KNOT + V((.04, .10, .00)), (.07, .29, 1.72), (.075, .30, 1.46), (.06, .36, 1.24)], [.022, .050, .058, .046, 0], (1, .5, .1))
tail([KNOT + V((-.02, -.02, 0)), KNOT + V((-.04, .10, .00)), (-.07, .29, 1.70), (-.08, .29, 1.40), (-.05, .40, 1.10), (-.08, .50, 1.05)], [.022, .050, .060, .050, .030, 0], (-1, .5, .1))
for s in (-1, 1): tail([KNOT + V((s * .045, .08, .0)), (s * .118, .27, 1.70), (s * .125, .30, 1.45), (s * .10, .30, 1.20)], [.006, .017, .019, 0], (s, .3, .1), 'cloth', .5, 10)
for s, z, k in ((1, .0, 1.), (-1, .03, .8)): tail([KNOT + V((s * .03, .06, .025)), (s * .085, .355, 1.74 + z), (s * .10, .415, 1.47 + z), (s * .075, .50, 1.27 + z), (s * .05, .66, 1.24 + z)], [.010, .024 * k, .030 * k, .022 * k, 0], (s, .5, .1), 'el', .8, 14)

# ------------------------------------------------------------------ arms: tight violet sleeves, then bells of moon silver drawn to a long point
for s, sd in ((-1, '_R'), (1, '_L')):
    sh, el, hn = SH[s], EL[s], HN[s]; dn = (hn - el).normalized()
    U.use('base', 'arm' + sd); limb(sh + V((0, 0, .02)), el, [(-.05, .040), (.08, .062), (.40, .052), (.80, .046), (1.05, .045), (1.12, .03)], 'cloth', 10, .9)
    leafplate(sh + V((-s * .045, .0, .070)), (s * 1, .05, .02), .275, .086, (s * .20, -.05, 1), 'own', 'metal', .42, .16, .26, 1.1, .55)
    leafplate(sh + V((-s * .010, .0, .035)), (s * 1, .05, -.85), .25, .074, (s * 1, -.05, .75), 'own', 'metal', .42, .14, .26, 1., .6)
    U.use('base', 'fore' + sd); limb(el - dn * .02, hn, [(0, .047), (.3, .044), (.7, .036), (1.02, .032)], 'cloth', 10, .8)
    X = V((1, 0, 0)); Mb = frame(el, dn, (0, -1, 0))
    def bell(u, v, el=el, dn=dn):
        a = u * 2 * pi; b = max(0, -C(a)); r = mix(.050, .125, v ** 1.5); ln = (.085 + .185 * v) * 1. + (.10 * b ** 2 + .01 * abs(S(a * 3))) * v; c = el + dn * ln; return c + V((S(a) * r * .74, -C(a) * r * .9 + .30 * b ** 2.4 * v ** 1.3, 0))
    sheet(bell, 14, 5, .009, 'own', 'hide', 1.2, 50, True); pass
    loop([bell(i / 14, 1.0) for i in range(14)], .012, .007, 'metal', .5, True, lambda i, p: (S(i / 14 * 2 * pi), -C(i / 14 * 2 * pi), 0))
    limb(el + dn * .055, el + dn * .115, [(0, .046), (.0, .058), (.5, .064), (1, .056), (1, .044)], 'metal', 10, .7, .3)
    U.use('base', 'hand' + sd)
    if s < 0: fist(grip_frame(S0, (0, -.55, .83), el), s, 'skin', .86, .026); limb(hn + V((0, 0, .03)), S0 + V((.0, .01, .03)), [(0, .025), (1, .027)], 'skin', 8, .6)
    else: elf_hand(at(hn), s, spread=.20, curl=.30)

# ------------------------------------------------------------------ the crescent staff
U.use('base', 'staff'); CY = -.72; ax = V((C(CY), S(CY), 0)); nx = V((S(CY), -C(CY), 0))        # the crescent stands across, so that it is seen from the front and from the side
T(loft([kr(S0 + V((0, 0, z)), r, r, r, 0, 8) for z, r in ((-.80, .014), (-.60, .0185), (0, .0195), (.60, .0185), (1.02, .021), (1.05, .015))], smooth=50), 'clothD', 1.)
leaf([S0 + V((0, 0, -.70)), S0 + V((0, 0, -.77)), S0 + V((0, 0, -.86))], [.018, .030, 0], .8, nx, 0, 'metal', .7)
for z in (-.13, .13): T(loft([kr(S0 + V((0, 0, z + d)), r, r, r, 0, 8) for d, r in ((-.022, .019), (-.012, .029), (.012, .029), (.022, .019))], smooth=30), 'metal', .5)
q = lambda x, z: F0 + ax * x + V((0, 0, z))
for s in (-1, 1):       # each horn one stroke, broad at the bottom; a barb under it
    keep(leaf([q(-s * .015, -.170), q(s * .125, -.150), q(s * .225, -.020), q(s * .225, .150), q(s * .120, .330)], [.036, .052, .050, .034, 0], .30, nx, 14, 'metal', 1.3, 50), 2)
    leaf([q(s * .10, -.150), q(s * .19, -.170), q(s * .300, -.090)], [.020, .026, 0], .35, nx, 6, 'metal', .8, 40)
    leaf([q(s * .012, -.40), q(s * .055, -.32), q(s * .035, -.18)], [0, .026, .010], .5, nx, 7, 'own', .7, 50)
leaf([q(0, -.215), q(0, -.150), q(0, -.060)], [.030, .034, 0], .6, nx, 0, 'metal', .8)
U.use('base', 'flame')      # a heart of light with three strokes round it: any element's
f = lambda x, z, y=0.: F0 + ax * x + nx * y + V((0, 0, z))
leaf([f(0, -.09), f(0, .02), f(0, .17)], [0, .060, 0], .8, nx, 0, 'glow', .8)
for s, k in ((1, 1.), (-1, .8)): leaf([f(s * .01, -.10), f(s * .085, -.02, .02), f(s * .075, .11, .02), f(s * .015, .26 * k, .0)], [.012, .036, .034, 0], .4, nx, 8, 'el', .8, 60)
leaf([f(0, -.10, -.02), f(.02, -.01, -.075), f(.0, .11, -.07), f(.03, .34, -.02)], [.012, .045, .045, 0], .4, ax, 8, 'el', .8, 60)
for b in ('orb1', 'orb2'):
    U.use('base', b); c = U.H[b]; leaf([c + V((0, 0, -.05)), c, c + V((0, 0, .075))], [0, .030, 0], .9, (1, -1, 0), 0, 'glow', .6); leaf([c + V((-.01, .0, -.055)), c + V((.042, 0, .005)), c + V((.008, .0, .13))], [.004, .022, 0], .4, (1, -1, 0), 6, 'el', .5, 60); leaf([c + V((.01, 0, -.055)), c + V((-.042, 0, -.01)), c + V((-.012, 0, .085))], [.004, .020, 0], .4, (1, -1, 0), 6, 'el', .5, 60)

# her own element: the staff burns, the hem and the hair catch
U.use('E_Fire_0', 'flame')
for x, y, L, w in ((.0, .03, .40, .070), (.055, -.03, .30, .050), (-.055, .0, .33, .055)): flame(f(x, -.07, y), UP + ax * x * 3, ax * (1 if x >= 0 else -1), L, w, nx)
U.use('E_Fire_1', 'flame')
for x, y, L, w in ((.02, -.05, .55, .080), (-.05, .04, .44, .066)): flame(f(x, -.06, y), UP + ax * x * 4, ax * (-1 if x >= 0 else 1), L, w, nx)
U.use('E_Fire_1', 'hair')
for x, y, z, L in ((.02, .33, 1.70, .36), (-.03, .42, 1.42, .34), (.02, .40, 1.18, .30)): U.chain(flame((x, y, z), (x * 2, 1, .55), UP, L, .060, (1, 0, 0)), 'hair', 'hair2')
for lv, idx in ((1, (3, 9, 15, 21, 25)), (2, (1, 6, 12, 18, 23, 27))):
    U.use('E_Fire_%d' % lv, 'hips')
    for i in idx: p = robe(i / 28, 1.); d = V((p.x, p.y - .1, 0)).normalized(); U.soft(flame(p - d * .02 - UP * .01, d * .45 + UP, d.cross(UP) * (1 if i % 2 else -1), .20 + .08 * lv, .046, d), rw)

# ------------------------------------------------------------------ worn
U.use('W_0', 'chest'); leaf([(-.045, -.152, 1.22), (-.02, -.166, 1.27), (-.035, -.168, 1.31), (.005, -.168, 1.38)], [.010, .008, .007, 0], .5, (0, -1, 0), 0, 'ink', 0)
U.use('W_0', 'fore_L')
for i in range(3): limb(EL[1] + V((.006 * i, 0, -.02 + .035 * i)), EL[1] + V((.006 * i, 0, .005 + .035 * i)), [(0, .048), (.5, .054), (1, .048)], 'bone', 8, .5, up=(.3 * i, -1, .2))
U.use('W_0', 'staff'); leaf([S0 + V((-.022, -.022, .42)), S0 + V((.022, -.022, .47)), S0 + V((-.022, -.022, .52)), S0 + V((.022, -.022, .57))], [.012, .012, .012, .012], .4, (0, -1, 0), 0, 'bone', .5)

U.kit(crest={'at': HC + V((0, .012, .012)), 'k': .84}, shoulders=[{'at': SH[s] + V((s * .06, .02, .085)), 's': s, 'bone': b, 'k': .86, 'first': s > 0} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      weapon={'at': S0 + V((0, 0, .34)), 'k': (2.1, 2.1, .56), 'rot': (0, 0, CY), 'bone': 'staff', 'blade': False}, sign={'at': (0, -.20, .80), 'k': .42, 'bone': 'panel_F', 'on': [pf]}, back={'at': (0, .13, 1.47), 'k': .92}, feet={'k': 1.05})
U.finish()
