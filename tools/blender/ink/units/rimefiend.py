"""Rimefiend, Ink Legend: a crouching archer hung between two great curled horns, a split cloak like a swallow's tail, and a bow that is one long splinter.
Frost, Silver, ranged. Wine and charcoal hide, bone horns; bow in his right hand, ice from his left (the ability grows a cluster of splinters in that claw)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_demons_ink import *
U = InkUnit('rimefiend', plus({'cape': ('chest', (0, .13, 1.50)), 'cape2': ('cape', (0, .27, 1.08))}))
spring(U, cape=dict(w=.42, z=.5, g=.55, kv=(5, 0, 0)), cape2=dict(w=.36, z=.45, g=.5, kv=(3, 0, 0)))
U.palette(skin=('#80586f', '#4e304c', '#201227'), skinD=('#4b4259', '#2b2438', '#120e1a'), own=('#5c5470', '#37304a', '#15111f'))
H = U.H; g = U.old; G, NOCK, HEADC = V(g['G']), V(g['NOCK']), V((0, -.065, 1.745)); QT, QB, TIP, BR = V(g['QTOP']), V(g['QBOT']), g['BOW_TIP'], g['BRACE']

# ------------------------------------------------------------------ legs, hips, tail
for s, sd in ((-1, '_R'), (1, '_L')):
    kn, hk, an = [V(q) for q in g['digi_joints']((s * .15, 0, .95))]
    U.use('base'); th, sh, _ = leg(U, sd, H['thigh' + sd], kn, hk, an)
    U.use(None, 'thigh' + sd); crack([th], [(s * .27, -.10, .86), (s * .28, -.13, .79), (s * .27, -.10, .74), (s * .28, -.17, .66), (s * .25, -.16, .60)], .013)
    U.use(None, 'shin' + sd); d = hk - kn     # silver greave, pointed over the knee
    leaf([kn + V((s * .008, -.052, -.13)), kn + V((s * .008, -.078, -.02)), kn + V((s * .012, -.070, .10)), kn + V((s * .02, -.075, .19))], [.012, .058, .044, 0], .5, (s * .15, -1, .15), 0, 'metal', .9, 30)
U.use('base', 'hips')
T(loft([kr((0, .005, z), rx, yf, yb, .012, 14) for z, rx, yf, yb in ((.86, .10, .10, .10), (.93, .155, .125, .135), (1.0, .150, .115, .125), (1.08, .122, .095, .10))], smooth=50), 'skinD', 1.1)
T(loft([kr((0, 0, z), rx, yf, yb, .02, 16) for z, rx, yf, yb in ((.985, .165, .130, .140), (.995, .172, .138, .146), (1.045, .158, .124, .132), (1.052, .14, .11, .115))], smooth=30), 'leather', .9)
T(move(plate([(-.055, .0), (-.03, .042), (0, .06), (.03, .042), (.055, 0), (0, -.075)], .022, crown=.016, smooth=20), (0, -.158, 1.018)), 'metal', .7)
for s in (-1, 1):
    for i, (a, L) in enumerate(((1.05, .24), (1.65, .20))):     # tassets: two dark blades on each hip
        c = V((s * S(a) * .165, -C(a) * .135, 1.02)); o = V((s * S(a), -C(a), 0)); leaf([c, c + o * .035 - UP * L * .45, c + o * .055 - UP * L], [.045, .055, 0], .22, o, 0, 'metal' if i == 0 else 'own', .8, 0)
tail(U, [(0, .10, .95), (0, .30, .82), (0, .52, .60), (.03, .78, .36), (.10, .98, .26)], .062, ('tail', 'tail2', 'tail3'), spines=5,
     tip=lambda p, d: (leaf([p - d * .06, p + d * .06, p + d * .13, p + d * .30], [.016, .035, .075, 0], .35, (0, 0, 1), 0, 'el', .9, 0), leaf([p - d * .06, p + d * .06, p + d * .13, p + d * .30], [.016, .025, .050, 0], .35, (1, 0, 0), 0, 'dark', .9, 0)))
U.use('base', 'tab_F'); fr = rag((0, -.150, 1.0), [(0, -.150, 1.01), (0, -.205, .84), (0, -.215, .64), (0, -.225, .40)], .105, .155, 0, folds=2.5, amp=.022, nu=10, nv=7, zig=.10, pt=.18, curve=.03)
U.use('base', 'tab_B')
for s in (-1, 1): rag((s * .06, .14, 1.0), [(s * .07, .140, 1.01), (s * .115, .185, .82), (s * .15, .21, .60)], .062, .075, 0, folds=1.5, nu=5, nv=5, zig=.2, out=(0, 1, 0), pt=.2)

# ------------------------------------------------------------------ body, mantle, split cloak
U.use('base', 'chest')
def tor(z, rx, yf, yb, keel=0., y=0.): return kr((0, y, z), rx, yf, yb, keel, 16, 0, 2.3)
body = T(loft([tor(1.02, .118, .09, .095), tor(1.10, .104, .085, .088), tor(1.18, .118, .098, .095, .012), tor(1.30, .172, .132, .118, .028), tor(1.41, .218, .142, .135, .03), tor(1.49, .198, .108, .135, .012), tor(1.54, .12, .085, .10), tor(1.60, .08, .07, .08)], smooth=50), 'skin', 1.2)
U.soft(body, lambda c: {'hips': 1 - sm(1.03, 1.12, c.z), 'spine': sm(1.03, 1.12, c.z) * (1 - sm(1.16, 1.30, c.z)), 'chest': sm(1.16, 1.30, c.z)})
crack([body], [(.02, -.3, 1.36), (-.015, -.3, 1.29), (.018, -.3, 1.25), (-.02, -.3, 1.18), (.0, -.3, 1.12)], .016)
for s in (-1, 1): crack([body], [(s * .03, -.3, 1.30), (s * .075, -.25, 1.285), (s * .11, -.2, 1.245)], .010); crack([body], [(s * .03, -.3, 1.23), (s * .065, -.25, 1.205), (s * .09, -.2, 1.17)], .009, 'ink')
sweep([(0, .02, 1.50), (0, -.015, 1.60), (0, -.03, 1.68)], [(.085, .075, .10), (.066, .065, .085), (.06, .06, .075)], 'ink', n=10, ink=.6)
mn = mantle((0, .0, 1.575), .085, .515, 1.225, 9, .04, lift=.11, squash=.50, yb=.04, po=.56)
U.soft(mn, lambda c: (lambda w: {'chest': 1 - w, ('arm_L' if c.x > 0 else 'arm_R'): w})(.85 * sm(.18, .34, abs(c.x))))
U.use('base', 'chest'); tuft_ring((0, .02, 1.60), 13, .075, .080, w=.044, drop=.075, tilt=.03)
for s in (-1, 1):
    def tl(u, v, s=s):      # one tail of the cloak: from the shoulder blade out and down to a point
        a = u; f = abs(S(u * 2.5 * pi)); t = v * (1 - .16 * (1 - f) - .20 * abs(u - .55)); y = .135 + .20 * t ** .8 - .19 * a * a * (1 - .35 * t); w0, w1 = mix(.0, .25, a), mix(.07, .42, a)
        return V((s * mix(w0, w1, t ** .9), y + .05 * (f - .5) * t ** .7, 1.50 - 1.16 * t - .05 * a * (1 - t)))
    U.chain(sheet(tl, 10, 9, .011, 'team', 'lining', 1.5, 50), 'cape', 'cape2')
for i, (z, L) in enumerate(((1.50, .22), (1.40, .27), (1.29, .24))): U.use('base', 'chest'); leaf([(0, .10, z), (0, .17, z + L * .35), (0, .235 + .03 * i, z + L)], [.042, .036, 0], .6, XX, 0, 'skinD', .8, 0)

# ------------------------------------------------------------------ head: the horns are the unit
M = at(HEADC, 1.06); sk = head(U, M, ears=.62)
U.use('base', 'head')
for s in (-1, 1):
    ram(s, (0, HEADC.y + .085, HEADC.z + .055),   .162, .135, -.55, 4.35,   .055, .30, .074, bands=8, till=.80, tip='el')
    for i in (0, 1): b = HEADC + V((s * (.038 + .05 * i), -.05 + .05 * i, .125 - .01 * i)); leaf([b, b + V((s * .012, -.015, .05)), b + V((s * .02, .03, .13 - .03 * i))], [.018, .015, 0], .8, (s * .4, -1, .2), 0, 'skinD', .6, 0)

# ------------------------------------------------------------------ arms
for s, sd in ((-1, '_R'), (1, '_L')):
    sh, el, hn = H['arm' + sd], H['fore' + sd], H['hand' + sd]; a, f = arm(U, sd, sh, el, hn, w=.92)
    U.use('base', 'arm' + sd)
    pauldron(sh + V((s * .055, 0, .075)), s, .235, .135, -.02, .13, pal='own', tz=-.028, nu=6, nv=3); pauldron(sh + V((s * .03, 0, .075)), s, .20, .130, .07, .12, pal='metal', hook=.06, nu=6, nv=3, trim=False, spine=False)
    U.use('base', 'fore' + sd); d = (hn - el).normalized()
    limb(el + d * .06, hn - d * .015, [(0, .058), (.10, .070), (.55, .058), (1., .046)], 'own', 10, 1., .35, (s * .8, -.6, .1), 35)
    for t in (.12, .88): limb(el + d * (.05 + .15 * t), el + d * (.075 + .15 * t), [(0, .066 - .012 * t), (.5, .074 - .012 * t), (1, .066 - .012 * t)], 'metal', 10, .6, .35, (s * .8, -.6, .1), 25)
U.use('base', 'hand_R'); grip(grip_frame(G, (0, -1, 0), H['fore_R']), -1, 1.12)
U.use('base', 'hand_L'); claws(frame(H['hand_L'] + V((0, 0, -.02)), (0, -.12, -1), (.75, -.65, 0)), 1, 1.12)

# ------------------------------------------------------------------ the bow: a dark grip, two splinters
LINE = [(-.028, .05), (-.055, .20), (-.035, .40), (.05, .585), (.155, .72), (BR, TIP), (.245, .95), (.15, 1.06)]
for z1, bn in ((1, 'limbU'), (-1, 'limbD')):
    U.use('base', bn); P = [G + V((0, y, z1 * z)) for y, z in LINE]
    keep(leaf(P, [.030, .046, .050, .044, .036, .030, .026, 0], .42, XX, 0, 'own', 1.2, 0), 1.6)
    Q = [G + V((0, y - w, z1 * z)) for (y, z), w in zip(LINE, (.02, .05, .058, .054, .046, .032))]; leaf(Q, [.004, .024, .030, .026, .018, 0], .75, XX, 0, 'el', .7, 0)
    for z, L in ((.27, .17), (.46, .14)): b = G + V((0, -.075 + (.03 if z > .3 else 0), z1 * z)); leaf([b, b + V((0, -L * .30, z1 * L * .55)), b + V((0, -L * .55, z1 * L * 1.25))], [.018, .020, 0], .6, XX, 0, 'el', .7, 0)
    e = G + V((0, BR, z1 * TIP)); T(ball(.028, e + V((0, -.004, 0)), (1, 1, .8), 6, 4, 0), 'metal', .6); q = G + V((0, -.05, z1 * .16)); T(ball(.040, q, (.8, 1.35, .55), 8, 4, 20), 'metal', .6)
for s, bn in ((1, 'strU'), (-1, 'strD')): U.use('base', bn); T(tube([H[bn], V(g['MID'])], [.009, .009], 4, 2), 'mark', .5)
U.use('base', 'bow'); T(loft([kr(G + V((0, y, z)), .024, .038, .032, .01, 8) for y, z in ((-.045, -.17), (-.012, -.07), (0, 0), (-.012, .07), (-.045, .17))], smooth=40), 'leather', .8)

# ------------------------------------------------------------------ arrow, quiver, the ability's cluster
def arrow(p, d, L, bone, big=1.):
    U.use('base', bone); p, d = V(p), V(d).normalized(); x = d.orthogonal().normalized(); T(tube([p, p + d * L], [.0105, .0105], 5, 2), 'leather', .5); leaf([p + d * (L - .04), p + d * (L + .05 * big), p + d * (L + .20 * big)], [.014, .036 * big, 0], .5, x, 0, 'el', .7, 0)
    for a in (0, 1): leaf([p + d * .02, p + d * .06, p + d * .18], [.030, .034, .003], .12, Matrix.Rotation(a * pi / 2, 3, d) @ x, 0, 'mark', .5, 0)
arrow(NOCK, (0, 0, 1), .80, 'arrow')
U.use('base', 'chest'); ax = (QT - QB).normalized(); sweep([QB - ax * .05, QB, QB.lerp(QT, .5), QT], [(.02, .02, .02), (.050, .042, .042), (.056, .048, .048), (.068, .06, .06)], 'own', (0, 1, 0), .15, 8, 1.1)
sweep([QT - ax * .06, QT - ax * .05, QT + ax * .015, QT + ax * .02], [.06, .080, .086, .07], 'metal', (0, 1, 0), .15, 8, .8); T(ball(.06, QT + ax * .01, (1, 1, .25), 8, 4), 'ink', 0)
for i, (x, y) in enumerate(((-.035, .01), (.02, .035), (.035, -.02), (-.008, -.03))):
    p = QT + V((x, y, 0)); d = ax + V((x, y, 0)) * 1.2; L = .20 + .04 * (i % 2); T(tube([p, p + d * L], [.010, .010], 5, 2), 'leather', .4)
    for a in (0, 1): leaf([p + d * (L - .17), p + d * (L - .05), p + d * (L + .01)], [.004, .036, .028], .12, Matrix.Rotation(a * pi / 2 + .4, 3, ax) @ ax.orthogonal().normalized(), 0, 'mark', .5, 0)
U.use('base', 'shards'); c = H['shards']; T(ball(.07, c, 1, 6, 4, 0), 'glow', .6)
for i, d in enumerate(((0, -1, .2), (.7, -.5, .5), (-.7, -.5, .4), (.3, -.3, 1), (-.4, -.4, -.6), (.6, -.2, -.5), (0, .3, .9))): shard(c, d, .44 - .05 * (i % 3), .062, V(d).cross(UP) + V((0, -.2, 0)))
embers(U, (0, 0, 1.0))

# ------------------------------------------------------------------ worn
U.use('W_0', 'chest')
for x, z, r in ((.14, 1.42, .4), (-.10, 1.33, -.3)):
    p = V((x, .20, z)); d = V((r, 1, .35)).normalized(); T(tube([p - d * .06, p + d * .26], [.0085, .0085], 5, 2), 'leather', .6)
    for a in (0, 1): leaf([p + d * .15, p + d * .20, p + d * .28], [.004, .028, .022], .12, Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(), 0, 'fur', .5)
U.use('W_0', 'shin_L'); kn, hk, _ = [V(q) for q in g['digi_joints']((.15, 0, .95))]
for t in (.35, .48, .60): p = kn.lerp(hk, t); limb(p, p + (hk - kn).normalized() * .035, [(0, .070 - .03 * t), (.5, .082 - .03 * t), (1, .070 - .03 * t)], 'mark', 9, .6, .2)

# ------------------------------------------------------------------ element kits
bw = lambda z1: frame(G + V((0, -.095, z1 * .03)), (0, .13, z1), (1, 0, 0)) @ Matrix.Diagonal((.9, .9, .62, 1))
U.kit(crest={'at': HEADC + V((0, .01, .035)), 'k': (1.05, 1., 1.15)}, shoulders=[{'at': H['arm' + sd] + V((s * .07, .02, .13)), 's': s, 'bone': 'arm' + sd, 'k': .9} for s, sd in ((-1, '_R'), (1, '_L'))],
      weapon=[{'M': bw(1), 'bone': 'limbU', 'blade': False}, {'M': bw(-1), 'bone': 'limbD', 'blade': False}], sign={'at': (0, 0, .73), 'k': .46, 'bone': 'tab_F', 'on': [fr]}, back={'at': (0, .17, 1.45), 'k': .86}, feet={})
for g_ in F.groups:       # the light copy would melt the bolts' corners
    if g_.startswith('E_Storm'): keep(F.groups[g_], 5)
U.finish()
