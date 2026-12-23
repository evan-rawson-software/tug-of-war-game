"""Grunt, Ink Legend: a hunched wall of shoulders behind a slab of iron. His head hangs low in front of a great hump of back, his arms reach his knees; a torn cloak in his
side's colour hangs from the hump, one shoulder is under a painted, horned plate, and the cleaver is a door with an edge. Bronze: crude iron, a little copper."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_orcs_ink import *
SH, ELB, HND = {s: V((s * .56, .02, 1.57)) for s in (-1, 1)}, {s: V((s * .69, .05, 1.19)) for s in (-1, 1)}, {s: V((s * .73, -.05, .87)) for s in (-1, 1)}
HIP, KNEE, ANK = {s: V((s * .19, 0, .84)) for s in (-1, 1)}, {s: V((s * .255, -.05, .47)) for s in (-1, 1)}, {s: V((s * .275, .03, .13)) for s in (-1, 1)}
CL = V((HND[-1].x, HND[-1].y - .03, HND[-1].z - .10)); HC, HK = V((0, -.43, 1.70)), 1.42
U = InkUnit('grunt', {'hips': (0, 0, .88), 'spine': (0, 0, 1.03), 'chest': (0, .02, 1.26), 'head': (0, -.22, 1.62), 'jaw': (0, -.36, 1.64), 'hair': (0, -.26, 1.86), 'cape': (0, .36, 1.70),
    'arm_R': SH[-1], 'fore_R': ELB[-1], 'hand_R': HND[-1], 'cleaver': CL, 'arm_L': SH[1], 'fore_L': ELB[1], 'hand_L': HND[1], 'tabard': (0, -.27, .98), 'tabardB': (0, .22, .98),
    'thigh_R': HIP[-1], 'shin_R': KNEE[-1], 'foot_R': ANK[-1], 'thigh_L': HIP[1], 'shin_L': KNEE[1], 'foot_L': ANK[1]})
U.palette(**SKIN)
FY = {-1: -.30, 1: .30}

# ------------------------------------------------------------------ body: a barrel that leans forward, its back the highest thing on him
U.use('base', 'chest')
def tor(z, y, rx, yf, yb, keel=0.): return kr((0, y, z), rx, yf, yb, keel, 18, 0, 2.35)
torso = T(loft([tor(.88, 0, .24, .19, .20), tor(1.00, -.03, .275, .23, .22), tor(1.13, -.05, .295, .255, .25, .01), tor(1.27, -.04, .355, .27, .31, .015), tor(1.42, -.03, .445, .30, .37, .02), tor(1.56, .0, .485, .29, .41, .015), tor(1.68, .06, .43, .21, .38, .01), tor(1.79, .12, .31, .13, .29), tor(1.87, .17, .15, .06, .15)], smooth=46), 'skin', 1.4)
U.soft(torso, lambda c: {'hips': 1 - sm(.92, 1.04, c.z), 'spine': sm(.92, 1.04, c.z) * (1 - sm(1.12, 1.30, c.z)), 'chest': sm(1.12, 1.30, c.z)})
front = ray([torso]); back = ray([torso], (0, -1, 0))
T(loft([kr((0, -.10, 1.60), .20, .17, .12, 0, 12), kr((0, -.24, 1.66), .155, .13, .15, 0, 12), kr((0, -.33, 1.71), .12, .10, .12, 0, 12)], smooth=50), 'skinD', .8)      # the neck runs forward, not up
for s in (-1, 1):
    leaf([front((s * .015, 0, 1.44)) + V((0, .03, 0)), front((s * .17, 0, 1.45)) + V((0, .01, 0)), front((s * .33, 0, 1.52)) + V((0, .03, 0))], [.085, .125, .05], .42, (s * .18, -1, .05), 5, 'skin', .8, 40)       # the chest: two slabs
    line(front, [(s * .012, 0, 1.335), (s * .14, 0, 1.318), (s * .27, 0, 1.345), (s * .37, 0, 1.42)], [.004, .020, .016, 0], 7)
    line(front, [(s * .23, 0, 1.24), (s * .21, 0, 1.12), (s * .235, 0, 1.03)], [0, .012, 0], 5)
    for j in (0, 1): line(front, [(s * .012, 0, 1.225 - .095 * j), (s * .08, 0, 1.215 - .095 * j), (s * .14, 0, 1.23 - .095 * j)], [.002, .010, 0], 4)
paint = ray(list(F.groups['base']), (0, 1, 0), .010)
for j, (a, b, w) in enumerate((((.10, 1.60), (.36, 1.30), .030), ((.02, 1.555), (.29, 1.235), .034), ((-.05, 1.49), (.20, 1.18), .028))): line(paint, [(mix(a[0], b[0], t / 9), 0, mix(a[1], b[1], t / 9)) for t in range(10)], [.004] + [w * k for k in (.8, 1, .9, .85, .95, .85, .7, .45)] + [0], 0, 'field', 0, (.2, -1, 0), .25, False)      # three strokes of war paint in his side's colour
line(front, [(0, 0, 1.52), (0, 0, 1.33), (0, 0, 1.06)], [0, .012, 0], 5)

# ------------------------------------------------------------------ head, low and forward
HM = place(HC, HK, (.10, 0, 0)); orc_head(U, HM, tusk=1.15, chin=1.06)
U.use('base', 'head')
U.use('base', 'hair')
for i, (x, L) in enumerate(((-.035, .22), (.035, .26), (0, .32))): on(HM, leaf([(x, .085, .055), (x * 1.6, .15, .10 + .02 * i), (x * 2.2, .15 + L * .45, .075), (x * 2.4, .15 + L * .75, -.06)], [.030, .042, .034, 0], .55, (.3 * x * 20, .3, 1), 6, 'hair', .8, 40))

# ------------------------------------------------------------------ arms
GD = {-1: (-.18, -.97, -.10), 1: (.15, -.95, -.2)}
for s, sd in ((-1, '_R'), (1, '_L')):
    sh, el, hn = SH[s], ELB[s], HND[s]; d = (hn - el).normalized(); wr = hn - d * .02
    U.use('base', 'arm' + sd); T(ball(.13, sh + V((-s * .06, 0, -.02)), (1, 1, 1.1), 8, 6), 'ink', 0); arm_up(sh, el, .165, s, sh_ball=1.12)
    U.use('base', 'fore' + sd); arm_low(el, hn, .158, s)
    fp = CL if s < 0 else hn + V((0, -.03, -.10))
    U.use('base', 'hand' + sd); orc_fist(grip_frame(fp, GD[s], hn + (hn - fp) * 2), s, 1.95)
    if s < 0:
        U.use('base', 'fore' + sd); straps(el, hn, .158, .105, 4, .020, 'leather', .30, .42, .96)
        U.use('base', 'arm' + sd); straps(sh, el, .165, .150, 2, .016, 'leather', .20, .68, .80)
    else:       # a beaten iron bracer with two horns
        U.use('base', 'fore' + sd); limb(el.lerp(hn, .22), el.lerp(hn, .97), [(0, .178), (.05, .190), (.45, .165), (.94, .120), (1, .132)], 'iron', 9, 1.2, .24, (s * .85, -.35, 0), 75)
        limb(el.lerp(hn, .20), el.lerp(hn, .30), [(0, .186), (.3, .204), (.7, .200), (1, .184)], 'metal', 9, .7, .24, (s * .85, -.35, 0), 30)
        for t, r, L in ((.42, .165, .20), (.70, .135, .16)): spike(el.lerp(hn, t) + V((s * r, -r * .5, 0)), (s, -.45, .45), L, .040, 'bone', .7)

# ------------------------------------------------------------------ legs
for s, sd in ((-1, '_R'), (1, '_L')):
    hp, kn, an = HIP[s], KNEE[s], ANK[s]
    U.use('base', 'thigh' + sd); limb(hp + V((0, .01, .08)), kn - V((0, 0, .02)), [(0, .13), (.25, .165), (.6, .150), (.9, .115), (1, .09)], 'hide', 10, 1.2, .20, (S(FY[s]), -C(FY[s]), 0))
    U.use('base', 'shin' + sd); boot(kn, an, FY[s], 1.28)
    leaf([kn + V((0, -.09, .09)), kn + V((s * .015, -.135, .0)), kn + V((s * .02, -.105, -.10))], [.055, .080, 0], .35, (s * .25, -1, .1), 0, 'hide', .8)
    U.use('base', 'foot' + sd); foot(an, FY[s], 1.22, 'leather')

# ------------------------------------------------------------------ belt, loincloth, trophies
U.use('base', 'hips')
def bl(z, k): return kr((0, -.012, z), .285 * k, .235 * k, .225 * k, 0, 16, 0, 2.3)
T(loft([bl(.925, .96), bl(.935, 1.05), bl(1.005, 1.06), bl(1.015, .97)], smooth=30), 'leather', .9)
hd = []
for i in range(9):      # hide flaps over the thighs, open in front and at the back
    a = pi * (.24 + .64 * (i % 5) / 4) * (1 if i < 5 else -1) if i < 5 else -pi * (.24 + .64 * (i - 5 + .5) / 4)
    d = V((S(a), -C(a), 0)); b = V((S(a) * .285, -C(a) * .235, .95)); L = .30 + .05 * (i % 2)
    o = leaf([b, b + d * .065 - V((0, 0, L * .5)), b + d * .10 - V((0, 0, L))], [.075, .085, .0], .16, d, 0, 'hide' if i % 2 else 'leather', .9); s = 1 if a > 0 else -1
    U.soft(o, lambda c, s=s: {'hips': 1 - .7 * sm(.95, .65, c.z), 'thigh_L' if s > 0 else 'thigh_R': .7 * sm(.95, .65, c.z)})
skull(place((0, -.262, .985), 1.45), 1.); U.use('base', 'tabard')
cloth([(0, -.245, .965), (0, -.31, .78), (0, -.33, .55), (0, -.335, .33)], lambda t: .150 + .055 * t, 7, 5, .022, .26, 1.6, curl=.05, point=.18, seed=2)

# ------------------------------------------------------------------ the cloak from the hump, a mane of fur over its edge
def cw(c): t = sm(1.62, 1.36, c.z) * sm(.18, .34, c.y); return {'chest': 1 - t, 'cape': t}
U.use('base', 'cape'); ck = cloth([(0, .30, 1.82), (0, .44, 1.72), (0, .53, 1.45), (0, .52, 1.05), (0, .55, .68), (0, .62, .42)], lambda t: .30 + .22 * sm(0, .28, t) - .04 * t, 18, 9, .075, .24, 5.4, 'team', 1.7, (0, 1, 0), .06, 7, .014, -.10, .16)
U.soft(ck, cw)
U.use('base', 'chest')
for i in range(13):
    a = (i / 12 * 2 - 1); b = V((a * .50, .10 + .22 * (1 - a * a) - .16 * abs(a) ** 3, 1.74 + .14 * (1 - a * a) - .02 * abs(a))); d = V((a * .75, .55 + .3 * (1 - abs(a)), 0)).normalized(); l = .17 + .05 * (i % 2)
    leaf([b - d * .07 + V((0, 0, -.02)), b + d * l * .35 + V((0, 0, .055)), b + d * l * .85 + V((0, 0, .0)), b + d * l * 1.05 + V((0, 0, -.13))], [.055, .075, .055, 0], .45, d + V((0, 0, .9)), 5, 'fur', .9, 60)
for i in range(9):
    a = i / 8 * 2 - 1; b = V((a * .40, -.10 - .10 * (1 - a * a), 1.70 - .03 * (1 - abs(a)))); d = V((a * .5, -.8, 0)).normalized(); leaf([b - d * .06 + V((0, 0, .05)), b + d * .07 + V((0, 0, .035)), b + d * .13 - V((0, 0, .11 + .03 * (i % 2)))], [.05, .062, 0], .4, d + V((0, 0, .6)), 5, 'fur', .8, 60)

# ------------------------------------------------------------------ shoulders: left a great painted plate with three horns, right a smaller one of two lames
U.use('base', 'arm_L'); s = 1; sl = SH[1] + V((-.02, 0, .035))
slabplate(sl, 1, .285, .235, .12, .30, 1.62, 'leather', 'iron', 6, 3, 0, .014, .10, 1.1, -.035, 5); fnL = slabplate(sl, 1, .315, .265, .13, -.62, 1.12, 'field', 'metal', 7, 5, 0, .024, .12, 1.5, .02, 2)
for u, v, L, r in ((.5, .60, .36, .066), (.17, .66, .25, .052), (.83, .66, .25, .052)): p, n = out_of(fnL, u, v, sl); T(ball(r * 1.25, p, (1, 1, .8), 6, 4), 'metal', .5); spike(p - n * .02, n + V((.1, 0, .55)), L, r, 'bone', .8, (-.10, 0, .05), 6)
U.use('base', 'arm_R'); sr = SH[-1] + V((.02, 0, .03))
slabplate(sr, -1, .265, .215, .12, .40, 1.60, 'leather', 'iron', 6, 3, 0, .016, .12, 1.2, -.03, 9); fnR = slabplate(sr, -1, .285, .235, .12, -.55, 1.0, 'field', 'metal', 6, 4, 0, .020, .10, 1.4, .015, 4)
p, n = out_of(fnR, .5, .62, sr); spike(p - n * .02, n + V((0, 0, .7)), .24, .055, 'bone', .8, (.06, 0, .04), 6)

# ------------------------------------------------------------------ the cleaver: a door with an edge. Local x runs to the edge (his front), z up the blade
CM = Matrix((V((0, -1, 0)), V((1, 0, 0)), V((0, 0, 1)))).transposed().to_4x4(); CM.translation = CL
W = lambda o: on(CM, o)
U.use('base', 'cleaver'); W(T(tube([(0, 0, -.20), (0, 0, 0), (0, 0, .32)], [.036, .040, .040], 8, 4), 'leather', .7)); W(T(ball(.062, (0, 0, -.235), (1, .8, 1.1), 6, 4, 0), 'metal', .7))
for zz in (.115, .175, .235): detail(W(T(tube([(0, 0, zz - .012), (0, 0, zz + .012)], [.049, .049], 8, 2), 'hide', .4)))
SP, EDGE = [(-.075, .30), (-.085, .86), (-.070, 1.36), (-.135, 1.60)], [(.10, 1.455), (.40, 1.57), (.47, 1.32), (.475, 1.02), (.44, .70), (.36, .40), (.30, .235), (.16, .33)]
W(T(plate(SP + EDGE, .058, smooth=20), 'iron', 1.5))
NOTCH = [(.555, 1.02), (.548, .95), (.485, .925), (.538, .885)]
for g, extra in (('blade_good', []), ('blade_worn', NOTCH)):
    U.use(g, 'cleaver'); band_ = [(.34, 1.50), (.475, 1.72), (.545, 1.32)] + extra + [(.530, .80), (.50, .66), (.415, .36), (.325, .16), (.29, .28), (.345, .42), (.415, .70), (.448, 1.02), (.445, 1.32)]
    n_ = len(band_); W(T(plate(band_, .020, smooth=20), 'steel', 1.2))
    if extra: W(leaf([(.50, 0, .42), (.42, 0, .48), (.40, 0, .56), (.32, 0, .60)], [.012, .010, .008, 0], 5.0, (0, -1, 0), 0, 'ink', 0))
U.use('base', 'cleaver')
W(T(plate([(-.10, .26), (-.095, .42), (.20, .47), (.185, .385), (.10, .30)], .082, smooth=20), 'metal', .8))
for y in (-1, 1):
    W(leaf([(.045, y * .032, .52), (.085, y * .032, .80), (.040, y * .032, 1.02), (.10, y * .032, 1.36)], [.006, .017, .015, 0], .4, (0, y, 0), 0, 'glow', 0)); W(T(tube([(.30, y * .026, 1.36), (.30, y * .034, 1.36)], [.050, .050], 10, 2), 'ink', 0))
    for x, zz in ((-.035, .36), (.12, .40)): detail(W(T(ball(.020, (x, y * .042, zz), (1, .5, 1), 6, 4), 'iron', .3)))

# ------------------------------------------------------------------ worn: arrows in the hump and a rag round the arm
U.use('W_0', 'chest')
for x, z_, r in ((-.16, 1.62, -.3), (.20, 1.50, .35)):
    p = back((x, 0, z_)) + V((0, .06, 0)); d = V((r, 1, .5)).normalized(); T(tube([p - d * .05, p + d * .34], [.011, .011], 5, 2), 'wood', .6)
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .20, p + d * .26, p + d * .37], [.004, .036, .026], .12, n, 0, 'mark', .5)
U.use('W_0', 'arm_R'); straps(SH[-1], ELB[-1], .185, .172, 2, .034, 'own', .22, .50, .62)
U.use('W_0', 'arm_L'); g = ray([o for o in F.groups['base'] if o['bone'] == 'arm_L'], (-.6, .5, -.6), .006)
leaf([g(sl + V((.02 + .05 * i, -.16 + .07 * i + (.03 if i % 2 else -.02), .22 - .03 * i))) for i in range(5)], [.004, .013, .010, .009, 0], .5, (.6, -.5, .6), 0, 'ink', 0)

# ------------------------------------------------------------------ elements
U.kit(crest={'at': HM @ V((0, .01, 0)), 'k': HK * .98, 'rot': (.10, 0, 0)}, shoulders=[{'at': SH[s] + V((s * .10, .13, .22)), 's': s, 'k': 1.18, 'bone': b, 'first': True} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      weapon={'M': CM @ Matrix.Translation((-.065, 0, .30)) @ Matrix.Diagonal((1.9, 3.2, 1.10, 1)), 'bone': 'cleaver', 'blade': False}, sign={'at': (0, -.36, .70), 'k': .50, 'bone': 'tabard', 'on': [o for o in F.groups['base'] if o['bone'] == 'tabard']},
      back={'at': (0, .30, 1.62), 'k': 1.12}, feet={'k': 1.30})
lift_sign('tabard', (0, -.022, 0))
U.use('E_Earth_1', 'cleaver')       # stone grows out of the back of the cleaver, then over its head
for i, (z_, L, w) in enumerate(((.62, .13, .11), (.90, .16, .13))): W(slab((-.04, 0, z_), (-1, 0, .45), L, w, .07, (0, -1, 0), 210 + i))
U.use('E_Earth_2', 'cleaver')
for i, (x, z_, d, L, w) in enumerate(((-.03, 1.18, (-1, 0, .7), .24, .15), (.06, 1.42, (-.15, 0, 1), .24, .15), (.24, 1.46, (.25, 0, 1), .20, .13))): W(slab((x, 0, z_), d, L, w, .080, (0, -1, 0), 220 + i))
U.finish()
grips(U, 'hand_R', 'cleaver')
