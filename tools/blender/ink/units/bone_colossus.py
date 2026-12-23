"""Bone Colossus, Ink Legend: a mammoth's skull on a hill of bones. A one-eyed dome of a skull with huge curling tusks hangs low before a hump that bristles with spines and
other men's bones; arms like bundled tree trunks reach the ground, a giant's thighbone for a club; the side's war mantle thrown over the hump, gold on brow, tusks and wrists. Always Gold."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
from race_bones_ink import *
HB = V((0, -.62, 2.98)); HC = V((0, -.92, 3.08))
U = InkUnit('bone_colossus', {'core': (0, -.36, 2.34), 'head': tuple(HB), 'jaw': (0, -.74, 2.72), 'eyes': tuple(HC + V((0, -.26, -.02)))}, tier=2); H = U.H
U.palette(own=('#cbb38c', '#8b7160', '#3b2b35'), ownD=('#7b6672', '#4b3a4c', '#1e1624'), bone=('#fbf1d4', '#c0aa86', '#5a4650'))
at = lambda M: (lambda *p: M @ V(p))

# ------------------------------------------------------------------ the trunk: black, and a cage of ribs round a light
U.use('base', 'chest')
tr = T(loft([kr((0, 0, 1.24), .26, .22, .24, 0, 12), kr((0, 0, 1.45), .36, .28, .30, 0, 12), kr((0, .02, 1.80), .25, .22, .26, 0, 12), kr((0, .04, 2.08), .50, .36, .42, 0, 12), kr((0, .04, 2.50), .80, .44, .58, 0, 12), kr((0, .02, 2.90), .92, .46, .66, 0, 12), kr((0, .08, 3.20), .72, .36, .62, 0, 12), kr((0, .20, 3.42), .30, .20, .36, 0, 12)], smooth=50), 'ink', 1.2)
U.soft(tr, lambda c: {'hips': 1 - sm(1.5, 1.72, c.z), 'spine': sm(1.5, 1.72, c.z) * (1 - sm(1.85, 2.15, c.z)), 'chest': sm(1.85, 2.15, c.z)})
keep(ribs((0, .02, 2.84), (0, .05, 2.02), .95, .60, 5, .078, gap=.24, front=1.06, drop=.35, end=.16, ink_=1., k=lambda t: .90 + .16 * S(pi * min(1, t * 1.1)) - .30 * t * t, spl=8), 1.5)
leaf([(0, -.56, 3.02), (0, -.65, 2.82), (0, -.66, 2.44), (0, -.56, 2.10)], [.10, .11, .075, 0], .5, (0, -1, 0), 0, 'own', 1.)
for s in (-1, 1): bone((s * .10, -.50, 3.02), (s * 1.04, -.16, 3.12), .085, 'own', 1., n=7)
keep(ribs((0, .04, 3.24), (0, .02, 3.06), .92, .62, 2, .066, gap=.30, front=1.04, drop=.10, ink_=.9, k=lambda t: .78 + .20 * t, spl=6), 1.2)
for i in range(4): t = i / 3; vertebra((0, mix(-.04, -.52, t), mix(3.30, 3.12, t)), (0, -1, -.35), .17 - .015 * i, 'bone' if i % 2 == 0 else 'own', back=(0, .2, 1), ink_=.9)
U.use('base', 'core'); K0 = V(H['core']); T(ball(.27, K0, (1, .9, 1.15), 8, 6, 20), 'glow', 0)
U.use('base', 'spine')
for i in range(3): vertebra((0, -.02 + .02 * i, 1.72 + .15 * i), (0, .1, 1), .17, 'own' if i % 2 else 'bone', spine=False, ink_=.9)
# the hump: spines through the cloth, long bones driven in
U.use('base', 'chest')
for (y, z), (dy, dz), L, w in (((.02, 3.36), (-.10, 1), .42, .085), ((.28, 3.46), (.22, 1), .62, .10), ((.54, 3.38), (.55, .85), .70, .105), ((.72, 3.14), (.85, .60), .62, .10), ((.80, 2.82), (1, .35), .50, .09), ((.76, 2.50), (1, .10), .38, .08)):
    b = V((0, y, z)); d = V((0, dy, dz)).normalized(); e = V((0, -d.z, d.y)); keep(leaf([b - d * .14, b + d * L * .35 - e * .03, b + d * L * .70 - e * .015, b + d * L + e * .06], [w * .8, w, w * .62, 0], .62, XX, 0, 'bone', 1.1, 40), 2)
for s in (-1, 1):
    for (x, y, z), (dx, dy, dz), L, p in (((.42, .34, 3.22), (.42, .30, 1), 1.02, 'own'), ((.62, .42, 3.02), (.85, .42, .85), .98, 'bone'), ((.66, .52, 2.70), (1, .75, .42), .72, 'own')):
        b = V((s * x, y, z)); d = V((s * dx, dy, dz)).normalized(); bone(b - d * .2, b + d * (L if s > 0 or p == 'bone' else L * .74), .062, p, .9, n=6)

# ------------------------------------------------------------------ the head: a mammoth's skull
def MH(z, rx, yf, yb, y=0., keel=0., p=2.3): return kr(HC + V((0, y, z)), rx, yf, yb, keel, 14, 0, p)
U.use('base', 'head')
sk = T(loft([MH(-.58, .15, .15, .10, -.02), MH(-.50, .215, .24, .16, -.02), MH(-.30, .245, .27, .22), MH(-.17, .335, .25, .30), MH(-.03, .385, .235, .36, .02), MH(.07, .355, .255, .38, .02), MH(.14, .325, .285, .40, .02), MH(.30, .365, .285, .42, .03), MH(.45, .315, .22, .36, .05), MH(.55, .17, .11, .22, .07)], smooth=30), 'bone', 1.5); keep(sk, 2); on = on_parts([sk]); F_ = lambda x, z, d=.008: V((x, on(x, HC.z + z) - d, HC.z + z))
poly = lambda P, pal='ink', o=0.: poly_on([(x, HC.z + z) for x, z in P], on, pal, 0, .014, o)
poly([(0, .115), (.085, .10), (.150, .015), (.120, -.085), (.045, -.150), (0, -.125), (-.045, -.150), (-.120, -.085), (-.150, .015), (-.085, .10)])      # the one eye: where the trunk grew
for s in (-1, 1):
    poly([(s * x, z) for x, z in ((.205, .060), (.300, .085), (.352, .020), (.330, -.075), (.245, -.095), (.195, -.020))])
    leaf([F_(s * .165, .095, .0), F_(s * .26, .130, .03), F_(s * .375, .115, .0)], [.014, .040, .006], .7, (s * .5, -1, .3), 0, 'bone', .8)
    leaf([F_(s * .13, -.17), F_(s * .20, -.28), F_(s * .16, -.47)], [.004, .022, 0], .4, (s * .5, -1, 0), 0, 'ink', 0); leaf([F_(s * .30, -.15), F_(s * .25, -.22), F_(s * .235, -.34)], [.030, .020, 0], .4, (s, -.6, 0), 0, 'ink', 0)
poly([(0, .135), (.055, .215), (.150, .285), (.215, .400), (.110, .445), (0, .535), (-.110, .445), (-.215, .400), (-.150, .285), (-.055, .215)], 'metal', -.034)      # a gold plate nailed on the brow
for s in (-1, 1): leaf([F_(s * .12, .33, .03), F_(s * .21, .38, .035), F_(s * .31, .50, -.03), F_(s * .34, .70, -.10)], [.045, .055, .042, 0], .4, (s * .4, -1, .2), 0, 'metal', .8)
leaf([F_(0, .30, .040), F_(0, .52, .035), F_(0, .84, -.10)], [.05, .075, 0], .5, (0, -1, .4), 0, 'metal', .8)
T(loft([kr(HB + V((0, .22, -.10)), .30, .26, .3, 0, 9), kr(HC + V((0, .12, -.05)), .28, .2, .25, 0, 9)]), 'ink', .5)
U.use('base', 'eyes'); E0 = F_(0, -.012, .0); leaf([E0 + V((-.105, .0, .035)), E0 + V((0, -.022, -.012)), E0 + V((.105, .0, .035))], [.004, .052, .004], .5, (0, -1, 0), 0, 'glow', 0)
for s in (-1, 1): leaf([F_(s * .225, -.012, .012), F_(s * .275, .008, .016), F_(s * .330, .030, .010)], [.004, .022, .002], .5, (s * .7, -1, 0), 0, 'glow', 0)
U.use('base', 'head')
for s in (-1, 1):
    TK = [HC + V((s * x, y, z)) for x, y, z in ((.150, -.13, -.44), (.27, -.34, -.76), (.45, -.70, -.94), (.50, -1.08, -.80), (.38, -1.30, -.44), (.24, -1.32, -.12))]
    keep(T(tube(TK, [.105, .108, .100, .082, .055, 0], 8, 16, smooth=40), 'bone', 1.4), 2)
    sp = spline(TK, 41)
    for t, r in ((9, .118), (17, .112)): d = (sp[t + 1] - sp[t - 1]).normalized(); M = frame(sp[t], d, (0, 0, 1)); T(loft([[M @ q for q in ring((0, 0, z), k, k, 9)] for z, k in ((-.050, r * .9), (-.044, r * 1.06), (.044, r * 1.06), (.050, r * .9))], smooth=30), 'metal', .8)
    cp_ = T(tube(sp[33:], [.058, .050, .036, .018, 0], 8, 6, smooth=40), 'metal', .9); warp(cp_, lambda v: v)
U.use('base', 'jaw')
T(loft([kr(HC + V((0, .10, -.42)), .22, .20, .14, 0, 9), kr(HC + V((0, .04, -.62)), .19, .26, .12, .02, 9), kr(HC + V((0, .0, -.74)), .10, .24, .08, .04, 9), kr(HC + V((0, -.06, -.84)), .03, .16, .03, .04, 9)], smooth=30), 'own', 1.1)
for s in (-1, 1): leaf([HC + V((s * .19, .06, -.60)), HC + V((s * .27, .16, -.36)), HC + V((s * .29, .20, -.12))], [.085, .075, .03], .4, (s, 0, 0), 0, 'own', .9)

# a collar of other men's skulls
U.use('base', 'chest')
for (x, y, z), k, yaw, p in (((-.38, -.56, 2.92), 1.15, -.35, .1), ((.40, -.57, 2.90), 1.22, .4, .05), ((-.80, -.44, 2.76), 1.05, -.8, .0), ((.82, -.42, 2.80), .98, .75, 0)):
    little_skull(Matrix.Translation((x, y, z)) @ Euler((p, 0, yaw)).to_matrix().to_4x4(), k)

# ------------------------------------------------------------------ the hips, the legs
U.use('base', 'hips')
for s in (-1, 1): keep(leaf([(s * .10, -.30, 1.28), (s * .36, -.30, 1.42), (s * .56, -.14, 1.62), (s * .58, .10, 1.74)], [.10, .17, .15, 0], .35, (s * .5, -1, .2), 0, 'bone', 1.1, 40), 1.5)
T(loft([kr((0, 0, z), rx, ry, ry * 1.08, 0, 14) for z, rx, ry in ((1.50, .42, .34), (1.515, .475, .385), (1.655, .445, .365), (1.67, .38, .31))], smooth=30), 'leather', 1.)
bk = leaf([(0, -.40, 1.76), (0, -.45, 1.58), (0, -.40, 1.36)], [.05, .15, 0], .35, (0, -1, 0), 0, 'metal', 1.); little_skull(Matrix.Translation((0, -.45, 1.61)), .60, 'ink')
for s, sd in ((-1, '_R'), (1, '_L')):
    th, sh, ft = V(H['thigh' + sd]), V(H['shin' + sd]), V(H['foot' + sd])
    U.use('base', 'thigh' + sd); bundle(th + UP * .06, sh + UP * .02, .105, .125, 3, .5); cuff(th, sh, .52, .235, .11, 'leather')
    U.use('base', 'shin' + sd); bundle(sh, ft + UP * .03, .090, .095, 3, -.5, ('own', 'bone', 'bone')); little_skull(Matrix.Translation(sh + V((0, -.17, .02))) @ Euler((-.10, 0, s * .15)).to_matrix().to_4x4(), 1.18, 'ink'); cuff(sh, ft, .72, .185, .10, 'metal')
    U.use('base', 'foot' + sd); T(loft([kr((ft.x, ft.y + .08, .02), .15, .16, .15, 0, 9), kr((ft.x, ft.y + .03, .13), .165, .20, .15, 0, 9), kr((ft.x, ft.y, .25), .10, .10, .10, 0, 9)], smooth=30), 'own', 1.1)
    for i in (-1, 0, 1): d = V((s * .12 + i * .34, -1, 0)).normalized(); b = V((ft.x + i * .09, ft.y - .06, .10)); keep(leaf([b, b + d * .16 + UP * .055, b + d * .30 + UP * .015, b + d * .46 - UP * .095], [.062, .070, .058, 0], .95, (0, 0, 1), 0, 'bone', 1., 40), 1.5)
def fly_(u, v):
    a = u * 2 - 1; L = 1.06 - .16 * abs(S(a * 3.2 + .5)) - .06 * a; w = mix(.29, .40, v); return V((a * w, -.40 - .10 * sm(0, .3, v) - .05 * v - .035 * abs(S(a * 3)) * v + .06 * a * a, 1.60 - L * v))
U.use('base', 'flap'); fl = keep(sheet(fly_, 9, 5, .016, 'team', 'lining', 1.4, 50), 1.6)
U.use('base', 'chain'); c = V(H['chain'])
for i in range(3): T(ball(.052, c - UP * (.08 + .15 * i), (.8, .8, 1.4), 6, 4), 'iron', .6)
detail(little_skull(Matrix.Translation(c - UP * .64) @ Euler((0, 0, .5)).to_matrix().to_4x4(), .85)[1:])

# ------------------------------------------------------------------ the war mantle over the hump
def mantle(u, v):
    a = mix(-1.52, 1.60, u); f = abs(S(u * 5.5 * pi)); Q = [(0., .40, .30, 3.36), (.16, .74, .58, 3.30), (.34, .96, .80, 3.02), (.60, 1.00, .92, 2.50), (1., 1.04, 1.02, 1.62)]; j = 0
    while j < 3 and v > Q[j + 1][0]: j += 1
    t = clamp((v - Q[j][0]) / (Q[j + 1][0] - Q[j][0])); m = [mix(x, y, t) for x, y in zip(Q[j], Q[j + 1])]; r = 1 + (.03 + .12 * v) * (.5 - f); z = m[3] + .17 * max(0, C(a)) * (1 - v) + .24 * f * v ** 3 + (.55 * sm(.8, 1.6, abs(a)) - .15) * v ** 2
    return V((S(a) * m[1] * r, C(a) * m[2] * r + .06, z))
U.use('base', 'chest'); mt = U.chain(keep(sheet(mantle, 22, 9, .016, 'team', 'lining', 1.7, 55, ref=(0, 0, 2.2)), 1.6), 'chest', 'rag')
mt_w = F.wts[mt.name]; F.wts[mt.name] = lambda c: {'chest': 1.} if c.z > 2.35 else (lambda t: {'chest': 1 - t, 'rag': t})(.75 * sm(2.35, 1.6, c.z))
U.use('base', 'rag')
def tail(u, v): a = u * 2 - 1; f = abs(S(a * 4)); return V((a * mix(.36, .46, v), .37 + .10 * v + .04 * f * v, 1.60 - (.80 - .18 * f) * v))
sheet(tail, 9, 3, .014, 'clothD', 'ink', 1., 50, ref=(0, 0, 1.4))

# ------------------------------------------------------------------ the arms: bundled bones, gold wrists
for s, sd in ((-1, '_R'), (1, '_L')):
    a, f, h = V(H['arm' + sd]), V(H['fore' + sd]), V(H['hand' + sd]); out = V((s, 0, 0))
    U.use('base', 'arm' + sd); T(ball(.20, a, (1, 1, 1), 8, 5), 'ink', .8); bundle(a - UP * .02, f + UP * .04, .115, .130, 3, .5 * s, up=(s, -.6, 0)); cuff(a, f, .60, .255, .13, 'leather', up=(s, -.6, 0))
    U.use('base', 'fore' + sd); T(ball(.17, f, (1, 1, .9), 8, 5), 'own', 1.); leaf([f + V((s * .04, .08, .06)), f + V((s * .10, .28, .06)), f + V((s * .12, .52, .16))], [.12, .09, 0], .8, (0, .2, 1), 0, 'bone', 1., 40)
    bundle(f - UP * .02, h + UP * .04, .125, .150, 4, -.5 * s, ('bone', 'own', 'bone', 'own'), flare=1.25, up=(s, -.6, 0)); cuff(f, h, .80, .345, .16, 'metal', 9, up=(s, -.6, 0), ink_=1.1); cuff(f, h, .30, .285, .07, 'leather', up=(s, -.6, 0))
    for i in range(3): q = f.lerp(h, .72 + .10 * i); d = V((s * .9, .35 - .35 * i, .35)).normalized(); leaf([q + d * .27, q + d * .40, q + d * .62], [.055, .045, 0], .8, (0, 0, 1), 0, 'metal', .8)
G = V(H['club']); ga = Matrix.Rotation(.27, 3, 'X') @ V((0, -S(2.2), C(2.2))); U.use('base', 'hand_R'); keep(fist(grip_frame(G, ga, V(H['fore_R'])), -1, 'bone', 4.2, bar=.034), 1.3)
hl = V(H['hand_L']); U.use('base', 'hand_L'); keep(claw_hand(frame(hl + UP * .02, (-.10, .06, 1), (-.75, -1, 0)), 1, 3.9, curl=.42, spread=1.1, claw=.45), 1.5)

# the shoulders: a painted shell with gold horns on his left, a giant's skull on his right
U.use('base', 'arm_L'); AL = V(H['arm_L'])
def shell_(u, v, k=0):
    a = u * 2 - 1; r = [.02, .30, .50, .60][min(3, int(round(v * 3)))]; pk = .09 * (1 - abs(a)) * (v > .9); q = V((.10 + C(a * 1.75) * (r + pk) * 1.12, S(a * 1.75) * r * 1.05, [.47, .42, .22, -.10][min(3, int(round(v * 3)))] - pk * 1.3 - .12 * a * a * v + (.05 if int(round(u * 8)) % 2 == 0 and v > .9 else 0)))
    return AL + V((0, .0, .02 - .13 * k)) + q * (1 + .16 * k)
for k in (1, 0):
    keep(sheet(lambda u, v: shell_(u, v, k), 8, 3, .035, 'field', 'field', 1.5, 30, ref=tuple(AL - V((.2, 0, .3)))), 3); P = [shell_(i / 8, 1, k) for i in range(9)]; rs = []
    for i, p in enumerate(P): d = (p - AL).normalized(); rs.append([p + d * .030, p + V((0, 0, .055)) + d * .010, p - d * .035, p - V((0, 0, .055))])
    keep(T(loft(rs, smooth=25), 'metal', 1.), 1.5)
for y, L in ((-.26, .34), (.0, .46), (.26, .36)): b = AL + V((.20, y, .38)); keep(leaf([b, b + V((.09, y * .2, .5 * L)), b + V((.10, y * .5, L)) + V((-.03, 0, 0))], [.085, .062, 0], .9, (0, 1, 0), 0, 'metal', 1.), 1.5)
U.use('base', 'arm_R'); AR = V(H['arm_R']); SKR = Matrix.Translation(AR + V((-.13, -.10, .26))) @ Euler((-.10, .25, -.62)).to_matrix().to_4x4(); skull(SKR, 2.55, jaw=None, lite=True, brow=1.3, teeth=4)
for s in (-1, 1): keep(horn(SKR @ V((s * .26, .02, .22)), [SKR @ V((s * .44, .02, .30)), SKR @ V((s * .56, -.03, .48)), SKR @ V((s * .50, -.10, .68))], .075, 'ownD', 7, steps=8), 1.5)

# ------------------------------------------------------------------ the club: a giant's thighbone
U.use('base', 'club'); y_ = lambda y, x=0., z=0.: G + V((x, y, z))
keep(limb(y_(.52), y_(-1.72), [(0, .10), (.03, .165), (.08, .15), (.14, .098), (.45, .098), (.70, .125), (.84, .20), (.90, .215), (.94, .16)], 'bone', 9, 1.4, .12, (0, 0, 1)), 2)
for x in (-1, 1): keep(T(ball(.215, y_(-1.72, x * .125, -.02), (.95, 1.15, 1.15), 9, 6, 35), 'bone', 1.4), 2)
cuff(y_(.5), y_(-1.7), .725, .165, .15, 'metal', 9, 6, .26, (0, 0, 1)); cuff(y_(.5), y_(-1.7), .24, .118, .40, 'leather', 8, up=(0, 0, 1)); cuff(y_(.5), y_(-1.7), .56, .118, .06, 'iron', 8, up=(0, 0, 1))
for x in (-1, 1): leaf([y_(-1.62, x * .24, .06), y_(-1.66, x * .40, .10), y_(-1.72, x * .56, .22)], [.06, .05, 0], .9, (0, 1, 0), 0, 'iron', .9)
leaf([y_(-1.70, 0, .16), y_(-1.76, 0, .32), y_(-1.88, 0, .50)], [.06, .05, 0], .9, (1, 0, 0), 0, 'iron', .9); leaf([y_(-1.70, 0, -.18), y_(-1.76, 0, -.32), y_(-1.88, 0, -.46)], [.06, .05, 0], .9, (1, 0, 0), 0, 'iron', .9)

# ------------------------------------------------------------------ the banner on its back
U.use('base', 'banner'); B0 = V(H['banner']); T(tube([B0 - UP * .60, B0 + V((.02, .05, 1.32))], [.062, .050], 7, 2), 'ownD', 1.); FL = V(H['flag'])
little_skull(Matrix.Translation(B0 + V((.02, .05, 1.47))) @ Euler((0, 0, -.4)).to_matrix().to_4x4(), 1.05)
for s in (-1, 1): horn(B0 + V((.02 + s * .10, .07, 1.54)), [B0 + V((.02 + s * .26, .08, 1.60)), B0 + V((.02 + s * .28, .02, 1.84))], .042, 'metal', 6)
T(tube([FL + V((0, -.16, .02)), FL + V((0, 1.02, .02))], [.042, .036], 7, 2), 'own', .9); T(ball(.065, FL + V((0, 1.03, .02)), 1, 7, 4), 'metal', .7)
U.use('base', 'flag')
def flag(u, v): f = abs(S(u * 2.5 * pi + .3)); L = 1.30 - .34 * f - .12 * u; return FL + V((.05 * S(u * 6 + v * 3) * (.3 + v), .03 + .94 * u, -L * v))
keep(sheet(flag, 10, 4, .016, 'team', 'team', 1.5, 60, ref=tuple(FL + V((-4, .5, 0)))), 1.8)

# ------------------------------------------------------------------ worn
U.use('W_0', 'chest')
for p, d in ((V((.42, .62, 3.10)), V((.4, .8, .5))), (V((-.60, .66, 2.72)), V((-.5, .9, .3))), (V((.10, .92, 2.30)), V((.1, 1, .2)))):
    d = d.normalized(); T(tube([p - d * .1, p + d * .52], [.017, .017], 5, 2), 'leather', .7)
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .32, p + d * .40, p + d * .56], [.006, .055, .040], .12, n, 0, 'fur', .6)
U.use('W_0', 'head'); leaf([F_(.10, .44, .012), F_(.17, .33, .012), F_(.12, .27, .012), F_(.20, .16, .012)], [0, .020, .017, 0], .5, (0, -1, .1), 0, 'ink', 0)
U.use('W_0', 'club'); leaf([y_(-1.0, -.112, .05), y_(-.85, -.108, -.02), y_(-.72, -.104, .04), y_(-.52, -.10, -.03)], [0, .020, .016, 0], .5, (-1, 0, 0), 0, 'ink', 0)

# ------------------------------------------------------------------ the elements; its own shadow: black claws reach out of the cage
CM = frame(y_(-.10), (0, -1, 0), (-1, 0, 0))
U.kit(crest={'at': HC + V((0, .10, .17)), 'k': (2.3, 2.7, 2.6)}, shoulders=[{'at': AR + V((-.30, .20, .56)), 's': -1, 'k': 2.0, 'bone': 'arm_R', 'first': False}, {'at': AL + V((.32, .18, .40)), 's': 1, 'k': 2.0, 'bone': 'arm_L'}],
      weapon={'M': CM @ Matrix.Diagonal((3.6, 3.6, 1.42, 1)), 'bone': 'club', 'blade': False}, sign={'at': (0, 0, 1.12), 'k': 1.0, 'bone': 'flap', 'on': [fl]},
      back={'at': (0, .52, 3.02), 'k': 1.85}, feet={'k': 2.1})
U.use('E_Shadow_0', 'chest')
for s in (-1, 1): hook([K0 + V((s * .12, -.10, .05)), K0 + V((s * .34, -.36, .16)), K0 + V((s * .52, -.44, -.02)), K0 + V((s * .40, -.50, -.22))], .060, (0, -1, .2), 8)
small_out(.33, ('eyes', 'head'))
U.finish(light=2700)
