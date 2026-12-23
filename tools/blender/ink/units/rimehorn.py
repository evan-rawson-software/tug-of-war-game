"""Rimehorn, Ink Legend: a snowdrift with horns wider than itself. A mountain of a hump under a curtain of pale wool in great pointed locks, a small black face
slung low before it, two horns that run out, forward and up into points of his element. Gold: a gold-edged caparison, a gold brow, a war standard behind the hump."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_beastkin_ink import *
U = InkUnit('rimehorn', {'head': (0, -1.10, 1.50), 'weapon': (0, -1.10, 1.76), 'crys': (0, -.30, 2.12), 'post': (0, .70, 1.86), 'pflag': (0, .74, 2.60), 'beard': (0, -1.24, 1.16), 'jaw': (0, -1.22, 1.24)})
U.palette(own=('#ebe7f0', '#a79fba', '#4a4260'), ownD=('#4a4056', '#2b2436', '#120e18'), hide=('#9d95b0', '#645b7a', '#2a2438'), bone=('#f3e6c4', '#b89f86', '#564452'))
H = U.H; SD = ((-1, '_R'), (1, '_L'))

# ------------------------------------------------------------------ body
TR = Trunk([(1.24, 1.44, .10, .08, .14, 0, 0), (1.12, 1.44, .33, .30, .30, .02, 0), (.80, 1.44, .49, .42, .42, .035, 0), (.40, 1.46, .52, .46, .46, .04, 0), (.02, 1.50, .54, .56, .48, .05, 0), (-.34, 1.54, .55, .68, .52, .06, 0), (-.66, 1.52, .47, .58, .48, .05, 0), (-.92, 1.49, .33, .38, .38, .03, 0), (-1.06, 1.47, .15, .18, .2, 0, 0)])
YW = along_y(('body', .22), ('chest', -.12))
U.use('base', 'body'); o = TR.skin('own', 1.5, 14, m=11); paint(o, lambda c, n: 'ink' if c.z < 1.30 else 'hide' if c.z < 1.46 else None); U.soft(o, YW)
U.use('base', 'chest'); nk = sweep([(0, -.62, 1.54, .42, .40, .42, .03, 0), (0, -.86, 1.54, .37, .33, .38, .03, 0), (0, -1.06, 1.53, .29, .24, .30, .02, 0), (0, -1.16, 1.52, .20, .15, .2)], 'own', 1.2, 12); paint(nk, lambda c, n: 'hide' if n.z < -.2 else None); joints(U, nk, ['chest', 'neck', 'head'], .12)
def lock(p, q, e, w, pal, nrm, ink=1.): return keep(leaf([p, q, V(q).lerp(V(e), .55) + (V(e) - V(p)) * .03, e], [w * .22, w, w * .74, 0], .34, nrm, 6, pal, ink, 60), 1.4)
for s, sd in SD:
    for i in range(8):                       # the long curtain, longest under the shoulder
        y = .98 - .235 * i; bn = 'woolb' + sd if y > .2 else 'wool' + sd; L = (.74, .80, .84, .90, .98, 1.02, .98, .88)[i]; j = i % 2; U.use('base', bn)
        x0 = TR.at(y, s * 1.35)[0]; lock((x0 * .94, y, 1.56), (x0 + s * (.085 - .035 * j), y + .02, 1.26), (x0 * 1.0 + s * .02, y + .10, 1.56 - L - .05 * j), .165, ('own', 'hide')[j], (s, .10, .12), 1.1)
    for i in range(4):                       # the shorter ones over the shoulder, in front of the cloth
        y = -.02 - .215 * i; U.use('base', 'chest'); a = 1.0 + .05 * i; p = TR.at(y, s * a, -.02); lock(p, TR.at(y - .02, s * 1.55, .085), V((p.x + s * .10, y + .09, 1.05 + .03 * i)), .150, ('own', 'own')[i % 2], (s, -.1, .25), 1.1)
    for i in range(3):                       # the neck's ruff, swept back
        U.use('base', 'neck'); lock((s * (.30 - .03 * i), -.86 - .10 * i, 1.66), (s * (.40 - .04 * i), -.90 - .09 * i, 1.38), (s * (.33 - .07 * i), -.80 - .07 * i, .84 + .06 * i), .125, ('own', 'hide', 'own')[i], (s, -.5, .1))
for i, (x, y, L) in enumerate(((0, -.98, .72), (-.17, -.92, .64), (.17, -.92, .64))): U.use('base', 'chest'); lock((x, y, 1.26), (x * 1.1, y - .13, 1.06), (x * .8, y + .02, 1.26 - L), .14, ('own', 'hide', 'hide')[i], (x, -1, .1))
for i, (y, L, w) in enumerate(((-.86, .34, .15), (-.62, .44, .19), (-.34, .48, .20), (-.04, .40, .18))):   # the crown of the hump
    U.use('base', 'chest')
    for s in (-1, 1): p = TR.at(y, s * .28, -.03); tuft(p, (s * .30, .80, .62), (0, .2, -.7), L, w * .78, (s * .8, -.2, .7), 'own', .9, root=.3)

# ------------------------------------------------------------------ legs: black pillars that come out of the wool, feathered over the hoof, a gold hoop on each
for s, sd in SD:
    for th, sh, ft, k, hb in (('fleg', 'fshin', 'foot', 1., 0.), ('hleg', 'hshin', 'hfoot', 1.04, .16)):
        b = [q + sd for q in (th, sh, ft)]; a, m, f = (H[q] for q in b); x = a.x; up = a.z
        U.use('base', b[0]); o = leg(U, b, [(x * .72, a.y, up + .28, .12, .16, .18, 0), (x * .96, a.y, up + .10, .19 * k, .24 * k, .24 * k, .02), (x, a.y + .01, up - .14, .185 * k, .24 * k, .21 * k, .03), (x, mix(a.y, m.y, .62), up - .34, .150, .19, .17, .025), (x, m.y - .01, m.z + .06, .118, .135, .135, .02), (x, m.y, m.z - .04, .105, .120, .125, .02), (x, mix(m.y, f.y, .55), .36, .086, .092, .10, .016), (x, f.y, .23, .098, .105, .105, .012), (x, f.y, .15, .10, .11, .10, 0)], 'ownD', .07, 10, 1.2)
        U.use('base', b[2])
        for j in range(5):
            q = 2 * pi * (j + .5) / 5; d = V((S(q), -C(q), 0)); t_ = leaf([V((x, f.y, .34)) + d * .075, V((x, f.y, .20)) + d * .165, V((x, f.y, .055)) + d * .175], [.06, .088, 0], .4, d, 4, 'own' if j % 2 == 0 else 'hide', .8, 60)
            if j in (1, 2, 3): detail(t_)
        hoof(f, .115, .135, .20, 'ink', .8)
        U.use('base', b[1]); c = V((x, mix(m.y, f.y, .45), .415)); T(loft([kr(c + UP * z, r, r * 1.05, r * 1.1, .012, 10) for z, r in ((-.045, .098), (-.035, .118), (.035, .124), (.045, .102))], smooth=30), 'metal', .8)
U.use('base', 'tail'); T(tube([(0, 1.18, 1.52), (0, 1.27, 1.40), H['tail2'] + V((0, .03, 0))], [.05, .045, .04], 7, 5), 'ownD', .8)
U.use('base', 'tail2')
for x, L in ((0, .62), (-.05, .50), (.05, .50)): lock(H['tail2'] + V((x * .4, .02, .10)), H['tail2'] + V((x * 1.6, .07, -.16)), H['tail2'] + V((x * 1.2, .05, -L)), .075, 'own' if x == 0 else 'hide', (x * 8, 1, 0), .8)

# ------------------------------------------------------------------ the head: a small black wedge under a gold brow
U.use('base', 'head')
hd = sweep([(0, -.98, 1.62, .18, .14, .16), (0, -1.10, 1.64, .262, .19, .21, .01, 0), (0, -1.27, 1.545, .238, .165, .20, .024, 0), (0, -1.45, 1.375, .165, .125, .15, .026, .01), (0, -1.60, 1.235, .152, .110, .13, .018, .01), (0, -1.72, 1.13, .180, .112, .115, .01, 0), (0, -1.80, 1.055, .125, .075, .085)], 'ownD', 1.3, 12, 2.4, 32)
paint(hd, lambda c, n: 'hide' if (c - V((0, -1.60, 1.235))).dot(V((0, -.74, -.67))) > -.03 else None)
for s in (-1, 1):
    eye(frame((s * .224, -1.325, 1.545), (0, .45, 1), (s * .88, -.46, .12)), s, .090, .046, 'glow', 'ownD', .032, .40)
    leaf([(s * .045, -1.818, 1.150), (s * .085, -1.812, 1.165), (s * .135, -1.765, 1.150), (s * .150, -1.72, 1.115)], [.004, .026, .024, .002], .35, (s * .55, -1, .2), 6, 'ink', 0)       # a nostril
    leaf([(s * .010, -1.835, 1.040), (s * .115, -1.785, 1.035), (s * .172, -1.66, 1.080), (s * .150, -1.50, 1.165)], [.010, .013, .012, .001], .5, (s, -.6, -.2), 6, 'ink', 0, half=None)     # the mouth
    e = V((s * .25, -1.03, 1.60)); keep(leaf([e, e + V((s * .17, .04, -.07)), e + V((s * .33, .08, -.24))], [.045, .085, 0], .3, (s * .3, -1, .5), 6, 'ownD', .9, 60)); leaf([e + V((s * .06, -.032, -.02)), e + V((s * .17, .002, -.085)), e + V((s * .28, .040, -.20))], [.01, .040, 0], .3, (s * .3, -1, .5), 5, 'hide', 0)
    for i, (x, L) in enumerate(((.165, .26), (.085, .40))): tuft((s * x, -1.13, 1.86), (s * .12, -.72, -.62), (0, .5, -1.1), L, .070, (s * .3, -1, .8), ('hide', 'own')[i], .8)
tuft((0, -1.13, 1.89), (0, -.74, -.62), (0, .30, -.5), .56, .085, (0, -1, .9), 'own', .9)
for s in (-1, 1): leaf([(s * .30, -1.15, 1.70), (s * .20, -1.27, 1.745), (0, -1.33, 1.735)], [.034, .046, .050], .30, (s * .3, -1, .7), 5, 'metal', .8, 30)      # the gold brow, a point down the nose
leaf([(0, -1.24, 1.82), (0, -1.40, 1.690), (0, -1.53, 1.530), (0, -1.65, 1.345)], [.050, .080, .046, 0], .35, (0, -.7, .8), 0, 'metal', .8, 25); prismo((0, -1.41, 1.712), (0, -.7, -.8), .15, .040, 'glow', .4)
rs = []; c = V((0, -1.845, 1.055)); u = V((0, .35, -.94)).normalized()
for i in range(12): a = 2 * pi * i / 12; r = XX * S(a) + u * -C(a); p = c + u * .050 + r * .075; f_ = r.cross(XX.cross(u)); m_ = XX.cross(u); rs.append([p + r * .014, p + m_ * .014, p - r * .014, p - m_ * .014])
detail(T(loft(rs, smooth=60, closed=True), 'metal', .5))
U.use('base', 'jaw'); jw = sweep([(0, -1.22, 1.30, .14, .05, .10), (0, -1.42, 1.165, .125, .03, .085), (0, -1.60, 1.055, .110, .022, .06), (0, -1.755, .985, .080, .02, .035)], 'ownD', .9, 9); paint(jw, lambda c, n: 'hide' if c.y < -1.58 and n.z < .4 else None)
U.use('base', 'beard')
for x, y, L in ((0, -1.44, .52), (-.075, -1.33, .46), (.075, -1.33, .46)): lock((x, y, 1.14), (x * 1.4, y - .05, .98), (x * 1.1, y + .10, 1.12 - L), .080, 'own' if x == 0 else 'hide', (x * 4, -1, .1), .9)

# ------------------------------------------------------------------ the horns
HORN = {}
for s, sd in SD:
    U.use('base', 'weapon'); P = spline([(s * .17, -1.08, 1.77), (s * .50, -1.00, 1.87), (s * .86, -1.05, 1.80), (s * 1.06, -1.30, 1.72), (s * 1.02, -1.62, 1.84), (s * .84, -1.80, 2.16)], 13); HORN[s] = P; n = len(P); rs = []; X0 = None
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); x = d.cross(UP if abs(d.z) < .8 else YY).normalized(); X0 = x if X0 is None else (X0 - d * X0.dot(d)).normalized(); y_ = d.cross(X0); r = .150 * (1 - i / (n - 1)) ** .70 + .006
        rs.append([p + (X0 * C(a) + y_ * S(a)) * r * (1.28 if j == 2 else 1.) for j, a in enumerate([2 * pi * j / 8 for j in range(8)])])
    keep(T(loft(rs, smooth=30), 'bone', 1.5, back=('ink', lambda q: q.index < 8)), 2)
    for i in (2, 5):         # hoops
        d = (P[i + 1] - P[i - 1]).normalized(); x = d.orthogonal().normalized(); y_ = d.cross(x); r = .150 * (1 - i / (n - 1)) ** .70 + .006; w = .040 if i == 2 else .03
        T(loft([ring(P[i] + d * z, r * k, r * k, 10, 2, x, y_) for z, k in ((-w, 1.10), (-w * .8, 1.32), (w * .8, 1.28), (w, 1.05))], smooth=30), 'metal', .9)
    d = (P[-1] - P[-3]).normalized(); keep(leaf([P[8] , P[10] + V((s * .005, 0, 0)), P[12], P[12] + d * .24], [.070, .088, .062, 0], .75, (s, .1, 0), 7, 'el', 1., 45), 2)       # points of his element
    for i, L in ((4, .17), (7, .15)): o_ = V((s * .75, .1, .75)); detail(spike(P[i] + o_ * .04, o_ + V((0, -.3, 0)), L, .045, (0, -1, .3), 'bone', .7))

# ------------------------------------------------------------------ crystals on the hump (his element, whatever it is)
U.use('base', 'crys')
for x, y, L, w, d in ((0, -.30, .60, .105, (0, .30, 1)), (-.16, -.16, .44, .080, (-.40, .45, 1)), (.16, -.12, .42, .080, (.42, .50, 1)), (.02, .10, .42, .075, (.05, .75, 1)), (-.03, -.56, .34, .066, (-.05, .10, 1))): shard((x, y, TR.at(y, 0).z - .14 - abs(x) * .4), d, L + .10, w, XX if x == 0 or y > 0 else (.6, -1, 0), 'el', 1.)

# ------------------------------------------------------------------ the caparison, its girths, the standard
def cw(s):
    b = 'rug_R' if s < 0 else 'rug_L'
    def f(c): t = sm(1.62, 1.18, c.z) * .9; q = YW(c); return {**{k: v * (1 - t) for k, v in q.items()}, b: t}
    return f
hem = lambda u: .36 + .15 * abs(((u * 3 + .5) % 1) * 2 - 1) + .08 * S(u * pi); CL = []
for s in (-1, 1):
    U.use('base', 'body'); c = TR.drape(s, 1.10, .06, hem, .045, 1.38, 6, 8, flare=.10, fold=.022, folds=3, out=.665, thick=.016, ink=1.6); U.soft(c, cw(s)); keep(c, 5); CL.append(proxy(TR.drape(s, 1.10, .06, .36, .08, 1.38, 6, 8, flare=.10, fold=0, out=.70)))
    m = TR.drape(s, .10, -.36, lambda u: .02 + .17 * (1 - abs(u * 2 - 1)), .070, 1.05, 6, 6, 'team', 'ink', 1.3, fold=0, flare=.55, thick=.02); keep(m, 3); U.soft(m, YW)       # the saddle's front plate over the wool
for y, w in ((1.10, .030), (.60, .022), (.08, .036)): o = TR.band(y, w, 'metal', .060, .026, -1.42, 1.42, 12, .8); U.soft(o, YW)
o = T(loft([[TR.at(mix(1.12, .06, i / 10), 0, .062 + o_) + V((x, 0, 0)) for x, o_ in ((-.045, -.01), (0, .030), (.045, -.01), (0, -.03))] for i in range(11)], smooth=30), 'metal', .8); U.soft(o, YW)
U.use('base', 'post'); B = H['post']
T(loft([kr(B + UP * z, r, r, r, .01, 8) for z, r in ((.0, .16), (.06, .15), (.10, .07), (.16, .045), (.62, .036), (1.02, .030))], smooth=30), 'wood', .9); T(loft([kr(B + UP * z, r, r, r, .01, 8) for z, r in ((-.02, .19), (.02, .20), (.055, .17), (.06, .10))], smooth=30), 'metal', .8)
for z in (.40, .86): T(loft([kr(B + UP * (z + q), r, r, r, 0, 8) for q, r in ((-.03, .04), (-.02, .062), (.02, .062), (.03, .04))], smooth=30), 'metal', .6)
leaf([B + UP * .98, B + UP * 1.06, B + UP * 1.32], [.03, .075, 0], .35, XX, 0, 'metal', .9, 0)
for q in (-1, 1): leaf([B + UP * 1.02, B + V((0, q * .10, 1.03)), B + V((0, q * .15, 1.16))], [.03, .035, 0], .5, XX, 5, 'metal', .7)
U.use('base', 'pflag'); Q0 = B + UP * .95
def flag(u, v):          # out behind the pole, two tails
    L = .90 - .30 * (1 - abs(u * 2 - 1)); z = mix(0, -.60, u) + .04 * v * (1 - 2 * u) ; return Q0 + V((.050 * S(v * 5.0 + u * 1.2) * v + .002, .03 + v * L, z - .16 * v * v + .03 * S(v * 6)))
keep(sheet(flag, 6, 7, .012, 'team', 'team', 1.4, 60, ref=(-5, 1.0, 2.5)), 1.6)

# ------------------------------------------------------------------ worn
U.use('W_0', 'chest'); arrow(TR.at(-.10, 1.0, .06), (.7, .25, .65), 1.7); arrow(TR.at(-.45, -.9, .06), (-.7, .1, .65), 1.7); U.use('W_0', 'weapon')
for s, i in ((1, 3), (-1, 6)): p = HORN[s][i]; leaf([p + V((0, -.10, .10)), p + V((s * .05, -.13, .02)), p + V((-s * .01, -.12, -.08))], [.018, .014, 0], .8, (0, -1, .2), 0, 'ink', 0)

# ------------------------------------------------------------------ element kits
hw = [{'M': frame(HORN[s][8] + V((0, 0, .0)), HORN[s][12] - HORN[s][8], (s, 0, .25)) @ Matrix.Diagonal((2.1, 2.6, .52, 1)), 'bone': 'weapon', 'blade': False} for s in (-1, 1)]
U.kit(crest={'at': (0, -1.02, 1.72), 'k': 1.55}, shoulders=[{'at': TR.at(-.36, s * .80, .02), 's': s, 'k': 1.55, 'bone': 'chest'} for s in (-1, 1)] + [{'at': TR.at(.98, s * .62, .06), 's': s, 'k': 1.2, 'bone': 'body', 'first': False} for s in (-1, 1)],
      weapon=hw, sign=[{'M': side((s * 1.0, .58, 1.36), s) @ Matrix.Diagonal((1.05, 1.05, 1.05, 1)), 'bone': ('rug_R', 'rug_L')[s > 0], 'on': [CL[(s + 1) // 2]]} for s in (-1, 1)],
      back={'at': (0, .02, 2.04), 'k': 1.25, 'bone': 'chest'}, feet={'k': 1.9})
U.finish(light=2700)
