"""Hoardguard, Ink Legend: a treasure chest that walks. The oldest of the dragonkin, the one who never leaves the hoard: as wide as he is tall, no wings, a head like a snapping turtle's low between his shoulders,
the horns worn down to stubs, small patient eyes. He has lain on the gold so long that it grew on: his back is a dome of great lapping scales, stone at the rim, gold on the crown, coins grown in between; his side's cloth
hangs from under the gold down to his heels. On the left arm the first coin ever laid there, as big as a door, a square hole in it to look through; in the right fist the weight it was weighed with, on a haft.
Bones of its own: `dome` (the shell, it can close over him), `shield` (the coin, its joint in its middle), `mace` (turns with the right hand). His moves: moves/hoardguard.py."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_dragonkin_ink import *
import race_automata_ink as A_
import kits
rail = A_.rail
SDS = ((-1, '_R'), (1, '_L')); m2 = lambda s, p: V((s * p[0], p[1], p[2]))
SH, ELB = (.86, -.10, 1.74), (1.10, .02, 1.24); HR, HL = (-1.12, -.42, .94), (.80, -.74, .98)
HIP, KNEE, ANK = (.36, .04, .96), (.46, -.10, .56), (.48, .02, .19); FY = {-1: -.26, 1: .26}
HC = V((0, -.84, 2.07)); HK = 1.18
B_ = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, .04, 1.0)), 'spine': ('hips', (0, .04, 1.18)), 'chest': ('spine', (0, .06, 1.46)), 'dome': ('chest', (0, .20, 1.72)), 'head': ('chest', (0, -.42, 1.88)), 'jaw': ('head', (0, -.74, 1.98)),
      **{k: v for s, sd in SDS for k, v in (('pad' + sd, ('chest', m2(s, (.80, -.10, 1.86)))), ('arm' + sd, ('chest', m2(s, SH))), ('fore' + sd, ('arm' + sd, m2(s, ELB))), ('hand' + sd, ('fore' + sd, HR if s < 0 else HL)), ('thigh' + sd, ('hips', m2(s, HIP))), ('shin' + sd, ('thigh' + sd, m2(s, KNEE))), ('foot' + sd, ('shin' + sd, m2(s, ANK))))},
      'mace': ('hand_R', HR), 'shield': ('hand_L', (.80, -.95, .98)), 'cape': ('dome', (0, 1.00, 1.42)), 'cape2': ('cape', (0, 1.12, 1.06)), 'cape3': ('cape2', (0, 1.17, .72)), 'tab': ('hips', (0, -.46, .98)), 'tab2': ('tab', (0, -.54, .64)),
      'tail': ('hips', (0, .46, .88)), 'tail2': ('tail', (0, .92, .50)), 'tail3': ('tail2', (.06, 1.26, .20))}
U = InkUnit('hoardguard', lambda B: dict(B_), old='winterguard_knight'); H = {k: V(v) for k, v in U.H.items()}
U.palette(skin=('#656977', '#3d404d', '#181822'), skinD=('#4a4d5a', '#2c2e39', '#12121a'), hide=('#c7a083', '#8b6656', '#3e2a2e'), bone=('#e2d3b4', '#a58d72', '#4d3b3b'), own=('#a3957f', '#695c56', '#28222a'))
HIDE, DARK, BEL, ROCK = 'skin', 'skinD', 'hide', 'own'

# ------------------------------------------------------------------ trunk: a barrel, pale plates down the front
U.use('base', 'chest')
SEC = [(.80, .04, .40, .36, .36), (.94, .02, .56, .50, .46), (1.12, .0, .66, .60, .55), (1.34, .0, .74, .64, .64), (1.58, .04, .82, .58, .70), (1.80, .08, .84, .48, .70), (1.98, .12, .62, .36, .56)]
torso = keep(T(loft([kr((0, y, z), rx, yf, yb, .012, 18, 0, 2.3) for z, y, rx, yf, yb in SEC], smooth=48), HIDE, 1.5), 1.3)
tw = lambda c: (lambda a, b: {'hips': 1 - a, 'spine': a * (1 - b), 'chest': b})(sm(1.02, 1.24, c.z), sm(1.28, 1.56, c.z))
U.soft(torso, tw); front = ray([torso])
PL = [(1.78, .20), (1.66, .28), (1.53, .33), (1.39, .35), (1.25, .35), (1.11, .33), (.98, .28)]
for (z, w), (z1, _) in zip(PL, PL[1:]):
    h = z - z1
    def sc(u, v, z=z, w=w, h=h): a = u * 2 - 1; q = front((a * w * (1 - .06 * v), 0, z - (h * 1.12 + .20 * w * (1 - abs(a)) - .10 * w) * v)); return q + V((0, -.004 - .036 * v - .014 * (1 - abs(a)), 0))
    U.soft(sheet(sc, 4, 2, .016, BEL, 'ink', 1., 24, ref=(0, .3, z)), tw)

# ------------------------------------------------------------------ the dome. a: round it (0 straight back, + to his left), t: down from its crown (pi/2 its waist)
TH = .70; DC = V((0, .20, 1.69)); ZA = V((0, S(TH), C(TH))); BA = V((0, C(TH), -S(TH))); DR = (1.02, .92, .96)
def dm(a, t, o=0.): return DC + XX * S(a) * S(t) * (DR[0] + o) + BA * C(a) * S(t) * (DR[1] + o) + ZA * C(t) * (DR[2] + o)
def dn(a, t): return (XX * S(a) * S(t) / DR[0] + BA * C(a) * S(t) / DR[1] + ZA * C(t) / DR[2]).normalized()
U.use('base', 'dome')
keep(T(loft([[dm(2 * pi * i / 14, t, -.06) for i in range(14)] for t in (.30, .9, 1.35, 1.74)] + [[dm(2 * pi * i / 14, 1.70, -.22) for i in range(14)]], (True, True), 50), 'ink', 1.), 1.2)
def scale(a0, w, t0, t1, pal, lift=.075, base=.0, ink=1.2, ridge=.035, nu=4, nv=3, k=2.):
    """One great scale of the dome: w half its width (radians round the dome), from t0 down to its point at t1."""
    def fn(u, v):
        b = u * 2 - 1; pt = 1 - .34 * abs(b) ** 1.5; t = t0 + (t1 - t0) * v * pt; q = (.80 + .28 * S(clamp(v * 1.25) * pi * .62)); return dm(a0 + b * w * q, t, base + lift * v * pt + ridge * (1 - abs(b)) - .03 * abs(b) ** 2)
    o = keep(sheet(fn, nu, nv, .030, pal, 'ink', ink, 24, ref=DC), k); return o, fn
def row(n, t0, t1, pal, ph=0., skip=lambda a: False, wk=1.10, **kw):
    for i in range(n):
        a = 2 * pi * (i + ph) / n; a = a - 2 * pi if a > pi else a
        if skip(a): continue
        o, fn = scale(a, pi / n * wk, t0, t1, pal, **kw)
        if pal == 'field' and abs(a) > 1.4: E = [fn(u / 6, 1.) for u in range(7)]; keep(rail([p + (p - DC).normalized() * .012 for p in E], [(p - DC) for p in E], .026, .028, 'metal', .8), 1.4)
DRP = 1.30          # the cloth covers the back this far round to either side
FRT = lambda a: abs(a) > 2.75          # in front the shell is open: there the head comes out
row(12, 1.18, 1.98, ROCK, .5, lambda a: abs(a) < DRP - .10 or FRT(a), lift=.14, base=.0, ridge=.075, wk=.98)          # the rim, stone
row(10, .36, 1.42, 'field', .0, lambda a: abs(a) < DRP - .20, lift=.12, base=.035, ridge=.06, wk=1.0)          # one row painted in his side's colour
def de(l, f, o=0.):
    """The same shell, measured from brow to tail: f = 0 straight ahead, pi/2 on top, pi behind; l: out to his left."""
    d = XX * S(l) + (UP * S(f) - YY * C(f)) * C(l); return DC + XX * d.x * (DR[0] + o) + BA * d.dot(BA) * (DR[1] + o) + ZA * d.dot(ZA) * (DR[2] + o)
for f0, ls in ((1.02, (-.21, .21)), (1.40, (-.41, 0, .41)), (1.82, (-.21, .21)), (2.22, (-.38, 0, .38)), (2.60, (0,))):          # the crown, gold: great scales that lap toward the tail
    for l0 in ls:
        def gs(u, v, l0=l0, f0=f0): b = u * 2 - 1; pt = 1 - .36 * abs(b) ** 1.5; q = .84 + .24 * S(clamp(v * 1.25) * pi * .62); return de(l0 * (1 - .10 * v) + b * .235 * q, f0 + .72 * v * pt, .070 + .145 * v * pt + .055 * (1 - abs(b)) * (.4 + .6 * v) - .02 * b * b)
        keep(sheet(gs, 4, 3, .032, 'metal', 'ink', 1.6, 24, ref=DC), 3.)
c_ = de(0, 1.04, .15); coin(c_, c_ - DC, .19, ink=1.)          # and one that sits on his brow of gold like a seal
for s in (-1, 1):
    for a, t, r_, o in ((1.86, 1.50, .125, .20), (2.50, 1.44, .105, .20)): coin(dm(s * a, t, o), dn(s * a, t) + V((0, 0, .25)), r_, ink=.8)          # coins, grown in where they lay

# ------------------------------------------------------------------ the cloth from under the gold: over the shell, and down to his heels
CP = spline([V((0, 1.02, 1.42)), V((0, 1.13, 1.10)), V((0, 1.19, .74)), V((0, 1.22, .40))], 31); T0, T1 = .34, 1.66
def drape(u, v):
    b = u * 2 - 1; f = abs(S((u * 4.) * pi)); V1 = .48
    if v <= V1: return dm(b * DRP * (.96 + .04 * v), mix(T0, T1, v / V1), .075 + .05 * v / V1 + .030 * (f - .4) * v / V1)
    q = (v - V1) / (1 - V1); e = dm(b * DRP, T1, .125 + .03 * (f - .4)); L = q * (.70 + .12 * f + .30 * min(1, abs(b) * 1.6) - .20 * b ** 4); i = min(29, int(L * 30)); c = CP[i].lerp(CP[i + 1], L * 30 - i); d = c - CP[0]; w = 1 - .20 * L
    return V((e.x * w, e.y + d.y - .10 * b * b * L + .05 * (f - .5) * L, e.z + (d.z) * (1 - .22 * b * b)))
dr = keep(sheet(drape, 16, 8, .018, 'team', 'lining', 1.7, 45, ref=DC), 1.8)
def cw(c):
    t = sm(1.55, 1.15, c.z) * sm(.22, .66, c.y); a, b = sm(1.25, .92, c.z), sm(.92, .60, c.z); return {'dome': 1 - t, 'cape': t * (1 - a), 'cape2': t * a * (1 - b), 'cape3': t * a * b}
U.soft(dr, cw)
for u in (0, 1):          # a coin sewn on wherever its edge would lift
    for v, r_ in ((.22, .10), (.36, .10)): p = drape(u, v); a = (u * 2 - 1) * DRP; t = mix(T0, T1, v / .48); coin(p + dn(a, t) * .075, dn(a, t) + UP * .1, r_ * 1.15, ink=.8)

# ------------------------------------------------------------------ head: a snapping turtle's, with a dragon's brow
HM = Matrix.Translation(HC) @ Matrix.Rotation(.14, 4, 'X') @ Matrix.Diagonal((HK, HK, HK, 1)); HP = lambda x, y, z: HM @ V((x, y, z)); HN = lambda *n: HM.to_3x3() @ V(n)
U.use('base', 'chest'); neck = D.sweep([(0, .10, 1.70), (0, -.22, 1.78), (0, -.52, 1.90), (0, -.78, 2.03)], [(.42, .30, .34), (.36, .27, .30), (.30, .22, .26), (.26, .17, .20)], HIDE, (0, 0, -1), .05, 12, 1.2, 50, 5)
U.soft(neck, lambda c: (lambda t: {'chest': 1 - t, 'head': t})(sm(-.10, -.60, c.y)))
for i, (y, z, w) in enumerate(((-.34, 2.02, .20), (-.52, 2.09, .18))):          # two folds of plate over the nape
    def nf(u, v, y=y, z=z, w=w): a = (u * 2 - 1) * 1.35; return V((S(a) * w * 1.75, y - .20 * v - .05 * v * C(a), z - .26 + C(a) * .30 - .015 * v + .02 * (1 - v)))
    U.soft(sheet(nf, 6, 2, .02, DARK, 'ink', .9, 30, ref=(0, y, 1.7)), lambda c: {'chest': .4, 'head': .6})
U.use('base', 'head'); SKL = [(0, 1), (.60, .90), (1, .20), (.86, -.55), (.42, -1), (0, -1)]
spar([(HP(0, .16, -.01), .17, .14, .14), (HP(0, .05, .015), .235, .165, .16), (HP(0, -.09, .02), .245, .150, .135), (HP(0, -.21, .005), .195, .120, .105), (HP(0, -.33, -.010), .150, .102, .075), (HP(0, -.42, -.025), .110, .085, .062)], HIDE, HN(0, 0, 1), SKL, 1.4, 26)
keep(D.sweep([HP(0, -.26, .115), HP(0, -.37, .098), HP(0, -.455, .030), HP(0, -.465, -.075), HP(0, -.440, -.150)], [(.075, .02, .035), (.105, .030, .06), (.098, .045, .06), (.062, .035, .045), (0, 0, 0)], 'bone', HN(0, -.6, 1), .35, 8, 1.2, 28), 2)          # the beak
for s in (-1, 1):
    leaf([HP(s * .040, -.476, .040), HP(s * .070, -.452, .058)], [.013, .008], .5, HN(s * .7, -1, .4), 0, 'ink', 0)          # nostrils
    leaf([HP(s * .10, -.300, .030), HP(s * .190, -.215, .048), HP(s * .245, -.080, .070)], [.020, .062, .010], .35, HN(s * .8, -.7, .25), 0, 'ink', 0)
    leaf([HP(s * .155, -.268, .030), HP(s * .200, -.212, .040), HP(s * .232, -.140, .052)], [.004, .030, .003], .7, HN(s * .85, -.7, .3), 0, 'glow', 0)          # small eyes, far under the brow
    leaf([HP(s * .130, -.285, -.012), HP(s * .205, -.215, -.018), HP(s * .245, -.110, .0)], [.004, .022, .003], .8, HN(s * .8, -.7, 0), 0, DARK, .6, 30)          # the bag under it
    keep(leaf([HP(s * .040, -.330, .105), HP(s * .150, -.255, .118), HP(s * .245, -.110, .135), HP(s * .315, .08, .150)], [.045, .066, .068, .010], .70, HN(s * .45, -.35, .85), 6, DARK, 1.1, 30), 1.8)          # a shelf of a brow
    # what is left of the horns: two thick stubs, worn round
    q = [HP(s * .125, .035, .115), HP(s * .185, .110, .205), HP(s * .225, .205, .262), HP(s * .245, .275, .275)] if s < 0 else [HP(s * .125, .035, .115), HP(s * .180, .105, .195), HP(s * .205, .155, .230), HP(s * .212, .180, .240)]
    keep(D.sweep(q, [.098, .086, .072, .040] if s < 0 else [.098, .088, .080, .052], 'bone', HN(0, 0, 1), .25, 8, 1.2, 30), 2)
    leaf([HP(s * .03, -.440, -.115), HP(s * .125, -.330, -.085), HP(s * .175, -.200, -.075), HP(s * .220, -.05, -.030), HP(s * .235, .0, .0)], [.014, .017, .020, .014, 0], .3, HN(s, -.35, -.1), 0, 'ink', 0)          # the mouth, turned down
    for y, z, L, w, up_ in ((.0, -.085, .24, .075, -.07), (.03, .02, .26, .080, .05)): keep(leaf([HP(s * .205, y - .02, z), HP(s * (.215 + L * .50), y + L * .42, z + up_ * .4), HP(s * (.215 + L * .74), y + L * .95, z + up_)], [w, w * .95, 0], .30, HN(s * .55, -1, .3), 0, ROCK, .9), 1.3)          # plates behind the cheek
U.use('base', 'jaw')
spar([(HP(0, .06, -.120), .165, .04, .075), (HP(0, -.09, -.118), .180, .045, .082), (HP(0, -.24, -.108), .140, .040, .062), (HP(0, -.355, -.105), .085, .030, .045), (HP(0, -.400, -.100), .040, .02, .025)], DARK, HN(0, 0, 1), BOXY, 1.2, 26)
for s in (-1, 1): claw(HP(s * .118, -.290, -.085), HN(s * .18, -.05, 1), .115, .026, HN(s, -.5, 0), HN(0, 1, 0), 'bone', .2, .6, 0)          # two old teeth that no longer fit in
for x, y, L, w in ((0, -.335, .17, .052), (-.095, -.215, .19, .050), (.095, -.215, .19, .050)): keep(leaf([HP(x * .8, y, -.130), HP(x * 1.25, y + L * .02, -.155 - L * .50), HP(x * 1.2, y + L * .32, -.16 - L * .95)], [w * .9, w, 0], .55, HN(x * 5, -1, 0), 4, ROCK, .9), 1.3)          # a beard of stone

# ------------------------------------------------------------------ legs like gateposts
for s, sd in SDS:
    hp, kn, an = m2(s, HIP), m2(s, KNEE), m2(s, ANK); fy = FY[s]; f = V((S(fy), -C(fy), 0)); X = V((C(fy), S(fy), 0))
    U.use('base', 'thigh' + sd); keep(T(loft([kr(c, rx, yf, yb, kl, 12, fy) for c, rx, yf, yb, kl in ((hp + UP * .10, .22, .22, .24, 0), (hp - UP * .04, .275, .28, .29, .01), (hp.lerp(kn, .55), .270, .275, .27, .02), (kn + UP * .03, .215, .235, .21, .02), (kn - UP * .06, .16, .17, .16, 0))], smooth=46), HIDE, 1.3), 1.2)
    nb = D.near([F.new[-1]])
    for a, z, L, w in ((1.25, .92, .30, .15), (2.05, .90, .30, .15)): p, n = nb(m2(s, (.36 + S(a) * .5, .02 - C(a) * .5, z))); scale_(p, n, L, w, DARK, (0, -.1, -1), 1., .04)
    U.use('base', 'shin' + sd); keep(T(loft([kr(c, rx, yf, yb, kl, 12, fy) for c, rx, yf, yb, kl in ((kn + UP * .06, .18, .20, .18, 0), (kn - UP * .02, .215, .235, .215, .015), (kn.lerp(an, .5), .205, .21, .225, .015), (an + UP * .04, .215, .225, .22, .01), (an - UP * .10, .17, .17, .17, 0))], smooth=44), HIDE, 1.3), 1.2)
    keep(leaf([kn + f * .20 + UP * .165, kn + f * .295 + UP * .03, kn + f * .255 - UP * .17], [.10, .165, .045], .40, f + UP * .1, 0, ROCK, 1.1), 1.4)          # a knee of stone
    U.use('base', 'foot' + sd); b = V((an.x, an.y, 0))
    keep(T(loft([[b + X * (x * w) + f * y + UP * z for x, y in ((-1, -a), (-1.02, e * .5), (-.5, e * .92), (0, e), (.5, e * .92), (1.02, e * .5), (1, -a), (0, -a * 1.35))] for z, w, a, e in ((0, .235, .20, .32), (.07, .245, .205, .33), (.17, .20, .19, .23), (.25, .15, .15, .15))], smooth=36), DARK, 1.3), 1.4)
    for x in (-1, 0, 1):
        p = b + X * x * .155 + f * (.285 - .055 * abs(x)); d = (f + X * x * .30).normalized(); keep(D.sweep([p - d * .10 + UP * .085, p + d * .02 + UP * .098, p + d * .10 + UP * .065], [.078, .076, .056], DARK, (0, 0, 1), .15, 6, .9, 40), 1.2)
        keep(leaf([p + d * .06 + UP * .085, p + d * .13 + UP * .080, p + d * .205 + UP * .008], [.050, .046, .010], .85, d.cross(UP).cross(d), 0, 'bone', .8, 0), 1.3)
U.use('base', 'hips')
D.tail(U, [V(p) for p in ((0, .26, .96), (0, .62, .72), (0, .92, .38), (.06, 1.22, .20), (.18, 1.44, .13), (.34, 1.56, .10))], .30, ('tail', 'tail2', 'tail3'), HIDE, DARK, 0)
nt = D.near([F.new[-1]])
for b_, y, x, L, w in (('tail', .72, 0, .34, .17), ('tail2', .98, .02, .32, .15), ('tail2', 1.20, .06, .28, .12)): F.bone = b_; p, n = nt((x, y, 1.2)); keep(scale_(p, n, L, w, ROCK, (.1, 1, -.6), 1., .05), 1.3)
F.bone = 'tail3'; keep(kits.slab(V((.27, 1.52, .11)), (.75, .55, .05), .24, .11, .085, (.4, -.5, .8), 9, ROCK, 1.1), 1.4)

# ------------------------------------------------------------------ belt and loin cloth
U.use('base', 'hips'); bl = lambda z, k: kr((0, .02, z), .585 * k, .525 * k, .50 * k, 0, 18, 0, 2.3)
U.soft(T(loft([bl(.885, .94), bl(.90, 1.03), bl(1.015, 1.075), bl(1.03, .99)], smooth=30), 'leather', 1.1), lambda c: {'hips': 1.}); coin((0, -.560, .955), (0, -1, .1), .135, ink=1.)
U.use('base', 'tab'); lo = keep(A_.flag(('tab', 'tab2'), [(0, -.500, .93), (0, -.560, .70), (0, -.585, .45), (0, -.60, .20)], lambda t: .265 + .07 * t, 8, 6, .035, 'team', .16, 1.5, U, -1), 1.6)

# ------------------------------------------------------------------ arms: long, thick, plated at shoulder and elbow
for s, sd in SDS:
    sh, el, hn = m2(s, SH), m2(s, ELB), V(HR if s < 0 else HL)
    U.use('base', 'arm' + sd); T(ball(.21, sh, 1, 10, 6), 'ink', .5); keep(D.sweep([sh + V((-s * .08, .02, .12)), sh + V((s * .03, 0, .02)), sh.lerp(el, .42), sh.lerp(el, .82), el - UP * .03], [.17, .245, .235, .190, .13], HIDE, (s * .8, -.6, .1), .14, 11, 1.4, 50), 1.2)
    U.use('base', 'fore' + sd); d = (hn - el).normalized(); keep(D.sweep([el - d * .06, el + d * .06, el.lerp(hn, .36), el.lerp(hn, .76), hn - d * .02], [.12, .195, .215, .165, .125], HIDE, (s * .8, -.4, .1), .16, 11, 1.4, 50), 1.2)
    o = V((s * .75, .65, .05)); keep(leaf([el + o * .10 - d * .06, el + o * .22 + UP * .02, el + o * .30 + UP * .16], [.115, .100, 0], .8, (s * .6, -.6, .5), 0, ROCK, 1., 0), 1.4)          # an elbow of stone
    if s < 0: keep(limb(el.lerp(hn, .40), el.lerp(hn, .90), [(0, .19), (.10, .240), (.5, .222), (.90, .190), (1, .15)], 'metal', 11, 1.2, .18, (s * .85, -.35, 0), 50), 1.4)          # one broad cuff
    else: limb(el.lerp(hn, .66), el.lerp(hn, .92), [(0, .15), (.15, .192), (.85, .178), (1, .14)], 'metal', 11, 1., .18, (s * .85, -.35, 0), 40)
    # the shoulder: two scales of his shell that grew forward
    U.use('base', 'pad' + sd); c = V(SH) if s > 0 else m2(-1, SH)
    for pal, r, a0, a1, dep, dz in ((ROCK, .335, .45, 1.95, .30, -.04), ('field', .355, -.15, 1.30, .33, .03)):
        def pf(u, v, r=r, a0=a0, a1=a1, dep=dep, dz=dz):
            b = u * 2 - 1; pt = 1 - .32 * abs(b) ** 1.4; a = mix(a0, a1, v * pt); return c + V((s * (r * S(a) - .02), -.02 + b * dep * (.82 + .26 * S(v * pi * .7)) * (1 - .5 * sm(.6, 1, v) * abs(b)), dz + r * .95 * C(a) - .14 * abs(b) ** 1.7 + .03 * (1 - abs(b))))
        keep(sheet(pf, 6, 4, .026, pal, 'ink', 1.3, 28, ref=c - V((s * .1, 0, .3))), 1.6)
        if pal == 'field': E = [pf(u / 6, 1.) for u in range(7)]; keep(rail([p + (p - c).normalized() * .012 for p in E], [p - c for p in E], .024, .026, 'metal', .8), 1.4)

# ------------------------------------------------------------------ hands
U.use('base', 'hand_R'); GM = grip_frame(HR, UP, m2(-1, ELB)); T(ball(.115, HR, 1, 8, 5), 'ink', .4); D.grip(GM, -1, 2.55, DARK, 'bone', .030)
U.use('base', 'hand_L'); GL = grip_frame(HL, UP, m2(1, ELB)); T(ball(.115, HL, 1, 8, 5), 'ink', .4); D.grip(GL, 1, 2.55, DARK, 'bone', .030)

# ------------------------------------------------------------------ the mace: a merchant's gold weight on a haft (local z up the haft, the fist at 0)
U.use('base', 'mace'); W = lambda o: on(Matrix.Translation(HR), o)
W(T(tube([(0, 0, -.42), (0, 0, .2), (0, 0, .78)], [.058, .066, .060], 8, 4), 'leather', .9)); W(T(loft([ring((0, 0, z), r, r, 8) for z, r in ((-.52, .05), (-.49, .10), (-.42, .10), (-.39, .06))], smooth=20), 'metal', .9))
for z in (.20, .62): W(T(loft([ring((0, 0, z + e), r, r, 8) for e, r in ((-.03, .07), (-.02, .088), (.02, .088), (.03, .07))], smooth=20), 'metal', .7))
WT = [(.70, .10), (.72, .27), (.77, .325), (1.11, .300), (1.17, .245), (1.18, .11), (1.225, .095), (1.26, .130), (1.31, .140), (1.36, .09)]
wt = W(keep(T(loft([ring((0, 0, z), r, r, 8, 2, XX, YY, pi / 8) for z, r in WT], smooth=18), 'metal', 1.6), 2))
for i in range(4):          # its worth, struck into every other side
    a = pi / 2 * i; n = V((S(a), -C(a), 0)); M = frame(n * .292 + UP * .94, UP, n); q = plate([(-.085, 0), (0, .085), (.085, 0), (0, -.085)], .03, smooth=0); W(on(M, T(q, 'ink', 0)))

# ------------------------------------------------------------------ the coin: local x across, z up, faces -y; its joint is its middle
U.use('base', 'shield'); CR = .90; HQ = .215; SM = Matrix.Translation(H['shield']); G = lambda o: on(SM, o); NS = 28
def rr(r, y, sq=0.):          # a ring of the coin at radius r; sq: how square
    out = []
    for i in range(NS): a = 2 * pi * i / NS + pi / 4; c_, s_ = C(a), S(a); k = 1 / max(abs(c_), abs(s_)); out.append(V((c_ * r * mix(1, k, sq), y, s_ * r * mix(1, k, sq))))
    return out
dish = lambda r: -.10 * (1 - (r / CR) ** 2)          # it bulges a little
face = keep(G(T(loft([rr(CR * .86, dish(CR * .86)), rr(.62, dish(.62)), rr(.40, dish(.40), .35), rr(HQ + .02, dish(HQ), 1.), rr(HQ + .02, dish(HQ) + .07, 1.), rr(.40, dish(.40) + .05, .35), rr(.62, dish(.62) + .05), rr(CR * .86, dish(CR * .86) + .05)], closed=True, smooth=40), 'field', 1.2)), 1.6)
keep(G(T(loft([rr(CR * .82, -.045), rr(CR * .86, -.085), rr(CR * .97, -.075), rr(CR, -.030), rr(CR, .060), rr(CR * .97, .095), rr(CR * .84, .085), rr(CR * .82, .04)], closed=True, smooth=26), 'metal', 1.7)), 2)
keep(G(T(loft([rr(HQ + .115, dish(HQ) - .015, 1.), rr(HQ + .095, dish(HQ) - .055, 1.), rr(HQ + .015, dish(HQ) - .055, 1.), rr(HQ, dish(HQ) - .02, 1.), rr(HQ, dish(HQ) + .09, 1.), rr(HQ + .10, dish(HQ) + .09, 1.)], closed=True, smooth=26), 'metal', 1.2)), 1.8)
for r0, sq in ((CR * .815, 0.), (HQ + .135, 1.)): keep(G(T(loft([rr(r0 - .022, dish(r0) - .004, sq), rr(r0, dish(r0) - .016, sq), rr(r0 + .022, dish(r0) - .004, sq)], (False, False), 0), 'ink', 0)), 1.5)          # ink between gold and paint: in co-op the paint may be yellow
for i in (0, 1, 2, 3):          # from every corner of the hole a claw toward the rim
    a = pi / 4 + pi / 2 * i; d = V((C(a), 0, S(a))); G(keep(leaf([d * .42 + V((0, dish(.42) - .02, 0)), d * .53 + V((0, dish(.53) - .03, 0)), d * .74 + V((0, dish(.74) - .02, 0))], [.075, .060, 0], .35, (0, -1, 0), 0, 'metal', .8), 1.4))
G(T(tube([(0, .21, -.27), (0, .21, .27)], [.055, .055], 8, 2), 'leather', .8))          # the grip: a bar behind the hole
for z in (-.27, .27): G(T(tube([(0, .23, z), (0, .02, z * 1.12)], [.055, .060], 7, 2), 'metal', .7))

# ------------------------------------------------------------------ his own element, Earth: stone grows on what does not move
if 1:
    slab = kits.slab
    U.use('E_Earth_0', 'dome')
    for i, (a, t, L, w) in enumerate(((2.55, .78, .34, .13), (-2.55, .78, .30, .13), (3.14, .60, .42, .15), (1.50, .95, .30, .13), (-1.55, .92, .34, .14))): keep(slab(dm(a, t, .02), dn(a, t) + UP * .35, L, w, w * .8, dn(a, t).cross(UP) if i % 2 else (0, -1, .2), 200 + i, top=.55), 1.6)
    U.use('E_Earth_0', 'shield')
    for i, (a, L, w) in enumerate(((.62, .20, .12), (.95, .27, .14), (2.55, .22, .13))): d = V((C(a), 0, S(a))); keep(G(slab(d * (CR - .06), d, L, w, .09, (0, -1, 0), 210 + i, top=.6)), 1.5)

# ------------------------------------------------------------------ worn
U.use('W_0', 'shield')
for x, z, r in ((-.42, .40, .4), (.50, -.22, -.3)):
    p = V((x, dish(math.hypot(x, z)) - .01, z)); d = V((r * .35, -1, .30)).normalized(); G(T(tube([p + d * -.02, p + d * .36], [.013, .013], 5, 2), 'wood', .6))
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); G(leaf([p + d * .24, p + d * .29, p + d * .40], [.004, .038, .030], .12, n, 0, 'fur', .5))
G(leaf([(-.80, -.09, -.20), (-.66, -.07, -.26), (-.60, -.09, -.38), (-.44, -.10, -.42)], [.030, .020, .016, 0], .4, (0, -1, 0), 0, 'ink', 0))
U.use('W_0', 'dome'); leaf([dm(-1.6, .55, .20), dm(-1.75, .75, .21), dm(-1.62, .90, .22), dm(-1.75, 1.08, .20)], [.022, .016, .013, 0], .4, dn(-1.65, .8), 0, 'ink', 0)

U.kit(crest={'at': HP(0, .10, .10), 'k': 1.45}, shoulders=[{'at': m2(s, (1.05, -.05, 2.02)), 's': s, 'k': 1.45, 'bone': 'pad' + sd, 'first': s < 0} for s, sd in SDS],
      weapon={'M': Matrix.Translation(HR) @ Matrix.Translation((0, 0, .72)) @ Matrix.Diagonal((3.6, 5.0, .42, 1)), 'bone': 'mace', 'blade': False}, sign=[{'at': (0, 1.35, 1.06), 'k': 1.35, 'rot': (0, 0, pi), 'bone': 'cape2', 'on': [dr]}, {'M': SM @ Matrix.Translation((0, 0, .555)) @ Matrix.Diagonal((.66, 1, .66, 1)), 'bone': 'shield', 'on': [face]}],
      rim={'bone': 'shield', 'points': [(SM @ V((C(a) * CR, 0, S(a) * CR)), V((C(a), 0, S(a))), 1.6) for a in (.3, 1.25, 1.9, 2.85)]}, back={'at': dm(0, .35, .0), 'k': 1.25, 'bone': 'dome'}, feet={'k': 1.7})
U.finish(actions=[(n, None, n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'die')])
