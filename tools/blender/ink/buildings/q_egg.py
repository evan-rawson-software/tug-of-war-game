"""The Golden Egg, Ink Legend: the last egg of the great dragons, a bud of golden scales as high as a house, kept in the ribs of the mother who died on it. It is about to go: the scales are split, the element blows out at its shoulder,
and through the crack a single eye looks out (Unique, built as Gold; q_egg_open.py is the same egg after round 4)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from q_egg_parts import *
U = InkBuilding('q_egg', shape=['#', '#'], tier=2, element='Fire', ground='stone'); setup(U)
U.door = V((-.32, -.80, 0)); U.guard = 0; U.door_r = .10
m, drop = hoard_(5, spots=COINS)
body = shell_(-1.35, rad(12), m=5); body2 = T(loft([[E(2 * pi * i / 18, mix(rad(12), 1.42, j / 5), -.012) for i in range(18)] for j in range(6)], (False, True), 50), 'el', 0); body2['freev'] = [.35 + .35 * clamp((v.co.z - 1.2) / .7) for v in body2.data.vertices]
# ------------------------------------------------------------------ the scales; none where the eye looks out and where it has blown
EA, EF = rad(-12), rad(34); BA, BF = rad(72), rad(60)
SC = []
for i, (f, n, h) in enumerate(ROWS):
    for j in range(n):
        a = 2 * pi * (j + .5 * h) / n + .10; a = (a + pi) % (2 * pi) - pi; f0 = rad(f); f1 = min(rad(f + LEN), rad(88)); fm = rad(f + LEN * .55); w = pi * rr(rad(f + 9)) / n * 1.12
        d = math.hypot((a - EA) * C(fm) * .57, (fm - EF) * .98); db = math.hypot(((a - BA)) * C(fm) * .57, (fm - BF) * .98)
        dt = math.hypot((a - EA) * C(f1) * .5 / .30, (f1 - EF) * .98 / .27)
        if dt < 1: f1 -= rad(12)
        lift = .055 if abs(f1 - rad(2) - SASH(a)) < SW * 1.05 else .125 if f < 50 else .085
        if d < .27 or db < .17 or sash_covers(a, f0, f1): continue
        lost = (i, j) in ((4, 5), (3, 5), (5, 3)); U.use('whole' if lost else 'base')
        SC += keep(scale(a, f0, f1, w, 'metal', lift, tip=.05 * (-1) ** j, inlay='field' if f == 15 or f == 55 and j % 2 else None), 1.4)
        if lost: U.use('worn'); scale(a, f0, mix(f0, f1, .55), w, 'metal', .07, tip=-.1)
U.use('base')
under_sash(SC); g = on_egg(SC + [body, body2])
# ------------------------------------------------------------------ the eye in the crack
def loop(q, off): return [E(EA + rad(x), EF + rad(z), off) for x, z in q]
HOLE = [(-33, 3), (-22, 9), (-20, 17), (-7, 13), (3, 21), (8, 14), (24, 13), (27, 4), (34, -3), (21, -7), (17, -15), (5, -11), (-6, -17), (-13, -10), (-25, -9)]
nE = EN(EA, EF)
raw(loop(HOLE, .012) + [E(EA, EF, .012)], [(i, (i + 1) % 15, 15) for i in range(15)], 'ink', 0., 0., nE)
LID = [(x * .84, z * .80) for x, z in HOLE]; raw(loop(LID, .018) + [E(EA, EF, .030)], [(i, (i + 1) % 15, 15) for i in range(15)], 'own', 0., .3, nE)
rs = []
for i, (x, z) in enumerate(HOLE):       # the shell's broken edge
    p = E(EA + rad(x), EF + rad(z), .0); o = (p - E(EA, EF, 0)); o = (o - nE * o.dot(nE)).normalized(); nn = EN(EA + rad(x), EF + rad(z)); rs.append([p + o * .055 + nn * .020, p + nn * (.085 if i % 2 else .062) + o * .02, p - o * .006 + nn * .03, p - nn * .02])
keep(T(loft(rs, closed=True, smooth=0), 'metal', 1.1), 2.5)
e_ = lambda x, z, o: E(EA + rad(x * 1.14), EF + rad(z * 1.16), o + .012)
AL = [(-24, 5.5), (-12, 9.0), (2, 7.5), (16, 1.5), (24, -5.5), (12, -8.5), (-3, -8.0), (-16, -2.5)]
raw([e_(x * 1.14, z * 1.25, .034) for x, z in AL], [tuple(range(8))], 'ink', 0., 0., nE); keep(raw([e_(x, z, .042) for x, z in AL] + [e_(0, 0, .052)], [(i, (i + 1) % 8, 8) for i in range(8)], 'el', 0., [.0, .25, .3, .25, 0, .25, .3, .25, 1.6], nE), 9)
keep(raw([e_(x * .62 + .3, z * .74, .050) for x, z in AL] + [e_(0, 0, .058)], [(i, (i + 1) % 8, 8) for i in range(8)], 'glow', 0., [.0, .3, .4, .3, 0, .3, .4, .3, 1.], nE), 9)
keep(leaf([e_(3, 9.5, .056), e_(.5, 0, .064), e_(-2, -9.5, .056)], [0, .026, 0], .3, nE, 0, 'ink', 0), 9)
keep(leaf([e_(-31, 6, .040), e_(-14, 13, .070), e_(3, 11.5, .075), e_(20, 3, .062), e_(30, -7, .035)], [.008, .034, .040, .032, 0], .7, nE + UP * .5, 0, 'ownD', .8, 0), 4)
keep(leaf([e_(-20, -6, .040), e_(-4, -12.5, .055), e_(12, -12, .050), e_(26, -7, .03)], [0, .020, .022, 0], .7, nE, 0, 'ownD', .6, 0), 3)
raw([e_(x, z, .066) for x, z in ((7, 4), (11, 3), (10, .5), (6.5, 1.5))], [(0, 1, 2, 3)], 'mark', 0., 0., nE)
# ------------------------------------------------------------------ the sash
fn, SB = band(-1, 1)
# ------------------------------------------------------------------ cracks: from the eye all round it
for pts, w in (([(-14, 46), (-4, 54, 1.), (-20, 59, .8), (4, 70, .9), (40, 70)] , .017), ([(-42, 40), (-60, 33, 1.), (-70, 46, .7), (-104, 41, 1.), (-112, 52, .6), (-150, 44, .7), (-176, 50)], .026),
               ([(98, 54), (124, 47, 1.), (132, 58, .6), (170, 47, .9), (182, 36, .5), (206, 40)], .017)): rift(g, pts, w)
# ------------------------------------------------------------------ where it has blown: a black hole with the element in it
hb = [E(BA + rad(q * 34 * k), BF + rad(z * 12 * k), .02) for q, z, k in [(S(t), C(t), 1 + .28 * (i % 2)) for i, t in enumerate([2 * pi * i / 10 for i in range(10)])]]; nB = EN(BA, BF)
raw(hb, [tuple(range(10))], 'ink', 0., 0., nB); raw([p.lerp(E(BA, BF, .02), .32) + nB * .012 for p in hb], [tuple(range(10))], 'glow', 0., .9, nB)
for i, p in enumerate(hb):
    if i % 2: o = (p - E(BA, BF, .02)).normalized(); keep(leaf([p - o * .05 - nB * .02, p + o * .01 + nB * .05, p + o * .03 + nB * .13], [.060, .055, 0], .45, o + nB * .3, 0, 'metal', .8), 2)
TP = bones(); MS = mother(place((-.06, -.56, .16), .90, (.12, 0, .05)))
sword((-.40, -.46, .08), (-.12, -.05, 1), .60, nrm=(.3, -1, .2)) 
U.use('worn'); hole(lambda t, v: (fn(t, v), EN(t * 2 * pi, SASH(t * 2 * pi))), .10, .5, .035, .22, False); hole(lambda t, v: (fn(t, v), EN(t * 2 * pi, SASH(t * 2 * pi))), .62, .4, .03, .25, False)
for a, f in ((rad(38), rad(-12)), (rad(200), rad(24)), (rad(-75), rad(26))): arrow(E(a, f, .13), EN(a, f), (0, 0, .4))
U.use('base')
SG = [{'M': frame(fn((a / (2 * pi)) % 1, .5), E(a, SASH(a) + .1) - E(a, SASH(a) - .1), EN(a, SASH(a))) @ Matrix.Diagonal((.46, .46, .46, 1)), 'on': [SB[0]]} for a in (rad(16), rad(165))]
TOP = E0(0, pi / 2)
U.kit(beacons={'M': frame(E(BA, BF, .02), nB * .35 + UP, (0, -1, 0)) @ Matrix.Diagonal((.74, .74, .74, 1))}, embers=[], ridges=[{'pts': [TP[i] for i in q], 'k': .46, 'yaw': 1.57} for q in ((0, 1, 2), (4, 5, 6))], horns=[{'at': (-.06 + s * .15, -.62, .30), 's': s, 'k': .62} for s in (-1, 1)], no_feet=[(-.06, -.95)], spires={'at': TOP - UP * .30, 'r': .24, 'k': .52}, sign=SG)
home(U); small(.09); standard(U); weigh(12)
U.finish(light=2300)
