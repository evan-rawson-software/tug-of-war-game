"""Firebrand, Ink Legend: a furnace with a beard. A dwarf bent under a painted fuel drum taller than himself, brass goggles like two lamps, a tan smith's apron over the team's
kilt, a forked black beard smouldering at its tips, and in both fists a long flame gun with a jagged iron trumpet for a mouth. The gun lies along local z of bone `gun`, its top toward +y."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
from race_dwarves_ink import *
G = V((-.47, -.05, .50)); TK = V((0, .47, 1.02)); HC = V((0, -.13, 1.30)); HM = Matrix.Translation(HC) @ Euler((.10, 0, 0)).to_matrix().to_4x4()
U = dwarf('firebrand', {'head': (0, -.07, 1.17), 'beard': (0, -.27, 1.20), 'tank': (0, .22, .98), 'smoke': (0, .47, 1.50), 'pennant': (-.2, .5, 1.45), 'tab_F': (0, -.30, .72), 'tab_B': (0, .30, .70)})
H = U.H
U.palette(hide=('#d9b27c', '#9a6a48', '#3a2330'), hair=('#5b4450', '#33242f', '#15101a'), skin=('#e2a07a', '#a3594a', '#43202b'), iron=('#7b8096', '#474a60', '#1b1928'), brass=('#e6b352', '#96602c', '#3a1d20'), ownD=('#747a92', '#454860', '#1a1828'))

# ------------------------------------------------------------------ legs, trunk, kilt, apron
for s, sd in SDS: leg(U, s, sd, H['thigh' + sd], H['shin' + sd], H['foot' + sd], cloth='clothD', greave_='ownD')
U.use('base', 'chest')
trunk_ = barrel([(.56, .27, .22, .22, 0), (.66, .315, .27, .25, .01), (.76, .335, .285, .26, .015), (.90, .365, .285, .26, .02), (1.03, .385, .265, .25, .02), (1.13, .34, .22, .22, .01), (1.20, .20, .16, .17, 0), (1.25, .12, .11, .12, 0)], 'clothD', 1.2, U=U)
U.use('base', 'hips')
T(loft([kr((0, 0, z), rx, yf, yb, 0, 18, 0, 2.5) for z, rx, yf, yb in ((.665, .325, .285, .262), (.672, .345, .305, .282), (.755, .350, .308, .285), (.762, .33, .29, .268))], smooth=30), 'leather', 1.)
T(move(plate([(-.085, .0), (-.055, .062), (.055, .062), (.085, 0), (.055, -.062), (-.055, -.062)], .03, crown=.02, smooth=20), (0, -.325, .712)), 'metal', .8)
def kilt(u, v):
    a = u * 2 * pi; f = abs(S(a * 4.5 + .3)); k = mix(1.0, 1.24 + .16 * f, v ** .7); ln = .33 + .05 * (1 - f); return V((S(a) * .335 * k, -C(a) * (.295 if C(a) > 0 else .28) * k, .70 - ln * v))
o = keep(sheet(kilt, 27, 3, .012, 'team', 'lining', 1.2, 60, True), 2.4)
def skw(c): t = sm(.66, .42, c.z) * .8; s = clamp(c.x / .14, -1, 1); side = t * (.35 + .65 * abs(s)); return {'hips': 1 - side, 'thigh_L': side * (s + 1) / 2, 'thigh_R': side * (1 - s) / 2}
U.soft(o, skw)
U.use('base', 'tab_F')          # the apron's skirt, scorched along its hem, over a longer tongue of the team's cloth
def tab(w0, w1, ln, y0, y1, jag, k):
    def fn(u, v):
        a = u * 2 - 1; t = v * (1 - jag * abs(S(a * k))); return V((a * mix(w0, w1, t), mix(y0, y1, t ** .8) + .06 * a * a, .735 - ln * t))
    return fn
sheet(tab(.20, .235, .47, -.310, -.42, .10, 6.), 8, 4, .014, 'team', 'lining', 1.2, 45); ap = sheet(tab(.165, .19, .37, -.325, -.445, .10, 3.4), 6, 3, .016, 'hide', 'ink', 1.1, 45)
for x, h in ((-.12, .10), (-.03, .15), (.07, .085), (.14, .12)): leaf([(x, -.452, .37), (x + .01, -.438, .37 + h * .5), (x, -.415, .38 + h)], [.032, .022, 0], .2, (0, -1, .1), 0, 'ink', 0)
U.use('base', 'tab_B')
def tb(u, v): a = u * 2 - 1; f = abs(S(a * 4)); t = v * (1 - .12 * f); return V((a * mix(.21, .27, t), mix(.30, .40, t) - .07 * a * a + .02 * f * t, .72 - .46 * t))
sheet(tb, 10, 3, .012, 'team', 'lining', 1.2, 50)
U.use('base', 'chest'); on = on_parts([trunk_])          # the bib and the two straps that carry the drum
o = sheet(lambda u, v: (lambda x, z: V((x, on(x, z) - .012, z)))((u * 2 - 1) * mix(.15, .19, v), mix(1.09, .74, v)), 6, 4, .014, 'hide', 'ink', 1., 45); trunk(U, o)
for s in (-1, 1):
    o = leaf([(s * .235, .20, 1.13), (s * .245, .05, 1.215), (s * .24, -.14, 1.175), (s * .235, -.265, 1.02), (s * .24, -.305, .86), (s * .25, -.30, .75)], [.04] * 6, .35, (0, -1, .3), 10, 'leather', .9, 40); trunk(U, o)
    T(move(plate([(-.045, -.035), (-.045, .035), (.045, .035), (.045, -.035)], .022, crown=.014, smooth=20), (s * .238, -.305, .985)), 'metal', .7)

# ------------------------------------------------------------------ the drum: the team's enamel, brass hoops, a domed cap with a valve, a stack
U.use('base', 'tank'); D = lambda z, r: ring(TK + V((0, 0, z)), r, r * .92, 16)
drum = T(loft([D(z, r) for z, r in ((-.40, .20), (-.36, .262), (-.20, .288), (.0, .296), (.20, .288), (.37, .268))], smooth=40), 'field', 1.6); keep(drum, 1.6)
T(loft([D(z, r) for z, r in ((.355, .278), (.36, .305), (.415, .305), (.42, .285), (.49, .235), (.545, .14), (.565, .05))], smooth=32), 'brass', 1.3)
for z, r in ((-.375, .270), (-.02, .300)): T(loft([D(z - .032, r - .012), D(z - .026, r + .020), D(z + .026, r + .020), D(z + .032, r - .012)], smooth=30), 'metal', .9)
for i in range(7):
    a = -1.5 + i * .5; p = TK + V((S(a) * .305, C(a) * .285, .387)); detail(T(ball(.018, p, 1, 5, 3, 0), 'ink', 0))
T(loft([D(-.40, .20), D(-.44, .10)], smooth=30), 'ink', .8)
U.use('base', 'smoke'); st = H['smoke']          # the stack, a pot of embers under a cocked lid
T(loft([ring(st + V((0, 0, z)), r, r, 10) for z, r in ((-.02, .062), (.10, .052), (.105, .080), (.165, .094), (.17, .076))], smooth=30), 'iron', 1.); T(ball(.070, st + V((0, 0, .165)), (1, 1, .35), 8, 4), 'glow', 0)
for a in (-.5, .8, 2.4): d = V((S(a), C(a), 0)); leaf([st + d * .055 + V((0, 0, .15)), st + d * .075 + V((0, 0, .21)), st + d * .03 + V((0, 0, .30))], [.026, .030, 0], .4, d, 0, 'metal', .7)
U.use('base', 'tank'); vx = TK + V((-.27, .02, .16))          # the gauge on his right, a valve wheel on his left
T(tube([vx, vx + V((-.075, 0, 0))], [.078, .078], 10, 2), 'brass', .9); T(tube([vx + V((-.072, 0, 0)), vx + V((-.082, 0, 0))], [.060, .060], 10, 2), 'mark', .3); leaf([vx + V((-.088, 0, -.02)), vx + V((-.088, .035, .038))], [.012, 0], .3, (-1, 0, 0), 0, 'ink', 0)
vy = TK + V((.30, .02, .16)); T(tube([vy - V((.05, 0, 0)), vy + V((.05, 0, 0))], [.03, .026], 7, 2), 'iron', .7)
T(loft([ring(vy + V((.05, C(q) * .085, S(q) * .085)), .016, .016, 5, 2, (0, C(q), S(q)), (1, 0, 0)) for q in [2 * pi * i / 10 for i in range(10)]], closed=True, smooth=50), 'metal', .7); leaf([vy + V((.05, -.08, 0)), vy + V((.05, .08, 0))], [.014, .014], .7, (1, 0, 0), 0, 'metal', .5)
U.use('base', 'pennant'); p = H['pennant']          # two tongues of cloth tied to the drum's shoulder
for q, L, z in ((-.10, .40, .0), (.16, .30, -.03)): o = sheet(lambda u, v, q=q, L=L, z=z: p + V((-.045 + q * v + .02 * S(v * 5), .10 + L * v, .02 + z + (.05 * (1 - v) ** .7) * (u * 2 - 1) - .24 * v * v + .05 * v)), 2, 5, .008, 'team', 'lining', .9, 50)
U.use('base', 'burst'); B = H['burst']
for dx, dy, dz, w in ((0, .42, .30, .10), (-.28, .34, .12, .08), (.24, .32, .34, .08), (0, .2, .58, .09), (.1, .4, -.1, .07)): leaf([B, B + V((dx, dy, dz)) * .5, B + V((dx, dy, dz)) * 1.25], [w * .5, w, 0], .5, (0, -.3, 1), 0, 'el', .8)

# ------------------------------------------------------------------ the hose, half the drum's and half the gun's
o = T(tube([TK + V((-.12, -.06, -.40)), TK + V((-.26, -.12, -.50)), (-.42, .22, .33), (-.50, .06, .20), (-.475, -.03, .10)], [.048, .050, .050, .050, .046], 8, 17, smooth=60), 'ink', .9)
hs = lambda c: sm(.36, .14, c.z) ** 1.0; U.soft(o, lambda c: {'gun': hs(c), 'tank': 1 - hs(c)})

# ------------------------------------------------------------------ head: a riveted cap with ear flaps, goggles, the beard
U.use('base', 'head'); face(HM, eyes=False, angry=.6, ears=False)
A = lambda o: onM(HM, o)
def cap(u, v):
    a = u * 2 * pi; back = sm(.6, 1.9, abs((a + pi) % (2 * pi) - pi)); k = (1.0, 1.0, .90, .62, .05)[int(v * 4)]; z0 = .055 - .13 * back; return V((S(a) * .182 * k, -C(a) * .185 * k, mix(z0, .225, (0, .30, .66, .90, 1.)[int(v * 4)])))
A(sheet(cap, 18, 4, .012, 'leather', 'ink', 1.1, 50, True))
A(leaf([(0, -.195, .075), (0, -.185, .14), (0, -.12, .215), (0, .0, .245), (0, .12, .20), (0, .19, .08)], [.022, .030, .034, .034, .030, .018], .55, (0, 0, 1), 9, 'metal', .7, 40))
for s in (-1, 1):
    A(leaf([(s * .176, -.02, .06), (s * .198, -.04, -.05), (s * .185, -.075, -.16)], [.075, .070, 0], .28, (s, -.35, 0), 5, 'leather', 1., 40))
    g = V((s * .078, -.165, .045)); d = V((s * .28, -1, .10)); M = HM @ frame(g, d, (0, 0, 1))
    onM(M, T(loft([ring((0, 0, z), r, r, 12) for z, r in ((-.05, .066), (.030, .072), (.062, .086), (.075, .080), (.066, .062))], smooth=32), 'brass', 1.)); onM(M, T(loft([ring((0, 0, z), r, r, 10) for z, r in ((.055, .064), (.068, .060), (.080, .036), (.085, .004))], smooth=60), 'glow', 0))
    onM(M, leaf([(-s * .036, .010, .076), (-s * .020, .032, .078), (s * .008, .040, .076)], [.003, .011, .002], .5, (0, 0, 1), 0, 'mark', 0))
A(leaf([(-.02, -.205, .045), (.02, -.205, .045)], [.018, .018], .7, (0, -1, 0), 0, 'metal', .5)); A(T(loft([kr((0, 0, z), .190, .190, .190, 0, 16) for z in (.030, .062)], smooth=30), 'ink', .4))
moustache(HM, 1.0, .02, curl=.02, full=1.1)
A(T(loft([kr((0, -.055, z), rx, ry, .10, k, 12) for z, rx, ry, k in ((-.075, .135, .10, 0), (-.13, .155, .125, .01), (-.20, .13, .115, .01), (-.25, .07, .07, 0))], smooth=50), 'hair', .9))
U.use('base', 'beard')          # a black fork: two great horns of hair, their tips alight
for s in (-1, 1):
    lock([(s * .075, -.265, 1.17), (s * .115, -.375, 1.05), (s * .120, -.415, .90), (s * .175, -.43, .77), (s * .29, -.42, .69)], .088, n=11, nrm=(s * .1, -1, .15), ink=1.1)
    lock([(s * .13, -.235, 1.16), (s * .215, -.33, 1.04), (s * .25, -.355, .92), (s * .33, -.33, .84)], .058, nrm=(s * .35, -1, .1))
    leaf([(s * .205, -.449, .742), (s * .245, -.446, .708), (s * .335, -.425, .665)], [.004, .030, 0], .9, (0, -1, .15), 0, 'glow', .5)
    T(tube([(s * .128, -.418, .872), (s * .137, -.424, .835)], [.092, .086], 10, 2, flat=.72, up=(0, -1, 0)), 'metal', .8)
lock([(0, -.275, 1.17), (0, -.40, 1.06), (0, -.435, .93), (0, -.42, .80)], .075, n=8, ink=1.)
for pts, w in (([(.045, -.425, 1.07), (.062, -.462, .97), (.050, -.468, .86)], .011), ([(-.045, -.425, 1.07), (-.062, -.462, .97), (-.050, -.468, .86)], .011), ([(.135, -.415, 1.06), (.165, -.455, .96), (.160, -.468, .885)], .009), ([(-.135, -.415, 1.06), (-.165, -.455, .96), (-.160, -.468, .885)], .009),
               ([(.165, -.468, .815), (.20, -.468, .755), (.25, -.455, .715)], .009), ([(-.165, -.468, .815), (-.20, -.468, .755), (-.25, -.455, .715)], .009)): detail(leaf(pts, [.002, w, 0], .8, (0, -1, .2), 6, 'ink', 0, 60))

# ------------------------------------------------------------------ arms: iron half-shells with a silver lip, rolled sleeves, stoker's gauntlets
for s, sd in SDS:
    sh, el, hn = H['arm' + sd], H['fore' + sd], H['hand' + sd]
    U.use('base', 'arm' + sd); T(tube([sh + V((-s * .05, 0, .02)), sh.lerp(el, .5), el], [.115, .108, .085], 10, 5), 'field', 1.)
    U.use('base', 'fore' + sd); limb(el + V((0, 0, .03)), hn, [(0, .07), (.10, .098), (.32, .094), (.34, .075)], 'clothD', 10, .8); limb(el, hn, [(.22, .080), (.25, .125), (.32, .128), (.75, .092), (.80, .075)], 'hide', 12, 1.1, .18, (s * .8, -.4, 0), 40)
    limb(el, hn, [(.27, .118), (.29, .138), (.37, .136), (.39, .118)], 'metal', 12, .6, .16, (s * .8, -.4, 0), 25)
    U.use('base', 'hand' + sd); T(ball(.070, hn + V((0, 0, .085)), 1, 8, 5), 'ink', .4); fist(rest_fist(hn, s), s, 'hide', 1.42, .036)
    U.use('base', 'pad' + sd); q = sh + V((-s * .05, 0, .02))
    pauldron(q, s, .33, .22, -.13, .16, 'ownD', tz=-.075, nu=8, nv=3, edge='metal'); pauldron(q, s, .36, .225, .03, .15, 'ownD', nu=8, nv=4, edge='metal', spine=True, hook=.05)

# ------------------------------------------------------------------ the gun
P = lambda x, y, z: G + V((x, y, z)); up = (0, 1, 0)
U.use('base', 'gun')
T(loft([ring(P(0, .01, z), r, r * 1.05, 10) for z, r in ((-.40, .045), (-.385, .085), (-.34, .092), (-.30, .062), (-.26, .088), (-.22, .060), (-.18, .078), (-.13, .045))], smooth=25), 'leather', 1.)          # bellows
T(tube([P(0, 0, -.15), P(0, 0, .13)], [.044, .044], 8, 3), 'ink', .6)
T(loft([ring(P(0, .02, z), r, r, 12) for z, r in ((.10, .05), (.12, .100), (.18, .106), (.20, .088), (.48, .080), (.50, .098), (.545, .098), (.565, .076), (.74, .070))], smooth=30), 'brass', 1.2)
T(loft([ring(P(0, .16, z), r, r, 10) for z, r in ((.12, .02), (.15, .055), (.36, .058), (.40, .02))], smooth=40), 'field', .9); T(tube([P(0, .16, .38), P(0, .13, .46), P(0, .07, .50)], [.018, .018, .018], 6, 5), 'iron', .6)
T(tube([P(0, -.02, .37), P(0, -.05, .37)], [.05, .05], 8, 2), 'iron', .6); T(tube([P(0, -.0, .30), P(0, -.0, .45)], [.092, .092], 10, 2), 'leather', .7)
def mouth(u, v):          # an iron trumpet cut into fangs
    a = u * 2 * pi; j = abs(((u * 7) % 1) - .5) * 2; r = mix(.075, .205, v ** 1.9); return P(S(a) * r, .02 + C(a) * r, .70 + (.24 + .09 * j) * v)
sheet(mouth, 14, 4, .014, 'iron', 'ink', 1.4, 28, True, ref=P(0, .02, .8)); T(loft([ring(P(0, .02, z), r, r, 12) for z, r in ((.695, .075), (.70, .102), (.735, .108), (.74, .080))], smooth=30), 'metal', .8)
for s in (-1, 1): leaf([P(s * .10, .10, .72), P(s * .17, .20, .74), P(s * .20, .24, .60)], [.038, .034, 0], .5, (s * .5, .6, .5), 7, 'metal', .9, 40)
U.use('base', 'flash'); T(ball(.012, P(0, .02, .80), 1, 5, 3), 'ink', 0)
U.use('base', 'pilot'); q = H['pilot']; T(ball(.075, P(0, .02, .80), (1, 1, .5), 8, 5), 'glow', 0)
for x, L, w in ((0, .27, .055), (.045, .17, .034), (-.045, .19, .036)): leaf([P(x, .02, .80), P(x * 1.6, .03, .80 + L * .45), P(x * .8, .06, .80 + L)], [w * .6, w, 0], .55, (0, 1, 0), 6, 'el', .7, 60)
U.use('base', 'fire')           # the jet: tongues out of one mouth
J = P(0, .02, .84)
for a, r, L, w in ((0, .0, 2.0, .15), (.5, .20, 1.75, .115), (2.1, .22, 1.55, .11), (3.6, .20, 1.85, .115), (5.1, .22, 1.50, .11), (1.3, .36, 1.05, .085), (4.4, .36, 1.15, .085), (2.9, .36, .95, .08)):
    d = V((S(a), C(a), 0)) if r else V((0, 1, 0)); n = d.cross(UP); leaf([J, J + d * r * .45 + n * .03 + UP * L * .25, J + d * r * 1.15 - n * .05 + UP * L * .52, J + d * r * 1.05 + n * .05 + UP * L * .78, J + d * r * 1.7 - n * .02 + UP * L], [.045, w * .75, w, w * .55, 0], .42, d, 11, 'el', 1., 60)

# ------------------------------------------------------------------ worn
U.use('W_0', 'tank')
for pts in ([(.12, .30), (.06, .22), (.10, .15), (.02, .05)], [(-.17, .10), (-.12, .03), (-.15, -.05), (-.07, -.16)]): leaf([TK + V((x, .012 + .272 * math.sqrt(max(0, 1 - (x / .29) ** 2)), z)) for x, z in pts], [.016, .012, .010, 0], .4, (0, 1, 0), 0, 'ink', 0)
pl = TK + V((.13, .262, -.13)); T(move(plate([(-.07, -.06), (-.075, .055), (.065, .07), (.075, -.05)], .02), pl, (0, 0, pi - .42)), 'iron', .7)
U.use('W_0', 'head'); A(leaf([(-.19, -.02, .11), (-.12, -.15, .14), (.04, -.19, .135), (.17, -.09, .10)], [.035, .036, .034, .03], .3, (0, -1, .3), 7, 'mark', .7, 50))

# ------------------------------------------------------------------ element kits
GM = Matrix.Translation(G + V((0, .115, .06))) @ Matrix.Rotation(pi, 4, 'Z')
sg = Matrix.Translation(TK + V((0, 0, .175))) @ Matrix.Rotation(pi, 4, 'Z') @ Matrix.Diagonal((.62, 1, .55, 1))
U.kit(crest={'M': HM @ Matrix.Translation((0, .02, .075)) @ Matrix.Diagonal((.95, 1.05, 1.0, 1))}, shoulders=[{'at': H['pad' + sd] + V((s * .12, .02, .09)), 's': s, 'bone': 'pad' + sd, 'first': s < 0} for s, sd in SDS],
      weapon={'M': GM, 'bone': 'gun', 'blade': False}, sign={'M': sg, 'bone': 'tank', 'on': [drum]}, back={'at': TK + V((0, -.02, .22)), 'k': .80, 'bone': 'tank'}, feet={'k': .92})
U.use('E_Fire_0', 'tank')
for a, L in ((.7, .20), (-.7, .24)): d = V((S(a), C(a), 0)); flame(TK + d * .27 + V((0, 0, .40)), d * .5 + UP, UP, L, .045, d)
U.use('E_Fire_1', 'beard')
for s in (-1, 1): flame((s * .24, -.44, .70), V((s * .8, 0, .5)), UP, .22, .036, (0, -1, 0))
U.finish(actions=clips(U, 'gun', a=.30, b=.44), light=3000)
