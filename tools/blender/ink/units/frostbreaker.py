"""Frostbreaker, Ink Legend: a hammer with a dwarf under it. A bare-headed old bear of a dwarf, bare arms, wolf fur over his shoulders, an ash-white beard blown out in icicle points,
the team's kilt and short torn cloak; and a hammer as big as his chest: a flared iron block in front, a hooked pick behind, the team's painted cheeks with the sign on them.
The hammer lies along local z of bone `hammer`, its striking face toward -y."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
from race_dwarves_ink import *
W0 = V((-.47, -.05, .50)); HC = V((0, -.14, 1.33)); HM = Matrix.Translation(HC) @ Euler((.06, 0, 0)).to_matrix().to_4x4()
U = dwarf('frostbreaker', {'head': (0, -.07, 1.18), 'beard': (0, -.28, 1.22), 'tab_F': (0, -.31, .72), 'tab_B': (0, .29, .70), 'cape': (0, .22, 1.17), 'cape2': (0, .38, .85), 'cape3': (0, .46, .55)})
H = U.H
U.palette(hair=('#f1efe8', '#aab2c8', '#4c506c'), skin=('#e8a884', '#ab6250', '#46222c'), hide=('#c39668', '#7f5641', '#33202a'), iron=('#7b8096', '#474a60', '#1b1928'), ownD=('#6a7088', '#40435a', '#1a1828'), own=('#8d5f49', '#583a34', '#241820'))

# ------------------------------------------------------------------ legs, trunk, belt, kilt
for s, sd in SDS:
    leg(U, s, sd, H['thigh' + sd], H['shin' + sd], H['foot' + sd], cloth='clothD', greave_='hide'); k = H['shin' + sd]
    U.use('base', 'shin' + sd); tuft_ring((k.x, k.y, k.z - .015), 9, .085, .045, .042, 'fur', .075, .01, .0, .0)
    for z in (.245, .185): T(loft([kr((k.x, k.y - .002, z + d), r, r + .012, r, .03, 12, s * .22) for d, r in ((-.012, .118), (-.009, .127), (.009, .127), (.012, .118))], smooth=30), 'leather', .5)
U.use('base', 'chest')
trunk_ = barrel([(.56, .27, .22, .22, 0), (.66, .325, .28, .25, .01), (.76, .345, .30, .26, .015), (.90, .375, .295, .27, .02), (1.03, .40, .27, .26, .02), (1.14, .36, .22, .23, .01), (1.21, .22, .16, .18, 0), (1.27, .13, .12, .13, 0)], 'own', 1.2, U=U)
for s in (-1, 1):          # a crossed harness, its ring under the beard
    o = leaf([(s * .20, .22, 1.17), (s * .25, .02, 1.225), (s * .235, -.17, 1.15), (s * .12, -.31, .98), (-s * .02, -.33, .86), (-s * .20, -.29, .76)], [.034] * 6, .35, (0, -1, .3), 12, 'leather', .9, 40); trunk(U, o)
U.use('base', 'hips')
T(loft([kr((0, 0, z), rx, yf, yb, 0, 18, 0, 2.5) for z, rx, yf, yb in ((.650, .335, .295, .262), (.658, .358, .318, .285), (.768, .365, .322, .290), (.776, .34, .30, .268))], smooth=30), 'leather', 1.)
T(move(lathe([(.02, -.012), (.105, -.012), (.112, .006), (.092, .026), (.060, .020), (.045, .034), (.001, .040)], 10, smooth=28), (0, -.325, .712), (pi / 2, 0, 0)), 'metal', .9)
def kilt(u, v):         # sharp pleats, short at the sides
    a = u * 2 * pi; q = (u * 11) % 1; f = q / .72 if q < .72 else (1 - q) / .28; k = mix(1.0, 1.10 + .20 * f, v ** .6); ln = .335 + .035 * f + .05 * max(0, C(a)); return V((S(a) * .345 * k, -C(a) * (.305 if C(a) > 0 else .28) * k, .70 - ln * v))
o = sheet(kilt, 44, 2, .012, 'team', 'lining', 1.2, 28, True)
def skw(c): t = sm(.66, .42, c.z) * .8; s = clamp(c.x / .14, -1, 1); side = t * (.35 + .65 * abs(s)); return {'hips': 1 - side, 'thigh_L': side * (s + 1) / 2, 'thigh_R': side * (1 - s) / 2}
U.soft(o, skw)
U.use('base', 'tab_F')          # a wolf's pelt for a sporran, three tails
for x, L, w in ((0, .36, .075), (-.10, .27, .055), (.10, .29, .055)): leaf([(x, -.335, .69), (x * 1.2, -.40, .69 - L * .45), (x * 1.3, -.425, .69 - L * .75), (x * 1.1, -.42, .69 - L)], [w * .8, w, w * .75, 0], .5, (0, -1, .1), 7, 'fur', .9, 60)
U.use('base', 'tab_B')
def tb(u, v): a = u * 2 - 1; f = abs(S(a * 4)); t = v * (1 - .12 * f); return V((a * mix(.20, .25, t), mix(.295, .37, t) - .07 * a * a + .02 * f * t, .70 - .40 * t))
sheet(tb, 8, 3, .012, 'team', 'lining', 1.1, 50)

# ------------------------------------------------------------------ the cloak, short and torn, and the wolf over the shoulders
U.use('base', 'chest'); U.chain(cape([(0, .245, 1.20), (0, .39, 1.02), (0, .46, .78), (0, .50, .55), (0, .60, .34)], lambda t: .33 + .15 * t, 4.5, .075, 20, 9, twist=0, zig=.24, wrap=.16), 'cape', 'cape2', 'cape3')
tuft_ring((0, .035, 1.185), 17, .215, .13, .062, 'fur', .15, .05, .05, .04)
tuft_ring((0, .0, 1.225), 12, .15, .09, .055, 'fur', .10, .05, .03, .05)
for s, sd in SDS:
    U.use('base', 'pad' + sd); p = H['pad' + sd]
    T(ball(.165, p + V((s * .015, .0, -.03)), (1.0, 1.05, .82), 10, 6), 'fur', 1.1)
    for i in range(7):
        a = -1.9 + i * .63; d = V((s * C(a), S(a), 0)); L = .16 + .05 * C(a)
        leaf([p + d * .06 + V((0, 0, .10)), p + d * (.10 + L * .5) + V((0, 0, .075)), p + d * (.12 + L * .85) + V((0, 0, -.04)), p + d * (.10 + L) + V((0, 0, -.17 - .03 * (i % 2)))], [.05, .085, .066, 0], .4, d + V((0, 0, .7)), 6, 'fur', .9, 60)

# ------------------------------------------------------------------ head: bald crown, a copper band, hair torn back from the temples, the beard
U.use('base', 'head'); face(HM, eye='glow', angry=.9, nose=1.05); A = lambda o: onM(HM, o)
T(loft([kr((0, -.05, 1.14), .13, .12, .12, 0, 12), kr((0, -.10, 1.26), .12, .12, .12, 0, 12)]), 'ink', .4)
A(T(loft([kr((0, 0, z), r, r * .98, r, .014, 16) for z, r in ((.088, .150), (.090, .166), (.124, .160), (.126, .138))], smooth=30), 'metal', .8))
for s in (-1, 1):
    for i, (z, L, w, up) in enumerate(((.085, .25, .040, .05), (.03, .30, .050, -.03), (-.04, .29, .050, -.10))):
        A(lock([(s * .150, -.055 + .02 * i, z), (s * .195, .06, z + .02), (s * .20, .17, z + up * .4), (s * .175, .06 + L, z + up)], w, 'hair', (s, -.1, .3), 7, .8))
for i, (x, L) in enumerate(((-.07, .20), (0, .26), (.07, .20))): A(lock([(x, .13, .05), (x * 1.2, .19, -.04), (x * 1.4, .20 + .02 * i, -.05 - L * .7), (x * 1.6, .25, -.05 - L)], .055, 'hair', (0, 1, .2), 6, .8))
moustache(HM, 1.18, .0, curl=.07, full=1.25)
A(T(loft([kr((0, -.055, z), rx, ry, .10, k, 12) for z, rx, ry, k in ((-.075, .138, .10, 0), (-.13, .160, .125, .01), (-.20, .14, .115, .01), (-.25, .07, .07, 0))], smooth=50), 'hair', .9))
U.use('base', 'beard')
for x, L, out, w, y in ((.0, .66, .0, .085, 0), (-.085, .58, -.05, .078, .012), (.085, .60, .05, .078, .012), (-.155, .46, -.13, .068, .035), (.155, .48, .13, .068, .035), (-.20, .32, -.20, .052, .065), (.20, .33, .20, .052, .065)):
    lock([(x * .75, -.265 + y, 1.20), (x, -.385 + y, 1.20 - L * .30), (x + out * .45, -.425 + y, 1.20 - L * .62), (x + out * 1.15, -.44 + y, 1.20 - L)], w, nrm=(x * 1.5, -1, .15), n=9, ink=1.05)
for x, z0, z1, d in ((.042, 1.07, .84, .0), (-.045, 1.05, .82, .0), (.12, 1.04, .88, .035), (-.12, 1.05, .90, -.035)): detail(leaf([(x, -.418, z0), (x + d * .5, -.455, mix(z0, z1, .5)), (x + d, -.462, z1)], [.002, .010, 0], .8, (0, -1, .2), 6, 'ink', 0, 60))
T(tube([(0, -.452, .795), (0, -.456, .745)], [.076, .068], 10, 2, flat=.72, up=(0, -1, 0)), 'metal', .8)

# ------------------------------------------------------------------ bare arms, copper rings, fur at the wrists
for s, sd in SDS:
    sh, el, hn = H['arm' + sd], H['fore' + sd], H['hand' + sd]
    U.use('base', 'arm' + sd); limb(sh + V((-s * .02, 0, .02)), el, [(-.1, .08), (.15, .125), (.45, .128), (.75, .100), (1.02, .080)], 'skin', 12, 1.1, .10, (s * .5, -1, 0), 60); limb(sh, el, [(.60, .108), (.62, .126), (.76, .118), (.78, .098)], 'metal', 12, .7, .10, (s * .5, -1, 0), 25)
    U.use('base', 'fore' + sd); limb(el, hn, [(-.10, .06), (.05, .090), (.30, .108), (.60, .088), (.85, .07)], 'skin', 12, 1., .08, (s * .8, -.4, 0), 60)
    limb(el, hn, [(.34, .098), (.36, .114), (.70, .094), (.72, .07)], 'leather', 12, .9, .10, (s * .8, -.4, 0), 30); d = (hn - el).normalized()
    for i in range(7):
        a = 2 * pi * i / 7; X, Y = V((1, 0, 0)), V((0, 1, 0)); q = X * S(a) + Y * C(a); b = el + (hn - el) * .30; leaf([b + q * .07, b + q * .135 - d * .035, b + q * .125 + d * .075], [.045, .055, 0], .45, q, 5, 'fur', .7, 60)
    U.use('base', 'hand' + sd); T(ball(.070, hn + V((0, 0, .085)), 1, 8, 5), 'ink', .4); fist(rest_fist(hn, s), s, 'skin', 1.45, .036)

# ------------------------------------------------------------------ the hammer
U.use('base', 'hammer'); P = lambda x, y, z: W0 + V((x, y, z)); ZH = 1.09
T(tube([P(0, 0, -.30), P(0, 0, .1), P(0, 0, .95)], [.036, .038, .042], 8, 4), 'wood', 1.)
for z0, z1, k in ((-.10, .36, .046), (.60, .72, .050)): T(tube([P(0, 0, z0), P(0, 0, z1)], [k, k], 8, 2), 'leather', .7)
T(loft([ring(P(0, 0, z), r, r, 8) for z, r in ((-.28, .03), (-.29, .060), (-.34, .066), (-.37, .045), (-.47, .001))], smooth=25), 'metal', .9)
def oct_(y, hx, hz, c=.32, dz=0): return [P(x * hx, y, ZH + dz + z * hz) for x, z in ((-1, -1 + c), (-1, 1 - c), (-1 + c, 1), (1 - c, 1), (1, 1 - c), (1, -1 + c), (1 - c, -1), (-1 + c, -1))]
keep(T(loft([oct_(-.40, .150, .170), oct_(-.385, .190, .215), oct_(-.30, .195, .222), oct_(-.255, .150, .170), oct_(-.10, .138, .155), oct_(.12, .138, .155), oct_(.20, .120, .13)], smooth=25), 'ownD', 1.6), 2)          # the block, flared to its face
for y0, y1, hx, hz in ((-.262, -.215, .163, .185), (.10, .155, .152, .170)): T(loft([oct_(y0, hx * .9, hz * .9), oct_(y0 + .006, hx, hz), oct_(y1 - .006, hx, hz), oct_(y1, hx * .9, hz * .9)], smooth=20), 'metal', .9)
keep(T(loft([oct_(.15, .115, .125), oct_(.24, .095, .110, .32, .01), oct_(.36, .062, .075, .32, .015), oct_(.50, .030, .042, .32, -.03), oct_(.62, .002, .003, .32, -.13)], smooth=30), 'steel', 1.3), 2)          # the pick
for s in (-1, 1):       # painted cheeks
    M = Matrix.Translation(P(s * .140, -.055, ZH)) @ Matrix.Rotation(s * pi / 2, 4, 'Z'); o = plate([(-.150, -.105), (-.150, .105), (-.10, .138), (.10, .138), (.150, .105), (.150, -.105), (.10, -.138), (-.10, -.138)], .02, crown=.012, smooth=20); o.data.transform(M); T(o, 'field', .9)
    if s < 0: ckR = o
    else: ckL = o
T(loft([ring(P(0, 0, z), r, r, 8) for z, r in ((ZH - .24, .045), (ZH - .235, .070), (ZH - .15, .085))], smooth=25), 'metal', .8)
leaf([P(0, -.02, ZH + .14), P(0, -.01, ZH + .21), P(0, .02, ZH + .32)], [.06, .055, 0], .7, (1, 0, 0), 0, 'metal', .9)
# frost of its own: rime along the block's lip, icicles under it
U.use('E_Frost_0', 'hammer')
for x, y, L, w in ((-.10, -.34, .17, .030), (.05, -.33, .24, .036), (.13, -.32, .13, .026), (-.02, .06, .13, .024)): shard(P(x, y, ZH - .19 if y < 0 else ZH - .14), (0, .12, -1), L, w, (1, 0, 0) if abs(x) > .06 else (1, -1, 0))
for s in (-1, 1): shard(P(s * .10, -.30, ZH + .17), (s * .55, -.45, 1), .24, .040, (s * .4, -1, 0)); shard(P(s * .17, -.33, ZH + .02), (s, -.45, .25), .17, .034, (0, -.4, 1))
U.use('E_Frost_2', 'hammer')
for a, L, w in ((-.9, .42, .06), (-.35, .56, .07), (.25, .60, .07), (.85, .44, .06)): shard(P(S(a) * .10, .04, ZH + C(a) * .10), (S(a), .30, C(a)), L, w, (0, -1, .2), belly=.35)

# ------------------------------------------------------------------ worn
U.use('W_0', 'hammer')
for pts in ([(-.09, .19), (-.03, .12), (-.06, .05), (.02, -.02), (.0, -.09)], [(.12, .05), (.06, .0), (.09, -.06)]): leaf([P(x, -.404, ZH + z) for x, z in pts], [.020, .014, .012, .009, 0][-len(pts):], .4, (0, -1, 0), 0, 'ink', 0)
for s in (-1, 1): leaf([P(s * .160, -.14, ZH + .13), P(s * .163, -.07, ZH + .05), P(s * .163, -.09, ZH), P(s * .163, .0, ZH - .11)], [.016, .012, .010, 0], .4, (s, 0, 0), 0, 'ink', 0)
U.use('W_0', 'fore_L'); limb(H['fore_L'], H['hand_L'], [(.04, .096), (.07, .108), (.30, .116), (.32, .10)], 'mark', 10, .7, 0, (1, 0, 0), 30)
U.use('W_0', 'head'); A(leaf([(.05, -.158, .11), (.075, -.172, .05), (.10, -.158, -.03)], [.002, .009, .002], .6, (.4, -1, 0), 0, 'flesh', 0))

# ------------------------------------------------------------------ element kits
sg = [{'M': Matrix.Translation(P(s * .30, -.055, ZH - .005)) @ Matrix.Rotation(s * pi / 2, 4, 'Z') @ Matrix.Diagonal((.44, 1, .42, 1)), 'bone': 'hammer', 'on': [o]} for s, o in ((-1, ckR), (1, ckL))]
KM = frame(P(0, .30, ZH + .15), (0, -1, 0), (1, 0, 0)) @ Matrix.Diagonal((1.6, 1.6, .60, 1))
def edge(y, z, d, k): return (P(0, y, ZH + z), V(d), k)
U.kit(crest={'M': HM @ Matrix.Translation((0, .0, .012))}, shoulders=[{'at': H['pad' + sd] + V((s * .06, .02, .105)), 's': s, 'bone': 'pad' + sd, 'first': False} for s, sd in SDS] + [{'at': P(s * .06, .02, ZH + .14), 's': s, 'k': 1.05, 'bone': 'hammer', 'first': s < 0} for s in (-1, 1)],
      weapon={'M': KM, 'bone': 'hammer', 'blade': False}, sign=sg, rim={'bone': 'hammer', 'points': [edge(-.34, .20, (0, -.6, 1), 1.3), edge(-.34, -.20, (0, -.6, -1), 1.1), edge(.36, .07, (0, .5, 1), 1.1)]},
      back={'at': (0, .20, 1.12), 'k': .84}, feet={'k': .92})
U.finish(actions=clips(U, 'hammer', limit={'cape': -.02, 'cape2': -.05, 'cape3': -.12}), light=3000)
