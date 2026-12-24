"""Boneyard, Ink Legend: a yard where a giant beast died on its back and was put to work. Its ribs stand up round the yard like a ship's, hides stretched between them; a giant's arm is hung in them as a catapult,
the hand already raised over the roof of the bone house with its next stone; the beast's horned skull lies before it as the gate (Silver)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_undead import *
U = setup('u_earth')
CX = -.50
# ------------------------------------------------------------------ the ribs, the backbone they grow from
RY = [-.92, -.58, -.24, .10, .44]; RK = [.84, 1.0, 1.08, 1.02, .90]
def rp(s, i, t):        # a point on rib i (it may lie between two), t from the backbone to the tip
    i = clamp(i, 0, 4); j = min(3, int(i)); k = mix(RK[j], RK[j + 1], i - j); y = mix(RY[j], RY[j + 1], i - j); P = [(.05, .10), (.42, .07), (.72, .20), (.90, .56), (.88, .92), (.66, 1.22), (.38, 1.36)]
    x, z = spline([V((a, 0, b)) for a, b in P], 25)[min(24, int(round(clamp(t) * 24)))].xz; return V((CX + s * x * (.70 + .30 * k), y + .05 * z * (i - 2) * .5, z * k))
for i in range(5):
    for s in (-1, 1):
        n = 9; P = [rp(s, i, q / (n - 1)) for q in range(n)]; c = V((CX, RY[i], .62)); keep(RU.nstroke(P, [.050, .062, .066, .070, .070, .064, .054, .038, 0], lambda p, c=c: V((p.x - c.x, 0, p.z - c.z)), .75, 0, 'bone', 1.2), 1.8)
RU.spine_([(CX, -1.02, .10), (CX, -.4, .11), (CX, .25, .11), (CX, .52, .10)], .085, 7, spike=0, core=False, out=(0, 0, 1))
# ------------------------------------------------------------------ hides stretched between them, in their side's colour
def hide(s, i0, i1, t0, t1, seed, nu=8, tear=.10):
    rg = random.Random(seed); e = [rg.uniform(-1, .2) if q % 2 else rg.uniform(.2, .9) for q in range(nu + 1)]; f = [rg.uniform(-.6, .1) if q % 2 else .15 for q in range(nu + 1)]
    def fn(u, v):
        i = mix(i0, i1, u); q = min(nu - 1, int(u * nu)); w = u * nu - q; a, b = t0 - tear * .5 * mix(f[q], f[q + 1], w), t1 + tear * mix(e[q], e[q + 1], w); t = mix(a, b, v); k = clamp(t) * 24; lo = int(k); p = rp(s, i, lo / 24).lerp(rp(s, i, min(24, lo + 1) / 24), k - lo); c = V((CX, p.y, .62)); d = (p - c).normalized(); g = i - math.floor(i); return p + d * (.045 - .13 * 4 * g * (1 - g) * S(pi * v) ** .6)
    o = sheet(fn, nu, 6, .018, 'field', 'field', 1.2, 25, ref=(CX, 0, .62)); keep(o, 1.6)
    for i in range(math.ceil(i0), int(i1) + 1):       # laced to the ribs
        for v in (.22, .52, .82): p = fn(clamp((i - i0) / (i1 - i0)), v); c = V((CX, p.y, .62)); d = (p - c).normalized(); detail(leaf([p + d * .012 - YY * .055, p + d * .034, p + d * .012 + YY * .055], [.010, .014, .010], .7, d, 0, 'leather', .4))
    return fn
HL = hide(-1, 0, 4, .40, .86, 3, 8); HR = hide(1, 2, 4, .44, .84, 5, 4); hide(1, 0, 1, .30, .60, 8, 2)
# ------------------------------------------------------------------ the engine: a giant's arm hung between two trestles
A0, A1 = V((-1.02, -.66, .52)), V((.34, .50, 1.40)); AD = (A1 - A0).normalized(); PV = A0.lerp(A1, .38); SX_ = AD.cross(UP).normalized()
for s in (-1, 1):
    p = PV + SX_ * s * .24
    for d in (-.32, .30): b = p + V((AD.x, AD.y, 0)).normalized() * d; bones((b.x, b.y, .04), p + UP * .03, .040, n=7, ink=1.)
    skull(frame(p + UP * .10 + SX_ * s * .02, UP, SX_ * s + V((0, -.5, 0))), .42, True)
bones(PV - SX_ * .36, PV + SX_ * .36, .038, 'iron', 7)
RB.bundle(A0, A1, .062, .080, 3, .6, ('bone', 'bone', 'bone'), 7, .95, (0, 0, 1), .85, 1.2)
for t in (.10, .40, .70, .95): RB.cuff(A0, A1, t, .150 - .02 * t, .095, 'metal', 8, 4 if t in (.40, .95) else 0, .07, (0, 0, 1))
CW = A0 + V((0, 0, -.06)); slab(CW - UP * .36, UP, .40, .20, .17, (.3, -1, 0), 5, 'stone', 1.3, top=.8); T(loft([[CW + V((x * k, y * k, z)) for x, y in ((-.21, -.19), (.21, -.19), (.21, .19), (-.21, .19))] for z, k in ((-.26, .98), (-.26, 1.06), (-.19, 1.06), (-.19, .98))], (False, False), 0), 'metal', .8)
WR = A1 + AD * .02; HM = frame(WR, AD + UP * .15, (.35, .55, -.75)); hand(HM, 1, 3.3, ln=.165, w=.0185, curl=.75, spread=.50, tip='metal'); PALM = HM @ V((0, .20, .36))
for o in F.new[-10:]: keep(o, 1.6)
# the winding wheel on its right, and the chain
WC = V((.30, -.62, .44)); 
def spoke_wheel(c, ax, r, w, n=8):
    M = frame(c, ax, (0, 0, 1)); T(loft([[M @ V((C(2 * pi * i / 14) * q, S(2 * pi * i / 14) * q, z)) for q, z in ((r, -w), (r * 1.06, 0), (r, w), (r * .84, w), (r * .84, -w))] for i in range(14)], closed=True, smooth=0), 'wood', 1.2)
    for i in range(n): d = M.to_3x3() @ V((C(2 * pi * i / n), S(2 * pi * i / n), 0)); limb(c + d * .03, c + d * r * .90, [(0, .030), (.5, .022), (1, .036)], 'bone', 5, .8, .2, ax, 0); thorn(c + d * r * 1.0, d, .10, .026, 'metal', ink=.6)
    T(loft([[M @ q for q in ring((0, 0, z), k, None, 7)] for z, k in ((-w * 1.6, .05), (-w * 1.4, .085), (w * 1.4, .085), (w * 2.2, .04))], (True, True), 0), 'metal', .9)
spoke_wheel(WC, (1, -.12, .06), .34, .045); chainlink(WC + V((-.10, .0, .30)), A0.lerp(A1, .60) - UP * .10, 6, .042, 'iron')
# ------------------------------------------------------------------ the skull at the front: long jaws, great curled horns
SKX, SKY = -.42, -.86; HK = frame((SKX, SKY, .33), (.04, -.26, 1), (.10, -1, -.32))
sec = [(.16, .13, .10, .08, .06), (.08, .19, .17, .13, .04), (-.02, .205, .185, .15, .02), (-.12, .17, .15, .14, -.005), (-.20, .115, .095, .12, -.02), (-.32, .095, .080, .10, -.035), (-.44, .100, .070, .085, -.05), (-.52, .070, .045, .06, -.06), (-.56, .02, .015, .02, -.07)]
with within(HK) as hd:
    SKL = T(loft([[V((x * rx * (1 if abs(x) < .8 else 1), y, z0 + (z * up if z > 0 else z * dn))) for x, z in ((0, 1.12), (.62, .82), (1, .18), (.86, -.55), (.42, -.95), (-.42, -.95), (-.86, -.55), (-1, .18), (-.62, .82))] for y, rx, up, dn, z0 in sec], (True, True), 0), 'bone', 1.4)
for s in (-1, 1):
    paint([SKL], HK @ frame((0, 0, 0), UP, (s * 1.15, -.62, .55)), [(s * -.07, -.05), (s * .03, .055), (s * .13, .07), (s * .15, -.02), (s * .07, -.11), (s * -.04, -.11)], 'ink', .010)
    with within(HK):
        leaf([(s * .080, -.250, .040), (s * .150, -.140, .070), (s * .200, -.010, .085)], [.012, .080, .012], .30, (s, -.5, .6), 0, 'ink', 0); leaf([(s * .112, -.215, .055), (s * .166, -.140, .080), (s * .204, -.060, .090)], [.004, .026, 0], .5, (s, -.5, .6), 0, 'glow', 0)
        leaf([(s * .035, -.250, .098), (s * .100, -.165, .165), (s * .175, -.045, .185), (s * .215, .06, .14)], [.012, .024, .024, 0], .7, (s * .6, -.3, 1), 0, 'bone', .8)
        for k, (y, L) in enumerate(((-.50, .15), (-.43, .11), (-.36, .09), (-.29, .10))): thorn((s * (.050 + .025 * (k > 0) + .008 * k), y, -.10 - .012 * k), (s * .15, -.08, -1), L, .024, 'bone', (0, .1, 0), .5)
        keep(RB.horn((s * .13, .03, .10), [(s * .32, .13, .20), (s * .50, .04, .13), (s * .52, -.15, -.02), (s * .39, -.27, -.03), (s * .34, -.20, .09)], .085, 'iron', 7, 0, 1.2, 13), 1.7)
        for t, w in ((0, .012),): T(loft([[V((s * .155, .045, .108)) + q for q in ring((0, 0, 0), .098, None, 7, 2, (0, 1, 0), (-s * .4, 0, 1))], [V((s * .195, .065, .125)) + q for q in ring((0, 0, 0), .098, None, 7, 2, (0, 1, 0), (-s * .4, 0, 1))]], (True, True), 0), 'metal', .7)
FH = HK @ frame((0, .0, .12), (0, 1, .12), (0, -.12, 1)); paint([SKL], FH, [(0, -.24), (.075, -.08), (.095, .05), (.04, .15), (0, .10), (-.04, .15), (-.095, .05), (-.075, -.08)], 'field', .007)
paint([SKL], HK @ frame((0, -.3, 0), (0, .3, 1), (0, -.35, 1)), [(-.05, -.10), (-.012, -.02), (-.018, -.12)], 'ink', .006); paint([SKL], HK @ frame((0, -.3, 0), (0, .3, 1), (0, -.35, 1)), [(.05, -.10), (.012, -.02), (.018, -.12)], 'ink', .006)
# ------------------------------------------------------------------ the bone house behind, under a torn roof
FP = [(-.42, .60), (1.44, .60), (1.44, 1.44), (-.42, 1.44)]
mass(FP, [(0, .0), (.05, .02), (.28, .08), (.70, .08)]); IP = inset(FP, .08); W0 = lambda i, u, z, o=0.: wmat(IP[i], IP[(i + 1) % 4], u, z, o)
SH = shroud([(-.52, 1.01, 1.14), (-.05, 1.01, 1.05), (.5, 1.01, 1.07), (1.05, 1.01, 1.11), (1.46, 1.01, 1.28)], .455, lambda t: .665 + .02 * S(t * 8), n=6, jag=.11, seed=6, pw=.66)
UPR = shroud([SH.r(t) + UP * .035 for t in (.05, .3, .5, .7, .96)], .26, lambda t: SH.P(1, .05 + .9 * t, .46).z + .035, n=5, jag=.09, seed=12, pw=.75, flare=.03, thick=.03)
spineridge(SH, 8, .050, .15)
for i, us in ((0, (.03, .52, .97)), (1, (.05, .95)), (2, (.03, .35, .65, .97)), (3, (.05, .95))):
    for u in us: M = W0(i, u, 0); sickle(M.translation, M.to_3x3() @ V((0, -1, 0)), .52, .08, .05, .06)
DM = W0(0, .77, .0); dec(DM, lancet(.155, .52), 'ink', .012); dec(DM, lancet(.115, .44), 'glow', .016, [0, 0, .3, .8, .3]); skull(DM @ place((0, -.05, .54), 1), .46, True)
for x in (-.045, .045): leaf([DM @ V((x, -.026, 0)), DM @ V((x, -.034, .2)), DM @ V((x * .5, -.026, .40))], [.012, .012, 0], .6, (0, -1, 0), 0, 'iron', .4)
for i, u in ((1, .5), (2, .20), (2, .80), (3, .5)): window(W0(i, u, .20), .05, .24)
for k in range(3): skull(W0(2, .5, 0) @ place((-.14 + .14 * k, -.02, .20), 1), .34, True, 'ink')
wallstones(W0(2, .5, 0, .01), [(-.30, -.05, .40), (.10, .34, .12)], 3); wallstones(W0(0, .3, 0, .01), [(-.2, .05, .34), (-.05, .2, .2)], 4)
GB = [(-.40, .64), (.40, .64), (.0, 1.05)]
for x0, x1 in ((-.36, -.30), (1.32, 1.38)): T(loft([[V((x, 1.02 + y, z)) for y, z in GB] for x in (x0, x1)], (True, True), 0), 'stone', .9)
dec(frame((1.385, 1.02, .74), UP, (1, 0, 0)), lancet(.05, .16), 'glow', .004, [0, 0, .3, 1, .3])
# ------------------------------------------------------------------ the yard: a heap of skulls for the sling, graves, a standard
heap((.02, -1.20, 0), .16, 7, .40, 2, 'ink', .9); heap((-1.33, .28, 0), .08, 3, .30, 4)
grave(frame((-1.36, -.30, 0), (-.16, .05, 1), (-.4, -1, 0)), .10, .34, .045, 0); grave(frame((-1.30, -.02, 0), (.10, .08, 1), (-.6, -1, 0)), .09, .30, .045, 3); grave(frame((.40, .22, 0), (.12, .10, 1), (.6, -1, 0)), .10, .36, .045, 1)
for a, b in (((-.86, -1.38, .03), (-.60, -1.44, .03)), ((-.14, -1.44, .03), (.05, -1.42, .03)), ((.42, -.18, .03), (.40, .04, .03))): bones(a, b, .024)
finial((1.45, 1.01, 1.25), .22, .022, 0); pennant((1.45, 1.01, 1.45), .40, .09, (-.7, .75, 0), .08, .04, 10)
for a in ((-.15, .55, .14, .05, .07, 0), (.95, 1.47, .20, .03, .06, 0), (-.95, -1.42, .10, .05, .05, 0), (-1.42, .10, .05, .10, .05, 0), (.44, -.86, .05, .12, .05, 0)): drift(*a, seed=int(abs(a[0] * 77)))
snowlay(UPR, -1, zig(5, .05, .55, .40, .15, 3)); snowlay(UPR, 1, zig(4, .5, .97, .35, .12, 4))
U.use('worn'); hole(SH.surf(-1), .3, .75, .07, .15); hole(SH.surf(1), .6, .7, .08, .16); arrow(HL(.4, .5), (1, -.3, .3), (0, -.2, .3)); arrow(HK @ V((.05, .02, .20)), (0, -.3, 1), (.3, 0, 0)); arrow(A0.lerp(A1, .8) + UP * .08, (0, -.5, 1), (.2, 0, 0))
U.use('base')
U.kit(sign={'M': FH @ Matrix.Translation((0, -.20, -.02)) @ Matrix.Diagonal((.34, .34, .34, 1)), 'on': [SKL]}, beacons={'at': PALM, 'k': .80}, spires={'at': PALM - UP * .30, 'r': .24, 'k': .62}, ridges=[{'pts': [SH.r(t) for t in (.12, .36, .60, .84)], 'k': .62}, {'pts': [rp(-1, i, .80) for i in (0, 2, 4)], 'k': .5}], horns=[{'at': HK @ V((s * .20, -.05, .10)), 's': s, 'k': .9} for s in (-1, 1)], no_feet=[(SKX, -1.5)])
U.finish()
