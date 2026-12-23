"""Pale Priest, Ink Legend: a vulture in a bishop's cope. A stooped back that rises higher than the head, a bare skull thrust out of a black collar on a thin neck,
a pale robe falling to the ground, a sun wheel riding the hump, and a crook of vertebrae from which a caged light swings. Bronze."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
from race_bones_ink import *
SH, ELB, HND = {s: V((s * .245, .00, 1.50)) for s in (-1, 1)}, {s: V((s * .295, .015, 1.215)) for s in (-1, 1)}, {s: V((s * .31, -.01, .955)) for s in (-1, 1)}
HC = V((0, -.265, 1.790)); GR = V((-.31, -.045, .885)); TOP = GR.z + 1.36; QA = -.36; HK = V((-.31 + S(QA) * .47, -.045 - C(QA) * .47, 2.50)); HAL = V((0, .15, 1.93))
U = InkUnit('pale_priest', {'chest': (0, .03, 1.30), 'head': (0, -.10, 1.60), 'jaw': (0, -.225, 1.71), 'hat': (0, -.23, 1.93), 'halo': tuple(HAL), 'cowl': (0, .12, 1.56),
    'arm_R': SH[-1], 'fore_R': ELB[-1], 'hand_R': HND[-1], 'staff': GR, 'censer': HK, 'tip': HK - UP * .43, 'arm_L': SH[1], 'fore_L': ELB[1], 'hand_L': HND[1], 'mend': HND[1] + V((.01, -.05, -.13)),
    'panel_F': (0, -.17, 1.04), 'panel_F2': (0, -.25, .62), 'panel_B': (0, .19, 1.06), 'panel_B2': (0, .30, .60), 'beads': (.13, -.19, 1.02)})
U.palette(own=('#d9cfb6', '#8f8596', '#2c2438'), bone=('#fbf1d4', '#c0aa86', '#5a4650'))

# ------------------------------------------------------------------ the body: black, with ribs drawn on it
U.use('base', 'chest')
body = T(loft([kr((0, .0, .94), .13, .11, .12, 0, 12), kr((0, .01, 1.08), .10, .08, .10, 0, 12), kr((0, .03, 1.24), .135, .10, .12, 0, 12), kr((0, .035, 1.42), .165, .12, .14, 0, 12), kr((0, .03, 1.54), .15, .10, .16, 0, 12), kr((0, -.01, 1.62), .07, .06, .12, 0, 12)], smooth=50), 'ink', .8)
U.soft(body, lambda c: {'hips': 1 - sm(1.0, 1.10, c.z), 'spine': sm(1.0, 1.10, c.z) * (1 - sm(1.16, 1.28, c.z)), 'chest': sm(1.16, 1.28, c.z)})
ribs((0, .03, 1.47), (0, .02, 1.16), .168, .132, 5, .021, gap=.22, front=1.05, drop=.5, end=.25)
leaf([(0, -.115, 1.52), (0, -.135, 1.40), (0, -.125, 1.24), (0, -.10, 1.19)], [.020, .022, .016, 0], .5, (0, -1, 0), 0, 'bone', .6)
T(ball(.055, (0, -.045, 1.30), (1, .6, 1.5), 8, 6), 'glow', 0)
for i, (y, z, u) in enumerate(((-.080, 1.610, (0, -.8, .6)), (-.128, 1.636, (0, -.75, .65)), (-.172, 1.668, (0, -.6, .8)))):   # the neck
    U.use('base', 'head' if i else 'chest'); vertebra((0, y, z), u, .037, back=(0, .6, 1))
U.use('base', 'head'); T(tube([(0, -.03, 1.58), (0, -.10, 1.63), (0, -.22, 1.74)], [.04, .034, .03], 8, 4), 'ink', .5)

# ------------------------------------------------------------------ the head: a big bare skull under a plain band
SKM = Matrix.Translation(HC) @ Euler((-.10, 0, 0)).to_matrix().to_4x4(); SK = 1.24
skull(SKM, SK, jaw='jaw', long=1.12, open_=.4, cracks=[[(.035, .150), (.050, .112), (.040, .096), (.062, .066)]])
U.use('base', 'hat')
rs = []
for i in range(16):
    a = 2 * pi * i / 16; p = V((S(a) * .124, .010 - C(a) * (.121 if C(a) > 0 else .160), .088 + .012 * C(a))); d = V((S(a), -C(a), 0)); rs.append([p + UP * .020, p + d * .012, p - UP * .020, p - d * .012])
put(T(loft(rs, smooth=30, closed=True), 'metal', .6), SKM @ Matrix.Diagonal((SK, SK, SK, 1)))
for a, L in ((-.95, .10), (-.5, .13), (0, .19), (.5, .13), (.95, .10)):        # a crown of finger bones
    p = V((S(a) * .128, .010 - C(a) * .125, .092)); d = V((S(a), -C(a), 0)); put(leaf([p - UP * .012, p + d * .018 + UP * L * .5, p + d * .012 + V((0, .02, L))], [.017, .015, 0], .6, d, 0, 'bone' if a else 'metal', .6), SKM @ Matrix.Diagonal((SK, SK, SK, 1)))

# ------------------------------------------------------------------ the robe: pale, torn, over black shins and bone feet
for s, sd in ((-1, '_R'), (1, '_L')):
    U.use('base', 'thigh' + sd); T(tube([(s * .10, 0, .95), (s * .11, 0, .50)], [.075, .055], 8, 3), 'ink', .6)
    U.use('base', 'shin' + sd); T(tube([(s * .11, 0, .54), (s * .11, .005, .10)], [.055, .035], 8, 3), 'ink', .6); bone((s * .11, -.03, .50), (s * .11, -.02, .09), .024)
    U.use('base', 'foot' + sd); T(loft([kr((s * .11, .04, .03), .035, .03, .03, 0, 8), kr((s * .11, .0, .075), .036, .04, .04, 0, 8), kr((s * .11, .0, .11), .025, .025, .025, 0, 8)]), 'bone', .7)
    for i in (-1, 0, 1): d = V((s * .10 + i * .30, -1, 0)).normalized(); b = V((s * .11 + i * .022, -.01, .055)); leaf([b, b + d * .085 + UP * .008, b + d * .20 - UP * .035], [.018, .018, 0], .8, (0, 0, 1), 0, 'bone', .7)
U.use('base', 'hips')
def robe(u, v):
    a = u * 2 * pi; f = abs(S(a * 4.5 + .4)); r = mix(1., 1.95 + .34 * f, v ** .8); ln = .93 + .09 * f + .03 * S(3 * a); x, y = S(a) * .155 * r, -C(a) * .135 * r
    return V((x, y + .05 * v * v * (1 if C(a) < 0 else .1), max(1.09 - ln * v, .025 + .06 * (1 - f))))
o = sheet(robe, 36, 6, .010, 'own', 'ink', 1.2, 55, True)
def rw(c): t = sm(1.05, .70, c.z) * .92; s = clamp(c.x / .12, -1, 1); return {'hips': 1 - t, 'skirt_L': t * (s + 1) / 2, 'skirt_R': t * (1 - s) / 2}
U.soft(o, rw)
T(loft([kr((0, 0, z), rx, ry, ry * 1.1, 0, 14) for z, rx, ry in ((1.045, .150, .130), (1.055, .168, .146), (1.105, .160, .138), (1.115, .14, .12))], smooth=30), 'leather', .8)

# ------------------------------------------------------------------ the stole down the front, in the side's colour
def stole(u, v):
    a = u * 2 - 1; ln = 1 - .13 * (1 - abs(a)) + .0; t = v * ln; w = mix(.105, .150, t); return V((a * w, -.160 - .055 * sm(0, .35, t) - .105 * t - .030 * abs(S(a * 2.6)) * (.25 + t) + .030 * a * a, 1.125 - .84 * t))
U.use('base', 'panel_F'); st = U.chain(sheet(stole, 8, 8, .010, 'team', 'lining', 1.3, 45), 'panel_F', 'panel_F2')
for s, b in ((-1, 'stole_R'), (1, 'stole_L')):      # its two ends over the shoulders, framing the ribs
    U.use('base', b)
    def end(u, v, s=s): a = u * 2 - 1; w = mix(.036, .058, v); y = mix(-.085, -.178, sm(0, .30, v)) - .02 * v; return V((s * mix(.105, .118, sm(0, .5, v)) + a * w, y - .012 * (1 - a * a), 1.60 - (.50 + .055 * (1 - abs(a))) * v))
    sheet(end, 2, 6, .012, 'team', 'lining', 1., 40)

# ------------------------------------------------------------------ the cope: a hump, a high collar black inside, a long fall behind
U.use('base', 'chest')
def mantle(u, v):
    a = u * 2 * pi; f = abs(S(a * 3.5)); q = [(0., .100, .085, .13, 1.665), (.22, .185, .125, .195, 1.700), (.50, .295, .165, .235, 1.625), (.76, .355, .195, .255, 1.50), (1., .385, .215, .285, 1.365)]; bk = max(0, -C(a)); fr = max(0, C(a)); 
    j = 0
    while j < 3 and v > q[j + 1][0]: j += 1
    t = clamp((v - q[j][0]) / (q[j + 1][0] - q[j][0])); m = [mix(x, y, t) for x, y in zip(q[j], q[j + 1])]; r = 1 + .05 * f * v
    z = m[4] + .115 * bk * (1 - v * .55) - .10 * fr ** 3 * (1 - v) - .10 * f * v * v + .03 * v
    if fr > .6: z += (fr - .6) * .30 * v        # open over the breast
    return V((S(a) * m[1] * r, -C(a) * (m[2] if C(a) > 0 else m[3]) * r + .02, z))
def gap(u): return mix(.115, .885, u)           # leaves the breast bare
o = sheet(lambda u, v: mantle(gap(u), v), 22, 6, .012, 'team', 'lining', 1.4, 55)
def mw(c): t = .40 * sm(.20, .36, abs(c.x)) * sm(1.62, 1.42, c.z); return {'chest': 1 - t, 'arm_L' if c.x > 0 else 'arm_R': t}
U.soft(o, mw); F.wts[o.name] = mw; o['freev'] = [f * .72 for f in o['freev']]
U.use('base', 'cowl')
def collar(u, v):
    a = (u * 2 - 1) * 2.05; pk = [.80, 1.0, .78, 1.08, .80, 1.22, .80, 1.08, .78, 1.0, .80][min(10, int(round(u * 10)))]; h = v * pk; r = 1 + .42 * h
    return V((S(a) * .118 * r, .055 + C(a) * .135 * r + .03 * h, 1.655 + .08 * C(a) + (.20 + .05 * C(a)) * h))
sheet(collar, 10, 3, .012, 'team', 'ink', 1.3, 30, ref=(0, -.12, 1.8))

U.use('base', 'chest')
def fall(u, v):
    b = u * 2 - 1; am = mix(1.50, 1.18, v); a = b * am; f = abs(S(b * 7.85 + pi / 2)); rx, ry = mix(.285, .60, v ** .9), mix(.225, .50, v ** .9); ln = 1.45 - .20 * f + .05 * S(b * 9) - .10 * abs(b); r = 1 + (.06 + .30 * v) * (.5 - f)
    return V((S(a) * rx * r, C(a) * ry * r + .015 + .03 * v * v, max(1.50 - ln * v, .03 + .05 * (1 - f))))
o = U.chain(sheet(fall, 30, 8, .012, 'team', 'lining', 1.6, 60, ref=(0, -.6, .8)), 'chest', 'panel_B', 'panel_B2')

# ------------------------------------------------------------------ arms: bone in wide pale sleeves
for s, sd in ((-1, '_R'), (1, '_L')):
    sh, el, hn = SH[s], ELB[s], HND[s]
    U.use('base', 'arm' + sd); limb(sh + UP * .03, el - UP * .02, [(0, .045), (.12, .075), (.5, .070), (1, .066)], 'own', 10, 1., .15)
    U.use('base', 'fore' + sd)
    def bell(u, v, el=el, s=s):
        a = u * 2 * pi; bk = max(0, -C(a)); f = abs(S(a * 2.5)); r = mix(.066, .118 + .018 * f, v ** .9); return V((el.x + S(a) * r * .95, el.y - C(a) * r + .10 * bk * v * v, el.z + .035 - (.215 + .30 * bk ** 1.5 - .02 * f) * v))
    sheet(bell, 14, 4, .010, 'own', 'ink', 1.1, 55, True); bone(el - UP * .06, hn, .020)
    U.use(None, 'hand' + sd)
U.use('base', 'hand_R'); GM = grip_frame(GR, (0, -.56, .83), GR + UP * .3); fist(GM, -1, 'bone', 1.05, bar=.029)
U.use('base', 'hand_L'); claw_hand(frame(HND[1] + UP * .01, (0, .12, 1), (-.5, -1, 0)), 1, 1.12, curl=.35, spread=1.3)
U.use('base', 'mend'); MC = U.H['mend'] + V((0, -.05, -.05)); T(ball(.060, MC, 1, 8, 6), 'glow', .5)
for i in range(10): a = 2 * pi * i / 10; d = V((S(a), 0, C(a))); leaf([MC + d * .055, MC + d * .10, MC + d * (.23 if i % 2 else .15)], [.010, .020, 0], .5, (0, -1, 0), 0, 'glow', .5)

# ------------------------------------------------------------------ the crook: iron below, a spine above, one great rib bent over, the caged light
U.use('base', 'staff'); X0, Y0 = GR.x, GR.y; P = lambda y, z: V((X0 - S(QA) * y, Y0 + C(QA) * y, z)); QN = (C(QA), S(QA), 0)
T(loft([ring(P(0, z), r, r, 7) for z, r in ((.03, .002), (.13, .024), (.16, .032), (.19, .019), (1.62, .0195), (1.66, .030), (1.70, .020))], smooth=30), 'iron', .9)
T(tube([P(0, GR.z - .13), P(0, GR.z + .13)], [.026, .026], 7, 3), 'leather', .5)
T(loft([ring(P(0, z), r, r, 7) for z, r in ((1.60, .022), (1.62, .040), (1.665, .046), (1.69, .030))], smooth=30), 'metal', .7)
for i in range(6): z = 1.735 + .088 * i; vertebra(P(.004 * i * i * .5, z), (0, .06 * i * .4, 1), .046 + .003 * i)
keep(leaf([P(.040, 2.19), P(.115, 2.37), P(.075, 2.58), P(-.12, 2.725), P(-.355, 2.700), P(-.485, 2.575), P(-.425, 2.455)], [.036, .044, .048, .045, .038, .028, 0], .62, QN, 19, 'bone', 1.1, 50), 2)
for y, z, dy, dz in ((.105, 2.50, .15, .06), (.0, 2.68, .07, .14), (-.20, 2.745, -.04, .14)): b = P(y, z); d = P(dy, dz) - P(0, 0); leaf([b, b + d * .5 + (P(.015, 0) - P(0, 0)), b + d], [.026, .020, 0], .6, QN, 0, 'bone', .7)
U.use('base', 'censer'); K_ = lambda dz, dy=0., dx=0.: HK + V((dx, dy, dz + (.13 if dz < -.3 else 0)))
for i in range(3):
    c = K_(.02 - .066 * i); ax = V((1, 0, 0)) if i % 2 else V((0, 1, 0)); 
    T(loft([[c + (ax * C(a) * .020 + UP * S(a) * .042) * k + ax.cross(UP) * h for k, h in ((1.25, 0), (1, .009), (.7, 0), (1, -.009))] for a in [2 * pi * j / 8 for j in range(8)]], closed=True, smooth=40), 'metal', .4)
def lid(rs, pal, w=.8): return T(loft([[K_(z) + V((C(2 * pi * i / 6) * r * (1.0 if k else 1), S(2 * pi * i / 6) * r, 0)) for i in range(6)] for z, r, k in rs], smooth=20), pal, w)
keep(lid([(-.305, .004, 0), (-.345, .032, 0), (-.375, .036, 0), (-.40, .060, 0), (-.455, .128, 0), (-.480, .134, 0), (-.480, .09, 0)], 'metal', .9), 1.6)
keep(lid([(-.590, .09, 0), (-.590, .128, 0), (-.615, .124, 0), (-.68, .062, 0), (-.70, .034, 0), (-.80, .002, 0)], 'metal', .9), 1.6)
T(ball(.092, K_(-.535), (1, 1, 1.0), 8, 6), 'glow', 0)
for i in range(6): a = 2 * pi * i / 6; d = V((C(a), S(a), 0)); leaf([K_(-.470) + d * .112, K_(-.535) + d * .138, K_(-.600) + d * .112], [.012, .015, .012], .7, d, 0, 'metal', .5)
for i in range(6): a = 2 * pi * i / 6; d = V((C(a), S(a), 0)); leaf([K_(-.462) + d * .120, K_(-.478) + d * .165, K_(-.440) + d * .195], [.018, .013, 0], .6, d.cross(UP), 0, 'metal', .5)

# ------------------------------------------------------------------ the sun wheel, broken, riding the hump
U.use('base', 'halo'); HN = V((0, -.80, .60)); HM = frame(HAL, V((0, .60, .80)), HN); RH = .262
A0, A1, nh = -2.45, 2.75, 22; rr = []
for i in range(nh + 1):
    a = mix(A0, A1, i / nh); d = V((S(a), 0, C(a))); w = .024 * (1 - .75 * (i in (0, nh))); rr.append([d * (RH + w), d * RH + V((0, -w * .8, 0)), d * (RH - w), d * RH + V((0, w * .8, 0))])
put(keep(T(loft(rr, smooth=30), 'metal', .9), 1.6), HM)
rr = [[d * (RH - .040) + V((0, 0, 0)), d * (RH - .049) + V((0, -.010, 0)), d * (RH - .058), d * (RH - .049) + V((0, .010, 0))] for d in [V((S(a), 0, C(a))) for a in [mix(A0 + .15, A1 - .1, i / 18) for i in range(19)]]]
put(T(loft(rr, smooth=60), 'glow', .3), HM)
for i in range(9):
    a = mix(A0 + .22, A1 - .25, i / 8); d = V((S(a), 0, C(a))); L = .165 if i % 2 == 0 else .10
    put(leaf([d * (RH + .008), d * (RH + .03), d * (RH + L)], [.024, .034 if i % 2 == 0 else .026, 0], .5, (0, -1, 0), 0, 'metal' if i % 2 else 'bone', .8), HM)

# ------------------------------------------------------------------ at the belt: a string of knuckles and a small skull
U.use('base', 'beads'); B0 = U.H['beads']
for i in range(4): detail(T(ball(.021, B0 + V((.006 * i, -.022 - .008 * i, -.02 - .048 * i)), (1, 1, 1.25), 6, 4), 'bone', .4))
n0 = len(F.new); skull(Matrix.Translation(B0 + V((.03, -.075, -.275))) @ Euler((0, 0, .25)).to_matrix().to_4x4(), .36, lite=True, teeth=3, eye='ink'); detail(since(n0))
U.use('base', 'hips'); T(move(plate([(-.040, 0), (-.018, .036), (.018, .036), (.040, 0), (0, -.050)], .02, crown=.014, smooth=20), (0, -.158, 1.085)), 'metal', .7)

# ------------------------------------------------------------------ worn: arrows in the hump, a cracked skull, a rag round the crook
U.use('W_0', 'chest')
for p, d in ((V((.13, .22, 1.62)), V((.35, .75, .55))), (V((-.20, .20, 1.50)), V((-.55, .8, .22)))):
    d = d.normalized(); T(tube([p - d * .06, p + d * .30], [.0095, .0095], 5, 2), 'leather', .6)
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .18, p + d * .23, p + d * .33], [.004, .032, .024], .12, n, 0, 'fur', .5)
U.use('W_0', 'head'); W = lambda *P: [HC + V(p) for p in P]
leaf(W((-.030, -.120, .150), (-.050, -.133, .105), (-.030, -.136, .080), (-.062, -.120, .045)), [0, .010, .009, 0], .5, (0, -1, .2), 0, 'ink', 0)
U.use('W_0', 'staff')
for i, (z, L) in enumerate(((1.50, .30), (1.44, .20))): leaf([P(.01, z), P(.06, z - .05), P(.085, z - L * .6), P(.05, z - L)], [.030, .034, .026, 0], .25, (1, .2, 0), 7, 'cloth', .7)
T(tube([P(0, 1.42), P(0, 1.54)], [.031, .031], 7, 2), 'cloth', .6)

# ------------------------------------------------------------------ the elements; its own: the caged light throws rays
U.kit(crest={'at': HC + V((0, .035, .035)), 'k': (.95, 1.0, .95), 'bone': 'hat'}, shoulders=[{'at': SH[s] + V((s * .085, .045, .115)), 's': s, 'bone': b, 'first': s < 0} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      weapon={'at': (X0, Y0, 1.02), 'k': (1.5, 1.5, .78), 'rot': (0, 0, pi / 2), 'bone': 'staff', 'blade': False}, sign={'at': (0, 0, .70), 'k': (.56, .5, .56), 'bone': 'panel_F', 'on': [st]}, back={'at': (0, .24, 1.62), 'k': .92}, feet={'k': 1.05})
CC = K_(-.535)
for lv, n, L, w in ((0, 6, .15, .024), (1, 6, .26, .030)):
    U.use('E_Light_%d' % lv, 'censer')
    for i in range(n): a = 2 * pi * (i + .5 * lv) / n; d = V((.0, S(a), C(a))); wedge(CC + d * (.155 if abs(d.z) < .6 else .20), d, L, w, (1, 0, 0), 'glow' if lv else 'el', .6)
tame = dict(panel_B_r0=soft_clamp(-.45, .30), panel_B2_r0=soft_clamp(-.45, .30), panel_F_r0=soft_clamp(-.95, .10), panel_F2_r0=soft_clamp(-.6, .25))     # the long cope swings less than the old panels did
U.finish(actions=clips(U, attack=lambda f: retime(f, **tame), ability=lambda f: retime(f, **tame), die=lambda f: lifted(retime(f, hips_l2=lambda t, v: v + .30 * sm(20, 29, t), **tame), staff=(18, .05), censer=(18, .16))))
