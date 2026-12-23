"""Burrowback, Ink Legend: a hill that digs. A badger broader than he is tall, his black and white face slung low between two forelegs that are mostly claws; on his
back the slab of ground he came up through: strata, turf hanging over the edge, points of his element grown out of the top. Bronze: a broad cloth, copper cuffs."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_beastkin_ink import *
U = InkUnit('burrowback', {'head': (0, -.70, .74), 'jaw': (0, -.79, .66), 'hill': (0, .16, 1.0), 'crys': (0, .14, 1.26)})
U.palette(hide=('#978a82', '#5d5054', '#2a222b'), own=('#f6eedb', '#b8a9b0', '#4b3d4c'), ownD=('#453b49', '#282029', '#100c13'), cloth=('#f6eedb', '#c3a9a0', '#5a3a4c'), stone=('#bdb3ae', '#7c7079', '#372f3d'), dirt=('#8a6042', '#56362e', '#271820'), leaf=('#8fb04a', '#4f7a3a', '#20382a'))
H = U.H; SD = ((-1, '_R'), (1, '_L'))

# ------------------------------------------------------------------ body
TR = Trunk([(.80, .63, .10, .11, .11, 0, 0), (.69, .65, .32, .27, .24, .015, 0), (.43, .68, .44, .35, .33, .02, 0), (.12, .70, .47, .37, .35, .02, 0), (-.14, .715, .48, .39, .36, .02, .01), (-.40, .73, .43, .36, .35, .02, .02), (-.57, .745, .30, .27, .27, .01, .01), (-.67, .75, .14, .15, .16, 0, 0)], 2.35)
YW = along_y(('body', .14), ('chest', -.10))
U.use('base', 'body'); o = TR.skin('hide', 1.6, 12); paint(o, lambda c, n: 'ownD' if c.z < .56 and n.z < .1 else None); U.soft(o, YW)
def lock(p, q, e, w, pal, nrm, ink=.9): return keep(leaf([p, q, V(q).lerp(V(e), .55) + (V(e) - V(p)) * .03, e], [w * .25, w, w * .72, 0], .36, nrm, 6, pal, ink, 60), 1.3)
for s, sd in SD:
    for i in range(6):          # the skirts of his coat
        y = .60 - .20 * i; U.use('base', 'body' if y > .05 else 'chest'); p = TR.at(y, s * 1.5, -.01); lock(p, p + V((s * .055, .03, -.13)), p + V((s * .015, .12, -.36 - .03 * (i % 2))), .105, ('hide', 'ownD')[i % 2], (s, 0, .1))
U.use('base', 'chest'); nk = sweep([(0, -.40, .76, .33, .28, .29, .02, 0), (0, -.56, .77, .285, .235, .25, .02, 0), (0, -.72, .77, .22, .18, .19, .01, 0)], 'hide', 1.2, 12, 2.3); paint(nk, lambda c, n: 'ownD' if n.z < -.3 else None); joints(U, nk, ['chest', 'neck', 'head'], .08)
for i in range(3):
    for s in (-1, 1): U.use('base', 'neck'); lock((s * (.25 - .02 * i), -.50 - .05 * i, .86 - .13 * i), (s * (.36 - .02 * i), -.44 - .05 * i, .78 - .15 * i), (s * (.34 - .03 * i), -.26 - .05 * i, .58 - .13 * i), .085, ('hide', 'own', 'ownD')[i], (s, -.5, .2))

# ------------------------------------------------------------------ legs: posts, and the spades on the front ones
for s, sd in SD:
    b = ['fleg' + sd, 'fshin' + sd, 'foot' + sd]; a, m, f = (H[q] for q in b); x = a.x
    U.use('base', b[0]); leg(U, b, [(x * .70, a.y + .02, a.z + .24, .08, .12, .14, 0), (x * 1.02, a.y, a.z + .12, .165, .20, .20, .02), (x * 1.08, a.y + .01, a.z - .06, .185, .215, .195, .03), (x * 1.06, a.y + .05, a.z - .20, .150, .165, .155, .02), (x * 1.02, m.y - .02, m.z - .03, .120, .125, .125, .02), (x, f.y + .03, .20, .118, .120, .120, .02), (x, f.y, .10, .125, .13, .12, 0)], 'ownD', .06, 10, 1.3)
    c = V((x * 1.01, mix(m.y, f.y, .55) - .005, .235)); U.use('base', b[1]); T(loft([kr(c + UP * z, r, r * 1.03, r * 1.05, .014, 10, 0, 2.0, -s * .25) for z, r in ((-.055, .115), (-.043, .140), (.043, .152), (.055, .125))], smooth=30), 'metal', .9)
    U.use('base', b[2]); paw(f, .150, .125, .22, 'ownD', 4, None, heel=.55)
    for i in range(4):
        t = (i - 1.5) / 1.5; q = V((f.x + t * .118, f.y - .10 + .02 * abs(t), .098)); d = V((t * .16 , -1, 0)).normalized(); L = (.345, .40, .40, .33)[i if s > 0 else 3 - i]
        keep(leaf([q, q + d * L * .40 + UP * .034, q + d * L * .78 + UP * .004, q + d * L - UP * .088], [.030, .037, .028, 0], .95, (0, .15, 1), 7, 'bone', .8, 40), 1.6)
    b = ['hleg' + sd, 'hshin' + sd, 'hfoot' + sd]; a, m, f = (H[q] for q in b); x = a.x
    U.use('base', b[0]); leg(U, b, [(x * .7, a.y, a.z + .20, .08, .12, .12, 0), (x * 1.08, a.y - .01, a.z + .08, .165, .21, .20, .02), (x * 1.12, a.y, a.z - .08, .165, .215, .175, .03), (x * 1.06, a.y + .05, a.z - .20, .125, .165, .115, .02), (x, m.y - .02, m.z, .095, .11, .10, .01), (x, f.y + .03, .15, .095, .10, .10, .01), (x, f.y, .08, .10, .11, .10, 0)], 'ownD', .05, 10, 1.2)
    U.use('base', b[2]); paw(f, .125, .105, .20, 'ownD', 4, 'bone', cl=.085)
U.use('base', 'tail')
for x, d, L, pal in ((0, (0, 1, .10), .34, 'own'), (-.06, (-.3, 1, -.05), .30, 'hide'), (.06, (.3, 1, -.05), .30, 'hide'), (0, (0, 1, -.35), .28, 'ownD')): tuft((x, .72, .68), d, (0, .1, -.7), L, .082, (x * 6, -.1, 1), pal, .9)

# ------------------------------------------------------------------ the face: white, two black bands through the eyes
HD = H['head']
with grown(HD, 1.12):
    U.use('base', 'head'); SEC = [(0, -.615, .785, .155, .12, .13), (0, -.710, .795, .238, .165, .165, .01), (0, -.830, .780, .228, .155, .150, .012), (0, -.950, .735, .158, .115, .105, .016), (0, -1.070, .690, .098, .078, .066, .014), (0, -1.165, .660, .062, .050, .044, .006)]
    hd = sweep(SEC, 'own', 1.4, 14, 2.2, 32); SP = [spline([q[i] for q in SEC], 41) for i in (3, 2, 4)]; ang = lambda c: (lambda i: math.atan2(abs(c.x) / SP[0][i], (c.z - SP[1][i]) / SP[2][i]))(int(clamp((c.y + .615) / -.55) * 40))
    paint(hd, lambda c, n: 'ownD' if .40 < ang(c) < 1.42 else None)
    T(ball(.048, (0, -1.175, .672), (1.15, .75, .80), 8, 5, 0), 'ink', .6); leaf([(0, -1.205, .700), (0, -1.17, .725), (0, -1.10, .752)], [.018, .022, 0], .4, (0, -.6, 1), 5, 'ink', .3)
    for s in (-1, 1):
        eye(frame((s * .158, -.935, .808), (0, .40, 1), (s * .74, -.58, .42)), s, .062, .033, 'glow', 'own', .022, .36)
        leaf([(s * .165, -.880, .655), (s * .115, -1.020, .628), (s * .055, -1.150, .622)], [.001, .012, .004], .5, (s, -.4, -.3), 6, 'ink', 0)
        e = V((s * .205, -.690, .900)); d = V((s * .55, .25, 1)).normalized(); leaf([e - d * .03, e + d * .055, e + d * .125], [.050, .064, 0], .40, (s * .3, -1, .2), 6, 'ownD', .8, 50); leaf([e + V((0, -.028, 0)) + d * .005, e + V((0, -.030, 0)) + d * .05, e + V((0, -.020, 0)) + d * .10], [.022, .034, 0], .3, (s * .3, -1, .2), 5, 'own', 0)
        for i, (dz, L) in enumerate(((.02, .22), (-.06, .26), (-.12, .22))): tuft((s * .195, -.735 + .02 * i, .735 + dz), (s * .62, .72, -.12 - .28 * i), (0, .4, .1), L, .058, (s * .8, -.6, .1), ('ownD', 'own', 'own')[i], .9)
        U.use(None, 'jaw'); leaf([(s * .062, -1.045, .600), (s * .076, -1.080, .660), (s * .070, -1.085, .725)], [.022, .019, 0], .9, (0, -1, 0), 5, 'bone', .6); U.use(None, 'head')
    U.use('base', 'jaw'); jw = sweep([(0, -.78, .680, .150, .045, .075), (0, -.92, .648, .115, .022, .060), (0, -1.05, .625, .072, .014, .042), (0, -1.13, .616, .038, .008, .024)], 'own', .9, 9); paint(jw, lambda c, n: 'ink' if n.z > .5 else None)

# ------------------------------------------------------------------ the hill: strata, a slab that sticks out, turf hanging over it
def stratum(rings, pal, seed, n=11, jag=.09, zj=0., ink=1.1, c=(0, .17), back=None):
    rg = random.Random(seed); an = [2 * pi * (i + rg.uniform(-.28, .28)) / n for i in range(n)]; ra = [1 + rg.uniform(-jag, jag) for _ in range(n)]; za = [rg.uniform(-1, 1) for _ in range(n)]
    return T(loft([[V((c[0] + S(a) * rx * r, c[1] - C(a) * ry * r, z + zj * w * (k == 0))) for a, r, w in zip(an, ra, za)] for k, (z, rx, ry) in enumerate(rings)], smooth=0), pal, ink, back)
U.use('base', 'hill')
stratum([(.82, .38, .47), (.93, .420, .505), (1.02, .400, .485)], 'dirt', 3)
stratum([(.985, .425, .505), (1.045, .455, .545), (1.10, .420, .500)], 'stone', 4, jag=.12)
stratum([(1.08, .375, .455), (1.16, .355, .430)], 'dirt', 5)
rg = random.Random(8); n = 18; tf = []      # the turf: a cap with a ragged, hanging edge
for k, (z, rx, ry) in enumerate(((1.125, .455, .540), (1.195, .435, .515), (1.265, .320, .390), (1.300, .14, .19))): tf.append([V((S(2 * pi * i / n) * rx * (1 + .07 * S(i * 2.4)), .17 - C(2 * pi * i / n) * ry * (1 + .07 * S(i * 2.4)), z + ((-.150 if i % 2 else .020) * (1 + .5 * S(i * 1.9)) if k == 0 else .012 * S(i * 1.7 + k)))) for i in range(n)])
keep(T(loft(tf, smooth=24), 'leaf', 1.3), 1.5)
for x, y, z, d, L, w, t, sd_ in ((-.36, -.06, .98, (-.75, -.25, .80), .36, .15, .085, 1), (.38, .24, .96, (.80, .20, .72), .38, .16, .09, 2), (-.33, .47, .96, (-.60, .65, .80), .32, .14, .08, 6), (.24, -.25, .98, (.55, -.45, .95), .30, .12, .08, 7), (.06, .62, .95, (.1, .85, .60), .32, .15, .08, 9)): keep(slab((x, y, z), d, L, w, t, V((d[1], -d[0], .2)), sd_, 'stone', 1.1, top=.24), 1.5)
for i, (x, y) in enumerate(((.26, .40), (-.24, .36), (.27, .02), (-.20, -.14), (.03, .52))):       # tussocks
    for j in (-1, 0, 1): d = V((x * .9 + j * .55, (y - .17) * .9 + .1 * j, 1)); t_ = leaf([(x + j * .02, y, 1.235), V((x + j * .02, y, 1.235)) + d * .10, V((x + j * .02, y, 1.235)) + d * (.17 + .05 * (j == 0)) + V((j * .05, 0, -.02))], [.022, .026, 0], .4, (.3, -1, 0), 5, 'leaf', .6); (detail(t_) if j else None)
for s in (-1, 1): fl = flank([o for o in F.groups['base'] if o['bone'] == 'hill'], s, .006); leaf([fl(y, z) for y, z in ((.40, .87), (.33, .93), (.35, .99), (.24, 1.05), (.27, 1.10))], [.004, .014, .010, .015, 0], .5, (s, 0, 0), 0, 'glow', 0); leaf([fl(y, z) for y, z in ((.02, .88), (-.02, .94), (.04, 1.00), (.01, 1.07))], [.003, .012, .012, 0], .5, (s, 0, 0), 0, 'glow', 0)
U.use('base', 'crys')
for x, y, L, w, d in ((0, .13, .50, .095, (.05, .16, 1)), (-.13, .22, .37, .074, (-.42, .28, 1)), (.14, .08, .34, .070, (.46, .05, 1)), (.05, .32, .32, .066, (.12, .62, 1)), (-.08, -.04, .27, .058, (-.25, -.28, 1))): keep(leaf([V((x, y, 1.225)), V((x, y, 1.225)) + V(d).normalized() * L * .34, V((x, y, 1.225)) + V(d).normalized() * L], [w * .72, w, 0], .72, (.35, -1, 0), 0, 'el', 1., 0), 1.6)

# ------------------------------------------------------------------ the cloth under the hill, a copper hem at each end, a collar
hem = lambda u: .175 + .095 * abs(((u * 4 + .5) % 1) * 2 - 1) + .02 * S(u * pi); CL = []
def cw(s):
    b = 'cloth' + ('_R' if s < 0 else '_L')
    def f(c): t = sm(.86, .60, c.z) * .8 * (1 - sm(.25, .60, c.y)); return {**{k: v * (1 - t) for k, v in YW(c).items()}, b: t}
    return f
for s in (-1, 1):
    U.use('base', 'chest'); c = TR.drape(s, .66, -.30, hem, .028, 1.42, 8, 8, flare=.16, fold=.014, folds=4, out=.560, thick=.013, ink=1.5, start=.12); bands(c, (.80, .905, 'cloth')); U.soft(c, cw(s)); keep(c, 5); CL.append(proxy(TR.drape(s, .66, -.30, .24, .05, 1.42, 6, 8, flare=.16, fold=0, out=.585, start=.12)))
for y in (.665, -.31): U.soft(TR.band(y, .022, 'metal', .034, .016, -1.36, 1.36, 12), YW)
U.use('base', 'neck'); c0 = V((0, -.575, .765)); nd = V((0, -1, .12)).normalized(); nu = V((0, .12, 1)); rs = []
for i in range(20): a = 2 * pi * i / 20; r = XX * S(a) * .305 + nu * C(a) * (.262 if C(a) > 0 else .275); rr = r.normalized(); rs.append([c0 + r + nd * .034, c0 + r + rr * .026, c0 + r - nd * .034, c0 + r - rr * .03])
T(loft(rs, smooth=30, closed=True), 'metal', 1.)

# ------------------------------------------------------------------ clods thrown up when he digs in or bursts out (scaled away at all other times)
U.use('base', 'dust')
for i in range(9):
    a = 2 * pi * i / 9; rr = .60 + .12 * (i % 2); d = V((C(a), S(a) * 1.1, 0)); o = slab(d * rr + V((0, -.05, .02)), d * .7 + UP, .20 + .05 * (i % 3), .12 + .02 * (i % 2), .08, d, 200 + i, ('dirt', 'stone', 'dirt')[i % 3], 1.); keep(o, .8)

# ------------------------------------------------------------------ worn
U.use('W_0', 'hill'); arrow((-.30, .10, 1.20), (-.55, -.25, .8), 1.2); arrow((.28, .36, 1.18), (.5, .45, .8), 1.1); U.use('W_0', 'head')
for s, y0 in ((1, -.90),): leaf([(.150, -.99, .775), (.105, -1.02, .790), (.115, -1.05, .765), (.070, -1.09, .765)], [.004, .010, .008, 0], .5, (.4, -.4, 1), 0, 'flesh', 0)

# ------------------------------------------------------------------ element kits
wp = [{'M': frame((H['foot' + sd].x + s * .04, H['foot' + sd].y - .06, .135), (s * .04, -1, -.04), (0, 0, 1)) @ Matrix.Diagonal((1.7, 1.7, .42, 1)), 'bone': 'foot' + sd, 'blade': False} for s, sd in SD]
U.kit(crest={'at': (0, -.600, .905), 'k': 1.0}, shoulders=[{'at': TR.at(-.36, s * .78, .02), 's': s, 'k': .90, 'bone': 'chest'} for s in (-1, 1)] + [{'at': TR.at(.60, s * .70, .02), 's': s, 'k': .80, 'bone': 'body', 'first': False} for s in (-1, 1)], weapon=wp,
      sign=[{'M': side((s * .9, .17, .685), s) @ Matrix.Diagonal((.56, .56, .56, 1)), 'bone': ('cloth_R', 'cloth_L')[s > 0], 'on': [CL[(s + 1) // 2]]} for s in (-1, 1)],
      back={'at': (0, .26, 1.16), 'k': .84, 'bone': 'hill'}, feet={'k': 1.45})
A = U.old; U.finish(actions=[(n, A['act_' + n], n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die', 'dig')], light=2700)
