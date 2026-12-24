"""Bonehurler, Ink Legend: a dead giant's arm that still throws. A dragon's skull with bull's horns for a prow, its ribs standing round a cart like a boat's frames,
and from the middle a giant's own arm, elbow, two forearm bones and an open hand that holds the skull it will hurl; the side's war cloth down its flanks and one tall banner. Silver."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
from race_bones_ink import *
U = InkUnit('bonehurler'); O = U.old
U.palette(own=('#cbb38c', '#8b7160', '#3b2b35'), ownD=('#7b6672', '#4b3a4c', '#1e1624'), bone=('#fbf1d4', '#c0aa86', '#5a4650'), stone=('#8f8a99', '#5c566a', '#2a2536'))
A0, TZ, CUP, LOAD, SKL = O['A0'], O['TIPZ'], O['CUP'], O['LOAD'], O['SKL']; WR, WX, WY, WZ = O['WR'], O['WX'], O['WY'], O['WZ']
def band(a, b, t, r, w=.05, pal='iron', n=8): a, b = V(a), V(b); L = (b - a).length; return limb(a, b, [(t - w / L, r * .92), (t - w * .8 / L, r * 1.08), (t + w * .8 / L, r * 1.08), (t + w / L, r * .92)], pal, n, .7, .12)

# ------------------------------------------------------------------ the cart: two thighbones for rails, axles, a dark deck
U.use('base', 'body'); RX = .56
for s in (-1, 1):
    a, b = V((s * RX, 1.26, .66)), V((s * RX, -1.12, .66)); bone(a, b, .125, 'own', 1.2, n=7, up=(0, 0, 1)); band(a, b, .30, .125); band(a, b, .70, .125)
for y in (-WY, WY): T(tube([(-WX - .04, y, WZ), (WX + .04, y, WZ)], [.052, .052], 8, 2), 'iron', .8); T(loft([[V((x, y + dy, z)) for dy, z in ((-.09, .44), (.09, .44), (.12, .62), (-.12, .62))] for x in (-.62, .62)], smooth=0), 'ownD', .9)
T(loft([[V((x, y, z)) for x, z in ((-.50, .66), (.50, .66), (.46, .74), (-.46, .74))] for y in (-1.08, 1.2)], smooth=0), 'ownD', .8)
for y in (-1.06, 1.20): bone((-.62, y, .67), (.62, y, .67), .085, 'own', .9, n=6, up=(0, 0, 1))
for y in (.12, -.14, -.40, -.66, -.90): vertebra((0, y, .80), (0, -1, 0), .105, 'own', back=(0, 0, 1))

# the ribs: a boat's frames, highest amidships
RIB = []
for i in range(6):
    y = .30 - .205 * i; h = (1.60, 1.70, 1.68, 1.58, 1.42, 1.22)[i]; w = (.75, .77, .78, .77, .73, .66)[i]
    for s in (-1, 1):
        P = [V((s * .10, y, .80)), V((s * .46, y - .01, .78)), V((s * w, y - .03, 1.02)), V((s * (w - .02), y - .08, mix(1.02, h, .55))), V((s * (w - .19), y - .15, h))]; RIB.append((P[-1], s))
        keep(leaf(P, [.045, .066, .072, .056, 0], .55, (0, 0, 1) if 0 else V((s * .2, 0, 1)), 9, 'bone', 1., 50), 1.4)

# ------------------------------------------------------------------ the prow: a dragon's skull, horned like a bull
def SK(y, z, w, h, k=1., p=2.3): return [V((0, y, z)) + V((S(a) * w * q * (1.0 if C(a) > -.3 else .8), 0, C(a) * h * q * (k if C(a) > 0 else 1.) + (h * .16 if i == 0 else 0))) for i in range(12) for a in [2 * pi * i / 12] for q in [(abs(S(a)) ** p + abs(C(a)) ** p) ** (-1 / p)]]
beast = T(loft([SK(-.98, .92, .13, .12), SK(-1.06, .97, .26, .22), SK(-1.20, .98, .31, .24), SK(-1.31, .93, .33, .21), SK(-1.42, .88, .23, .20), SK(-1.60, .80, .165, .165), SK(-1.76, .74, .150, .135), SK(-1.86, .69, .135, .105), SK(-1.92, .66, .06, .05)], smooth=30), 'bone', 1.4); keep(beast, 2)
T(loft([SK(-1.02, .72, .20, .10), SK(-1.30, .70, .22, .09), SK(-1.60, .62, .13, .08), SK(-1.80, .58, .09, .06)], smooth=40), 'ink', 0)
jw = T(loft([SK(-1.02, .60, .22, .075), SK(-1.28, .57, .235, .070), SK(-1.55, .50, .145, .060), SK(-1.74, .47, .11, .055), SK(-1.84, .475, .04, .03)], smooth=30), 'own', 1.1)
for s in (-1, 1):
    leaf([(s * .185, -1.475, .955), (s * .290, -1.335, 1.010), (s * .300, -1.200, 1.075)], [.030, .078, .010], .35, (s, -.75, .35), 0, 'ink', 0)
    leaf([(s * .232, -1.450, .965), (s * .312, -1.345, 1.000), (s * .328, -1.250, 1.040)], [.004, .026, .002], .6, (s, -.75, .35), 0, 'glow', 0)
    leaf([(s * .12, -1.52, 1.00), (s * .25, -1.36, 1.095), (s * .34, -1.17, 1.150)], [.024, .050, .006], .7, (s * .5, -.6, .8), 0, 'bone', .8)
    leaf([(s * .075, -1.855, .790), (s * .115, -1.77, .832), (s * .105, -1.69, .860)], [.010, .026, 0], .4, (s * .8, -.3, .8), 0, 'ink', 0)
    leaf([(s * .185, -1.50, .815), (s * .235, -1.40, .800), (s * .285, -1.24, .840)], [.004, .030, .004], .4, (s, -.5, 0), 0, 'ink', 0)
    for i, (y, L) in enumerate(((-1.83, .15), (-1.72, .11), (-1.61, .10), (-1.50, .09))): x = s * mix(.115, .170, i / 3); z = mix(.640, .715, i / 3); leaf([(x, y, z + .03), (x * 1.06, y - .012, z - L * .45), (x * .95, y - .03, z - L)], [.030, .026, 0], .7, (s, -.2, 0), 0, 'bone', .6)
    for i, (y, L) in enumerate(((-1.78, .15), (-1.64, .10))): x = s * mix(.095, .125, i); z = mix(.50, .53, i); leaf([(x, y, z), (x * 1.25, y - .02, z + L * .5), (x * 1.2, y - .05, z + L)], [.026, .022, 0], .7, (s, -.2, 0), 0, 'bone', .6)
    keep(horn((s * .22, -1.12, 1.10), [(s * .50, -1.05, 1.22), (s * .78, -1.16, 1.30), (s * .90, -1.42, 1.32), (s * .80, -1.70, 1.42)], .098, 'ownD', 7, ink_=1.2, steps=11), 2)
    for t0, r in ((.0, .112),): T(loft([ring(V((s * x, y, z)), r_, r_, 8, 2, (.25 * s, .1, -.97), (0, 1, .1)) for x, y, z, r_ in ((.26, -1.105, 1.12, .098), (.27, -1.10, 1.125, .116), (.36, -1.08, 1.165, .108), (.37, -1.078, 1.168, .092))], smooth=30), 'metal', .7)
leaf([(0, -1.78, .885), (0, -1.55, 1.005), (0, -1.38, 1.110), (0, -1.16, 1.262), (0, -.98, 1.36)], [.012, .050, .080, .070, 0], .32, (0, -.6, .8), 0, 'metal', .8)          # the iron nose piece, a spur over the crown

# ------------------------------------------------------------------ the frame: leaning thighbones, the bar the arm slams on, stays
FX = .58; TPB = {s: V((s * FX, -.86, 2.13)) for s in (-1, 1)}
for s in (-1, 1):
    a, b = V((s * FX, -.02, .70)), TPB[s]; keep(bone(a, b, .108, 'own', 1.2, n=7, up=(s, 0, 0)), 1.6); band(a, b, .34, .112, .06); band(a, b, .80, .112, .04, 'metal')
    bone((s * FX, .84, .74), (s * FX, -.60, 1.74), .070, 'own', .9, n=6, up=(s, 0, 0)); T(tube([(s * FX, -.62, 1.62), (s * FX, -.64, 1.84)], [.115, .115], 7, 2), 'leather', .7)
    q = V((s * (FX + .10), A0.y, A0.z)); T(loft([ring(q + V((s * x, 0, 0)), r, r, 6, 2, (0, 1, 0), (0, 0, 1), .26) for x, r in ((-.04, .19), (.02, .19), (.05, .14), (.055, .08), (.13, .003))], smooth=20), 'metal', .9)
    horn((s * .70, -.86, 2.18), [(s * .90, -.88, 2.24), (s * 1.0, -.96, 2.44), (s * .93, -1.02, 2.66)], .080, 'bone', 6, steps=7)
keep(bone((-.76, -.87, 2.16), (.76, -.87, 2.16), .105, 'bone', 1.2, up=(0, -1, 0)), 1.6)
T(loft([[V((x, -.87, 2.16)) + V((0, C(a) * r, S(a) * r)) for a in [2 * pi * i / 8 for i in range(8)]] for x, r in ((-.27, .10), (-.25, .155), (.25, .155), (.27, .10))], smooth=35), 'leather', .9)
T(tube([(-.66, A0.y, A0.z), (.66, A0.y, A0.z)], [.058, .058], 8, 2), 'iron', .7)
for s in (-1, 1): T(loft([[V((s * x, A0.y, A0.z)) + V((0, C(a) * r, S(a) * r)) for a in [2 * pi * i / 10 for i in range(10)]] for x, r in ((.16, .10), (.17, .20), (.215, .20), (.23, .165), (.42, .165), (.435, .20), (.48, .20), (.49, .10))], smooth=30), 'leather', .9)

# ------------------------------------------------------------------ the weight behind: gravestones, split and glowing, chained
G0 = V((0, .60, 0))
for i, (x, y, z, w, h, t, r, ry) in enumerate(((-.27, .62, .74, .235, .56, .24, .05, -.06), (.27, .56, .74, .240, .60, .25, -.05, .07), (0, .98, .74, .27, .74, .10, .10, 0))):
    M = Matrix.Translation((x, y, z)) @ Euler((-r, ry, 0)).to_matrix().to_4x4(); prof = [(-w, 0), (w, 0), (w * 1.02, h * .62), (w * .72, h * .80), (w * .60, h * .97), (0, h * 1.04), (-w * .60, h * .97), (-w * .72, h * .80), (-w * 1.02, h * .62)]
    put(T(loft([[V((a * k, d * t, b * (1 if k == 1 else .985))) for a, b in prof] for d, k in ((-1, .93), (-.88, 1), (.88, 1), (1, .93))], smooth=0), 'stone', 1.2), M)
    if i < 2: s = -1 if i == 0 else 1; put(leaf([(s * (w + .012), -.12, h * .60), (s * (w + .012), .0, h * .42), (s * (w + .010), -.04, h * .30), (s * (w + .008), .10, h * .05)], [.004, .020, .018, 0], .35, (s, 0, 0), 0, 'glow', .4), M); put(leaf([(s * (w + .012), .0, h * .42), (s * (w + .012), .13, h * .36), (s * (w + .010), .19, h * .22)], [.014, .012, 0], .35, (s, 0, 0), 0, 'glow', .4), M)
    else: little_skull(M @ Matrix.Translation((0, t + .06, h * .55)) @ Matrix.Rotation(pi, 4, 'Z'), 1.0)
T(loft([[V((x * .56 + 0, .60 + y * .34, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (.96, 1.05)], smooth=0), 'iron', .8)
U.use('base', 'winch'); W0 = V(U.H['winch'])
T(loft([[W0 + V((x, C(a) * r, S(a) * r)) for a in [2 * pi * i / 8 for i in range(8)]] for x, r in ((-.42, .06), (-.41, .17), (-.36, .17), (-.35, .12), (.35, .12), (.36, .17), (.41, .17), (.42, .06))], smooth=30), 'leather', .8)
for s in (-1, 1):
    for k in (0, 1): d = V((0, C(k * pi / 2 + .3), S(k * pi / 2 + .3))) * .33; leaf([W0 + V((s * .46, 0, 0)) + d, W0 + V((s * .47, 0, 0)), W0 + V((s * .46, 0, 0)) - d], [.034, .028, .034], .8, (s, 0, 0), 0, 'bone', .8)

# ------------------------------------------------------------------ the giant's arm
U.use('base', 'arm'); keep(limb(A0 - UP * .24, A0 + UP * (TZ + .02), [(-.02, .10), (.05, .165), (.12, .155), (.24, .108), (.50, .094), (.72, .108), (.88, .170), (.96, .185), (1.01, .13)], 'bone', 10, 1.4, .16), 2)
band(A0 - UP * .24, A0 + UP * TZ, .42, .108, .075, 'metal', 9); T(loft([ring(A0 + UP * z, r, r, 9) for z, r in ((.50, .09), (.505, .114), (.555, .114), (.56, .09))], smooth=60), 'glow', .4)
T(loft([ring(A0 + UP * z, r, r, 8) for z, r in ((-.10, .12), (-.08, .150), (.10, .142), (.12, .11))], smooth=40), 'leather', .7)
U.use('base', 'tip'); E = A0 + UP * TZ; T(ball(.125, E, (1.15, 1, .9), 8, 6), 'ink', .6)
leaf([E + V((0, .08, -.02)), E + V((0, .20, .04)), E + V((0, .33, -.06))], [.085, .065, 0], .8, (0, .4, 1), 0, 'bone', .9)          # the elbow's spur
WQ = CUP + V((0, .02, -.36))
for s, r in ((-1, .066), (1, .052)): keep(limb(E + V((s * .085, .01, .02)), WQ + V((s * .055, 0, .02)), [(0, r * 1.7), (.10, r * 1.5), (.30, r * .92), (.62, r * .85), (.86, r * 1.2), (1, r * 1.35)], 'bone', 8, 1.1, .15, (s, -.6, 0)), 1.6)
band(E, WQ, .52, .150, .055, 'leather', 9); T(ball(.10, WQ + UP * .05, (1.35, .85, .7), 8, 5), 'own', .8)
def hand(u, v): x = (u * 2 - 1); z = mix(-.30, .13, v); w = mix(.105, .215, v ** .7); return CUP + V((x * w, .045 - .13 * x * x * v - .03 * v, z + .05 * (1 - x * x)))
keep(sheet(hand, 5, 3, .075, 'bone', 'ownD', 1.2, 40, ref=tuple(CUP + V((0, -.8, 0)))), 1.5)
for i, (x, a, L) in enumerate(((-.185, -.55, .92), (-.065, -.18, 1.08), (.065, .18, 1.08), (.185, .55, .95))):
    b = CUP + V((x, -.02 - .12 * (abs(x) > .1), .14)); d = V((S(a), 0, C(a))); f = V((0, -1, 0)); P = [b, b + (d * .17 + f * .02) * L, b + (d * .24 + f * .20) * L, b + (d * .17 + f * .41) * L, b + (d * .02 + f * .53) * L]
    keep(leaf(P, [.050, .050, .046, .038, 0], .85, (S(a) * .2, -.7, .7), 0, 'bone', 1., 40), 2); T(ball(.052, P[1], (1, 1, 1), 6, 4), 'own', .6)
for s in (-1, 1):
    b = CUP + V((s * .15, -.03, -.20)); P = [b, b + V((s * .17, -.12, .02)), b + V((s * .20, -.30, .04)), b + V((s * .06, -.47, .05))]; keep(leaf(P, [.055, .050, .042, 0], .85, (s * .5, -.6, -.4), 0, 'bone', 1., 40), 2); T(ball(.054, P[1], 1, 6, 3), 'own', .6)
U.use('base', 'load'); skull(SKL, 1.42, jaw='jaw', open_=.6, lite=True)
U.use('base', 'gshot'); GS = O['GS']; little_skull(Matrix.Translation(GS) @ Matrix.Rotation(.35, 4, 'Z'), 1.42, n=10)

# ------------------------------------------------------------------ the basket of skulls, the lever, small skulls on chains
U.use('base', 'body'); B0 = O['BASKET']
T(loft([ring(B0 + V((0, 0, z)), r, r, 8) for z, r in ((-.16, .09), (-.12, .16), (.02, .215), (.10, .235), (.125, .235), (.125, .19), (.03, .17))], smooth=25), 'iron', 1.)
bone(B0 + V((.10, -.10, .0)), (-.52, 1.12, .68), .030)
for dx, dy, f in ((-.09, .06, -.6), (.07, -.07, .3)): detail(little_skull(Matrix.Translation(B0 + V((dx, dy, .13))) @ Euler((-.3, 0, f)).to_matrix().to_4x4(), .58, 'ink', n=7))
U.use('base', 'lever'); L0 = V(U.H['lever']); bone(L0, L0 + V((.12, 0, .70)), .034); T(ball(.056, L0 + V((.125, 0, .72)), 1, 6, 3), 'metal', .7)
for s, b in ((-1, 'chain_R'), (1, 'chain_L')):
    U.use('base', b); c = V(U.H[b]); T(tube([c + UP * .04, c - UP * .36], [.016, .016], 5, 2), 'iron', .5)
    for i in range(2): detail(T(ball(.034, c - UP * (.09 + .15 * i), (1, 1, 1.3), 5, 3), 'iron', .5))
    detail(little_skull(Matrix.Translation(c - UP * .47), .66)[1:])

# ------------------------------------------------------------------ the side's cloth: a war cloth down each flank, one tall banner
RG = {}
for s, b in ((-1, 'rag_R'), (1, 'rag_L')):
    U.use('base', b); D = V(U.H[b])
    def rag(u, v, s=s, D=D): f = abs(S(u * 3.5 * pi)); L = .92 - .22 * f + .05 * S(u * 7); return V((s * (.70 + .10 * sm(0, .30, v) + .030 * (f - .5) * v * 2 + .01), mix(1.08, -.40, u) + .02 * v, 1.36 - L * v))
    RG[s] = keep(sheet(rag, 14, 4, .014, 'team', 'lining', 1.5, 50, ref=(0, .4, 1.)), 1.4)
    T(tube([(s * .70, 1.16, 1.37), (s * .70, -.48, 1.37)], [.036, .036], 7, 2), 'own', .8); T(ball(.055, (s * .70, 1.17, 1.37), 1, 6, 3), 'metal', .6); T(ball(.055, (s * .70, -.49, 1.37), 1, 6, 3), 'metal', .6)
U.use('base', 'pole'); PO = V(U.H['pole']); T(tube([PO - UP * .05, PO + UP * 2.28], [.042, .034], 7, 2), 'ownD', .9)
for z in (1.05,): vertebra(PO + UP * z, UP, .058, 'bone', spine=False)
little_skull(Matrix.Translation(PO + UP * 2.44) @ Matrix.Rotation(-.35, 4, 'Z'), 1.05)
for s in (-1, 1): horn(PO + V((s * .09, .02, 2.54)), [PO + V((s * .22, .03, 2.60)), PO + V((s * .24, -.02, 2.80))], .034, 'ownD', 6)
U.use('base', 'banner'); B = V(U.H['banner']); T(tube([B + V((0, -.10, 0)), B + V((0, 1.10, 0))], [.030, .030], 7, 2), 'own', .8); T(ball(.048, B + V((0, 1.12, 0)), 1, 6, 3), 'metal', .6)
def flag(u, v): f = abs(S(u * 2.5 * pi + .2)); L = 1.16 - .26 * f - .10 * u; return B + V((.045 * S(u * 7 + v * 3) * (.3 + v), .02 + 1.04 * u, -.01 - L * v))
fl = keep(sheet(flag, 10, 4, .014, 'team', 'team', 1.5, 60, ref=tuple(B + V((-3, .5, -.5)))), 1.6)
for s in (-1, 1):        # a skull cut out in cream on both faces
    X = lambda y, z, d=.012: B + V((.045 * S((y - .02) / 1.04 * 7 + (.55 - z * 0) * 3) * .8 + s * (.016 + d), y, z)); Q = lambda P, pal, d: keep(T(forge._add([X(y, z, d) for y, z in P] + [X(y, z, -.01) for y, z in P], [tuple(range(len(P)))] + [(i, len(P) + i, len(P) + (i + 1) % len(P), (i + 1) % len(P)) for i in range(len(P))], 0), pal, .3), 9)
    Q([(.34, -.30), (.40, -.18), (.52, -.13), (.64, -.18), (.70, -.30), (.68, -.42), (.60, -.47), (.59, -.60), (.52, -.63), (.45, -.60), (.44, -.47), (.36, -.42)], 'mark', .010); Q([(.39, -.31), (.47, -.33), (.47, -.40), (.41, -.40)], 'ink', .018); Q([(.65, -.31), (.57, -.33), (.57, -.40), (.63, -.40)], 'ink', .018)

# ------------------------------------------------------------------ the wheels: iron tyres on crossed bones
for b, s in (('wheel_FR', -1), ('wheel_FL', 1), ('wheel_BR', -1), ('wheel_BL', 1)):
    U.use('base', b); c = V(U.H[b]); X, Y = V((0, 1, 0)), V((0, 0, 1)); rr = []
    for i in range(12): a = 2 * pi * i / 12; d = X * C(a) + Y * S(a); r = WR * (1.0 if i % 2 == 0 else .955); rr.append([c + d * r + V((-.085, 0, 0)), c + d * r + V((.085, 0, 0)), c + d * (WR - .115) + V((.062, 0, 0)), c + d * (WR - .115) + V((-.062, 0, 0))])
    keep(T(loft(rr, smooth=20, closed=True), 'iron', 1.2), 3)
    for i in range(3): a = pi * i / 3 + .25; d = X * C(a) + Y * S(a); limb(c + d * (WR - .09) + V((s * .012 * i, 0, 0)), c - d * (WR - .09) + V((s * .012 * i, 0, 0)), [(0, .075), (.14, .060), (.30, .036), (.70, .036), (.86, .060), (1, .075)], 'bone', 5, .9, .2, (s, 0, 0))
    T(loft([ring(c + V((s * x, 0, 0)), r, r, 6, 2, X, Y) for x, r in ((-.10, .11), (.08, .13), (.11, .13), (.13, .085), (.145, .07), (.27, .003))], smooth=25), 'metal', .9)

crewman(U, 'w_', hood=True); crewman(U, 'p_', helm=True, face=.0)

# ------------------------------------------------------------------ worn: arrows, a rib stump, cracks
U.use('W_0', 'body')
for p, d in ((V((-.30, -1.12, 1.16)), V((-.4, .25, .9))), (V((.58, -.55, 1.62)), V((.8, .2, .5))), (V((-.50, .70, 1.10)), V((-.9, .3, .4)))):
    d = d.normalized(); T(tube([p - d * .08, p + d * .42], [.013, .013], 5, 2), 'leather', .6)
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .26, p + d * .33, p + d * .46], [.005, .044, .032], .12, n, 0, 'fur', .5)
for s in (-1, 1): leaf([(s * (FX + .112), -.36, 1.30), (s * (FX + .118), -.42, 1.42), (s * (FX + .118), -.38, 1.50), (s * (FX + .112), -.50, 1.62)], [0, .020, .016, 0], .5, (s, 0, 0), 0, 'ink', 0)

# ------------------------------------------------------------------ the elements; its own: the gravestones break out in boulders
rot = lambda s: (0, 0, s * pi / 2)
U.kit(crest={'at': (0, -1.16, 1.16), 'k': 1.55, 'bone': 'body', 'rot': (-.15, 0, 0)}, shoulders=[{'at': (s * .60, -.84, 2.25), 's': s, 'k': 1.35, 'bone': 'body', 'first': True} for s in (-1, 1)],
      weapon={'at': tuple(A0 - UP * .05), 'k': (2.6, 2.6, .98), 'rot': rot(1), 'bone': 'arm', 'blade': False}, sign=[{'at': (s * .84, .34, .98), 'k': .92, 'rot': rot(s), 'bone': b, 'on': [RG[s]]} for s, b in ((-1, 'rag_R'), (1, 'rag_L'))],
      rim={'bone': 'body', 'points': [(p, (s * .6, -.1, .8), 1.5) for i, (p, s) in enumerate(RIB) if i // 2 in (1, 3)]}, back={'at': (0, 1.02, 1.42), 'k': 1.30, 'bone': 'body'}, feet={'k': 1.95})
for lv, L in ((0, ((-.40, .40, 1.28, -.5, 0, .22, .13), (.42, .50, 1.30, .5, .1, .24, .14))), (1, ((-.46, .78, 1.24, -.8, .3, .30, .15), (.46, .82, 1.24, .8, .3, .32, .16)))):
    U.use('E_Earth_%d' % lv, 'body')
    for i, (x, y, z, dx, dy, l, w) in enumerate(L): slab((x, y, z - .08), (dx, dy, 1), l + .08, w, w * .7, (x, -1, .3), 300 + i + lv)
small_out(.27, ('load', 'jaw', 'w_ft_R', 'w_ft_L', 'p_ft_R', 'p_ft_L'))
for o in F.groups['base']:        # nobody sees the winch, the lever and the little chains in a battle
    if o['bone'] in ('winch', 'lever', 'chain_R', 'chain_L'): detail(o)
U.finish(actions=[(n, U.old['act_' + n] if n != 'die' else tucked(U.old['act_die'], 'load'), n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die')])
