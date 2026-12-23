"""Spark Drone, Ink Legend: a clockwork hornet: one glaring lamp under swept brows, a hull like a thorn, four scythes for a rotor and a sting of two
hooks with the live spark held between them. Silver: edges on every blade, a pair of streamers. The lightning rods on its brow are its own element's."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_automata_ink import *
Z = 1.95
U = InkUnit('spark_drone', {'key': (0, .62, Z - .09), 'rib': (0, .34, Z - .04), 'rib2': (0, .74, Z - .12), 'vane_R': (-.32, .02, Z - .04), 'vane_L': (.32, .02, Z - .04)})
U.palette(iron=('#62667e', '#393a50', '#17151f'))
H = {k: V(v) for k, v in U.H.items()}

# ------------------------------------------------------------------ the hull: a thorn lying on its side (angle 0 on top, + to its left)
U.use('base', 'body'); HM = frame((0, -.40, Z), (0, 1, 0), (0, 0, 1))
B = Hull([(0, .20, .22, .20, 0, 0), (.06, .28, .30, .28, .01, 0), (.22, .355, .37, .34, .05, 0), (.38, .345, .36, .32, .06, 0), (.56, .265, .29, .24, .06, .01), (.74, .20, .22, .18, .05, .035), (.92, .125, .14, .115, .03, .065), (1.0, .07, .08, .07, 0, .075)], HM, 2.1, 16)
B.body('iron', 1.4)
wv = lambda q, s: (q * s + 1) / 2       # 0 on the spine, 1 at the belly
for s in (-1, 1):       # the shell, then an abdomen of lapped rings, each running out to a point on the spine
    for z0, z1, off, a1 in ((.70, .97, .014, 1.9), (.50, .80, .024, 1.85)):
        f = lambda q, z1=z1: z1 + .06 * (1 - wv(q, s)) - .10 * wv(q, s) ** 2; B.plate(s * .02, s * a1, z0, f, off, ENAMEL, 'ink', 1.2, 5, 2, .022, .016); B.edge(s * .02, s * a1, f, off + .022, .017, .020, 'metal', .7, 6)
    f = lambda q: .64 - .15 * wv(q, s) ** 1.4; B.plate(s * .03, s * 1.92, .06, f, .038, ENAMEL, 'ink', 1.4, 6, 4, .026, .018); side = F.new[-1]; B.edge(s * .03, s * 1.92, f, .058, .026, .026, 'metal', .8, 7)
    globals()['pl%d' % (s > 0)] = side
    B.edge(s * 1.93, s * .04, .085, .046, .022, .022, 'metal', .7, 7)
    for z0, k in ((.30, 1.), (.48, .8), (.66, .7)): B.edge(s * 2.05, s * pi, z0, .008, .028 * k, .030 * k, 'dark', .7, 4)
    detail(rivet(B.at(s * 1.72, .17, .045), B.nrm(s * 1.72, .17), .030)); rivet(B.at(s * 1.74, .40, .045), B.nrm(s * 1.74, .40), .030)
leaf([B.at(0, .06, .035), B.at(0, .26, .062), B.at(0, .50, .064), B.at(0, .78, .12)], [.020, .046, .044, 0], .9, (0, 0, 1), 0, 'metal', .9)
leaf([B.at(pi, .02, .0), B.at(pi, .10, .04), B.at(pi, .28, .05), B.at(pi, .46, .10)], [.03, .055, .04, 0], .8, (0, 0, -1), 0, 'metal', .8)
# the mast
block(Matrix.Translation((0, 0, Z + .34)), [(0, .13, .13, .15, .02), (.05, .10, .10, .12, .02), (.10, .055, .055, .055, 0), (.20, .045, .045, .045, 0)], 'iron', 1., 2.2, 8, 20)
U.use('base', 'key'); key(frame((0, .61, Z - .09), (0, 1, 0), (0, 0, 1)) @ Matrix.Rotation(.6, 4, 'Z'), .95, 'metal', 1.)

# ------------------------------------------------------------------ the lamp and its brows
U.use('base', 'head'); LM = frame((0, -.47, Z + .0), (0, -.10, 1), (0, -1, -.10)); T(loft([[LM @ V((S(a) * r, y, C(a) * r)) for a in [2 * pi * i / 12 for i in range(12)]] for r, y in ((.24, .16), (.245, .02), (.20, .0))], smooth=30), 'ink', .8)
lamp(LM, .235, None, 'metal', 12, ink=1.2)
for s in (-1, 1):       # cheek plates that close round the lamp, a stud in each
    keep(leaf([LM @ V((s * .245, .02, .10)), LM @ V((s * .285, -.04, -.03)), LM @ V((s * .20, -.075, -.19)), LM @ V((s * .05, -.10, -.27))], [.035, .066, .062, 0], .5, (s * .6, -1, -.1), 0, 'plate', 1.1), 1.4)
    rivet(LM @ V((s * .30, -.055, -.05)), (s * .6, -1, 0), .024); leaf([LM @ V((s * .23, .06, .02)), LM @ V((s * .33, .10, -.03)), LM @ V((s * .40, .30, -.02))], [.03, .05, 0], .6, (s, -.3, 0), 0, 'metal', .8)
for s in (-1, 1):
    b = lambda x, y, z: V((s * x, y, Z + z))
    keep(leaf([b(.0, -.60, .055), b(.15, -.585, .16), b(.32, -.44, .285), b(.46, -.16, .46)], [.050, .088, .072, 0], .55, (s * .35, -1, .75), 0, 'plate', 1.3), 1.5)
    leaf([b(.02, -.615, .035), b(.17, -.60, .115), b(.33, -.45, .225)], [.012, .022, 0], .9, (s * .35, -1, .4), 0, 'metal', .6)
    p, d = b(.135, -.47, .24), V((s * .42, -.25, 1)).normalized()       # the lightning rods
    T(tube([p - d * .05, p + d * .13, p + d * .20 + V((s * .03, .02, 0)), p + d * .30 + V((s * .10, .06, 0))], [.016, .015, .014, .012], 6, 7), 'dark', .7); limb(p + d * .02, p + d * .12, [(0, .020), (.2, .036), (.45, .020), (.55, .036), (.8, .020), (1, .030)], 'dark', 6, .5, 0, smooth=0)
    q = p + d * .30 + V((s * .10, .06, 0)); leaf([q - d * .03, q + d * .02, q + d * .09 + V((s * .03, 0, 0))], [.018, .034, 0], .8, (0, -1, 0), 0, 'glow', .5)
leaf([LM @ V((0, -.10, -.235)), LM @ V((0, -.13, -.30)), LM @ V((0, -.03, -.40))], [.060, .062, 0], .6, (0, -1, -.3), 0, 'plate', 1.)

# ------------------------------------------------------------------ the rotor: four scythes
U.use('base', 'rotor'); rp = H['rotor']
block(Matrix.Translation(rp), [(-.05, .075, .075, .075, 0), (.02, .095, .095, .095, 0), (.05, .07, .07, .07, 0)], 'iron', .9, 2., 8, 0); leaf([rp + V((0, 0, .03)), rp + V((0, 0, .08)), rp + V((0, 0, .17))], [.05, .05, 0], 1., (0, -1, 0), 0, 'metal', .8)
for k in range(4):
    a = pi / 2 * k + .35; d, f = V((C(a), S(a), 0)), V((-S(a), C(a), 0)); up = UP - f * .38; P = lambda r, q, z=0.: rp + d * r + f * q + V((0, 0, z))
    keep(leaf([P(.04, 0), P(.20, .045, .005), P(.40, .035, .012), P(.56, -.03, .02), P(.67, -.15, .03)], [.030, .078, .090, .062, 0], .22, up, 0, ENAMEL, 1.2), 1.6)
    keep(leaf([P(.10, .055, .012), P(.22, .118, .020), P(.41, .115, .030), P(.585, .035, .032), P(.69, -.16, .034)], [.010, .020, .024, .022, 0], .8, up, 0, 'metal', .8), 1.4)

# ------------------------------------------------------------------ the vanes: daggers swept back
for s, sd in ((-1, '_R'), (1, '_L')):
    U.use('base', 'vane' + sd); b = H['vane' + sd]; q = lambda x, y, z: b + V((s * x, y, z)); T(ball(.075, b + V((s * .02, 0, 0)), (1, 1.2, 1), 7, 5), 'ink', .5); cog(frame(b + V((s * .055, 0, 0)), (s, 0, 0), (0, 0, 1)), .095, 8, .02, 'metal', .7)
    keep(leaf([q(.05, 0, .01), q(.20, .03, .035), q(.38, .17, .07), q(.52, .50, .13)], [.060, .125, .105, 0], .25, (-s * .25, 0, 1), 0, ENAMEL, 1.2), 1.5); keep(leaf([q(.06, -.06, .02), q(.23, -.07, .05), q(.435, .09, .085), q(.56, .53, .14)], [.016, .026, .028, 0], .8, (-s * .25, 0, 1), 0, 'metal', .7), 1.3)
    leaf([q(.04, .06, -.03), q(.16, .17, -.05), q(.29, .46, -.05)], [.040, .066, 0], .35, (0, 0, 1), 0, 'plate', .9)

# ------------------------------------------------------------------ legs, tucked under it like a hornet's
U.use('base', 'body')
for s in (-1, 1):
    for y, out, bk, k in ((-.10, .30, -.10, 1.), (.12, .33, .16, 1.1), (.30, .24, .34, .9)):
        a, b, c = V((s * .20, y, Z - .235)), V((s * (.20 + out * .62 * k), y + bk * .55, Z - .225 - .10 * k)), V((s * (.20 + out * .40 * k), y + bk * 1.5, Z - .235 - .33 * k))
        leaf([a, a.lerp(b, .55) - UP * .01, b], [.026, .034, .024], .8, (0, -.3, -1), 0, 'iron', .8); keep(leaf([b - (c - b) * .10, b.lerp(c, .35) + V((s * .02, 0, 0)), c], [.024, .036, 0], .6, (s, -.6, 0), 0, 'metal', .8), 1.3); T(ball(.028, b, 1, 6, 4, 0), 'iron', .5)
for i in range(10):       # a ruff of steel points behind the lamp
    a = 2 * pi * (i + .5) / 10; q = lambda r, y: LM @ V((S(a) * r, y, C(a) * r)); d = LM.to_3x3() @ V((S(a), 0, C(a)))
    if C(a) < .85: leaf([q(.23, .10), q(.30, .13), q(.375, .235)], [.05, .052, 0], .4, (LM.to_3x3() @ V((S(a) * .5, -1, C(a) * .5))), 0, 'metal', .7)

# ------------------------------------------------------------------ the sting
U.use('base', 'weapon'); K, TP = H['weapon'], H['tip']; ax = (TP - K).normalized(); W = frame(K, ax, (0, -1, 0)); L = (TP - K).length; T(ball(.12, K + V((0, 0, .02)), (1, 1, .9), 8, 6), 'ink', .8)
block(W, [(-.05, .15, .15, .15, .02), (.05, .13, .13, .13, .02), (.09, .07, .07, .07, 0), (.20, .05, .05, .05, 0)], 'iron', 1., 2.2, 8, 20)
for i in range(3): z = .115 + .055 * i; r = .115 - .018 * i; T(loft([[W @ p for p in ring((0, 0, z + dz), r * k, r * k, 8)] for dz, k in ((-.024, .62), (0, 1), (.024, .62))], smooth=0), 'dark', .7)
for s in (-1, 1):
    keep(leaf([W @ V((s * .03, 0, .20)), W @ V((s * .155, 0, .27)), W @ V((s * .185, -.01, .40)), W @ V((s * .11, -.03, .54)), W @ V((s * .012, -.05, .62))], [.045, .056, .048, .034, 0], .75, (0, -1, 0), 0, 'steel', 1.1), 1.6)
    leaf([W @ V((s * .13, -.03, .235)), W @ V((s * .20, -.035, .28)), W @ V((s * .27, 0, .20))], [.03, .036, 0], .7, (0, -1, 0), 0, 'metal', .8)
leaf([W @ V((0, .08, .16)), W @ V((0, .15, .28)), W @ V((0, .09, .47))], [.035, .045, 0], .6, (1, 0, 0), 0, 'steel', .9)
U.use('base', 'tip'); c = TP + V((0, 0, -.0)); T(ball(.052, c, 1, 6, 4, 0), 'glow', .5)
for i in range(6): a = 2 * pi * i / 6 + .2; d = V((C(a), .5 * S(a * 2 + 1), S(a))).normalized(); keep(leaf([c, c + d * .06, c + d * (.17 if i % 2 else .115)], [.020, .030, 0], .7, d.cross((0, 1, .1)).cross(d), 0, 'el', .6), 1.5)
U.use('base', 'arcs')       # shown only in its ability (the clip scales them)
for i in range(5): a = 2 * pi * i / 5 + .3; d = V((C(a), S(a), 0)); bolt(V((0, 0, Z + .30)) + d * .46, d * .35 - UP, d.cross(UP), .78, .055, d, 4, .20)

# ------------------------------------------------------------------ two streamers
for s in (-1, 1):
    U.use('base', 'rib'); Pth = spline([(s * .20, .30, Z - .02), (s * .27, .58, Z - .05), (s * .25, .92, Z - .20), (s * .34, 1.24, Z - .24)], 41); acr = V((s * .55, 0, .80)).normalized()
    def st(u, v): a = u * 2 - 1; t = v * (1 - .22 * abs(a)) * 40; i = min(int(t), 39); c = Pth[i].lerp(Pth[i + 1], t - i); t /= 40; return c + acr * a * (.050 + .095 * S(min(1, t * 1.25) * pi / 2)) + V((0, 0, .03 * S(t * 7) * t))
    U.chain(keep(sheet(st, 4, 7, .010, 'team', 'team', 1.4, 50, ref=(-s * .5, .7, Z - .9)), 1.6), 'rib', 'rib2', axis=(0, 1, 0))
U.use('base', 'body')
for s in (-1, 1): leaf([(s * .20, .22, Z - .02), (s * .235, .33, Z - .015), (s * .26, .46, Z - .03)], [.03, .070, .01], .6, (s, 0, .4), 0, 'metal', .8)

# ------------------------------------------------------------------ worn
U.use('W_0', 'body'); leaf([B.at(a, z, .062) for a, z in ((-.55, .10), (-.80, .20), (-.62, .27), (-.95, .42))], [.026, .016, .014, 0], .4, (-.7, 0, .7), 0, 'ink', 0); leaf([B.at(a, z, .062) for a, z in ((1.1, .12), (1.3, .24), (1.15, .32), (1.4, .44))], [.022, .014, .014, 0], .4, (1, 0, .3), 0, 'ink', 0)
p = B.at(-1.0, .34, .03); d = V((-.75, .35, .45)).normalized(); T(tube([p - d * .05, p + d * .30], [.010, .010], 5, 2), 'wood', .6)
for k in (0, 1): n = Matrix.Rotation(k * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .18, p + d * .24, p + d * .33], [.004, .032, .024], .12, n, 0, 'fur', .5)
U.use('W_0', 'head'); leaf([LM @ V((x, -.085, z)) for x, z in ((.02, .16), (.05, .06), (.01, .01), (.06, -.10))], [.012, .008, .007, 0], .4, (0, -1, 0), 0, 'ink', 0)

# ------------------------------------------------------------------ the elements: along the spine, on the vanes, down the sting
def on_side(s): c, n = B.at(s * 1.05, .26, .062), B.nrm(s * 1.05, .26); return frame(c, V((0, .25, 1)) - n * V((0, .25, 1)).dot(n), n)
U.kit(crest={'at': (0, .07, Z + .27), 'k': (1.25, 1.3, 1.05), 'rot': (-.80, 0, 0), 'bone': 'body'}, shoulders=[{'at': H['vane' + sd] + V((s * .13, .06, .06)), 's': s, 'bone': 'vane' + sd, 'first': True, 'k': 1.0} for s, sd in ((-1, '_R'), (1, '_L'))],
      weapon=[{'M': W @ Matrix.Translation((s * .165, -.035, .16)) @ Matrix.Rotation(-s * .12, 4, 'Y') @ Matrix.Diagonal((s * 1.4, 1.8, .40, 1)), 'bone': 'weapon', 'blade': False} for s in (-1, 1)],
      sign=[{'M': on_side(s) @ Matrix.Diagonal((.62, .9, .62, 1)), 'bone': 'body'} for s in (-1, 1)], back={'at': (0, .26, Z + .02), 'k': (1.15, 1.1, .92), 'bone': 'body'}, feet=None)
for k in range(4):      # its own: sparks off the ends of the blades
    a = pi / 2 * k + .35; d, f = V((C(a), S(a), 0)), V((-S(a), C(a), 0)); e = rp + d * .60 + f * .0 + V((0, 0, .03))
    U.use('E_Storm_1', 'rotor'); bolt(e, d * .75 - f, d * .7 + f, .26, .034, UP, 2, .22)
    U.use('E_Storm_2', 'rotor'); bolt(e - d * .10, d - f * .45, f + d * .3, .44, .048, UP, 3, .20)
for s in (-1, 1):
    U.use('E_Storm_1', 'head'); bolt(V((s * .30, -.42, Z + .55)), (-s, 0, -.02), (0, 0, 1), .58 if s < 0 else .01, .030, (0, -1, 0), 4, .16) if s < 0 else None
U.finish()
