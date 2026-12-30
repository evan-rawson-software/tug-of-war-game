"""The Rime Crypt, Ink Legend: they locked him in and the ice let him out. A small old burial chapel with a keyhole for a door, burst open from within by one great fan of crystals: the front half of its slab roof still
lies on the walls, the back half hangs in the air where it flew, frozen fast. In front the doors have been thrown back and cold light falls down the steps; on the gable sits his crown, big, bound with gold. On one side
the family's vault, on the other his own coffin, split, its lid shoved off; thorny railings with the crown on the gate, bowls of the flame that gives no heat (Gold). Crown, key, flame and crystals are his own (units/morthen_coldgrave.py)."""
import os, sys; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_h, '..'), os.path.join(_h, '..', 'units')]
from build_undead import *
import morthen_coldgrave as MC
U = InkBuilding('n_morthen', shape=['.#.', '###'], tier=2, element='Frost', ground='dirt'); keep(F.new[:], 3); U.use('base')
U.palette(stone=('#b3adbd', '#716a84', '#2c273b'), dirt=('#6f7084', '#474860', '#20202f'), own=MC.SKINS['own'], ownD=('#6c95b3', '#3a5a7b', '#15223b'), iron=MC.SKINS['iron'], bone=MC.SKINS['bone'], cloth=MC.SKINS['cloth'], clothD=RU.GRAVE)
_keep = keep
def keep(o, k=2.): return _keep(o, k * .55 if k < 9 else k)        # (many parts: a little less of each in the light copy)
rg = random.Random(12); nz = lambda *v: V(v).normalized()
def big(a, b, r, seed, n=5, **k): return keep(MC.crystal(a, b, r, n, seed=seed, **k), 3)
def slab_(M, w, h, th=.045, pal='field', under='stone', jag=.0, seed=0, ink=1.3, chip=0., pens=1, k=2.):
    """A roof slab in M's plane (x wide, z up the slope, -y the upper side), its corners knocked about."""
    r = random.Random(seed); P = [(-w, -h), (w * r.uniform(-.2, .3), -h * (1 + jag * .6)), (w, -h * r.uniform(1 - jag, 1)), (w * r.uniform(1 - jag, 1), h * .3), (w * r.uniform(1 - jag, 1), h), (-w * r.uniform(.1, .4), h * r.uniform(1 - jag, 1 + jag * .4)), (-w * r.uniform(1 - jag, 1), h * r.uniform(1 - jag, 1))]
    q = lambda s, y: [M @ V((x * s, y, z * s)) for x, z in P]; N = M.to_3x3() @ V((0, -1, 0))
    o = keep(T(loft([q(.97, th), q(1.01, 0), q(.93, -th)], (True, True), 0), pal, ink, back=(under, lambda p: p.normal.dot(N) < -.4)), k)
    for i in range(pens): x = w * r.uniform(-.5, .5); z = h * r.uniform(-.5, .2); detail(rib([(M @ V((x, -th * 1.12, z)), N), (M @ V((x + w * .05, -th * 1.12, z + h * .3)), N), (M @ V((x - w * .03, -th * 1.12, z + h * .55)), N)], .008, 'ink'))
    return o
def icicles(a, b, n, L, w=.022, seed=0, k=1.6):
    r = random.Random(seed); a, b = V(a), V(b); d = (b - a); o = d.cross(UP).normalized()
    for i in range(n): t = (i + .5 + r.uniform(-.2, .2)) / n; l = L * (1. if i % 2 else .55) * r.uniform(.8, 1.2); (keep if i % 2 else (lambda q, _: detail(q)))(MC.ice(a.lerp(b, t) + UP * .02, -UP, l, w * (1 if i % 2 else .8), o, .7, .15, .7, 1.), k)
