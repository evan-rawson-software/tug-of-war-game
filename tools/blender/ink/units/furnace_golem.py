"""Furnace Golem, Ink Legend: a furnace with fists: the chest is one roaring mouth, the shoulders two gates of enamel, the head a small angry hood sunk
between them, and the stacks lean back like horns. Gold: broad edges, a crowned brow, three layers on the shoulder."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_automata_ink import *
U = InkUnit('furnace_golem', {'blaze_R': (-.50, .60, 2.46), 'blaze_L': (.50, .60, 2.46), 'stack_R': (-.30, .34, 1.84), 'stack_L': (.30, .34, 1.84), 'key': (0, .60, 1.52), 'head': (0, -.32, 1.96)})
U.palette(iron=('#62667e', '#393a50', '#17151f'), ownD=('#62667e', '#393a50', '#17151f'))      # ownD: the great plates, without the flash of 'iron' (it turns them white)
H = {k: V(v) for k, v in U.H.items()}

# ------------------------------------------------------------------ the boiler
U.use('base', 'chest')
B = Hull([(.80, .26, .22, .24, 0, .02), (.90, .42, .34, .36, 0, .02), (1.12, .53, .45, .46, 0, .02), (1.45, .64, .52, .54, 0, .03), (1.72, .68, .46, .58, 0, .05), (1.90, .52, .30, .50, 0, .08), (2.0, .28, .16, .30, 0, .10)], p=2.7, n=20)
B.body('ownD', 1.5)
B.band(.93, .045, .035, .012, 'metal', .9)
MO = [(-.47, 1.565), (-.24, 1.47), (0, 1.425), (.24, 1.47), (.47, 1.565), (.44, 1.33), (.34, 1.12), (.20, 1.015), (0, .985), (-.20, 1.015), (-.34, 1.12), (-.44, 1.33)]       # the mouth
front = lambda x, z: min(-.50 + .30 * x * x, B.at(math.asin(clamp(x / .75, -1, 1)), z).y - .02)
mouth = plate(MO, .02, smooth=0); warp(mouth, lambda v: V((v.x, front(v.x, v.z) + v.y, v.z))); T(mouth, 'ink', 0)
IN = [(-.355, 1.40), (-.24, 1.33), (-.12, 1.37), (0, 1.31), (.12, 1.37), (.24, 1.33), (.355, 1.40), (.33, 1.22), (.24, 1.09), (0, 1.03), (-.24, 1.09), (-.33, 1.22)]; g = plate(IN, .02, crown=.001, smooth=0); warp(g, lambda v: V((v.x, front(v.x, v.z) - .022 + v.y, v.z))); paint_free(g, lambda p: 1.15 - math.hypot(p.x / .36, (p.z - 1.13) / .27)); T(g, 'glow', 0)
rail([V((x, front(x, z) - .02, z)) for x, z in MO], [(0, -1, 0)] * 12, .040, .075, 'iron', 1.3, closed=True, ws=[1.8, 1.1, 1.3, 1.1, 1.8, 1.1, .95, .9, 1.1, .9, .95, 1.1])
for x, L, w in ((-.31, .20, .058), (-.11, .17, .058), (.11, .17, .058), (.31, .20, .058)): leaf([(x, front(x, 1.45) - .075, 1.445 + abs(x) * .22), (x * .97, front(x, 1.4) - .09, 1.38 + abs(x) * .2), (x * .9, front(x, 1.3) - .055, 1.43 - L)], [w, w * .9, 0], .6, (0, -1, 0), 0, 'plate', 1.)
U.use('base', 'fire')
for x, L, w, b in ((-.20, .26, .085, -.3), (.0, .34, .11, .12), (.21, .25, .08, .35)): leaf([(x, -.545, 1.04), (x - b * .05, -.565, 1.04 + L * .35), (x + b * .10, -.56, 1.04 + L * .7), (x + b * .30, -.54, 1.04 + L)], [w * .6, w, w * .55, 0], .3, (0, -1, 0), 7, 'glow', 0, 60)
U.use('base', 'door')
rail([(-.33, -.60, 1.075), (-.17, -.625, 1.03), (0, -.64, 1.015), (.17, -.625, 1.03), (.33, -.60, 1.075)], [(0, -1, 0)] * 5, .042, .04, 'iron', 1.)
for x, L, w in ((-.265, .20, .042), (-.135, .26, .05), (0, .23, .052), (.135, .26, .05), (.265, .20, .042)): leaf([(x, -.62, 1.02 + abs(x) * .16), (x, -.645, 1.09 + abs(x) * .16), (x * 1.02, -.60, 1.03 + L + abs(x) * .16)], [w, w * 1.05, 0], .6, (0, -1, 0), 0, 'iron', .9)
U.use('base', 'chest')
for s in (-1, 1):
    # two breast plates that scowl over the mouth
    o = B.plate(s * .06, s * 1.28, lambda q: 1.93 - .10 * abs(q + s * 0) , lambda q: 1.515 + .15 * (q + 1) / 2 - .30 * max(0, (q + 1) / 2 - .72), .045, ENAMEL, 'ink', 1.3, 6, 3, .03, .035)
    B.edge(s * .06, s * 1.28, lambda q: 1.515 + .15 * (q + 1) / 2 - .30 * max(0, (q + 1) / 2 - .72), .085, .032, .035, 'metal', .8, 6)
    # the cheek irons beside it, and three big studs
    o = B.plate(s * .98, s * 1.52, 1.50, lambda q: .99 + .10 * abs(q), .03, ENAMEL, 'ink', 1.1, 3, 2, .025); B.rivets([(s * 1.24, 1.42), (s * 1.24, 1.12)], .036, .035)
    # the back: two great plates either side of the key
    f = lambda q: 1.04 - .05 * (q + 1) / 2 + .13 * (1 - (q + 1) / 2)
    B.plate(s * 1.72, s * (pi - .30), 1.92, f, .035, ENAMEL, 'ink', 1.4, 5, 4, .03, .03); B.edge(s * 1.72, s * (pi - .30), f, .07, .03, .03, 'metal', .8, 5); B.rivets([(s * 1.98, 1.72), (s * 1.98, 1.24)], .036, .04)
leaf([(0, -.44, 1.93), (0, -.60, 1.70), (0, -.66, 1.50), (0, -.63, 1.37)], [.05, .075, .065, 0], .7, (0, -1, .1), 0, 'metal', 1.)
block(frame((0, .56, 1.52), (0, 1, 0), (0, 0, 1)), [(-.12, .24, .30, .30), (.03, .24, .30, .30), (.07, .17, .22, .22)], 'iron', 1., 2.6, 8, 20)
cog(frame((0, .645, 1.52), (0, 1, 0), (0, 0, 1)), .175, 9, .02, 'metal', .8, .5, False)
U.use('base', 'key'); key(frame((0, .62, 1.52), (0, 1, 0), (0, 0, 1)) @ Matrix.Rotation(.5, 4, 'Z'), 1.45, 'metal', 1.1)
U.use('base', 'chest'); T(loft([kr((0, -.10, 1.86), .27, .30, .22, 0, 10), kr((0, -.22, 2.0), .19, .20, .16, 0, 10)]), 'ink', .6)

# ------------------------------------------------------------------ the hood: a wedge of cream enamel, a black slit, a crown for a brow
U.use('base', 'head'); hc = V((0, -.32, 0))
HD = Hull([(1.88, .07, .13, .12, .10, -.32), (1.98, .19, .21, .20, .11, -.32), (2.075, .245, .245, .24, .12, -.32), (2.17, .255, .235, .27, .11, -.31), (2.28, .20, .17, .27, .08, -.27), (2.36, .08, .07, .20, .04, -.20), (2.385, .01, .01, .10, 0, -.16)], p=1.9, n=14, soft=.45)
HD.body('plate', 1.4, smooth=24)
for s in (-1, 1):
    leaf([HD.at(s * .03, 2.055, .004), HD.at(s * .45, 2.090, .012), HD.at(s * 1.12, 2.165, .008)], [.040, .066, .004], .25, (s * .5, -1, 0), 0, 'ink', 0)
    leaf([HD.at(s * .16, 2.058, .026), HD.at(s * .45, 2.082, .032), HD.at(s * .92, 2.130, .026)], [.010, .034, .001], .35, (s * .5, -1, 0), 0, 'glow', 0)
    leaf([HD.at(0, 2.105, .022), HD.at(s * .45, 2.165, .030), HD.at(s * 1.08, 2.265, .040), HD.at(s * 1.5, 2.44, .12)], [.026, .036, .040, 0], .8, (s * .5, -1, .5), 0, 'metal', .9)
    for i in range(2): leaf([HD.at(s * (.34 + .02 * i), 1.985 - .036 * i, .002), HD.at(s * (.60 + .02 * i), 1.995 - .036 * i, .004), HD.at(s * .95, 2.02 - .036 * i, .002)], [.002, .013, .001], .4, (s * .5, -1, 0), 0, 'ink', 0)
for a, L in ((0, .22), (.62, .15), (-.62, .15)): p = HD.at(a, 2.135 + .10 * abs(a), .02); leaf([p, p + V((S(a) * .03, -.035, L * .5)), p + V((S(a) * .03, .02, L))], [.045, .040, 0], .45, (S(a), -C(a), .2), 0, 'metal', .8)

# ------------------------------------------------------------------ the stacks
for s, sd in ((-1, '_R'), (1, '_L')):
    a, b = H['stack' + sd], H['blaze' + sd]; d = (b - a).normalized(); M = frame(a, d, (0, -1, 0)); L = (b - a).length
    U.use('base', 'stack' + sd); block(M, [(-.12, .15, .15, .15, .03), (L * .30, .125, .125, .125, .03), (L * .80, .10, .10, .10, .02), (L * .84, .14, .14, .14, .02), (L * .98, .165, .165, .165, .02), (L * .98, .12, .12, .12, 0), (L * .9, .10, .10, .10, 0)], 'iron', 1.3, 2.4, 10)
    HS = Hull([(0, .137, .137, .137), (L * .30, .125, .125, .125), (L * .84, .14, .14, .14), (L, .16, .16, .16)], M, 2.2, 10); HS.band(L * .22, .035, .03, .005, 'metal', .8); HS.band(L * .82, .035, .035, .0, 'metal', .8)
    for i in range(5): q = 2 * pi * i / 5 + .3; o = V((S(q), -C(q), 0)); leaf([M @ (o * .145 + UP * (L * .86)), M @ (o * .185 + UP * (L * 1.0)), M @ (o * .20 + UP * (L * 1.17))], [.06, .055, 0], .4, M.to_3x3() @ o, 0, 'metal', .9)
    U.use('base', 'blaze' + sd)
    for i, (q, L2, w) in enumerate(((.2, .46, .095), (2.0, .36, .085), (3.6, .60, .11), (5.1, .38, .085))): o = V((S(q), -C(q), 0)); base = b + o * .055 - d * .06; keep(leaf([base, base + o * .035 + UP * L2 * .4 + BK * .02, base + o * .01 + UP * L2 * .72 + BK * .10, base + UP * L2 + BK * (.12 + .3 * L2)], [w * .7, w, w * .5, 0], .5, o, 6, 'el', .8, 60), 1.5)

# ------------------------------------------------------------------ shoulders and hammers
def gate(A, s, path, dep, pal, trim, thick=.03, lift=0., nu=6, nv=4, w=.035, ink=1.5):
    """A great plate over the shoulder: `path` (x out, z up from the joint) from the neck over the top to its pointed hem."""
    P = spline([(x, 0, z) for x, z in path], 21); D = spline(dep, 21)
    def fn(u, v, off=0.):
        a = u * 2 - 1; t = v * (1 - .30 * abs(a) ** 1.2); i = min(int(t * 20), 19); q = P[i].lerp(P[i + 1], t * 20 - i); d = mix(D[i], D[i + 1], t * 20 - i)
        return A + V((s * (q.x - .10 * abs(a) ** 1.6 * t), a * d, q.z - .15 * abs(a) ** 1.7 + off))
    sheet(fn, nu, nv, thick, pal, 'ink', ink, 30, ref=A - V((s * .2, 0, .2)))
    if trim:
        E = [fn(i / 8, 1) for i in range(9)]; N = [(fn(i / 8, .97) - A).normalized() + V((s * .6, 0, 0)) for i in range(9)]; rail(E, N, w, w * 1.0, trim, 1., ws=[1, 1, 1, 1.15, 1.5, 1.15, 1, 1, 1])
        rail([fn(.5, t) for t in (.04, .2, .36, .50)], [(0, 0, 1)] * 2 + [(s * .5, 0, 1)] * 2, w * 1.0, w * 1.0, trim, .9, ws=[.3, 1.2, 1.2, .02])
    return fn
PADS = {}
for s, sd in ((-1, '_R'), (1, '_L')):
    A, E, W = H['arm' + sd], H['fore' + sd], H['hand' + sd]
    U.use('base', 'arm' + sd); T(ball(.21, A, (1, 1, 1), 10, 7), 'ink', .8)
    gate(A, s, [(-.02, .20), (.22, .16), (.40, -.02), (.44, -.36)], [.30, .37, .37, .22], 'metal', None, .03)
    PADS[s] = gate(A, s, [(-.20, .30), (.06, .40), (.36, .27), (.50, -.02), (.50, -.22)], [.26, .40, .44, .38, .26], ENAMEL, 'metal', .035, w=.042); PADS[s, 'o'] = F.new[-3]
    rod(A + V((s * .05, -.10, -.08)), E + V((0, -.07, .02)), .045); rod(A + V((s * .05, .11, -.08)), E + V((0, .08, .02)), .045)
    U.use('base', 'fore' + sd); T(ball(.12, E, (1, 1.2, 1), 8, 6), 'ink', .7)
    for y in (-1, 1): cog(frame(E + V((0, y * .17, 0)), (0, y, 0), (0, 0, 1)), .155, 8, .028, 'metal', .8, .45)
    d = (W - E).normalized(); L = (W - E).length; M = frame(E, d, (s, -.25, 0)); FA = Hull([(.02, .10, .11, .10, .0), (.10, .17, .18, .16, .02), (L * .55, .225, .235, .21, .035), (L * .92, .275, .285, .25, .045), (L * 1.02, .22, .22, .20, .02)], M, 3., 14)
    FA.body('ownD', 1.3)
    zb = lambda q: L * .88 - .02 * abs(q); zt = lambda q: .06 + .15 * abs(q) ** 1.5
    FA.plate(-1.75, 1.75, zt, zb, .025, ENAMEL, 'ink', 1.3, 8, 3, .028, .025); FA.band(L * .92, .042, .045, .018, 'metal', 1.)
    leaf([FA.at(0, .02, .05), FA.at(0, .16, .06), FA.at(0, L * .5, .055), FA.at(0, L * .84, .05)], [.0, .05, .04, .03], .7, M.to_3x3() @ V((0, -1, 0)), 0, 'metal', .9)
    q0, q1 = FA.at(0, .06, .07), FA.at(0, L * .86, .075); PADS[s, 'w'] = frame(q0, q1 - q0, (s, -.25, 0)) @ Matrix.Diagonal((2.2, 2.6, (q1 - q0).length / .92, 1)) @ Matrix.Translation((0, 0, -.05))
    # the fist: a hammer of iron with four cream teeth
    U.use('base', 'hand' + sd); M = frame(W, d, (0, -1, 0)); T(tube([W - d * .06, W + d * .1], [.17, .17], 8, 2), 'ink', .5)
    block(M, [(.02, .20, .20, .20), (.07, .30, .30, .28), (.27, .325, .345, .30), (.36, .27, .29, .26), (.40, .16, .17, .16)], 'ownD', 1.5, 4.5, 12, 30)
    for i in range(4): x = -.225 + .15 * i; leaf([M @ V((x, -.30, .10)), M @ V((x, -.385, .20)), M @ V((x * 1.03, -.40, .29)), M @ V((x * 1.05, -.30, .43))], [.045, .066, .064, 0], .85, M.to_3x3() @ V((0, -1, .25)), 0, 'plate', 1.)
    leaf([M @ V((-s * .28, -.10, .10)), M @ V((-s * .39, -.13, .20)), M @ V((-s * .33, -.24, .34))], [.055, .075, 0], .8, (-s, -.3, 0), 0, 'plate', 1.)

# ------------------------------------------------------------------ hips, legs, boots
U.use('base', 'body'); T(loft([kr((0, .0, .62), .26, .22, .22, 0, 12, 0, 2.6), kr((0, 0, .72), .42, .32, .32, .02, 12, 0, 2.6), kr((0, .01, .88), .36, .30, .32, 0, 12, 0, 2.6)]), 'ink', 1.)
PL = Hull([(.62, .27, .23, .23, 0, 0), (.72, .43, .33, .33, 0, 0), (.88, .40, .33, .35, 0, .01)], p=2.6)
for s in (-1, 1): PL.plate(s * .42, s * 1.7, .87, lambda q: .60 - .10 * (1 - abs(q)), .03, 'ownD', 'ink', 1.1, 5, 2, .025, .05); PL.edge(s * .42, s * 1.7, lambda q: .60 - .10 * (1 - abs(q)), .085, .026, .026, 'metal', .8, 6)
for s, sd in ((-1, '_R'), (1, '_L')):
    L_, K, FT = H['leg' + sd], H['shin' + sd], H['foot' + sd]
    U.use('base', 'leg' + sd); limb(L_, K, [(-.1, .13), (.3, .165), (.8, .13), (1.05, .10)], 'ownD', 10, 1.1, .15, (s * .3, -1, 0))
    U.use('base', 'shin' + sd); T(ball(.115, K, (1, 1, 1), 8, 6), 'ink', .6)
    block(Matrix.Translation((K.x, K.y, 0)), [(FT.z - .02, .20, .20, .20, .02), (FT.z + .05, .225, .22, .22, .03), (K.z - .08, .155, .155, .15, .03), (K.z - .03, .11, .11, .11, 0)], ENAMEL, 1.2, 2.8, 12, 30); SH_ = Hull([(FT.z, .215, .215, .215, .02, K.y, K.x), (K.z, .15, .15, .15, .03, K.y, K.x)], p=2.8, n=12); SH_.band(FT.z + .03, .034, .035, .012, 'metal', .8)
    leaf([(K.x, K.y - .13, K.z + .17), (K.x, K.y - .20, K.z + .03), (K.x, K.y - .17, K.z - .15)], [.0, .095, 0], .7, (s * .15, -1, 0), 0, 'metal', 1.)
    U.use('base', 'foot' + sd); x = FT.x; yaw = s * .16; R3 = Matrix.Translation((x, FT.y, 0)) @ Matrix.Rotation(yaw, 4, 'Z')
    rs = [[R3 @ V(q) for q in ((-w, y, 0), (-w * .96, y, h * .5), (-w * .35, y, h), (w * .35, y, h), (w * .96, y, h * .5), (w, y, 0))] for y, w, h in ((.27, .13, .09), (.20, .20, .17), (-.02, .235, .20), (-.20, .245, .15), (-.30, .235, .10))]
    T(loft(rs, smooth=25), 'ownD', 1.3)
    for i in (-1, 0, 1): leaf([R3 @ V((i * .155, -.20, .10)), R3 @ V((i * .16, -.33, .075)), R3 @ V((i * .19, -.49 + .05 * abs(i), .012))], [.075, .082, 0], .75, (0, -.5, 1), 0, 'metal', 1.)

# ------------------------------------------------------------------ cloth: a tabard, and a banner under the key
U.use('base', 'tab'); flag(('tab', 'tab2'), [(0, -.40, .90), (0, -.44, .74), (0, -.45, .55), (0, -.44, .26)], lambda t: .19 + .03 * t, 8, 5, .035, U=U, back=-1)
U.use('base', 'back'); flag(('back', 'back2'), [(0, .50, 1.16), (0, .58, .95), (0, .60, .70), (0, .66, .36)], lambda t: .36 + .10 * t, 12, 6, .05, U=U, back=1, split=True, point=.22, ink=1.5)

# ------------------------------------------------------------------ worn
U.use('W_0', 'chest')
for pts in ([(-1.0, 1.90), (-.86, 1.80), (-.98, 1.74), (-.80, 1.64)],): leaf([B.at(a, z, .062) for a, z in pts], [.022, .016, .013, 0], .4, (-.5, -1, .2), 0, 'ink', 0)
for s in (-1, 1): leaf([B.at(s * 2.2, z, .07) + V((0, 0, 0)) for z in (1.80, 1.62, 1.52, 1.36)], [.024, .014, .016, 0], .4, (s, 1, 0), 0, 'ink', 0)
U.use('W_0', 'arm_R'); p = PADS[-1](.36, .45); q = V((-.45, -.35, .8)).normalized(); T(tube([p - q * .05, p + q * .42], [.013, .013], 5, 2), 'wood', .6)
for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, q) @ q.orthogonal().normalized(); leaf([p + q * .28, p + q * .35, p + q * .47], [.006, .042, .03], .12, n, 0, 'fur', .5)
U.use('W_0', 'arm_L'); f = PADS[1]; leaf([f(u, v) + V((.012, 0, .014)) for u, v in ((.30, .25), (.38, .42), (.33, .52), (.42, .72))], [.026, .018, .016, 0], .4, (.6, 0, 1), 0, 'ink', 0)

# ------------------------------------------------------------------ the elements
def padM(s): f = PADS[s]; o = f(.5, .72); z = (f(.5, .60) - f(.5, .86)).normalized(); n = (f(.8, .7) - f(.2, .7)).cross(z) * s; return frame(o, z, n if n.x * s > 0 else -n)
U.kit(crest={'at': (0, -.25, 2.22), 'k': (1.3, 1.5, 1.3)}, shoulders=[{'at': H[b] + V((s * .10, .06, .37)), 's': s, 'bone': b, 'first': True, 'k': 1.55} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      weapon=[{'M': PADS[s, 'w'], 'bone': 'fore' + sd, 'blade': False} for s, sd in ((-1, '_R'), (1, '_L'))],
      sign=[{'M': padM(s) @ Matrix.Diagonal((.80, .9, .72, 1)), 'bone': b, 'on': [PADS[s, 'o']]} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      back={'at': (0, .44, 1.72), 'k': 1.65}, feet={'k': 1.75})
for s, sd in ((-1, '_R'), (1, '_L')):      # its own element: the stacks boil over, embers run down the pads
    b = H['blaze' + sd]
    for lv, n, L, w in ((1, 3, .52, .08), (2, 5, .80, .12)):
        U.use('E_Fire_%d' % lv, 'blaze' + sd)
        for i in range(n): q = 2 * pi * i / n + lv; o = V((S(q), -C(q), 0)); flame(b + o * .08 - UP * .05, UP + o * (.35 + .25 * (i % 2)) + BK * .25, o + BK * .4, L * (1 - .28 * (i % 2)), w, o, spl=6)
U.finish()
