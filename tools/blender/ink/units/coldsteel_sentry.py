"""Coldsteel Sentry, Ink Legend: a tall hat with a taller rifle: a wind-up guard in a swallow-tailed coat, crossed belts, one cold lamp and a pair of
copper moustaches under a great flaring shako that breathes its element. Bronze: plain enamel, a little copper."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_automata_ink import *
U = InkUnit('coldsteel_sentry', {'hat': (0, .0, 1.70), 'puff': (0, .02, 2.13), 'key': (0, .20, 1.20), 'fore_L': (.45, -.03, .95), 'hand_L': (.32, -.36, .92)})      # a longer left arm, and its grip nearer: it reaches the rifle
for q in ('HOLD', 'READY', 'AIM'): U.old[q]['ik:aL'] = {**U.old[q]['ik:aL'], 'l': tuple(V((-.10, -.47, 1.045)) - U.H['hand_L'])}
U.palette(own=('#4b4a66', '#2b2940', '#14111d'), iron=('#62667e', '#393a50', '#17151f'))
H = {k: V(v) for k, v in U.H.items()}
FY = {-1: -.30, 1: .30}

# ------------------------------------------------------------------ the coat
U.use('base', 'chest')
B = Hull([(.90, .125, .105, .11, 0, 0), (.98, .132, .115, .115, .01, 0), (1.08, .175, .145, .14, .02, 0), (1.21, .235, .175, .165, .035, -.005), (1.31, .225, .155, .165, .03, 0), (1.375, .15, .11, .13, .01, .01), (1.42, .085, .075, .085, 0, .01)], p=2.2, n=16)
B.body(ENAMEL, 1.3)
for s in (-1, 1):       # crossed belts, buttons, the turned-up collar
    P = [(s * -.95, 1.352), (s * -.62, 1.27), (s * -.18, 1.15), (s * .28, 1.03), (s * .72, .94)]; rail([B.at(a, z, .010) for a, z in P], [B.nrm(a, z) for a, z in P], .034, .020 + .006 * (s > 0), 'mark', .7)
    P = [(s * (pi - .95), 1.352), (s * (pi - .5), 1.24), (s * (pi + .15), 1.06), (s * (pi + .6), .95)]; rail([B.at(a, z, .010) for a, z in P], [B.nrm(a, z) for a, z in P], .032, .020, 'mark', .6)
    leaf([B.at(s * .12, 1.33, .03), B.at(s * .75, 1.385, .045), B.at(s * 1.35, 1.44, .055)], [.028, .055, 0], .3, (s * .5, -1, .3), 0, ENAMEL, .8); leaf([B.at(s * .10, 1.315, .036), B.at(s * .75, 1.350, .058), B.at(s * 1.45, 1.40, .070)], [.010, .014, 0], .8, (s * .5, -1, .3), 0, 'metal', .5)
cog(frame(B.at(0, 1.09, .036), (0, -1, 0), (0, 0, 1)), .070, 8, .013, 'metal', .7, .5)
B.edge(0, 2 * pi, .945, .012, .034, .022, 'own', .8, 14, closed=True)
T(loft([kr((0, .0, 1.36), .075, .07, .075, 0, 8), kr((0, -.01, 1.50), .06, .06, .065, 0, 8)]), 'ink', .6)
block(frame((0, .15, 1.20), (0, 1, 0), (0, 0, 1)), [(-.02, .10, .11, .11), (.045, .085, .095, .095)], 'iron', .8, 2., 8, 0)
U.use('base', 'key'); key(frame((0, .20, 1.20), (0, 1, 0), (0, 0, 1)) @ Matrix.Rotation(.5, 4, 'Z'), .98, 'metal', 1.)

# ------------------------------------------------------------------ the face: black glass in a cream jaw, a lamp, moustaches
U.use('base', 'head')
HD = Hull([(1.435, .055, .07, .07, .03, -.02), (1.48, .095, .105, .10, .03, -.02), (1.55, .118, .118, .12, .018, -.01), (1.66, .122, .12, .125, .0, -.01), (1.74, .10, .10, .10, 0, 0), (1.775, .05, .05, .05, 0, 0)], p=2.2, n=14)
HD.body('plate', 1., back=('ink', lambda p: p.center.z > 1.67)); HD.plate(-1.05, 1.05, 1.70, lambda q: 1.522 + .035 * abs(q), .004, 'ink', 'ink', .4, 6, 2, .008)
HD.plate(1.95, 2 * pi - 1.95, 1.715, lambda q: 1.50 - .05 * (1 - abs(q)), .010, 'own', 'ink', .8, 6, 2, .012, .012)
lamp(frame(HD.at(0, 1.600, .016), (0, 0, 1), (0, -1, 0)), .062, None, 'metal', 10, pupil=True, ink=.6)
for s in (-1, 1):
    leaf([HD.at(s * .02, 1.512, .014), HD.at(s * .42, 1.500, .036), HD.at(s * .95, 1.516, .050), HD.at(s * 1.30, 1.588, .080)], [.018, .028, .021, 0], .7, (s * .5, -1, .2), 7, 'metal', .8, 40)
    leaf([HD.at(s * .62, 1.620, .008), HD.at(s * .80, 1.628, .010), HD.at(s * 1.0, 1.655, .008)], [.004, .013, .001], .4, (s * .6, -1, 0), 0, 'glow', 0)
    P = [(s * 1.3, 1.70), (s * 1.05, 1.54), (s * .5, 1.448)]; detail(rail([HD.at(a, z, .006) for a, z in P], [HD.nrm(a, z) for a, z in P], .011, .010, 'own', .4))
leaf([HD.at(0, 1.495, .008), HD.at(0, 1.465, .020), HD.at(0, 1.405, .012)], [.030, .032, 0], .5, (0, -1, 0), 0, 'plate', .6)

# ------------------------------------------------------------------ the shako
U.use('base', 'hat')
def lean(v): t = sm(1.70, 2.14, v.z); return V((v.x, v.y - .055 * t, v.z + t * (-.42 * v.y + .05 * abs(v.x))))
SK = Hull([(1.695, .150, .145, .150, .012, 0), (1.79, .148, .142, .150, .016, 0), (1.92, .178, .170, .178, .024, 0), (2.075, .222, .210, .218, .034, 0)], p=2.2, n=18)
n0 = len(F.new)
sk = SK.body(ENAMEL, 1.4); SK.band(1.735, .030, .024, .006, 'metal', .8); SK.band(2.065, .034, .030, .006, 'metal', 1.)
T(loft([[SK.at(2 * pi * i / 18, z, o) for i in range(18)] for z, o in ((2.07, -.012), (2.085, -.10), (2.06, -.17))]), 'ink', 0)
for a in (-1.55, 1.55, 2.45, -2.45): leaf([SK.at(a, 1.98, .004), SK.at(a, 1.88, .006), SK.at(a, 1.76, .004)], [.004, .026, 0], .3, SK.nrm(a, 1.9), 0, 'ink', 0); leaf([SK.at(a, 1.955, .012), SK.at(a, 1.885, .014), SK.at(a, 1.80, .012)], [0, .011, 0], .4, SK.nrm(a, 1.9), 0, 'glow', 0)
leaf([SK.at(0, 1.765, .012), SK.at(0, 1.87, .030), SK.at(0, 1.98, .026), SK.at(0, 2.24, .024)], [.030, .062, .045, 0], .40, (0, -1, .1), 0, 'metal', .9)
leaf([SK.at(0, 1.80, .040), SK.at(0, 1.87, .052), SK.at(0, 2.03, .044)], [0, .026, 0], .6, (0, -1, .1), 0, 'mark', .3)
for s in (-1, 1): P = [SK.at(s * a, z, .016) for a, z in ((.25, 2.00), (.75, 1.835), (1.25, 1.845), (1.7, 2.01))]; detail(rail(P, [SK.nrm(s * a, 1.9) for a in (.25, .75, 1.25, 1.7)], .013, .014, 'mark', .5))
for o in F.new[n0:]: warp(o, lean)
def peak(u, v): a = mix(-1.18, 1.18, u); r = 1 + v * (.62 * C(a * .92)); return V((S(a) * .152 * (1 + .10 * v), -C(a) * .155 * r - .012, 1.728 - .030 * v - .034 * v * C(a)))
keep(sheet(peak, 8, 2, .016, 'own', 'ink', 1.1, 40, ref=(0, 0, 1.4)), 1.6); rail([peak(i / 8, 1.0) + V((0, -.004, 0)) for i in range(9)], [(S(mix(-1.2, 1.2, i / 8)), -C(mix(-1.2, 1.2, i / 8)), .3) for i in range(9)], .012, .014, 'metal', .6)
U.use('base', 'puff')       # what it breathes: a plume of its element
for x, y, L, w, b in ((0, -.04, .40, .066, .12), (.060, .03, .28, .050, .16), (-.065, .05, .32, .054, .20), (.01, .12, .24, .046, .22)): keep(leaf([(x, y, 2.05), (x * 1.3, y + b * .1, 2.09 + L * .35), (x * 1.5, y + b * .55, 2.08 + L * .75), (x * 1.6, y + b * 1.3, 2.08 + L)], [w * .7, w, w * .6, 0], .45, (1, 0, 0), 0, 'el', .8), 1.5)

# ------------------------------------------------------------------ arms: sleeves, epaulettes with hanging spikes, cream gauntlets
for s, sd in ((-1, '_R'), (1, '_L')):
    A, E, W = H['arm' + sd], H['fore' + sd], H['hand' + sd]
    U.use('base', 'arm' + sd); limb(A + V((-s * .03, 0, .03)), E, [(-.02, .05), (.12, .088), (.55, .068), (1.02, .052)], ENAMEL, 8, 1., .15, (s, 0, 0))
    T(ball(.052, E, (1, 1, 1), 7, 5), 'ink', .5)
    def ep(u, v): a = mix(-pi * .5, pi * .5, u); r = mix(.02, .135, v); return A + V((s * (-.045 + C(a) * r * 1.12), S(a) * r * 1.0, .098 - .055 * v * v + .02 * (1 - v)))
    keep(sheet(ep, 6, 2, .022, 'metal', 'ink', 1., 25, ref=A - V((0, 0, .3))), 1.4)
    for i in range(4): a = mix(-1.1, 1.1, i / 3); d = V((s * C(a), S(a), 0)); q = ep(clamp((a / pi) + .5), 1) + UP * .012; leaf([q, q + d * .022 - UP * .045, q + d * .012 - UP * .125], [.026, .029, 0], .5, d, 0, 'metal', .7)
    U.use('base', 'fore' + sd); d = (W - E).normalized(); limb(E, W, [(-.04, .04), (.10, .052), (.42, .056), (.42, .045)], ENAMEL, 8, .8, .1); limb(W, E, [(.10, .046), (.16, .056), (.62, .086), (.68, .080), (.62, .05)], 'plate', 8, 1., .2, (s, 0, .3), 25)
    cog(frame(E + V((s * .015, .055, 0)), (0, 1, 0), (0, 0, 1)), .062, 7, .014, 'metal', .6)
    U.use('base', 'hand' + sd); fist(grip_frame(W, (0, -1, 0), E), s, 'plate', 1.12, .036, 3)

# ------------------------------------------------------------------ hips, legs, boots
U.use('base', 'body')
T(loft([kr((0, 0, .73), .10, .09, .09, 0, 10), kr((0, 0, .80), .155, .125, .13, .0, 10), kr((0, 0, .93), .118, .10, .10, 0, 10)]), 'plate', .9)
for s, sd in ((-1, '_R'), (1, '_L')):
    L_, K, FT = H['leg' + sd], H['shin' + sd], H['foot' + sd]; y = FY[s] * .5; mid = L_.lerp(K, .5)
    U.use('base', 'leg' + sd); T(loft([kr(L_ + V((0, 0, .05)), .07, .08, .085, 0, 10, y), kr(L_.lerp(K, .18), .088, .098, .098, .014, 10, y), kr(L_.lerp(K, .62), .070, .076, .080, .014, 10, y), kr(K + V((0, 0, .02)), .055, .058, .06, 0, 10, y)], smooth=45), 'plate', 1.1)
    leaf([L_ + V((s * .088, 0, -.02)), L_.lerp(K, .5) + V((s * .082, 0, 0)), K + V((s * .064, 0, .03))], [.016, .015, .012], .5, (s, 0, 0), 0, ENAMEL, .3)
    U.use('base', 'shin' + sd); T(ball(.055, K, (1, 1, 1), 7, 5), 'ink', .4); lp = K.lerp
    T(loft([kr(lp(FT, 1.02), .052, .055, .058, .01, 10, y), kr(lp(FT, .80), .058, .06, .072, .014, 10, y), kr(lp(FT, .38), .076, .072, .098, .012, 10, y), kr(lp(FT, .12), .080, .074, .088, .02, 10, y), kr(lp(FT, .06), .060, .060, .066, 0, 10, y)], smooth=45), 'own', 1.2)
    f = V((S(y), -C(y), 0)); leaf([lp(FT, .34) + f * .088, lp(FT, .10) + f * .104, lp(FT, -.20) + f * .092], [.040, .062, 0], .45, f, 0, 'metal', .9)
    U.use('base', 'foot' + sd); shoe(V((FT.x, FT.y, .11)), y, 1.12, .92, 'own', .30); leaf([V((FT.x, FT.y, .072)) + f * .165, V((FT.x, FT.y, .060)) + f * .235, V((FT.x, FT.y, .012)) + f * .295], [.036, .030, 0], .7, (0, -.4, 1), 0, 'metal', .7)

# ------------------------------------------------------------------ the swallow tails, the front flap
for s, sd in ((-1, '_R'), (1, '_L')):
    U.use('base', 'coat' + sd)
    def tail(u, v, s=s):
        a = mix(.66, pi - .03, u); f = abs(S(u * 2.5 * pi)); ln = .20 + .42 * sm(.0, .55, u) - .13 * (1 - f) * (.3 + .7 * u) - .06 * sm(.8, 1, u); r = 1.12 + (.95 + .22 * f) * v ** .55
        q = V((s * S(a) * .125 * r, -C(a) * .115 * r + .10 * v * v * u, .960 - ln * v)); rad = V((q.x, q.y * .7, 0)).normalized(); A = H['leg' + sd].lerp(H['shin' + sd], (H['leg' + sd].z - q.z) / .35)      # over the thigh, not through it
        for _ in range(14):
            if (V((q.x - A.x, q.y - A.y, 0))).length < .118 + .010 * f and q.z < .90: q += rad * .010
        return q
    keep(sheet(tail, 11, 5, .011, 'team', 'lining', 1.4, 50), 1.5)
    for i in range(2): detail(rivet((s * .055, .150 + .035 * i, .90 - .085 * i), (s * .2, 1, .2), .020))
U.use('base', 'tab'); flag(('tab',), [(0, -.125, .955), (0, -.165, .84), (0, -.175, .62)], lambda t: .062 + .035 * t, 6, 4, .02, back=-1, point=.30, ink=1.1)
U.use('base', 'body'); leaf([(0, -.115, .985), (0, -.150, .945), (0, -.140, .89)], [.028, .044, 0], .5, (0, -1, 0), 0, 'metal', .7)

# ------------------------------------------------------------------ the rifle: local z to the muzzle, local x up
U.use('base', 'gun'); GM = frame((-.12, 0, 1.10), (0, -1, 0), (1, 0, 0)); G = lambda x, z, y=0: GM @ V((x, y, z)); GN = (1, 0, 0)
def bar(rows, pal, ink=1., n=8, p=2.6, smooth=25): return T(loft([[GM @ q for q in kr((cx, 0, z), rx, ry, ry, 0, n, pi / n, p)] for z, cx, rx, ry in rows], smooth=smooth), pal, ink)
keep(bar([(-.30, -.105, .085, .022), (-.285, -.10, .092, .030), (-.10, -.055, .055, .030), (.02, -.025, .042, .028), (.12, -.012, .045, .034)], 'wood', 1.2), 1.5); bar([(-.315, -.108, .096, .024), (-.285, -.102, .100, .034), (-.268, -.098, .092, .026)], 'metal', .8)
bar([(.08, 0, .050, .036), (.13, 0, .068, .046), (.40, 0, .064, .044), (.45, 0, .040, .032)], 'iron', 1.1); keep(bar([(.40, -.030, .046, .036), (.60, -.034, .050, .038), (.86, -.022, .036, .030), (.92, -.010, .022, .020)], 'wood', 1.1), 1.4)
keep(bar([(.40, .018, .036, .034), (1.26, .012, .028, .028)], 'steel', 1.1, 6), 1.6); keep(bar([(1.22, .012, .034, .034), (1.27, .012, .058, .056), (1.36, .012, .050, .048), (1.42, .012, .064, .062), (1.42, .012, .04, .04), (1.38, .012, .03, .03)], 'metal', 1.), 1.5)
for z in (.64, .88, 1.06): bar([(z - .025, .010, .030, .030), (z, .010, .053, .050), (z + .025, .010, .030, .030)], 'metal', .7, 6, 2., 0)
keep(leaf([G(-.050, 1.12), G(-.064, 1.24), G(-.056, 1.42), G(-.040, 1.68)], [.018, .034, .028, 0], .3, GN, 0, 'steel', 1.), 2)
leaf([G(-.03, .22), G(-.105, .27), G(-.19, .25), G(-.27, .17)], [.040, .058, .052, 0], .7, GN, 0, 'el', .9); leaf([G(-.04, .13), G(-.075, .15), G(-.10, .22), G(-.075, .33), G(-.04, .37)], [.010, .016, .018, .016, .010], .9, GN, 0, 'metal', .6)       # the frost cell, in an iron guard
leaf([G(-.05, .02), G(-.105, .06), G(-.10, .13), G(-.05, .15)], [.007, .009, .009, .007], .8, GN, 0, 'metal', .5)
bar([(.10, .118, .034, .030), (.13, .118, .040, .036), (.20, .118, .024, .022), (.34, .118, .024, .022), (.42, .118, .044, .040), (.42, .118, .03, .028)], 'own', .9, 6); T(ball(.030, G(.118, .425), (1, .3, 1), 6, 4), 'glow', 0)
for z in (.18, .34): leaf([G(.05, z), G(.11, z)], [.016, .012], .9, GN, 0, 'metal', .4)
U.use('base', 'bolt'); q0 = V((-.15, -.20, 1.115)); T(tube([q0, q0 + V((-.055, .005, -.005)), q0 + V((-.085, .02, -.045))], [.013, .013, .011], 6, 4), 'steel', .5); T(ball(.024, q0 + V((-.088, .022, -.052)), 1, 6, 4, 0), 'metal', .5)

# ------------------------------------------------------------------ worn: an arrow through the hat, a cracked shako, a bandaged arm
U.use('W_0', 'hat'); a, b = lean(V((-.36, .10, 1.94))), lean(V((.33, -.06, 1.99))); d = (b - a).normalized(); T(tube([a, b], [.010, .010], 5, 2), 'wood', .6); leaf([b - d * .02, b + d * .02, b + d * .09], [.02, .034, 0], .4, (0, -1, 0), 0, 'iron', .7)
for k in (0, 1): n = Matrix.Rotation(k * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([a + d * .10, a + d * .05, a - d * .04], [.004, .032, .024], .12, n, 0, 'fur', .5)
leaf([lean(SK.at(q, z, .014)) for q, z in ((.62, 2.03), (.80, 1.95), (.68, 1.90), (.86, 1.79))], [.020, .013, .012, 0], .4, SK.nrm(.7, 1.9), 0, 'ink', 0)
U.use('W_0', 'arm_L'); A, E = H['arm_L'], H['fore_L']; limb(A, E, [(.42, .072), (.46, .080), (.60, .078), (.72, .073), (.76, .066)], 'mark', 8, .6, .1, (1, 0, 0), 0)

# ------------------------------------------------------------------ the elements
def side(a, z=1.90): c = lean(SK.at(a, z)); u = (lean(SK.at(a, z + .06)) - lean(SK.at(a, z - .06))).normalized(); return frame(c, u, SK.nrm(a, z))
rim_ = [(lean(SK.at(a, 2.07, .02)), SK.nrm(a, 2.05) + V((0, 0, .5)), .85) for a in (.7, -.7, 1.7, -1.7, 2.7, -2.7)]
U.kit(crest={'at': (0, .03, 2.02), 'k': (1., 1.05, .92), 'bone': 'hat'}, shoulders=[{'at': H[b] + V((s * .03, .01, .10)), 's': s, 'bone': b, 'first': True, 'k': .85} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      weapon={'M': GM @ Matrix.Translation((.022, 0, .34)) @ Matrix.Diagonal((1.5, 4., .98, 1)), 'bone': 'gun', 'blade': False}, sign=[{'M': side(a) @ Matrix.Diagonal((.42, .5, .42, 1)), 'bone': 'hat', 'on': [sk]} for a in (-.82, .82)],
      rim={'points': rim_, 'bone': 'hat'}, back={'at': (0, .15, 1.28), 'k': .85}, feet={'k': .85})
for s in (-1, 1):       # its own element: ice grown out of the vents, a longer icicle for a bayonet
    U.use('E_Frost_0', 'hat'); c = lean(SK.at(s * 1.55, 1.92, .0)); shard(c, SK.nrm(s * 1.55, 1.9) + UP * .9, .17, .030, (0, -1, 0))
    U.use('E_Frost_1', 'hat')
    for a, z, L in ((1.55, 1.84, .15), (2.45, 1.92, .22)): shard(lean(SK.at(s * a, z, 0)), SK.nrm(s * a, 1.9) + UP * (.9 if z > 1.9 else .3), L, .030, (0, -1, 0))
U.use('E_Frost_1', 'gun')
for x, z, L in ((-.03, .70, .13), (-.03, .80, .19), (-.03, .92, .12), (-.02, 1.02, .16)): shard(G(x, z), (0, -.35, -1), L, .024, GN)
U.finish()
