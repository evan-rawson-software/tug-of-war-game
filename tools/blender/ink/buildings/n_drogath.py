"""Stonejaw Hall, Ink Legend: a longhouse behind a giant lower jaw of stone. You walk in over its teeth, up a tongue of cloth; two tusks as high as the ridge, collared and tipped with gold, are the door posts,
and what the beaten champions of the other peoples wore hangs in a row under the eave of the long wing."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_orcs import *
U = begin('n_drogath', stone=('#c9c3cf', '#8a839c', '#3a3350')); U.guard = 1.18; U.door_r = .14
JX, JY = -.71, -.42                         # the middle of the jaw
U.door = V((JX, -.555, .335))
# ------------------------------------------------------------------ the jaw: one block, chiselled, set on the ground like a gate house
JS = [(-.635, -.05, 1.02, .115), (-.655, -.23, .86, .125), (-.655, -.43, .62, .135), (-.595, -.62, .50, .14), (-.44, -.765, .455, .145), (-.22, -.825, .42, .14), (0, -.84, .40, .14)]; JS = JS + [(-x, y, h, w) for x, y, h, w in JS[:-1]][::-1]
def jn(i): a, b = JS[max(0, i - 1)], JS[min(len(JS) - 1, i + 1)]; t = V((b[0] - a[0], b[1] - a[1], 0)).normalized(); return V((t.y, -t.x, 0))
def jq(i, o, z): x, y, h, w = JS[i]; return V((JX + x, y, 0)) + jn(i) * w * o + UP * h * z          # o: -1 inside .. 1 outside
jaw = keep(T(loft([[jq(i, -1, 0), jq(i, .80, 0), jq(i, 1.0, .22), jq(i, 1.0, .62), jq(i, .72, .90), jq(i, .45, 1.), jq(i, -.70, 1.), jq(i, -1, .90)] for i in range(len(JS))], (True, True), 24), 'stone', 1.7), 2.5)
def jpen(P, w): detail(rib([(jq(i, 1.0, z) .lerp(jq(min(i + 1, len(JS) - 1), 1.0, z), f) + (jn(i) * (1 - f) + jn(min(i + 1, len(JS) - 1)) * f) * .008, (jn(i) * (1 - f) + jn(min(i + 1, len(JS) - 1)) * f).normalized()) for i, f, z in P], w, 'ink'))
for s in (0, 1):        # chisel lines: the cleft of the chin, the corners of a grin
    m = (lambda i, f: (i, f)) if not s else (lambda i, f: (12 - i - 1, 1 - f)); jpen([(*m(4, .2), .28), (*m(4, .5), .40), (*m(3, .6), .50), (*m(3, .1), .62)], .014); jpen([(*m(2, .7), .20), (*m(2, .3), .34), (*m(1, .8), .40)], .012); jpen([(*m(1, .3), .30), (*m(0, .7), .48), (*m(0, .4), .52)], .010)
# teeth: square, cut from the same stone, the middle ones worn down to a doorstep, one of gold
def tooth(x, y, a, w, h, z, pal='stone', t=.085, lean=0.):
    M = frame((JX + x, y, z), UP + V((lean, 0, 0)), (S(a), -C(a), 0)); f = lambda k, zz: [M @ V((q * w * k, r * t * k, zz)) for q, r in ((-1, -.7), (-.6, -1), (.6, -1), (1, -.7), (1, .8), (-1, .8))]
    keep(T(loft([f(1.0, -.06), f(1.06, h * .45), f(.96, h * .86), f(.74, h)], (False, True), 0), pal, 1.2), 2)
for s in (-1, 1):
    tooth(s * .235, -.815, s * .10, .088, .24, .42, 'bone', lean=s * .04); tooth(s * .415, -.765, s * .45, .080, .21, .45, 'bone' if s < 0 else 'metal', lean=s * .10)
    for y, h, z, w in ((-.42, .22, .60, .096), (-.205, .20, .84, .092)): tooth(s * .640, y, s * 1.5, w, h, z, 'bone', .080)
# the tusks: out, up, and in again over the ridge
TP = {}
for s in (-1, 1):
    b = V((JX + s * .565, -.625, .38)); P = [b, b + V((s * .11, -.10, .24)), b + V((s * .205, -.10, .70)), b + V((s * .170, -.01, 1.24)), b + V((s * .03, .10, 1.80 + .10 * (s > 0)))]
    R = [.125, .140, .118, .078, .0]; TP[s] = P
    keep(T(tube(P, R, 7, 11, up=(0, -1, 0), smooth=24), 'stone', 1.6), 2.5); Q, W = spline(P, 41), spline(R, 41)
    def collar(i, h, k=1.28, pal='metal'):
        d = (Q[min(i + 1, 40)] - Q[i - 1]).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X); keep(T(loft([ring(Q[i] + d * z, W[i] * q, None, 9, 2, X, Y) for z, q in ((-h, .9), (-h * .8, k), (h * .8, k * .97), (h, .9))], (True, True), 25), pal, 1.), 1.6)
    collar(9, .055); collar(21, .032, 1.24)
    keep(T(tube([Q[k] for k in (30, 34, 37, 40)], [W[30] * 1.20, W[34] * 1.20, W[37] * 1.25, 0], 7, 7, up=(0, -1, 0), smooth=24), 'metal', 1.1), 2)         # the golden tip
    for k in (13, 17): detail(rib([(Q[k] + V((s * -.05, -W[k] * 1.0, .0)), V((0, -1, 0))), (Q[k] + V((s * .0, -W[k] * 1.04, .02)), V((0, -1, 0))), (Q[k] + V((s * .05, -W[k] * .95, .0)), V((0, -1, 0)))], .008, 'ink'))
    # the hinge: a golden boss on the side, with its strap
    h = V((JX + s * .755, -.185, .60)); keep(leaf([jq(i if s < 0 else 12 - i, o, z) for i, o, z in ((0, 1.02, .60), (1, 1.10, .66), (2, 1.10, .74), (3, 1.05, .78))], [.055, .055, .045, 0], .35, (s, -.3, .2), 0, 'metal', .9), 2); keep(T(loft([[V((h.x + s * x, h.y + r * C(a), h.z + r * S(a))) for a in [2 * pi * j / 10 for j in range(10)]] for x, r in ((-.05, .155), (.025, .155), (.035, .115), (.05, .115), (.08, .045))], (True, True), 25), 'metal', 1.1), 1.6)
# the floor in the mouth, dark round it, and the tongue
T(loft([[V((JX + x * k, y, z)) for x, y in ((-.53, .06), (-.53, -.50), (-.36, -.70), (.36, -.70), (.53, -.50), (.53, .06))] for z, k in ((0, 1), (.30, 1.))], (False, True), 0), 'wood', .8)
for x in (-.40, -.27, .20, .33): detail(rib([(V((JX + x, -.69, .305)), UP), (V((JX + x + .01, -.45, .305)), UP), (V((JX + x, -.18, .305)), UP)], .008, 'ink'))
TG = [(0, .0, .325), (0, -.40, .322), (0, -.665, .335), (0, -.725, .43), (0, -.90, .43), (0, -1.0, .31), (0, -1.0, .15), (.02, -1.005, .05)]
def tongue(u, v):
    q = u * 2 - 1; k = min(v * 7, 6.999); i = int(k); p = V(TG[i]).lerp(V(TG[i + 1]), k - i); w = .125 * (1 + .10 * S(v * 3)) * (1 - .0 * v); e = sm(.80, 1, v); return V((JX + p.x + q * w * (1 - .15 * e), p.y, p.z + .07 * e * abs(q) + .012 * abs(q) * (v < .5)))
keep(sheet(tongue, 4, 14, .014, 'field', 'ink', 1.1, 45, ref=(JX, -.5, -.6)), 4)
for s in (-1, 1): leaf([tongue(.5 + s * .5, v) + V((0, -.006, .012)) for v in (.0, .29, .43, .57, .71, .86, 1.)], [.016] * 7, .6, (0, -.4, 1), 0, 'metal', .5)
# ------------------------------------------------------------------ the hall: walls of trunks, a steep roof of hides whose ridge sweeps up to the front
HX, HW = -.94, .43; S0, S1, EZ, RZ = -.27, .93, .74, 1.76
T(loft([[V((HX + c, y, z)) for c, z in ((-HW + .04, 0), (HW - .04, 0), (HW - .04, .82), (0, RZ - .10), (-HW + .04, .82))] for y in (S0 + .04, S1 - .04)], (True, True), 0), 'ink', 0)
for x, y0, y1, n in ((HX - HW, -.20, .90, 9), (HX + HW, .02, .90, 7)): [log((x + (.02 if x < HX else -.02), mix(y0, y1, (i + .5) / n), 0), (x, mix(y0, y1, (i + .5) / n), .80), .066, .060, n=5) for i in range(n)]
for i in range(6): x = mix(HX - HW + .06, HX + HW - .06, (i + .5) / 6); log((x, S1 - .02, 0), (x, S1 - .02, 1.60 - 1.75 * abs(x - HX)), .070, .062, n=5)
den(frame((HX, S1 + .045, .0), UP, (0, 1, 0)), .13, .42, r=.036); ironplate(frame((HX, S1 + .05, .70), UP, (0, 1, 0)), [(-.17, 0), (.17, .02), (.14, .20), (0, .30), (-.15, .19)], 'iron', .03, .9, [(-.11, .05), (.11, .06), (0, .22)])
# its front: black, two leaning trunks, an iron lintel
FY = S0 - .02
dec(frame((HX, FY, .30), UP, (0, -1, 0)), [(-.40, 0), (.62, 0), (.66, .44), (.18, 1.26), (-.44, .5)], 'ink', .0)
for s, x in ((-1, JX - .60), (1, JX + .58)): log((x, FY - .02, .28), (x + s * -.05, FY - .04, 1.0), .070, .062, n=6)
for s in (-1, 1): dec(frame((JX - .02, FY - .01, .92), UP, (0, -1, 0)), [(s * .035, .0), (s * .12, .025), (s * .15, .085)], 'glow', .01, [1, .4, .3])
def maw_roof(cx, hw, s0, s1, ez, rz, prow=(.13, .05), rise=(.36, .16), ink=1.6, nt=10, th=.045):
    """hroof() along y, but wide where it begins: cx(t), hw(t)."""
    def P(sd, t, v, dn=0.):
        e = 2 * t - 1; k = 0 if e < 0 else 1; return V((cx(t) + sd * hw(t) * v, mix(s0, s1, t) + (1 if k else -1) * prow[k] * abs(e) ** 3 * (1 - v), mix(rz + rise[k] * abs(e) ** 2.2 - .012 * S(t * 9), ez + (.10 * (1 - t) ** 3), v ** .72) - dn))
    V_ = (0, .45, 1.); T_ = [0, .08, .18, .28, .40, .52, .64, .76, .88, 1.]; rs = [[P(-1, t, v) for v in V_[::-1]] + [P(1, t, v) for v in V_[1:]] + [P(1, t, 1, th), P(1, t, .5, th * 2.2), P(-1, t, .5, th * 2.2), P(-1, t, 1, th)] for t in T_]
    T(loft(rs, (True, True), 0), 'field', ink, back=('ink', lambda p: p.normal.z < -.05))
    def surf(sd):
        def fn(t, v):
            p = P(sd, t, v); a = P(sd, min(t + .02, 1), v) - P(sd, max(t - .02, 0), v); b = P(sd, t, min(v + .05, 1)) - P(sd, t, max(v - .05, 0)); n = a.cross(b); n = n if n.z > 0 else -n; return p, n.normalized()
        return fn
    surf.P = P; return surf
hr = maw_roof(lambda t: mix(-.76, HX + .02, sm(0, .42, t)), lambda t: mix(.80, .555, sm(-.05, .40, t)), S0 - .13, S1 + .07, EZ, RZ)
def torn(surf, sd, n, L, seed, t0=.02, t1=.98, w=.075):
    """The hides hang past the eave in points."""
    rg = random.Random(seed)
    for i in range(n): t = mix(t0, t1, (i + .5) / n); p, m = surf(sd)(t, .985); d = (surf(sd)(t, .99)[0] - surf(sd)(t, .90)[0]).normalized(); l = L * rg.uniform(.6, 1.2) * (1 if i % 2 else .7); keep(leaf([p - d * .04, p + d * l * .3, p + d * l], [w * .95, w * .9, 0], .22, m, 0, 'field', .9), 2)
torn(hr, 1, 8, .16, 3); n0 = len(F.new); torn(hr, -1, 8, .14, 4); detail(F.new[n0:])
def verge(surf, t, w=.05, o=.03, ext=.26):
    """Two sharpened beams along a gable, crossed over the ridge."""
    for s in (-1, 1):
        a, b = surf(s)(t, 1.)[0], surf(s)(t, 0.)[0]; m = surf(s)(t, .45)[0]; d = (b - m).normalized(); e = V((0, -.02 * s, 0)); keep(T(tube([a + (a - m).normalized() * .10 + UP * o + e, m + UP * o + e, b + UP * o + e, b + d * ext * .55 + e, b + d * ext + e], [w * .9, w, w * .9, w * .7, 0], 5, 9, smooth=0), 'wood', 1.1), 2)
verge(hr, .0); verge(hr, .965, .045, .03, .20)
f0 = hr(1)(.0, 0)[0]; keep(T(loft([ring(f0 + V((0, y, .04)), r, None, 7, 2, XX, UP) for y, r in ((-.07, .04), (-.06, .082), (.06, .082), (.07, .04))], (True, True), 0), 'metal', 1.), 2)
DROP = lambda x: lerps((.40, .37, .36, .30, .20), abs(x) / .62)          # how far the lip hangs; its middle stays clear of his head
def gable(x, off): q = hr.P(1, 0, min(.97, abs(x) / .80)); return V((hr.P(1, 0, 0).x + x, q.y - off, q.z - .03))
for i in range(9): x = (i - 4) * .155; q = gable(x, .045); stake(q, (q.x - x * .04, q.y + .005, q.z - DROP(x) - .16), .070, 'wood', 'hide', 1., 5, i, .42)       # trunks hung point down in the gable: the upper teeth
def lip(u, v): x = mix(-.60, .60, u); q = gable(x, .125); i = int(round(u * 10)); return V((q.x, q.y, q.z - v * (DROP(x) + (.03 if i % 2 else -.06))))       # and over them a lip of hide
keep(sheet(lip, 10, 2, .016, 'field', 'ink', 1.2, 30, ref=(hr.P(1, 0, 0).x, .5, 1.3)), 6)
for i in range(3): u = .5 + .055 * (i - 1); brush([(lip(u + .012 * S(pi * j / 6), mix(.22 + .06 * abs(i - 1), .82 - .06 * abs(i - 1), j / 6)) + V((0, -.014, 0)), V((0, -1, 0))) for j in range(7)], .026)
def claws(surf, sd, t, v0, v1, dt=.05, w=.022, n=3, bend=.02):
    for i in range(n): sh = .04 * (1 - abs(i - (n - 1) / 2)); tt = t + dt * (i - (n - 1) / 2); brush([(lambda q: (q[0] + q[1] * .014, q[1]))(surf(sd)(tt + bend * S(pi * j / 8), mix(v0 - sh, v1 + sh, j / 8))) for j in range(9)], w)
claws(hr, 1, .52, .26, .74, .07, .024); claws(hr, -1, .50, .26, .74, .07, .024)
for s in (-1, 1): tiles(hr(s), [(.18, .40), (.30, .66), (.72, .30), (.80, .62), (.90, .42)], .008, .2)
for s, sd in ((1, 5), (-1, 6)): drape(hr(s), zig(4, .20, .80, .10, .26, sd), 'snow', .016, 3)
# ------------------------------------------------------------------ the long wing: the trophies' wall
WX0, WX1, WY, WH = -.10, .72, -.33, .20
T(loft([[V((x, WY + c, z)) for c, z in ((-WH, 0), (WH, 0), (WH, .62), (0, 1.02), (-WH, .62))] for x in (WX0 - .1, WX1 - .03)], (True, True), 0), 'ink', 0)
for y in (WY - WH, WY + WH): [log((mix(WX0 + .22 * (y < WY), WX1, (i + .5) / 8), y, 0), (mix(WX0 + .22 * (y < WY), WX1, (i + .5) / 8), y, .64), .062, .058, n=5) for i in range(8)]
for i in range(3): y = WY + .13 * (i - 1); log((WX1, y, 0), (WX1, y, .92 - 1.2 * abs(y - WY)), .066, .06, n=5)
wr = hroof(WY, .0, WX1, .66, 1.16, .32, .09, (0, .10), (0, .16), 'x', 1.4, nt=6, th=.040); n0 = len(F.new); torn(wr, 1, 7, .10, 7, .04, .98, .07); detail(F.new[n0:]); torn(wr, -1, 6, .10, 8, .04, .98, .07); verge(wr, .955, .042, .03, .20)
for s in (-1, 1): tiles(wr(s), [(.30, .30), (.40, .62), (.86, .40)], .008, .2)
drape(wr(1), zig(3, .34, .84, .10, .28, 9), 'snow', .016, 3); drape(wr(-1), zig(3, .34, .84, .08, .20, 10), 'snow', .016, 3)
# the rail and what hangs on it: a knight's helm, a dwarf's, an elf's, a demon's skull, an automaton's head
RY, RZ_ = WY - WH - .22, .56; log((.02, RY + .02, RZ_), (.98, RY + .02, RZ_ + .02), .034, .032, n=6)
for x in (.07, .52, .98): stake((x, RY + .05, 0), (x + .01, RY + .05, .76), .044, 'wood', 'hide', .9, 5, x)
def tro(x, k=1., rz=0., z=.36): return place((x, RY - .03, z), k, (-.18, 0, rz))
def trophies():
    A = lambda M, o: detail(on(M, o)); K = lambda o: o.pop('detail') and o          # K: the big piece of each stays in the light copy
    M = tro(.16, .95, .12)          # human: a pointed helm with a black slit and its broken plume
    K(A(M, T(loft([kr((0, 0, z), r, r * 1.05, r, k, 10) for z, r, k in ((-.10, .085, .035), (-.03, .098, .045), (.05, .100, .035), (.12, .070, .015), (.18, .004, 0))], (True, True), 25), 'plate', 1.)))
    A(M, leaf([(-.085, -.075, .035), (0, -.152, .012), (.085, -.075, .035)], [.012, .020, .012], .5, (0, -1, 0), 0, 'ink', 0)); A(M, leaf([(0, -.155, .0), (0, -.138, -.08)], [.012, .010], .5, (0, -1, 0), 0, 'ink', 0)); A(M, leaf([(0, .0, .15), (.03, .09, .24), (.05, .20, .14)], [.03, .05, 0], .5, (1, 0, .3), 5, 'clothD', .8))
    M = tro(.335, .95, -.08)         # dwarf: a squat pot of iron with brass and two horns, the beard still in it
    K(A(M, T(loft([kr((0, 0, z), r, r, r, 0, 10) for z, r in ((-.03, .108), (.04, .105), (.11, .070), (.145, .01))], (True, True), 25), 'iron', 1.))); A(M, T(loft([kr((0, 0, z), r, r, r, 0, 10) for z, r in ((-.045, .10), (-.04, .120), (.0, .120), (.005, .10))], (True, True), 25), 'brass', .8)); A(M, leaf([(0, -.115, .13), (0, -.135, .0), (0, -.135, -.09)], [.012, .018, .020], .5, (0, -1, 0), 0, 'brass', .6))
    for s in (-1, 1): A(M, leaf([(s * .10, 0, .03), (s * .17, -.02, .06), (s * .18, -.03, .16)], [.030, .028, 0], .9, (0, -1, 0), 5, 'bone', .8)); A(M, leaf([(s * .05, -.09, -.03), (s * .055, -.11, -.13), (s * .02, -.10, -.24)], [.050, .045, 0], .5, (0, -1, 0), 0, 'hair', .8))
    M = tro(.52, .95, .05)          # elf: a tall leaf of moon silver, two wings
    K(A(M, T(loft([kr((0, y, z), r, r * 1.1, r, k, 10) for z, r, k, y in ((-.08, .070, .02, 0), (.0, .086, .03, 0), (.08, .076, .03, .01), (.17, .040, .02, .03), (.27, .003, 0, .07))], (True, True), 25), 'mark', 1.))); A(M, leaf([(0, -.118, .06), (0, -.120, -.02), (0, -.10, -.09)], [.012, .045, .030], .4, (0, -1, 0), 0, 'ink', 0))
    for s in (-1, 1): A(M, leaf([(s * .07, -.02, -.02), (s * .13, .02, .08), (s * .15, .07, .23)], [.02, .042, 0], .4, (s * .4, -1, 0), 5, 'cloth', .8))
    M = tro(.695, .85, -.05); n0 = len(F.new); beast_skull(M @ Matrix.Translation((0, .06, .06)) @ Matrix.Rotation(.75, 4, 'X'), .24, .095, [(.10, .0, .03), (.17, -.02, .14), (.12, -.06, .25)], .032, 1., 'own', False, 'ownD', True); detail(F.new[n0 + 1:-2]); [q.__setitem__('keep', 1.) for q in F.new[n0:]]      # demon: a horned skull
    M = tro(.87, .95, -.12)         # automaton: a brass head, one lamp still lit
    K(A(M, T(loft([kr((0, 0, z), r, r, r, 0, 8, 0, 3.2) for z, r in ((-.10, .070), (-.08, .092), (.06, .100), (.11, .070), (.12, .03))], (True, True), 0), 'brass', 1.))); A(M, T(loft([[V((r * C(a), y, .01 + r * S(a))) for a in [2 * pi * j / 8 for j in range(8)]] for y, r in ((-.08, .055), (-.125, .055), (-.125, .040), (-.105, .036))], (True, True), 0), 'iron', .8, back=('glow', lambda p: len(p.vertices) == 8 and p.normal.y < -.5))); A(M, leaf([(.02, .0, .12), (.05, .01, .20), (.02, -.02, .25)], [.018, .014, .008], .8, (0, -1, 0), 0, 'iron', .6))
U.palette(own=('#c9a9a2', '#8b626c', '#38202f'), ownD=('#5a4048', '#392833', '#170f18'), cloth=('#b9a6da', '#7d68a8', '#31254e'))
trophies()
# ------------------------------------------------------------------ the challenger's stone: a broken molar of the same rock, the hearth on it
BX, BY = 1.14, -.36
rock([(0, .33, BX, BY), (.16, .29, BX, BY), (.42, .27, BX, BY), (.60, .31, BX, BY), (.66, .27, BX, BY)], 8, 21, 'stone', 1.5, jit=.06)
for a in (.5, 2.2, 3.9, 5.4): d = V((C(a), S(a), 0)); slab(V((BX, BY, .52)) + d * .24, UP + d * .25, .30, .12, .09, d, int(a * 10), 'stone', 1., .6)
HB = V((BX, BY, .74)); bowl(HB, .20, .13, 'metal'); 
for i, (x, y) in enumerate(((BX - .07, BY - .32), (BX + .10, BY - .31))): detail(rib([(V((x, y + .012, .44)), V((0, -1, 0))), (V((x + .02, y - .004, .30)), V((0, -1, 0))), (V((x - .01, y - .01, .16)), V((0, -1, 0)))], .010, 'ink'))
warbanner((1.02, -.06, 0), 1.72, .36, .54, seed=4, tilt=(.03, .02), yaw=-.15, top='skull')
# ------------------------------------------------------------------ stakes, earth, bones
for x, y, rx, ry, h, sd in ((-.42, .70, .05, .16, .08, 1), (.35, -.04, .30, .04, .08, 2), (-1.46, .55, .04, .20, .08, 3), (1.30, -.10, .10, .06, .07, 4)): mound(x, y, rx, ry, h, 0, 8, sd)
for x, y, rx, ry, h, sd in ((.20, -.90, .11, .05, .02, 3), (1.05, -.86, .10, .05, .02, 5), (.62, -.06, .14, .04, .04, 6), (-.42, .45, .04, .12, .05, 7)): drift(x, y, rx, ry, h, 0, 7, sd)
bones(.02, -.90, 1., .3); bones(.78, -.88, .9, 1.2); pebbles(((.36, -.94, .025), (.62, -.92, .03), (1.42, -.35, .035)))
# ------------------------------------------------------------------ worn
U.use('worn'); arrow(hr(1)(.30, .5)[0], hr(1)(.3, .5)[1], (.1, -.2, .4)); arrow(wr(-1)(.8, .4)[0], wr(-1)(.8, .4)[1], (.2, 0, .4)); hole(hr(1), .80, .55, .06, .12); hole(wr(-1), .30, .60, .06, .16); jpen([(3, .2, .80), (3, .6, .62), (3, .3, .46), (4, .0, .26)], .02)
U.use('base')
# ------------------------------------------------------------------ the seven kits
SP, SN = wr(-1)(.60, .50); SIGN = frame(SP + SN * .02, UP - SN * SN.z, SN) @ Matrix.Diagonal((.62, .6, .52, 1))
U.kit(beacons={'at': HB + UP * .10, 'k': .95}, spires={'at': (HX, .22, 1.73), 'r': .13, 'k': .66}, crowns=[{'at': HB + UP * -.12, 'r': .28, 'k': .75}, {'at': (WX1 - .05, WY, 1.12), 'r': .14, 'k': .5}],
      ridges=[{'pts': [hr.P(1, t, 0) for t in (.30, .52, .74, .92)], 'k': .62}, {'pts': [wr.P(1, t, 0) for t in (.45, .75)], 'k': .5}], horns=[{'at': (JX + s * .70, -.30, 1.0), 's': s, 'k': .9} for s in (-1, 1)], sign={'M': SIGN},
      arcs=[(TP[-1][4], (HX, .15, 2.1)), (TP[1][4], HB + UP * .5)], no_feet=[(JX, -.98), (.45, -.95)])
settle(U); U.finish(light=2200)
