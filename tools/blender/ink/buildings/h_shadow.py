"""Spymaster's Lodge, Ink Legend: a tall crooked house that is a spy at his post: a conspirator's hat pulled low, collar up, cloak drawn round him down to the ground,
one eye alight in the dark and the other at a great spyglass over the roof of the little front house. Ravens. Silver."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_humans import *
U = InkBuilding('h_shadow'); U.palette(wood=('#7d5a4a', '#4d3536', '#231823'), cloth=('#4c4260', '#2f2743', '#17131f')); U.use('base'); U.door_r = 0.
TX, TY = .0, .44
# ------------------------------------------------------------------ the tall house
TT = Tw([(.03, .46, TX, TY + .01), (.34, .37, TX, TY), (.80, .27, TX - .02, TY), (1.06, .22, TX - .03, TY - .01)]); TT.skin(cap=(False, True))
stones(TT, 3, [(.16, .2, .8)], 2); stones(TT, 2, [(.14, .1, .7), (.26, .4, .9)], 3); stones(TT, 1, [(.15, .2, .8)], 4); stones(TT, 4, [(.16, .1, .8)], 5)
for i in (1, 2, 4): tbut(TT, i, .035, .50, .05)
# his cloak, long at the back, its folds drawn with the pen
def ck(a, v):       # a: 0 the front, round to the right
    n = 11; k = (a / (2 * pi)) * n; t = abs((k % 1) * 2 - 1); r = mix(.215, .475, v ** .75) * (1 + .055 * v * C(a * n)); z = mix(1.10, .43, v ** .85) - .19 * (1 - t) * v ** 3 + .06 * C(a) * v; tw = .16 * v ** 2
    return V((TX - .03 * (1 - v) + S(a + tw) * r, TY - C(a + tw) * r, z))
cloak = keep(sheet(lambda u, v: ck(u * 2 * pi, v), 22, 4, .016, 'field', 'ink', 1.6, 30, True, ref=(TX, TY, .5)), 9)
for i in range(11): a = 2 * pi * (i + .02) / 11; lay([cloak], [ck(a, v) for v in (.12, .45, .80)], .010, n=6) if i % 2 else lay([cloak], [ck(a, v) for v in (.42, .65, .88)], .008, n=5)
P = [[lay_pt([cloak], ck(2 * pi * i / 22, v), .017) for v in (.86, .95)] for i in range(22)]; raw([p for q in P for p in q], [(2 * i, 2 * i + 1, (2 * i + 3) % 44, (2 * i + 2) % 44) for i in range(22)], 'metal', 0., 0., lambda c: c - V((TX, TY, c.z)))
for i, z, u in ((2, .30, .5), (4, .28, .5)): window(TT.M(i, u, z - .10), .036, .13)
# ------------------------------------------------------------------ the head: black, one eye alight, collar up, hat down
HZ = 1.10; HC = V((TX - .035, TY - .02, 0))
T(loft([kr(HC + UP * z, rx, yf, yb, k, 10) for z, rx, yf, yb, k in ((HZ - .08, .19, .19, .19, .02), (HZ + .04, .235, .24, .235, .04), (HZ + .22, .26, .265, .25, .04), (HZ + .34, .25, .25, .24, .02))], smooth=30), 'ink', .9)
def fc(x, z, o=.012): return HC + V((x, -.285 + abs(x) ** 1.6 * 1.15 - o, z))
EY = [(-.012, .075), (-.060, .150), (-.125, .195), (-.190, .225), (-.262, .255), (-.215, .150), (-.150, .085), (-.080, .055)]       # a narrowed eye, its lid heavy
fq = lambda x, z, o: HC + V((-x, -.292 + 2.1 * x * x - o, HZ + z)); n = V((.5, -1, 0))
keep(raw([fq(x * 1.09, .14 + (z - .14) * 1.22, .012) for x, z in EY], [tuple(range(8))], 'ink', 0., 0., n), 9); keep(raw([fq(x, z, .020) for x, z in EY], [(0, 1, 7), (1, 2, 6, 7), (2, 3, 5, 6), (3, 4, 5)], 'glow', 0., [0, .2, .3, .2, 0, .9, 1, .9], n), 9)
keep(raw([fq(x, z, .028) for x, z in ((-.120, .200), (-.155, .150), (-.130, .070), (-.098, .125))], [(0, 1, 2, 3)], 'ink', 0., 0., n), 9)
keep(leaf([fq(.0, .115, .03), fq(-.12, .235, .035), fq(-.275, .295, .02)], [.008, .022, .004], .5, (.4, -1, .1), 0, 'cloth', .4), 9)
for s in (-1, 1):       # the collar
    f = lambda u, v, s=s: HC + V((s * (.09 + .22 * S(u * 2.0) + .055 * v * S(u * 2.2)), -.285 + .52 * u ** 1.25 - .05 * v, HZ - .10 + v * mix(.33, .30, u) * (1 - .80 * max(0, .42 - u) / .42)))
    keep(sheet(f, 6, 2, .020, 'field', 'lining', 1.4, 35, ref=HC + UP * HZ), 9); leaf([f(i / 6, 1) for i in range(7)], [.006] + [.014] * 5 + [.006], .9, (s, 0, .4), 0, 'metal', .6)
leaf([HC + V((-.10, -.30, HZ - .075)), HC + V((0, -.335, HZ - .095)), HC + V((.10, -.30, HZ - .075))], [.016, .026, .016], .7, (0, -1, .2), 0, 'metal', .6)
# the hat: a wide brim, dipping before and behind, a tall crooked crown with a band and buckle
HM = Matrix.Translation(HC + V((0, .035, HZ + .335))) @ Euler((-.10, -.12, 0)).to_matrix().to_4x4(); NB = 16
def rg(r, z, dx=0., dy=0., flop=0., n=NB): return [HM @ V((dx + S(2 * pi * i / n) * r * (1.0 - .05 * C(4 * pi * i / n)), dy - C(2 * pi * i / n) * r * 1.02, z + flop * (S(2 * pi * i / n + .25) ** 2 * 1.35 - .20 - .62 * max(0, -C(2 * pi * i / n)) ** 2))) for i in range(n)]
keep(T(loft([rg(.25, -.03), rg(.475, -.035, dy=.075, flop=.17), rg(.495, -.005, dy=.075, flop=.18), rg(.36, .012, dy=.04, flop=.05), rg(.255, .055)], (False, False), 24), 'field', 1.7, back=('ink', lambda p: (HM.to_3x3().inverted() @ p.normal).z < -.1)), 9)
keep(T(loft([rg(.486 + d, z, dy=.075, flop=.175) for d, z in ((-.010, .006), (.016, -.006), (.014, -.034), (-.012, -.042))], closed=True, smooth=30), 'metal', .7), 3)
CR = [(.252, .045, 0, 0), (.232, .20, .0, .01), (.205, .38, .015, .03), (.180, .54, .045, .07), (.172, .60, .06, .09), (.10, .64, .07, .10)]
six = lambda r, z, dx, dy: [HM @ V((dx + S(2 * pi * i / 8) * r, dy - C(2 * pi * i / 8) * r * 1.03, z)) for i in range(8)]
crown_ = keep(T(loft([six(*q) for q in CR], (False, True), 0), 'field', 1.6), 9)
for r0, r1, z0, z1, pal in ((.262, .256, .055, .145, 'metal'),): keep(T(loft([six(.245, z0 - .005, 0, 0), six(r0 + .006, z0, 0, 0), six(r1 + .002, z1, 0, .006), six(.232, z1 + .005, 0, .006)], (False, False), 0), 'lining', .8), 9)
SIGN = shield(HM @ place((0, -.275, .285), (.46, .40, .275), (-.03, 0, 0)), 1)
for j, q in enumerate((((.7, .22), (.75, .36), (.8, .45)), ((-.8, .30), (-.75, .46), (-.75, .55)), ((2.2, .2), (2.3, .4), (2.35, .55)), ((-2.2, .25), (-2.1, .45), (-2.1, .55)))): lay([crown_], [HM @ V((S(a) * .22 + z * .06, -C(a) * .22 + z * .1, z)) for a, z in q], .009, n=5)
# the feather
fb = HM @ V((.20, .10, .12)); keep(leaf([fb, fb + V((.16, .05, .24)), fb + V((.30, .16, .22)), fb + V((.40, .26, .02)), fb + V((.38, .28, -.16))], [.022, .075, .082, .058, 0], .25, (.55, -.7, .4), 11, 'mark', 1., 60), 9)
leaf([fb + V((.0, -.012, 0)), fb + V((.15, .03, .235)), fb + V((.29, .14, .225)), fb + V((.38, .24, .04))], [.007, .007, .006, .002], .5, (.55, -.7, .4), 9, 'metal', 0) if 0 else None
# ------------------------------------------------------------------ the spyglass, on its fork
SA = V((-.150, TY - .20, HZ + .135)); SD = V((-.03, -1, -.05)).normalized(); c = lambda t: SA + SD * t
sec = lambda t, r: [c(t) + p for p in ring((0, 0, 0), r, None, 8, X=SD.cross(UP).normalized(), Y=SD.cross(UP).normalized().cross(SD))]
keep(T(loft([sec(0, .050), sec(.20, .050), sec(.20, .066), sec(.24, .066), sec(.24, .060), sec(.44, .062), sec(.44, .080), sec(.48, .080), sec(.48, .072), sec(.68, .080), sec(.68, .104), sec(.76, .108), sec(.76, .084), sec(.735, .082)], (True, True), 25), 'metal', 1.2, back=('ink', lambda p: len(p.vertices) == 8)), 9)
raw(sec(.752, .080), [tuple(range(8))], 'glow', 0., 1., SD)
for t in (.10, .33, .57): T(loft([sec(t, .067 + t * .02), sec(t + .05, .069 + t * .02)], (False, False), 25), 'leather', .5)
# ------------------------------------------------------------------ the little front house
HX = .02
hallwalls(HX, -.73, .20, .30, .52, .82); FR = hroof(HX, -.70, .20, .50, .92, .385, prow=(.05, 0), rise=(.14, 0), nt=5, ov=.05); keep(F.new[-1], 9); ridge(FR, .018)
tiles(FR(-1), [(.12, .55), (.46, .72), (.52, .45), (.62, .7), (.30, .78)]); tiles(FR(1), [(.12, .62), (.46, .50), (.54, .70), (.28, .80)]); 
for s in (-1, 1):       # his silver crescent on each slope
    f = facet(FR(s)); K = 14; pt = lambda x, z, f=f: f(.33 + x * .92, .54 - z * 1.75)[0] + (f(.33, .3)[1] + f(.33, .7)[1]) * .010
    A_ = [mix(.35, 2 * pi - .35, i / K) for i in range(K + 1)]; o_ = [pt(C(a) * .150, S(a) * .150) for a in A_]; i_ = [pt(C(mix(.62, 2 * pi - .62, i / K)) * .118 + .045, S(mix(.62, 2 * pi - .62, i / K)) * .118) for i in range(K + 1)]
    keep(raw(o_ + i_, [(i, i + 1, K + 2 + i, K + 1 + i) for i in range(K)], 'metal', .4, 0., f(.33, .5)[1]), 9)
crest(FR, 5, .10, .026)
for s in (-1, 1): drape(FR(s), zig(2, .48, .74, .40, .16, 5 + s), 'snow', .014, 3)
fs = lambda x, z: frame((HX + x, -.732, z), UP, (0, -1, 0)); n = V((0, -1, 0)); g = lambda x, z, o=.012: V((HX + x, -.732 - o, z))
door(frame((HX + .06, -.736, .03), V((0, .02, 1)), n), .095, .38, 'cloth', 'metal', 2)
for x in (-.285, .285): board(g(x, .03), g(x * .97, .52), .028, n, 'wood', .6)
board(g(-.33, .515), g(.33, .51), .030, n, 'wood', .7); board(g(-.28, .53), g(-.03, .87), .022, n, 'wood', .5); board(g(.28, .53), g(.03, .87), .022, n, 'wood', .5)
window(frame(g(0, .53, 0), UP, n), .048, .17)
for s in (-1, 1):       # its sides: a crescent window each, timber
    w = lambda y, z, s=s: V((HX + s * .312, y, z)); m = V((s, 0, 0))
    for y in (-.70, -.46, -.20): board(w(y, .04), w(y, .51) - m * .014, .024, m, 'wood', .5)
    board(w(-.73, .16), w(-.05, .16), .022, m, 'wood', .5); board(w(-.68, .19), w(-.48, .47), .018, m, 'wood', .4)
    M = frame(w(-.33, .335) - m * .008, UP, m); K = 9; arc_ = [(S(a) * .085, C(a) * .085) for a in [mix(-.35, pi + .35, i / K) for i in range(K + 1)]] + [(S(a) * .066 - .038, C(a) * .066) for a in [mix(pi + .15, -.15, i / K) for i in range(K + 1)]]
    dec(M, [(C(a) * .108, S(a) * .108) for a in [2 * pi * i / 12 for i in range(12)]], 'ink', .004); vs = [M @ V((x, -.010, z)) for x, z in arc_]; L_ = len(vs); raw(vs, [(i, i + 1, L_ - 2 - i, L_ - 1 - i) for i in range(K)], 'glow', 0., .8, m)
    rib([(w(-.66, .09), m), (w(-.54, .095), m), (w(-.42, .09), m)], .0065, 'joint', .4)
# a lamp-bowl on a leaning post, for whoever comes by night
BP = V((-.325, -.815, 0)); T(loft([ring(BP + UP * z, r, None, 6) for z, r in ((0, .115), (.06, .10), (.10, .055), (.40, .038), (.44, .06))], (True, True), 0), 'stone', .9); BC = BP + UP * .55; bowl(BC - UP * .13, .150, .13)
for i in range(3): a = 2 * pi * i / 3 + .5; d = V((C(a), S(a), 0)); leaf([BC + d * .145 - UP * .10, BC + d * .185 + UP * .01, BC + d * .15 + UP * .13], [.018, .022, 0], .7, d, 0, 'metal', .5)
# ravens
def raven(p, yaw, k=1., up=.0):
    M = Matrix.Translation(V(p)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Diagonal((k, k, k, 1)); n0 = len(F.new)
    keep(T(loft([kr((0, y, z), rx, ry, None, .0, 6) for y, z, rx, ry in ((.03, .02, .018, .02), (.02, .06, .046, .055), (-.01, .11, .046, .05), (-.035, .15, .028, .032), (-.045, .185, .034, .042), (-.04, .222, .012, .014))], smooth=30), 'cloth', .9), 9)
    keep(leaf([(0, .02, .09), (0, .11, .045), (0, .20, -.015)], [.034, .034, .014], .4, (0, .4, 1), 0, 'cloth', .7), 9); keep(leaf([(0, -.075, .195), (0, -.11, .192), (0, -.155, .168)], [.018, .014, 0], .9, (0, 0, 1), 0, 'steel', .6), 9)
    for s in (-1, 1): leaf([(s * .040, -.02, .135), (s * .056, .03, .085), (s * .022, .14, .03)], [.012, .032, 0], .3, (s, 0, .4), 0, 'ink', .5); leaf([(s * .030, -.068, .20), (s * .033, -.055, .205), (s * .032, -.044, .205)], [.002, .009, .002], .5, (s, -.3, 0), 0, 'glow', 0)
    return xf(M, F.new[n0:])
p = FR.P(1, .05, 0); raven(p + V((0, .03, .01)), .5, 1.0); q = HM @ V((-.40, .18, .12)); raven(q, 2.2, .85)
for x, y, rx, ry, h, a in ((.38, -.30, .06, .12, .05, 0), (-.41, .10, .05, .10, .05, 0), (.30, .90, .12, .06, .05, 0)): drift(x, y, rx, ry, h, a, seed=int(abs(x * 77 + y * 31)))
# ------------------------------------------------------------------ wear
U.use('worn')
for a, v, k in ((1.3, .62, 1), (-1.0, .70, 1), (2.8, .60, 1)):
    P = [ck(a + da, v + dv) for da, dv in ((-.12, -.02), (-.03, -.10), (.10, -.04), (.08, .07), (-.02, .11), (-.09, .06))]; raw([lay_pt([cloak], p, .016) for p in P], [tuple(range(6))], 'ink', 0., 0., lambda c: c - V((TX, TY, c.z)))
hole(FR(1), .40, .55, .08, .2); arrow(HM @ V((.10, -.18, .42)), (.3, -1, .2), (0, 0, .2)); arrow(FR(-1)(.3, .5)[0], FR(-1)(.3, .5)[1], (0, -.2, .3)); lay([crown_], [HM @ V(p) for p in ((.19, -.12, .20), (.12, -.17, .30), (.18, -.10, .38), (.12, -.12, .50))], .014)
U.use('base')
U.kit(beacons={'at': BC + UP * .03, 'k': .66}, spires={'at': HM @ V((0, .05, .06)), 'r': .42, 'k': .62}, crowns=[{'at': (HX, -.05, .96), 'r': .24, 'k': .01}] if 0 else None,
      ridges=[{'pts': [tuple(FR.P(1, t, 0)) for t in (.22, .44, .62)], 'k': .50}, {'pts': [tuple(ck(pi + a, .55)) for a in (-.9, 0, .9)], 'k': .5}], horns=[{'at': (HX + .06 + s * .15, -.74, .26), 's': s, 'k': .62} for s in (-1, 1)], sign=SIGN,
      arcs=[(HM @ V((0, 0, .75)), BC + UP * .5)], no_feet=[(0, -.9)])
small(.09); standard(U)
U.finish(light=2600)
