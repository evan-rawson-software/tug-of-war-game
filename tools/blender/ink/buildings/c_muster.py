"""Mustering Field, Ink Legend: every clan pitched its own tent and beat the drum. A wolf's head is the biggest of them: a whole pelt over blue hides, its fangs the door, glaring over the muster fire;
beside it a long tent slung between tusks, a tall pointed one with its poles crossed like spears, and at the end of the row the great war drum under a storm totem."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_commanders import *
U = InkBuilding('c_muster', ground='dirt'); U.use('base'); U.door = V((-1.72, -.74, 0)); U.guard = .82
U.palette(own=('#c4b8a8', '#7f7268', '#33292c'), ownD=('#6a5f5c', '#443b3e', '#1f1a1f'), hide=('#c79a66', '#855a3b', '#36211e'))       # own, ownD: the wolf of the clansmen
# ------------------------------------------------------------------ the wolf tent
WC = V((-1.30, .44, 0)); W = tent([(0, .56, WC.x, WC.y), (.28, .43, WC.x, WC.y), (.62, .31, WC.x + .01, WC.y + .02), (.98, .19, WC.x + .02, WC.y + .06), (1.24, .07, WC.x + .03, WC.y + .10)], 7); tent_poles(W, 1.18, 5, .020, (.18, .32), 3)
tent_hem(W, .16, 'hide', 7, 1, faces=[i for i in range(14) if i not in (0, 13)])
HK = 1.62; HM = TR(WC + V((0, -.02, .80)), .20, 0, 0, k=HK)       # its head: y back to front, drawn as the clansman's hood
WS = [(.30, -.06, .13, .15, .10), (.150, .020, .175, .175, .10), (.030, .050, .178, .162, .10), (-.070, .075, .150, .126, .070), (-.135, .105, .098, .078, .050), (-.220, .102, .068, .056, .046), (-.300, .088, .054, .042, .040), (-.340, .078, .030, .022, .022)]
rs = []
for y, zc, w, h, lo in WS:
    r_ = []
    for i in range(14): a = 2 * pi * i / 14; c_, s_ = C(a), S(a); q = (abs(s_) ** 2.3 + abs(c_) ** 2.3) ** (-1 / 2.3); r_.append(V((s_ * q * w, y, zc + c_ * q * (h if c_ > 0 else lo) + (.012 if i == 0 else 0))))
    rs.append(r_)
with within(HM):
    keep(T(loft(rs, smooth=36), 'own', 1.5, back=('ink', lambda p: p.normal.z < -.70)), 2)
    leaf([(0, -.335, .105), (0, -.215, .162), (0, -.135, .186), (0, -.060, .206), (0, .040, .216), (0, .150, .198), (0, .30, .092)], [.014, .026, .034, .070, .094, .104, .060], .22, (0, -.1, 1), 0, 'ownD', .8, 40)
    T(ball(.030, (0, -.340, .088), (1.2, .8, .85), 6, 4), 'ink', .6)
    for s in (-1, 1):
        leaf([(s * .058, -.172, .128), (s * .092, -.118, .150), (s * .138, -.060, .182)], [.010, .026, 0], .5, (s * .7, -.6, .6), 0, 'ink', 0); leaf([(s * .070, -.168, .140), (s * .096, -.124, .156), (s * .122, -.086, .174)], [.003, .0125, 0], .5, (s * .75, -.7, .6), 0, 'glow', 0)
        leaf([(s * .040, -.200, .170), (s * .098, -.130, .190), (s * .165, -.030, .225)], [.012, .024, 0], .6, (s * .5, -.6, .8), 0, 'ownD', .5)      # its brow
        e = [V((s * .100, .040, .165)), V((s * .165, .040, .275)), V((s * .180, .085, .430))]; keep(leaf(e, [.068, .078, 0], .32, (s * .25, -1, .15), 0, 'ownD', 1.2, 20), 2); leaf([e[0] + V((0, -.028, .016)), e[1] + V((0, -.032, .0)), e[2] + V((0, -.016, -.07))], [.030, .042, 0], .22, (s * .25, -1, .15), 0, 'ink', .3)
        leaf([(s * .050, -.300, .070), (s * .055, -.322, .010), (s * .048, -.308, -.075)], [.020, .019, 0], .7, (s * .4, -1, 0), 0, 'bone', .8)
        for j, L in enumerate((.055, .050, .060)): leaf([(s * (.062 + .018 * j), -.235 + .06 * j, .062), (s * (.062 + .018 * j), -.240 + .06 * j, .062 - L)], [.016, 0], .7, (s, -.5, 0), 0, 'bone', .5)
        for j, (y, z_, L) in enumerate(((-.085, .050, .20), (-.005, .010, .27), (.085, -.030, .29), (.175, -.050, .27))): b = V((s * (.150 + .012 * j), y, z_)); leaf([b, b + V((s * .060, .010, -L * .40)), b + V((s * .040, .0, -L))], [.050, .066, 0], .34, (s, -.4, .2), 0, 'own' if j % 2 == 0 else 'ownD', 1., 50)
sW = Surf(F.groups['base'][:])
# the pelt down the back, the forelegs down both sides of the door, the tail
for i, (x, z0, L) in enumerate(((-.16, .86, .44), (.0, .92, .52), (.17, .86, .42))): q0, n0 = W.p(6 if x > 0 else 7, .5, z0), V((x, 1, .5)); b = V((WC.x + x, WC.y + .27, z0)); keep(leaf([b, b + V((x * .5, .10, -L * .45)), b + V((x * .9, .15, -L))], [.12, .13, 0], .30, (x, 1, .55), 6, 'ownD' if i == 1 else 'own', 1.2, 50), 1.6)
DR = V((WC.x, WC.y - .50, 0)); T(loft([[V((WC.x + x * k, y, z)) for x, y in ((-.21, DR.y + .02), (.21, DR.y + .02), (.21, DR.y + .30), (-.21, DR.y + .30))] for z, k in ((0, 1.), (.30, .90), (.62, .42))], (True, True), 0), 'ink', .8)
for s in (-1, 1):
    tusk((WC.x + s * .27, DR.y - .02, -.01), (s * .20, -.25, 1), .56, .052, (-s * .22, -.02, .02)); b = V((WC.x + s * .36, WC.y - .30, .70)); leaf([b, b + V((s * .06, -.12, -.24)), b + V((s * .08, -.18, -.52))], [.075, .070, .045], .45, (s * .8, -.6, .3), 6, 'own', 1., 50)
    for j in (-1, 0, 1): q = b + V((s * .08 + j * .035, -.185, -.50)); detail(leaf([q, q + V((j * .01, -.03, -.09))], [.018, 0], .8, (0, -1, .3), 0, 'bone', .4))
leaf([(WC.x - .10, DR.y - .005, .56), (WC.x - .15, DR.y - .05, .30), (WC.x - .20, DR.y - .07, .02)], [.05, .09, .10], .10, (.3, -1, .1), 5, 'hide', .9)         # the flap thrown open
# ------------------------------------------------------------------ the muster fire
FC = V((-1.33, -.44, 0))
for i in range(9): a = 2 * pi * i / 9 + .2; d = V((C(a), S(a), 0)); slab(FC + d * .215 - UP * .02, UP + d * .25, .11 + .03 * (i % 2), .075, .055, d, 200 + i, 'stone', 1., top=.6)
T(loft([ring(FC + UP * z, r, None, 9) for z, r in ((.0, .20), (.035, .19), (.036, .05))], (False, True), 0), 'ink', 0)
for i in range(5): a = 2 * pi * i / 5 + .4; d = V((C(a), S(a), 0)); beam(FC + d * .17 + UP * .03, FC - d * .02 + UP * .17, .030, 'wood', .8, 5, .022)
for a in (2.0, 5.1): d = V((C(a), S(a), 0)); tusk(FC + d * .30 - UP * .02, d * .35 + UP, .46, .040, d * -.22)
# axes and shields stacked ready, front right corner stays free
SP_ = V((-1.10, -.36, 0))
# ------------------------------------------------------------------ the long tent slung between tusks
LX = -.36; LT = hroof(LX, .16, .90, .05, .80, .40, ov=.05, prow=(.10, .04), rise=(.20, .10), nt=5, th=.03)
q = [(LX - .33, .05), (LX + .33, .05), (LX, .78)]; T(loft([[V((x, y, z)) for x, z in q] for y in (.22, .84)], (True, True), 0), 'hide', 1.); P = V((LX, .215, 0)); raw([P + V((x, 0, z)) for x, z in ((-.12, .01), (.13, .01), (.07, .30), (-.01, .48), (-.07, .28))], [(0, 1, 2, 3, 4)], 'ink', 0, 0., V((0, -1, 0)))
leaf([P + V((.0, -.02, .50)), P + V((.10, -.05, .28)), P + V((.17, -.07, .02))], [.03, .06, .08], .10, (-.3, -1, .1), 5, 'hide', .8)
for t in (.0, .5, 1.):       # the tusks that carry it: bowed out, crossed over the ridge
    y = mix(.10, .95, t)
    for s in (-1, 1): p = LT.P(s, .06 + .88 * t, 1.); horn([V((LX + s * .44, y, -.01)), V((LX + s * .42, y, .30)), V((LX + s * .20, y, .66)), V((LX - s * .08, y - .02, 1.00 + .10 * (1 - t))), V((LX - s * .20, y - .03, 1.16 + .14 * (1 - t)))], [.046, .046, .038, .024, 0], 'bone', 6, 2, .9) if t != .5 else None
for s in (-1, 1): drape(LT(s), [(i / 10, .70 + (.12 if i % 2 else -.02), 1.) for i in range(11)], 'hide', .012, 1); drape(LT(s), [(t, a, b) for t, a, b in ((.30, .28, .40), (.44, .20, .56), (.60, .26, .50))], 'hide', .012, 1); tiles(LT(s), [(.16, .3), (.40, .62), (.70, .42), (.86, .25)], dv=.2)
for s in (-1, 1): stitch([LT(s)(.44, v)[0] + LT(s)(.44, v)[1] * .02 for v in (.22, .38, .54)], LT(s)(.44, .4)[1], .035)
# ------------------------------------------------------------------ the tall tent, its poles like spears
TX = .55; TT = tent([(0, .43, TX, .50), (.30, .31, TX, .50), (.75, .19, TX - .02, .52), (1.15, .11, TX - .03, .54), (1.42, .055, TX - .04, .56)], 6, ph=-pi / 2 - pi / 6); tent_poles(TT, 1.38, 6, .019, (.22, .40), 8, 'wood', .7)
tent_hem(TT, .20, 'hide', 6, 2, up=.12); tent_hem_top = [drape(TT.surf(i), [(0, 1.40, 1.16 + (.10 if i % 2 else 0)), (1, 1.40, 1.16 + (0 if i % 2 else .10))], 'hide', .010, 1) for i in range(12)]
lathe_((TX - .035, .555, 1.33), [(.074, 0), (.092, .02), (.092, .07), (.070, .09)], 8, 'leather', .7)
Q = TT.p(1, 1., .0); n_ = V((0, -1, .35)).normalized(); f = lambda x, z, o=.014: (lambda h: h[0] + h[1] * o)(sTT(V((TX + x, 0, z)))); sTT = Surf(F.new[-40:] if False else [o for o in F.groups['base'] if max(abs(v.co.x - TX) for v in o.data.vertices) < .5 and max(v.co.z for v in o.data.vertices) > .3])
raw([f(x, z) for x, z in ((-.11, .01), (.12, .01), (.075, .30), (.005, .50), (-.07, .30))], [(0, 1, 2, 3, 4)], 'ink', 0, 0., V((0, -1, 0)))
keep(leaf([f(.005, .52, .03), f(.10, .30, .06), f(.18, .02, .07)], [.02, .055, .075], .10, (-.2, -1, .1), 5, 'hide', .8), 1.5)
for i in range(12): dec(TT.M(i, .5, .60), [(-.075, .0), (0, .10), (.075, .0), (.075, .035), (0, .135), (-.075, .035)] if i % 2 else [(-.075, .10), (0, .0), (.075, .10), (.075, .135), (0, .035), (-.075, .135)], 'mark', .016)
for i in (3, 4, 7, 8, 11): tw_tiles(TT, i, [(.5, 1.05, .72)])
for i in (2, 3, 8, 9): tw_tiles(W, i, [(.5, .72, .42)])
# ------------------------------------------------------------------ the great drum on its frame of tusks, the storm totem behind
DC = V((1.40, .30, .47)); DN = V((-.12, -1, .52)).normalized(); DM = frame(DC, DN, (0, 0, 1))      # local z out of its face
R_ = lambda z, r, n=12: [DM @ q for q in ring((0, 0, z), r, None, n)]
keep(T(loft([R_(-.46, .20), R_(-.30, .315), R_(-.12, .355), R_(.03, .345)], (True, True), 30), 'field', 1.4), 2); DF = T(loft([R_(.0, .352), R_(.02, .372), R_(.06, .372), R_(.085, .335), R_(.088, .325)], (False, True), 25), 'hide', 1.2)
for z in (-.30, -.10): T(loft([R_(z - .025, .30 if z < -.2 else .345), R_(z - .02, .335 if z < -.2 else .372), R_(z + .02, .338 if z < -.2 else .374), R_(z + .025, .30 if z < -.2 else .345)], (True, True), 25), 'metal', .8)
for i in range(12): a = 2 * pi * i / 12; o = V((C(a), S(a), 0)); detail(leaf([DM @ (o * .378 + V((0, 0, .03))), DM @ (o * .378 + V((0, 0, -.08)))], [.016, .010], .8, DM.to_3x3() @ o, 0, 'metal', .5))
for i in range(12): a = 2 * pi * (i + .5) / 12; o = V((C(a), S(a), 0)); o2 = V((C(a + .26), S(a + .26), 0)); rib([(DM @ (o * .362 + V((0, 0, -.12))), DM.to_3x3() @ o), (DM @ (o2 * .352 + V((0, 0, -.28))), DM.to_3x3() @ o)], .007, 'ink', 0, ends=(1, 1))
for s in (-1, 1):
    horn([V((1.40 + s * .40, .06, -.01)), V((1.40 + s * .455, .10, .28)), V((1.40 + s * .43, .16, .60)), V((1.40 + s * .26, .10, .92))], [.055, .055, .042, 0], 'bone', 6, 2, .9); beam((1.40 + s * .36, .62, 0), (1.40 + s * .36, .30, .48), .035, 'wood', .8, 5)
T(tube([(1.02, .10, .20), (1.78, .10, .20)], [.034, .034], 6, 2), 'wood', .8)
MA = DM @ V((.30, -.05, .15)); T(tube([DC + V((.22, -.24, -.46)), DC + V((.10, -.20, -.16))], [.018, .018], 5, 2), 'wood', .6); T(ball(.060, DC + V((.092, -.20, -.145)), (1, 1, 1), 7, 5), 'ownD', .8)       # the beater
PX, PY = 1.52, .76; TW_ = [(0, .085), (.55, .075), (1.10, .062)]; T(loft([ring((PX, PY, z), r, None, 7, phase=.3) for z, r in TW_] , (True, True), 0), 'wood', 1.1)
with within(TR((PX, PY, 1.06), -.10, 0, 0, k=1.25)):        # a carved beast's head with copper horns
    T(loft([kr((0, .02, z), rx, yf, .10, kl, 10) for z, rx, yf, kl in ((-.16, .080, .12, .02), (-.06, .115, .17, .03), (.02, .105, .10, .02), (.10, .120, .11, .02), (.19, .085, .07, .01), (.23, .04, .03, 0))], smooth=20), 'wood', 1.2); leaf([(-.10, -.10, -.075), (0, -.195, -.085), (.10, -.10, -.075)], [.010, .022, .010], .4, (0, -1, 0), 0, 'ink', 0)
    for s in (-1, 1):
        leaf([(s * .02, -.105, .055), (s * .095, -.085, .085)], [.012, .024], .3, (s * .3, -1, 0), 0, 'ink', 0); leaf([(s * .035, -.116, .060), (s * .088, -.098, .080)], [.003, .012], .3, (s * .3, -1, 0), 0, 'glow', 0); leaf([(s * .04, -.16, -.08), (s * .06, -.18, -.02), (s * .055, -.17, .05)], [.018, .016, 0], .7, (0, -1, 0), 0, 'bone', .6)
        horn([(s * .09, .02, .14), (s * .24, .01, .16), (s * .36, -.02, .28), (s * .33, -.04, .46)], [.048, .046, .032, 0], 'metal', 6, 2, .9)
for z in (.30, .66): lathe_((PX, PY, z), [(.085, 0), (.105, .012), (.105, .06), (.080, .075)], 8, 'field', .7)
# ------------------------------------------------------------------ clan standards between the tents, hides on ropes, shields
def standard(x, y, h, w, L, seed, sk=True):
    p = V((x, y, 0)); T(tube([p, p + V((.01, .02, h * .5)), p + V((-.02, .03, h))], [.026, .022, .016], 6, 5), 'wood', .8); c = p + V((-.02, .0, h - .12)); beam(c - V((w + .05, 0, -.015)), c + V((w + .05, 0, .015)), .016, 'wood', .7, 5)
    def fn(u, v): a = u * 2 - 1; t = v * (1 - (.10 + .18 * abs(S(u * 7.3 + seed)))); return c + V((a * w * (1 - .15 * t) + .10 * t * t, -.025 + .05 * t * t + .02 * S(a * 3 + 4 * t) * t, -.01 - L * t))
    o = keep(sheet(fn, 6, 5, .012, 'team', 'lining', 1.2, 45, ref=c + V((0, 3, 0))), 1.6)
    if sk: skull_beast(TR(p + V((-.02, -.01, h + .02))), .72)
    return fn
standard(-.80, .84, 1.50, .13, .56, 1); standard(1.02, .82, 1.42, .12, .52, 5)
def hshield(p, nrm, r, up=(0, 0, 1)):       # a hide shield with a copper boss, as the clansmen carry
    M = frame(p, nrm, up); T(loft([[M @ q for q in ring((0, 0, z), k * r, k * r * 1.12, 9, phase=.2)] for z, k in ((-.02, .96), (0, 1.), (.035, .80), (.050, .30))], (True, True), 25), 'field', .9); T(loft([[M @ V((r * k * C(2 * pi * i / 9 + .2), r * 1.12 * k * S(2 * pi * i / 9 + .2), z)) for k, z in ((.90, .0), (1.05, -.005), (1.05, .028), (.88, .036))] for i in range(9)], closed=True, smooth=15), 'metal', .6); T(ball(r * .22, M @ V((0, 0, .05)), 1, 6, 4), 'metal', .5)
hshield((-.93, .11, .19), (.35, -1, .45), .17); hshield((.14, .06, .16), (-.2, -1, .5), .145); hshield((1.86, .66, .20), (1, -.1, .4), .15, (0, 0, 1)); hshield((.98, .93, .17), (0, 1, .4), .15); hshield((-1.87, .42, .22), (-1, 0, .5), .17)
for x, y, dx in ((.94, .60, .02), (1.00, .70, -.14)):       # two axes leaning on the drum's frame
    b = V((x, y, 0)); d = V((dx, .16, 1)).normalized(); T(tube([b, b + d * .52], [.016, .014], 5, 2), 'wood', .6); h = b + d * .45; X = V((1 if dx > 0 else -1, -.2, 0)); keep(leaf([h - UP * .015, h + X * .07, h + X * .15], [.035, .055, .095], .16, (0, -1, .2), 0, 'steel', .8), 2)
for a, b in (((-1.78, .92, 0), (-1.72, .86, .22)), ((-.86, .94, 0), (-.92, .84, .24)), ((.16, .92, 0), (.24, .82, .26)), ((.95, .92, 0), (.86, .84, .22))): beam(a, b, .016, 'wood', .5, 4)
for x, y, rx, ry, h, a in ((-1.86, .0, .08, .16, .05, 0), (-.80, .10, .12, .07, .05, .2), (.10, .90, .10, .06, .05, 0), (.98, .42, .09, .12, .05, 0), (1.86, .08, .07, .10, .04, 0), (-1.86, -.32, .07, .10, .04, 0)): drift(x, y, rx, ry, h, a, seed=int(abs(x * 77 + y * 31)))
for tw, i, z0, z1 in ((W, 9, 1.18, .92), (W, 3, 1.18, .94), (TT, 2, 1.12, .92), (TT, 7, 1.12, .88)): eave_snow(tw, i, .05, .95, z1, .12, i, 1)
gable_snow((LT(-1), LT(1)), 21, 3, .10, .24)
# ------------------------------------------------------------------ wear
U.use('worn'); hole(LT(-1), .72, .55, .09, .14); hole(LT(1), .30, .55, .09, .14); hole(LT(1), .74, .40, .07, .12, False)
crack(TT, 3, [(.5, .62), (.3, .50), (.6, .40), (.4, .30)], .022); crack(TT, 11, [(.5, .72), (.35, .60), (.6, .48)], .020); crack(W, 3, [(.5, .62), (.3, .5), (.6, .40), (.4, .3)], .022); crack(W, 10, [(.5, .62), (.3, .5), (.6, .36)], .022)
sD = Surf([DF]); sD.line([DM @ V((x, y, .1)) for x, y in ((.05, .28), (.12, .12), (.04, .02), (.14, -.12), (.08, -.24))], [.004, .018, .016, .014, 0], 'ink', -DN)
for p, n in ((TT.p(0, .5, .55), V((.1, -1, .4))), (LT(-1)(.3, .5)[0], LT(-1)(.3, .5)[1]), (W.p(3, .5, .5), V((1, 0, .4))), (DM @ V((-.16, .06, .09)), DN)): arrow(p, n, (.1, -.1, .4))
U.use('base')
# ------------------------------------------------------------------ the seven kits: the storm sits in the drum
SG = {'M': DM @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))) @ TR((0, 0, 0), 0, 0, 0, k=(.9, 1., .9)), 'on': [DF]}
TP = V((TX - .04, .56, 1.40)); HT = V((PX, PY, 1.30))
U.kit(beacons={'at': FC + UP * .14, 'k': 1.05}, spires={'at': (PX, PY, 1.06), 'k': .62, 'r': .20}, crowns=[{'at': TP - UP * .10, 'k': .62, 'r': .10}],
      ridges=[{'pts': [LT.P(1, t, 0) for t in (.2, .5, .8)], 'k': .55}, {'pts': [HM @ V((0, .10, .20)), HM @ V((0, .30, .10))], 'k': .6}], horns=[{'at': HM @ V((s * .15, .02, .10)), 's': s, 'k': .8} for s in (-1, 1)], sign=SG,
      arcs=[(HT + UP * .25, TP + UP * .22), (TP + V((-.05, 0, .2)), (LX, .45, 1.0)), ((LX - .05, .4, 1.0), HM @ V((.05, .1, .4)))], no_feet=[(-1.12, -.88)])
tuck(U); small(.10); U.finish()