def flamebowl(c, r, k, foot=None):
    """A bowl of his flame on a leg."""
    c = V(c)
    if foot is not None: keep(T(loft([ring((c.x, c.y, z), q, None, 6) for z, q in ((foot, r * .70), (foot + .04, r * .62), (foot + .06, r * .26), (c.z, r * .22))], (True, True), 0), 'iron', .9), 2)
    keep(bowl(c, r, r * .8, 'metal', 7), 2); keep(MC.coldflame(Matrix.Translation(c + UP * r * .62) @ Matrix.Diagonal((k, k, k, 1)), 1., False), 3)

# ------------------------------------------------------------------ the chapel: walls, a leaning gable, a door like a keyhole
HW, EZ, RZ, Y0, Y1 = .40, .60, 1.20, -.80, .90
FP = [(-HW - .05, Y0), (HW + .05, Y0), (HW + .05, .0), (-HW - .05, .0)]; keep(mass(FP, [(0, 0), (.05, .015), (.22, .055), (EZ, .055)]), 1.5); IP = inset(FP, .055)
WM = lambda i, u, z, o=0.: wmat(IP[i], IP[(i + 1) % 4], u, z, o)
for i, u in ((1, .52), (3, .48)): window(WM(i, u, .17), .055, .30, True, 'metal')
for i, s in ((1, 1), (3, 3)): joints(WM(i, .5, 0), [(-.32, -.10, .46), (.08, .34, .28)], s)
for s in (-1, 1):
    for y in (-.74, -.10): keep(sickle((s * (HW + .02), y, 0), (s, 0, 0), .62, .07, .046, .05, 'bone'), 1.4)
# the back of it is torn open: three pieces of wall pushed outward by what came up between them
for M, w, h, sd in ((frame((-.36, .34, .0), (-.17, .0, 1), (-1, .06, 0)), .24, .30, 1), (frame((.36, .30, .0), (.13, .02, 1), (1, .0, 0)), .22, .36, 2), (frame((-.02, .86, .0), (.0, .14, 1), (0, 1, 0)), .30, .24, 3), (frame((-.33, .74, 0), (-.16, .10, 1), (-1, .35, 0)), .14, .40, 4), (frame((.35, .72, 0), (.16, .12, 1), (1, .3, 0)), .15, .28, 5)):
    r = random.Random(sd); P = [(-w, 0), (w, 0), (w * .95, h * 1.3), (w * .45, h * 1.9), (w * .05, h * 1.45), (-w * .5, h * 2.1), (-w * .96, h * 1.5)]; q = lambda y, k=1.: [M @ V((x * k, y, z)) for x, z in P]; keep(T(loft([q(.05), q(-.045), q(-.06, .93)], (True, True), 0), 'stone', 1.2), 2)
    joints(M @ Matrix.Translation((0, -.062, 0)), [(-w * .6, w * .5, h * .7)], sd)
window(frame((.36 + .02, .30, .02), (.13, .02, 1), (1, 0, 0)) @ Matrix.Translation((0, -.064, .10)), .050, .28, True)
T(loft([ring((0, .42, z), r, r * 1.1, 8) for z, r in ((.0, .40), (.10, .36), (.12, .1))], (False, True), 0), 'ink', 0)

GM = frame((0, Y0, 0), (.035, -.045, 1), (0, -1, -.02)); G = [(-.50, 0), (.50, 0), (.455, .16), (.45, .70), (.51, .74), (.30, 1.10), (.215, 1.06), (.0, 1.50), (-.215, 1.06), (-.30, 1.10), (-.51, .74), (-.45, .70), (-.455, .16)]
gb = keep(T(loft([[GM @ V((x, y, z)) for x, z in G] for y in (.06, -.055)], (True, True), 0), 'stone', 1.5), 2.2)
for s in (-1, 1):       # its gilded coping
    for a, b in (((.52, .73), (.29, 1.13)), ((.225, 1.06), (0, 1.54))): a_, b_ = GM @ V((s * a[0], -.005, a[1])), GM @ V((s * b[0], -.005, b[1])); keep(leaf([a_, a_.lerp(b_, .5), b_], [.036, .034, .036], 1.5, (0, -1, 0), 0, 'metal', .8), 2.4)
    keep(leaf([GM @ V((s * .47, -.03, .0)), GM @ V((s * .50, -.10, .40)), GM @ V((s * .475, -.05, .84)), GM @ V((s * .53, -.03, 1.12))], [.052, .050, .040, 0], .8, (s * .4, -1, 0), 6, 'bone', .9), 1.6)
