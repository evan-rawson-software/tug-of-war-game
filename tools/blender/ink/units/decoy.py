"""Decoy, Ink Legend: a grinning mask between two tall mirrors: a jointed stage dummy with a wasp's waist, a target on its breast, a ruff, slashed sleeves and a
fool's cap; half the mask is enamel, half is looking-glass with the one true lamp behind it. Silver: pointed frames, a long cloak."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_automata_ink import *
U = InkUnit('decoy', {'cape': (0, .20, 1.52), 'cape2': (0, .36, .98), 'plume': (0, .06, 2.12), 'plume2': (0, .27, 2.33), 'arm_R': (-.40, 0, 1.47), 'arm_L': (.40, 0, 1.47), 'leg_R': (-.17, 0, .76), 'leg_L': (.17, 0, .76), 'mark': (0, -.26, 1.29), 'key': (0, .44, 1.28)})
U.palette(own=('#6f5a9a', '#43336b', '#1c1430'), ownD=('#c6ccda', '#8b90a8', '#454360'), iron=('#62667e', '#393a50', '#17151f'))
H = {k: V(v) for k, v in U.H.items()}
FY = {-1: -.38, 1: .38}

# ------------------------------------------------------------------ the doublet: broad at the breast, nothing at the waist
U.use('base', 'chest')
B = Hull([(.985, .115, .100, .105, 0, 0), (1.05, .135, .120, .12, .01, 0), (1.18, .215, .175, .165, .03, -.005), (1.33, .305, .215, .20, .05, -.01), (1.46, .305, .19, .19, .035, 0), (1.55, .20, .13, .14, .01, .01), (1.60, .10, .085, .09, 0, .01)], p=2.2, n=18)
br = B.body(ENAMEL, 1.4)
for s in (-1, 1):       # plum gores up from the waist, silver piping, buttons
    B.plate(s * .62, s * 1.75, lambda q: 1.40 - .10 * abs(q) - .06 * (q * s), .995, .006, 'own', 'own', .5, 5, 3, .010); P = [(s * .62, 1.0), (s * .60, 1.18), (s * .82, 1.36), (s * 1.05, 1.425), (s * 1.40, 1.37)]; rail([B.at(a, z, .012) for a, z in P], [B.nrm(a, z) for a, z in P], .014, .016, 'metal', .5)
    B.plate(s * 2.2, s * (pi - .02), 1.40, lambda q: 1.0, .006, 'own', 'own', .5, 4, 3, .010)
for z in (1.045, 1.105): detail(rivet(B.at(0, z, .004), B.nrm(0, z), .020))
U.use('base', 'mark'); TM = frame((0, B.at(0, 1.30).y - .004, 1.295), (0, -.12, 1), (0, -1, -.12))       # the target
def disc(r0, r1, y, pal, ink, n=14): return T(loft([[TM @ V((S(2 * pi * i / n) * r, yy, C(2 * pi * i / n) * r)) for i in range(n)] for r, yy in ((r0, .05), (r0, y), (r1, y - .006), (r1, .04))], closed=True, smooth=0), pal, ink)
disc(.172, .118, -.020, 'mark', 1.1); disc(.122, .072, -.012, 'ink', 0); disc(.080, .034, -.020, 'mark', .4); T(loft([[TM @ V((S(2 * pi * i / 8) * r, y, C(2 * pi * i / 8) * r)) for i in range(8)] for r, y in ((.040, .03), (.040, -.018), (.020, -.040), (.001, -.045))], smooth=0), 'glow', .3)
for i in range(4): a = pi / 4 + i * pi / 2; d = TM.to_3x3() @ V((S(a), 0, C(a))); c = TM @ V((S(a) * .165, -.022, C(a) * .165)); leaf([c - d * .02, c + d * .02, c + d * .075], [.020, .024, 0], .5, (0, -1, 0), 0, 'metal', .6)
U.use('base', 'chest'); block(frame((0, .24, 1.28), (0, 1, 0), (0, 0, 1)), [(-.08, .12, .13, .13), (.13, .06, .06, .06), (.18, .05, .05, .05)], 'iron', .7, 2., 8, 0)
U.use('base', 'key'); key(frame((0, .43, 1.28), (0, 1, 0), (0, 0, 1)) @ Matrix.Rotation(.45, 4, 'Z'), 1.15, 'metal', 1.)
# the ruff
U.use('base', 'chest'); T(loft([kr((0, .0, 1.54), .075, .07, .075, 0, 8), kr((0, -.02, 1.72), .06, .06, .065, 0, 8)]), 'ink', .5)
rs = []
for k, z, lift in ((.45, 1.615, 0), (1., 1.640, .030), (.5, 1.585, 0)): rs.append([V((S(2 * pi * i / 28) * (.105 + (.135 + .030 * (i % 2)) * k) * 1.05, -C(2 * pi * i / 28) * (.105 + (.135 + .030 * (i % 2)) * k) * .92, z + lift * (1 if i % 2 else -1) - .035 * k * C(2 * pi * i / 28))) for i in range(28)])
keep(T(loft(rs, smooth=0), 'plate', 1.1), 1.8)

# ------------------------------------------------------------------ the head and the mask
U.use('base', 'head')
HD = Hull([(1.70, .06, .07, .08, 0, -.02), (1.76, .115, .12, .13, 0, -.02), (1.90, .150, .145, .165, 0, -.01), (2.02, .135, .13, .15, 0, .0), (2.10, .07, .07, .08, 0, .01)], p=2.1, n=14); HD.body('own', 1.)
CP = Hull([(1.94, .165, .165, .180, .02, -.005), (2.03, .158, .160, .172, .02, 0), (2.13, .115, .11, .125, .02, .01), (2.19, .05, .05, .06, 0, .02)], p=2.1, n=16)
CP.body(ENAMEL, 1.2, zs=[2.015, 2.06, 2.13, 2.19]); CP.edge(0, 2 * pi, lambda q: 2.022 + .028 * math.cos((q + 1) * pi * 6) , .010, .026, .022, 'metal', .8, 24, closed=True)
CP.plate(1.7, 2 * pi - 1.7, 2.03, lambda q: 1.80 - .05 * (1 - abs(q)), -.004, ENAMEL, 'ink', 1., 6, 2, .012, .02)
def bell(p, r, d=(0, 0, -1)): d = V(d).normalized(); T(ball(r, p, (1, 1, 1.1), 7, 5, 0), 'metal', .8); leaf([p - d * r * .2, p + d * r * .95], [r * .9, r * .5], .30, (0, -1, 0), 0, 'ink', 0)
for s in (-1, 1):
    pts = [(s * .06, .01, 2.10), (s * .17, .02, 2.26), (s * .31, .03, 2.27), (s * .40, .035, 2.12)]; o = keep(T(tube(pts, [.078, .074, .050, .018], 7, 8, flat=.85, smooth=0), ENAMEL if s < 0 else 'own', 1.2), 1.5); bell(V((s * .408, .035, 2.075)), .040)
U.use('base', 'plume'); o = T(tube([(0, .04, 2.10), (0, .10, 2.27), (0, .27, 2.36), (0, .46, 2.27), (0, .56, 2.07)], [.075, .082, .072, .050, .016], 7, 11, flat=.9, smooth=0), ENAMEL, 1.2); U.chain(keep(o, 1.5), 'plume', 'plume2', axis=(0, 1, 0)); U.use('base', 'plume2'); bell(V((0, .572, 2.02)), .043)
U.use('base', 'mask')
MK = Hull([(1.655, .012, .03, .03, .0, -.155), (1.70, .070, .085, .05, .010, -.125), (1.78, .128, .135, .06, .016, -.105), (1.88, .158, .150, .06, .018, -.095), (1.98, .160, .140, .06, .012, -.09), (2.055, .125, .105, .05, .0, -.09)], p=2.05, n=14)
top = lambda q: 2.045 - .05 * abs(q) ** 2
for s, pal in ((-1, 'plate'), (1, 'ownD')): keep(MK.plate(0, s * 1.42, lambda q, s=s: 2.045 - .035 * ((q * s + 1) / 2) ** 2, lambda q, s=s: 1.655 + .13 * ((q * s + 1) / 2) ** 1.6, .010, pal, 'ink', 1.1, 6, 6, .014, 0., 45), 1.6)
rail([MK.at(0, z, .012) for z in (2.045, 1.99, 1.945)], [(0, -1, 0)] * 3, .012, .014, 'metal', .4, ws=[1, 1.2, .3])
m = lambda a, z, o=.016: MK.at(a, z, o)
leaf([m(0, 1.955), m(0, 1.905, .030), m(0, 1.845, .050), m(0, 1.828, .012)], [.012, .018, .026, .006], .8, (0, -1, 0), 0, 'plate', .5)      # nose
leaf([m(-.86, 1.815), m(-.45, 1.768), m(0, 1.752), m(.45, 1.768), m(.86, 1.815)], [.0, .030, .036, .030, 0], .16, (0, -1, -.05), 9, 'ink', 0, 40); leaf([m(-.62, 1.796, .021), m(-.32, 1.773, .023), m(0, 1.765, .023), m(.32, 1.773, .023), m(.62, 1.796, .021)], [0, .012, .015, .012, 0], .2, (0, -1, -.05), 7, 'glow', 0, 40)      # the grin
for x in (-.30, -.10, .10, .30): leaf([m(x, 1.79, .028), m(x * 1.0, 1.745, .028)], [.0045, .0035], .3, (0, -1, 0), 0, 'ink', 0)
for s in (-1, 1): leaf([m(s * .84, 1.80), m(s * .97, 1.835), m(s * .92, 1.86)], [.007, .012, 0], .3, (s * .6, -1, 0), 0, 'ink', 0)
leaf([m(-.92, 1.888), m(-.72, 1.925), m(-.48, 1.930), m(-.24, 1.893)], [.0, .017, .018, 0], .3, (-.4, -1, 0), 7, 'ink', 0, 40)       # one eye shut and smiling, a painted tear
leaf([m(-.98, 1.965), m(-.62, 2.003), m(-.26, 1.965)], [0, .013, 0], .3, (-.4, -1, .1), 0, 'ink', 0); leaf([m(-.58, 1.878), m(-.58, 1.845), m(-.57, 1.80)], [0, .019, 0], .3, (-.4, -1, 0), 0, ENAMEL, 0)
lamp(frame(m(.56, 1.912, .012), (0, 0, 1), V((S(.56) * .9, -1, 0))), .058, None, 'metal', 9, ink=.6); leaf([m(.18, 1.965, .02), m(.55, 1.99, .035), m(1.05, 2.035, .035), m(1.3, 2.10, .04)], [.012, .024, .018, 0], .6, (.5, -1, .2), 0, 'metal', .7)
for z0, z1 in ((1.80, 1.98), (1.76, 1.90)): leaf([m(1.02 if z0 > 1.78 else 1.12, z0, .012), m(1.12 if z0 > 1.78 else 1.20, z1, .012)], [.010 if z0 > 1.78 else .005] * 2, .2, (.8, -1, 0), 0, 'mark', 0)

# ------------------------------------------------------------------ sleeves, arms, the mirrors
YAW = .74
OUT = [(0, .735), (.150, .560), (.275, .420), (.315, .10), (.235, -.36), (0, -.80), (-.235, -.36), (-.315, .10), (-.275, .420), (-.150, .560)]
MIR = {}
for s, sd in ((-1, '_R'), (1, '_L')):
    A, E, W = H['arm' + sd], H['fore' + sd], H['hand' + sd]
    U.use('base', 'arm' + sd); T(ball(.085, A, 1, 7, 5), 'ink', .4); d = (E - A + V((s * .02, 0, 0))).normalized(); PM = frame(A - d * .10 + V((0, 0, .02)), d, (s * .3, -1, 0)); n = 24
    rs = [[PM @ V((S(2 * pi * i / n) * r * k, -C(2 * pi * i / n) * r * k, z)) for i in range(n) for k in ((1.0 if i % 2 else .84),)] for r, z in ((.05, -.045), (.150, .015), (.195, .10), (.180, .19), (.105, .262), (.060, .27))]
    keep(T(loft(rs, smooth=20), ENAMEL, 1.3, back=('own', lambda p: p.index < 5 * 24 and (p.index % 24) % 6 in (4, 5, 3))), 1.6); PH = Hull([(.0, .07, .07, .07), (.4, .07, .07, .07)], PM, 2., 10); PH.band(.268, .022, .022, .020, 'metal', .7, 10)
    rod(A + d * .12, E, .036)
    U.use('base', 'fore' + sd); T(ball(.060, E, 1, 7, 5), 'ink', .4); cog(frame(E + V((s * .055, .0, 0)), (s, 0, 0), (0, 0, 1)), .088, 8, .017, 'metal', .7); f = (W - E).normalized(); L = (W - E).length
    limb(E, W, [(.08, .040), (.20, .075), (.26, .088), (.22, .05)], 'plate', 10, .8, .1, (s, 0, .2), 0); limb(E, W, [(.16, .055), (.50, .062), (.92, .046)], 'own', 8, 1., .2, (s, 0, .2))
    nn = V((s * S(YAW), -C(YAW), 0)); MM = frame(W + nn * .13 + V((0, 0, .0)), (0, 0, 1), nn); MIR[s] = MM; G = lambda x, z, y=0.: MM @ V((x, y, z)); N3 = MM.to_3x3()
    U.use('base', 'hand' + sd); fist(grip_frame(W, (0, 0, 1), E), s, 'plate', 1.0, .031, 3)
    U.use('base', 'weapon' + sd)
    T(tube([W + V((0, 0, -.17)), W, W + V((0, 0, .17))], [.020, .020, .020], 6, 3), 'iron', .6)
    for zz in (-.16, .16): T(tube([W + V((0, 0, zz)), W + nn * .11 + V((0, 0, zz))], [.020, .024], 5, 2), 'iron', .5)
    rs = [[G(x * k, z * k, y) for x, z in OUT] for k, y in ((1.0, -.012), (.98, .030), (.55, .062), (.01, .072))]; keep(T(loft(rs, (False, False), smooth=20), ENAMEL, 1.4), 1.5)       # the back: painted enamel
    def glass(u, v): z = mix(.735, -.80, v); zz = [(-.80, 0), (-.36, .235), (.10, .315), (.420, .275), (.560, .150), (.735, 0)]; w = next(mix(a[1], b[1], (z - a[0]) / (b[0] - a[0])) for a, b in zip(zz, zz[1:]) if z <= b[0] + 1e-6); a = u * 2 - 1; return G(a * w * .97, z * .985, -.012 - .040 * (1 - abs(a)) * min(1, w / .2))
    gl = keep(sheet(glass, 4, 9, .010, 'ownD', 'ownD', 0, 12, ref=W), 1.4); MIR[s, 'g'] = gl
    for x0, w in ((-.125, .030), (-.055, .012)): leaf([G(x0 - .055, -.27, -.052), G(x0, .0, -.052 + .012), G(x0 + .075, .36, -.050)], [w * .25, w, w * .2], .12, nn, 0, 'mark', 0)
    rail([G(x, z, -.012) for x, z in OUT], [nn] * 10, .040, .046, 'metal', 1.3, closed=True, ws=[1.25, 1., 1.15, 1., 1., 1.35, 1., 1., 1.15, 1.])
    for t in (-1, 1):       # horns at its top and points at its shoulders
        leaf([G(t * .02, .72, -.02), G(t * .11, .79, -.02), G(t * .145, .90, -.01), G(t * .075, 1.00, 0)], [.040, .040, .028, 0], .6, nn, 6, 'metal', .9, 40); leaf([G(t * .27, .40, -.02), G(t * .345, .47, -.02), G(t * .385, .60, .0)], [.050, .042, 0], .6, nn, 0, 'metal', .9)
    T(ball(.036, G(0, .85, -.02), 1, 6, 4, 0), 'glow', .5); leaf([G(0, -.74, -.02), G(0, -.84, -.02), G(0, -1.00, 0)], [.050, .046, 0], .8, nn, 0, 'metal', 1.)
    # the flash that covers the glass in its ability: modelled 1.2 in front, where the clip fetches it from
    U.use('base', 'shine' + sd); BK_ = V((0, -1.2, 0)); T(loft([[G(x * k, z * k, y) + BK_ for x, z in OUT] for k, y in ((.93, -.070), (.93, -.082))], smooth=0), 'glow', 0); F.new[-1]['free'] = .8
    for i in range(10): x, z = OUT[i]; d = N3 @ V((x * 1.5, 0, z)).normalized(); q = G(x * .95, z * .95, -.075) + BK_; leaf([q - d * .05, q + d * .02, q + d * (.26 if i % 2 == 0 else .16)], [.05, .042, 0], .2, nn, 0, 'el', 0)

# ------------------------------------------------------------------ the waist joint, a peplum in points, legs in hose, long curling shoes
U.use('base', 'body'); T(loft([kr((0, 0, .72), .14, .12, .12, 0, 10), kr((0, 0, .80), .185, .15, .155, 0, 10), kr((0, 0, .90), .14, .12, .125, 0, 10), kr((0, 0, 1.03), .085, .08, .08, 0, 10)]), 'ink', .8)
Hull([(.93, .115, .105, .11), (1.0, .105, .10, .10)], n=12, p=2.).band(.955, .032, .026, .008, 'metal', .9, 12)
def pep(u, v): a = u * 2 * pi; q = abs(((u * 9) % 1) * 2 - 1); r = 1 + .95 * v ** .7; return V((S(a) * .125 * r, -C(a) * .115 * r, .945 - (.13 + .11 * (1 - q)) * v))
keep(sheet(pep, 36, 2, .011, ENAMEL, 'own', 1.1, 30, True), 1.7)
for s, sd in ((-1, '_R'), (1, '_L')):
    L_, K, FT = H['leg' + sd], H['shin' + sd], H['foot' + sd]; y = FY[s] * .6; hose = ('own', ENAMEL)[s > 0]; other = (ENAMEL, 'own')[s > 0]; f = V((S(y), -C(y), 0)); lp = K.lerp
    U.use('base', 'leg' + sd); T(loft([kr(L_ + V((0, 0, .05)), .07, .08, .08, 0, 12, y), kr(L_.lerp(K, .20), .098, .105, .105, .016, 12, y), kr(L_.lerp(K, .62), .076, .082, .084, .016, 12, y), kr(K + V((0, 0, .03)), .056, .060, .06, 0, 12, y)], smooth=45), hose, 1.1)
    o = F.new[-1]
    U.use('base', 'shin' + sd); T(ball(.058, K, 1, 7, 5), 'ink', .4); leaf([K + f * .055 + V((0, 0, .10)), K + f * .092 + V((0, 0, .015)), K + f * .072 + V((0, 0, -.085))], [0, .062, 0], .7, f, 0, 'metal', .9)
    T(loft([kr(lp(FT, .10), .052, .054, .058, .010, 12, y), kr(lp(FT, .40), .066, .064, .086, .014, 12, y), kr(lp(FT, .80), .050, .050, .056, .012, 12, y), kr(lp(FT, 1.05), .046, .05, .05, 0, 12, y)], smooth=45), 'plate', 1.1)
    for zt in (.30, .62): P = [lp(FT, zt) + (Matrix.Rotation(a, 3, 'Z') @ f) * (.074 if zt < .5 else .062) + UP * (.022 * abs(a)) for a in (-1.4, -.7, 0, .7, 1.4)]; rail(P, [Matrix.Rotation(a, 3, 'Z') @ f for a in (-1.4, -.7, 0, .7, 1.4)], .014, .010, other, .3)
    U.use('base', 'foot' + sd); X = V((C(y), S(y), 0)); b = V((FT.x, FT.y, 0)); rs = []
    for d, w, z0, hh in ((-.105, .022, 0, .05), (-.085, .045, 0, .10), (-.01, .054, 0, .125), (.08, .058, 0, .085), (.18, .052, 0, .065), (.27, .036, .006, .055), (.345, .022, .035, .042), (.385, .013, .085, .028), (.375, .004, .135, .012)): c = b + f * d + UP * z0; rs.append([c - X * w, c - X * w * .9 + UP * hh * .55, c + UP * hh, c + X * w * .9 + UP * hh * .55, c + X * w])
    keep(T(loft(rs, smooth=35), other, 1.2), 1.4); bell(b + f * .368 + UP * .160, .024)
    leaf([b + f * .02 + UP * .118, b + f * .085 + UP * .10, b + f * .15 + UP * .075], [.030, .045, 0], .5, (f * .5 + UP), 0, 'metal', .7)

# ------------------------------------------------------------------ the cloak, the tabard
U.use('base', 'chest'); U.chain(cape([(0, .175, 1.555), (0, .315, 1.26), (0, .40, .90), (0, .46, .55), (0, .56, .20)], lambda t: .25 + .27 * t + .03 * S(t * pi), 5., .085, 22, 11, twist=0, wrap=.10), 'cape', 'cape2')
for s in (-1, 1): T(ball(.034, (s * .235, .165, 1.555), (1, .7, 1), 6, 4, 0), 'metal', .6)
U.use('base', 'tab'); flag(('tab',), [(0, -.145, .945), (0, -.235, .78), (0, -.255, .60), (0, -.27, .40)], lambda t: .070 + .055 * t, 8, 5, .025, back=-1, point=.30, ink=1.2)

# ------------------------------------------------------------------ worn: a cracked glass, a cracked mask, a patch on the breast
U.use('W_0', 'weapon_L'); g = MIR[1]; star_ = [(.05, .12)]
for pts in ([(.05, .12), (.12, .22), (.10, .30), (.20, .40)], [(.05, .12), (-.06, .16), (-.12, .10), (-.23, .14)], [(.05, .12), (.10, .0), (.06, -.10), (.10, -.26)], [(.05, .12), (.18, .10), (.28, .04)]): leaf([g @ V((x, -.056 + .10 * abs(x), z)) for x, z in pts], [.016, .011, .009, 0][-len(pts):], .5, g.to_3x3() @ V((0, -1, 0)), 0, 'ink', 0)
U.use('W_0', 'mask'); leaf([m(-.30, 2.03, .020), m(-.42, 1.985, .020), m(-.30, 1.955, .022), m(-.40, 1.905, .020)], [.012, .009, .008, 0], .4, (-.3, -1, 0), 0, 'ink', 0)
U.use('W_0', 'weapon_R'); g = MIR[-1]; p = g @ V((-.10, -.03, -.14)); d = (g.to_3x3() @ V((-.25, -1, .35))).normalized(); T(tube([p - d * .03, p + d * .30], [.010, .010], 5, 2), 'wood', .6)
for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .19, p + d * .24, p + d * .33], [.004, .030, .022], .12, n, 0, 'fur', .5)

# ------------------------------------------------------------------ the elements: its sign shows in the glass
U.kit(crest={'at': (0, .015, 2.10), 'k': (1.1, 1.1, 1.1)}, shoulders=[{'at': H[b] + V((s * .07, .02, .10)), 's': s, 'bone': b, 'first': True, 'k': .85} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      weapon=[{'M': MIR[s] @ Matrix.Translation((s * .115, -.045, -.660)) @ Matrix.Rotation(s * .345, 4, 'Y') @ Matrix.Diagonal((s * 1.6, 1.9, .70, 1)), 'bone': 'weapon' + sd, 'blade': False} for s, sd in ((-1, '_R'), (1, '_L'))],
      sign=[{'M': MIR[s] @ Matrix.Translation((.02, -.068, .02)) @ Matrix.Diagonal((.85, 1, .85, 1)), 'bone': 'weapon' + sd} for s, sd in ((-1, '_R'), (1, '_L'))],
      back={'at': (0, .24, 1.46), 'k': 1.08}, feet={'k': .95})
for s, sd in ((-1, '_R'), (1, '_L')):       # its own: shadow climbs out of the glass
    g = MIR[s]; q = lambda x, z, y=-.05: g @ V((x, y, z)); nn = g.to_3x3() @ V((0, -1, 0))
    U.use('E_Shadow_1', 'weapon' + sd); hook([q(s * .06, -.62), q(s * .16, -.40), q(s * .10, -.16), q(s * .22, .02)], .034, nn, 7)
    U.use('E_Shadow_2', 'weapon' + sd); hook([q(s * .20, .30), q(s * .40, .52), q(s * .52, .78, 0), q(s * .38, 1.0, .04)], .055, nn, 8); hook([q(s * .28, .05), q(s * .47, .16), q(s * .60, .36, 0), q(s * .58, .58, .04)], .045, nn, 8); hook([q(-s * .15, .50), q(-s * .22, .72), q(-s * .16, .92, 0), q(-s * .02, .98, .04)], .040, nn, 7)
U.finish()
