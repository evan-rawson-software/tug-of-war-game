"""Hearth of Cinders, Ink Legend: the last fire breather still breathes. The broad skull of an old bull dragon lies on a sandstone hearth, its jaws torn open, embers and a fire on its tongue, sparks out of the eyes, smoke out of the broken crown;
a hood of lapping scales on two of its ribs keeps the rain off it. Blades and pokers stand in the coals beside it: here the neighbours heat their steel before a fight (their first hits burn)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_dragonkin_ink import *
from ink_build import *
from race_automata_ink import rail
import kits
U = InkBuilding('dr_fire', ground='own'); U.use('base')
for o in F.new: keep(o, 9)
U.palette(skin=('#8a4a30', '#562c24', '#251216'), stone=('#dcb189', '#a07257', '#4a3130'), own=('#a58f82', '#6e5b56', '#2f2529'), ownD=('#55474a', '#352c33', '#151118'), bone=('#fbf1d8', '#cdb08a', '#604540'), hide=('#c9a57f', '#8f6b56', '#44302f'), dirt=('#6b4a43', '#3f2c2f', '#1d1519'))
U.guard = 0; U.door = V((.88, -.38, 0)); U.door_r = .10          # nobody at the door: here the game plants its standard
rg = random.Random(3)

# ------------------------------------------------------------------ the hearth
keep(T(loft([[V((x * k, y * k + .01, z)) for x, y in ((-.66, -.46), (.66, -.46), (.94, -.15), (.94, .45), (-.94, .45), (-.94, -.15))] for z, k in ((0, 1.), (.07, .985), (.10, .95))], (True, True), 0), 'stone', 1.3), 3); hb = keep(box((0, .03, .10), (1.36, .84, .13), 'stone', 1.2, top=(.96, .96)), 3)
bk = keep(T(loft([[V((x * k, y, z)) for x, y in ((-.62, y0), (.62, y0), (.62, .47 - .02 * z), (-.62, .47 - .02 * z))] for z, k, y0 in ((.0, 1.08, .14), (.14, 1.03, .16), (.16, .97, .20), (.80, .84, .24), (1.20, .55, .22))], (True, True), 0), 'stone', 1.4), 2)
for x0, x1, z in ((-.50, -.20, .30), (.18, .48, .36), (-.45, -.24, .56), (.20, .44, .62)): wallstones(frame((0, .468, 0), UP, (0, 1, 0)), [(x0, x1, z)], int(z * 100))
BK = frame((0, .472, .13), UP, (0, 1, 0)); dec(BK, lancet(.165, .36, -.02), 'ink', .006); dec(BK, lancet(.13, .31), 'glow', .010, [1., .9, .35, 0., .45])          # the ash door behind
for x in (-.065, 0, .065): dec(BK, [(x - .011, -.02), (x + .011, -.02), (x + .011, .29), (x - .011, .29)], 'ink', .014)
keep(rail([BK @ V((x, -.02, z)) for x, z in ((-.165, -.02), (-.175, .19), (0, .35), (.175, .19), (.165, -.02))], (0, 1, 0), .030, .026, 'stone', .8), 2)

for x0, y0, x1, y1 in ((-.60, -.40, -.40, -.41), (.38, -.41, .58, -.40), (.50, -.20, .64, -.24), (-.64, -.24, -.52, -.18)): rib([(V((x0, y0, .236 if abs(x0) < .1 else .105)), UP), (V(((x0 + x1) / 2, (y0 + y1) / 2 - .01, .105)), UP), (V((x1, y1, .105)), UP)], .007, 'joint', .5)
raw([V((S(2 * pi * i / 18) * .525, -.13 - C(2 * pi * i / 18) * .345, .236)) for i in range(18)], [tuple(range(18))], 'ink', 0., None, UP)          # soot round the jaw

raw([V((x, y - .012, z)) for x, y, z in ((-.80 * .6, .205, .40), (.48, .205, .40), (.52, .240, .80), (.34, .222, 1.18), (-.34, .222, 1.18), (-.52, .240, .80))], [tuple(range(6))], 'ink', 0., None, (0, -1, 0))          # black with a hundred years of soot

# ------------------------------------------------------------------ the coals between its jaws
el = lambda k, z, j=.0: [V((S(a) * .37 * k * (1 + j * rg.uniform(-1, 1)), -.13 - C(a) * .30 * k * (1 + j * rg.uniform(-1, 1)), z)) for a in [2 * pi * i / 12 for i in range(12)]]
bed = keep(T(loft([el(1, .20), el(.97, .27, .04), el(.60, .335, .08), el(.15, .36, .1)], (True, True), 0), 'dirt', 1.), 3)
for pts, w in (([(-.27, -.20, .3), (-.16, -.26, .32), (-.10, -.18, .34), (.02, -.24, .35)], .028), ([(.08, -.30, .3), (.14, -.20, .33), (.24, -.22, .32), (.29, -.12, .3)], .028), ([(-.20, -.06, .33), (-.08, -.10, .35), (.06, -.05, .35), (.20, -.08, .33)], .026), ([(-.08, -.36, .28), (.0, -.30, .32), (.06, -.37, .28)], .020)): D.crack([bed], pts, w, lift=.008)
for i, (x, y, k) in enumerate(((-.22, -.30, .075), (.20, -.31, .070), (-.05, -.35, .060), (.27, -.20, .062), (-.29, -.16, .060), (.09, -.36, .05))): kits.slab((x, y, .27), (rg.uniform(-.5, .5), rg.uniform(-.5, .2), 1), k * 1.5, k, k * .8, (0, -1, 0), i + 3, 'ownD', .8)
T(ball(.30, (0, .13, .52), (1.05, .62, .95), 10, 7, 40), 'ink', 0); keep(raw([V((S(a) * .20, -.10 + .02 * C(a), .46 + C(a) * .13)) for a in [2 * pi * i / 10 for i in range(10)]], [tuple(range(10))], 'glow', 0., .3, (0, -1, 0)), 9)          # its throat

# ------------------------------------------------------------------ the under jaw, on the stone
JP = [(-.43, .16, .50), (-.45, .02, .34), (-.42, -.18, .275), (-.29, -.37, .255), (-.10, -.445, .25), (.10, -.445, .25), (.29, -.37, .255), (.42, -.18, .275), (.45, .02, .34), (.43, .16, .50)]
jw = keep(D.sweep(JP, [(.045, .06, .05), (.062, .09, .07), (.055, .085, .07), (.048, .080, .06), (.046, .078, .06), (.046, .078, .06), (.048, .080, .06), (.055, .085, .07), (.062, .09, .07), (.045, .06, .05)], 'bone', UP, .10, 8, 1.4, 40, 19), 2.5)
for s in (-1, 1):
    for x, y, L, w in ((.055, -.450, .13, .032), (.180, -.425, .28, .048), (.300, -.355, .15, .034), (.385, -.250, .17, .036), (.430, -.130, .13, .032), (.445, -.010, .11, .030)): d = V((x * s, y + .10, 0)).normalized(); keep(claw((s * x, y, .315), d * .25 + UP, L, w, d, -d, 'bone', .28, .7, 5), 2.2)
    leaf([(s * .05, -.505, .215), (s * .20, -.470, .220), (s * .33, -.36, .225), (s * .42, -.18, .235)], [0, .013, .013, 0], .3, (s * .4, -1, 0), 0, 'ink', 0)

# ------------------------------------------------------------------ the skull, its snout thrown up
HM = Matrix.Translation((0, -.005, .71)) @ Matrix.Rotation(-.40, 4, 'X') @ Matrix.Diagonal((1.12, 1.0, 1.05, 1)); HP = lambda x, y, z: HM @ V((x, y, z)); HN = lambda *n: HM.to_3x3() @ V(n)
SKL = [(0, 1), (.50, .93), (.92, .45), (1, -.15), (.70, -.75), (0, -.75)]
sk = keep(spar([(HP(0, .30, -.02), .20, .13, .12), (HP(0, .20, .02), .33, .20, .19), (HP(0, .04, .05), .40, .235, .20), (HP(0, -.10, .035), .375, .205, .17), (HP(0, -.21, .005), .275, .150, .125), (HP(0, -.32, -.01), .245, .120, .10), (HP(0, -.43, -.015), .255, .118, .095), (HP(0, -.495, -.025), .185, .075, .070)], 'bone', HN(0, 0, 1), SKL, 1.6, 24), 2.5)
for s in (-1, 1):
    N_ = HN(s * .62, -.42, .75)
    leaf([HP(s * .085, -.250, .118), HP(s * .200, -.185, .150), HP(s * .330, -.070, .165)], [.020, .110, .030], .32, N_, 0, 'ink', 0)          # the sockets, huge and black
    leaf([HP(s * .125, -.225, .160), HP(s * .205, -.175, .188), HP(s * .285, -.100, .195)], [.004, .055, .004], .55, N_, 0, 'glow', 0)
    keep(leaf([HP(s * .045, -.270, .150), HP(s * .150, -.135, .255), HP(s * .320, .035, .290), HP(s * .47, .16, .245)], [.030, .062, .060, 0], .75, HN(s * .35, -.3, .9), 0, 'bone', 1.1), 2)          # the brow
    keep(leaf([HP(s * .240, -.330, .035), HP(s * .355, -.160, .035), HP(s * .455, .040, .055), HP(s * .44, .20, -.02)], [.020, .058, .070, .02], .70, HN(s * .8, -.5, .4), 0, 'bone', 1.), 2)          # the cheekbone
    leaf([HP(s * .300, -.160, -.045), HP(s * .400, -.010, -.050), HP(s * .390, .130, -.075)], [.010, .042, .008], .35, HN(s, -.35, .0), 0, 'ink', 0)
    leaf([HP(s * .125, -.470, .070), HP(s * .165, -.425, .098), HP(s * .185, -.365, .095)], [.004, .026, .002], .45, HN(s * .4, -.5, .9), 0, 'ink', 0)          # nostrils
    for x, y, L, w in ((.055, -.500, .12, .034), (.175, -.480, .25, .050), (.245, -.390, .13, .034), (.250, -.290, .15, .034), (.285, -.190, .11, .032)): keep(claw(HP(s * x, y, -.055), HN(s * .16, -.12, -1), L, w, HN(s * .7, -.6, 0), HN(0, 1, 0), 'bone', .08, .7, 5), 2.2)
    for y0, z0, L, w, up_ in ((.12, -.06, .20, .055, -.10), (.15, .04, .22, .06, .05)): leaf([HP(s * .37, y0, z0), HP(s * .47, y0 + L * .5, z0 + up_ * .4), HP(s * .52, y0 + L, z0 + up_)], [w, w * .85, 0], .4, HN(s * .6, -1, .3), 0, 'ownD', .8)
    # the horns, a bull's: out over the fire, then up, bound in silver
    q = [HP(s * .31, .08, .20), V((s * .56, -.17, 1.02)), V((s * .84, -.27, 1.08)), V((s * 1.02, -.27, 1.31)), V((s * .99, -.20, 1.58)), V((s * .86, -.12, 1.78))]
    keep(D.horn(q, .125, 'bone', 7, 24, (0, -1, .3), 1.4, None, 8), 2.5); C_ = spline(q, 61)
    for i0, r in ((13, .120), (29, .104)): keep(D.sweep([C_[i0], C_[i0 + 1], C_[i0 + 5], C_[i0 + 6]], [r * .80, r * 1.10, r * 1.04, r * .78], 'metal', (0, -1, .3), .15, 9, .9, 22), 2)
for y, z, h in ((-.445, .085, .20), (-.335, .100, .11), (-.235, .135, .09)): keep(leaf([HP(0, y - .03, z - .03), HP(0, y + .01, z + h * .55), HP(0, y + .075, z + h)], [h * .30, h * .24, 0], .75, HN(1, 0, 0), 0, 'bone', .9, 20), 2.5)          # thorns down its nose
ns = ray([sk], -HN(0, 0, 1), .008)
for pts, w in (([(.05, -.06, .3), (.10, .0, .3), (.06, .05, .3), (.13, .10, .3)], .012), ([(-.10, -.02, .3), (-.06, .04, .3), (-.12, .09, .3)], .010), ([(.02, -.30, .2), (.07, -.27, .2), (.03, -.22, .2)], .009)): line(ns, [HP(*p) for p in pts], [0] + [w] * (len(pts) - 2) + [0], nrm=HN(0, 0, 1), dt=False)

# ------------------------------------------------------------------ the hood: lapping scales over a ridge, held up by two of its ribs
def ridge_(x): return V((x, .185 + .03 * x * x, 1.50 + .20 * abs(x) ** 2.4))
def hood(x, v, o=0.):
    """v: 0 the ridge, -1 its front eave, +1 down behind."""
    r = ridge_(x)
    if v < 0: t = -v; p = V((x, r.y - (.21 + .07 * abs(x)) * t ** 1.05, r.z - (.20 + .27 * abs(x) ** 1.3) * t ** .90)); n = V((0, -.72, .70))
    else: t = v; p = V((x * (1 - .05 * t), r.y + .40 * t ** .62, r.z - (1.02 + .18 * abs(x) ** 2.4) * t ** 1.25)); n = V((0, mix(.45, 1, sm(0, .5, t)), mix(.9, .12, sm(0, .6, t))))
    return p + n.normalized() * o, n.normalized()
def scale(x0, w, v0, v1, lift=.07, base=.0, hem=False, ink=1.3, nv=3):
    def fn(u, v):
        b = u * 2 - 1; pt = 1 - .34 * abs(b) ** 1.5; q = .78 + .30 * S(clamp(v * 1.25) * pi * .62); return hood(x0 + b * w * q, v0 + (v1 - v0) * v * pt, base + lift * v * pt + .040 * (1 - abs(b)) * (.3 + .7 * v) - .022 * b * b)[0]
    c = hood(x0, (v0 + v1) / 2, -.4)[0]; P_ = 'field' if hem else 'skin'; keep(sheet(fn, 4, nv, .024, P_, P_, ink, 24, ref=c), 2.)
    if hem: E = [fn(i / 6, 1.) for i in range(7)]; keep(rail([p + (p - c).normalized() * .008 for p in E], [p - c for p in E], .020, .024, 'metal', .8), 1.6)
    n = hood(x0, (v0 + v1) / 2)[1]; rib([(fn(.5 + .12 * S(x0 * 9), k) + n * .010, n) for k in (.52, .68, .84)], .007, 'ink') if hem or int(x0 * 50) % 2 else None
XS = lambda n, off: [(-1 + 2 * (i + .5) / n) * .86 for i in range(n)] if not off else [(-1 + 2 * i / n) * .86 for i in range(n + 1)]
UD = [[hood(x, v, -.035)[0] for v in (-1.0, -.5, -.05, .05, .35, .7, .96)] for x in (-.93, -.6, -.3, 0, .3, .6, .93)]
keep(sheet(lambda u, v: hood((u * 2 - 1) * .93, -1. + 1.95 * v, -.035)[0], 6, 6, .02, 'ink', 'ink', 1.2, 40, ref=(0, .2, .8)), 2)
for off, v0, v1, base, hem, n in ((0, .50, 1.06, .0, True, 5), (1, .22, .74, .02, False, 5), (0, -.04, .44, .04, False, 5), (0, -.46, -1.10, .0, True, 5), (1, .02, -.66, .03, False, 5)):
    for x in XS(n, off):
        if abs(x) < .1 and n == 5 and v0 in (-.04,) : pass
        scale(x, .86 / n * (1.12 if not off else 1.10), v0, v1, base=base, hem=hem)
keep(rail([hood(x, 0, .085)[0] for x in (-.98, -.66, -.33, 0, .33, .66, .98)], (0, -.2, 1), .034, .034, 'metal', .9), 2)
for x, h in ((-.62, .17), (-.33, .22), (.33, .22), (.62, .17)): p = hood(x, 0, .08)[0]; keep(leaf([p - UP * .03, p + V((x * .06, .05, h * .55)), p + V((x * .12, .15, h))], [.060, .048, 0], .45, (1, 0, 0), 0, 'metal', .8), 2)          # its comb, silver
for s in (-1, 1):
    keep(D.sweep([(s * .88, .40, .02), (s * .955, .36, .42), (s * .965, .27, .92), (s * .90, .19, 1.50)], [.058, .046, .050, .060], 'bone', (s, -.2, 0), .25, 7, 1.3, 30, 9), 3); T(ball(.080, (s * .88, .40, .05), (1, 1, .7), 7, 4, 30), 'bone', .9)
    r0 = hood(s * .93, 0, .06)[0]; keep(claw(r0 - V((s * .05, 0, .04)), (s * .55, 0, 1), .24, .055, (0, -1, 0), (0, -.2, 1), 'bone', .35, .9), 2)
# the broken crown: where the smoke goes out
CT = V((0, .20, 1.50)); keep(T(loft([ring(CT + UP * z, r, r * .9, 9) for z, r in ((-.06, .175), (.035, .150), (.10, .165), (.105, .115), (.02, .10))], (False, True), 20), 'metal', 1.0, back=('ink', lambda p: p.normal.z > .9 and p.center.z < CT.z + .06)), 2.5)
for i in range(6): a = 2 * pi * i / 6 + .3; d = V((S(a), -C(a) * .9, 0)); keep(leaf([CT + d * .135 + UP * .06, CT + d * .175 + UP * .17, CT + d * (.16 if i % 2 else .20) + UP * (.30 if i % 2 else .23)], [.055, .045, 0], .5, d, 0, 'bone', .9), 2)

p_, n_ = hood(0, .50, .10); coin(p_, n_, .165, ink=1.)

# ------------------------------------------------------------------ steel in the fire
def trough(x, y, w, d, h, sd):
    keep(box((x, y, .0), (w, d, h), 'stone', 1.2, top=(.90, .92)), 3); keep(box((x, y, h - .055), (w * 1.0, d * 1.0, .055), 'stone', .9), 3); c = V((x, y, h + .004)); q = random.Random(sd)
    R = lambda k, z: [c + V((a * w * .40 * k, b * d * .41 * k, z)) for a, b in ((-1, -1), (0, -1.05), (1, -1), (1.05, 0), (1, 1), (0, 1.05), (-1, 1), (-1.05, 0))]; o = keep(T(loft([R(1, .0), R(.86, .035), R(.2, .07)], (False, True), 0), 'dirt', .8), 3)
    D.crack([o], [c + V((-w * .33, -d * .2, .05)), c + V((-w * .1, -d * .33, .05)), c + V((w * .1, -d * .1, .07)), c + V((w * .32, -d * .28, .05))], .020, lift=.008); D.crack([o], [c + V((-w * .3, d * .2, .05)), c + V((0, d * .08, .07)), c + V((w * .3, d * .25, .05))], .018, lift=.008); return c
def blade(p, d, L, w=.040, nrm=(0, -1, 0), curve=0.):
    """A sword left in the coals to heat, hilt up: its lower half glows."""
    p, d = V(p), V(d).normalized(); n = V(nrm); x = d.cross(n).normalized(); k = lambda t: p + d * L * t + x * curve * t * t
    keep(leaf([k(-.10), k(.0), k(.42)], [w * .9, w, w * .98], .35, n, 0, 'glow', .8, 0), 9); keep(leaf([k(.40), k(.50), k(.74)], [w * .9, w * 1.02, w * 1.05], .35, n, 0, 'steel', .9, 0), 9)
    keep(leaf([k(.75) - x * w * 2.5 - d * .02, k(.76), k(.75) + x * w * 2.5 - d * .02], [.008, .022, .008], .9, n, 0, 'metal', .8), 9); keep(beam(k(.76), k(.95), .017, 'leather', .6, 5), 3); keep(T(ball(.030, k(.98), 1, 6, 4, 0), 'metal', .6), 2)
c = trough(-.785, -.12, .31, .46, .30, 5); blade(c + V((-.045, .06, .02)), (-.16, .10, 1), .62, .044, (.15, -1, .1)); blade(c + V((.05, -.09, .02)), (.10, -.18, 1), .52, .038, (-.2, -1, .1), .10)
c = trough(.785, .02, .30, .38, .27, 6)
def poker(p, d, L): p, d = V(p), V(d).normalized(); keep(beam(p, p + d * L * .35, .016, 'glow', .6, 5), 9); keep(beam(p + d * L * .34, p + d * L, .016, 'iron', .8, 5), 9); q = p + d * (L + .045); keep(T(loft([ring(q + V((C(a), 0, S(a))) * .045, .013, .013, 4, 2, V((C(a), 0, S(a))), YY) for a in [2 * pi * i / 8 for i in range(8)]], closed=True, smooth=30), 'iron', .7), 9)
poker(c + V((-.06, -.08, .0)), (-.05, -.12, 1), .46)
hp0, hd = c + V((.045, .03, .02)), V((.10, .06, 1)).normalized(); keep(beam(hp0, hp0 + hd * .58, .020, 'wood', .8, 5), 9); X_ = V((-.9, -.4, .1))          # an axe, head up, its edge still red
ax = hp0 + hd * .48; keep(T(loft([[ax + X_ * u + hd * z + X_.cross(hd) * t for z, t in ((a, 0), (0, .022 * (1 - u * 4)), (b, 0), (0, -.022 * (1 - u * 4)))] for u, a, b in ((-.03, .045, -.045), (.05, .040, -.045), (.13, .085, -.11), (.155, .10, -.13))], (True, True), 0), 'steel', .9), 9); keep(leaf([ax + X_ * .165 + hd * .105, ax + X_ * .185 - hd * .01, ax + X_ * .165 - hd * .135], [.004, .020, .004], .8, X_.cross(hd), 0, 'glow', .6), 9)
blade((-.26, -.30, .34), (-.42, -.55, 1), .40, .034, (.3, -1, -.3))          # and one stuck right into its mouth
# ash, cinders and the odd bone on the ground
for x, y, rx, ry, h, sd in ((-.60, -.44, .09, .035, .04, 5), (.55, -.45, .10, .035, .035, 6), (.30, .485, .09, .02, .04, 7)): drift(x, y, rx, ry, h, 0, 7, sd)
detail(skull(place((-.50, -.42, .16), .95, (-.1, .1, .45)), 1.)[1:])

# ------------------------------------------------------------------ worn
U.use('worn')
D.crack([sk], [HP(.25, .06, .4), HP(.17, .0, .4), HP(.21, -.06, .4), HP(.12, -.12, .4)], .018, 'ink', .010)
for x, v in ((-.55, -.6), (.42, .35), (.62, -.45)): p, n = hood(x, v, .07); arrow(p, n, (.1, 0, .35))
U.use('base')
EYE = [(HP(s * .235, -.145, .205), s) for s in (-1, 1)]
U.kit(beacons=[{'at': (0, -.31, .36), 'k': .74}], embers=[{'at': c + UP * -.01, 'k': .9} for c in (V((-.785, .02, .36)), V((.80, -.09, .33)))] + [{'at': CT + UP * .04, 'k': 1.}], spires={'at': CT + UP * -.10, 'r': .20, 'k': .60}, crowns=[], ridges=[{'pts': [hood(x, 0, .05)[0] for x in (-.78, -.46, .46, .78)], 'k': .50}],
      horns=[{'at': HP(s * .43, .10, .10), 's': s, 'k': .7} for s in (-1, 1)], sign={'M': frame(HP(0, -.075, .262), HN(0, .75, .45), HN(0, -.2, 1)) @ Matrix.Diagonal((.36, .36, .36, 1)), 'on': [sk]}, arcs=[(V((-.86, -.12, 1.76)), CT + UP * .3), (CT + UP * .3, V((.86, -.12, 1.76)))], no_feet=[(0, -.5), (.88, -.40)])
U.use('E_Fire_0')
for p, s in EYE: kits.flame(p, V((s * .75, -.10, 1)), V((s * .2, .2, 1)), .30, .050, (s * .4, -1, .2), ink=.7)
def smoke(b, L, R, w, sd):          # a curl of smoke, as a pen draws it
    b = V(b); P = [b + V((sd * .05 * S(t * 5), 0, L * t)) for t in (0, .2, .4, .6, .8, 1.)]; c = P[-1] + V((sd * R, 0, 0)); P += [c + V((-sd * C(a) * R * (1 - a / 9), 0, S(a) * R * (1 - a / 9))) for a in (.8, 1.6, 2.4, 3.2, 4.0, 4.8)]
    n = len(P); leaf([p + V((.10, .10, 0)) * (p.z - b.z) for p in P], [w * .5] + [w * (1.15 - .8 * i / n) for i in range(1, n - 1)] + [0], .45, (.2, -1, .3), 26, 'ownD', .7, 60)
smoke(CT + V((.03, .02, .10)), .34, .085, .050, 1); smoke(CT + V((-.05, .05, .08)), .20, .060, .036, -1)
for g in ('base', 'blade_good', 'W_0'):
    for o in F.groups.get(g, []): warp(o, lambda v: U.home(v, .010 + .140 * sm(.43, .55, v.z)))
for o in F.groups['base']:
    d = [max(v.co[k] for v in o.data.vertices) - min(v.co[k] for v in o.data.vertices) for k in range(3)]; n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if max(d) < .085 or n < 7 and max(d) < .22: detail(o)
U.finish(light=1900)