joints(GM @ Matrix.Translation((0, -.056, 0)), [(-.42, -.26, .30), (.24, .43, .52), (-.44, -.24, .74), (.10, .34, .98)], 5)
DF = GM @ Matrix.Translation((0, -.056, 0)); KZ, KR = .66, .165       # the keyhole
def keyhole(k, dz=0.): return [(-.215 * k, dz), (.215 * k, dz), (.085 * k, KZ - KR * k * .86)] + [(KR * k * S(a), KZ - KR * k * C(a)) for a in [mix(.55, 2 * pi - .55, i / 10) for i in range(11)]] + [(-.085 * k, KZ - KR * k * .86)]
KO = keyhole(1.24); KI = keyhole(1.); n_ = len(KO); keep(T(loft([[DF @ V((x, y, z)) for (x, z), y in ((KO[i], .0), ((mix(KO[i][0], KI[i][0], .5), mix(KO[i][1], KI[i][1], .5)), -.050), (KI[i], -.012))] for i in range(2, n_)] + [[DF @ V((x, y, z)) for (x, z), y in ((KO[0], .0), ((mix(KO[0][0], KI[0][0], .5), 0), -.050), (KI[0], -.012))]], smooth=0), 'metal', .9), 2.2)
keep(T(loft([[DF @ V((x, y, z)) for (x, z), y in ((KO[1], .0), ((mix(KO[1][0], KI[1][0], .5), 0), -.050), (KI[1], -.012))], [DF @ V((x, y, z)) for (x, z), y in ((KO[2], .0), ((mix(KO[2][0], KI[2][0], .5), mix(KO[2][1], KI[2][1], .5)), -.050), (KI[2], -.012))]], smooth=0), 'metal', .9), 2.2)
keep(dec(DF, KI, 'ink', .010), 9); c0 = DF @ V((0, -.016, KZ * .60)); keep(raw([c0] + [DF @ V((x * .80, -.014, .02 + (z - .02) * .93)) for x, z in KI], [(0, i + 1, (i + 1) % n_ + 1) for i in range(n_)], 'glow', 0., [1.] + [.5] * 2 + [.2] * (n_ - 2), V((0, -1, 0))), 9)
for i in range(4): a = (i - 1.5) * .42; d = V((S(a), 0, C(a))); keep(leaf([GM @ (V((0, -.085, KZ)) + d * .215), GM @ (V((0, -.085, KZ)) + d * .27), GM @ (V((0, -.075, KZ)) + d * .36)], [.026, .030, 0], .6, (0, -1, 0), 0, 'metal', .7), 1.6)
for s in (-1, 1):       # two leaves of black iron thrown back, one off its hinge
    H_ = V((s * .25, Y0 - .075, .05)); ax = nz(s * .85, -.42, 0) if s < 0 else nz(s * .72, -.60, .0); upd = nz(s * -.03, 0, 1) if s < 0 else nz(s * .20, -.04, 1); DM = frame(H_, upd, ax.cross(UP) * -s); f = lambda x, y, z: DM @ V((x * (1 if DM.to_3x3().col[0].dot(ax) > 0 else -1), y, z))
    P = [(0, 0), (.175, 0), (.175, .40), (.12, .60), (.0, .66)]; keep(T(loft([[f(x, y, z) for x, z in P] for y in (-.016, .016)], (True, True), 0), 'iron', 1.1), 2.4)
    for z in (.13, .45): keep(leaf([f(-.005, 0, z), f(.09, 0, z), f(.17, 0, z)], [.018, .024, .004], 2.2, DM.to_3x3() @ V((0, -1, 0)), 0, 'metal', .5), 1.3)
