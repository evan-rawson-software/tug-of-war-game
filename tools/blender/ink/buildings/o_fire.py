"""Doomflinger Pit, Ink Legend: a war catapult so big that the fort is its frame. Two tusks taller than houses hold the axle; the arm stands thrown back against the sky with a
goblin in its bowl, a lit bomb over his head. A horned skull as wide as the pit is the gate; gilded tents for the crews on both sides, the loading stage with its bombs under
the bowl, and pitch burning in a cauldron."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_orcs import *
U = begin('o_fire', skin=('#a9b545', '#66762c', '#2c3319'), skinD=('#7f8c35', '#4c5a24', '#20260f')); U.door = V((-1.08, -1.04, 0)); U.guard = .78; U.door_r = .22
# drawn in a frame of its own, the front edge at y = -1.5; home() moves it all onto the tiles, whose front edge is at -1
SH = V((0, .5, 0)); AT, TILES, PLINTH = U.at, U.tiles, {o.name for q in F.groups.values() for o in q}; U.at = lambda c, r: (AT(c, r)[0], AT(c, r)[1] - SH.y); U.tiles = [(x, y - SH.y) for x, y in TILES]
def home():
    for q in F.groups.values():
        for o in q:
            if o.name not in PLINTH: move(o, SH)
    U.at, U.tiles = AT, TILES; U.door += SH
AY = -.40; PV = V((0, AY, 1.10)); BT = V((.0, .27, 1.96)); D = (BT - PV).normalized(); BUTT = PV - D * .62       # AY: where the axle and its tusks stand
# ------------------------------------------------------------------ the pit: burnt ground, cracks of light, slabs thrown up round it
raw([V((.52 * (1 + .12 * (i % 2)) * C(2 * pi * i / 14), -.62 + .60 * (1 + .1 * (i % 3)) * S(2 * pi * i / 14), .010)) for i in range(14)], [tuple(range(14))], 'ink', 0., 0., UP)
for i in range(7): a = 2 * pi * i / 7 + .3; P = [(k * .46 * C(a + .25 * (j % 2)), -.62 + k * .54 * S(a + .25 * (j % 2))) for j, k in enumerate((.12, .45, .7, 1.05))]; rib([(V((x, y, .016)), UP) for x, y in P], .020, 'glow', .3)
# ------------------------------------------------------------------ the frame: two great beams, the tusks, the axle with its twist of rope
for s in (-1, 1):
    log((s * .40, -1.02, .30), (s * .40, .45, .30), .105, .10); log((s * .40, .34, .34), (s * .44, AY + .04, 1.02), .066, .058)
    for y in (-.80, .20): hoop((s * .40, y, .30), (.118, 0, 0), (0, 0, .118), .034, .016, 6, 'metal', .6)
    tusk((s * .50, AY, .10), [(s * .07, .0, .42), (s * .09, .0, .92), (s * .0, -.02, 1.42), (-s * .16, -.10, 1.86)], .165, 'bone', 8, 1.5, 13, None, (0, 1, 0))
    for z, r in ((.34, .165), (.92, .160), (1.34, .125)): x = s * (.50 + (.07 if z < .5 else .085 if z < 1.2 else .035)); hoop((x, AY, z), (r, 0, 0), (0, r, 0), .040, .022, 9, 'metal', .8)
    for i in range(2): a = -.6 + 1.2 * i; detail(thorn((s * (.585 + .150 * C(a)), AY + .16 * S(a), .92), (s * C(a), S(a), .25), .15, .030, 'metal', .6))
log((-.80, AY, 1.10), (.80, AY, 1.10), .085)
for s in (-1, 1): thorn((s * .78, AY, 1.10), (s, 0, .1), .22, .075, 'metal', .9, 5, 'iron'); n0 = len(F.new); lash((s * .16, AY, 1.10), (s * .40, AY, 1.10), .115, 3, 'hide', .7, .036); [keep(o, .6) for o in F.new[n0:]]
# the arm, bound with iron, thrown back; its bowl a ring of tusks
keep(T(loft([ring(PV + D * t, r, None, 7, 2, XX, D.cross(XX)) for t, r in ((-.62, .10), (-.2, .125), (.15, .120), (.7, .088), (1.20, .066))], (True, True), 0), 'wood', 1.3), 2)
for t, r, pal in ((-.44, .122, 'iron'), (.34, .118, 'metal'), (.66, .098, 'iron'), (.96, .084, 'metal')): hoop(PV + D * t, XX * r, D.cross(XX) * r, .034, .016, 7, pal, .7)
for t in (.50, .82):
    for s in (-1, 1): keep(claw(PV + D * t + XX * s * .08, XX * s + D * .6, .20, .036, (0, -1, .5), D, 'bone', .25, .7), 2)
BW = BT + V((0, -.02, .05)); keep(T(loft([ring(BW + UP * z, r, None, 8) for z, r in ((-.14, .06), (-.10, .16), (.04, .27), (.12, .30), (.12, .245), (.02, .19))], (True, True), 20), 'field', 1.3, back=('ink', lambda p: p.normal.z > .8)), 2); hoop(BW + UP * .11, (.295, 0, 0), (0, .295, 0), .030, .020, 8, 'metal', .8)
for i in range(6): a = 2 * pi * i / 6 + .5; d = V((C(a), S(a), 0)); keep(leaf([BW + d * .27 + UP * .02, BW + d * .37 + UP * .13, BW + d * .36 + UP * .30], [.034, .034, 0], .8, d, 0, 'bone', .7), 2)
# the goblin: up to his chest in the bowl, both arms over his head, the bomb in his hands
GH = place(BW + V((0, -.05, .34)), 1.30, (-.10, 0, .12)); n0 = len(F.new)
T(loft([kr(BW + V((0, 0, z)), rx, yf, yb, 0, 10) for z, rx, yf, yb in ((.0, .15, .13, .13), (.12, .15, .13, .13), (.22, .12, .10, .10), (.27, .06, .06, .06))], smooth=40), 'field', 1.); 
b0 = F.bone; goblin_head(GH, None); F.bone = b0
BM = BW + V((.0, -.02, .74))
for s in (-1, 1): a, m, h = BW + V((s * .13, -.01, .20)), BW + V((s * .29, -.03, .36)), BM + V((s * .125, -.02, -.04)); keep(T(tube([a, m, h], [.045, .040, .034], 6, 6, smooth=40), 'skin', .9), 2); T(ball(.048, h, (1, 1, 1), 6, 4), 'skin', .7)
keep(T(ball(.135, BM, (1, 1, 1), 9, 7), 'ink', 1.2), 2); T(loft([ring(BM + V((.03, 0, z)), r, None, 6) for z, r in ((.11, .045), (.165, .042))], (True, True), 0), 'metal', .6); T(tube([BM + V((.03, 0, .15)), BM + V((.05, 0, .22)), BM + V((.11, .0, .26))], [.012, .012, .010], 4, 4), 'hide', .5); SPK = BM + V((.12, 0, .27))
leaf([SPK - V((.03, 0, .03)), SPK + V((.0, 0, .03)), SPK + V((.05, .0, .15))], [.01, .045, 0], .5, (0, -1, .2), 0, 'glow', .6)
# the counterweight: an iron cage of stone slung under the butt
CW = BUTT + V((0, -.02, -.24)); keep(rock([(-.17, .15, CW.x, CW.y), (-.05, .22, CW.x, CW.y), (.10, .21, CW.x, CW.y), (.20, .11, CW.x, CW.y)], 8, 4, 'stone', 1.1, (True, True), .10), 2)
move(F.new[-1], (0, 0, CW.z))
for i in range(3): a = pi * i / 3; X = V((C(a), S(a), 0)); hoop(CW + UP * .01, X * .235, UP * .235, .020, .014, 10, 'iron', .6)
hoop(CW, (.24, 0, 0), (0, .24, 0), .034, .018, 10, 'metal', .7)
# ------------------------------------------------------------------ the gate: a skull as wide as the pit
for s in (-1, 1): stake((s * .56, -1.22, 0), (s * .52, -1.16, 1.02), .085, 'wood', 'hide', 1.1); binding((s * .53, -1.18, .72), UP, .092, 2, 'hide', .022); keep(tusk((s * .43, -1.38, .0), [(s * .05, -.03, .18), (s * .02, -.02, .42), (-s * .12, .0, .60)], .060, 'bone', 6, 1., band=(.25, 'metal')), 2)
log((-.72, -1.18, .74), (.72, -1.18, .74), .062)
SK = beast_skull(place((0, -1.20, .80), 1., (.52, 0, 0)), .56, .33, [(.10, .06, .02), (.34, .14, .02), (.50, .22, .16), (.52, .26, .40), (.44, .26, .60)], .072, 1.08)
for s in (-1, 1): claw(SK @ V((s * .15, -.30, -.09)), SK.to_3x3() @ V((s * .4, -.2, -1)), .20, .034, (0, -1, 0), SK.to_3x3() @ V((0, -1, 0)), 'bone', .4, .8)
keep(leaf([SK @ V((0, -.34, .115)), SK @ V((0, -.16, .165)), SK @ V((0, .06, .150)), SK @ V((0, .16, .30))], [.012, .050, .060, 0], .6, SK.to_3x3() @ UP, 0, 'metal', .8), 2)
for s in (-1, 1): brush([(SK @ V((s * (.10 + .075 * t), mix(-.16, .04, t), .150 - .015 * t)), SK.to_3x3() @ V((s * .3, 0, 1))) for t in [j / 6 for j in range(7)]], .020, 'field')
# ------------------------------------------------------------------ wheels under the front of the frame
def wheel(c, r, s):
    c = V(c); Y, Z = V((0, 1, 0)), UP
    keep(T(loft([[c + (Y * C(a) + Z * S(a)) * q + XX * x for x, q in ((-.05, r * .80), (.05, r * .80), (.062, r * .92), (.045, r), (-.045, r), (-.062, r * .92))] for a in [2 * pi * i / 12 for i in range(12)]], closed=True, smooth=20), 'iron', 1.1), 2)
    for i in range(3): a = pi * i / 3 + .3; d = Y * C(a) + Z * S(a); T(tube([c - d * r * .85, c + d * r * .85], [.036, .036], 4, 2, smooth=0), 'wood', .7); detail(F.new[-1])
    thorn(c + XX * s * .04, XX * s, .17, .075, 'metal', .8, 6, 'iron')
for s in (-1, 1): wheel((s * .64, -.86, .31), .31, s)
# ------------------------------------------------------------------ the crews' tents, gilded along the ridge
def tent(x0, x1, y, seed, H):
    B = Hide([(x0, y), ((x0 + x1) / 2, y), (x1, y)], [.45, .45], list(H), 2, .80, .08); B.body('hide', 1.1, nu=6); B.skin(0, 1, -.90, .90, .14, 'leather', nu=6, seed=seed + 5, o=-.012, ink=.7); B.skin(0, 1, -.80, .80, .20, nu=6, seed=seed, over=(.06, .06)); B.end(0, off=.03); B.end(1, off=.03)
    for u in (.0, .5, 1.): 
        p = B.pt(u, 0) + B.d(u) * (.07 * (2 * u - 1)); d = B.d(u); s_ = V((d.y, -d.x, 0))
        for sg in (-1, 1): a = B.pt(u, sg * .97, .02) + d * (.07 * (2 * u - 1)); a.z = 0; keep(stake(a, p + UP * .26 - s_ * sg * .16, .036, 'wood', 'hide', .9), 1.5)
        binding(p + UP * .06, d, .052, 1, 'metal', .030)
    P = [B.pt(u, 0, .03) for u in (.02, .25, .5, .75, .98)]; leaf(P, [.022] * 5, .9, UP, 0, 'metal', .7)
    for i in range(3): p = B.pt(.20 + .30 * i, 0, .03); keep(leaf([p - UP * .02, p + V((.03, 0, .10)), p + V((.09, 0, .22 - .04 * (i % 2)))], [.034, .030, 0], .4, (0, -1, 0), 0, 'metal', .6), 2)
    for u, e in ((0, -1), (1, 1)):
        for sg in (-1, 1): c = B.c(u); raw([V((c.x + e * .045, y + sg * a, .40 + b)) for a, b in ((.025, 0), (.105, .055), (.065, -.014))], [(0, 1, 2)], 'glow', 0., [.3, 1, .3], V((e, 0, 0)))
    return B
TL = tent(-1.40, -.72, -.01, 3, (1.16, .98)); TR = tent(.72, 1.40, -.01, 7, (.98, 1.16))
TR.slash(.46, .26, .62, .10, .034); TR.slash(.46, -.66, -.26, .10, .034); TL.slash(.46, -.66, -.26, .10, .034); TR.seam(.82, .3, .88, .62); TL.seam(.14, .22, .20, .5); TL.strokes([(.85, .25, .5), (.08, .45, .7), (.5, .1, .2)]); TR.strokes([(.08, .35, .6), (.70, .5, .7)])
TL.snow(.05, .95, 4, .08, .22, 1, 3); TR.snow(.05, .95, 4, .08, .22, 1, 4); TL.snow(.05, .95, 4, .08, .22, -1, 5); TR.snow(.05, .95, 4, .08, .22, -1, 6)
# ------------------------------------------------------------------ the cauldron of pitch on the front right tile
FB = V((1.00, -1.00, .46)); keep(T(loft([ring(FB + UP * z, r, None, 9) for z, r in ((-.24, .12), (-.17, .24), (-.02, .315), (.08, .29), (.12, .325), (.15, .325), (.15, .26), (.06, .24))], (True, True), 22), 'iron', 1.3, back=('ink', lambda p: p.normal.z > .8 and p.center.z < FB.z + .12)), 2); hoop(FB + UP * .13, (.322, 0, 0), (0, .322, 0), .026, .018, 9, 'metal', .8)
for i in range(3): a = 2 * pi * i / 3 - pi / 2 + .5; d = V((C(a), S(a), 0)); tusk(FB + d * .37 - UP * .46, [d * .09 + UP * .22, d * .04 + UP * .48, d * -.09 + UP * .74], .064, 'bone', 6, 1., band=(.42, 'metal'))
for i in range(3): a = 2 * pi * i / 3 + .55; d = V((C(a), S(a), 0)); keep(leaf([V((1.0, -1.0, .0)) + d * .05, V((1.0, -1.0, .10)) + d * .10, V((1.0, -1.0, .22)) + d * .12], [.05, .05, 0], .6, d, 0, 'glow', .6), 2); log(V((1, -1, .03)) - d * .20, V((1, -1, .05)) + d * .20, .030)
stakes((1.44, -.62), (1.44, -1.20), 5, .42, (.03, 0), 3, .055); stakes((1.18, -1.44), (.62, -1.44), 5, .36, (0, -.02), 4, .055); stakes((-1.45, -.52), (-1.45, -1.40), 7, .44, (-.02, 0), 5, .058); 
# ------------------------------------------------------------------ under the bowl: the loading stage across the beams, bombs in a heap, a ladder; the clan's banners at the corners
for s in (-1, 1): stake((s * .43, .44, 0), (s * .39, .45, .92), .052, 'wood', 'hide', .9)
ZS = .50; keep(T(loft([[V((x, y, z)) for x, y in ((-.44, -.10), (.0, -.14), (.44, -.10), (.47, .18), (.43, .47), (.0, .49), (-.43, .47), (-.47, .16))] for z in (ZS - .06, ZS)], (True, True), 0), 'wood', 1.1, back=('hide', lambda p: p.normal.z > .8)), 2)
for x in (-.24, .0, .22): detail(rib([(V((x, y, ZS + .007)), UP) for y in (-.08, .18, .45)], .010, 'ink', ends=(.6, .6)))
def sk(a, b, seed, out):
    a, b, out = V(a), V(b), V(out)
    o = keep(sheet(lambda u, v: a.lerp(b, u) + out * (.015 + .03 * v) - UP * .34 * v * (1 - (.38 * (int(round(u * 5)) % 2) if v > .9 else 0)), 5, 2, .018, 'field', 'ink', 1.2, 20, ref=(a + b) / 2 - out), 9); o['freev'] = [0.] * len(o.data.vertices)
sk((-.43, .455, ZS), (.43, .455, ZS), 3, (0, 1, 0)); ladder((.20, .485, 0), (.20, .485, ZS + .10), .16, 4, (1, 0, 0))
for x, y, z, r in ((-.27, .06, ZS, .10), (-.30, .29, ZS, .10), (-.13, .18, ZS, .10), (-.23, .18, ZS + .14, .095)):
    if r: c = V((x, y, z + r * .95)); n0 = len(F.new); T(ball(r, c, (1, 1, 1), 7, 4), 'ink', .9); T(loft([ring(c + UP * (r * .85 + q), k, None, 5) for q, k in ((0, .032), (.035, .030))], (True, True), 0), 'metal', .4); leaf([c + UP * r, c + V((.01, 0, r + .05)), c + V((.04, 0, r + .11))], [.008, .018, 0], .5, (0, -1, 0), 0, 'glow', .3); detail(F.new[n0 + 1:])
for s in (-1, 1): warbanner((s * 1.42, .44, 0), 1.92, .46, .74, .032, 5 + s, .20, .20, 0., (.0, .02), -.12 * s)
for s, L in ((1, .62), (-1, .56)): p = V((s * .342, AY - .098, 1.92)); T(tube([p - UP * .16 + XX * s * .03, p + UP * .16], [.018, .012], 5, 2, smooth=0), 'metal', .6); pennant(p + UP * .06, L, .10, WIND, .08, .05, 8)
for x, y, rx, ry, h, a, sd in ((-.62, -1.42, .14, .06, .10, 0, 1), (.64, -1.36, .10, .08, .09, 0, 2), (-1.0, .45, .30, .04, .08, 0, 3), (1.0, .45, .30, .04, .08, 0, 4), (-.12, .44, .24, .04, .08, 0, 5)): mound(x, y, rx, ry, h, a, 8, sd)
for x, y, L, w, dx, dy in ((-.50, -.96, .24, .18, -1, -.6), (.48, -1.0, .22, .16, 1, -.6), (.26, -.10, .16, .14, 1, 1)): slab((x, y, -.03), (dx * .5, dy * .3, 1), L, w, .09, (dx, dy, 0), int(x * 90) + 70, 'stone', .9, .6)
for x, y, rx, ry, h, sd in ((-.80, -1.42, .09, .05, .04, 1), (1.30, -1.40, .05, .04, .02, 2), (-1.36, -.48, .07, .06, .05, 3), (.66, -.40, .06, .12, .05, 4), (-.62, .44, .10, .05, .05, 5), (1.36, .52 - .06, .08, .05, .05, 6)): drift(x, y, rx, ry, h, 0, 8, sd)
bones(-.30, -1.42, 1., .3); pebbles(((.2, -1.44, .03), (.10, -1.40, .02), (-.66, -.34, .03)))
# ------------------------------------------------------------------ worn
U.use('worn'); TL.patch(.60, .74, .25, .55, 'ink'); TR.patch(.2, .36, .4, .7, 'hide'); TR.patch(.6, .72, .5, .75, 'ink')
for p, n in ((TL.on(.3, .5), TL.nrm(.3, .5)), (TR.on(.7, .45), TR.nrm(.7, .45)), (PV + D * .6 + V((0, -.08, 0)), V((0, -1, .4)))): arrow(p, n, (.1, -.1, .3))
P = [SK @ V(q) for q in ((-.05, -.02, .168), (-.10, -.12, .172), (-.05, -.20, .155), (-.09, -.30, .125))]; rib([(p, SK.to_3x3() @ UP) for p in P], .020, 'ink', ends=(.1, .1))
U.use('base')
# ------------------------------------------------------------------ the seven kits
SP, SN = TL.on(.5, .46, .02), TL.nrm(.5, .46)
U.kit(beacons={'at': FB + UP * .13, 'k': 1.25}, embers=[], spires={'at': PV + D * .34, 'r': .13, 'k': .92}, crowns=[{'at': (.10, .20, ZS + .03), 'r': .30, 'k': .72}],
      ridges=[{'pts': [TL.pt(u, 0) for u in (.2, .5, .8)], 'k': .72}, {'pts': [TR.pt(u, 0) for u in (.2, .5, .8)], 'k': .72}], horns=[{'at': (s * .58, -1.30, .50), 's': s, 'k': 1.1} for s in (-1, 1)], sign={'M': frame(SP, UP - SN * SN.z, SN) @ Matrix.Diagonal((.92, .7, .92, 1))},
      arcs=[(BM, TL.pt(.5, 0) + UP * .5), (BM, TR.pt(.5, 0) + UP * .5), (TR.pt(.5, 0) + UP * .5, FB + UP * .7)], no_feet=[(0, -1.4), (-1.08, -1.4)])
home(); count(U); settle(U); U.finish(light=1500)
