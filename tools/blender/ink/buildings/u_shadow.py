"""Wraithspire, Ink Legend: a tower that wears a wraith. High at the back stands the hood, black inside but for a skull with hard lights, its point drawn up into a crooked spire; torn mantles hang down the tower,
two sleeves reach out over the house with gilded talons, one of them above the well where stolen souls are kept, and the cloak's train runs down across the tiles as one long roof to the gate (Gold)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_undead import *
U = setup('u_shadow', stone=('#9a90b0', '#5d5276', '#231c36'), clothD=('#4f3d60', '#2e2140', '#120d1b')); U.door = V((.73, -1.33, 0))
# ------------------------------------------------------------------ the train of the cloak: one roof that winds from the tower to the gate
SH = shroud([(-.36, .84, 1.42), (.075, .455, 1.12), (.575, .075, .97), (.95, -.30, .94), (1.04, -.66, 1.03), (1.04, -.98, 1.13), (1.04, -1.17, 1.29)], lambda t: (.42, .42 - .04 * sm(.6, .85, t)), lambda t: .56 + .10 * (1 - t) + .06 * sm(.6, .85, t), n=8, jag=.12, seed=3, pw=.64, thick=.05)
UPR = shroud([SH.r(t) + UP * .035 for t in (.08, .25, .42, .60, .78, .975)], .24, lambda t: SH.P(1, .08 + .89 * t, .46).z + .035, n=7, jag=.09, seed=8, pw=.75, flare=.03, thick=.03)
for sh, lift in ((SH, .0),):
    for sd in (-1, 1):       # a gilded hem
        rs = []
        for i in range(sh.N + 1): p = sh.P(sd, i / sh.N, 1); o = sh.sd(i / sh.N) * sd; rs.append([p + o * .006 + UP * .022, p + o * .020, p - UP * .014, p - o * .012])
        T(loft(rs, (True, True), 0), 'metal', .6)
spineridge(UPR, 11, .040, .13, 'metal', t0=.06, t1=.97)
tt = [.10, .22, .34, .46, .58, .70, .80, .87]; FPR = [tuple((SH.r(t) - SH.sd(t) * .35).xy) for t in tt] + [tuple((SH.r(t) + SH.sd(t) * .35).xy) for t in tt[::-1]]
FP = FPR if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(FPR, FPR[1:] + FPR[:1])) > 0 else FPR[::-1]
mass(FP, [(0, -.05), (.05, -.03), (.26, .035), (.64, .035)])
def side(sd, t, z, o=0.): return frame(SH.r(t) * 1. - UP * SH.r(t).z + SH.sd(t) * sd * (.312 + o) + UP * z, UP, SH.sd(t) * sd)
for sd, ts in ((-1, (.28, .52, .76)), (1, (.28, .40, .66, .80))):
    for t in ts: window(side(sd, t, .20), .045, .24)
for sd, ts in ((-1, (.20, .40, .64)), (1, (.47, .73))):
    for t in ts: M = side(sd, t, 0); sickle(M.translation, SH.sd(t) * sd, .56, .05, .05, .06, 'bone')
# ------------------------------------------------------------------ the gate
GT = V((1.04, 0, 0)); GM = frame((GT.x, -1.03, 0), UP, (0, -1, 0)); T(loft([[V((GT.x + x, y, z)) for x, z in ((-.325, 0), (.32, 0), (.31, .58), (0, 1.05), (-.31, .58))] for y in (-1.03, -.84)], (True, True), 0), 'stone', 1.1)
dec(GM, lancet(.185, .62), 'metal', .008); dec(GM, lancet(.15, .56), 'ink', .012); dec(GM, lancet(.11, .44), 'glow', .016, [0, 0, .3, .9, .3])
for x in (-.07, 0, .07): leaf([GM @ V((x, -.024, 0)), GM @ V((x, -.032, .3)), GM @ V((x * .6, -.024, .50 - abs(x)))], [.010, .012, 0], .6, (0, -1, 0), 0, 'metal', .4)
for s in (-1, 1): keep(leaf([GM @ V((s * .23, -.02, .0)), GM @ V((s * .262, -.08, .26)), GM @ V((s * .235, -.06, .52)), GM @ V((s * .06, -.05, .74))], [.040, .044, .034, 0], .8, (s * .5, -1, 0), 7, 'bone', .9), 1.6)
SIGN = shield(GM @ place((0, -.10, .90), (.36, .34, .28)), 2)
# ------------------------------------------------------------------ the tower and its mantles
TX, TY = -.52, .963
MT = Tw([(.0, .46, TX, TY), (.38, .385, TX, TY), (1.10, .31, TX + .02, TY - .01), (1.95, .27, TX + .03, TY - .05)]); MT.skin('stone', 1.4)
stones(MT, 5, [(.46, .1, .7), (.80, .35, 1.)], 1); stones(MT, 0, [(.40, .3, .9), (.76, .0, .6)], 2); stones(MT, 1, [(.5, .1, .8), (.84, .3, 1.)], 3); stones(MT, 3, [(.4, .1, .8), (.78, .2, .9)], 4); stones(MT, 4, [(.5, .2, .9)], 5); stones(MT, 2, [(.5, .2, .9), (.8, .1, .6)], 6)
for i in (0, 1, 2, 3, 4, 5): window(MT.M(i, .5, .50), .045, .24, True, 'metal')
for i in range(6): a = MT.ph + 2 * pi * i / 6; d = V((C(a), S(a), 0)); sickle(MT.v(i, .02) - d * .16, d, .92, .09, .055, .10, 'bone')
skirt([(TX + .02, TY - .02, 1.62, .27), (TX + .01, TY + .02, 1.22, .38), (TX, TY + .04, .98, .54)], 9, .15, 'clothD', seed=5, hem='metal', rows=3)
skirt([(TX + .03, TY - .06, 2.08, .20), (TX + .03, TY - .05, 1.80, .37), (TX + .02, TY - .02, 1.42, .56)], 8, .16, seed=11, hem='metal', rows=3)
FC = V((.42, -1, 0)).normalized()
HB = Matrix.Translation((TX + .06, TY - .10, 2.12)) @ frame((0, 0, 0), UP, FC) @ Matrix.Diagonal((.86, .86, .86, 1))
def hr(c, d, rx, up, dn, k, n=14): M = frame(c, d, (0, d[2], -d[1])); return [M @ q for q in kr((0, 0, 0), rx, up, dn, k, n, 0, 2.1)]
with within(HB):
    R_ = [((0, -.02, 0), (0, -1, -.1), .17, .20, .22, .02), ((0, -.31, .0), (0, -1, -.35), .255, .30, .31, .05), ((0, -.36, .01), (0, -1, -.40), .325, .39, .37, .13), ((0, -.22, .04), (0, -1, -.2), .395, .42, .42, .12), ((0, -.0, .07), (0, -1, -.1), .425, .42, .46, .07),
          ((0, .17, .17), (0, -.85, -.5), .37, .37, .40, .06), ((0, .25, .40), (0, -.35, -1), .25, .24, .26, .05), ((.01, .24, .72), (0, .12, -1), .145, .14, .15, .03), ((.05, .12, 1.02), (0, .45, -1), .075, .07, .08, .02), ((.14, -.08, 1.27), (0, .6, -1), .002, .002, .002, 0)]
    HD = keep(T(loft([hr(*r) for r in R_], (True, True), 0), 'field', 1.6, back=('ink', lambda p: p.index < 28 or len(p.vertices) > 4)), 2)
    rs = []
    for q in hr((0, -.35, .01), (0, -1, -.40), .335, .40, .38, .135): o_ = (q - V((0, -.35, 0))).normalized(); g = 1 + .8 * max(0, o_.z) ** 3; rs.append([q + o_ * .020 * g, q + V((0, -.040 * g, -.01)), q - o_ * .026 * g, q + V((0, .045 * g, .01))])
    T(loft(rs, closed=True, smooth=0), 'metal', .9)
    for a, L in ((0, .34), (-.55, .24), (.55, .24), (-1.05, .17), (1.05, .17)): b = V((S(a) * .35, -.31 + .06 * abs(S(a)), C(a) * .42 + .02 + .08 * (a == 0))); d = V((S(a) * .6, .15, C(a))).normalized(); keep(leaf([b - d * .05, b + d * L * .45 - YY * .02, b + d * L], [.052, .042, 0], .55, (S(a) * .5, -1, .3), 0, 'metal', .8), 2)
    skull(frame((0, -.17, .0), (0, .06, 1), (0, -1, -.12)), 1.22, eye='glow', long=1.2, brow=1.5, jaw='x')
    for s in (-1, 1):
        leaf([(s * .032, -.315, -.004), (s * .078, -.322, .022), (s * .130, -.262, .058)], [.006, .026, .0], .4, (s * .4, -1, .1), 0, 'glow', 0)
        for P in ([(s * .24, -.24, .36), (s * .40, -.02, .22), (s * .36, .14, .16)], [(s * .10, .02, .50), (s * .19, .16, .46), (s * .18, .26, .52)]): leaf([V(p) for p in P], [0, .020, 0], .5, (s, 0, .6), 6, 'ink', 0)
# ------------------------------------------------------------------ its arms
def warm(sh, wr, hd_, back, side_, k, seed):
    sh, wr = V(sh), V(wr); sleeve(sh, wr, .11, .20, seed=seed); d = V(hd_).normalized(); limb(wr - (wr - sh).normalized() * .15, wr + d * .10, [(0, .035), (.5, .032), (1, .045)], 'bone', 6, .8, .3, back, 0); n = len(F.new)
    hand(frame(wr + d * .06, d, back), side_, k, ln=.20, w=.0165, curl=.95, spread=.48, tip='metal'); [keep(o, 1.1) for o in F.new[n:]]
warm((-.30, .74, 1.86), (.16, .24, 1.66), (.40, -.76, -.32), (.2, -.2, 1), 1, 2.5, 3); warm((-.82, .80, 1.80), (-1.00, .60, 1.48), (-.05, -.16, -1), (-.2, -1, .3), -1, 2.3, 4)
# ------------------------------------------------------------------ lesser spires, each with its point blown over
for x, y, r, z, H, b, sd in ((-1.20, 1.12, .165, 1.16, .74, (.10, .05), 21), (1.20, .22, .165, .92, .78, (.12, .06), 22), (.14, 1.24, .13, .96, .60, (.09, .04), 23)):
    t = Tw([(0, r * 1.45, x, y), (.30, r * 1.05, x, y), (z + .03, r * .85, x + .01, y)]); t.skin('stone', 1.2); tip = crook(x + .01, y, r, z, H, b, 5, .09, sd); finial(tip - UP * .05, .20, .018, 0)
    for i in (5, 0, 1, 3): window(t.M(i, .5, z * .60), .030, .17, False)
    stones(t, 5, [(.36, .2, .9)], sd); stones(t, 0, [(.42, .1, .8)], sd)
# ------------------------------------------------------------------ the well of souls
WX, WY = -.22, -.23; WT = Tw([(0, .262, WX, WY), (.10, .25, WX, WY), (.42, .19, WX, WY), (.50, .24, WX, WY)]); WT.skin('stone', 1.3); bowl((WX, WY, .46), .27, .16)
for i in range(6): a = 2 * pi * (i + .5) / 6; d = polar(a); keep(leaf([V((WX, WY, .40)) + d * .21, V((WX, WY, .60)) + d * .32, V((WX, WY, .88)) + d * .31, V((WX, WY, 1.06)) + d * .17], [.045, .05, .038, 0], .8, d, 7, 'metal' if i % 2 else 'bone', .9), 1.8)
# ------------------------------------------------------------------ flags, graves, what lies about
HT_ = HB @ V((.14, -.08, 1.25)); pennant(HT_ - UP * .05, .72, .11, WIND, .10, .07, 13); finial(HT_ - UP * .10, .24, .020, 1)
grave(frame((.34, -.40, 0), (-.12, .05, 1), (-.4, -1, 0)), .085, .30, .04, 1); grave(frame((1.37, -.16, 0), (.12, .10, 1), (.5, -1, 0)), .085, .30, .04, 3); grave(frame((-1.34, .64, 0), (-.10, .0, 1), (-.4, -1, 0)), .08, .28, .04, 0)
heap((-.38, .28, 0), .08, 4, .26, 4)
for a in ((.12, -.44, .12, .05, .06, 0), (1.44, .30, .05, .14, .06, 0), (1.44, -.74, .05, .16, .06, 0), (-1.42, 1.0, .05, .14, .06, 0), (-.9, .56, .16, .04, .05, 0), (1.14, -1.42, .12, .05, .05, 0)): drift(*a, seed=int(abs(a[0] * 77)))
snowlay(UPR, 1, zig(5, .30, .75, .35, .14, 3)); snowlay(UPR, -1, zig(5, .50, .95, .40, .15, 4))
U.use('worn'); hole(SH.surf(1), .45, .72, .05, .15); hole(SH.surf(-1), .62, .72, .05, .15); crack(MT, 0, [(.2, .92), (.5, .78), (.35, .62), (.6, .46)], .02); crack(MT, 5, [(.7, .9), (.45, .7), (.6, .5), (.35, .3)], .02); arrow(MT.p(0, .3, .7), MT.nrm(0, .7), (.1, -.1, .5)); arrow(SH.surf(1)(.52, .5)[0], SH.surf(1)(.52, .5)[1], (0, -.3, .4)); arrow(HB @ V((.30, -.05, .42)), (.4, -.4, 1), (0, 0, .2))
U.use('base')
U.kit(sign=SIGN, beacons={'at': (WX, WY, .60), 'k': .86}, spires={'at': (TX + .05, TY - .02, 2.04), 'r': .40, 'k': .84}, crowns=[{'at': (-1.20, 1.12, 1.14), 'r': .2, 'k': .8}, {'at': (1.20, .22, .90), 'r': .2, 'k': .8}],
      ridges=[{'pts': [SH.r(t) + UP * .03 for t in (.28, .42, .56, .70, .84)], 'k': .72}], horns=[{'at': GM @ V((s * .30, -.02, .55)), 's': s, 'k': .9} for s in (-1, 1)], arcs=[((TX, TY, 2.6), (1.30, .26, 1.70)), ((TX, TY, 2.6), (WX, WY, 1.1)), ((TX, TY, 2.6), (-1.12, 1.16, 1.9))], no_feet=[(GT.x, -1.5)])
U.finish()
