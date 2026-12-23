"""Flung Goblin, Ink Legend: a grin with ears, thrown over a wall. All head: goggles, a hook of a nose, ears like oars; under it a rack of ribs in a torn team smock,
hands and feet too big for its sticks of limbs, a scarf still flying from the ride, a lit bomb at the belt and a kitchen knife ground down to a blade."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_orcbeasts_ink import *
U = InkUnit('flung_goblin', {'hips': (0, 0, .43), 'thigh_R': (-.085, 0, .41), 'thigh_L': (.085, 0, .41), 'shin_R': (-.115, -.01, .235), 'shin_L': (.115, -.01, .235), 'foot_R': (-.12, .015, .07), 'foot_L': (.12, .015, .07),
    'arm_R': (-.165, 0, .715), 'arm_L': (.165, 0, .715), 'fore_R': (-.215, .01, .535), 'fore_L': (.215, .01, .535), 'hand_R': (-.235, -.015, .365), 'hand_L': (.235, -.015, .365), 'dagger': (-.235, -.03, .315),
    'ear_R': (-.13, .0, .925), 'ear_L': (.13, .0, .925), 'jaw': (0, -.05, .85), 'scarf': (.03, .11, .775)}, tier=2)
U.element = 'Fire'
U.palette(skin=GOB, ownD=('#5a4b50', '#3a2f38', '#191420')); H = U.H
# ------------------------------------------------------------------ body: ribs in a torn smock
U.use('base', 'chest'); r = lambda z, rx, yf, yb, k=0.: kr((0, 0, z), rx, yf, yb, k, 12, 0, 2.2)
bd = lambda c: {'hips': 1 - sm(.44, .52, c.z), 'spine': sm(.44, .52, c.z) * (1 - sm(.55, .66, c.z)), 'chest': sm(.55, .66, c.z)}
o = T(loft([r(.40, .080, .070, .075), r(.46, .098, .100, .080, .006), r(.53, .092, .094, .075, .006), r(.62, .118, .092, .092, .012), r(.70, .128, .086, .100, .012), r(.75, .080, .062, .075), r(.80, .050, .045, .050)], smooth=44), 'skin', 1.1); U.soft(o, bd)
nw = 9
def smock(u, v):
    a = u * 2 * pi; f = abs(((u * nw) % 1) * 2 - 1); z = mix(.762, .335 + .075 * f + .05 * S(a + .6), v); k = mix(1.06, 1.34, v ** 1.3); w = V((.03, .045, 0)) * v * v
    rx = mix(.085, .135, sm(0, .22, v)) if v < .22 else mix(.135, .108, sm(.2, .6, v)); return V((S(a) * rx * k, -C(a) * rx * (.76 if C(a) < 0 or v < .22 else mix(.76, 1.02, sm(.22, .5, v))) * k, z)) + w
o = keep(sheet(smock, 18, 6, .010, 'team', 'lining', 1.3, 40, True), 2); U.soft(o, lambda c: (lambda b, t: {**{q: x * (1 - t) for q, x in b.items()}, 'thigh_L': t * clamp(.5 + c.x / .14), 'thigh_R': t * clamp(.5 - c.x / .14)})(bd(c), sm(.44, .34, c.z) * .7))
U.use('base', 'hips'); hoop((0, -.004, .468), (.136, 0, 0), (0, .124, 0), .022, .010, 14, 'leather', .8); T(ball(.026, (0, -.136, .468), (1.1, .5, 1), 6, 4, 0), 'metal', .6)
U.use('base', 'chest'); fs = on_parts([o]); leaf([(x, fs(x, z) - .004, z) for x, z in ((-.105, .735), (-.055, .67), (.0, .605), (.055, .54), (.10, .478))], [.016, .019, .019, .018, .016], .5, (0, -1, .2), 0, 'leather', .7); leaf([(-.10, .100, .74), (0, .138, .62), (.115, .120, .475)], [.016, .019, .016], .4, (0, 1, .2), 0, 'leather', .7)
# the bomb at the belt
U.use('base', 'hips'); bc = V((.150, .035, .410)); T(ball(.066, bc, 1, 9, 6, 40), 'iron', .9); T(tube([bc + V((.0, -.01, .058)), bc + V((.004, -.016, .084))], [.022, .020], 6, 2), 'metal', .6); T(tube([bc + V((.004, -.016, .080)), bc + V((.02, -.03, .112)), bc + V((.05, -.03, .122))], [.007, .007, .006], 4, 4), 'leather', .4); leaf([bc + V((.045, -.03, .118)), bc + V((.062, -.03, .135)), bc + V((.075, -.02, .175))], [.010, .020, 0], .9, (.4, -1, 0), 0, 'glow', .4)
# ------------------------------------------------------------------ limbs
for s, sd in SIDES:
    a, k, f = H['thigh' + sd], H['shin' + sd], H['foot' + sd]
    U.use('base', 'thigh' + sd); spar([(a + V((0, 0, .03)), .05, .055, .06), (a.lerp(k, .35), .055, .062, .055), (a.lerp(k, .85), .040, .046, .040), (k - V((0, 0, .015)), .034, .040, .036)], 'ownD', (0, -1, 0), WEDGE, 1.)
    U.use('base', 'shin' + sd); spar([(k + V((0, 0, .02)), .030, .036, .034), (k - V((0, 0, .035)), .036, .036, .044), (f + V((0, 0, .02)), .024, .028, .028)], 'skin', (0, -1, 0), WEDGE, .9)
    lash(k.lerp(f, .42), k.lerp(f, 1.0), .031, 3, 'mark', .5, .016)
    U.use('base', 'foot' + sd); D = V((s * .22, -1, 0)).normalized(); X = V((D.y, -D.x, 0)) * -1; b = V((f.x, f.y, 0)); rs = []
    for d, q, hh in ((-.055, .022, .035), (-.03, .036, .078), (.04, .042, .070), (.11, .058, .042), (.135, .052, .028)): c = b + D * d; rs.append([c - X * q, c - X * q * .85 + V((0, 0, hh * .6)), c + V((0, 0, hh)), c + X * q * .85 + V((0, 0, hh * .6)), c + X * q, c])
    T(loft(rs, smooth=35), 'skin', 1.)
    for i in (-1, 0, 1): p = b + D * .115 + X * i * .036 + V((0, 0, .020)); T(tube([p, p + (D + X * i * .3) * .040 + V((0, 0, .010)), p + (D + X * i * .35) * .088 - V((0, 0, .014))], [.021, .019, 0], 5, 4, smooth=35), 'skin', .7)
    sh, el, hn = H['arm' + sd], H['fore' + sd], H['hand' + sd]
    U.use('base', 'arm' + sd); spar([(sh + V((-s * .03, 0, .03)), .022, .026, .026), (sh, .042, .044, .044), (sh.lerp(el, .5), .031, .034, .034), (el, .026, .028, .030)], 'skin', (0, -1, 0), WEDGE, .9)
    U.use('base', 'fore' + sd); spar([(el + V((0, 0, .015)), .022, .024, .026), (el.lerp(hn, .25), .036, .036, .040), (hn + V((0, 0, .03)), .023, .024, .025)], 'skin', (0, -1, 0), WEDGE, .9); hoop(el.lerp(hn, .60), (.034, 0, 0), (0, .034, 0), .030, .008, 8, 'leather', .7); hoop(el.lerp(hn, .60), (.040, 0, 0), (0, .040, 0), .009, .006, 8, 'metal', .4)
    U.use('base', 'hand' + sd)
    if s < 0: fist(grip_frame(H['dagger'] + V((0, 0, 0)), (0, -1, 0), el), s, 'skin', .98, .020, 3)
    else:
        T(loft([[hn + V((x, y, z)) for x, y in ((-.016, -.026), (.016, -.026), (.020, .0), (.016, .026), (-.016, .026), (-.020, 0))] for z in (.035, -.005, -.045)], smooth=35), 'skin', .8)
        for i, y in enumerate((-.026, 0, .026)): q = hn + V((0, y, -.040)); T(tube([q, q + V((.004, y * .5, -.045)), q + V((-.030, y * .7, -.085))], [.014, .013, .003], 5, 4, smooth=40), 'skin', .5)
        T(tube([hn + V((-.006, -.026, .0)), hn + V((-.02, -.055, -.022)), hn + V((-.03, -.058, -.055))], [.013, .012, .003], 5, 4, smooth=40), 'skin', .5)
# one dented pauldron, too big: a pot lid with a spike
U.use('base', 'arm_L'); fn = pauldron(H['arm_L'] + V((.02, 0, -.025)), 1, .135, .095, -.02, .075, 'field', tz=-.02, nu=6, nv=3); p = fn(.5, .45); T(tube([p, p + V((.03, 0, .06)), p + V((.03, 0, .125))], [.022, .016, 0], 5, 3, smooth=25), 'iron', .7)
# ------------------------------------------------------------------ head
HM = Matrix.Translation((0, -.015, .925)); goblin_head(HM, 'head', 'jaw', ('ear_R', 'ear_L'), 'skin', k=1.06)
# ------------------------------------------------------------------ scarf
U.use('base', 'chest'); T(loft([kr((0, -.004, .742), .088, .080, .085, .01, 12), kr((0, -.004, .752), .108, .102, .100, .016, 12), kr((0, -.004, .790), .100, .094, .096, .014, 12), kr((0, -.004, .806), .070, .066, .070, 0, 12)], smooth=28), 'team', 1.); U.use('base', 'scarf')
for x, L, dz in ((.035, .46, .035), (-.035, .34, -.055)):
    P = spline([V((x, .075, .782)), V((x * 1.6, .075 + L * .32, .80 + dz)), V((x * 1.2, .075 + L * .68, .735 + dz)), V((x * 2.2, .075 + L, .775 + dz * 1.4))], 31)
    def sc(u, v, P=P, x=x): t = v * (1 - .24 * (1 - abs(u * 2 - 1.)) - .10 * u); i = min(29, int(t * 30)); c = P[i].lerp(P[i + 1], t * 30 - i); w = .034 + .042 * S(min(1., t * 1.5) * pi / 2) * (1 - .5 * sm(.62, 1., t)); return c + V(((u - .5) * 2 * w * .8, 0, (u - .5) * 2 * w * (.75 if x > 0 else -.75) + .016 * S(v * 7)))
    keep(sheet(sc, 4, 7, .008, 'team', 'team', 1.2, 45, ref=(x, .3, 0)), 2)
# ------------------------------------------------------------------ the knife: a cleaver ground down, held forward (-Y)
U.use('base', 'dagger'); g = H['dagger']; KM = frame(g, (0, -1, 0), (-1, 0, 0)); T(tube([g + V((0, .062, 0)), g, g + V((0, -.052, 0))], [.013, .016, .015], 6, 3), 'leather', .6); T(ball(.018, g + V((0, .070, 0)), 1, 6, 4, 0), 'metal', .5)
leaf([(0, 0, .046), (0, 0, .058), (0, 0, .070)], [.032, .034, .026], .9, (0, -1, 0), 0, 'metal', .7, 0, KM)
def knife(sx, notch):
    zl = [.065, .10, .16] + ([.185, .20, .215] if notch else []) + [.25, .32, .385]; wr = [.022, .030, .034] + ([.036, .016, .036] if notch else []) + [.036, .034, 0]; wl = [.020, .022, .020] + ([.019] * 3 if notch else []) + [.017, .008, -.004]
    o = T(loft([[V((a, 0, z)), V((0, -.008 * (z < .38), z)), V((-b, 0, z)), V((0, .008 * (z < .38), z))] for z, a, b in zip(zl, wr, wl)], smooth=0), 'steel', 1.); o.data.transform(KM); o.data.update(); return o
U.use('blade_good'); knife(1, False); U.use('blade_worn'); knife(1, True)
# ------------------------------------------------------------------ worn
U.use('W_0', 'head'); o = leaf([(-.10, -.085, 1.025), (-.02, -.108, 1.035), (.08, -.095, 1.015)], [.018, .022, .016], .2, (0, -1, .5), 0, 'mark', .6); U.use('W_0', 'shin_L'); hoop(H['shin_L'] + V((0, 0, .005)), (.036, 0, 0), (0, .040, 0), .026, .010, 8, 'mark', .6)
# ------------------------------------------------------------------ kits
U.kit(crest={'at': HM @ V((0, .02, .035)), 'k': .92}, shoulders=[{'at': H['arm_R'] + V((-.01, 0, .035)), 's': -1, 'k': .55, 'bone': 'arm_R'}, {'at': H['arm_L'] + V((.07, 0, .06)), 's': 1, 'k': .6, 'bone': 'arm_L', 'first': False}],
      weapon={'M': KM @ Matrix.Diagonal((.75, .75, .34, 1)), 'bone': 'dagger'}, back={'at': (0, .09, .66), 'k': .52}, feet={'k': .62})
keep_kits(); U.finish(light=2200)