for i, (w, y, z) in enumerate(((.36, -.885, .10), (.42, -.905, .05))): box((0, y + .02, 0), (w * 2, .13 + .06 * i, z), 'stone', 1., top=(.97, .92))
keep(raw([V((x, y, z)) for x, y, z in ((-.13, Y0 - .075, .106), (.13, Y0 - .075, .106), (.20, -.925, .106), (-.22, -.925, .106))], [(0, 1, 2, 3)], 'glow', 0., [.6, .6, 0, 0], UP), 9)        # the light on the steps
CMX = GM @ Matrix.Translation((0, .0, 1.44)) @ Matrix.Rotation(.10, 4, 'Y'); keep(MC.coldcrown(CMX @ Matrix.Diagonal((1.75, 1.35, 1.55, 1)), .112, .112, 1., full=True), 2)

# ------------------------------------------------------------------ the roof: slabs on the front half, two courses a side; slabs in the air over the back
sl = V((.52, 0, -(RZ - EZ + .02))); LS_ = sl.length; YR = [-.71, -.46, -.21]
for s in (-1, 1):
    d = V((s * sl.x, 0, sl.z)).normalized(); n = V((-d.z * s, 0, d.x * s)); n = n if n.z > 0 else -n
    for j, y in enumerate(YR):
        for c, (t, h) in enumerate(((.74, .235), (.27, .240))):
            lift = .030 * c + rg.uniform(0, .012); o = V((0, y + rg.uniform(-.012, .012), RZ + .03)) + d * LS_ * t + n * (.030 + lift); up = (-d + n * (.05 if c == 0 else .03) + YY * rg.uniform(-.05, .05)); w = .130
            if j == 2: o += n * (.05 + .05 * c) + UP * .02; up += YY * .18 * s
            slab_(frame(o, up, n), w, h, .032, jag=.06, seed=j * 7 + c + 20 * (s + 1), k=2.2)
    T(loft([[V((s * x, y, z)) for x, z in ((.03, RZ - .02), (HW - .01, EZ - .02), (0, EZ - .1))] for y in (Y0 + .05, -.06)], (True, True), 0), 'ink', .6)
    icicles((s * .515, -.80, .585), (s * .515, -.12, .585), 7, .20, .024, 3 + s)
keep(leaf([(0, -.84, RZ + .085), (0, -.50, RZ + .075), (0, -.16, RZ + .13), (.02, -.03, RZ + .22)], [.045, .042, .040, 0], .9, UP, 0, 'metal', .9), 2.4)
FLY = [((-.60, -.16, 1.12), (-.72, -.30, .62), (.55, .12, .8), .20, .22), ((.60, -.20, 1.30), (.80, -.36, .48), (-.45, -.05, .9), .21, .24), ((-.405, .30, 1.60), (-.42, -.34, .84), (.40, .55, .6), .205, .23), ((.410, .36, 1.42), (.46, -.32, .82), (-.55, .30, .7), .20, .235), ((-.075, -.19, 1.66), (.12, -.55, .84), (-.2, .8, .5), .19, .20), ((.33, .26, 2.12), (.50, -.30, .80), (-.10, .75, .5), .14, .15), ((.10, .92, 1.30), (.10, .95, .32), (.12, -.2, 1), .24, .23), ((-.34, .80, 1.95), (-.45, .72, .55), (.4, -.1, .9), .15, .17), ((.36, .80, 1.74), (.60, .62, .50), (-.35, .1, .9), .15, .16)]
for i, (c, n, up, w, h) in enumerate(FLY): slab_(frame(c, up, n), w, h, .042, jag=.20, seed=40 + i, ink=1.4, k=2.6, pens=2)

