"""Nightblade, Ink Legend: a raven with two fangs. A hood drawn to a beak over a masked lavender face, a cloak cut into long feathers, a dark lean body folded in a crouch, and two great curved blades."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_elves_ink import *
HC = V((0, -.045, 1.79)); GR = V((0, -.02, -.07))
SH, EL, HN = {s: V((s * .225, .0, 1.525)) for s in (-1, 1)}, {s: V((s * .295, .01, 1.225)) for s in (-1, 1)}, {s: V((s * .33, -.03, .965)) for s in (-1, 1)}
HIP, KNEE, ANK = {s: V((s * .10, 0, .99)) for s in (-1, 1)}, {s: V((s * .125, -.01, .55)) for s in (-1, 1)}, {s: V((s * .135, .02, .11)) for s in (-1, 1)}
U = InkUnit('nightblade', {'hips': (0, 0, 1.03), 'spine': (0, 0, 1.15), 'chest': (0, 0, 1.36), 'head': (0, -.01, 1.625), 'cape': (0, .13, 1.55), 'cape2': (0, .27, 1.02), 'scarf': (.06, .10, 1.60), 'peak': tuple(HC + V((0, .21, .02))), 'tab_F': (0, -.12, 1.07),
    **{k + sd: tuple(p[s]) for s, sd in ((-1, '_R'), (1, '_L')) for k, p in (('arm', SH), ('fore', EL), ('hand', HN), ('thigh', HIP), ('shin', KNEE), ('foot', ANK))},
    'dagger_R': tuple(HN[-1] + GR), 'dagger_L': tuple(HN[1] + GR)})
elf_palette(U, skin=('#cbb9ee', '#8d74c6', '#3b2a66'), skinD=('#9a7fcf', '#66499c', '#2c1d50'))

# ------------------------------------------------------------------ legs: dark hose bound in moon-silver wraps
for s, sd in ((-1, '_R'), (1, '_L')):
    h, k, a = HIP[s], KNEE[s], ANK[s]; th, shn = elf_leg(h, k, a, s * .14, 'clothD', 'clothD', 'metal', 1.10, .02); U.use('base', 'thigh' + sd); th()
    leafplate(h + (k - h) * .05 + V((s * .078, -.03, .02)), (k - h) + V((s * .02, 0, 0)), .36, .074, (s, -.45, .1), 'cloth', 'metal', .40, .07, .22, 1., .5)
    U.use('base', 'shin' + sd); shn()
    for t, r in ((.30, .062), (.46, .056), (.62, .049), (.78, .044)): c = k.lerp(a, t); limb(c + V((0, 0, .030)), c - V((0, .002, .028)), [(0, r * .92), (.12, r * 1.08), (.88, r * 1.02), (1, r * .86)], 'own', 10, .7, .12, (s * .1, -1, .3 * (-1 if t in (.46, .78) else 1)))
    U.use('base', 'foot' + sd); shoe(a, s * .18, .90, .98, 'clothD'); D = V((S(s * .18), -C(s * .18), 0)); leaf([a + D * .03 + V((0, 0, .012)), a + D * .10 + V((0, 0, -.018)), a + D * .20 + V((0, 0, -.062))], [.020, .034, 0], .5, D + UP * 1.4, 5, 'own', .6, 40)

# ------------------------------------------------------------------ hips and torso
U.use('base', 'hips')
def kilt(u, v):
    a = u * 2 * pi; f = tri(u * 7); r = mix(.128, .200, v ** .8) + .012 * f; return V((S(a) * r * 1.04, -C(a) * r * .88, 1.105 - v * (.12 + .17 * f)))
def kw(c): t = .75 * sm(1.08, .84, c.z); s = clamp(c.x / .10, -1, 1); return {'hips': 1 - t, 'thigh_L': t * (1 + s) / 2, 'thigh_R': t * (1 - s) / 2}
U.soft(sheet(kilt, 28, 3, .010, 'clothD', 'cloth', 1.1, 50, True), kw)
T(loft([kr((0, .0, z), rx, yf, yb, k, 16, 0, 2.2) for z, rx, yf, yb, k in ((1.070, .128, .110, .112, .0), (1.080, .144, .124, .124, .010), (1.150, .128, .114, .114, .016), (1.160, .112, .098, .1, .0))], smooth=30), 'cloth', .8)
leaf([(0, -.118, 1.195), (0, -.146, 1.115), (0, -.130, 1.035)], [0, .040, 0], .35, (0, -1, 0), 7, 'metal', .8, 40); detail(leaf([(0, -.152, 1.150), (0, -.166, 1.115), (0, -.150, 1.075)], [0, .017, 0], .6, (0, -1, 0), 0, 'glow', .4))
PF = spline([(0, -.126, 1.09), (0, -.185, .92), (0, -.205, .72), (0, -.24, .54)], 41)
def tab(u, v): a = u * 2 - 1; t = v * (1 - .30 * abs(a)); i = min(int(t * 40), 39); c = PF[i].lerp(PF[i + 1], t * 40 - i); return c + V((a * mix(.055, .100, S(t * pi * .75)), .03 * a * a + .02 * S(a * 4 + 3 * t) * t, 0))
U.use('base', 'tab_F'); tf = sheet(tab, 8, 8, .010, 'team', 'lining', 1.2, 45)
U.use('base', 'chest')
to = elf_torso([(1.07, .120, .102, .104, 0, 0), (1.15, .106, .092, .096, .006, 0), (1.24, .120, .106, .102, .012, 0), (1.35, .156, .134, .114, .020, 0), (1.44, .180, .140, .118, .020, 0), (1.51, .178, .112, .110, .010, .005), (1.565, .110, .078, .086, 0, .01), (1.60, .066, .058, .064, 0, .01), (1.64, .050, .050, .054, 0, .0)], 'clothD')
U.soft(to, lambda c: {'hips': 1 - sm(1.10, 1.20, c.z), 'spine': sm(1.10, 1.20, c.z) * (1 - sm(1.20, 1.36, c.z)), 'chest': sm(1.20, 1.36, c.z)})
T(loft([kr((0, y, z), r, r, r, 0, 10) for z, r, y in ((1.58, .050, .002), (1.66, .044, -.012), (1.76, .046, -.03))]), 'ink', .5)
for s in (-1, 1): leaf([(s * .010, -.158, 1.24), (s * .065, -.166, 1.35), (s * .110, -.142, 1.44), (s * .130, -.085, 1.53)], [.004, .040, .034, 0], .22, (s * .4, -1, .25), 8, 'cloth', .8, 50)
strap = spline([V(p) for p in ((-.175, -.070, 1.54), (-.095, -.172, 1.42), (0, -.188, 1.31), (.085, -.150, 1.19), (.135, -.02, 1.12))], 12); loop(strap, .022, .010, 'leather', .6, nrm=lambda i, p: (p.x * .5, -1, .2))
for i in (3, 5, 7):         # throwing knives on it
    p = strap[i] + V((0, -.014, 0)); leaf([p + V((.020, .0, .046)), p + V((.006, -.012, .010)), p + V((-.026, .004, -.075))], [.010, .017, 0], .4, (p.x * .5, -1, .1), 0, 'own', .5); detail(leaf([p + V((.026, .0, .062)), p + V((.016, -.004, .030))], [.013, .009], .8, (p.x * .5, -1, .1), 0, 'metal', .4))

# ------------------------------------------------------------------ head: the mask, the ears, and the hood drawn to a beak
HM = at(HC); U.use('base', 'head')
with within(HM):
    elf_face(stern=1.6, mask='clothD')
    for s in (-1, 1): elf_ear(s, .36, .66, .42, .74, .038, y=.020, z=.005, ring_='metal'); lock([(s * .040, -.080, .090), (s * .092, -.075, .010), (s * .086, -.085, -.095), (s * .110, -.135, -.200)], [.008, .021, .017, 0], (s * .7, -1, 0), spl=9)
def hood(u, v):
    a = (u * 2 - 1) * 2.42; c = max(0, C(a)); top = c ** 2.2; y0 = -.085 - .185 * top + .030 * max(0, -C(a)); t = v; r = math.sqrt(max(0, 1 - max(0, t - .22) ** 2 / .62)) if t < 1 else 0
    r = max(.03, r); rx, rz = .118 * r * (1 + .10 * S(t * pi)), .160 * r; y = mix(y0, .235, t ** .9); z = rz * C(a) + .024 - .080 * top * (1 - t) ** 3.2 + .045 * S(t * pi) * c - .02 * t * t
    return HC + V((rx * S(a) * (1 - .22 * max(0, -C(a))), y, z))
hd = keep(sheet(hood, 18, 10, .010, 'team', 'clothD', 1.5, 60, ref=tuple(HC)), 1.5); U.soft(hd, lambda c: {'head': 1 - sm(.14, .30, c.y - HC.y), 'peak': sm(.14, .30, c.y - HC.y)})
loop([hood(i / 18, 0) + V((0, -.004, 0)) for i in range(19)], .013, .009, 'metal', .7, nrm=lambda i, p: p - HC - V((0, .10, 0)) + V((0, -.12, 0)))
keep(leaf([hood(.5, t) + V((0, 0, .004)) for t in (0, .06, .16, .32, .55, .80)], [.004, .016, .020, .018, .012, 0], .8, (0, 0, 1), 0, 'metal', .6), 1.5)      # the ridge of the beak
leaf([hood(.5, 0) + V((0, .03, .004)), hood(.5, 0) + V((0, -.010, -.012)), hood(.5, 0) + V((0, -.022, -.075))], [.020, .016, 0], .8, (0, -1, .6), 5, 'metal', .7, 40)
U.use('base', 'peak'); q = HC + V((0, .215, -.01))
for dx, L in ((0, 1.), (.035, .75), (-.035, .62)): lock([q + V((dx * .6, -.05, .03)), q + V((dx, .09 * L, .0)), q + V((dx * 1.5, .17 * L, -.11 * L)), q + V((dx * 1.2, .24 * L, -.27 * L))], [.050, .056, .036, 0], (1, .5, .1), 'team', 9, ink=1., sway=.8)

# ------------------------------------------------------------------ cowl, cloak of long feathers, scarf
U.use('base', 'chest')
def cowl(u, v):
    a = u * 2 * pi; f = tri(u * 9); sd = abs(S(a)); r = mix(.078, .205 + .085 * sd, v ** .8); return V((S(a) * r * (1.02 + .06 * v * sd), -C(a) * r * (.80 + (.02 if C(a) > 0 else .10)) + .01, 1.625 - (.030 * v + (.125 + .13 * f) * v ** 2.0) + .02 * sd * S(v * pi)))
U.soft(sheet(cowl, 36, 4, .010, 'team', 'lining', 1.2, 50, True), lambda c: {'chest': 1 - .5 * sm(.17, .27, abs(c.x)), 'arm_L': .5 * sm(.17, .27, c.x), 'arm_R': .5 * sm(.17, .27, -c.x)})
CPW = spline([(0, .105, 1.58), (0, .200, 1.34), (0, .255, 1.02), (0, .32, .70), (0, .44, .32)], 61)
def cloak(u, v):
    a = u * 2 - 1; f = tri(u * 5 + .5) if False else tri(u * 5); L = .52 + .48 * f ** .8 * (1 - .22 * abs(a) ** 2); t = v * L * 60; i = min(int(t), 59); c = CPW[i].lerp(CPW[i + 1], t - i); t /= 60
    w = .195 + .22 * t; return c + V((a * w, .075 * (f - .5) * t ** .7 - .15 * abs(a) ** 2.2 * (1 - t) ** .7, -.045 * a * a * (1 - t)))
keep(U.chain(sheet(cloak, 20, 9, .012, 'team', 'lining', 1.6, 55), 'cape', 'cape2'), 1.4)
T(loft([kr((0, .0, z), rx, yf, yb, .0, 14) for z, rx, yf, yb in ((1.585, .070, .075, .080), (1.605, .098, .105, .100), (1.650, .092, .102, .096), (1.670, .066, .078, .078))], smooth=40), 'cloth', .9)      # the scarf round the neck
U.use('base', 'scarf')
for dx, z, k in ((.0, .0, 1.), (.045, -.03, .78)): lock([(.05 + dx, .06, 1.63 + z), (.10 + dx, .20 * k, 1.60 + z), (.12 + dx, .40 * k, 1.44 + z), (.17 + dx, .52 * k, 1.28 + z), (.17 + dx, .72 * k, 1.20 + z)], [.024, .042, .052, .046, 0], (1, .35, .25), 'cloth', 13, .16, 1., sway=1.)

# ------------------------------------------------------------------ arms: two small leaves, bound forearms
for s, sd in ((-1, '_R'), (1, '_L')):
    sh, el, hn = SH[s], EL[s], HN[s]; dn = (hn - el).normalized(); da = (el - sh).normalized()
    U.use('base', 'arm' + sd); limb(sh + V((0, 0, .02)), el, [(-.05, .042), (.08, .062), (.40, .053), (.80, .046), (1.05, .046), (1.12, .03)], 'clothD', 10, .9)
    for lx, z, dz, L, w in ((.0, .030, -1.0, .27, .076), (-.030, .070, -.06, .27, .078)): keep(leafplate(sh + V((s * lx, .0, z)), (s, .08, dz), L, w, (-s * dz * .8, -.10, 1), 'own', 'metal', .42, .15, .26, 1.1, .55), 1.3)
    limb(sh + da * .195, sh + da * .225, [(0, .044), (.1, .054), (.9, .053), (1, .043)], 'metal', 10, .5)
    U.use('base', 'fore' + sd); limb(el - dn * .02, hn, [(0, .048), (.3, .046), (.75, .037), (1.02, .033)], 'clothD', 10, .8)
    for t, r in ((.055, .055), (.105, .055), (.155, .051), (.205, .046)): limb(el + dn * (t - .02), el + dn * (t + .02), [(0, r * .90), (.12, r * 1.05), (.88, r), (1, r * .84)], 'own', 10, .7, .12)
    leaf([el + dn * .235 + V((s * .044, .01, 0)), el + dn * .10 + V((s * .064, .03, 0)), el + V((s * .075, .085, .05))], [.012, .026, 0], .5, (s, -.6, 0), 6, 'metal', .7, 40)
    U.use('base', 'hand' + sd); g = hn + GR; fist(grip_frame(g, (0, -.85, .45), el), s, 'leather', .92, .028); limb(hn + V((0, 0, .03)), g + V((0, .01, .03)), [(0, .030), (1, .030)], 'leather', 8, .5)
    # the fang: a long curved blade, its broad side to the side, back-swept at the point
    g_, dg = g, 'dagger' + sd; B = lambda y, z: g_ + V((0, y, z)); U.use('base', dg); T(tube([B(0, -.085), B(0, .0), B(0, .075)], [.015, .0175, .016], 8, 5), 'leather', .5)
    leaf([B(-.055, .115), B(-.020, .078), B(.030, .075), B(.085, .110)], [0, .022, .020, 0], .7, (1, 0, 0), 7, 'metal', .8, 40); leaf([B(0, -.075), B(.008, -.115), B(.045, -.155)], [.018, .022, 0], .7, (1, 0, 0), 5, 'metal', .7, 40)
    BL = [(0, .080), (-.018, .20), (-.020, .38), (.020, .56), (.115, .72), (.255, .83)]; W_ = [.030, .044, .050, .047, .034, 0]
    U.use('blade_good', dg); keep(leaf([B(y, z) for y, z in BL], W_, .20, (1, 0, 0), 13, 'steel', 1.2, 40), 2); leaf([B(-.028, .24), B(-.060, .285), B(-.062, .35)], [.012, .018, 0], .5, (1, 0, 0), 0, 'steel', .8)
    U.use('blade_worn', dg); keep(leaf([B(y, z) for y, z in ((0, .080), (-.018, .20), (-.022, .30), (-.012, .325), (-.020, .35), (-.012, .46), (.016, .53), (.038, .555), (.030, .58), (.085, .69), (.14, .74))], [.030, .044, .049, .034, .049, .049, .046, .030, .044, .036, .012], .20, (1, 0, 0), 0, 'steel', 1.2), 2)

# ------------------------------------------------------------------ its own element: shadow runs off the blades and the cloak
for s, sd in ((-1, '_R'), (1, '_L')):
    g_ = HN[s] + GR; B = lambda y, z: g_ + V((0, y, z)); U.use('E_Shadow_0', 'dagger' + sd)
    hook([B(-.030, .30), B(-.085, .40), B(-.075, .52), B(-.02, .62)], .024, (1, 0, 0), 7)
U.use('E_Shadow_1', 'chest')
for x, y, z, L in ((-.20, .30, .92, .34), (.05, .34, .80, .38), (.24, .30, .98, .32)): U.chain(hook([(x, y - .02, z), (x * 1.05, y + .10, z - .08), (x * 1.2, y + .24, z - .04), (x * 1.3, y + .10 + L, z + .10)], .050, (1, 0, .4), 8), 'cape', 'cape2')
U.use('E_Shadow_2', 'chest')
for x, y, z, L in ((-.12, .36, .66, .42), (.14, .36, .62, .44)): U.chain(hook([(x, y - .02, z), (x * 1.05, y + .12, z - .10), (x * 1.3, y + .28, z - .10), (x * 1.6, y + .10 + L, z + .06)], .062, (1, 0, .4), 9), 'cape', 'cape2')

# ------------------------------------------------------------------ worn
U.use('W_0', 'thigh_L'); a, b = HIP[1], KNEE[1]
for t in (.44, .52, .60): limb(a.lerp(b, t), a.lerp(b, t + .075), [(0, .080), (.5, .088), (1, .078)], 'bone', 8, .5, up=(t, -1, .2))
U.use('W_0', 'chest'); p = V((.13, .11, 1.42)); d = V((.45, .85, .30)).normalized(); T(tube([p, p + d * .27], [.0085, .0085], 5, 2), 'leather', .6)
for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .17, p + d * .22, p + d * .30], [.004, .030, .022], .12, n, 0, 'fur', .5)
U.use('W_0', 'arm_R'); c = SH[-1]; leaf([c + V((-.03, -.05, .115)), c + V((-.08, -.02, .125)), c + V((-.10, -.04, .122)), c + V((-.17, -.01, .118))], [.010, .009, .008, 0], .6, (0, -.2, 1), 0, 'ink', 0)

U.kit(crest={'at': HC + V((0, .045, .055)), 'k': (.95, 1.0, .95)}, shoulders=[{'at': SH[s] + V((s * .06, .02, .085)), 's': s, 'bone': b, 'k': .86, 'first': s < 0} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      weapon=[{'at': HN[s] + GR, 'k': (1.25, 1.1, .62), 'rot': (0, 0, pi / 2), 'bone': 'dagger' + sd} for s, sd in ((-1, '_R'), (1, '_L'))], sign={'at': (0, -.20, .75), 'k': .38, 'bone': 'tab_F', 'on': [tf]}, back={'at': (0, .15, 1.47), 'k': .90}, feet={})
A = U.old; U.finish(actions=[(n, A['act_' + n] if n != 'die' else settle(A['act_die'], 'scarf', -1.15, 24, 38), n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die')])
