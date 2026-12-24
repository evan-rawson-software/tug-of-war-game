"""Shade Imp, Ink Legend: a grin under a hood. A thief no taller than a belt: a team-coloured cowl with ears like sails through it, needle teeth, a crooked knife.
Shadow, Bronze, melee. Knife in his right hand (it rakes with the claw), a hex that swells between his hands (bone hex). All old bones are kept, wings and scarf too."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_demons_ink import *
U = InkUnit('shade_imp')
U.palette(skin=('#8f78a6', '#574370', '#21162f'), skinD=('#4d4163', '#2b2340', '#110c1c'), own=('#5b4468', '#382845', '#170f20'), hide=('#54396a', '#331f46', '#160c20'))
H = U.H; g = U.old; HC, LS = V(g['HC']) + V((0, -.01, .0)), g['LS']; KH = 1.46

# ------------------------------------------------------------------ legs, body, tail
for s, sd in ((-1, '_R'), (1, '_L')):
    kn, hk, an = [V(q) for q in g['digi_joints']((s * .1, .02, g['HIP']), LS)]; U.use('base'); th, sh, _ = leg(U, sd, H['thigh' + sd], kn, hk, an, .56, toe=.17, splay=.16)
    U.use(None, 'thigh' + sd); crack([th], [(s * .17, -.06, .43), (s * .18, -.08, .39), (s * .17, -.06, .36), (s * .17, -.09, .32)], .009)
    U.use(None, 'shin' + sd); d = (hk - kn).normalized()       # rags wound round the shin
    for t in (.34, .52): p = kn.lerp(hk, t); limb(p, p + d * .028, [(0, .040 - .012 * t), (.5, .047 - .012 * t), (1, .040 - .012 * t)], 'cloth', 8, .5, .2, smooth=20)
U.use('base', 'chest')
body = sweep([(0, .045, .40), (0, .035, .46), (0, .015, .53), (0, .0, .62), (0, -.005, .71), (0, -.03, .79), (0, -.06, .84)], [(.07, .06, .07), (.098, .082, .088), (.086, .076, .075), (.118, .098, .105), (.140, .098, .130), (.09, .075, .10), (.05, .05, .06)], 'skin', (0, -1, 0), .15, 12, 1.1, 50, p=2.2)
U.soft(body, lambda c: {'hips': 1 - sm(.46, .54, c.z), 'spine': sm(.46, .54, c.z) * (1 - sm(.58, .68, c.z)), 'chest': sm(.58, .68, c.z)})
for z in (.555, .60): crack([body], [(-.075, -.3, z + .015), (-.03, -.3, z - .004), (.03, -.3, z - .004), (.075, -.3, z + .015)], .007, 'ink')
U.use('base', 'hips'); T(loft([kr((0, .035, z), rx, yf, yb, .01, 14) for z, rx, yf, yb in ((.448, .098, .086, .090), (.455, .108, .096, .100), (.485, .104, .092, .097), (.492, .092, .08, .085))], smooth=30), 'leather', .8)
T(move(plate([(-.036, 0), (-.018, .030), (.018, .030), (.036, 0), (0, -.044)], .016, crown=.012, smooth=20), (0, -.072, .47)), 'metal', .7)
T(loft([kr((.105, -.01, z), a, b, b, .004, 8) for z, a, b in ((.385, .024, .024), (.40, .036, .032), (.44, .034, .03), (.462, .018, .018))], smooth=30), 'leather', .7); leaf([(.105, -.055, .455), (.105, -.054, .43), (.105, -.048, .405)], [.030, .026, 0], .3, (0, -1, 0), 0, 'own', .5, 0)
for i, (x, z) in enumerate(((-.105, .44), (-.125, .435))): T(loft([[V((x, -.02, .44))] * 4, ring((x, -.02, z - .045), .010, .010, 4), [V((x - .004, -.022, z - .10))] * 4], smooth=0), 'metal' if i else 'bone', .5)      # lockpicks and a stolen tooth
U.use('base', 'rag_F'); fr = rag(0, [(0, -.075, .455), (0, -.100, .37), (0, -.105, .27), (0, -.095, .15)], .062, .090, 0, folds=2, amp=.014, nu=8, nv=5, zig=.18, pt=.10, curve=.015)
U.use('base', 'rag_B'); rag(0, [(0, .130, .46), (0, .175, .37), (0, .20, .27), (0, .21, .17)], .070, .110, 0, folds=2, amp=.014, nu=8, nv=5, zig=.24, pt=.05, out=(0, 1, 0))
tail(U, [(0, .10, .455), (0, .20, .37), (0, .34, .30), (.03, .50, .30), (.10, .66, .38)], .036, ('tail', 'tail2', 'tail3'), spines=3,
     tip=lambda p, d: [leaf([p - d * .03, p + d * .02, p + d * .05, p + d * .17], [.010, .020, .055, 0], .35, n, 0, sl, .8, 0) for n, sl in (((0, 0, 1), 'el'), ((1, 0, 0), 'dark'))])

# ------------------------------------------------------------------ the cowl: hood on the head, a shawl on the shoulders, two long ends behind
M = at(HC, (KH, KH * .98, KH * .96)); head(U, M, ears=1.55, snout=.92, brow=1.15, grin=1.1, eyes=1.35, teeth=11)
HCN, HR_ = spline([V((0, -.075, .018)), V((0, .01, .020)), V((0, .11, .022)), V((0, .22, .030)), V((0, .34, -.015)), V((0, .42, -.12))], 31), spline([.126, .148, .142, .092, .040, 0], 31)
def hood(u, v):
    a = mix(-2.35, 2.35, u); i = min(int(v * 30), 29); t = v * 30 - i; c = HCN[i].lerp(HCN[i + 1], t); r = mix(HR_[i], HR_[i + 1], t); f = 1 + .035 * math.cos(a * 6) * v; e = (1 - v) ** 3
    return c + V((S(a) * r * f * (1 + .05 * e), -.055 * C(a) * e + .02 * abs(S(a)) * e, C(a) * r * f * (1.16 if C(a) > 0 else 1.0) + .015 * e * (C(a) > .8)))
U.use('base', 'head')
with At(M):
    hd = keep(sheet(hood, 18, 9, .010, 'field', 'ink', 1.5, 45, ref=(0, .1, 0)), 1.4)
    rs = []
    for i in range(19):
        p = hood(i / 18, 0); q = hood(i / 18, .10); d = (p - q).normalized(); o = (p - V((0, p.y, .02))).normalized(); rs.append([p + d * .012, p + o * .013 - d * .004, p - d * .022 + o * .004, p - o * .010])
    T(loft(rs, smooth=30), 'metal', .7)
    for s in (-1, 1):
        q = lambda x, y, z: V((s * x, y, z)); horn([q(.052, -.03, .135), q(.105, -.06, .19), q(.115, -.13, .235), q(.085, -.20, .235)], .034, 'bone', 4, till=.85, up=(0, -1, .5), ink=1., n=6)
    HN = near([hd]); seam = [HN(hood(.5, t))[0] + V((0, 0, .003)) for t in (.10, .25, .40, .55, .70, .85)]; leaf(seam, [.004] * 6, .6, UP, 0, 'ink', 0, 0)       # its seam, sewn with big stitches
    for i in range(1, 5): p = seam[i].lerp(seam[i - 1], .4); detail(leaf([p + V((-.020, 0, -.002)), p + V((0, 0, .004)), p + V((.020, .006, -.002))], [.002, .0042, .002], .8, UP, 0, 'mark', 0, 0))
    leaf([HN(V((.30, y, z)))[0] + V((.003, 0, 0)) for y, z in ((.10, .02), (.13, -.02), (.12, -.05), (.16, -.09))], [0, .010, .008, 0], .4, XX, 0, 'ink', 0)
U.use('base', 'chest'); mn = mantle((0, -.02, .825), .065, .265, .615, 9, .05, lift=.055, squash=.58, yb=.16, po=.60, nu=27, nv=3)
U.soft(mn, lambda c: (lambda w: {'chest': 1 - w, ('arm_L' if c.x > 0 else 'arm_R'): w})(.65 * sm(.12, .20, abs(c.x)))); mn['mantle'] = 1
T(ball(.026, (0, -.165, .765), (1, .5, 1.1), 6, 4, 0), 'metal', .7)
U.use('base', 'scarf')
for s, L, w in ((-1, .46, .055), (1, .36, .050)): rag(0, [(s * .035, .115, .80), (s * .06, .20, .72), (s * .095, .27, .58), (s * .14, .33, .80 - L)], .035, w, 0, folds=1, amp=.012, nu=4, nv=6, zig=.1, pt=.25, out=(0, 1, .3))
# ------------------------------------------------------------------ arms: too long for him, the claws too big
for s, sd in ((-1, '_R'), (1, '_L')):
    sh_, el, hn = H['arm' + sd], H['fore' + sd], H['hand' + sd]; U.use('base'); a, f = arm(U, sd, sh_, el, hn, .60)
    U.use('base', 'fore' + sd); d = (hn - el).normalized()
    for t in (.40, .58, .76): p = el.lerp(hn, t); limb(p, p + d * .024, [(0, .036), (.5, .042), (1, .035)], 'cloth', 8, .5, .2, smooth=20)
    U.use('base', 'wing' + sd)
    bat_wing(U, s, [H['wing' + sd], H['wmid' + sd], H['wtip' + sd]], [(s * .64, .31, 1.00), (s * .66, .30, .72), (s * .47, .28, .52)], (s * .05, .13, .56), 'hide', 'skinD', 'bone', r=.021, sag=.26, nv=4, belly=.02)
KM = frame(H['hand_R'] + V((0, -.012, -.042)), (0, -.55, -1), (-.9, -.35, .2))
U.use('base', 'hand_R'); grip(grip_frame(KM.translation, (0, -.55, -1), H['fore_R'] + V((0, .1, 0))), -1, .82, bar=.030)
with At(KM):
    T(tube([(0, 0, -.075), (0, 0, 0), (0, 0, .050)], [.015, .017, .015], 7, 4), 'leather', .5); T(ball(.022, (0, 0, -.088), 1, 6, 4, 0), 'metal', .6)
    for s in (-1, 1): leaf([(0, 0, .055), (s * .038, 0, .058), (s * .060, 0, .080 if s > 0 else .040)], [.013, .012, 0], .8, (0, -1, 0), 0, 'metal', .7, 0)
    U.use('blade_good'); leaf([(0, 0, .06), (.012, 0, .13), (-.004, 0, .21), (.014, 0, .29), (.040, 0, .40)], [.020, .028, .025, .021, 0], .30, (0, -1, 0), 0, 'steel', 1., 0)
    U.use('blade_worn'); leaf([(0, 0, .06), (.012, 0, .13), (-.002, 0, .19), (.004, 0, .23), (.014, 0, .29), (.034, 0, .345)], [.020, .028, .017, .024, .021, .004], .30, (0, -1, 0), 0, 'steel', 1., 0)
U.use('base', 'hand_L'); claws(frame(H['hand_L'] + V((0, 0, -.004)), (0, -.25, -1), (.6, -.75, .1)), 1, .92, L=1.15, curl=.45, spread=1.3)

# ------------------------------------------------------------------ the hex: a wheel of hooks round an eye
hx = H['hex']; U.use('base', 'hex'); rs = [ring(hx + V((S(a) * .135, 0, C(a) * .135)), .012, .012, 4, 2, V((S(a), 0, C(a))), YY) for a in [2 * pi * i / 18 for i in range(18)]]; T(loft(rs, closed=True, smooth=40), 'el', 0)
for i in range(5): a = 2 * pi * i / 5; r = lambda b, k: hx + V((S(a + b), 0, C(a + b))) * k; leaf([r(0, .13), r(.18, .19), r(.55, .225), r(.95, .19)], [.018, .026, .020, 0], .5, (0, -1, 0), 0, 'el', 0, 40)
leaf([hx + V((-.085, -.005, 0)), hx + V((0, -.005, 0)), hx + V((.085, -.005, 0))], [0, .046, 0], .4, (0, -1, 0), 7, 'glow', 0, 40); leaf([hx + V((0, -.03, -.042)), hx + V((0, -.032, 0)), hx + V((0, -.03, .042))], [0, .012, 0], .5, (0, -1, 0), 0, 'ink', 0)
embers(U, (0, 0, .5), 8, .28, .8)

# ------------------------------------------------------------------ worn
U.use('W_0', 'head')
with At(M):
    p = V((.05, .06, .165)); d = V((.35, .35, 1)).normalized(); T(tube([p - d * .02, p + d * .17], [.006, .006], 5, 2), 'leather', .5)
    for a in (0, 1): leaf([p + d * .09, p + d * .12, p + d * .18], [.003, .020, .015], .12, Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(), 0, 'fur', .5)
U.use('W_0', 'arm_L'); sh_, el = H['arm_L'], H['fore_L']; p = sh_.lerp(el, .55); limb(p, p + (el - sh_) * .2, [(0, .044), (.5, .050), (1, .042)], 'mark', 8, .5, .2)

# ------------------------------------------------------------------ element kits
U.kit(crest={'at': HC + V((0, .045, .095)), 'k': (1.05, 1.08, 1.0)}, shoulders=[{'at': H['arm' + sd] + V((s * .05, .01, .055)), 's': s, 'bone': 'arm' + sd, 'k': .72} for s, sd in ((-1, '_R'), (1, '_L'))],
      weapon={'M': KM @ Matrix.Translation((0, 0, .03)) @ Matrix.Diagonal((.62, .7, .40, 1)), 'bone': 'hand_R'}, sign={'at': (0, 0, .30), 'k': .30, 'bone': 'rag_F', 'on': [fr]}, back={'at': (0, .13, .74), 'k': .70}, feet={'k': .72})
for g_ in F.groups:       # the light copy would melt the bolts' corners
    if g_.startswith('E_Storm'): keep(F.groups[g_], 5)
U.finish()