# ------------------------------------------------------------------ the ice: one fan, few and big
CR = [((.02, .42, .10), (.06, .48, 3.02), .255, 3), ((-.12, .36, .10), (-.62, .28, 2.44), .205, 5), ((.16, .38, .10), (.60, .36, 2.30), .200, 8), ((-.10, .16, .25), (-.98, -.22, 1.72), .150, 13), ((.14, .16, .25), (1.02, -.24, 1.86), .160, 21), ((.0, .58, .10), (-.14, 1.02, 2.12), .175, 2), ((.12, .60, .10), (.46, .98, 1.52), .140, 9), ((-.02, .20, .60), (-.10, -.34, 2.16), .130, 4), ((-.20, .56, .10), (-.60, .86, 1.42), .130, 6)]
ICE = []
for i, (a, b, r, sd) in enumerate(CR): ICE.append(big(a, b, r, sd, 6 if i < 3 else 5, belly=.60 if i < 3 else .55))
ICE0 = ICE[0]
for i, (t0, t1, x) in enumerate(((.20, .62, -.35), (.34, .78, .25), (.12, .40, .55))):       # old cracks in the greatest of them
    a, b, R_ = V(CR[0][0]), V(CR[0][1]), CR[0][2]; q = lambda t, k: a.lerp(b, t) + XX * R_ * k * .55
    for s in (-1, 1): P = [q(t0, x), q(mix(t0, t1, .4), x + .28), q(mix(t0, t1, .6), x - .05), q(t1, x + .12)]; n = V((0, s, .1)); tr = BVHTree.FromPolygons([v.co.copy() for v in ICE0.data.vertices], [list(f.vertices) for f in ICE0.data.polygons]); H_ = [tr.ray_cast(p + n * 1.5, -n) for p in P]; rib([(h[0] + h[1] * .006, h[1]) if h[0] else (p, n) for h, p in zip(H_, P)], .016, 'ownD'); detail(F.new[-1])
for a, d, L, w in (((-.30, .10, .55), (-.9, -.5, .8), .36, .06), ((.32, .06, .60), (.8, -.6, 1), .34, .06), ((-.34, .52, .30), (-1, .0, .9), .34, .06), ((.36, .56, .30), (1, .2, .8), .32, .06), ((.0, .86, .35), (.1, 1, .5), .20, .06)): keep(MC.ice(a, d, L, w, V(d).cross(YY) if abs(d[1]) < .9 else XX, 1., .35), 1.6)

# ------------------------------------------------------------------ on the left the family's vault, low, its own slab roof, a crowned finial
VX, VY = -1.00, -.305; VP = [(VX - .40, VY - .22), (VX + .36, VY - .22), (VX + .36, VY + .22), (VX - .40, VY + .22)]; keep(mass(VP, [(0, 0), (.05, .015), (.14, .04), (.36, .04)]), 1.4)
for s in (-1, 1):
    n = nz(0, s * .60, .8); up = nz(0, -s * .8, .60)
    for j, x in enumerate((-.265, .005, .27)): slab_(frame((VX - .02 + x, VY + s * .136, .487 + .012 * (j % 2)), up + XX * rg.uniform(-.05, .05), n), .138, .200, .030, jag=.07, seed=60 + j + 5 * s, k=2.2)
T(loft([[V((x, VY + y, z)) for y, z in ((-.20, .34), (.20, .34), (0, .60))] for x in (VX - .37, VX + .33)], (True, True), 0), 'stone', 1.)
keep(leaf([(VX - .44, VY, .635), (VX - .02, VY, .640), (VX + .40, VY, .635)], [.034, .034, .034], .9, UP, 0, 'metal', .8), 2); finial((VX - .42, VY, .65), .20, .020, 2); finial((VX + .38, VY, .65), .20, .020, 2)
VM = wmat(VP[0], VP[1], .5, 0, -.040); dec(VM, lancet(.115, .30), 'metal', .006); dec(VM, lancet(.090, .265), 'ink', .010); dec(VM, lancet(.055, .19), 'glow', .014, [0, 0, .2, .8, .2])
for u in (.17, .83): dec(wmat(VP[0], VP[1], u, .10, -.040), [(-.06, 0), (.06, 0), (.06, .17), (-.06, .17)], 'joint', .006)
WL = wmat(VP[3], VP[0], .5, .10, -.040); window(WL, .045, .17, False); window(wmat(VP[2], VP[3], .5, .08, -.040), .05, .19, False, 'metal')
icicles((VX - .38, VY - .285, .375), (VX + .34, VY - .285, .375), 7, .13, .019, 9); big((VX - .22, VY + .02, .30), (VX - .36, VY + .10, 1.02), .075, 31, 5)

