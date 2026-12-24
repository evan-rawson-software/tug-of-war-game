"""The gold mine beside each base, Ink Legend: a crooked hill with a black mouth full of light. It belongs to no house but flies its owner's colours.
It shows its level (0 to 8) by its groups: parts in `lvN` are there from level N on, those in `to0` only at level 0 (godot/battle_ui/gold_mine.gd leaves out the rest), and one gold stud on the gable for each level:
  0 boarded up, dark, the cart empty     1 the boards gone, light in the tunnel, the first ore     2 a vein of gold in the rock     3 a full cart, sacks and a heap     4 the hoist
  5 a second cart, a second vein         6 gold on the gate and a second lantern                   7 great nuggets breaking out of the hilltop                         8 the hoist roofed in the owner's colour, a chest
1 m = 1 board tile, its foot on the ground, front toward -Y. MINE_LV=n builds only what level n has (with INK_QUICK, to look at one level)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_commanders import *
U = InkBuilding('gold_mine', plinth=False, shape=['###', '###', '###'], tier=2, element='Light'); U.use('base'); U.door = V((9, 9, 0)); U.base_z = 0.
U.palette(own=('#b7a78c', '#75675c', '#2b2329'), ownD=('#86797a', '#544a55', '#211b26'), stone=('#cbbfae', '#8b7d76', '#3a3036'), skin=('#ffb648', '#ffb648', '#f09a34'), skinD=('#b2622a', '#b2622a', '#8a4522'), leaf=('#86a83e', '#4f7534', '#223726'))
FY = -.52; rg = random.Random(3); TT = V((.30, .55, 2.28))
def crag(b, d, L, w, t, seed, slot='own', nrm=(0, -1, .2), top=.35, ink=1.3): return slab(b, d, L, w, t, nrm, seed, slot, ink, top=top, jag=.16)
def nug(p, r, seed, slot='metal', ink=.7): return T(rock(r, p, (1.15, 1., .85), seed, 6), slot, ink)
def heap(c, rx, ry, h, n, seed, r=(.05, .085)):
    """A pile of nuggets: one faceted mound with a few big pieces on it."""
    q = random.Random(seed); c = V(c); T(loft([[c + V((rx * k * C(2 * pi * i / 9) * q.uniform(.88, 1.1), ry * k * S(2 * pi * i / 9) * q.uniform(.88, 1.1), z * h + q.uniform(-.1, .1) * h * (0 < z < 1))) for i in range(9)] for k, z in ((1., 0), (.70, .55), (.25, 1.))], (False, True), 0), 'metal', .9)
    for i in range(n): a = q.uniform(0, 6.3); k = math.sqrt(q.random()) * .72; nug(c + V((rx * k * C(a), ry * k * S(a), h * (1 - k * .9) + .01)), q.uniform(*r), seed * 10 + i)
def cart(x, y, yaw):
    """A tub like a wedge on four wheels, painted in the owner's colour."""
    with within(TR((x, y, 0), 0, 0, yaw)):
        q = lambda w, l, z: [V((sx * w, sy * l, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        T(loft([q(.17, .25, .15), q(.185, .275, .20)], (True, True), 0), 'iron', .8); keep(T(loft([q(.15, .22, .20), q(.235, .325, .44)], (True, True), 0), 'field', 1.4, back=('ink', lambda p: p.normal.z > .8)), 2)
        T(loft([[V((sx * (.235 + o), sy * (.325 + o), z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for o, z in ((-.03, .425), (.012, .42), (.022, .455), (-.02, .465))], closed=True, smooth=0), 'iron', .8)
        for s in (-1, 1):
            for sy in (-1, 1): leaf([(s * .155, sy * .225, .20), (s * .242, sy * .332, .43)], [.022, .026], .5, (s, sy, .2), 0, 'iron', .6); lathe_s((s * .20, sy * .17, .095), s, .098, .04)
            leaf([(s * .158, 0, .205), (s * .240, 0, .435)], [.020, .024], .5, (s, 0, .2), 0, 'iron', .5)
def lathe_s(c, s, r, w):
    """A wheel on an axle along x: a rim with a black hollow and a hub."""
    c = V(c); R_ = lambda x, k: [c + V((s * x, r * k * C(2 * pi * i / 9), r * k * S(2 * pi * i / 9))) for i in range(9)]; T(loft([R_(-w * .5, .9), R_(-w * .5, 1.), R_(w * .5, 1.), R_(w * .5, .72), R_(w * .1, .70)], (True, True), 25), 'iron', .7, back=('ink', lambda p: len(p.vertices) > 4 and p.normal.x * s > .5)); detail(T(ball(r * .30, c + V((s * w * .4, 0, 0)), 1, 6, 4), 'steel', .4))
def timber(a, b, w, seed=0, slot='wood', ink=1.1, w2=None, group=None):
    """A squared trunk with an axe-cut arris, a little crooked."""
    a, b = V(a), V(b); d = b - a; M = frame(a, d, (0, -1, .1)); q = random.Random(seed); L = d.length; w2 = w2 or w * .9; m = V((q.uniform(-1, 1), q.uniform(-1, 1), 0)) * w * .18
    return T(loft([[M @ (V((x * k, y * k, z)) + (m if 0 < z < L else V())) for x, y in ((-.5, -.42), (0, -.62), (.5, -.42), (.5, .5), (-.5, .5))] for z, k in ((0, w), (L * .5, (w + w2) / 2), (L, w2))], (True, True), 0), slot, ink)
def lantern(p, lit):
    p = V(p); lathe_(p + UP * -.09, [(.055, 0), (.065, .012), (.05, .03)], 6, 'iron', .6); lathe_(p + UP * .065, [(.075, 0), (.045, .035), (.012, .075)], 6, 'iron', .7)
    for i in range(4): a = pi / 4 + i * pi / 2; d = V((C(a), S(a), 0)) * .048; detail(T(tube([p + d - UP * .07, p + d + UP * .07], [.008, .008], 4, 2), 'iron', .3))
    T(loft([ring(p + UP * z, r, None, 6) for z, r in ((-.065, .030), (0, .036), (.065, .026))], (True, True), 0), 'ink', .4); g = F.g; F.g = lit; T(loft([ring(p + UP * z, r, None, 6) for z, r in ((-.062, .036), (0, .044), (.062, .032))], (True, True), 0), 'glow', .5); F.g = g
def pick(b, d, x):
    b, d = V(b), V(d).normalized(); X = V(x).normalized(); T(tube([b, b + d * .54], [.020, .022], 5, 2), 'wood', .6); c = b + d * .50; keep(leaf([c - X * .22 - d * .09, c - X * .10, c, c + X * .10, c + X * .22 - d * .09], [0, .026, .034, .026, 0], .8, d.cross(X), 0, 'steel', .8), 1.6)
# ------------------------------------------------------------------ the hill: cut crags stepping up to a crooked peak
keep(blk((0, .40, 0), .98, .62, ((0, 1.12, 1.10), (.40, 1.02, 1.02), (.80, .84, .86), (1.16, .60, .62), (1.24, .46, .5)), 'own', 1.7, .42, .10, 5), 2)
for x, y, z, dx, dy, L, w, t, sl, q in ((-.42, .72, .0, .10, -.02, 1.98, .34, .26, 'own', 1), (-.02, .92, .0, .03, .0, 1.62, .34, .22, 'ownD', 2), (.66, .84, .0, .06, -.02, 1.42, .34, .24, 'ownD', 3), (-.95, .46, .0, .04, .0, 1.04, .30, .34, 'ownD', 4), (1.02, .44, .0, -.03, .0, 1.12, .29, .34, 'own', 5),
    (-.72, -.12, .0, .10, .05, .84, .25, .26, 'own', 6), (.74, -.10, .0, -.10, .05, .90, .25, .26, 'ownD', 7), (-1.22, .06, .0, .0, .06, .42, .17, .19, 'own', 8), (1.24, .02, .0, .0, .06, .46, .16, .20, 'ownD', 9), (-.18, .24, .86, -.04, .06, .62, .30, .24, 'ownD', 10), (.30, .26, .84, .05, .08, .44, .30, .22, 'own', 11), (-1.18, .92, 0, 0, 0, .50, .20, .2, 'own', 12), (1.10, .98, 0, 0, 0, .55, .22, .2, 'own', 13)):
    keep(crag((x, y, z - .02), (dx, dy, 1), L, w, t, 60 + q, sl, (0, -1, 0), .42, 1.4), 1.8)
HILL = Surf(F.groups['base'][:])
for x, y, z, r, q in ((-.95, .42, 1.00, .24, 1), (1.0, .42, 1.06, .23, 2), (-.70, -.06, .82, .19, 3), (.70, -.04, .87, .18, 4), (.66, .78, 1.38, .22, 5), (-1.20, .08, .42, .13, 6)): T(ball(1., (x, y, z), (r, r * .82, r * .36), 7, 4, 0), 'leaf', .9)
for x, y, L, a in ((-1.36, -.10, .17, -1.4), (1.38, -.14, .16, 1.2), (-.92, -.42, .15, -.8), (1.02, -.42, .17, .6), (-.88, .22, .15, -.6), (.98, .24, .15, .7), (-1.30, .72, .16, -1.8), (1.36, .62, .15, 1.8), (.30, 1.18, .16, 3.0), (-.50, 1.10, .16, 2.8)):
    z = 1.02 if abs(y - .23) < .02 else 0.
    for j in (-1, 0, 1): d = polar(a + j * .8); b = V((x, y, z)); leaf([b, b + d * L * .35 + UP * L * .7, b + d * L * .8 + UP * L * (1.3 if j == 0 else .85)], [.018, .036, 0], .3, d * .6 + UP * .8, 0, 'leaf', .6)
for x, y, r, q in ((-.56, -.76, .075, 1), (.52, -.86, .06, 2), (-1.32, .36, .10, 3), (1.32, .30, .09, 4), (.98, -.60, .07, 5), (-.44, -1.24, .05, 6), (.40, -1.30, .055, 7), (-1.12, -.52, .06, 8)): T(rock(r, (x, y, r * .5), (1.1, 1, .8), 40 + q, 7), 'own' if q % 2 else 'ownD', .8)
for P in ([(-.52, 0, 1.55), (-.42, 0, 1.34), (-.50, 0, 1.20)], [(1.02, 0, .86), (.94, 0, .70), (1.04, 0, .52), (.98, 0, .38)], [(-1.0, 0, .84), (-.92, 0, .66), (-1.0, 0, .5)]): HILL.line(P, [.003, .012, .010, 0][-len(P):], 'ink')
for P in ([(.0, 1, 1.30), (.10, 1, 1.0), (-.02, 1, .7), (.08, 1, .4)], [(.72, 1, 1.1), (.62, 1, .8), (.74, 1, .5)], [(-.52, 1, 1.5), (-.40, 1, 1.1), (-.50, 1, .8)]): HILL.line(P, [.003, .014, .012, 0][-len(P):], 'ink', (0, -1, 0))
# ------------------------------------------------------------------ the mouth: a pointed gate of trunks, a plank hood like a blade over it
T(loft([[V((x * k, y, z)) for x, y in ((-.42, FY), (.42, FY), (.42, .1), (-.42, .1))] for z, k in ((0, 1.), (.70, .92), (1.06, .25))], (True, True), 0), 'ink', .8)
for s in (-1, 1):
    timber((s * .50, FY - .03, 0), (s * .40, FY - .03, .92), .185, 10 + s, 'wood', 1.4); timber((s * .47, FY + .24, 0), (s * .38, FY + .24, .90), .14, 14 + s, 'wood', 1.)
    timber((s * .62, FY - .05, .72), (s * -.16, FY - .05, 1.36), .135, 18 + s, 'wood', 1.2, .10)        # the trunks of the gable, crossed over its top
    blk((s * .52, FY - .04, 0), .16, .15, ((0, 1.05, 1.05), (.10, 1, 1), (.16, .8, .8)), 'stone', 1., .3, .08, 22 + s); T(loft([[V((s * .452 + x, FY - .03 + y, z)) for x, y in ((-.115, -.13), (0, -.155), (.115, -.13), (.11, .1), (-.11, .1))] for z in (.42, .49)], (True, True), 0), 'iron', .7)
    for z in (.22, .50, .72): timber((s * .47, FY - .0, z), (s * .455, FY + .30, z), .13, 26 + s, 'wood', .6)
HR = hroof(0, FY - .24, FY + .42, .72, 1.27, .74, ov=.04, prow=(.13, .0), rise=(.12, .0), ink=1.4, pal='wood', nt=3, th=.03)
for s in (-1, 1):
    tiles(HR(s), [(.14, .06), (.38, .10), (.62, .05), (.86, .12)], .008, .80); tiles(HR(s), [(.26, .52), (.74, .45)], .006, .3)
    BA = [HR.P(s, .0, v) + V((0, -.012, -.02)) for v in (0, .33, .66, 1.04)]; leaf(BA, [.058, .056, .056, .062], .45, (0, -1, 0), 0, 'wood', 1., 20)       # the board the studs go on
timber((-.46, FY - .10, .80), (.46, FY - .10, .80), .115, 31, 'wood', 1.1)
PO = V((-.98, .46, .80)); T(tube([PO, PO + V((.01, .0, .55)), PO + V((-.02, .01, 1.12))], [.034, .028, .020], 6, 4), 'wood', .8); finial(PO + V((-.02, .01, 1.10)), .13, .022, 1); keep(pennant(PO + V((-.02, .01, .98)), .62, .125, (-.75, -.45, 0), .08, .06, 12, ink=1.2) or F.new[-1], 2)
# ------------------------------------------------------------------ rails, the cart, a buffer
for k in range(6): y = FY + .04 - k * .19; timber((-.27 + .012 * (k % 3), y, .015), (.27, y + .012 * (k % 2), .015), .085, 40 + k, 'wood', .6)
for s in (-1, 1): T(loft([[V((s * .17 + x, y, z)) for x, z in ((-.022, .045), (.022, .045), (.014, .088), (-.014, .088))] for y in (FY + .30, -1.40)], (True, True), 0), 'steel', .6); timber((s * .17, -1.40, 0), (s * .17, -1.40, .20), .08, 50 + s, 'wood', .7)
timber((-.26, -1.41, .14), (.26, -1.41, .14), .10, 52, 'wood', .9); cart(0, -1.02, 0)
# ------------------------------------------------------------------ the lamp post, picks, a barrel
timber((.86, -.74, 0), (.82, -.74, .92), .085, 55, 'wood', 1.); timber((.88, -.74, .78), (.54, -.74, .90), .055, 56, 'wood', .8); T(tube([(.60, -.74, .87), (.60, -.74, .74)], [.007, .007], 4, 2), 'iron', .3); lantern((.60, -.74, .63), 'lv1')
pick((.74, -.52, 0), (.10, .16, 1), (1, -.3, 0)); pick((-.72, -.56, 0), (-.06, .18, 1), (1, .35, 0))
BR = V((-1.02, -.66, 0)); lathe_(BR, [(.125, 0), (.165, .13), (.165, .21), (.130, .34)], 9, 'wood', 1.1, 0, 0); raw([BR + V((.105 * C(2 * pi * i / 9), .105 * S(2 * pi * i / 9), .345)) for i in range(9)], [tuple(range(9))], 'ink', 0, 0., UP)
for z, r in ((.07, .152), (.27, .152)): lathe_(BR + UP * z, [(r, 0), (r + .016, .008), (r + .014, .034), (r - .008, .042)], 9, 'iron', .5)
# ------------------------------------------------------------------ level 0: boarded up
U.use('to0')
for i, (a, b) in enumerate((((-.52, .24), (.50, .42)), ((-.48, .66), (.52, .46)), ((-.40, .78), (.36, .88)))):
    A, B = V((a[0], FY - .165, a[1])), V((b[0], FY - .165, b[1])); keep(leaf([A, A.lerp(B, .5) + UP * .01, B], [.072, .064, .074], .34, (0, -1, 0), 0, 'wood', 1.2), 2)
    for q in (.08, .92): c = A.lerp(B, q); T(ball(.022, c + V((0, -.026, 0)), 1, 5, 3, 0), 'iron', .4)
# ------------------------------------------------------------------ one gold stud on the gable for every level, left to right
for n in range(1, 9):
    U.use('lv%d' % n); i = n - 1; s = -1 if i < 4 else 1; v = (.93, .69, .45, .21)[i] if i < 4 else (.21, .45, .69, .93)[i - 4]; c = HR.P(s, 0, v) + V((0, -.048, -.018)); d = .062
    keep(T(loft([[c + V((x * d * k, y, z * d * k)) for x, z in ((0, 1.15), (1, 0), (0, -1.15), (-1, 0))] for y, k in ((.02, 1.), (-.012, 1.), (-.045, .18))], (False, True), 0), 'metal', .9), 3)
# ------------------------------------------------------------------ level 1: light in the tunnel, the first ore
U.use('lv1'); mo = lambda k, y: [V((x * k, y, z * k)) for x, z in ((-.40, .0), (.40, .0), (.36, .66), (.0, .88 * 1.02), (-.36, .66))]
for k, y, pl in ((.88, FY - .006, 'skinD'), (.64, FY - .012, 'skin'), (.38, FY - .018, 'glow')): raw(mo(k, y), [(0, 1, 2, 3, 4)], pl, 0, 1., V((0, -1, 0)))      # hard rings of light, darker outward
raw([V((x, y, .012)) for x, y in ((-.36, FY), (.36, FY), (.50, FY - .30), (-.50, FY - .30))], [(0, 1, 2, 3)], 'skinD', 0, .1, UP)
for i, (x, y, r) in enumerate(((-.08, -1.12, .075), (.08, -1.0, .085), (-.05, -.88, .07), (.07, -1.18, .06))): nug((x, y, .455), r, 100 + i)
# ------------------------------------------------------------------ level 2 and 5: veins of gold in the rock
def vein(P, w, nug_, seed, sx):
    d = V((-sx * .45, 1, -.12)); HILL.line(P, w, 'metal', d, .6, .012); q = random.Random(seed)
    for (x, y, z), r in nug_: p, n = HILL((x, y, z), d); T(rock(r, p + n * r * .15, (1.1, 1., 1.), seed + int(z * 100), 6), 'metal', .9)
U.use('lv2'); vein([(-.98, 0, .82), (-.86, 0, .70), (-.94, 0, .56), (-.76, 0, .46), (-.82, 0, .30), (-.70, 0, .16)], [.004, .034, .030, .042, .030, 0], (((-.88, 0, .68), .085), ((-.78, 0, .47), .115), ((-.80, 0, .28), .075), ((-.62, 0, .66), .075)), 110, -1)
U.use('lv5'); vein([(1.10, 0, .92), (.96, 0, .78), (1.04, 0, .62), (.84, 0, .52), (.90, 0, .36), (.74, 0, .22)], [.004, .036, .032, .044, .032, 0], (((.98, 0, .78), .095), ((.86, 0, .53), .12), ((.88, 0, .34), .08), ((.68, 0, .74), .08)), 140, 1)
cart(-.80, -1.08, .55); heap(V((-.80, -1.08, .43)), .20, .26, .13, 5, 14)
# ------------------------------------------------------------------ level 3: a full cart, sacks, a heap
U.use('lv3'); heap((0, -1.02, .435), .205, .29, .15, 7, 12); heap((.98, -1.16, 0), .23, .20, .15, 5, 13)
for x, y, s, a in ((.52, -1.04, 1.05, .2), (.70, -.98, .95, .9), (.62, -1.24, .85, 1.7)):
    c = V((x, y, 0)); lathe_(c, [(.07 * s, 0), (.125 * s, .045 * s), (.130 * s, .13 * s), (.080 * s, .215 * s), (.034 * s, .25 * s), (.070 * s, .31 * s)], 7, 'hide', 1., a, 0); lathe_(c + UP * .235 * s, [(.045 * s, 0), (.058 * s, .012), (.045 * s, .026)], 7, 'leather', .5, a)
# ------------------------------------------------------------------ level 4: the hoist
U.use('lv4')
for sx in (-1, 1):
    for sy in (-1, 1): keep(timber((TT.x + sx * .37, TT.y + sy * .33, 1.04), (TT.x + sx * .12, TT.y + sy * .11, TT.z), .095, 60 + sx + 2 * sy, 'wood', 1.2, .08), 2)
    a = lambda z, sy, sx=sx: V((TT.x + sx * mix(.37, .12, (z - 1.04) / 1.24), TT.y + sy * mix(.33, .11, (z - 1.04) / 1.24), z)); timber(a(1.36, -1), a(1.80, 1), .055, 70 + sx, 'wood', .7); timber(a(1.80, -1), a(1.80, 1), .06, 72 + sx, 'wood', .7)
for sy in (-1, 1): timber((TT.x - .22, TT.y + sy * .215, 1.80), (TT.x + .22, TT.y + sy * .215, 1.80), .06, 74 + sy, 'wood', .7)
blk((TT.x, TT.y, TT.z - .03), .23, .21, ((0, 1, 1), (.06, 1, 1)), 'wood', 1., .1, .02, 76)
WC = V((TT.x, TT.y - .245, 2.10)); keep(T(loft([[WC + V(((.205 + r) * C(2 * pi * i / 12), y, (.205 + r) * S(2 * pi * i / 12))) for r, y in ((-.028, 0), (0, -.030), (.028, 0), (0, .030))] for i in range(12)], closed=True, smooth=20), 'iron', 1.), 2)
for i in range(3): a = i * pi / 3 + .2; d = V((C(a), 0, S(a))); leaf([WC - d * .19, WC, WC + d * .19], [.013, .019, .013], .8, (0, -1, 0), 0, 'wood', .5)
T(tube([WC + V((0, -.06, 0)), WC + V((0, .16, 0))], [.034, .034], 6, 2), 'metal', .6); RX = WC + V((-.205, 0, 0)); T(tube([RX, V((RX.x, RX.y, 1.70))], [.013, .013], 4, 2), 'hide', .5)
lathe_((RX.x, RX.y, 1.50), [(.075, 0), (.108, .15), (.092, .152)], 8, 'wood', .9, 0, 0); lathe_((RX.x, RX.y, 1.60), [(.098, 0), (.112, .006), (.114, .03), (.100, .036)], 8, 'iron', .5); T(tube([(RX.x - .10, RX.y, 1.65), (RX.x, RX.y, 1.76), (RX.x + .10, RX.y, 1.65)], [.009] * 3, 4, 5), 'iron', .4)
for i, (x, y) in enumerate(((-.035, 0), (.04, .02), (.0, -.04))): nug((RX.x + x, RX.y + y, 1.66), .05, 130 + i, ink=.5)
# ------------------------------------------------------------------ level 6: gold on the gate, a second lantern
U.use('lv6')
for s in (-1, 1):
    for z, o in ((.20, .484), (.62, .432)): T(loft([[V((s * o + x * k, FY - .03 + y * k, z + dz)) for x, y in ((-.118, -.13), (0, -.165), (.118, -.13), (.112, .1), (-.112, .1))] for dz, k in ((-.045, .96), (-.03, 1.06), (.03, 1.06), (.045, .96))], (True, True), 0), 'metal', .8)
    P = HR.P(s, 0, 1.04); leaf([P + V((s * -.06, -.03, .035)), P + V((s * .02, -.035, -.01)), P + V((s * .10, -.03, .03)), P + V((s * .13, -.02, .13))], [.07, .070, .045, 0], .5, (0, -1, .1), 0, 'metal', .9)
AP = HR.P(1, 0, 0) + V((0, -.03, .02)); leaf([AP + UP * -.05, AP + UP * .08, AP + V((0, -.03, .26))], [.05, .062, 0], .7, (0, -1, 0), 0, 'metal', .9)
for i in range(8): a = 2 * pi * i / 8; d = V((S(a), 0, C(a))); wedge(V((0, FY - .34, 1.0)) + d * .045, d, .115 if i % 2 == 0 else .075, .026, (0, -1, 0), 'metal', .6)
T(ball(.062, (0, FY - .345, 1.0), (1, .6, 1), 7, 4, 0), 'glow', .7)
timber((-.66, -.80, 0), (-.63, -.80, .70), .075, 80, 'wood', 1.); lantern((-.63, -.80, .79), 'lv6')
# ------------------------------------------------------------------ level 7: great nuggets break out of the hilltop
U.use('lv7')
for x, y, z, dx, dy, L, w, q in ((-.30, .34, 1.30, .10, -.10, .66, .175, 1), (-.02, .40, 1.28, .22, -.02, .50, .14, 2), (-.60, .42, 1.28, -.35, -.10, .52, .145, 3), (-.36, .16, 1.22, .0, -.55, .40, .13, 4), (-.98, .30, .90, -.35, -.25, .42, .13, 5), (-.78, .16, .84, -.05, -.40, .32, .11, 6), (1.02, .32, .96, .25, -.20, .46, .14, 7), (1.20, .40, .84, .55, .0, .32, .105, 8), (.84, .16, .86, -.05, -.45, .30, .10, 9)):
    keep(slab((x, y, z), (dx, dy, 1), L, w, w * .8, (0, -1, .1), 150 + q, 'metal', 1.3, top=.45, jag=.10), 2.4)
# ------------------------------------------------------------------ level 8: the hoist roofed in the owner's colour, a treasure chest
U.use('lv8'); R8 = roof([(2.26, .50, TT.x, TT.y), (2.36, .34, TT.x, TT.y), (2.54, .15, TT.x + .01, TT.y), (2.76, 0, TT.x + .04, TT.y + .02)], ink=1.5, lip=.04, under=.07); keep(F.new[-1], 2.4); finial(R8.v(0, 2.755), .12, .020, 1); edges(R8, 2.265, 2.60, .020, k=2)
tw_tiles(R8, 5, [(.4, 2.42, 2.29), (.7, 2.46, 2.33)]); tw_tiles(R8, 0, [(.4, 2.44, 2.30)])
with within(TR((1.16, -.74, 0), 0, 0, -.30)):
    q = lambda w, l, z, y=0.: [V((sx * w, sy * l + y, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    keep(T(loft([q(.185, .125, 0), q(.21, .145, .20)], (True, True), 0), 'wood', 1.2, back=('ink', lambda p: p.normal.z > .8)), 2); keep(T(loft([[V((x, y, z)) for y, z in ((.13, .20), (.10, .36), (.20, .46), (.27, .40), (.24, .22))] for x in (-.215, .215)], (True, True), 0), 'field', 1.2), 2)
    for x in (-.14, .14): T(loft([[V((x + dx, y, z)) for dx in (-.026, .026)][::1] + [V((x + dx, y * .96, z)) for dx in (.026, -.026)] for y, z in ((-.14, .0), (-.162, .21))], (True, True), 0), 'metal', .6); leaf([(x, .105, .21), (x, .085, .36), (x, .20, .475), (x, .285, .40)], [.026] * 4, .5, (0, -1, 1), 0, 'metal', .6)
    leaf([(0, -.165, .24), (0, -.175, .17), (0, -.16, .09)], [.045, .05, 0], .5, (0, -1, 0), 0, 'metal', .7); heap((0, -.01, .185), .185, .12, .13, 5, 16, (.04, .06))
# ------------------------------------------------------------------ out
LV = os.environ.get('MINE_LV')
if LV is not None:
    for g in list(F.groups):
        if g[:2] == 'lv' and int(g[2:]) > int(LV) or g[:2] == 'to' and int(g[2:]) < int(LV): del F.groups[g]
small(.10, ('base',)); U.finish(light=5200, top=2.88)
