"""Doomflinger, Ink Legend: a horned skull on wheels with two tusks for a throwing frame. The engine is a beast put together from what the clan had killed: a wyrm's skull
for a ram, two great tusks leaning over the bow, a crooked tree for an arm with a bone claw at its end, and in the claw a grinning goblin with a lit bomb.
A pot-bellied orc in a clan hood hauls the winch behind."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_orcbeasts_ink import *
from race_orcs_ink import orc_head, SKIN
PX = .76
U = InkUnit('doomflinger', {'pole': (PX, -1.12, .72), 'banner': (PX, -1.10, 2.92), 'pole2': (-PX, 1.02, .80), 'rag_R': (-.79, .55, 1.24), 'rag_L': (.79, .55, 1.24)})
U.palette(**SKIN, leaf=GOB, wood=('#96643c', '#5c3728', '#25171c'), own=('#c9a878', '#8a6a50', '#35232a'), ownD=('#5c4a50', '#3b2f3a', '#191420')); H = U.H
def lash(a, b, r, n=3, pal='own', ink=.5, w=.016, big=False):       # as race_orcbeasts_ink.lash, six sided
    a, b = V(a), V(b); d = b - a; z = d.normalized(); X = z.orthogonal().normalized(); Y = z.cross(X)
    for i in range(n): hoop(a + d * ((i + .5) / n), X * r * 1.06 + z * r * .35 * (1 if i % 2 else -1), Y * r * 1.06, w, .014, 6, pal, ink) if big else detail(hoop(a + d * ((i + .5) / n), X * r * 1.06 + z * r * .35 * (1 if i % 2 else -1), Y * r * 1.06, w, .014, 6, pal, ink))
A0 = H['arm']; g = U.old; CUP = g['CUP']; GOB_M = g['GOB']; rg = random.Random(4)
def beam(a, b, w, h=None, pal='wood', ink=1.1, up=(0, 0, 1), k=.92, n=1, jag=.10, chop=True):
    """A hewn timber: four planes, a little crooked, its ends cut slantwise."""
    a, b = V(a), V(b); h = h or w; M = frame(a, b - a, up); L = (b - a).length; rs = []
    for i in range(n + 1):
        t = i / n; q = mix(1, k, t); dx, dy = (rg.uniform(-jag, jag) * w * .5 for _ in 'xy') if 0 < i < n else (0, 0)
        rs.append([M @ V((x * w / 2 * q * (1 + rg.uniform(-jag, jag)) + dx, y * h / 2 * q * (1 + rg.uniform(-jag, jag)) + dy, t * L + (x * w * .22 * (1 if i else -1) if chop and i in (0, n) else 0))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    return T(loft(rs, smooth=0), pal, ink)
def grain(pts, w=.010, nrm=(0, 0, 1)): return detail(leaf(pts, [w] + [w * .8] * (len(pts) - 2) + [0], .4, nrm, 0, 'ink', 0))
def tuskt(P, R_, n=8, st=9, pal='bone', ink=1.3): return keep(T(tube(P, R_, n, st, smooth=30), pal, ink), 3)
# ------------------------------------------------------------------ frame
U.use('base', 'body')
for s in (-1, 1):
    beam((s * .56, 1.36, .66), (s * .56, -1.22, .60), .20, .24); beam((s * .66, -.42, 1.22), (s * .70, 1.16, 1.26), .11, .13)
    beam((s * .68, 1.10, .60), (s * .71, 1.18, 1.62), .15, .14, k=.7); leaf([(s * .71, 1.175, 1.58), (s * .712, 1.185, 1.68), (s * .72, 1.20, 1.90)], [.07, .062, 0], .8, (s, 0, 0), 0, 'iron', .8)
    for y in (.18, .62): detail(beam((s * .67, y, .66), (s * .685, y + .02, 1.26), .10, .10))
    for y in (-.74, .74): detail(hoop((s * .56, y, .62), (.125, 0, 0), (0, 0, .15), .055, .016, 8, 'iron', .7))
    grain([(s * .665, .9, .70), (s * .665, .3, .66), (s * .665, -.1, .69)], .008, (s, 0, 0)); grain([(s * .665, -.2, .60), (s * .665, -.6, .57), (s * .665, -.95, .60)], .008, (s, 0, 0))
for y in (-.74, .74): detail(T(tube([(-1.02, y, .48), (1.02, y, .48)], [.055, .055], 7, 2), 'iron', .8)); beam((-.74, y, .53), (.74, y, .53), .16, .18)
for i, y in enumerate((-.98, -.72, -.46, -.20)): (detail if i % 2 else keep)(beam((-.52, y + rg.uniform(-.02, .02), .755), (.52, y + rg.uniform(-.02, .02), .765), .045, .22, 'wood' if i % 2 else 'dirt', .8, n=1))
beam((-.72, 1.24, .62), (.72, 1.24, .62), .18, .20)
# ------------------------------------------------------------------ the two tusks, the stop bar, the pivot
TUSK = [(.58, .06, .60), (.70, -.42, 1.10), (.70, -.84, 1.80), (.56, -1.14, 2.52), (.30, -1.26, 3.26)]
for s in (-1, 1):
    P = [V((s * x, y, z)) for x, y, z in TUSK]; tuskt(P, [.155, .165, .135, .085, 0], 7, 9)
    C_ = spline(P, 41)
    for i, w, pal in ((3, .06, 'metal'), (16, .035, 'metal'), (25, .032, 'metal')):
        c = C_[i]; d = (C_[i + 1] - C_[i - 1]).normalized(); X = d.cross(V((1, 0, 0))).normalized(); r = spline([.155, .165, .135, .085, 0], 41)[i] * 1.03; hoop(c, V((1, 0, 0)).cross(d).cross(d).normalized() * r, X * r, w, .018, 8, pal, .8)
    lash(C_[19], C_[23], .150, 2, 'own', .7, .030); beam((s * .56, .86, .72), C_[13] + V((-s * .02, .06, 0)), .12, .12, k=.9)
    detail(leaf([C_[12] + V((s * .150, -.02, 0)), C_[15] + V((s * .152, 0, 0)), C_[17] + V((s * .14, .03, 0))], [.004, .012, .002], .3, (s, 0, 0), 0, 'ink', 0))
beam((-.92, -.93, 2.06), (.92, -.93, 2.10), .17, .17, k=1.); keep(T(ball(.20, (0, -.80, 2.09), (1.25, .55, .85), 8, 5, 30), 'leather', .9))
for x in (-.13, .13): detail(hoop((x, -.88, 2.09), (0, .17, 0), (0, 0, .16), .022, .012, 8, 'own', .6))
T(tube([(-.80, A0.y, A0.z), (.80, A0.y, A0.z)], [.065, .065], 7, 2), 'iron', .8)
for s in (-1, 1):
    lash((s * .16, A0.y, A0.z), (s * .50, A0.y, A0.z), .135, 3, 'own', .7, .042, True); hoop((s * .78, A0.y, A0.z), (0, .10, 0), (0, 0, .10), .05, .02, 8, 'metal', .8); detail(beam((s * .56, A0.y, .68), (s * .56, A0.y - .0, 1.22), .16, .20, n=1))
# ------------------------------------------------------------------ the ram: a wyrm's skull
SM_ = Matrix.Translation((0, -1.24, .80)) @ Matrix.Rotation(.16, 4, 'X') @ Matrix.Scale(1.30, 4); SP = lambda x, y, z: SM_ @ V((x, y, z)); SZ = SM_.to_3x3() @ V((0, 0, 1))
SKS = [(0, 1), (.60, .86), (1, .20), (.80, -.50), (.42, -1), (0, -1)]
keep(spar([(SP(0, .16, .0), .14, .13, .15), (SP(0, .02, .03), .215, .15, .16), (SP(0, -.12, .03), .220, .14, .14), (SP(0, -.21, .0), .150, .115, .105), (SP(0, -.36, -.035), .105, .085, .075), (SP(0, -.50, -.065), .095, .070, .055), (SP(0, -.57, -.09), .050, .035, .030)], 'bone', SZ, SKS, 1.4, 24), 3.5)
for s in (-1, 1):
    leaf([SP(s * .095, -.265, .025), SP(s * .160, -.175, .050), SP(s * .215, -.04, .070)], [.030, .070, .012], .35, (s * .85, -.6, .35), 0, 'ink', 0); leaf([SP(s * .125, -.245, .030), SP(s * .172, -.175, .048), SP(s * .205, -.10, .056)], [.004, .030, .002], .8, (s * .85, -.6, .3), 0, 'glow', 0)
    leaf([SP(s * .045, -.31, .075), SP(s * .125, -.215, .150), SP(s * .215, -.08, .170), SP(s * .27, .08, .19)], [.026, .052, .050, 0], .6, (s * .5, -.4, .8), 0, 'bone', .8, 20)
    leaf([SP(s * .030, -.575, -.050), SP(s * .070, -.50, -.030)], [.022, .004], .4, (s, -.8, .5), 0, 'ink', 0)
    leaf([SP(s * .050, -.555, -.108), SP(s * .092, -.44, -.100), SP(s * .112, -.32, -.098), SP(s * .185, -.13, -.105)], [.008, .020, .022, .012], .3, (s, 0, -.2), 0, 'ink', 0)
    for j, (y, L) in enumerate(((-.52, .13), (-.44, .07), (-.37, .085), (-.30, .065), (-.23, .055))): (detail if j else keep)(claw(SP(s * (.060 + .012 * j), y, -.100), SM_.to_3x3() @ V((s * .1, -.10, -1)), L * 1.3, .032, (s, 0, 0), (0, 1, 0), 'bone', .25, .5, 0))
    # the horns: out, forward and up
    b = SP(s * .16, .02, .09); P = [b, b + V((s * .28, .06, .10)), b + V((s * .56, -.16, .10)), b + V((s * .62, -.50, .30))]; tuskt(P, [.105, .092, .062, 0], 7, 9, 'ownD', 1.2); C_ = spline(P, 21); d = (C_[6] - C_[4]).normalized(); X = d.cross(V((0, 0, 1))).normalized(); detail(hoop(C_[5], X * .100, d.cross(X) * .100, .036, .016, 9, 'metal', .8))
leaf([SP(0, -.04, .185), SP(0, -.20, .140), SP(0, -.42, .055)], [.006, .013, .002], .4, SZ, 0, 'ink', 0)
detail(hoop((0, -1.10, .76), (.23, 0, .10), (-.10, 0, .20), .045, .02, 10, 'own', .8))
# ------------------------------------------------------------------ the hearth under the arm: a stone trough of coals
def trough(z, x, y): return [V((a * x * (1 + rg.uniform(-.04, .04)), .60 + b * y * (1 + rg.uniform(-.04, .04)), z + rg.uniform(-.012, .012))) for a, b in ((-1, -.6), (-.7, -1), (.7, -1), (1, -.6), (1, .6), (.7, 1), (-.7, 1), (-1, .6))]
T(loft([trough(.70, .40, .30), trough(.92, .47, .35), trough(1.16, .50, .37)], smooth=0), 'stone', 1.2)
T(loft([trough(1.11, .54, .41), trough(1.19, .54, .41), trough(1.19, .44, .31), trough(1.14, .42, .30)], (False, False), 20), 'metal', .9)
T(loft([trough(1.13, .43, .31), trough(1.175, .30, .20)], (False, True), 0), 'glow', 0)
for i in range(7): a = 2 * pi * i / 7 + .3; detail(T(ball(.085, (C(a) * .27, .60 + S(a) * .18, 1.185), (1, .9, .7), 5, 4, 0, rot=(i, i * 2, 0)), 'dark', .6))
for s in (-1, 1): leaf([(s * .49, .42, .84), (s * .50, .52, 1.02), (s * .485, .60, .90), (s * .50, .76, 1.05)], [.003, .020, .018, 0], .5, (s, 0, 0), 0, 'glow', .3)
# ------------------------------------------------------------------ winch
W0 = H['winch']; U.use('base', 'winch'); T(tube([W0 + V((-.62, 0, 0)), W0 + V((.62, 0, 0))], [.05, .05], 6, 2), 'wood', .8); lash(W0 + V((-.34, 0, 0)), W0 + V((.34, 0, 0)), .125, 5, 'own', .7, .058, True)
for s in (-1, 1):
    for k in range(2): d = V((0, C(k * pi / 2 + .3), S(k * pi / 2 + .3))); detail(beam(W0 + V((s * .53, 0, 0)) - d * .30, W0 + V((s * .53, 0, 0)) + d * .30, .055, .06, 'wood', .8, (1, 0, 0), n=1))
    detail(hoop(W0 + V((s * .42, 0, 0)), (0, .15, 0), (0, 0, .15), .022, .02, 8, 'metal', .8))
U.use('base', 'body')
for s in (-1, 1): detail(beam((s * .47, W0.y, .62), (s * .47, W0.y, 1.0), .10, .15, n=1))
# ------------------------------------------------------------------ the arm: a crooked trunk, a bone claw with a hide between its fingers
ap = lambda y, z, x=0.: A0 + V((x, y, z)); U.use('base', 'arm')
keep(T(tube([ap(.02, -.26), ap(0, 0), ap(.07, .42), ap(.03, .82), ap(-.0, 1.20)], [.135, .140, .118, .108, .100], 7, 8, smooth=20), 'wood', 1.3), 1.5)
lash(ap(.02, -.16), ap(0, .16), .140, 3, 'own', .7, .036); hoop(ap(.075, .44), (.125, 0, 0), (0, .125, 0), .045, .018, 9, 'metal', .8); lash(ap(.045, .70), ap(.03, .86), .112, 2, 'own', .6, .034)
grain([ap(-.075, .22, .05), ap(-.05, .40, .03), ap(-.055, .62, .05)], .010, (0, -1, 0)); claw(ap(.16, .60), (0, .8, .5), .20, .034, (1, 0, 0), (0, 0, 1), 'wood', .4, .8)
U.use('base', 'tip'); keep(T(tube([ap(-.0, 1.08), ap(-.04, 1.34), ap(-.01, 1.62), ap(.02, 1.90)], [.104, .096, .092, .10], 7, 6, smooth=20), 'wood', 1.3), 1.5)
lash(ap(0, 1.06), ap(-.02, 1.24), .108, 3, 'own', .7, .036); hoop(ap(-.01, 1.60), (.10, 0, 0), (0, .10, 0), .040, .018, 9, 'metal', .8)
def cupf(r, y, n=14): return [CUP + V((S(2 * pi * i / n) * r, .06 - y, C(2 * pi * i / n) * r * 1.04)) for i in range(n)]
T(loft([cupf(.05, -.02), cupf(.22, .00), cupf(.32, .10), cupf(.35, .23), cupf(.33, .25), cupf(.27, .12), cupf(.12, .05)], smooth=35), 'leather', 1.2); T(loft([[p + V((0, -.19, 0)) + (p - CUP).normalized() * d + V((0, e, 0)) for d, e in ((-.012, 0), (0, -.028), (.026, 0), (0, .028))] for p in cupf(.335, .06)], closed=True, smooth=30), 'metal', .9)
for a in (-2.35, -1.2, 0, 1.2, 2.35):
    d = V((S(a), 0, C(a))); T(tube([CUP + d * .10 + V((0, .10, 0)), CUP + d * .33 + V((0, .04, 0)), CUP + d * .43 + V((0, -.16, 0)), CUP + d * .36 + V((0, -.40, 0))], [.055, .055, .042, 0], 5, 4, smooth=28), 'bone', 1.)
# ------------------------------------------------------------------ the load: a goblin curled round his bomb
U.use('base', 'load'); n0 = len(F.new)
T(loft([kr((0, .03, -.17), .10, .09, .09, 0, 10), kr((0, .02, -.10), .15, .12, .12, 0, 10), kr((0, .02, .02), .135, .105, .11, .01, 10), kr((0, .01, .12), .085, .07, .08, 0, 10)], smooth=44), 'field', 1.)
T(ball(.090, (0, -.185, -.03), 1, 9, 6, 40), 'iron', .8); T(tube([(0, -.21, .045), (.01, -.225, .085), (.05, -.23, .115)], [.022, .009, .008], 5, 4), 'leather', .4); leaf([(.045, -.23, .11), (.062, -.235, .135), (.075, -.225, .205)], [.014, .030, 0], .9, (.3, -1, 0), 0, 'glow', .4)
for s in (-1, 1):
    spar([(V((s * .11, -.02, .08)), .035, .035, .035), (V((s * .185, -.09, .0)), .034, .034, .036), (V((s * .11, -.21, -.02)), .026, .026, .026), (V((s * .05, -.265, .01)), .022, .018, .018)], 'leaf', (0, 0, 1), WEDGE, .7)
    spar([(V((s * .08, -.02, -.13)), .05, .05, .05), (V((s * .165, -.20, -.04)), .042, .042, .044), (V((s * .13, -.20, -.19)), .030, .032, .032)], 'ownD', (0, -1, .2), WEDGE, .8); T(loft([[V((s * .14 + x * w, -.17 + y, -.225 + z * h)) for x, z in ((-1, 0), (-.8, .8), (.8, .8), (1, 0), (.8, -.6), (-.8, -.6))] for y, w, h in ((.05, .028, .035), (-.06, .042, .035), (-.15, .036, .016))], smooth=35), 'leaf', .7)
T(loft([kr((0, .0, .10), .085, .08, .08, 0, 10), kr((0, 0, .115), .115, .105, .10, .01, 10), kr((0, 0, .155), .10, .09, .09, 0, 10)], smooth=28), 'team', .8)
for o in F.new[n0:]: o.data.transform(GOB_M); o.data.update()
goblin_head(GOB_M @ Matrix.Translation((0, -.055, .245)), 'gob_head', pal='leaf', k=.98, ear=.85)
for o in F.new[n0:]:
    if sum(len(q.vertices) - 2 for q in o.data.polygons) < 40 and o['bone'] != 'gob_head': detail(o)
# ------------------------------------------------------------------ wheels: slabs of plank in an iron tyre, a gold hub, teeth
for b, s in (('wheel_FR', -1), ('wheel_FL', 1), ('wheel_BR', -1), ('wheel_BL', 1)):
    U.use('base', b); c = H[b]; Rr = .48; n = 12
    cir = lambda r, x, n=n: [c + V((x, C(2 * pi * i / n) * r, S(2 * pi * i / n) * r)) for i in range(n)]
    keep(T(loft([[c + V((x, C(2 * pi * i / n) * r, S(2 * pi * i / n) * r)) for x, r in ((-.095, .375), (-.085, Rr), (.085, Rr), (.095, .375))] for i in range(n)], closed=True, smooth=32), 'iron', 1.3), 9)
    keep(T(loft([cir(.39, -.055), cir(.39, .055)], smooth=32), 'wood', .7), 9)
    for z in (-.13, .13): x = .39 * C(math.asin(z / .39)); detail(leaf([c + V((s * .058, -x, z)), c + V((s * .058, 0, z * .93)), c + V((s * .058, x, z))], [.012, .015, .012], .3, (s, 0, 0), 0, 'ink', 0))
    beam(c + V((s * .070, 0, -.36)), c + V((s * .070, 0, .36)), .035, .11, 'wood', .8, (1, 0, 0), n=1, chop=False)
    T(loft([cir(.14, s * .04, 8), cir(.15, s * .10, 8), cir(.10, s * .155, 8), cir(.055, s * .17, 8), cir(.001, s * .40, 8)], smooth=25), 'metal', .9)
    F.new[-1]['keep'] = 2.2
    for i in range(6): a = 2 * pi * (i + .5) / 6; p = c + V((s * .085, C(a) * .425, S(a) * .425)); detail(leaf([p, p + V((s * .05, C(a) * .010, S(a) * .010)), p + V((s * .13, C(a) * .03, S(a) * .03))], [.040, .034, 0], .8, (0, -S(a), C(a)), 0, 'bone', .6))
# ------------------------------------------------------------------ team: the flank cloths, a shield each side, the war banner and a pennant
ZIG = 3; RAG = {}; BAN = {}
for s, sd in SIDES:
    U.use('base', 'rag' + sd); r0 = H['rag' + sd]
    def rag(u, v, s=s): f = abs(((u * ZIG) % 1) * 2 - 1) if u < 1 else 1.; return V((s * (.785 + .025 * S(u * 8 + 1) * v), mix(.02, 1.10, u), 1.30 - v * (.60 + .17 * (1 - f) - .05 * S(u * pi))))
    o = keep(sheet(rag, 6, 4, .014, 'team', 'lining', 1.4, 40, ref=(0, .55, 1.0)), 9); o['freev'] = [f ** 2 for f in o['freev']]; RAG[s] = o
    for y in (.10, .56, 1.02): detail(T(ball(.032, (s * .80, y, 1.27), (.6, 1, 1), 6, 4, 0), 'metal', .5))
    U.use('base', 'body'); SH_ = frame((s * .92, -.27, 1.10), (0, 0, 1), (s, -.12, .10)); rr = .33
    def disc(prof, pal, ink, n=12, sm_=22): o = T(loft([[V((S(2 * pi * i / n) * r, -y, C(2 * pi * i / n) * r)) for i in range(n)] for r, y in prof], smooth=sm_), pal, ink); o.data.transform(SH_); o.data.update(); return o
    keep(disc([(rr * .96, -.02), (rr, 0), (rr * .62, .045), (.10, .065), (.002, .068)], 'field', 1.4), 2); keep(disc([(rr * .93, -.03), (rr * 1.07, -.015), (rr * 1.04, .022), (rr * .88, .030), (rr * .86, .010)], 'metal', .9), 2)
    disc([(.105, .04), (.10, .085), (.045, .125), (.002, .21)], 'metal', .8, 8)
    for a in (.0, 2 * pi / 3, 4 * pi / 3): o = leaf([V((S(a) * .125, -.072, C(a) * .125)), V((S(a + .10) * .20, -.060, C(a + .10) * .20)), V((S(a + .32) * .285, -.045, C(a + .32) * .285))], [.028, .030, 0], .2, (0, -1, 0), 0, 'mark', .4); o.data.transform(SH_); o.data.update()
def post(bone, top, r0, fin, zl=.08):
    U.use('base', bone); a = H[bone]; pole(a - V((0, 0, .10)), top, r0, r0 * .72, 'wood', 6, 1., (.012, .014, 0)); lash(a + V((0, 0, zl)), a + V((0, 0, zl + .16)), r0 * 1.15, 2, 'own', .6, .03)
    leaf([top - V((0, 0, .04)), top + V((0, 0, .07)), top + V((0, 0, .36 * fin))], [.030, .075 * fin, 0], .3, (1, 0, 0), 0, 'metal', .9)
    for d in (-1, 1): detail(claw(top, (0, d, -.05), .17 * fin, .030, (1, 0, 0), (0, 0, 1), 'metal', .6, .8))
BT = V((PX, -1.10, 3.05)); post('pole', BT, .048, 1.); BB = H['banner']
U.use('base', 'banner'); yd = lambda u: -1.10 + u
T(tube([(PX, -1.18, 2.94), (PX, -.02, 2.96)], [.030, .022], 6, 2), 'wood', .8)
def ban(u, v): f = abs(((u * 3) % 1) * 2 - 1) if u < 1 else 1.; return V((PX + .045 * S(u * 7 + v * 1.5) * v, -1.08 + 1.02 * u + .06 * v * v, 2.94 - v * (.86 + .26 * (1 - f) - .10 * u)))
o = keep(sheet(ban, 6, 4, .012, 'team', 'team', 1.5, 45, ref=(-3, -.5, 2.4)), 9); o['freev'] = [f ** 1.6 for f in o['freev']]; BAN[1] = o
for y in (-1.0, -.55, -.12): detail(T(ball(.030, (PX, y, 2.945), (1.4, .8, 1.2), 5, 4, 0), 'metal', .4))
post('pole2', V((-PX, 1.02, 1.98)),   .040, .9, .56); U.use('base', 'pole2')
for y, L, w in ((1.05, .36, .05), (1.09, .28, .045)): b = V((-PX - .01, y, 1.92)); keep(leaf([b, b + V((-.01, .12, -.05)), b + V((-.03, L * .7, -.16)), b + V((0, L, -.34))], [.02, w, w * 1.2, 0], .14, (1, 0, 0), 6, 'team', .9, 40), 2)
# ------------------------------------------------------------------ the winch orc
B = V((.35, 1.75, 0)); q = lambda x, y, z: B + V((x, y, z)); wb = lambda n: H['w_' + n]
ty = lambda z, rx, yf, yb, k=0., y=0.: kr(q(0, y, z), rx, yf, yb, k, 14, 0, 2.3)
U.use('base', 'w_chest'); o = T(loft([ty(.86, .21, .17, .17), ty(.95, .255, .235, .19, .01), ty(1.07, .265, .27, .19, .015), ty(1.20, .27, .22, .20, .02), ty(1.34, .335, .22, .22, .025), ty(1.45, .315, .18, .21, .01), ty(1.54, .20, .12, .16)], smooth=46), 'skin', 1.3)
U.soft(o, lambda c: {'w_hips': 1 - sm(.98, 1.18, c.z), 'w_chest': sm(.98, 1.18, c.z)}); f = on_parts([o])
for s in (-1, 1): X = lambda x: B.x + s * x; leaf([(X(.01), f(X(.01), 1.33) - .004, 1.33), (X(.12), f(X(.12), 1.275) - .004, 1.275), (X(.24), f(X(.24), 1.33) - .004, 1.33)], [.004, .013, .001], .4, (0, -1, 0), 0, 'ink', 0)
leaf([(B.x - .05, f(B.x - .05, 1.10) - .003, 1.10), (B.x, f(B.x, 1.085) - .003, 1.085), (B.x + .05, f(B.x + .05, 1.10) - .003, 1.10)], [.001, .008, .001], .4, (0, -1, 0), 0, 'ink', 0)
T(loft([ty(1.44, .19, .15, .17), ty(1.60, .13, .13, .13, 0, -.03)]), 'skin', .8); strap([(B.x - .28, B.y - .10, 1.50), (B.x - .15, f(B.x - .15, 1.36) - .012, 1.36), (B.x + .08, f(B.x + .08, 1.17) - .014, 1.17), (B.x + .23, B.y - .12, .99)], .042, 'leather', (0, -1, .2), .35, .8); strap([(B.x - .27, B.y + .12, 1.52), (B.x - .17, B.y + .215, 1.43), (B.x - .02, B.y + .245, 1.29), (B.x + .12, B.y + .225, 1.15), (B.x + .23, B.y + .16, 1.02)], .042, 'leather', (0, 1, .2), .35, .8)
U.use('base', 'w_hips'); T(loft([ty(.855, .25, .20, .19), ty(.865, .275, .235, .205), ty(.955, .280, .255, .205), ty(.965, .25, .22, .19)], smooth=30), 'leather', 1.); T(ball(.080, q(0, -.250, .905), (1.1, .4, 1), 8, 5, 0), 'metal', .8)
def apron(u, v): a = u * 2 * pi; n = 8; ff = abs(((u * n) % 1) * 2 - 1); r = mix(1., 1.30, v); return q(S(a) * .262 * r, -C(a) * (.215 if C(a) > 0 else .195) * r, .885 - v * (.30 + .12 * (1 - ff) + .10 * max(0, C(a)) ** 3))
o = keep(sheet(apron, 16, 2, .012, 'team', 'lining', 1.3, 45, True), 2.4); U.soft(o, lambda c: (lambda t, k: {'w_hips': 1 - t, 'w_thigh_L': t * k, 'w_thigh_R': t * (1 - k)})(sm(.86, .55, c.z) * .75, clamp(.5 + (c.x - B.x) / .3)))
for s, sd in SIDES:
    a, k, an = wb('thigh' + sd), wb('shin' + sd), wb('ft' + sd)
    U.use('base', 'w_thigh' + sd); spar([(a + V((0, 0, .04)), .11, .12, .13), (a.lerp(k, .30), .125, .145, .130), (a.lerp(k, .85), .092, .105, .095), (k - V((0, 0, .03)), .075, .085, .08)], 'ownD', (0, -1, 0), WEDGE, 1.1)
    U.use('base', 'w_shin' + sd); spar([(k + V((0, 0, .04)), .07, .08, .075), (k - V((0, 0, .06)), .092, .088, .105), (k.lerp(an, .65), .078, .078, .080), (an, .07, .075, .075)], 'leather', (0, -1, 0), WEDGE, 1.1); n1 = len(F.new); tuft_ring(k - V((0, 0, .06)), 7, .075, .055, .035, 'fur', .13, 0, .02, 0); detail(F.new[n1:])
    U.use('base', 'w_ft' + sd); b = V((an.x, an.y, 0)); X = V((1, 0, 0)); D = V((s * .15, -1, 0)).normalized(); rs = []
    for d, w_, hh in ((-.10, .05, .08), (-.07, .078, .14), (.04, .086, .13), (.15, .105, .08), (.22, .085, .04)): c = b + D * d; rs.append([c - X * w_, c - X * w_ * .85 + V((0, 0, hh * .6)), c + V((0, 0, hh)), c + X * w_ * .85 + V((0, 0, hh * .6)), c + X * w_, c])
    T(loft(rs, smooth=35), 'leather', 1.1)
    for i in (-1, 0, 1): detail(claw(b + D * .195 + X * i * .066 + V((0, 0, .04)), D + X * i * .2 + V((0, 0, .1)), .12, .028, (1, 0, 0), (0, 0, -1), 'bone', .4, .6))
    sh, el, hn = wb('arm' + sd), wb('fore' + sd), wb('hand' + sd)
    U.use('base', 'w_arm' + sd); spar([(sh + V((-s * .08, 0, .10)), .06, .07, .07), (sh + V((0, 0, .04)), .135, .145, .145), (sh + V((s * .012, 0, -.08)), .125, .145, .135), (sh.lerp(el, .65), .095, .118, .105), (el, .070, .078, .080)], 'skin', (0, -1, 0), WEDGE, 1.2)
    U.use('base', 'w_fore' + sd); spar([(el + V((0, 0, .04)), .055, .065, .065), (el - V((0, 0, .05)), .094, .098, .102), (el.lerp(hn, .6), .082, .086, .086), (hn + V((0, 0, .04)), .058, .058, .058)], 'skin', (0, -1, 0), WEDGE, 1.1); hoop(el.lerp(hn, .55), (.092, 0, 0), (0, .096, 0), .065, .012, 9, 'leather' if s > 0 else 'metal', .8)
    U.use('base', 'w_hand' + sd); fist(grip_frame(hn + V((0, -.01, -.045)), (1, 0, 0), el + V((0, .02, 0))), s, 'skin', 1.65, .026, 3)
U.use('base', 'w_arm_L'); sh = wb('arm_L'); pauldron(sh, 1, .24, .17, -.08, .13, 'iron', tz=-.085, nu=6, nv=3); fn = pauldron(sh, 1, .30, .19, .04, .14, 'field', tz=-.005, nu=6, nv=4, spine=True)
for u, v, L in ((.5, .50, .30), (.20, .70, .19), (.82, .70, .19)): p = fn(u, v); T(tube([p - V((.02, 0, .01)), p + V((.05, 0, L * .55)), p + V((.02, .02, L))], [.040, .030, 0], 5, 4, smooth=25), 'bone', .8)
HO = Matrix.Translation(wb('head') + V((0, -.045, .085))) @ Matrix.Scale(1.28, 4); n1 = len(F.new); orc_head(U, HO, 'w_head', 'w_head', tusk=1.25, wide=1.06, ears=.9)
for o in F.new[n1:]:
    if sum(len(q.vertices) - 2 for q in o.data.polygons) < 26: detail(o)
# his hood: the clan's cloth tied over the skull, two ends behind
U.use('base', 'w_head'); hd = lambda x, y, z: HO @ V((x, y, z))
def hood(u, v): a = u * 2 * pi; r = [1.05, 1.03, .92, .66, .02]; zz = [.040, .070, .112, .142, .152]; j = v * 4; i = min(3, int(j)); k = mix(r[i], r[i + 1], j - i); z = mix(zz[i], zz[i + 1], j - i) - .045 * (1 - C(a)) * .5 * (1 - v) + .012 * abs(S(a * 4)) * (1 - v); return hd(S(a) * .130 * k, -C(a) * (.120 if C(a) > 0 else .142) * k + .018 * v, z)
keep(sheet(hood, 12, 4, .012, 'field', 'ink', 1.1, 38, True), 2)
for x, L in ((.02, .26), (-.035, .20)): b = hd(x, .140, .02); leaf([b, b + V((x, L * .6, .01)), b + V((x * 3, L * 1.4, -.09))], [.018, .055, .030], .25, (1, 0, .3), 5, 'team', .9, 30)
# ------------------------------------------------------------------ worn
U.use('W_0', 'body')
for p, d in (((-.76, -.50, 1.42), (-.9, -.4, .3)), ((.45, .40, 1.05), (.6, -.7, .5))):
    p, d = V(p), V(d).normalized(); T(tube([p - d * .03, p + d * .36], [.011, .011], 5, 2), 'leather', .6)
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .23, p + d * .28, p + d * .38], [.004, .034, .026], .12, n, 0, 'mark', .5)
leaf([SP(-.03, -.10, .182), SP(-.075, -.17, .150), SP(-.04, -.24, .135), SP(-.085, -.33, .070)], [.014, .012, .010, 0], .5, SZ, 0, 'ink', 0)
U.use('W_0', 'arm'); hoop(ap(.05, 1.0), (.112, 0, 0), (0, .112, 0), .055, .014, 9, 'mark', .8)
# ------------------------------------------------------------------ its own fire: what the hearth sends up
U.use('E_Fire_0', 'body')
for x, y, L in ((-.22, .60, .34), (.20, .66, .38), (-.30, .74, .26), (.31, .50, .28)): flame((x, y, 1.14), (x * .5, .10, 1), (x, .4, .2), L, .085, (.3, -1, 0))
# ------------------------------------------------------------------ kits
def side(p, s): return Matrix(((0, -s, 0, p[0]), (s, 0, 0, p[1]), (0, 0, 1, p[2]), (0, 0, 0, 1)))
k3 = lambda k: Matrix.Diagonal((k, 1, k, 1))
U.kit(crest={'at': SP(0, .02, .07), 'k': 1.85, 'rot': (-.20, 0, 0), 'bone': 'body'},
      shoulders=[{'at': (s * .80, -.92, 2.14), 's': s, 'k': 1.5, 'bone': 'body'} for s in (-1, 1)] + [{'at': (s * .70, 1.20, 1.55), 's': s, 'k': 1.4, 'bone': 'body', 'first': False} for s in (-1, 1)],
      weapon={'M': Matrix.Translation(ap(-.10, .12)) @ Matrix.Diagonal((3.6, 2.6, 1.0, 1)), 'bone': 'arm', 'blade': False},
      sign=[{'M': side((s * .80, .58, .98), s) @ k3(.72), 'bone': 'rag' + sd, 'on': [RAG[s]]} for s, sd in SIDES] + [{'M': side((PX, -.58, 2.44), s) @ k3(1.0), 'bone': 'banner', 'on': [BAN[1]]} for s in (-1, 1)],
      rim={'bone': 'body', 'points': [(V((s * x, y, z)), (s * a, b, c), 1.9) for s in (-1, 1) for x, y, z, a, b, c in ((.62, -1.10, 2.35, 1, -.3, .3), (.45, -1.30, 2.80, .7, -.5, .4))]},
      back={'at': (0, .70, 1.42), 'k': 1.20, 'bone': 'body'}, feet={'k': (2.3, 2.9, 1.7), 'at': (0, .1, 0)})
for os_ in F.groups.values():
    for o in os_:
        if o['bone'][:3] == 'rag' and o not in RAG.values(): move(o, (.012 if o['bone'][-1] == 'L' else -.012, 0, 0))
ntri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
for o in F.groups['base']:      # what a battle can't see
    if o['bone'] in ('gob_head', 'w_chest', 'tip', 'arm') and ntri(o) < 30 and not o.get('keep') or o['bone'] == 'body' and ntri(o) == 28: detail(o)
keep_kits(2.6, False); U.finish(actions=[(n, U.old['act_' + n] if n != 'die' else tucked(U.old['act_die'], 'load'), n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die')])