# ------------------------------------------------------------------ on the right his coffin, on two steps, split along its side; the lid with his long likeness shoved off it
CX, CY = 1.02, -.34
for (w, d, z) in ((.42, .28, .06), (.37, .235, .12)): box((CX, CY, 0), (w * 2, d * 2, z), 'stone', 1., top=(.98, .97))
CB = [(-.33, -.13), (-.22, -.185), (.33, -.14), (.33, .14), (-.22, .185), (-.33, .13)]; q = lambda k, z, dy=0.: [V((CX + x * k, CY + y * k + dy, z)) for x, y in CB]
keep(T(loft([q(.92, .12), q(.96, .16), q(1.0, .20), q(1.04, .42), q(.86, .42), q(.80, .26)], (True, True), 0), 'stone', 1.3, back=('ink', lambda p: p.index >= 4 * 6)), 2.4)
for z in (.225, .395): keep(T(loft([[p + (p - V((CX, CY, p.z))).normalized() * o + UP * dz for o, dz in ((-.004, -.018), (.018, 0), (-.004, .018))] for p in q(1.015 + (.03 if z > .3 else 0), z)], closed=True, smooth=0), 'metal', .7), 9)
LM_ = frame((CX + .10, CY - .285, .235), (-.10, .86, .62), (.02, -.62, .80)); LP = [(-.36, -.14), (-.25, -.20), (.35, -.155), (.35, .155), (-.25, .20), (-.36, .14)]; Lq = lambda k, y: [LM_ @ V((x * k, y, z * k)) for x, z in LP]
keep(T(loft([Lq(.98, .03), Lq(1., 0), Lq(.90, -.045)], (True, True), 0), 'field', 1.3), 2.4); keep(leaf([LM_ @ V((x, -.050, 0)) for x in (-.20, -.02, .29)], [.045, .060, .036], .5, LM_.to_3x3() @ V((0, -1, 0)), 0, 'metal', .7), 1.8)
for x, r in ((-.275, .042),): keep(T(loft([[LM_ @ V((x + C(2 * pi * i / 6) * r * k, -.045 - y, S(2 * pi * i / 6) * r * k)) for i in range(6)] for y, k in ((0, 1), (.03, .8))], smooth=0), 'metal', .6), 1.5)
big((CX + .20, CY + .16, .10), (CX + .33, CY + .24, .92), .080, 17, 5); keep(MC.ice((CX - .14, CY + .17, .1), (-.35, .3, 1), .52, .060, (0, -1, 0), 1., .4), 2)
grave(frame((1.33, -.075, 0), (.10, .0, 1), (.1, -1, 0)), .095, .36, .04, 1); grave(frame((.60, -.09, 0), (-.08, .04, 1), (.0, -1, 0)), .080, .30, .035, 0)

# ------------------------------------------------------------------ railings of black iron, his crown over the gate, bowls of his flame
def rails(a, b, n, h, seed):
    r = random.Random(seed); a, b = V((*a, 0)), V((*b, 0)); t = (b - a).normalized(); m = V((t.y, -t.x, 0))
    for i in range(n): p = a.lerp(b, (i + .5) / n); H = h * r.uniform(.86, 1.12); d = V((r.uniform(-.08, .08), r.uniform(-.06, .06), 1)); (keep if i % 2 == 0 else (lambda q, _: detail(q)))(leaf([p, p + d * H * .72, p + d * H * .77, p + d * H], [.013, .013, .030, 0], .8, m, 0, 'iron', .7), 2)
    for z in (.30, .70): keep(leaf([a + UP * h * z, b + UP * h * z], [.013, .013], .9, m, 0, 'ink', .6), 2)
