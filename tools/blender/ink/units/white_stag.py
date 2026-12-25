"""The White Stag, Ink Legend: a crown of winter branches on four long stilts. A slim, deep-chested beast the white of moonlight, its neck a pillar under a great ruff,
its antlers taller than its body, swept back and forward again into a bowl of points where a star of its element hangs. Gold: gilded hooves and brow, a long cloth in points,
and the ribbons of everyone who ever tracked it streaming from its horns. Its own clips, on the Rimehorn's rig."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_beastkin_ink import *

FX, HX = .165, .175
def bones(B):
    P = {'body': (0, .30, 1.54), 'chest': (0, -.26, 1.58), 'neck': (0, -.52, 1.74), 'head': (0, -.88, 2.36), 'tail': (0, .84, 1.64), 'tail2': (0, .93, 1.52), 'weapon': (0, -.86, 2.46), 'jaw': (0, -.98, 2.25),
         'crys': (0, -.80, 3.18), 'post': (0, -.60, 1.98), 'pflag': (0, -.46, 1.74), 'rug_R': (-.27, .30, 1.52), 'rug_L': (.27, .30, 1.52), 'wool_R': (-.33, -.52, 3.0), 'wool_L': (.33, -.52, 3.0),
         'woolb_R': (-.44, -.26, 2.75), 'woolb_L': (.44, -.26, 2.75), 'beard': (0, -.66, 1.72)}
    par = {'crys': 'weapon', 'post': 'neck', 'pflag': 'post', 'wool_R': 'weapon', 'wool_L': 'weapon', 'woolb_R': 'wool_R', 'woolb_L': 'wool_L', 'beard': 'neck'}
    for s, sd in ((-1, '_R'), (1, '_L')):
        P.update({'fleg' + sd: (s * FX, -.40, 1.44), 'fshin' + sd: (s * FX, -.42, .82), 'foot' + sd: (s * FX, -.42, .22), 'hleg' + sd: (s * HX, .60, 1.50), 'hshin' + sd: (s * HX, .88, .84), 'hfoot' + sd: (s * HX, .76, .22)})
    out = {k: (p, V(h)) for k, (p, h) in B.items()}
    for k, h in P.items(): out[k] = (par.get(k, out[k][0]), V(h))
    order = []                                        # parents first
    while len(order) < len(out): order += [k for k, (p, _) in out.items() if k not in order and (p is None or p in order)]
    return {k: (out[k][0], tuple(out[k][1])) for k in order}
_leg = leg
def leg(U, b, rings, *a): return _leg(U, b, [(q[0], q[1], q[2], q[3] * 1.18, q[4] * 1.14, q[5] * 1.14, q[6]) for q in rings], *a)       # a little sturdier than drawn, for the battle's distance
U = InkUnit('white_stag', bones, old='rimehorn', tier=2); U.element = 'Frost'
U.palette(own=('#fbf6ee', '#b9b2d2', '#514a78'), ownD=('#6d6790', '#3f3a62', '#1a1630'), hide=('#dcd5e4', '#8f88b2', '#3d3763'), bone=('#fff1cf', '#c79f72', '#5b3a3c'))
H = U.H; SD = ((-1, '_R'), (1, '_L'))

# ------------------------------------------------------------------ body: a deep prow of a chest, a tucked waist, a high croup
TR = Trunk([(.90, 1.66, .03, .04, .05, 0, 0), (.83, 1.64, .125, .12, .16, .01, 0), (.64, 1.60, .215, .205, .25, .02, 0), (.38, 1.57, .215, .18, .205, .015, 0), (.10, 1.56, .200, .18, .215, .015, .01), (-.18, 1.57, .225, .23, .30, .02, .02), (-.42, 1.60, .215, .26, .34, .02, .04), (-.62, 1.64, .150, .20, .27, .01, .04), (-.74, 1.68, .04, .06, .10, 0, 0)])
YW = along_y(('body', .16), ('chest', -.12))
U.use('base', 'body'); o = TR.skin('own', 1.6, 14, m=11); paint(o, lambda c, n: 'hide' if n.z < -.45 else None); U.soft(o, YW)
U.use('base', 'chest'); nk = sweep([(0, -.40, 1.62, .180, .20, .24, .02, .02), (0, -.56, 1.80, .160, .18, .21, .02, .02), (0, -.70, 2.02, .118, .135, .155, .02, .01), (0, -.80, 2.22, .092, .105, .120, .015, 0), (0, -.87, 2.38, .078, .085, .095)], 'own', 1.4, 12); joints(U, nk, ['chest', 'neck', 'head'], .13)
def lock(p, q, e, w, pal, nrm, ink=1., k=1.4): return keep(leaf([p, q, V(q).lerp(V(e), .55) + (V(e) - V(p)) * .03, e], [w * .22, w, w * .74, 0], .34, nrm, 6, pal, ink, 60), k)
# the ruff: a winter mane in long points, down the throat and over the shoulder
for i, (y, z, x, L, w) in enumerate(((-.62, 2.10, .105, .50, .110), (-.57, 1.92, .150, .58, .135), (-.46, 1.78, .185, .60, .150))):
    for s in (-1, 1):
        U.use('base', 'neck' if i < 2 else 'chest'); lock((s * x, y - .06, z), (s * (x + .110), y - .07, z - L * .45), (s * (x + .05), y + .07, z - L), w, ('own', 'hide', 'own')[i], (s, -.35, .1), 1.1)
        U.use('base', 'beard'); lock((s * x * .62, y - .16 - .02 * i, z - .02), (s * x * .80, y - .24, z - L * .45), (s * x * .45, y - .11, z - L * 1.02), w * .9, ('hide', 'own', 'own')[i], (s * .5, -1, .1), 1.1)
for y, z, L in ((-.82, 2.04, .54), (-.76, 1.86, .66), (-.66, 1.70, .60)): U.use('base', 'beard'); lock((0, y, z), (0, y - .15, z - L * .45), (0, y + .02, z - L), .115, 'own', (0, -1, .1), 1.1)
for i, (y, z) in enumerate(((-.76, 2.36), (-.67, 2.20), (-.55, 2.03), (-.42, 1.91))): U.use('base', 'neck' if i < 3 else 'chest'); tuft((0, y, z), (0, .72, .52), (0, .3, -.8), .36, .075, XX, 'own', .8, root=.4)      # the crest of the nape

# ------------------------------------------------------------------ legs: long, dry, dark below the knee, a gold cuff and a gold hoof
for s, sd in SD:
    b = [q + sd for q in ('fleg', 'fshin', 'foot')]; a, m, f = (H[q] for q in b); x = a.x
    U.use('base', b[0]); o = leg(U, b, [(x * .55, a.y + .02, 1.78, .05, .09, .10, 0), (x * .92, a.y, 1.58, .100, .150, .160, .01), (x * 1.06, a.y, 1.36, .100, .130, .135, .015), (x * 1.02, a.y, 1.12, .066, .080, .082, .012), (x, m.y, .92, .046, .056, .056, .010), (x, m.y - .008, .82, .050, .062, .050, .012), (x, m.y, .72, .036, .044, .044, .008), (x, mix(m.y, f.y, .6), .44, .031, .037, .044, .006), (x, f.y, .26, .036, .044, .050, .006), (x, f.y, .16, .034, .040, .044, 0)], 'own', .06, 10, 1.3)
    paint(o, lambda c, n: 'ownD' if c.z < .80 else None)
    c = [q + sd for q in ('hleg', 'hshin', 'hfoot')]; a2, m2, f2 = (H[q] for q in c); x = a2.x
    U.use('base', c[0]); o = leg(U, c, [(x * .50, .60, 1.80, .05, .13, .13, 0), (x * .95, .58, 1.62, .110, .190, .200, .01), (x * 1.12, .55, 1.38, .108, .180, .190, .02), (x * 1.08, .60, 1.18, .076, .125, .130, .02), (x, .74, 1.00, .048, .068, .080, .01), (x, .85, .88, .042, .050, .064, .008), (x, .885, .80, .040, .046, .058, .008), (x, .86, .66, .033, .040, .046, .006), (x, .80, .42, .031, .037, .044, .006), (x, f2.y, .25, .036, .044, .050, .006), (x, f2.y, .16, .034, .040, .044, 0)], 'own', .06, 10, 1.3)
    paint(o, lambda c, n: 'ownD' if c.z < .80 else None)
    for bn, p in ((b[2], f), (c[2], f2)):
        U.use('base', bn); hoof((p.x, p.y - .015, 0), .070, .125, .150, 'metal', .8)
        for j in range(3): q = (j - 1) * 1.15 + pi; d = V((S(q), -C(q), 0)); detail(leaf([V((p.x, p.y, .27)) + d * .034, V((p.x, p.y, .19)) + d * .085, V((p.x, p.y, .08)) + d * .095], [.022, .034, 0], .4, d, 4, 'own', .6, 60))
    for bn, p, z, r in ((b[1], V((FX * s, -.42, 0)), .60, .040), (c[1], V((HX * s, .835, 0)), .56, .040)):
        U.use('base', bn); T(loft([kr((p.x, p.y, z + q), r * 1.16 * k, r * 1.33 * k, r * 1.46 * k, .006, 10) for q, k in ((-.045, 1.0), (-.036, 1.32), (.036, 1.38), (.045, 1.02))], smooth=30), 'metal', .7)
U.use('base', 'tail'); lock((0, .86, 1.72), (0, .99, 1.66), (0, 1.03, 1.30), .085, 'own', (.6, 1, .2), 1.)
U.use('base', 'tail2'); lock((0, .90, 1.64), (0, .985, 1.55), (0, .95, 1.22), .050, 'hide', (.2, 1, 0), .7)

# ------------------------------------------------------------------ the head: a long narrow wedge, black-nosed, a gold brow with the star's stone
U.use('base', 'head')
hd = sweep([(0, -.79, 2.41, .060, .060, .075), (0, -.90, 2.415, .096, .080, .115, .01, 0), (0, -1.03, 2.350, .088, .066, .110, .012, 0), (0, -1.17, 2.245, .060, .050, .080, .012, 0), (0, -1.29, 2.150, .047, .042, .058, .008, 0), (0, -1.375, 2.080, .046, .038, .045, .004, 0), (0, -1.415, 2.045, .028, .020, .026)], 'own', 1.2, 12, 2.3, 34)
paint(hd, lambda c, n: 'ink' if c.y < -1.345 else 'hide' if n.z < -.55 else None)
for s in (-1, 1):
    eye(frame((s * .088, -1.025, 2.352), (0, .60, 1), (s * .92, -.38, .10)), s, .068, .034, 'glow', 'ownD', .014, .30)
    leaf([(s * .070, -1.09, 2.29), (s * .062, -1.17, 2.235), (s * .040, -1.27, 2.175)], [.001, .011, .001], .4, (s, -.3, .5), 5, 'hide', 0)        # the cheek's long plane
    e = V((s * .075, -.83, 2.445)); keep(leaf([e, e + V((s * .13, .05, .035)), e + V((s * .27, .11, .00))], [.022, .058, 0], .35, (s * .2, -1, .3), 6, 'own', .9, 60)); leaf([e + V((s * .05, -.018, .012)), e + V((s * .13, .028, .032)), e + V((s * .22, .075, .010))], [.004, .028, 0], .3, (s * .2, -1, .3), 5, 'ownD', 0)
    leaf([(s * .100, -.89, 2.40), (s * .080, -.985, 2.440), (0, -1.030, 2.440)], [.014, .022, .026], .35, (s * .4, -1, .8), 5, 'metal', .6, 30)
leaf([(0, -.92, 2.50), (0, -1.03, 2.437), (0, -1.13, 2.345), (0, -1.23, 2.245)], [.022, .042, .026, 0], .4, (0, -.65, .8), 0, 'metal', .7, 25); detail(prismo((0, -1.045, 2.440), (0, -.7, -.8), .085, .024, 'glow', .4))
U.use('base', 'jaw'); jw = sweep([(0, -.98, 2.285, .058, .03, .05), (0, -1.13, 2.180, .046, .02, .038), (0, -1.27, 2.080, .036, .015, .026), (0, -1.355, 2.025, .024, .012, .016)], 'own', .8, 8); paint(jw, lambda c, n: 'ink' if c.y < -1.30 else 'hide' if n.z < 0 else None)
tuft((0, -1.10, 2.16), (0, .05, -1), (0, .4, -.2), .20, .034, (1, 0, 0), 'hide', .6)

# ------------------------------------------------------------------ the antlers: two great branches, back, out and forward again; every point one stroke
U.use('base', 'weapon'); BEAM = {}
def branch(P, r0, r1, n=13, ink=1.5, k=2.2):
    Q = spline(P, n); rs = []; X0 = None
    for i, p in enumerate(Q):
        d = (Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)]).normalized(); x = d.cross(YY).normalized() if X0 is None else (X0 - d * X0.dot(d)).normalized(); X0 = x; y = d.cross(x); r = mix(r0, r1, (i / (n - 1)) ** .85); rs.append([p + (x * C(a) + y * S(a)) * r * (1.25 if j == 0 else 1.) for j, a in enumerate([2 * pi * j / 6 for j in range(6)])])
    keep(T(loft(rs, smooth=30), 'bone', ink), k); return Q
def tine(b, m, e, w, ink=1.1): return keep(leaf([V(b), V(m), V(e)], [w, w * .92, 0], .85, (V(e) - V(b)).cross(XX) if abs((V(e) - V(b)).normalized().x) < .5 else (0, -1, .2), 6, 'bone', ink, 40), 2.4)
for s, sd in SD:
    B = branch([(s * .055, -.84, 2.45), (s * .17, -.66, 2.62), (s * .36, -.44, 2.86), (s * .53, -.42, 3.14), (s * .57, -.60, 3.40), (s * .47, -.80, 3.62)], .064, .016); BEAM[s] = B
    tine(B[1], V((s * .15, -1.00, 2.66)), V((s * .20, -1.22, 2.86)), .047)                     # the brow point, forward over the face
    tine(B[3], V((s * .33, -.82, 2.80)), V((s * .38, -1.04, 3.02)), .047)                      # the second
    tine(B[6], V((s * .52, -.66, 3.10)), V((s * .50, -.90, 3.26)), .047)                       # the third
    tine(B[5], V((s * .60, -.32, 3.02)), V((s * .78, -.24, 3.20)), .045)                       # outward
    tine(B[8], V((s * .70, -.40, 3.38)), V((s * .80, -.42, 3.62)), .045)                       # the crown
    tine(B[9], V((s * .56, -.50, 3.56)), V((s * .60, -.44, 3.80)), .043)
    for i, w in ((2, .030), (7, .026)):                                                        # gold hoops
        d = (B[i + 1] - B[i - 1]).normalized(); x = d.orthogonal().normalized(); y_ = d.cross(x); r = mix(.064, .016, (i / 12) ** .85)
        T(loft([ring(B[i] + d * z, r * k, r * k, 8, 2, x, y_) for z, k in ((-w, 1.05), (-w * .8, 1.45), (w * .8, 1.42), (w, 1.02))], smooth=30), 'metal', .7)
    # ribbons: hung from the beam, blown back
    for j, (i, L, w, bn, bn2) in enumerate(((6, 1.12, .066, 'wool', 'woolb'), (4, .82, .052, 'wool', 'woolb'))):
        p = B[i]; U.use('base', bn + sd)
        def rb(u, v, p=p, L=L, w=w, j=j): t = v * (1 - .16 * (1 - abs(u * 2 - 1))); return p + V((s * (.03 + .10 * t) + .035 * S(t * 7 + j), .02 + L * t * .86, -.02 - L * (.50 * t * t + .10 * t) + (u - .5) * 2 * w * (1 - .25 * t) + .04 * S(t * 6.5 + j * 2) * t))
        r = keep(sheet(rb, 2, 9, .010, 'team', 'team', 1.1, 60, ref=p + V((-s * 4, 0, 0))), 3); U.chain(r, bn + sd, bn2 + sd, axis=(0, 1, 0)); U.use('base', 'weapon')
        detail(T(loft([ring(p + V((0, 0, z)), q, q, 6) for z, q in ((-.035, .03), (0, .055), (.035, .03))], smooth=0), 'team', .6))
# the star between them: its element, whatever that is
U.use('base', 'crys'); c = H['crys']
for a in range(8): d = V((S(a * pi / 4), 0, C(a * pi / 4))); L = .235 if a % 2 == 0 else .115; keep(leaf([c, c + d * L * .32, c + d * L * (1.35 if a in (0, 4) else 1)], [.02, .040, 0], .7, (0, -1, 0), 0, 'el', .9), 2)
for a in (0, 2, 4, 6): d = V((0, S(a * pi / 4), C(a * pi / 4))); keep(leaf([c, c + d * .075, c + d * (.20 if a in (2, 6) else .1)], [.018, .036, 0], .7, XX, 0, 'el', .7), 2)
prismo(c, UP, .15, .050, 'glow', .4, 4)

# ------------------------------------------------------------------ the cloth: long points down both sides, gold along the spine and the breast
def cw(s):
    b = 'rug_R' if s < 0 else 'rug_L'
    def f(c): t = sm(1.60, 1.12, c.z) * .92; q = YW(c); return {**{k: v * (1 - t) for k, v in q.items()}, b: t}
    return f
hem = lambda u: .20 + .20 * abs(((u * 3 + .5) % 1) * 2 - 1) + .12 * u; CL = []
for s in (-1, 1):
    U.use('base', 'body'); q = TR.drape(s, -.20, .80, hem, .040, lambda u: 1.42 - .30 * sm(.2, .6, u), 9, 8, flare=.16, fold=.020, folds=3, out=lambda y: .235 + .115 * sm(.05, .42, y), thick=.014, ink=1.5); U.soft(q, cw(s)); keep(q, 4); CL.append(proxy(TR.drape(s, -.20, .80, .22, .052, lambda u: 1.42 - .30 * sm(.2, .6, u), 6, 8, flare=.16, fold=0, out=lambda y: .245 + .115 * sm(.05, .42, y))))
    U.use('base', 'chest'); m = TR.drape(s, -.10, -.50, lambda u: .02 + .26 * (1 - abs(u * 2 - 1)), .050, 1.15, 6, 6, 'field', 'ink', 1.2, fold=0, flare=.30, thick=.018); keep(m, 3); U.soft(m, YW)
for y, w in ((.78, .020), (-.18, .026)): o = TR.band(y, w, 'metal', .036, .020, -1.42, 1.42, 12, .7); U.soft(o, YW)
o = T(loft([[TR.at(mix(.80, -.52, i / 10), 0, .040 + o_) + V((x, 0, 0)) for x, o_ in ((-.032, -.01), (0, .022), (.032, -.01), (0, -.03))] for i in range(11)], smooth=30), 'metal', .7); U.soft(o, YW)
U.use('base', 'post')      # a gold collar over the ruff, with one stone
T(loft([[V((S(a) * .165 * k, -.62 + -C(a) * .19 * k + z * .55, 2.00 + C(a) * -.10 + z)) for a in [2 * pi * j / 12 for j in range(12)]] for z, k in ((-.028, .94), (-.020, 1.10), (.020, 1.08), (.028, .90))], smooth=30), 'metal', .8)
prismo((0, -.845, 1.885), (0, -.35, -1), .17, .045, 'glow', .5)

# ------------------------------------------------------------------ worn: a broken point, arrows it outran
U.use('W_0', 'body'); arrow(TR.at(.30, .75, .05), (.6, .5, .6), .9); arrow(TR.at(.55, -.85, .05), (-.65, .4, .6), .9); U.use('W_0', 'weapon')
for s, i in ((1, 5), (-1, 8)): p = BEAM[s][i]; leaf([p + V((0, -.05, .06)), p + V((s * .03, -.055, .0)), p + V((-s * .01, -.05, -.06))], [.012, .011, 0], .8, (0, -1, .2), 0, 'ink', 0)
# its own frost: icicles under the branches, rime on the shoulders
U.use('E_Frost_0', 'weapon')
for s in (-1, 1):
    for i, L, w in ((3, .20, .026), (4, .30, .032), (7, .18, .024)): shard(BEAM[s][i] - UP * .02, (0, .05, -1), L, w, (0, -1, 0), 'el', .7)
    for i, d in ((12, (0, -.35, 1)),): shard(BEAM[s][i] - V(d) * .05, d, .26, .036, (s, 0, 0), 'el', .8)

# ------------------------------------------------------------------ element kits
hw = [{'M': frame(BEAM[s][6], BEAM[s][12] - BEAM[s][6], (s, 0, .25)) @ Matrix.Diagonal((1.35, 1.7, .52, 1)), 'bone': 'weapon', 'blade': False} for s in (-1, 1)]
U.kit(crest={'at': (0, -.74, 2.32), 'k': .95, 'rot': (-.35, 0, 0), 'bone': 'neck'}, shoulders=[{'at': TR.at(-.36, s * .62, .04), 's': s, 'k': .95, 'bone': 'chest'} for s in (-1, 1)] + [{'at': TR.at(.70, s * .60, .04), 's': s, 'k': .85, 'bone': 'body', 'first': False} for s in (-1, 1)],
      weapon=hw, sign=[{'M': side((s * .60, .36, 1.52), s) @ Matrix.Diagonal((.62, .62, .62, 1)), 'bone': ('rug_R', 'rug_L')[s > 0], 'on': [CL[(s + 1) // 2]]} for s in (-1, 1)],
      back={'at': (0, -.10, 1.86), 'k': .85, 'bone': 'chest'}, feet={'k': 1.45})

# ------------------------------------------------------------------ its moves
O = U.old; R, Lo, merge, feet, follow, gait, timeline, play, Sec = (O[k] for k in ('R', 'Lo', 'merge', 'feet', 'follow', 'gait', 'timeline', 'play', 'S')); RIG = O['RIG']; sin, cos = math.sin, math.cos
SEC = [Sec(b, 1, [('body', 'r', 1, 1.0), ('body', 'l', 0, 2.0)], gain=1.0, hz=1.9, zeta=.3, lim=.4) for b in ('rug_R', 'rug_L')] + [Sec(b, 0, [('body', 'r', 0, 1.0), ('body', 'l', 1, 1.0)], gain=.8, hz=1.8, zeta=.3, lim=.4) for b in ('rug_R', 'rug_L')]
for b, g in (('wool_R', .9), ('wool_L', .9), ('woolb_R', 1.2), ('woolb_L', 1.2)): SEC += [Sec(b, 0, [('neck', 'r', 0, 1.0), ('head', 'r', 0, 1.0), ('body', 'l', 2, -1.5), ('body', 'l', 1, 1.0)], gain=g, hz=1.3, zeta=.28, lim=.7), Sec(b, 2, [('neck', 'r', 2, 1.0), ('head', 'r', 2, 1.0), ('head', 'r', 1, .6)], gain=g, hz=1.3, zeta=.28, lim=.7)]
SEC += [Sec('beard', 0, [('neck', 'r', 0, 1.0), ('body', 'l', 1, 1.0)], gain=.5, hz=2.2, zeta=.35, lim=.3), Sec('tail', 0, [('body', 'r', 0, 1.0), ('body', 'l', 2, 2.0)], gain=1.2, hz=2.4, zeta=.3, lim=.6)]
STAND = merge(O['rb'].ZERO, {'neck': R(.02)}); PI2 = 2 * pi
def rib_wave(f, n, k=1): t = PI2 * k * f / n; return {q + sd: R(a * sin(t + p + s * .5), 0, .10 * sin(t + p + 1)) for q, a, p in (('wool', .10, 0), ('woolb', .20, -1.1)) for s, sd in SD}
def act_idle(u):
    n = 96
    def pose(f):
        t = PI2 * f / n; b = sin(2 * t); look = sm(.12, .26, f / n) - sm(.58, .74, f / n); paw_ = max(0, sin(PI2 * (f / n - .74) / .22)) if .74 < f / n < .85 else 0
        return merge(STAND, {'body': {'l': (.012 * sin(t), 0, -.012 + .010 * b), 'r': (0, .010 * sin(t), 0)}, 'chest': {'s': (1 + .014 * b, 1, 1 + .012 * b)}, 'neck': R(-.05 * look + .03 * b * .6, 0, .30 * look), 'head': R(.05 * look + .025 * sin(2 * t - .6), .10 * look, .26 * look),
            'tail': R(-.5 * max(0, sin(6 * t)) * (1 if .3 < f / n < .5 else 0)), 'crys': {'r': (0, 0, .35 * sin(t)), 'l': (0, 0, .025 * sin(2 * t))}}, rib_wave(f, n, 2), feet(fL=(0, -.06 * paw_, .10 * paw_, .5 * paw_)))
    play(u, RIG, pose, n, loop=True, sec=SEC, step=2)
def act_walk(u):          # a high-stepping trot: opposite feet together, the head carried still
    n = 28
    def pose(f):
        t = f / n; w = PI2 * t
        P = merge(STAND, {'body': {'l': (0, 0, -.045 + .045 * sin(2 * w + 1.2)), 'r': (.025 * sin(2 * w + .4), .02 * sin(w), .02 * cos(w))}, 'chest': R(.02 * sin(2 * w + 1), 0, -.03 * cos(w)), 'neck': R(.07 + .055 * sin(2 * w - .4)), 'head': R(-.03 - .055 * sin(2 * w - .7)),
            'tail': R(-.25 + .1 * sin(2 * w)), 'crys': {'r': (0, 0, .3 * sin(w)), 'l': (0, 0, .03 * sin(2 * w))}}, rib_wave(f, n, 1))
        for k, ph in (('fR', 0.), ('hL', .04), ('fL', .5), ('hR', .54)): P['ik:' + k] = gait(t + ph, .86, .30 if k[0] == 'f' else .20, duty=.5, pitch=.9)
        return P
    play(u, RIG, pose, n, loop=True, sec=SEC, step=1)
def act_attack(u):        # gathers itself, drops its crown and drives it up and through
    low = merge(STAND, {'body': {'l': (0, .24, -.16), 'r': (.10, 0, 0)}, 'chest': R(.10), 'neck': R(.62, 0, .12), 'head': R(.55, .1, .10)}, feet(fR=(0, .05, 0), fL=(0, -.04, 0)))
    hit = merge(STAND, {'body': {'l': (0, -.40, -.05), 'r': (.02, 0, -.04)}, 'chest': R(.04, 0, -.05), 'neck': R(.52, 0, -.10), 'head': R(.48, -.10, -.08), 'jaw': R(.25)}, feet(fR=(0, -.46, 0, .05), fL=(0, -.30, .03, .2), hR=(0, -.06, 0, .25), hL=(0, -.02, 0, .25)))
    toss = merge(STAND, {'body': {'l': (0, -.34, .06), 'r': (-.14, 0, .04)}, 'chest': R(-.10), 'neck': R(-.30, 0, .12), 'head': R(-.35, .15, .10), 'jaw': R(.2)}, feet(fR=(0, -.46, 0, .05), fL=(0, -.36, .16, .7), hR=(0, -.06, 0, .2), hL=(0, -.02, 0, .2)))
    at = timeline([(0, STAND), (8, low), (10, merge(low, {'body': Lo(0, .03, -.02)})), (14, hit), (18, toss), (24, merge(STAND, {'body': Lo(0, -.14, -.02), 'neck': R(.05)}, feet(fR=(0, -.22, .10, .4)))), (32, STAND)], linear=(10,)); play(u, RIG, at, 32, sec=SEC)
def act_ability(u):       # rears to its full height, crown thrown back, and strikes the ground with both forefeet
    crouch = merge(STAND, {'body': {'l': (0, .10, -.14), 'r': (.06, 0, 0)}, 'neck': R(.22), 'head': R(.15)})
    rear = merge(STAND, {'body': {'l': (0, .30, .20), 'r': (-.72, 0, 0)}, 'chest': R(-.10), 'neck': R(.12), 'head': R(.38), 'jaw': R(.35)}, feet(fR=(0, -.02, 1.28, .5), fL=(0, .16, 1.05, 1.0)))
    crash = merge(STAND, {'body': {'l': (0, -.14, -.17), 'r': (.09, 0, 0)}, 'chest': R(.10), 'neck': R(.30), 'head': R(.18), 'jaw': R(.2)}, feet(fR=(-.03, -.22, 0), fL=(.03, -.22, 0)))
    at = timeline([(0, STAND), (4, crouch), (9, rear), (11, merge(rear, {'body': R(-.04)})), (14, crash), (17, merge(crash, {'body': Lo(0, .02, -.03)})), (23, merge(STAND, {'neck': R(-.18), 'head': R(-.12)})), (33, STAND)], linear=(11,)); play(u, RIG, at, 33, sec=SEC)
def act_die(u):           # the forelegs give, it kneels under its crown, then lies down on its side
    hit = merge(STAND, {'body': {'l': (0, .16, .03), 'r': (-.16, .04, 0)}, 'neck': R(-.35, 0, .2), 'head': R(-.30), 'jaw': R(.4)}, feet(fR=(0, .02, .25, .5)))
    kneel = merge(STAND, {'body': {'l': (.02, -.04, -.44), 'r': (.36, .04, 0)}, 'chest': R(.08), 'neck': R(-.05), 'head': R(.25), 'jaw': R(.15)}, feet(fR=(0, .42, .05, 1.5), fL=(0, .34, .03, 1.4)))
    down = merge(STAND, {'body': {'l': (.30, .02, -1.26), 'r': (.04, -1.40, .05)}, 'neck': R(.25, 0, .10), 'head': R(-.15, 0, .15), 'jaw': R(.15), 'tail': R(.3)}, follow(1.), feet(fR=(.04, -.12, .30, .8), fL=(0, .10, .42, 1.0), hR=(.03, -.20, .22, .4), hL=(0, -.05, .34, .5)))
    bnc = merge(down, {'body': {'l': (0, 0, .05), 'r': (0, .06, 0)}, 'neck': R(-.08)})
    at = timeline([(0, STAND), (5, hit), (15, kneel), (18, merge(kneel, {'body': Lo(0, 0, .03)})), (24, kneel), (35, down), (38, bnc), (41, down), (60, down)], linear=(24,)); play(u, RIG, at, 60, sec=SEC)
U.finish(actions=[('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)], hit=14, ability_hit=14)
