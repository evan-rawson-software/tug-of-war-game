"""Grandmother Morel, Ink Legend: a hat with a grandmother in it. A very old, broad mushroom matriarch bent under a cap nearly as wide as she is tall, honeycombed at its crown, its gills alight over
a long-nosed, wise old face; a shawl and apron in the side's colour over skirts of moss; roots for fingers, lamps growing on one shoulder, and a crooked root of a staff taller than she is, hung with
lantern caps in broad gold. Sporekin, Light, Gold, a caster who heals. The Pale Priest's skeleton and moves (the crook's hanging light is her great lantern), a gentler idle and a death of her own.
Her cap, her lanterns and her honeycomb come from race_sporekin_ink.py, which her Hollow (buildings/n_morel.py) uses too."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_sporekin_ink import *
SDS = ((-1, '_R'), (1, '_L'))
SH, ELB, HND = {s: V((s * .255, .00, 1.43)) for s in (-1, 1)}, {s: V((s * .335, .025, 1.18)) for s in (-1, 1)}, {s: V((s * .37, -.01, .945)) for s in (-1, 1)}
HC = V((0, -.300, 1.665)); K_ = 1.36; GR = V((-.37, -.045, .885)); HK = V((-.700, -.330, 2.330)); HAT = HC + V((0, .035, .140)); SPO = V((.0, .02, 1.95))
U = InkUnit('grandmother_morel', {'chest': (0, .03, 1.28), 'head': (0, -.10, 1.50), 'jaw': HC + V((0, -.03, -.09)), 'hat': HAT, 'halo': SPO, 'cowl': (0, .12, 1.50), 'stole_R': (-.05, -.24, 1.36), 'stole_L': (.05, -.24, 1.36),
    'arm_R': SH[-1], 'fore_R': ELB[-1], 'hand_R': HND[-1], 'staff': GR, 'censer': HK, 'tip': HK - UP * .30, 'arm_L': SH[1], 'fore_L': ELB[1], 'hand_L': HND[1], 'mend': HND[1] + V((.01, -.05, -.13)),
    'panel_F': (0, -.20, 1.06), 'panel_F2': (0, -.33, .62), 'panel_B': (0, .22, 1.06), 'panel_B2': (0, .36, .62), 'beads': (.20, -.22, 1.02)}, old='pale_priest', tier=2)
U.element = 'Light'; U.palette(**SPORE); bn = lambda b: U.use('base', b)

# ------------------------------------------------------------------ the body: broad and bent, black where nothing covers it
bn('chest'); body = T(loft([kr((0, y, z), rx, yf, yb, 0, 10) for z, rx, yf, yb, y in ((.94, .20, .16, .17, 0), (1.10, .20, .17, .19, 0), (1.26, .23, .19, .21, .02), (1.42, .22, .15, .20, .03), (1.52, .13, .10, .16, 0), (1.58, .06, .06, .08, -.06))], smooth=50), 'clothD', .8)
BW = lambda c: {'hips': 1 - sm(1.0, 1.12, c.z), 'spine': sm(1.0, 1.12, c.z) * (1 - sm(1.16, 1.28, c.z)), 'chest': sm(1.16, 1.28, c.z)}; U.soft(body, BW)
bn('head'); T(tube([(0, -.03, 1.47), (0, -.12, 1.53), HC + V((0, .04, -.10))], [.085, .080, .080], 8, 4), 'skinD', .6)

# ------------------------------------------------------------------ the skirts: moss in three ragged tiers, wide on the ground; toes like roots
def skirt(r0, r1, z0, z1, folds, amp, jag, pal, seed, n=30, ink=1.2, off=0.):
    rg = random.Random(seed); jj = [rg.uniform(.0, 1.) for _ in range(n)]
    def fn(u, v):
        i = int(round(u * n)) % n; a = 2 * pi * u; f = 1 if i % 2 else -1; r = mix(r0, r1, v ** .85) * (1 + amp * f * v); z = mix(z0, z1, v) + (jag * (jj[i] if f > 0 else -.35 * jj[i]) if v > .99 else 0); return V((S(a) * r * 1.04, -C(a) * r * .92 + .03 * v + off, max(z, .02)))
    return sheet(fn, n, 3, .012, pal, 'ink', ink, 26, True)
def rw(c): t = sm(1.05, .70, c.z) * .9; s = clamp(c.x / .16, -1, 1); return {'hips': 1 - t, 'skirt_L': t * (s + 1) / 2, 'skirt_R': t * (1 - s) / 2}
bn('hips')
for q in ((.21, .465, 1.06, .055, 9, .075, .10, 'clothD', 3, 20, 1.3), (.215, .425, 1.09, .30, 9, .09, .13, 'cloth', 5, 20, 1.1), (.215, .345, 1.11, .62, 9, .10, .13, 'leaf', 8, 20, 1.)): U.soft(keep(skirt(*q), 1.8), rw)
T(loft([kr((0, 0, z), rx, ry, ry * 1.1, 0, 14) for z, rx, ry in ((1.045, .215, .185), (1.055, .240, .205), (1.115, .232, .200), (1.125, .20, .17))], smooth=30), 'leather', .8)
for a, z, r in ((-1.45, .60, .088), (-1.15, .45, .072), (-1.90, .42, .078), (2.2, .50, .085)):          # shelves of fungus have settled on it
    d = V((S(a), -C(a), 0)); rr = mix(.215, .425, clamp((1.09 - z) / .79) ** .85); p = V((d.x * rr * 1.04, d.y * rr * .92 + .02, z)); U.soft(minicap(frame(p + d * .012, d * .42 + UP, d), r, r * .55, None, 'own', ('bone', 'dirt'), .22, 6, 0, ink=.9, seed=int(z * 99))[0], rw)
for s, sd in SDS:
    bn('thigh' + sd); T(tube([(s * .10, 0, .95), (s * .11, 0, .50)], [.075, .055], 6, 3), 'ink', .5); bn('shin' + sd); T(tube([(s * .11, 0, .54), (s * .11, .005, .10)], [.055, .040], 6, 3), 'ink', .5)
    bn('foot' + sd); T(loft([kr((s * .11, y, z), r, r * f, r, 0, 8) for y, z, r, f in ((.02, .02, .060, 1.4), (.0, .07, .056, 1.2), (.0, .13, .040, 1.))]), 'wood', .8)
    for i, L in ((-1.3, .16), (-.3, .23), (.6, .20), (1.5, .14)): d = V((s * .10 + i * .36, -1, 0)).normalized(); b = V((s * .11 + i * .024, -.03, .050)); leaf([b, b + d * L * .45 + UP * .022, b + d * L * .85 - UP * .008, b + d * L * 1.15 - UP * .036], [.026, .022, .014, 0], .8, (0, 0, 1), 0, 'wood', .8)

# ------------------------------------------------------------------ the apron: the side's colour, gold along its hem, long to the ground
def apron(u, v):
    a = u * 2 - 1; i = round(u * 8); ln = 1 - .10 * abs(a) ** 2 - .045 * (i % 2); t = v * ln; w = mix(.150, .285, t ** .8); return V((a * w, -.225 - .060 * sm(0, .25, t) - .275 * t + (.045 + .075 * t) * a * a - (.014 if i % 2 else 0) * t, 1.105 - .955 * t))
bn('hips'); st = U.soft(keep(sheet(apron, 8, 5, .012, 'team', 'lining', 1.4, 30), 2), rw)
rs = [[apron(u, v) + V((0, d, 0)) for v, d in ((.80, -.003), (.84, -.022), (.88, -.003))] for u in [i / 8 for i in range(9)]]; U.soft(T(loft(rs, smooth=25), 'metal', .6), rw)

# ------------------------------------------------------------------ the shawl: round the shoulders and over the hump, knotted on the breast, a long ragged point behind
bn('chest')
QS = [(0., .105, .095, .13, 1.560), (.20, .215, .150, .215, 1.585), (.46, .345, .205, .275, 1.505), (.74, .420, .250, .320, 1.340), (1., .455, .285, .355, 1.170)]
def shawl(u, v, off=0.):
    a = mix(-2.93, 2.93, u) + pi; i = round(u * 20); bk = max(0, -C(a)); fr = max(0, C(a)); m = [lerp_(QS, v, k) for k in (1, 2, 3, 4)]; f = 1 if i % 2 else -1; r = 1 + .045 * f * v + off / .3
    z = m[3] + .085 * bk * (1 - v * .5) - .085 * fr ** 3 * (1 - v) - .06 * (i % 2) * v ** 4 + .10 * abs(S(a)) * v * v * .6 - .05 * fr * v; return V((S(a) * m[0] * r, -C(a) * (m[1] if C(a) > 0 else m[2]) * r + .02, z))
def mw(c): t = .42 * sm(.22, .40, abs(c.x)) * sm(1.56, 1.36, c.z); return {'chest': 1 - t, 'arm_L' if c.x > 0 else 'arm_R': t}
o = keep(sheet(shawl, 20, 5, .013, 'team', 'lining', 1.5, 32), 2); o['freev'] = [f * .5 for f in o['freev']]; U.soft(o, mw)
rs = [[shawl(u, v, d) for v, d in ((.70, .002), (.755, .020), (.81, .002))] for u in [i / 20 for i in range(21)]]; U.soft(T(loft(rs, smooth=25), 'metal', .5), mw)
def fall(u, v):
    b = u * 2 - 1; i = round(u * 12); f = i % 2; a = b * mix(1.25, .95, v); ln = 1.04 - .52 * abs(b) ** 1.4 - .10 * f; t = v * ln; rx, ry = mix(.36, .54, t), mix(.30, .56, t); r = 1 + (.03 + .10 * v) * (.5 - f); return V((S(a) * rx * r, C(a) * ry * r + .02, max(1.30 - 1.05 * t, .05)))
U.chain(keep(sheet(fall, 12, 6, .013, 'team', 'lining', 1.6, 30, ref=(0, -.5, .9)), 2), 'chest', 'panel_B', 'panel_B2')
rs = [[fall(u, v) + V((S((u - .5) * 2), C((u - .5) * 2), 0)) * d for v, d in ((.84, .002), (.88, .020), (.92, .002))] for u in [i / 12 for i in range(13)]]; U.chain(T(loft(rs, smooth=25), 'metal', .5), 'chest', 'panel_B', 'panel_B2')
KN = V((0, -.245, 1.355))         # the knot: a gold toadstool holds it, two ends hang from it
for s, b in ((-1, 'stole_R'), (1, 'stole_L')): bn(b); leaf([KN + V((s * .02, .01, .02)), KN + V((s * .065, -.022, -.10)), KN + V((s * .105, -.035, -.235)), KN + V((s * .125, -.020, -.335))], [.030, .052, .056, 0], .22, (s * .3, -1, 0), 7, 'team', 1., 40)
bn('chest'); M = frame(KN + V((0, -.030, .010)), (0, -.25, 1), (0, -1, -.25))
put(M, [T(plate([(-.075, -.012), (-.066, .030), (-.034, .062), (0, .072), (.034, .062), (.066, .030), (.075, -.012), (.022, -.018), (.026, -.072), (0, -.084), (-.026, -.072), (-.022, -.018)], .024, crown=.022, smooth=20), 'metal', .8), leaf([(0, -.028, .012), (0, -.040, .032), (0, -.028, .054)], [0, .020, 0], .5, (0, -1, 0), 0, 'glow', .4)])

# ------------------------------------------------------------------ arms: wide mossy sleeves with a turned cuff, hands of root
for s, sd in SDS:
    sh, el, hn = SH[s], ELB[s], HND[s]
    bn('arm' + sd); limb(sh + UP * .03, el - UP * .02, [(0, .05), (.12, .092), (.5, .090), (1, .080)], 'cloth', 9, 1., .15)
    bn('fore' + sd)
    def bell(u, v, el=el, s=s):
        a = u * 2 * pi; bk = max(0, -C(a)); i = round(u * 10) % 2; r = mix(.080, .135 + .018 * i, v ** .9); return V((el.x + S(a) * r * .95 + s * .012 * v, el.y - C(a) * r + .09 * bk * v * v, el.z + .045 - (.200 + .22 * bk ** 1.5 - .035 * i) * v))
    keep(sheet(bell, 10, 3, .012, 'cloth', 'ink', 1.2, 30, True), 2)
    limb(el - UP * .04, hn + UP * .01, [(0, .040), (.5, .034), (1.05, .036)], 'wood', 7, .8, .2, smooth=20)
bn('hand_R'); GM = grip_frame(GR, (0, -.56, .83), GR + UP * .3); fist(GM, -1, 'wood', 1.12, bar=.036)
for i in range(4): z = -.036 + .0235 * i; put(GM @ Matrix.Diagonal((1.12, 1.12, 1.12, 1)), leaf([(-.030, .024, z), (-.008, .046, z - .004), (.030, .058, z - .012 + .006 * i), (.062, .040, z - .022)], [.0135, .013, .009, 0], .8, (0, 0, 1), 0, 'wood', .5))          # the roots run on past the staff
bn('hand_L'); LM = frame(HND[1] + UP * .01, (0, .12, 1), (-.5, -1, 0)) @ Matrix.Diagonal((1.25, 1.25, 1.25, 1)); n0 = len(F.new)
T(loft([kr((0, 0, .02), .026, .022, .022, 0, 8), kr((0, 0, -.03), .042, .024, .022, .005, 8), kr((0, -.004, -.078), .046, .020, .018, .004, 8)], smooth=25), 'wood', .9)
for i in range(4):          # long crooked roots, each its own way
    x = -.036 + .024 * i; q = V(((x / .036) * .34, 0, -1)).normalized(); L = (.150, .185, .165, .125)[i]; k = 1 if i % 2 else -1; p = V((x, -.004, -.070)); a_ = p + q * L * .36 + V((.010 * k, .006, 0)); b_ = a_ + q * L * .34 + V((-.014 * k, -.030, 0)); leaf([p, a_, b_, b_ + q * L * .30 + V((.012 * k, -.052, 0))], [.0155, .0150, .0115, 0], .85, (0, -1, 0), 0, 'wood', .7)
    if i in (1, 2): leaf([a_, a_ + V((.022 * k, -.008, -.020)), a_ + V((.036 * k, -.018, -.046))], [.008, .006, 0], .8, (0, -1, 0), 0, 'wood', .5)
leaf([(-.030, -.004, -.018), (-.075, -.026, -.050), (-.080, -.055, -.100), (-.066, -.075, -.140)], [.016, .015, .011, 0], .85, (0, -1, 0), 0, 'wood', .7); put(LM, since(n0))
bn('mend'); MC = U.H['mend'] + V((0, -.05, -.05)); T(ball(.062, MC, 1, 7, 5), 'glow', .5)          # a handful of spores: only the healing shows it
for i in range(6): d = V((C(i * 2.4) * S(.5 + i * .3), S(i * 2.4) * S(.5 + i * .3), C(.5 + i * .3))); shard(MC + d * .085, d, .050 + .03 * (i % 3), .018, d.orthogonal(), 'glow', .4)

# ------------------------------------------------------------------ her face, in the skull's own space, 1.36 times life size
HM = Matrix.Translation(HC) @ Euler((-.10, 0, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((K_, K_, K_, 1))
def face():
    hd = T(loft([kr((0, y, z), rx, yf, yb, k, 14, 0, 2.0) for z, y, rx, yf, yb, k in ((-.108, -.012, .060, .060, .06, 0), (-.090, -.014, .083, .082, .08, .002), (-.055, -.014, .100, .094, .10, .002), (-.020, -.010, .103, .094, .11, .002), (.020, -.002, .092, .088, .115, .002), (.060, .0, .092, .096, .115, .002), (.110, .0, .075, .080, .10, 0))], smooth=50), 'skin', 1.); on = on_parts([hd]); P = lambda x, z, l=0.: V((x, on(x, z) + .008 - l, z))
    for s in (-1, 1):
        N = (s * .45, -1, 0)
        leaf([P(s * .040, -.020, -.006), P(s * .066, -.030, .012), P(s * .088, -.052, .006), P(s * .080, -.082, -.004)], [.010, .024, .024, .006], .75, (s * .55, -1, .15), 6, 'skin', .6, 40)          # cheeks, round and fallen
        leaf([P(s * .016, .006, .003), P(s * .034, .020, .005), P(s * .062, .023, .005), P(s * .092, .008, .001)], [.004, .0210, .0200, .002], .22, N, 0, 'ink', 0)          # deep eyes ...
        leaf([P(s * .022, .009, .008), P(s * .040, .016, .012), P(s * .058, .017, .012), P(s * .078, .011, .007)], [.002, .0140, .0135, .001], .30, N, 0, 'mark', 0)
        leaf([P(s * .036, .0175, .0165), P(s * .047, .0180, .0185), P(s * .058, .0180, .0165)], [.0050, .0125, .0050], .35, N, 0, 'glow', 0); leaf([P(s * .047, .0245, .023), P(s * .047, .0110, .023)], [.0055, .0050], .5, N, 0, 'ink', 0)          # ... and very bright in them
        leaf([P(s * .012, .020, .010), P(s * .036, .0360, .017), P(s * .066, .0350, .014), P(s * .096, .016, .003)], [.004, .0085, .0085, 0], .7, (s * .4, -1, .3), 0, 'skin', .4, 30)          # heavy lids
        leaf([P(s * .020, -.006, .004), P(s * .046, -.013, .007), P(s * .076, -.007, .004)], [0, .0046, 0], .4, N, 0, 'skinD', 0); detail(leaf([P(s * .034, -.017, .007), P(s * .052, -.022, .009), P(s * .072, -.018, .005)], [0, .0034, 0], .4, N, 0, 'skinD', 0))
        leaf([P(s * .008, .040, .022), P(s * .038, .060, .032), P(s * .074, .058, .026), P(s * .104, .034, .014), P(s * .122, .000, .010)], [.010, .0185, .0170, .0110, 0], .7, (s * .3, -1, .1), 0, 'hair', .8, 40)          # brows like bracken, falling past the eyes
        leaf([P(s * .034, .068, .034), P(s * .062, .078, .036), P(s * .100, .076, .026)], [.006, .0115, 0], .6, (s * .3, -1, .1), 0, 'hair', .5, 40)
        leaf([P(s * .024, -.030, .004), P(s * .046, -.052, .012), P(s * .052, -.076, .008), P(s * .044, -.096, .004)], [0, .0060, .0052, 0], .4, (s * .4, -1, 0), 0, 'skinD', 0)          # lines from nose to mouth
        for z0, z1 in ((-.024, -.018), (-.036, -.040)): detail(leaf([P(s * .078, z0, .006), P(s * .096, z1, .002)], [.0032, 0], .4, (s, -1, 0), 0, 'skinD', 0))
        leaf([P(s * .012, -.036, .012), P(s * .026, -.046, .018), P(s * .022, -.058, .010)], [.008, .0150, .004], .9, (s * .6, -1, 0), 0, 'skin', .5, 40)          # nostrils
        for (y, z, L, w) in ((-.040, .030, .20, .018), (-.005, .030, .25, .022), (.040, .030, .23, .022)): lock_([V((s * .096, y, z)), V((s * .124, y + .004, z - L * .35)), V((s * .108, y - .006, z - L * .72)), V((s * .130, y - .010, z - L))], w, (s, -.5, 0))
    T(loft([kr((0, y, z), rx, ry, .020, k, 8) for y, z, rx, ry, k in ((-.090, .030, .009, .010, .002), (-.104, .008, .012, .016, .004), (-.122, -.020, .014, .022, .005), (-.146, -.046, .018, .028, .006), (-.160, -.064, .016, .022, .005), (-.166, -.080, .006, .008, .002))], smooth=30), 'skin', .8)          # the nose: long, hooked, its tip over the lip
    leaf([(.0135, -.122, .004), (.0165, -.148, -.030), (.0180, -.172, -.060)], [.002, .0065, .002], .3, (1, -.4, 0), 0, 'skinD', 0); leaf([(-.0135, -.122, .004), (-.0165, -.148, -.030), (-.0180, -.172, -.060)], [.002, .0065, .002], .3, (-1, -.4, 0), 0, 'skinD', 0)
    detail(minicap(frame((.012, -.142, .004), (.5, -.35, 1), (0, -1, 0)), .016, .013, .016, 'flesh', ('ink', 'ink'), .2, 6, 0, ink=.4))          # a wart that has made up its mind
    leaf([P(-.056, -.074, .003), P(-.030, -.086, .006), P(0, -.0865, .010), P(.030, -.086, .006), P(.060, -.068, .003)], [0, .0085, .0075, .0085, 0], .4, (0, -1, 0), 0, 'ink', 0)
    leaf([P(-.044, -.072, .007), P(-.016, -.0765, .015), P(0, -.0785, .017), P(.016, -.0765, .015), P(.044, -.070, .007)], [0, .0060, .0050, .0060, 0], .7, (0, -1, .2), 0, 'skin', 0)
def lock_(P, w, n): return keep(leaf(P, [w * .75, w, w * .75, 0], .55, n, 6, 'hair', .7, 40), 1.4)
bn('head'); n0 = len(F.new); face(); put(HM, since(n0))
bn('jaw'); n0 = len(F.new)
jw = T(loft([kr((0, y, z), rx, yf, yb, k, 10) for z, y, rx, yf, yb, k in ((-.084, -.030, .050, .050, .04, 0), (-.094, -.034, .058, .060, .05, .002), (-.114, -.042, .053, .062, .05, .005), (-.138, -.058, .038, .058, .05, .008), (-.156, -.076, .018, .034, .03, .004))], smooth=45), 'skin', .9)
leaf([(-.040, -.084, -.090), (-.014, -.102, -.0955), (.014, -.102, -.0955), (.042, -.082, -.088)], [0, .0080, .0080, 0], .8, (0, -1, .3), 0, 'flesh', .2); leaf([(-.024, -.092, -.112), (0, -.110, -.116), (.024, -.092, -.112)], [0, .0040, 0], .4, (0, -1, 0), 0, 'skinD', 0)
leaf([(.017, -.099, -.094), (.018, -.103, -.080), (.017, -.101, -.068)], [.0070, .0075, .0040], .6, (0, -1, 0), 0, 'bone', .3)          # her last tooth
for x, L in ((-.012, .055), (.008, .075), (.022, .045)): detail(leaf([(x, -.118, -.146), (x * 1.6, -.140, -.150 - L * .4), (x * 1.2, -.136, -.150 - L)], [.006, .0055, 0], .6, (.2, -1, 0), 0, 'hair', .4))
put(HM, since(n0))

# ------------------------------------------------------------------ the cap: uneven, short over her brow, drooping deep behind and to her left; the morel's comb on top, bent like an old nightcap
bn('hat'); CM = Matrix.Translation(HAT) @ Euler((-.36, .10, 0)).to_matrix().to_4x4()
WV = [random.Random(9).uniform(-1, 1) for _ in range(28)]
def uneven(a, t):
    s, c = S(a), C(a); k = 1.0 + (.10 * s if s > 0 else .27 * s) - .40 * max(0, c) ** 1.6 + .09 * max(0, -c); i = int(round(a / (2 * pi) * 24)) % 24; f = t * t
    return mix(1., k + .030 * WV[i], sm(0, .5, t)), f * (.150 * max(0, c) ** 1.3 - .075 * max(0, s) + .045 * max(0, -s) - .035 * max(0, -c) + .020 * WV[(i * 5) % 24] - .034 * (abs(S(a * 3.5 + .5)) < .45) * (.4 + .6 * (c < .5)))
PRF = [(.180, .145), (.215, .085), (.300, .045), (.410, .010), (.520, -.050), (.605, -.140), (.640, -.235), (.628, -.262)]
cap, CA = capshape(PRF, [(.560, -.215), (.440, -.105), (.300, -.045), (.165, -.030)], uneven, 24, ('el', 'clothD'))
cap['freev'] = [.10] * len(cap.data.vertices)
n0 = len(F.new) - 1
for a, t, w in ((.35, .62, .060), (-.55, .46, .046), (1.15, .50, .066), (1.75, .80, .070), (2.45, .52, .056), (2.95, .80, .078), (-2.35, .60, .066), (-1.55, .78, .054), (-1.25, .42, .036), (.95, .86, .042)): spot(CA, a, t, w * 1.12, .020, seed=4)
for a, t0, t1, w in ((.12, .10, .78, .010), (.85, .30, .97, .011), (1.45, .08, .90, .013), (2.08, .30, .98, .012), (2.72, .12, .80, .011), (-2.62, .25, .97, .012), (-1.90, .10, .82, .010), (-.95, .25, .97, .011)):          # the pen's own creases, from the comb to the rim
    P = [CA(a + .05 * S(q * 5), mix(t0, t1, q)) for q in (0, .35, .7, 1)]; leaf([p + V((S(a) * .5, -C(a) * .5, .8)) * .010 for p in P], [0, w * .8, w * .6, 0], .3, (S(a) * .5, -C(a) * .5, 1), 0, 'clothD', 0)
BEND = lambda z: V((.13 * sm(.16, .50, z) ** 1.3, .10 * sm(.14, .50, z), 0))
def dome(u, v):
    a = 2 * pi * u; r, z = lerp_([(0, .185, .100), (.18, .215, .165), (.42, .205, .255), (.66, .160, .345), (.85, .095, .420), (1, .018, .480)], v, 1), lerp_([(0, .185, .100), (.18, .215, .165), (.42, .205, .255), (.66, .160, .345), (.85, .095, .420), (1, .018, .480)], v, 2); return V((S(a) * r, -C(a) * r, z)) + BEND(z)
keep(morel(dome, 7, 5, .055, .80, (0, 0, .25), pit='skinD'), 2.2)
# a scarf of the side's colour wound round the foot of the comb, its two ends over the brim behind
for j, (r, z, w, tl) in enumerate(((.222, .118, .044, .05), (.226, .172, .036, -.05))):
    rs = []
    for i in range(15): a = 2 * pi * i / 15; d = V((S(a), -C(a), 0)); c = d * r + UP * (z + tl * C(a) * .5 + tl * S(a) * .4) + BEND(z); rs.append([c + UP * w - d * .02, c + d * .022 + UP * w * .5, c + d * .026 - UP * w * .4, c - UP * w - d * .01, c - d * .03])
    T(loft(rs, smooth=30, closed=True), 'team', 1.)
KP = V((.150, .190, .150)); T(ball(.052, KP, (1, .8, 1), 7, 5), 'team', .8)
for a, a1, w, t1 in ((2.52, 2.75, .066, 1.0), (2.45, 2.05, .058, .93)):
    Q = [KP] + [CA(mix(a, a1, q), mix(.12, t1, q)) + UP * (.030 + .02 * S(q * pi)) for q in (.25, .55, .85)] + [CA(a1, 1.) + V((S(a1) * .035, -C(a1) * .035, -.14 * t1))]; leaf(Q, [w * .5, w * .9, w * 1.1, w * 1.1, 0], .14, (S(a), -C(a), 1.2), 9, 'team', 1.1, 40, tmin=.01)
# a buckle of gold on the scarf, over her brow: a sun with a spore in it
b0 = V((-.035, -.262, .140)); n_ = V((-.12, -1, .25)); BM = frame(b0, (0, .25, 1), n_); n1 = len(F.new)
T(plate([(S(2 * pi * i / 16) * (.082 if i % 2 == 0 else .056), C(2 * pi * i / 16) * (.082 if i % 2 == 0 else .056)) for i in range(16)], .020, crown=.018, smooth=0), 'metal', .8); leaf([(0, -.022, -.032), (0, -.038, 0), (0, -.022, .032)], [0, .024, 0], .6, (0, -1, 0), 0, 'glow', .4); put(BM, since(n1))
# threads that hang from the rim, two with little lights
for a, L, li in ((1.35, .17, 1), (1.80, .10, 0), (-2.0, .12, 0), (2.30, .20, 1), (-2.55, .15, 1)):
    p = CA(a, .985) - V((S(a), -C(a), 0)) * .012; q = p - UP * L; detail(leaf([p, p.lerp(q, .5) + V((.008, 0, 0)), q], [.009, .007, .005], .9, (0, -1, 0), 0, 'bone', .3))
    if li: detail(T(loft([[q + UP * .022] * 4, ring(q - UP * .008, .020, None, 4), [q - UP * .045 + XX * 1e-5 * i for i in range(4)]], (False, False), 0), 'glow', .5))
put(CM, F.new[n0:])

# ------------------------------------------------------------------ spores that drift about the cap (they burst outward when she casts)
bn('halo')
for i in range(8): a = 2.4 * i + .5; r = .62 + .10 * (i % 3); p = SPO + V((S(a) * r, .12 - C(a) * r * .9, .10 + .30 * S(i * 1.9))); q = .020 + .008 * (i % 3 == 0); T(loft([[p - UP * q * 1.3] * 4, ring(p, q, None, 4), [p + UP * q * 1.3 + XX * 1e-5 * k for k in range(4)]], (False, False), 0), 'fly', .4)

# ------------------------------------------------------------------ on her right shoulder, beside the staff: lamps that nobody planted; moss on both
bn('arm_R'); B = SH[-1]
for x, y, z, r, tl, sp in ((-.150, -.120, .120, .082, (-.5, -.5, 1), 0), (-.205, .010, .085, .102, (-.75, .0, 1), 1), (-.110, .110, .190, .076, (-.3, .4, 1), 2), (-.245, -.120, -.025, .060, (-1, -.5, .7), 3)):
    minicap(frame(B + V((x, y, z)), tl, (0, -1, 0)), r, r * .85, .17, 'el', ('glow', 'dark'), .3, 7, 3, 'metal' if r > .08 else None, r * .15, .28, .9, sp, 'bone')
moss([B + V((.02, -.15, .09)), B + V((-.13, -.15, .02)), B + V((-.20, -.02, -.02)), B + V((-.19, .12, -.02))], .034, .13, (-.6, -.6, .3), 'leaf', 5, 7)
bn('arm_L'); B = SH[1]; moss([B + V((-.02, -.16, .09)), B + V((.12, -.17, .02)), B + V((.20, -.04, -.03)), B + V((.20, .12, -.02))], .034, .11, (.6, -.6, .3), 'leaf', 5, 3)
for x, y, z, r in ((.150, .02, .075, .054), (.120, .12, .100, .042)): minicap(frame(B + V((x, y, z)), (.6, .1, 1), (0, -1, 0)), r, r * .9, .08, 'ownD', ('bone', 'dirt'), .3, 7, 2, seed=int(r * 999))

# ------------------------------------------------------------------ at her belt: a string of dried caps and a gold ladle
bn('beads'); B0 = U.H['beads']
for i, (r, pl) in enumerate(((.044, 'own'), (.040, 'flesh'))): detail(minicap(frame(B0 + V((.02 + .010 * i, -.035 - .034 * i, -.055 - .075 * i)), (.3 * (-1) ** i, -.4, 1), (0, -1, 0)), r, r * .7, .03, pl, ('bone', 'dirt'), .15, 6, 0, ink=.5, seed=i))

# ------------------------------------------------------------------ the staff: a root pulled up whole, crooked, forked, hung with lanterns
bn('staff'); G = lambda x, y, z: V((GR.x + x, GR.y + y, z))
SP = [G(.02, .02, .17), G(-.020, 0, .42), G(.016, 0, .66), G(0, 0, .885), G(-.004, 0, 1.06), G(-.055, -.01, 1.30), G(-.030, -.015, 1.55), G(-.100, -.03, 1.80), G(-.080, -.04, 2.06), G(-.040, -.05, 2.28), G(-.075, -.10, 2.48), G(-.190, -.17, 2.56), G(-.300, -.25, 2.50), HK + V((0, 0, .02))]
SR = [.036, .040, .038, .036, .039, .046, .044, .050, .050, .046, .042, .036, .028, .016]
keep(T(tube(SP, SR, 7, 27, smooth=18), 'wood', 1.3), 2.6); Q = spline(SP, 60)
for i, (a, L) in enumerate(((.3, .20), (2.2, .17), (3.9, .21), (5.2, .15))): d = V((C(a), S(a), 0)); b = G(.02, .02, .21); keep(leaf([b, b + d * .045 - UP * .07, b + d * L * .60 - UP * .135, b + d * L - UP * .178], [.022, .026, .019, 0], .9, d.cross(UP), 5, 'wood', .9, 20), 1.8)          # its foot grips the ground
for t, a, L, u_ in ((.34, 2.2, .13, .5), (.50, .6, .15, .7), (.60, 3.4, .18, .35), (.71, .2, .20, .9), (.78, 1.8, .13, 1.2), (.84, .9, .16, 1.)): p = Q[int(t * 59)]; d = V((C(a), S(a), u_)).normalized(); leaf([p, p + d * L * .5 + UP * .015, p + d * L], [.024, .016, 0], .85, d.cross(UP), 0, 'wood', .8)          # broken rootlets
def band(z0, w, r):
    i = min(range(60), key=lambda k: abs(Q[k].z - z0) + (k > 45) * 9); p = Q[i]; d = (Q[min(59, i + 1)] - Q[max(0, i - 1)]).normalized(); return limb(p - d * w, p + d * w, [(0, r * .80), (.12, r), (.88, r), (1, r * .80)], 'metal', 8, .9, 0, smooth=20)
band(1.12, .032, .062); band(1.72, .050, .074); band(2.20, .040, .070)
LT = [((-.265, -.02, 1.86), .104, 1.60, (-.75, .1, .10)), ((.120, .05, 2.50), .086, 2.10, (.80, .2, .3)), ((-.270, .09, 2.20), .088, 1.92, (-.85, .4, .2)), ((-.200, -.16, 1.56), .070, 1.36, (-.6, -.7, .1))]
for k, ((x, y, z), r, z0, d) in enumerate(LT):          # the smaller lanterns grow on it as mushrooms grow: out, and up
    p = Q[min(range(48), key=lambda k: abs(Q[k].z - z0))]; e = G(x, y, z); up = V((d[0] * .30, d[1] * .3, 1)).normalized(); keep(T(tube([p, p + V(d) * .12, e - up * .10, e], [.026, .022, .021, .024], 5, 6, smooth=30), 'bone', .8), 1.8)
    minicap(frame(e, up, (0, -1, 0)), r, r * .95, None, 'el', ('glow', 'dark'), .32, 7, 3, 'metal', r * .10, .28, 1., k + 5)
T(tube([Q[int(t * 59)] + V((S(i * 1.5) * .050, -C(i * 1.5) * .050, 0)) for i, t in enumerate([.30 + .032 * j for j in range(15)])], [.010] * 15, 4, 16, smooth=0), 'leaf', .4)          # a creeper up the shaft
bn('censer')          # the great lantern swings from the hook on a gold ring
c = HK - UP * .03; T(loft([[c + (V((1, 0, 0)) * C(a) * .030 + UP * S(a) * .042) * k + YY * h for k, h in ((1.3, 0), (1, .011), (.7, 0), (1, -.011))] for a in [2 * pi * j / 9 for j in range(9)]], closed=True, smooth=40), 'metal', .5)
lantern(Matrix.Translation(HK - UP * .135), .165, True, n=9, top='ownD')

# ------------------------------------------------------------------ worn: a torn patch, a thorn in the cap, a rag round the staff
U.use('W_0', 'hat'); n0 = len(F.new)
leaf([CA(.9, .55) + UP * .012, CA(1.0, .70) + UP * .014, CA(.86, .82) + UP * .014, CA(1.02, .97) + UP * .010], [0, .016, .013, .010], .3, (.5, -.4, 1), 0, 'ink', 0); p = CA(2.1, .55); d = V((.4, .5, .8)).normalized(); T(tube([p - d * .05, p + d * .28], [.0095, .0095], 5, 2), 'leather', .6)
for a in (0, 1): leaf([p + d * .17, p + d * .22, p + d * .31], [.004, .030, .022], .12, Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(), 0, 'fur', .5)
put(CM, since(n0))
U.use('W_0', 'staff'); T(tube([G(0, 0, 1.00), G(-.01, 0, 1.08)], [.050, .052], 7, 2), 'mark', .6); leaf([G(.03, -.03, 1.04), G(.08, -.05, .98), G(.10, -.04, .86)], [.022, .028, 0], .2, (0, -1, 0), 5, 'mark', .6)

# ------------------------------------------------------------------ the elements; her own: rays about every lamp
U.kit(crest={'at': CM @ V((.050, .060, .245)), 'k': (1.15, 1.15, .80), 'rot': (-.45, .22, 0), 'bone': 'hat'}, sign={'at': (0, 0, .70), 'k': (.60, .5, .60), 'bone': 'hips', 'on': [st]}, back={'at': (0, .26, 1.50), 'k': .85}, feet={'k': 1.1})
U.kit(shoulders=[{'at': SH[s] + V((s * .110, .045, .10)), 's': s, 'k': .8, 'bone': b, 'first': False} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))], weapon={'at': (GR.x - .04, GR.y, 1.10), 'k': (1.7, 1.7, .62), 'rot': (0, 0, pi / 2), 'bone': 'staff', 'blade': False}, only=[e for e in ([] if QUICK else ELEMENTS) if e != 'Light'])
CC = HK - UP * .26
for lv, n, L, w in ((0, 7, .13, .024), (1, 7, .22, .028)):
    U.use('E_Light_%d' % lv, 'censer')
    for i in range(n): a = 2 * pi * (i + .5 * lv) / n; d = V((C(a) * .8, C(a) * -.6, S(a))); wedge(CC + d * (.215 if abs(d.z) < .6 else .235), d, L, w, (.6, .8, 0), 'glow' if lv else 'el', .6)

# ------------------------------------------------------------------ her moves: the Pale Priest's, with the staff held out clear of the cap; a slow, watching idle; she sits down to die
import moves, moves_kit
src = open(os.path.join(HERE, 'moves', 'pale_priest.py')).read(); g = {**{k: v for k, v in vars(moves_kit).items() if not k.startswith('__')}, **{k: v for k, v in U.old.items() if not k.startswith('__')}}; g.update({'kit': moves_kit, '__name__': 'moves_morel', '__file__': 'moves', 'U': U, 'H': U.H, 'was': {}}); exec(compile(src, 'moves', 'exec'), g)
pose_ = g['pose']; g['pose'] = lambda *a, head=(0, 0, 0), **k: pose_(*a, head=(head[0] - .26, head[1], head[2]), **k)
OUT_ = V((-.27, .03, 0)); _hold, _cast, pose, plant, skirts, TAU = g['hold'], g['cast'], g['pose'], g['plant'], g['skirts'], 2 * pi
g['hold'] = lambda u, P, R=None, L=None, *a, **k: _hold(u, P, None if R is None else tuple(V(R) + OUT_), L, *a, **k)
def cast(u, n, keys, cage, extra=None): return _cast(u, n, [(k[0], k[1], {**(k[2] if len(k) > 2 else {}), 'R': tuple(V((k[2] if len(k) > 2 else {}).get('R', g['RH'])) + OUT_)}) for k in keys], cage, extra)
g['cast'] = cast; smooth, bump, FR, FL, RH, LH = (g[k] for k in ('smooth', 'bump', 'FR', 'FL', 'RH', 'LH'))
R = g['R']
def act_idle(u):
    n = 96
    def at(f):
        t = TAU * f / n; br = math.sin(2 * t); lk = .34 * (smooth(14, 26, f) - smooth(44, 58, f)) - .22 * (smooth(58, 70, f) - smooth(84, 95, f)); nod = bump(f, 30, 42) * .10
        P = pose(.10 + .022 * br, (.02 + .02 * br, .05, 0), hx=.03 * math.sin(t), tw=.25 * lk, bow=.10 + .12 * br, head=(.10 + .03 * br + nod, .05 * math.sin(t + .5), lk), jaw=.03 + .05 * max(0, math.sin(f * .9)) * bump(f, 26, 46), hat=R(.02 * math.sin(2 * t - .8), .015 * math.sin(t), 0), halo=1. + .03 * br)
        P['halo'] = {'r': (0, 0, .10 * math.sin(t)), 's': (1, 1, 1)}; P = skirts(plant(u, P, FR, FL)); return g['hold'](u, P, (RH[0] + .01 * math.sin(t), RH[1] - .015 * br, .895), (LH[0] + .16, LH[1] + .04 * br, LH[2] - .10 + .03 * br), g['G_R'], g['G_L'], (-.9, .4, -.3), (.9, .4, -.3))
    g['round_'](u, n, at, g['Cage']())
def act_die(u):
    n = 48; sag = pose(.34, (.10, .10, 0), hy=.05, bow=.5, head=(.30, .1, .1), jaw=.3); low = g['merge'](pose(.66, (0, 0, 0), hy=.10, bow=.75, head=(.55, .10, .15), jaw=.15), {'spine': R(.12)}); hit = pose(.02, (-.10, .08, 0), hy=.10, bow=-.5, head=(-.15, .15, 0), jaw=.5)
    def ex(f, P):
        s = smooth(10, 26, f); a = P['aims']['staff']; z = g['on'](U, P, 'staff', (0, 0, 0)).z; b = -math.acos(clamp((z - .07) / .855, .02, 1)) * smooth(5, 13, f); P['aims']['staff'] = (a[0] * (1 - s), min(b, a[1]) if b < -.15 else a[1], 0); c = P['aims']['censer']; k = smooth(24, 34, f); P['aims']['censer'] = (mix(c[0], 0, k), mix(c[1], -1.3, k), 0)
        for q in ('skirt_R', 'skirt_L'): P[q] = {'r': (P[q]['r'][0] * (1 - s) - .55 * s, 0, 0), 's': (1 + .22 * s, 1 + .22 * s, 1 - .60 * s)}
        P['halo'] = {'r': (0, 0, .4 * s), 's': (1 + .5 * bump(f, 2, 30),) * 3}; return P
    cast(u, n, [(0, pose(), dict(go='snap')), (4, hit, dict(R=(-.36, -.20, 1.00), L=(.52, -.20, 1.40))), (13, sag, dict(R=(-.34, -.34, .72), L=(.40, -.44, .70))), (24, low, dict(R=(-.36, -.36, .20), L=(.42, -.46, .20), fr=(-.10, 0, .2), fl=(-.16, 0, .2))), (n, low, dict(R=(-.36, -.36, .13), L=(.42, -.46, .13), fr=(-.10, 0, .2), fl=(-.16, 0, .2)))], g['Cage'](), ex)
if __name__ == '__main__': U.finish(actions=[('idle', moves.closed(act_idle), True), ('walk', moves.closed(g['act_walk']), True), ('attack', g['act_attack'], False), ('ability', g['act_ability'], False), ('die', act_die, False)], hit=g['HIT'], ability_hit=g['ABILITY_HIT'], light=5200)