rails((.50, -.935), (.70, -.935), 3, .32, 1); rails((1.05, -.935), (1.24, -.935), 3, .32, 2); rails((-.98, -.935), (-.50, -.935), 6, .32, 3); rails((1.455, -.62), (1.455, -.05), 6, .30, 4); rails((-1.455, -.50), (-1.455, -.05), 5, .30, 5)
for x in (.735, 1.02): keep(T(loft([ring((x, -.935, z), r, None, 4, phase=pi / 4) for z, r in ((0, .048), (.05, .036), (.44, .032), (.45, .050), (.49, .050), (.56, .002))], (True, True), 0), 'iron', 1.), 2.2)
keep(T(tube([(.735, -.935, .46), (.79, -.935, .62), (.8775, -.935, .67), (.965, -.935, .62), (1.02, -.935, .46)], [.018] * 5, 5, 9, smooth=0), 'iron', .9), 2.2)
keep(MC.coldcrown(Matrix.Translation((.8775, -.935, .72)) @ Matrix.Diagonal((.95, .75, .80, 1)), .105, .105, 1., full=False), 2.4); keep(MC.tombkey(Matrix.Translation((.8775, -.945, .655)), 1.15, full=False), 2)
flamebowl((-.640, -.74, .44), .115, .72, 0.);

# ------------------------------------------------------------------ rime on the ground and the walls
for x, y, rx, ry, h, a in ((-1.18, -.055, .20, .036, .07, 0), (.72, -.055, .12, .05, .06, 0), (-.44, .52, .05, .16, .07, 0), (.45, .60, .045, .15, .07, 0), (1.42, -.45, .04, .15, .06, 0), (-.52, -.50, .06, .10, .05, 0), (.2, .955, .14, .035, .05, 0)): drift(x, y, rx, ry, h, a, seed=int(abs(x * 91 + y * 13)))
for c, r, sd in (((-.86, -.72), .17, 1), ((.32, -.90), .10, 2), ((1.14, -.76), .12, 3)):       # sheets of ice
    r_ = random.Random(sd); P = [V((c[0] + S(a) * r * k, c[1] - C(a) * r * k * .55, .010)) for a, k in [(2 * pi * i / 9, r_.uniform(.65, 1.1)) for i in range(9)]]; raw(P, [tuple(range(9))], 'own', 0., 0., UP)
flagpole((VX + .14, VY + .10, .58), .78, .50, .085, r=.020)

U.use('worn'); arrow(GM @ V((.33, -.055, .62)), (.15, -1, 0), (0, 0, .35)); arrow(WM(1, .25, .45).translation, (1, 0, 0), (.1, .2, .4)); arrow((VX - .1, VY - .19, .50), (0, -.6, .8), (.3, 0, .2))
cracks([gb], GM, [(-.36, .18), (-.28, .38), (-.38, .52), (-.30, .74)], .016, 'ink'); cracks([gb], GM, [(.30, 1.0), (.22, .92), (.30, .84)], .014, 'ink')
U.use('base')

# ------------------------------------------------------------------ the elements: out of the coffin, out of the roof
U.kit(beacons={'at': (CX - .02, CY + .02, .40), 'k': .86}, embers=[{'at': (VX - .02, VY, .66), 'k': .9}], spires={'at': (.02, .44, 1.62), 'r': .30, 'k': .80}, crowns=[{'at': (0, -.80, 1.50), 'r': .15, 'k': .62}, {'at': (VX - .02, VY, .60), 'r': .14, 'k': .6}], ridges=[{'pts': [(-.60, -.16, 1.24), (.60, -.20, 1.44), (-.50, .34, 1.74)], 'k': .55}, {'line': ((0, -.70, 1.27), (0, -.20, 1.30), 2), 'k': .45}],
      horns=[{'at': GM @ V((s * .46, -.03, .60)), 's': s, 'k': .9} for s in (-1, 1)], sign={'M': DF @ Matrix.Translation((0, -.004, 1.14)) @ Matrix.Diagonal((.40, 1, .40, 1)), 'on': [gb]}, arcs=[((.02, .44, 2.8), (-1.3, -.27, .85)), ((.02, .44, 2.6), (CX, CY, .9))], no_feet=[(0, -1.0)])
U.finish()
