"""Cinderfox, Ink Legend: a brush of fire with a fox running ahead of it. All legs, ears and tail: black stockings, a cream bib, a needle of a muzzle; the tail is
as big as the rest of him, sweeps up in one S and turns into his element. Bronze: one team cloth with copper hoops, nothing else."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_beastkin_ink import *
HD = V((0, -.54, 1.08))
U = InkUnit('cinderfox', {'body': (0, .16, .70), 'chest': (0, -.16, .74), 'neck': (0, -.35, .84), 'head': tuple(HD), 'jaw': (0, -.62, 1.01), 'ear_R': (-.085, -.50, 1.19), 'ear_L': (.085, -.50, 1.19),
    'tail': (0, .45, .77), 'tail2': (0, .72, .74), 'tail3': (0, .98, .90), 'fire': (0, 1.05, 1.17),
    'fleg_R': (-.12, -.28, .64), 'fleg_L': (.12, -.28, .64), 'fshin_R': (-.12, -.23, .345), 'fshin_L': (.12, -.23, .345), 'foot_R': (-.12, -.28, .085), 'foot_L': (.12, -.28, .085),
    'hleg_R': (-.125, .32, .66), 'hleg_L': (.125, .32, .66), 'hshin_R': (-.125, .50, .315), 'hshin_L': (.125, .50, .315), 'hfoot_R': (-.125, .42, .085), 'hfoot_L': (.125, .42, .085)})
U.palette(hide=('#cf9555', '#8f5838', '#3a2028'), own=('#f6ead0', '#b9a7b0', '#4a3a4c'), ownD=('#54404c', '#30222e', '#140e16'), cloth=('#f6ead0', '#c3a9a0', '#5a3a4c'))
H = U.H; SD = ((-1, '_R'), (1, '_L'))

# ------------------------------------------------------------------ body: a deep narrow chest, a waist drawn up
TR = Trunk([(.53, .75, .03, .03, .04, 0, 0), (.46, .74, .095, .10, .10, .01, 0), (.32, .73, .13, .14, .14, .012, 0), (.14, .755, .108, .108, .085, .012, .006), (-.04, .745, .12, .135, .15, .012, .012), (-.22, .745, .14, .165, .215, .012, .02), (-.36, .78, .115, .145, .175, .01, .02), (-.46, .81, .06, .08, .09, 0, 0)])
YW = along_y(('body', .08), ('chest', -.14))
U.use('base', 'body'); o = TR.skin('hide', 1.4, 12); paint(o, lambda c, n: 'own' if (c.z < .645 and n.z < -.35) or (c.y < -.36 and c.z < .80) else None); U.soft(o, YW)
U.use('base', 'chest'); nk = sweep([(0, -.24, .77, .115, .12, .12, .01, 0), (0, -.34, .85, .112, .115, .115, .012, 0), (0, -.44, .965, .092, .098, .092, .012, 0), (0, -.51, 1.07, .08, .085, .07)], 'hide', 1.2, 10); paint(nk, lambda c, n: 'own' if n.y < -.45 else None); joints(U, nk, ['chest', 'neck', 'head'], .07)
for x, y, z, L, w, d in ((0, -.455, .87, .30, .070, (0, -.12, -1)), (-.065, -.42, .86, .25, .058, (-.25, -.05, -1)), (.065, -.42, .86, .25, .058, (.25, -.05, -1)), (0, -.485, .955, .20, .066, (0, -.35, -1)), (-.06, -.46, .95, .19, .052, (-.35, -.2, -1)), (.06, -.46, .95, .19, .052, (.35, -.2, -1))):
    U.use('base', 'chest' if z < .9 else 'neck'); tuft((x, y, z), d, (0, .5, .1), L, w, (x * 5, -1, .1), 'own', .8)

for i, (y, z, L) in enumerate(((-.330, .980, .15), (-.385, 1.055, .16), (-.425, 1.135, .15))): U.use('base', 'neck'); tuft((0, y - .02, z - .02), (0, .80, .55), (0, .2, -.6), L, .040, XX, 'ownD', .7)       # a black mane down the nape

# ------------------------------------------------------------------ legs: russet shoulders and haunches running out into long black stockings
for s, sd in SD:
    a, k, f = H['fleg' + sd], H['fshin' + sd], H['foot' + sd]; x = a.x
    U.use('base', 'fleg' + sd); o = leg(U, ['fleg' + sd, 'fshin' + sd, 'foot' + sd], [(x * .80, -.24, .82, .03, .05, .05, 0), (x * .95, -.27, .74, .056, .085, .085, .012), (x, -.275, .64, .062, .092, .098, .014), (x, -.262, .52, .050, .070, .078, .012), (x, -.238, .40, .037, .046, .056, .008), (x, -.238, .33, .033, .038, .044, .006), (x, -.262, .20, .025, .029, .031, .006), (x, -.275, .115, .026, .030, .030, .004), (x, -.28, .05, .030, .034, .030, 0)], 'hide')
    paint(o, lambda c, n: 'ownD' if c.z < .43 + .10 * (n.y < -.3) - .06 * (n.y > .4) else None)
    tuft((x + s * .012, -.20, .43), (0, .7, -.6), (0, 0, -.4), .13, .032, (s, 0, 0), 'hide', .6)
    U.use('base', 'foot' + sd); paw(f, .050, .062, .115, 'ownD', 3, 'bone', cl=.030)
    a, k, f = H['hleg' + sd], H['hshin' + sd], H['hfoot' + sd]; x = a.x
    U.use('base', 'hleg' + sd); o = leg(U, ['hleg' + sd, 'hshin' + sd, 'hfoot' + sd], [(x * .70, .30, .84, .03, .06, .07, 0), (x * .95, .30, .77, .066, .115, .115, .012), (x * 1.05, .31, .665, .078, .135, .135, .014), (x * 1.03, .335, .555, .064, .125, .100, .016), (x, .385, .45, .044, .085, .062, .010), (x, .452, .365, .032, .050, .042, .006), (x, .492, .305, .029, .030, .040, .004), (x, .472, .23, .024, .026, .028, .004), (x, .438, .13, .025, .028, .028, .004), (x, .42, .05, .030, .034, .030, 0)], 'hide', .04)
    paint(o, lambda c, n: 'ownD' if c.z < .40 + .05 * (n.y < -.3) else None)
    fl = flank(o, s); stroke(fl, [(.235, .80), (.205, .70), (.215, .60), (.27, .505)], [.002, .010, .009, 0], s, 'ink', 6); stroke(fl, [(.43, .70), (.425, .60), (.40, .52)], [.001, .008, 0], s, 'ink', 5)
    tuft((x + s * .01, .50, .33), (0, .8, .5), (0, 0, .6), .085, .024, (s, 0, 0), 'ownD', .6)
    U.use('base', 'hfoot' + sd); paw(f, .048, .060, .115, 'ownD', 3, 'bone', cl=.030)

# ------------------------------------------------------------------ head: a needle with a mask, two sails for ears
with grown(HD, 1.16):
    U.use('base', 'head')
    hd = sweep([(0, -.435, 1.09, .06, .05, .06), (0, -.490, 1.098, .128, .098, .10, .004, 0), (0, -.570, 1.090, .154, .096, .098, .006, 0), (0, -.640, 1.060, .108, .084, .070, .010, 0), (0, -.700, 1.028, .060, .054, .046, .012, 0), (0, -.785, 1.000, .040, .038, .031, .010, 0), (0, -.855, .984, .024, .024, .019, .004, 0)], 'hide', 1.2, 12, 1.9, 32)
    paint(hd, lambda c, n: 'own' if c.z < 1.072 - .085 * sm(-.60, -.86, c.y) - .05 * (c.y > -.53) and n.z < .45 else None)
    T(ball(.027, (0, -.864, .992), (1.05, .8, .85), 7, 4, 0), 'ink', .5)
    leaf([(0, -.52, 1.198), (0, -.60, 1.196), (0, -.690, 1.092), (0, -.77, 1.050), (0, -.845, 1.014)], [.004, .034, .026, .017, .004], .36, (0, -.3, 1), 7, 'ownD', .4)
    for s in (-1, 1):
        eye(frame((s * .091, -.662, 1.088), (0, .25, 1), (s * .78, -.64, .25)), s, .058, .030, 'glow', 'hide', .019, .50)
        leaf([(s * .056, -.690, 1.040), (s * .048, -.74, 1.018), (s * .032, -.830, .994)], [.004, .012, .001], .4, (s, -.2, .6), 5, 'ownD', 0)       # the dark stroke from the eye down the muzzle
        leaf([(s * .088, -.640, .990), (s * .046, -.735, .975), (s * .022, -.850, .969)], [.001, .0085, .003], .6, (s, -.2, -.5), 5, 'ink', 0)          # the mouth
        for i, (dz, L, w, pal) in enumerate(((.050, .23, .050, 'hide'), (-.005, .27, .058, 'own'), (-.060, .22, .050, 'own'))): tuft((s * .118, -.560 + .012 * i, 1.075 + dz), (s * .60, .75, -.06 - .30 * i), (0, .4, .20), L, w, (s * .7, -.6, .15), pal, .9)
    U.use('base', 'jaw'); jw = sweep([(0, -.60, 1.000, .066, .018, .036), (0, -.69, .984, .042, .012, .028), (0, -.78, .972, .026, .008, .020), (0, -.838, .966, .012, .005, .010)], 'own', .8, 8); paint(jw, lambda c, n: 'ink' if n.z > .5 else None)
    U.use('base', 'head')
    for s in (-1, 1): spike((s * .020, -.822, .976), (s * .1, .1, -1), .040, .010, (0, -1, 0), 'bone', .3)
for s, sd in SD:
    U.use('base', 'ear' + sd); e = V((s * .100, -.50, 1.165)); d = V((s * .36, .16, 1)).normalized(); n = V((s * .55, -1, .15)).normalized(); o_ = V((s, .4, -.2)).normalized()
    keep(paint(leaf([e - d * .05, e + d * .07 + o_ * .010, e + d * .20 + o_ * .016, e + d * .385], [.060, .088, .066, 0], .34, n, 9, 'hide', 1.1, 40), lambda c, nn, e=e, d=d: 'ownD' if (c - e).dot(d) > .22 or nn.dot(n) < -.2 and (c - e).dot(d) > .05 else None), 2)
    leaf([e + n * .022 - d * .01, e + d * .08 + n * .026, e + d * .19 + n * .020, e + d * .32 + n * .008], [.034, .058, .040, 0], .16, n, 7, 'ink', 0); leaf([e + n * .030 + d * .0, e + d * .07 + n * .036 - o_ * .012, e + d * .21 + n * .026], [.022, .032, 0], .2, n, 6, 'own', 0)

# ------------------------------------------------------------------ the brush: one S, russet, black, then the element
U.use('base', 'tail')
P = spline([(0, .44, .775), (0, .57, .735), (0, .74, .735), (0, .90, .83), (0, 1.01, 1.00), (0, 1.050, 1.19)], 9); W = [.042, .060, .092, .132, .164, .178, .166, .136, .095]
tl = sweep([(*p, w * .92, w * 1.05, w * 1.05, .012, .012) for p, w in zip(P, W)], 'hide', 1.5, 10, 2.0, 34); paint(tl, lambda c, n: 'ownD' if c.z > .97 else None); U.chain(tl, 'tail', 'tail2', 'tail3', 'fire'); keep(tl, 1.5)
def on_tail(i, a, k=.8):
    d = (P[min(i + 1, 8)] - P[i - 1]).normalized(); x = V((1, 0, 0)); u = x.cross(d); return P[i] + (x * S(a) + u * C(a)) * W[i] * k, d, x * S(a) + u * C(a)
for i, a, L, w, pal, bn in ((3, 1.2, .24, .060, 'hide', 'tail2'), (3, -1.2, .24, .060, 'hide', 'tail2'), (4, 2.6, .26, .066, 'hide', 'tail2'), (4, .4, .26, .062, 'hide', 'tail2'), (4, -1.9, .25, .062, 'hide', 'tail2'), (5, 1.7, .27, .066, 'ownD', 'tail3'), (5, -.5, .24, .060, 'ownD', 'tail3'), (5, -1.8, .27, .066, 'ownD', 'tail3'), (5, 3.1, .28, .070, 'ownD', 'tail3'), (2, 1.6, .20, .046, 'hide', 'tail'), (2, -1.6, .20, .046, 'hide', 'tail'), (3, 3.1, .24, .060, 'hide', 'tail2'), (4, -.9, .25, .060, 'hide', 'tail2')):
    U.use('base', bn); p, d, r = on_tail(i, a); tuft(p, d + r * .55, d * .5 - r * .6, L, w, r, pal, .9)
U.use('base', 'fire'); F0 = H['fire']; up = V((0, .10, 1))
for a, L, w, o_ in ((0, .50, .105, .0), (.9, .38, .078, .085), (-.9, .40, .078, .085), (2.2, .42, .080, .085), (-2.2, .38, .080, .085), (3.14, .30, .075, .10)):
    r = V((S(a), -C(a), 0)); b = F0 + r * o_ - UP * .06; keep(leaf([b, b + up * L * .36 + r * L * .16, b + up * L * .68 + r * L * .10 + BK * L * .06, b + up * L + BK * L * .02 - r * L * .06], [w * .6, w, w * .6, 0], .40, r if o_ else XX, 7, 'el', 1., 60), 2)

# ------------------------------------------------------------------ the pack's cloth, copper hoops, a collar
hem = lambda u: .150 + .105 * abs(((u * 3 + .5) % 1) * 2 - 1) + .05 * S(u * pi)
CL = []
for s in (-1, 1):
    U.use('base', 'chest'); c = TR.drape(s, .275, -.345, hem, .024, 1.35, 6, 9, flare=.20, fold=.016, folds=3, out=.224); bands(c, (.76, .87, 'cloth')); U.soft(c, YW); keep(c, 5); CL.append(proxy(TR.drape(s, .275, -.345, .22, .044, 1.35, 6, 9, flare=.20, fold=0, out=.248)))
o = T(loft([[TR.at(mix(.285, -.355, i / 14), s * .02, .030 + o_) + V((s * x, 0, 0)) for x, o_ in ((-.020, 0), (0, .018), (.020, 0), (0, -.012))] for i in range(15)], smooth=30), 'metal', .7); U.soft(o, YW)
for y in (.282, -.352): U.soft(TR.band(y, .015, 'metal', .026, .012, -1.15, 1.15, 10), YW)
b = TR.band(-.375, .030, 'field', .012, .012, slope=.10); U.soft(b, YW)      # the breast strap under his bib
for i, (y, L) in enumerate(((.32, .13), (.38, .15), (.44, .12))): U.use('base', 'body'); tuft(TR.at(y, 0, -.01), (0, .9, .42), (0, .2, -.7), L, .036, XX, 'ownD', .6)
U.use('base', 'neck'); c0 = V((0, -.345, .865)); nd = V((0, -.55, .85)).normalized(); nu = V((0, .85, .55)).normalized(); rs = []
for i in range(20):
    a = 2 * pi * i / 20; r = XX * S(a) * .128 + nu * C(a) * .140; rr = r.normalized(); rs.append([c0 + r + nd * .030, c0 + r + rr * .022, c0 + r - nd * .030, c0 + r - rr * .02])
T(loft(rs, smooth=30, closed=True), 'metal', .9)
T(move(plate([(-.034, .02), (0, .05), (.034, .02), (.022, -.04), (0, -.075), (-.022, -.04)], .02, crown=.012, smooth=0), tuple(c0 - nu * .155 + V((0, -.012, -.035)))), 'metal', .7)

# ------------------------------------------------------------------ worn
U.use('W_0', 'chest'); arrow(TR.at(.02, .9, .02), (.55, .45, .75), 1.); U.use('W_0', 'hleg_L')
crack([(.36, .80), (.31, .74), (.33, .70), (.27, .64)], lambda y, z: V((.216, y, z)))

# ------------------------------------------------------------------ element kits
U.kit(crest=[{'at': HD + V((0, .035, .035)), 'k': .86}, {'at': (0, 1.04, 1.06), 'k': .95, 'rot': (-.7, 0, 0), 'bone': 'fire'}],
      shoulders=[{'at': (s * .150, -.275, .860), 's': s, 'k': .66, 'bone': 'chest'} for s in (-1, 1)] + [{'at': (s * .15, .33, .83), 's': s, 'k': .62, 'bone': 'body', 'first': False} for s in (-1, 1)],
      sign=[{'M': side((s * .30, -.035, .72), s) @ Matrix.Diagonal((.48, .48, .48, 1)), 'bone': 'chest', 'on': [CL[(s + 1) // 2]]} for s in (-1, 1)],
      back={'at': (0, .10, .85), 'k': .74, 'bone': 'body'}, feet={'k': .95})
if 'Fire' in ELS:       # his own fire: the brush burns higher with every step
    for lv, q in ((0, ((.02, .10, .30, .05), (-.05, .16, .26, .045))), (1, ((.10, .05, .40, .06), (-.11, .02, .36, .055), (0, -.10, .38, .06)))):
        U.use('E_Fire_%d' % lv, 'fire')
        for x, y, L, w in q: flame(F0 + V((x, y, .04)), (x * 2, .2, 1), (0, 1, .2), L, w, XX, 'el')
U.finish(light=2500)
