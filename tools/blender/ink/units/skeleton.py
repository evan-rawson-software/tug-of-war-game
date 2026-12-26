"""Skeleton, Ink Legend: a bare bent hook of bones. A big long-jawed skull thrust forward on a thorned spine, black gaps between the ribs, one shoulder of
rusted scrap, a notched rusty blade, and on the left arm a big round shield with a bite out of it. A summon: plain, no gold, no silver. It wears no cloth (Evan, 2026-12-26: "Take off its
clothes, the shield is enough to indicate color"): the shield alone, both its faces, is in its side's colour, so it is held out where the front, the side and the back show it."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
from race_undead_ink import *
SD = ((-1, '_R'), (1, '_L'))
HIP, KNEE, ANK = {s: V((s * .105, .01, .85)) for s in (-1, 1)}, {s: V((s * .15, -.045, .475)) for s in (-1, 1)}, {s: V((s * .15, .035, .10)) for s in (-1, 1)}
SH, ELB, WR = {s: V((s * .235, -.035, 1.435)) for s in (-1, 1)}, {s: V((s * .325, .03, 1.155)) for s in (-1, 1)}, {s: V((s * .335, -.02, .90)) for s in (-1, 1)}
GR = {s: V((s * .335, -.045, .825)) for s in (-1, 1)}
SK = V((0, -.155, 1.665))
U = InkUnit('skeleton', {'hips': (0, .01, .90), 'spine': (0, .04, .98), 'chest': (0, .03, 1.14), 'heart': (0, -.07, 1.24), 'head': (0, -.07, 1.52), 'jaw': (0, -.13, 1.60), 'eyes': (0, -.27, 1.66),
    'arm_R': SH[-1], 'fore_R': ELB[-1], 'hand_R': WR[-1], 'sword': GR[-1], 'arm_L': SH[1], 'fore_L': ELB[1], 'hand_L': WR[1], 'shield': (.40, -.02, .98),
    'thigh_R': HIP[-1], 'shin_R': KNEE[-1], 'foot_R': ANK[-1], 'thigh_L': HIP[1], 'shin_L': KNEE[1], 'foot_L': ANK[1], 'tabard': (0, -.12, .95), 'rag': (0, .13, .95)})
U.palette(own=RUST, clothD=GRAVE)

# ------------------------------------------------------------------ bones
def sb(p): return 'spine' if p.z < 1.13 else 'chest' if p.z < 1.50 else 'head'
U.use('base', 'spine'); spine_([(0, .055, .90), (0, .085, 1.04), (0, .115, 1.20), (0, .10, 1.36), (0, .02, 1.49), (0, -.085, 1.575)], .042, 8, bone=sb, core=False)
co = T(tube([(0, .05, .90), (0, .075, 1.04), (0, .10, 1.20)], [.035, .03, .03], 6, 5), 'ink', 0); U.chain(co, 'hips', 'spine')
U.use('base', 'chest'); T(tube([(0, .095, 1.12), (0, .10, 1.24), (0, .085, 1.36), (0, .01, 1.50)], [.03, .03, .03, .032], 6, 5), 'ink', 0)
U.use('base', 'head'); T(tube([(0, .01, 1.48), (0, -.04, 1.55), (0, -.10, 1.60)], [.030, .032, .04], 6, 3), 'ink', 0)
U.use('base', 'chest'); ribs((0, -.015, 1.27), .172, .122, .34, 5, .0175, back=.05, drop=.30, taper=.30)
for s, sd in SD:
    leaf([(s * .015, -.135, 1.405), (s * .11, -.140, 1.420), (s * .19, -.085, 1.425), (s * .235, -.04, 1.425)], [.014, .017, .015, .018], .7, (0, -.6, 1), 0, 'bone', .8)      # collarbone
    leaf([(s * .20, .045, 1.455), (s * .135, .115, 1.37), (s * .10, .125, 1.22)], [.030, .058, 0], .2, (s * .25, 1, .2), 0, 'bone', .8)                                    # shoulder blade
U.use('base', 'heart'); T(ball(.052, (0, -.075, 1.24), (1, .75, 1.35), 6, 4, 0), 'glow', 0)
U.use('base', 'hips')
for s, sd in SD:        # the pelvis: two blades and a black bowl
    leaf([(s * .015, -.085, .835), (s * .075, -.105, .895), (s * .155, -.045, .965), (s * .125, .055, .975), (s * .02, .085, .91)], [.018, .034, .040, .034, .02], .45, (s * .5, -.3, .8), 0, 'bone', 1.)
    T(ball(.044, HIP[s] + V((-s * .008, 0, .008)), 1, 7, 5, 40), 'bone', .8)
T(loft([kr((0, .0, z), rx, y, y, 0, 8) for z, rx, y in ((.80, .03, .03), (.86, .075, .06), (.93, .10, .075), (.965, .07, .06))], smooth=0), 'ink', .4)
for s, sd in SD:
    h, k, a, sh, el, w = HIP[s], KNEE[s], ANK[s], SH[s], ELB[s], WR[s]
    U.use('base', 'thigh' + sd); keep(longbone(h, k + V((0, 0, .01)), .034, (s * .4, -1, 0)), 1.5); leaf([h + V((s * .02, 0, .0)), h + V((s * .050, .01, .008)), h + V((s * .048, .0, -.06))], [.024, .022, .004], .7, (0, -1, 0), 0, 'bone', .7)
    U.use('base', 'shin' + sd); keep(limb(k, a, [(-.06, .030), (.0, .056), (.10, .050), (.26, .034), (.6, .027), (.88, .034), (1., .036)], 'bone', 8, 1., .45, (s * .2, -1, 0), 28), 1.5)
    leaf([k + V((0, -.045, .055)), k + V((0, -.068, .01)), k + V((0, -.05, -.05))], [.018, .040, .002], .55, (0, -1, .1), 0, 'bone', .7)
    limb(k + V((s * .036, .03, -.05)), a + V((s * .032, .012, .02)), [(0, .016), (.1, .02), (.4, .012), (.9, .014), (1., .02)], 'bone', 6, .7, .2, (s, 0, 0), 25)
    U.use('base', 'foot' + sd); foot(a, s * .20, 1.02, ln=.27)
    U.use('base', 'arm' + sd); T(ball(.043, sh, 1, 8, 5, 40), 'bone', .8); keep(longbone(sh + V((s * .008, 0, -.02)), el, .0285, (s * .3, -1, 0)), 1.5); T(ball(.03, el, 1, 6, 4), 'ink', 0)
    U.use('base', 'fore' + sd); forearm(el, w, .030, (s * .5, 1, 0)); leaf([el + V((0, .0, -.05)), el + V((s * .006, .052, .0)), el + V((s * .008, .06, .055))], [.02, .021, 0], .8, (1, 0, 0), 0, 'bone', .7)
    U.use('base', 'hand' + sd); fist(grip_frame(GR[s], (0, -1, 0), el), s, 'bone', 1.0, .026)

# ------------------------------------------------------------------ skull
cr, hp = skull(U, frame(SK, (0, .06, 1), (0, -1, 0)), 1.20)
U.use('base', 'head'); q = lambda x, y, z: hp((x, y, z))
for pts, w in (([(.030, .118), (.050, .092), (.036, .072), (.060, .046)], .010),):       # the blow that killed him
    paint([cr], frame(SK, (0, .06, 1), (0, -1, 0)) @ Matrix.Diagonal((1.2, 1.2, 1.2, 1)), [(.022, .122), (.040, .126), (.062, .096), (.050, .076), (.072, .044), (.044, .072), (.040, .092)], 'ink', .004)

# ------------------------------------------------------------------ rusted scrap: one shoulder, a forearm, a shin
U.use('base', 'arm_R'); sh = SH[-1]
def scrap(r, z0, rise, a0, a1, zig, seed):
    def fn(u, v):
        a = mix(a0, a1, u); n = 8; j = abs(((u * n) % 2) - 1); L = 1 - zig * j * v; t = .12 + 1.36 * v * L; R_ = r * S(min(t, 1.62)); ridge = .020 * math.exp(-(a / .30) ** 2)
        return sh + V((.055, 0, z0)) + V((-C(a) * (R_ * 1.22 + ridge), S(a) * R_ * 1.05, C(t) * r * .86 + rise * v))
    return sheet(fn, 8, 4, .012, 'own', 'ink', 1.2, 25, ref=sh - V((-.05, 0, .1)))
lo_, up_ = scrap(.158, -.040, -.03, -1.45, 1.45, .22, 1), scrap(.150, .012, .015, -1.2, 1.2, .12, 2)
leaf([sh + V(p) for p in ((.05, 0, .150), (-.05, 0, .152), (-.115, 0, .108), (-.155, 0, .040))], [.006, .020, .022, .002], .8, (-.7, 0, 1), 0, 'metal', .6)      # a copper keel over the top
for a0, z in ((-.75, .06), (.62, .075)): paint([up_, lo_], frame(sh + V((0, 0, z)), (0, 0, 1), (-C(a0), S(a0), .5)), [(-.022, .020), (.004, .010), (.030, .026), (.012, -.006), (.016, -.030), (-.006, -.010)], 'ink', .005)
for y, z, L in ((-.045, .085, .15), (.035, .10, .19)): b = sh + V((-.045, y, z)); leaf([b - V((-.02, 0, .03)), b + V((-.05, y * .4, L * .45)), b + V((-.055, y, L))], [.030, .024, 0], .7, (0, -1, 0), 0, 'own', .9)
U.use('base', 'fore_R'); limb(ELB[-1].lerp(WR[-1], .24), ELB[-1].lerp(WR[-1], .90), [(0, .050), (.06, .062), (.55, .054), (.94, .046), (1., .036)], 'own', 8, 1., .3, (-1, -.5, 0), 25)
U.use('base', 'shin_R'); limb(KNEE[-1].lerp(ANK[-1], .16), KNEE[-1].lerp(ANK[-1], .86), [(0, .050), (.04, .070), (.35, .066), (.94, .048), (1., .038)], 'own', 8, 1.1, .45, (-.2, -1, 0), 25)
leaf([KNEE[-1] + V((0, -.065, -.055)), KNEE[-1] + V((0, -.105, .02)), KNEE[-1] + V((0, -.105, .10))], [.036, .034, 0], .5, (0, -1, .2), 0, 'own', .9)

# ------------------------------------------------------------------ what the cloth used to hide: the neck, the top of the ribs, the tail end of the spine
U.use('base', 'hips')
T(loft([[V((x, y, z)) for x, y, z in ((-w, y0, z0), (0, y0 + .030, z0), (w, y0, z0), (0, y0 - .02, z0))] for w, y0, z0 in ((.052, .070, .985), (.058, .092, .935), (.030, .100, .860), (.006, .080, .800))], smooth=0), 'bone', .9)
leaf([(0, .098, .845), (0, .092, .790), (0, .066, .745)], [.017, .013, 0], .8, (0, 1, 0), 0, 'bone', .8)      # the tailbone
for s, sd in SD: leaf([(s * .05, -.080, .845), (s * .085, -.055, .790), (s * .075, .0, .765), (s * .045, .045, .80)], [.014, .018, .018, .012], .7, (s * .3, -.4, -1), 0, 'bone', .8)      # the loops under the pelvis
U.use('base', 'chest')
for s, sd in SD: leaf([(s * .045, .075, 1.475), (s * .115, .035, 1.475), (s * .110, -.055, 1.445), (s * .030, -.115, 1.415)], [.014, .017, .016, .010], .6, (0, 0, 1), 0, 'bone', .8)      # the first rib, round the neck
leaf([(0, -.128, 1.430), (0, -.142, 1.385), (0, -.140, 1.33)], [.026, .018, .006], .6, (0, -1, 0), 0, 'bone', .8)      # the breastbone's handle
for z, y, k in ((1.470, .005, .030), (1.515, -.030, .028), (1.555, -.062, .027)):      # the front of the neck's bones
    T(loft([[V((a * k, y - .012 - .022 * (1 - abs(a)), z + b * .017)) for a, b in ((-1, -.6), (0, -1), (1, -.6), (1, .6), (0, 1), (-1, .6))], [V((a * k * .9, y + .02, z + b * .015)) for a, b in ((-1, -.6), (0, -1), (1, -.6), (1, .6), (0, 1), (-1, .6))]], smooth=0), 'bone', .6)

# ------------------------------------------------------------------ the blade: one flat rusted through, the other still bright, bitten along its edge
SM = frame(GR[-1], (0, -1, 0), (-1, 0, 0))
def W(o): o.data.transform(SM); o.data.update(); return o
U.use('base', 'sword'); W(T(tube([(0, 0, -.10), (0, 0, 0), (0, 0, .07)], [.0175, .0195, .0175], 7, 4), 'leather', .5)); W(T(ball(.030, (0, 0, -.115), (1, .7, 1.1), 6, 4, 0), 'own', .7))
leaf([(-.135, 0, .108), (-.05, 0, .080), (.06, 0, .080), (.10, 0, .100)], [0, .024, .024, .017], .8, (0, -1, 0), 0, 'own', .8, 0, SM)
def blade_(zl, wr, wl): o = loft([[V((a, 0, z)), V((0, -.011, z)), V((-b, 0, z)), V((0, .011, z))] for z, a, b in zip(zl, wr, wl)], smooth=0); return W(T(o, 'own', 1.1, back=('steel', lambda p: p.index % 4 in (0, 3))))
U.use('blade_good', 'sword')
zl = [.09, .20, .40, .43, .47, .66, .80, .825, .85, .93, 1.02]
blade_(zl, [.046, .046, .052, .026, .053, .058, .056, .033, .054, .040, 0], [.044, .040, .036, .036, .036, .034, .032, .032, .031, .022, 0])
U.use('blade_worn', 'sword')
zl = [.09, .20, .28, .31, .35, .40, .43, .47, .60, .635, .67, .76, .80, .84, .845]
blade_(zl, [.046, .046, .049, .028, .050, .052, .022, .053, .056, .018, .056, .058, .040, .012, 0], [.044, .040, .038, .038, .036, .036, .036, .036, .020, .035, .034, .034, .028, -.012, 0])

# ------------------------------------------------------------------ the broken shield
U.use('base', 'shield'); GUARD = Matrix(((.83, .53, -.17), (-.11, .46, .88), (.55, -.71, .44)))      # how the clips' guard turns the shield's bone, from (.40, -.02, .98) to (.47, -.20, 1.05)
rest = lambda v: GUARD.transposed() @ V(v)
# where it is in his guard: before and beside him, turned half to the front, so that the front, the back and both sides show one of its faces
SF = frame(V((.40, -.02, .98)) + rest(V((.40, -.47, .91)) - V((.47, -.20, 1.05))), rest((0, 0, 1)), rest((.70, -.71, .05))); RS = .40
def G(o): o.data.transform(SF); o.data.update(); return o
B0, B1 = .40, 1.36       # the sector that is gone (angle from the top, toward the front of the figure)
BRK = [(1.36, .97), (1.27, .66), (1.14, .76), (1.0, .42), (.86, .55), (.74, .34), (.60, .66), (.50, .58), (.40, .985)]
ang = [B1 + (2 * pi - (B1 - B0)) * i / 17 for i in range(18)]; OUTL = [(a, 1.) for a in ang[1:-1]] + [(a, r) for a, r in BRK[::-1]]
OUTL = [(B1, .97)] + OUTL[:16] + [(a + 2 * pi, r) for a, r in BRK[::-1]][:-1]
dish = lambda r: -.075 + .060 * (r / RS) ** 2
def shp(i, f): a, r = OUTL[i % len(OUTL)]; r *= RS * f; return V((-S(a) * r, dish(r), C(a) * r))
nO = len(OUTL); fc = G(T(loft([[shp(i, f) for i in range(nO)] for f in (.03, .45, .80, 1.)] + [[shp(i, f) + V((0, .022, 0)) for i in range(nO)] for f in (1., .5, .03)], smooth=30), 'field', 1.4)); keep(fc, 1.6)
rs = []
for a in ang:           # its iron rim, bent open at the break
    d = V((-S(a), 0, C(a))); e = 1 + .05 * (a in (ang[0], ang[-1])); p = d * RS * e + V((0, dish(RS), 0)); rs.append([p + d * .020 + V((0, .006, 0)), p + V((0, -.026, 0)), p - d * .034 + V((0, -.010, 0)), p + V((0, .030, 0))])
G(T(loft(rs, smooth=20), 'own', 1.2))
for (a0, a1, r0) in ((2.35, 2.62, .30), (4.95, 4.75, .30)):      # planks sprung apart
    G(nstroke([V((-S(a) * r * RS, dish(r * RS) - .004, C(a) * r * RS)) for a, r in ((a0, r0), (mix(a0, a1, .4), .62), (a1, .90))], [0, .012, .006], lambda p: (0, -1, 0), .3, 0, 'ink', 0))
for x, z, dx, dz, L in ((-.13, .17, -.5, .9, .13), (-.20, .05, -1, .35, .12), (-.06, .22, -.1, 1, .10)): b = V((x, dish(.2), z)); G(leaf([b - V((dx, 0, dz)) * .05, b + V((dx, 0, dz)) * L * .5, b + V((dx, -.1, dz)) * L], [.020, .018, 0], .5, (0, -1, 0), 0, 'wood', .8))
G(T(tube([(0, .02, -.16), (0, .055, 0), (0, .02, .16)], [.02, .016, .02], 5, 3), 'leather', .5))
# ------------------------------------------------------------------ worn: an arrow through the ribs, one in the shield, more cracks
U.use('W_0', 'chest')
def arrow(p, d, L=.30):
    p, d = V(p), V(d).normalized(); T(tube([p - d * .06, p + d * L], [.0095, .0095], 5, 2), 'leather', .6)
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * L * .62, p + d * L * .76, p + d * L * 1.08], [.004, .032, .024], .12, n, 0, 'fur', .5)
arrow((.07, -.13, 1.32), (.30, -1, .35)); U.use('W_0', 'shield'); arrow(SF @ V((.12, -.05, -.12)), SF.to_3x3() @ V((.2, -1, .3)))
for a0, a1, r0, r1 in ((3.6, 3.35, .30, .98), (5.4, 5.65, .32, .95)): G(nstroke([V((-S(mix(a0, a1, t) + j) * r * RS, dish(r * RS) - .005, C(mix(a0, a1, t) + j) * r * RS)) for t, r, j in ((0, r0, 0), (.3, mix(r0, r1, .35), .08), (.6, mix(r0, r1, .65), -.05), (1, r1, .03))], [0, .012, .010, .013], lambda p: (0, -1, 0), .3, 0, 'ink', 0))

# ------------------------------------------------------------------ element kits
U.kit(crest={'at': hp((0, .012, .012)), 'k': .98, 'rot': (.10, 0, 0)},
      shoulders=[{'at': SH[-1] + V((-.06, .02, .09)), 's': -1, 'k': .95, 'bone': 'arm_R', 'first': False}, {'at': SH[1] + V((.035, .02, .05)), 's': 1, 'k': .95, 'bone': 'arm_L'}],
      weapon={'M': SM @ Matrix.Diagonal((1.25, 1.2, .86, 1)), 'bone': 'sword'}, sign={'M': SF @ Matrix.Translation((.035, 0, -.070)) @ Matrix.Diagonal((.66, 1, .62, 1)), 'bone': 'shield', 'on': [fc]},
      rim={'bone': 'shield', 'points': [(SF @ V((-S(a) * RS, dish(RS), C(a) * RS)), SF.to_3x3() @ V((-S(a), 0, C(a))), .95) for a in (2.3, 3.1, 4.0, 4.9, 5.8)]},
      back={'at': (0, .13, 1.40), 'k': .82}, feet={'k': .9})
U.finish()
